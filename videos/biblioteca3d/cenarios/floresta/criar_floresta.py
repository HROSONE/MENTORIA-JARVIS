"""FLORESTA ENCANTADA no Blender, toda feita por código (nada baixado):
terreno com trilha e riacho (cascata e poço), carvalhos antigos retorcidos com musgo, hera e barba-de-velho,
ponte de pedra em arco coberta de hera, samambaias, capim, flores, cogumelos, pedras musgosas e troncos caídos.
Exporta para o Three.js e renderiza prévias em Cycles com raios de sol na névoa.

Uso:
  python3 gerar_texturas.py                       (uma vez: pinta as texturas em gerado/)
  blender -b -P criar_floresta.py -- [--glb pasta] [--render pasta] [--amostras 64] [--vistas ponte,trilha,riacho,carvalho]
                                     [--res 1600x900] [--sem-volume] [--eevee] [--blend arquivo.blend]
Saída (--glb, padrão esta pasta):
  floresta_cena.glb        Terreno, Agua, Ponte (no lugar)
  floresta_plantas.glb     protótipos na origem (árvores, arbustos, samambaias, capim, flores, cogumelos, pedras, troncos)
  floresta_instancias.json onde vai cada protótipo [x, y, z, giroY, escala] já em coordenadas do Three
Coordenadas: Three (x, y, z) = Blender (x, z, -y)."""
import bpy, bmesh, sys, os, json, math, random, time
import numpy as np
from mathutils import Vector, Matrix, noise, kdtree

T0 = time.time()
AQUI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(AQUI, 'gerado')
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opc(n, p=None): return arg[arg.index('--' + n) + 1] if '--' + n in arg else p
SAIDA_GLB, SAIDA_R, AMOSTRAS = opc('glb', AQUI), opc('render'), int(opc('amostras', 64))
VISTAS = opc('vistas', 'ponte,trilha,riacho,carvalho').split(','); RES = [int(v) for v in opc('res', '1600x900').split('x')]
VOLUME = '--sem-volume' not in arg; BLEND = opc('blend'); EEVEE = '--eevee' in arg

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
Z = Vector((0, 0, 1))


def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)
def suave(x, a, b):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def lin(c): return tuple(max(0.0, v) ** 2.2 for v in c)                     # sRGB -> linear
def sobre(c, media):                                                          # cor de vértice que, vezes a textura, dá c
    m = media ** 2.2; return tuple(min(1.0, v / m) for v in lin(c))
def mistura(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def escala(a, k): return tuple(min(1.0, x * k) for x in a)
def rvec(r): v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))); return v.normalized()


# ============================================================================ construtor de malha
class Malha:
    """vértices com normal, UV e cor próprios; normais viram custom normals (sombreamento liso controlado)"""
    def __init__(s): s.P, s.N, s.UV, s.C, s.F, s.M = [], [], [], [], [], []

    def v(s, p, n, uv, c):
        s.P.append((p[0], p[1], p[2])); s.N.append((n[0], n[1], n[2])); s.UV.append((uv[0], uv[1]))
        s.C.append((c[0], c[1], c[2], 1.0)); return len(s.P) - 1

    def f(s, idx, m=0): s.F.append(tuple(idx)); s.M.append(m)

    def quad_card(s, cantos, uvs, nrms, cor, m):
        i = [s.v(p, n, uv, cor) for p, n, uv in zip(cantos, nrms, uvs)]; s.f(i, m)

    def objeto(s, nome, mats):
        me = bpy.data.meshes.new(nome); me.from_pydata(s.P, [], s.F)
        li = np.zeros(len(me.loops), dtype=np.int64); me.loops.foreach_get('vertex_index', li)
        uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.asarray(s.UV, np.float32)[li].ravel())
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.asarray(s.C, np.float32).ravel())
        me.color_attributes.active_color = ca
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.M); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.update()
        nr = np.asarray(s.N, np.float64); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
        me.normals_split_custom_set_from_vertices([tuple(x) for x in nr])
        ob = bpy.data.objects.new(nome, me); cena.collection.objects.link(ob); return ob


# ============================================================================ materiais (simples p/ o glTF)
def imagem(arq, nao_cor=False):
    im = bpy.data.images.load(os.path.join(G, arq))
    if nao_cor: im.colorspace_settings.name = 'Non-Color'
    return im


def material(nome, cor=None, normal=None, rugos=0.85, alfa=False, duplo=False, forca=1.0, base=(1, 1, 1)):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
    b.inputs['Roughness'].default_value = rugos; b.inputs['Specular IOR Level'].default_value = 0.35
    b.inputs['Base Color'].default_value = (*base, 1)
    if cor:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = imagem(cor); t.name = 'Cor'; L.new(t.outputs['Color'], b.inputs['Base Color'])
        if alfa:
            r = nt.nodes.new('ShaderNodeMath'); r.operation = 'ROUND'; L.new(t.outputs['Alpha'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Alpha'])
    if normal:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = imagem(normal, True)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = forca
        L.new(tn.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], b.inputs['Normal'])
    m.use_backface_culling = not duplo
    return m


CASCA = material('Casca', 'casca.jpg', 'casca_normal.jpg', 0.92, forca=1.2)
FOLHA = material('Folhagem', 'folhagem.png', None, 0.7, alfa=True, duplo=True)
PEDRA = material('Pedra', 'pedra.jpg', 'pedra_normal.jpg', 0.88, forca=1.0)
SOLO = material('Solo', 'solo.jpg', None, 0.95)
PLANTA = material('Planta', None, None, 0.65, duplo=True)
AGUA = material('Agua', None, None, 0.02, base=(0.55, 0.62, 0.48))
AGUA.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
AGUA.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.33

# cores de vértice (sRGB pensado, guardado em linear; casca/pedra/solo compensam a textura)
CASCA_VC = sobre((0.40, 0.34, 0.27), 0.47); MUSGO_VC = sobre((0.26, 0.36, 0.12), 0.47)
PEDRA_VC = sobre((0.56, 0.54, 0.50), 0.55); PEDRA_MUSGO = sobre((0.34, 0.43, 0.13), 0.55)

# ============================================================================ tubo com transporte paralelo
def quadros(pts):
    n = len(pts); T = []
    for i in range(n):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; T.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    a = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0)); N = [T[0].cross(a).normalized()]
    for i in range(1, n):
        q = T[i - 1].rotation_difference(T[i]); v = q @ N[-1]; v = (v - T[i] * v.dot(T[i])).normalized(); N.append(v)
    return T, N, [T[i].cross(N[i]) for i in range(n)]


def tubo(mb, pts, rs, lados, corfn, m=0, uvm=0.65, forma=None, tampa=None, tampa_ini=None):
    T, N, B = quadros(pts); circ = 2 * math.pi * max(rs[0], 0.02); ur = max(1, round(circ / uvm))
    s = 0.0; anel = []
    for i in range(len(pts)):
        if i: s += (pts[i] - pts[i - 1]).length
        idx = []
        for j in range(lados + 1):
            th = 2 * math.pi * j / lados; d = N[i] * math.cos(th) + B[i] * math.sin(th)
            r = rs[i] * (forma(th, i, pts[i], d) if forma else 1.0)
            p = pts[i] + d * r; idx.append(mb.v(p, d, (j / lados * ur, s / uvm), corfn(p, d, i)))
        anel.append(idx)
    for i in range(len(pts) - 1):
        for j in range(lados):
            mb.f((anel[i][j], anel[i][j + 1], anel[i + 1][j + 1], anel[i + 1][j]), m)
    for tp, a, sg in ((tampa, -1, 1), (tampa_ini, 0, -1)):   # tampas (tronco cortado): (material, cor do miolo)
        if not tp: continue
        mt, cor = tp; nn = T[a] * sg; c = mb.v(pts[a] + nn * 0.02, nn, (0.5, 0.5), cor); ii = []
        for j in range(lados):
            p = Vector(mb.P[anel[a][j]]); ii.append(mb.v(p, nn, (0.5, 0.5), escala(cor, 0.7)))
        for j in range(lados): mb.f((ii[j], ii[(j + 1) % lados], c) if sg > 0 else (ii[(j + 1) % lados], ii[j], c), mt)


# ============================================================================ árvores
def cor_casca(musgo, semente, cor=None):
    base = cor or CASCA_VC
    def f(p, d, i):
        m = musgo * (0.75 * d.z + 0.3) + 0.6 * noise.noise(p * 0.8 + Vector((semente, 0, 0))) + max(0, 2.6 - p.z) * 0.32 * musgo
        m = suave(m, 0.30, 0.75); k = 0.85 + 0.2 * noise.noise(p * 2.3 + Vector((0, semente, 0)))
        return escala(mistura(base, MUSGO_VC, m), k)
    return f


def galho(p, d, comp, r0, r1, cfg, r, sem):
    nseg = max(3, int(comp / cfg['seg'])); pts = [p.copy()]; dd = d.copy()
    for k in range(nseg):
        f = k / nseg
        torto = noise.noise_vector(pts[-1] * 0.32 + Vector((sem, sem * 0.7, 0))) * cfg['torto']
        dd = (dd + torto + Z * (cfg['sobe'] * (0.4 + f)) - Z * cfg['cai'] * f * f).normalized()
        pts.append(pts[-1] + dd * comp / nseg)
    rs = [lerp(r0, r1, (k / nseg) ** 0.8) for k in range(nseg + 1)]
    return pts, rs


def no_ponto(pts, rs, t):
    L = [0.0]
    for i in range(1, len(pts)): L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    alvo = t * L[-1]
    for i in range(1, len(pts)):
        if L[i] >= alvo:
            u = (alvo - L[i - 1]) / max(1e-9, L[i] - L[i - 1])
            return pts[i - 1].lerp(pts[i], u), (pts[i] - pts[i - 1]).normalized(), lerp(rs[i - 1], rs[i], u)
    return pts[-1], (pts[-1] - pts[-2]).normalized(), rs[-1]


def gira(d, ang, rolo):
    a = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0)); ax = d.cross(a).normalized()
    ax = Matrix.Rotation(rolo, 3, d) @ ax; return (Matrix.Rotation(ang, 3, ax) @ d).normalized()


def arvore(nome, P, sem):
    """árvore com tronco, até 3 níveis de galhos, folhas em cartões, barba-de-velho, hera e raízes"""
    r = random.Random(sem); mb = Malha()
    alt = r.uniform(*P['alt']); r0 = r.uniform(*P['r']); musgo = P['musgo']; cc = cor_casca(musgo, sem * 1.7)
    lean = Vector((r.gauss(0, 1), r.gauss(0, 1), 0)) * P.get('incl', 0.08)
    tr_cfg = dict(seg=0.32, torto=P['torto'], sobe=0.25, cai=0.0)
    pts, rs = galho(Vector((0, 0, -0.5)), (Z + lean).normalized(), alt + 0.5, r0, r0 * P.get('afina', 0.6), tr_cfg, r, sem)
    nraiz = r.randint(*P['raizes']) if P.get('raizes') else 0; fase = r.uniform(0, 6.28)
    def forma(th, i, p, d):
        z = max(0.0, p.z); fl = math.exp(-z / 0.75) * P.get('flare', 0.9); tw = math.atan2(d.y, d.x)
        lob = max(0.0, math.cos(nraiz * tw + fase)) ** 2 if nraiz else 0.5
        return 1 + fl * (0.25 + 0.75 * lob) + 0.06 * noise.noise(p * 3 + Vector((sem, 0, 0)))
    lados_tr = 22 if r0 > 0.5 else (14 if r0 > 0.2 else 7)
    tubo(mb, pts, rs, lados_tr, cc, 0, forma=forma)
    galhos = [(pts, rs, 0)]
    # raízes que saem do pé e somem no chão
    for k in range(nraiz):
        th = -fase / nraiz + 2 * math.pi * k / nraiz
        d = Vector((math.cos(th), math.sin(th), -0.28)).normalized(); p0 = Vector((math.cos(th) * r0 * 0.6, math.sin(th) * r0 * 0.6, 0.45))
        cp, cr = galho(p0, d, r.uniform(1.6, 3.2) * r0 / 0.8 + 0.6, r0 * 0.42, r0 * 0.06, dict(seg=0.3, torto=0.25, sobe=-0.05, cai=0.25), r, sem + k)
        tubo(mb, cp, cr, 9, cc, 0)
    # níveis de galhos
    pontas = []
    for nv, cfg in enumerate(P['niveis']):
        novos = []
        for gp, gr, gn in [g for g in galhos if g[2] == nv]:
            n = r.randint(*cfg['n']); rolo0 = r.uniform(0, 6.28)
            for c in range(n):
                t = lerp(cfg['t'][0], cfg['t'][1], (c + r.random() * 0.8) / n) if nv == 0 else r.uniform(*cfg['t'])
                p, d, rr = no_ponto(gp, gr, t)
                if nv >= 1 and p.z < P.get('copa_min', 0) - 1.2: continue
                rolo = rolo0 + (2 * math.pi * c / n if nv == 0 else 2.4 * c) + r.gauss(0, 0.3)
                dn = gira(d, math.radians(r.uniform(*cfg['ang'])), rolo)
                comp = r.uniform(*cfg['comp']) * (1 - 0.35 * t * (nv > 0))
                rc0 = max(0.018, rr * cfg['r']); rc1 = max(0.008, rc0 * 0.22)
                cp, cr = galho(p - dn * rr * 0.4, dn, comp, rc0, rc1, cfg, r, sem * 3 + nv * 17 + c)
                lados = 12 if rc0 > 0.25 else (8 if rc0 > 0.1 else (5 if rc0 > 0.04 else 4))
                tubo(mb, cp, cr, lados, cc, 0); novos.append((cp, cr, nv + 1))
                if nv == len(P['niveis']) - 1: pontas.append((cp, cr))
        galhos += novos
    # copa: cartões de folhas
    todos = [q for cp, cr in pontas for q in cp]
    cen = sum(todos, Vector()) / max(1, len(todos)); R = max((q - cen).length for q in todos) if todos else 1
    zmin = min(q.z for q in todos) if todos else 0; zmax = max(q.z for q in todos) if todos else 1
    FP = P['folhas']; u0, v0 = 0.004, 0.504
    for cp, cr in pontas:
        L = sum((cp[i] - cp[i - 1]).length for i in range(1, len(cp))); nc = max(1, int(L * FP['por_m']))
        for k in range(nc):
            t = 0.35 + 0.65 * (k + r.random()) / nc; p, d, _ = no_ponto(cp, cr, min(t, 1))
            if p.z < P.get('copa_min', 0): continue
            for c in range(FP.get('cartoes', 2)):
                tam = r.uniform(*FP['tam']); cima = (d + rvec(r) * 0.6 + Z * 0.3).normalized()
                lado = cima.cross(rvec(r)).normalized(); n_c = cima.cross(lado).normalized()
                fora = (p - cen).normalized()
                if n_c.dot(fora) < 0: n_c = -n_c
                cantos = [p - lado * tam / 2 - cima * tam * 0.1, p + lado * tam / 2 - cima * tam * 0.1,
                          p + lado * tam / 2 + cima * tam * 0.9, p - lado * tam / 2 + cima * tam * 0.9]
                uvs = [(u0, v0), (0.496, v0), (0.496, 0.996), (u0, 0.996)]
                nrms = [(0.3 * n_c + (q - cen).normalized() + Z * 0.25).normalized() for q in cantos]
                dentro = min(1.0, (p - cen).length / R); hz = (p.z - zmin) / max(0.1, zmax - zmin)
                v = 0.55 + 0.30 * dentro + 0.18 * hz; tint = mistura((1, 1, 1), FP.get('tom', (1, 0.97, 0.8)), r.random() * 0.6)
                cor = lin(escala(tint, v * r.uniform(0.9, 1.05)))
                mb.quad_card(cantos, uvs, nrms, cor, 1)
    # barba-de-velho pendurada nos galhos quase horizontais
    for gp, gr, gn in galhos:
        if gn == 0 or gn > 2: continue
        L = sum((gp[i] - gp[i - 1]).length for i in range(1, len(gp)))
        for k in range(int(L / 1.1)):
            if r.random() > P['barba']: continue
            p, d, rr = no_ponto(gp, gr, (k + r.random()) * 1.1 / L)
            if abs(d.z) > 0.6: continue
            comp = r.uniform(0.9, 2.4) * (0.6 + 0.4 * (gn == 1)); larg = r.uniform(0.45, 0.8); a0 = r.uniform(0, 3.14)
            for c in range(2):
                a = a0 + c * 1.5708; lado = Vector((math.cos(a), math.sin(a), 0)); topo = p - Z * rr * 0.6
                cantos = [topo - lado * larg / 2 - Z * comp, topo + lado * larg / 2 - Z * comp, topo + lado * larg / 2, topo - lado * larg / 2]
                uvs = [(0.504, 0.004), (0.996, 0.004), (0.996, 0.496), (0.504, 0.496)]
                nn = ((p - cen).normalized() * 0.6 + Z * 0.5).normalized()
                mb.quad_card(cantos, uvs, [nn] * 4, lin((0.95, 0.97, 0.88)), 1)
    # hera subindo o tronco
    for k in range(int(P['hera'] * r.uniform(3, 7))):
        th = r.uniform(0, 6.28); htop = r.uniform(1.5, min(alt * 0.95, 6.5)); z = 0.0
        while z < htop:
            p, d, rr = no_ponto(pts, rs, min(1, (z + 0.5) / (alt + 0.5)))
            fl = forma(th, 0, Vector((0, 0, z)), Vector((math.cos(th), math.sin(th), 0)))
            dirv = Vector((math.cos(th), math.sin(th), 0)); pos = p + dirv * (rr * fl + 0.035)
            tam = r.uniform(0.35, 0.55) * (1.15 - 0.4 * z / max(htop, 0.1)); lado = dirv.cross(Z).normalized()
            cima = (Z + lado * r.gauss(0, 0.3)).normalized(); lado = cima.cross(dirv).normalized()
            cantos = [pos - lado * tam / 2 - cima * tam / 2, pos + lado * tam / 2 - cima * tam / 2, pos + lado * tam / 2 + cima * tam / 2, pos - lado * tam / 2 + cima * tam / 2]
            uvs = [(0.504, 0.504), (0.996, 0.504), (0.996, 0.996), (0.504, 0.996)]
            mb.quad_card(cantos, uvs, [(dirv * 0.8 + Z * 0.2).normalized()] * 4, lin(escala((1, 1, 1), r.uniform(0.75, 1))), 1)
            z += r.uniform(0.16, 0.3); th += r.gauss(0, 0.12)
    ob = mb.objeto(nome, [CASCA, FOLHA])
    ob['copa_r'] = R; ob['tronco_r'] = r0
    return ob


CARVALHO_VELHO = dict(copa_min=4.2, alt=(2.6, 3.8), r=(0.95, 1.3), torto=0.2, musgo=0.8, raizes=(5, 7), flare=1.1, afina=0.5,
    niveis=[dict(n=(4, 6), t=(0.45, 1.0), ang=(45, 78), comp=(8.5, 12.5), r=0.62, torto=0.38, sobe=0.10, cai=0.05, seg=0.5),
            dict(n=(7, 10), t=(0.18, 0.98), ang=(38, 72), comp=(3.4, 5.6), r=0.55, torto=0.36, sobe=0.07, cai=0.10, seg=0.45),
            dict(n=(4, 6), t=(0.25, 1.0), ang=(30, 60), comp=(1.2, 2.2), r=0.5, torto=0.32, sobe=0.12, cai=0.05, seg=0.42)],
    folhas=dict(por_m=1.7, tam=(1.3, 1.9), cartoes=2, tom=(1.0, 0.98, 0.72)), barba=0.6, hera=1.0)
CARVALHO = dict(copa_min=3.4, alt=(5.0, 7.5), r=(0.32, 0.46), torto=0.10, musgo=0.5, raizes=(4, 5), flare=0.8, afina=0.55,
    niveis=[dict(n=(4, 6), t=(0.45, 1.0), ang=(28, 55), comp=(4.5, 6.8), r=0.6, torto=0.25, sobe=0.12, cai=0.03, seg=0.45),
            dict(n=(5, 8), t=(0.2, 0.98), ang=(35, 65), comp=(2.4, 3.6), r=0.55, torto=0.3, sobe=0.08, cai=0.08, seg=0.42),
            dict(n=(3, 5), t=(0.25, 1.0), ang=(30, 60), comp=(1.0, 1.8), r=0.5, torto=0.3, sobe=0.12, cai=0.05, seg=0.4)],
    folhas=dict(por_m=1.3, tam=(1.1, 1.6), cartoes=2, tom=(0.9, 1.0, 0.75)), barba=0.18, hera=0.35)
ARVORETA = dict(alt=(2.6, 3.8), r=(0.07, 0.12), torto=0.08, musgo=0.25, raizes=None, flare=0.4, afina=0.4,
    niveis=[dict(n=(5, 7), t=(0.3, 1.0), ang=(30, 55), comp=(1.8, 2.8), r=0.6, torto=0.25, sobe=0.12, cai=0.05, seg=0.35),
            dict(n=(3, 5), t=(0.25, 1.0), ang=(30, 60), comp=(0.8, 1.3), r=0.5, torto=0.3, sobe=0.1, cai=0.05, seg=0.3)],
    folhas=dict(por_m=1.8, tam=(0.8, 1.1), cartoes=2, tom=(1.0, 1.0, 0.65)), barba=0.0, hera=0.0)
ARBUSTO = dict(alt=(0.25, 0.4), r=(0.05, 0.07), torto=0.1, musgo=0.2, raizes=None, flare=0.2, afina=0.9, incl=0.0,
    niveis=[dict(n=(6, 9), t=(0.7, 1.0), ang=(22, 62), comp=(0.9, 1.6), r=0.8, torto=0.3, sobe=0.1, cai=0.06, seg=0.3),
            dict(n=(3, 5), t=(0.3, 1.0), ang=(30, 60), comp=(0.45, 0.8), r=0.6, torto=0.3, sobe=0.1, cai=0.04, seg=0.25)],
    folhas=dict(por_m=3.0, tam=(0.55, 0.85), cartoes=2, tom=(0.85, 1.0, 0.8)), barba=0.0, hera=0.0)


# ============================================================================ plantas pequenas
def samambaia(nome, sem):
    r = random.Random(sem); mb = Malha(); nf = r.randint(9, 14)
    for k in range(nf):
        az = 2 * math.pi * k / nf + r.gauss(0, 0.2); el = math.radians(r.uniform(48, 78)); L = r.uniform(0.75, 1.25)
        h = Vector((math.cos(az), math.sin(az), 0)); lado = Vector((-h.y, h.x, 0)); queda = math.sin(el) * r.uniform(0.85, 1.15)
        larg = L * 0.62; ns = 7; idx = []
        for i in range(ns + 1):
            s = i / ns; c = h * (L * math.cos(el) * s * 1.05) + Z * (L * math.sin(el) * s - queda * L * s * s) + h * 0.03
            tor = r.gauss(0, 0.08); ld = (lado + Z * tor).normalized(); nn = (Z * 0.65 + h * 0.25 + ld.cross(h) * 0.1).normalized()
            cor = lin(escala(mistura((1, 1, 1), (1.0, 0.92, 0.62), (k % 3 == 0) * 0.5), 0.8 + 0.2 * s))
            a = mb.v(c - ld * larg / 2, nn, (0.004, 0.004 + 0.492 * s), cor); b = mb.v(c + ld * larg / 2, nn, (0.496, 0.004 + 0.492 * s), cor)
            idx.append((a, b))
        for i in range(ns): mb.f((idx[i][0], idx[i][1], idx[i + 1][1], idx[i + 1][0]), 0)
    return mb.objeto(nome, [FOLHA])


def lamina(mb, base, az, alt, curva, larg, cor0, cor1, r):
    h = Vector((math.cos(az), math.sin(az), 0)); lado = Vector((-h.y, h.x, 0)); ns = 3; pts = []
    for i in range(ns + 1):
        s = i / ns; pts.append(base + h * curva * alt * s * s + Z * alt * s * (1 - 0.25 * curva * s))
    nn = (Z * 0.7 + h * 0.3).normalized(); ids = []
    for i, p in enumerate(pts):
        s = i / ns; w = larg * (1 - s) ** 0.8; c = lin(mistura(cor0, cor1, s))
        if i < ns: ids.append((mb.v(p - lado * w / 2, nn, (0, s), c), mb.v(p + lado * w / 2, nn, (1, s), c)))
        else: ids.append((mb.v(p, nn, (0.5, 1), c),))
    for i in range(ns - 1): mb.f((ids[i][0], ids[i][1], ids[i + 1][1], ids[i + 1][0]), 0)
    mb.f((ids[ns - 1][0], ids[ns - 1][1], ids[ns][0]), 0)


def capim(nome, sem, nb=(34, 48), alt=(0.18, 0.45)):
    r = random.Random(sem); mb = Malha()
    for k in range(r.randint(*nb)):
        ang = r.uniform(0, 6.28); rr = 0.22 * r.random() ** 0.6; base = Vector((math.cos(ang) * rr, math.sin(ang) * rr, -0.02))
        seca = r.random() < 0.12
        lamina(mb, base, ang + r.gauss(0, 0.5), r.uniform(*alt), r.uniform(0.2, 0.8), r.uniform(0.018, 0.032),
               (0.20, 0.29, 0.08) if not seca else (0.45, 0.40, 0.22), (0.46, 0.55, 0.18) if not seca else (0.72, 0.64, 0.40), r)
    return mb.objeto(nome, [PLANTA])


def flores(nome, sem, cor):
    r = random.Random(sem); mb = Malha()
    for k in range(7):
        ang = r.uniform(0, 6.28); lamina(mb, Vector((r.gauss(0, 0.06), r.gauss(0, 0.06), -0.02)), ang, r.uniform(0.15, 0.3), 0.5, 0.02, (0.16, 0.24, 0.07), (0.45, 0.55, 0.18), r)
    for k in range(r.randint(6, 10)):
        b = Vector((r.gauss(0, 0.1), r.gauss(0, 0.1), 0)); h = r.uniform(0.14, 0.34); topo = b + Vector((r.gauss(0, 0.03), r.gauss(0, 0.03), h))
        tubo(mb, [b, (b + topo) / 2 + Vector((0.01, 0, 0)), topo], [0.004, 0.0035, 0.003], 3, lambda p, d, i: lin((0.25, 0.38, 0.12)))
        tam = r.uniform(0.022, 0.035); np_ = 5; a0 = r.uniform(0, 6.28); cc = lin(escala(cor, r.uniform(0.85, 1.05)))
        centro = mb.v(topo + Z * 0.004, Z, (0.5, 0.5), lin((0.95, 0.8, 0.3)))
        for j in range(np_):
            a = a0 + 2 * math.pi * j / np_; d = Vector((math.cos(a), math.sin(a), 0.25)); e = Vector((-math.sin(a), math.cos(a), 0)) * tam * 0.45
            q = [topo + e * 0.4, topo + d * tam * 0.6 + e, topo + d * tam, topo + d * tam * 0.6 - e, topo - e * 0.4]
            ii = [centro] + [mb.v(p, Z, (0.5, 0.5), cc) for p in q]
            mb.f((ii[0], ii[1], ii[2], ii[3]), 0); mb.f((ii[0], ii[3], ii[4], ii[5]), 0)
    return mb.objeto(nome, [PLANTA])


def cogumelo(mb, base, h, rc, r, cor_chapeu=(0.70, 0.53, 0.36), incl=None):
    d = (Z + (incl or Vector((r.gauss(0, 0.15), r.gauss(0, 0.15), 0)))).normalized(); topo = base + d * h
    tubo(mb, [base - d * 0.02, base + d * h * 0.5, topo], [rc * 0.22, rc * 0.18, rc * 0.17], 7, lambda p, dd, i: lin((0.90, 0.86, 0.76)))
    T, N, B = quadros([base, topo]); n = 12; aneis = []
    perfil = [(1.0, -0.05), (0.97, 0.12), (0.85, 0.32), (0.6, 0.48), (0.3, 0.56), (0.0, 0.58)]
    for k, (pr, pz) in enumerate(perfil):
        anel = []
        for j in range(n + 1):
            a = 2 * math.pi * j / n; dv = N[1] * math.cos(a) + B[1] * math.sin(a)
            p = topo + dv * rc * pr + d * rc * pz; nn = (dv * pr + d * (1 - pr) * 1.2).normalized()
            c = lin(escala(cor_chapeu, 0.85 + 0.3 * k / len(perfil)))
            anel.append(mb.v(p, nn, (j / n, k / 5), c))
        aneis.append(anel)
    for k in range(len(perfil) - 1):
        for j in range(n): mb.f((aneis[k][j], aneis[k][j + 1], aneis[k + 1][j + 1], aneis[k + 1][j]), 0)
    c = mb.v(topo - d * 0.002, -d, (0.5, 0.5), lin((0.82, 0.74, 0.62)))      # lamelas por baixo
    for j in range(n): mb.f((aneis[0][j + 1], aneis[0][j], c), 0)


def cogumelos(nome, sem):
    r = random.Random(sem); mb = Malha()
    for k in range(r.randint(3, 6)):
        b = Vector((r.gauss(0, 0.07), r.gauss(0, 0.07), -0.01)); s = r.uniform(0.6, 1.2)
        cogumelo(mb, b, 0.09 * s, 0.045 * s, r, cor_chapeu=mistura((0.72, 0.55, 0.38), (0.85, 0.74, 0.58), r.random()))
    return mb.objeto(nome, [PLANTA])


# ============================================================================ pedras e troncos
def uv_caixa(p, n, k=0.7):
    a = max(range(3), key=lambda i: abs(n[i]))
    return (p[1] * k, p[2] * k) if a == 0 else ((p[0] * k, p[2] * k) if a == 1 else (p[0] * k, p[1] * k))


def rocha(nome, sem, raio=1.0, achata=0.62, subdiv=3, musgo=0.7, mb=None, M=None, cor=None):
    r = random.Random(sem); o = Vector((r.uniform(0, 99), r.uniform(0, 99), r.uniform(0, 99)))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    sx, sy = r.uniform(0.85, 1.3), r.uniform(0.75, 1.1)
    for v in bm.verts:
        d = v.co.normalized(); disp = 1 + 0.30 * noise.fractal(d * 1.2 + o, 0.9, 2.0, 4) + 0.07 * noise.noise(d * 5 + o)
        face = abs(noise.noise(d * 0.9 + o * 2)); disp *= 1 - 0.12 * face
        q = Vector((d.x * disp * sx, d.y * disp * sy, d.z * disp * achata))
        if q.z < -0.15: q.z = -0.15 + (q.z + 0.15) * 0.35
        v.co = q * raio
    bm.normal_update(); mb = mb or Malha(); M = M or Matrix.Identity(4); Mn = M.to_3x3().inverted().transposed()
    cor_vert = {}
    for v in bm.verts:
        n = v.normal; mz = musgo * (n.z * 0.9 + 0.1) + 0.35 * noise.noise(v.co * 1.1 + o)
        m = suave(mz, 0.35, 0.7); k = 0.85 + 0.25 * noise.noise(v.co * 2.5 + o)
        cor_vert[v.index] = escala(mistura(cor or PEDRA_VC, PEDRA_MUSGO, m), k)
    for f in bm.faces:
        ii = []
        for v in f.verts:
            p = M @ v.co; ii.append(mb.v(p, (Mn @ v.normal).normalized(), uv_caixa(v.co, f.normal), cor_vert[v.index]))
        mb.f(ii, 0)
    bm.free()
    return mb.objeto(nome, [PEDRA]) if nome else mb


def tronco_caido(nome, sem, comp=5.6, raio=0.38, com_cogumelos=True):
    r = random.Random(sem); mb = Malha(); n = 14
    pts = [Vector((-comp / 2 + comp * i / n, 0.12 * math.sin(i * 0.6), raio * 0.85 + 0.05 * math.sin(i * 0.9))) for i in range(n + 1)]
    rs = [raio * (1 - 0.18 * i / n) for i in range(n + 1)]
    cc = cor_casca(0.75, sem * 0.3); miolo = lin((0.58, 0.42, 0.27))
    forma = lambda th, i, p, d: 1 + 0.08 * noise.noise(p * 2.2 + Vector((sem, 0, 0))) + (0.12 * max(0, math.sin(th * 3)) if i in (0, n) else 0)
    tubo(mb, pts, rs, 16, cc, 0, forma=forma, tampa=(1, miolo), tampa_ini=(1, miolo))
    for k in range(3):                                         # tocos de galho quebrados
        p, d, rr = no_ponto(pts, rs, r.uniform(0.2, 0.85)); dn = gira(d, math.radians(r.uniform(40, 80)), r.uniform(0, 6.28))
        cp, cr = galho(p, dn, r.uniform(0.4, 0.9), rr * 0.35, rr * 0.25, dict(seg=0.2, torto=0.1, sobe=0, cai=0), r, sem + k)
        tubo(mb, cp, cr, 7, cc, 0, tampa=(1, miolo))
    if com_cogumelos:
        for k in range(r.randint(5, 9)):
            t = r.uniform(0.15, 0.6); p, d, rr = no_ponto(pts, rs, t); a = r.uniform(-0.9, 1.6)
            dv = Vector((0, math.cos(a), math.sin(a))); s = r.uniform(0.7, 1.3)
            cogumelo(mb, p + dv * rr * 0.95, 0.1 * s, 0.05 * s, r, incl=dv * 0.3 if a > 1.2 else None)
    return mb.objeto(nome, [CASCA, PLANTA])


def toco(nome, sem):
    r = random.Random(sem); mb = Malha(); h = r.uniform(0.5, 0.9); r0 = r.uniform(0.38, 0.5)
    pts = [Vector((0, 0, -0.3 + (h + 0.3) * i / 6)) for i in range(7)]; rs = [r0] * 7
    forma = lambda th, i, p, d: 1 + math.exp(-max(0, p.z) / 0.3) * 0.5 * max(0, math.cos(5 * th)) ** 2 + (0.1 * max(0, math.sin(th * 4)) if i == 6 else 0)
    tubo(mb, pts, rs, 18, cor_casca(1.0, sem), 0, forma=forma, tampa=(1, lin((0.56, 0.40, 0.25))))
    return mb.objeto(nome, [CASCA, PLANTA])


# ============================================================================ terreno, riacho e trilha
L = 180.0; PASSO = 0.75; NG = int(L / PASSO) + 1
def xs(y): return 13 + 5.5 * math.sin(y / 21 + 0.4) + 2.2 * math.sin(y / 8.5 + 1.3)
Y_PONTE, Y_CASC, Y_POCO = 15.0, 7.5, -1.0
RIO = [Vector((xs(y), y, 0)) for y in np.arange(95, -95.01, -0.5)]
def meia_larg(y): return 1.6 + 0.3 * noise.noise(Vector((0, y / 9, 3.3))) + 0.9 * math.exp(-((y - Y_POCO) / 5.5) ** 2) - 0.4 * math.exp(-((y - Y_PONTE) / 5) ** 2)


def H0(x, y):
    v = 0.03 * y + 1.8 * noise.fractal(Vector((x / 45 + 3.1, y / 45 + 7.7, 0.0)), 1.0, 2.0, 4) + 0.35 * noise.noise(Vector((x / 9, y / 9, 4.2)))
    rr = max(abs(x), abs(y)); return v + 7 * suave(rr, 58, 92)


def catmull(cps, passo=0.5):
    cps = [Vector((c[0], c[1], 0)) for c in cps]; out = []
    for i in range(len(cps) - 1):
        p0, p1, p2, p3 = cps[max(i - 1, 0)], cps[i], cps[i + 1], cps[min(i + 2, len(cps) - 1)]
        n = max(2, int((p2 - p1).length / passo))
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(cps[-1]); return out


# nível da água: segue o chão, só desce para o sul, com o degrau da cascata
hc = np.array([H0(p.x, p.y) for p in RIO]); k_ = 41; hs = np.convolve(np.pad(hc, k_ // 2, mode='edge'), np.ones(k_) / k_, mode='valid')
W = np.zeros_like(hs); W[0] = hs[0]
for i in range(1, len(hs)): W[i] = min(W[i - 1] - 0.004, hs[i])
W -= 1.0
for i, p in enumerate(RIO): W[i] += 0.6 * suave(p.y, Y_CASC - 0.5, Y_CASC + 0.5)
WL = [float(w) for w in W]; LARG = [meia_larg(p.y) for p in RIO]
kd_rio = kdtree.KDTree(len(RIO))
for i, p in enumerate(RIO): kd_rio.insert(p, i)
kd_rio.balance()
def rio_info(x, y):
    p, i, d = kd_rio.find(Vector((x, y, 0))); return d, WL[i], LARG[i], i


# a ponte cruza o riacho na perpendicular
ib = min(range(len(RIO)), key=lambda i: abs(RIO[i].y - Y_PONTE)); PC = RIO[ib]
TAN = (RIO[ib - 4] - RIO[ib + 4]).normalized(); EIXO = Vector((TAN.y, -TAN.x, 0)).normalized()     # eixo da ponte (≈ leste-oeste)
if EIXO.x < 0: EIXO = -EIXO
LB = 7.8; P_OESTE = PC - EIXO * (LB + 1.2); P_LESTE = PC + EIXO * (LB + 1.2)
TRILHAS = [catmull([(-6, -95), (-4, -60), (1, -32), (3, -12), (P_OESTE.x - 4, P_OESTE.y - 4), (P_OESTE.x, P_OESTE.y), (PC.x, PC.y),
                    (P_LESTE.x, P_LESTE.y), (P_LESTE.x + 6, P_LESTE.y + 6), (P_LESTE.x + 12, 45), (P_LESTE.x + 8, 95)]),
           catmull([(3, -12), (-1, 10), (-7, 40), (-12, 95)])]
TR = [p for t in TRILHAS for p in t]
kd_tr = kdtree.KDTree(len(TR))
for i, p in enumerate(TR): kd_tr.insert(p, i)
kd_tr.balance()
def dist_trilha(x, y): return kd_tr.find(Vector((x, y, 0)))[2]
def dist_ponte(x, y):
    q = Vector((x, y, 0)) - PC; a = q.dot(EIXO); b = q.dot(Vector((-EIXO.y, EIXO.x, 0)))
    return max(0, abs(a) - LB), abs(b)


log('relevo')
xsg = np.linspace(-L / 2, L / 2, NG); HT = np.zeros((NG, NG)); DR = np.zeros((NG, NG)); DT = np.zeros((NG, NG)); EB = np.zeros((NG, NG))
for i, y in enumerate(xsg):
    for j, x in enumerate(xsg):
        h = H0(x, y); dt = dist_trilha(x, y); h -= 0.08 * math.exp(-(dt / 1.2) ** 2)
        d, w, wd, _ = rio_info(x, y)
        if d < wd: z = w - 0.15 - 0.5 * (1 - (d / wd) ** 2)
        else:
            e = d - wd; alvo = max(h, w + 0.22 + 0.10 * e); k = suave(e, 0, 3.5); z = lerp(w - 0.15, alvo, k)
        HT[i, j] = z; DR[i, j] = d - wd; DT[i, j] = dt


def chao(x, y):
    fx = min(NG - 1.001, max(0, (x + L / 2) / PASSO)); fy = min(NG - 1.001, max(0, (y + L / 2) / PASSO))
    j, i = int(fx), int(fy); a, b = fx - j, fy - i
    return float(HT[i, j] * (1 - a) * (1 - b) + HT[i, j + 1] * a * (1 - b) + HT[i + 1, j] * (1 - a) * b + HT[i + 1, j + 1] * a * b)


# a ponte: tabuleiro acompanha o chão nas cabeceiras
WB = WL[ib]; Z0 = WB + 0.15
ZE_O = chao(*(PC - EIXO * LB).xy) + 0.08; ZE_L = chao(*(PC + EIXO * LB).xy) + 0.08
for i, y in enumerate(xsg):                                 # rampa suave do chão até as cabeceiras
    for j, x in enumerate(xsg):
        a, b = dist_ponte(x, y)
        if b < 3.2 and 0 < a < 4.0:
            q = Vector((x, y, 0)) - PC; ze = ZE_O if q.dot(EIXO) < 0 else ZE_L
            HT[i, j] = lerp(ze - 0.1, HT[i, j], suave(a, 0.3, 4.0))
log('relevo ok')


# ============================================================================ ponte de pedra em arco
def bloco(mb, cantos, cor, M, Mn, bisel=0.03, musgo_cima=0.6, sem=0):
    bm = bmesh.new(); vs = [bm.verts.new(c) for c in cantos]
    for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    try: bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:], offset=bisel, segments=1, affect='EDGES', clamp_overlap=True)
    except Exception: pass
    bm.normal_update(); o = Vector((sem * 1.3, sem * 0.7, 0))
    for f in bm.faces:
        n = f.normal; ii = []
        for v in f.verts:
            p = M @ v.co; mz = musgo_cima * n.z + 0.4 * noise.noise(p * 1.3 + o) + max(0, (Z0 + 0.6 - p.z)) * 0.5
            c = escala(mistura(cor, PEDRA_MUSGO, suave(mz, 0.45, 0.85)), 0.88 + 0.2 * noise.noise(p * 3 + o))
            ii.append(mb.v(p, (Mn @ n).normalized(), uv_caixa(v.co, n), c))
        mb.f(ii, 0)
    bm.free()


def ponte():
    r = random.Random(4); mb = Malha()
    ang = math.atan2(EIXO.y, EIXO.x); M = Matrix.Translation((PC.x, PC.y, Z0)) @ Matrix.Rotation(ang, 4, 'Z'); Mn = M.to_3x3()
    S, F, TA, B = 7.6, 2.4, 0.55, 2.6
    R = (S * S / 4 + F * F) / (2 * F); ZC = F - R; R2 = R + TA; TS = math.asin(S / 2 / R)
    zt = F + TA + 0.38; zo, zl = ZE_O - Z0, ZE_L - Z0
    def deck(x): ze = zo if x < 0 else zl; return zt - (zt - ze) * min(1, (x / LB) ** 2)
    def intr(x): return ZC + math.sqrt(max(0, R * R - x * x))
    def extr(x): return ZC + math.sqrt(max(0, R2 * R2 - x * x)) if abs(x) < R2 else -9
    def cor_p(): return escala(mistura(PEDRA_VC, sobre((0.55, 0.50, 0.42), 0.55), r.random()), r.uniform(0.72, 1.1))
    # aduelas do arco (a do meio é a chave, mais larga, com HRYZ gravado)
    NV = 23; dth = 2 * TS / NV; fatias = list(range(NV)); k = 0
    while k < NV:
        larg = 2 if k == NV // 2 - 0 and False else 1
        ta, tb = -TS + k * dth, -TS + (k + 1) * dth
        if k == NV // 2 - 1: tb = -TS + (k + 3) * dth; k += 3
        else: k += 1
        chave = (tb - ta) > dth * 1.5
        ext = TA + (0.16 if chave else r.uniform(0, 0.07)); sai = 0.1 if chave else 0.04
        cortes = sorted([-B / 2 - sai, B / 2 + sai] + [r.uniform(-B / 2 + 0.3, B / 2 - 0.3) for _ in range(2)])
        g = 0.012
        for c in range(len(cortes) - 1):
            y0, y1 = cortes[c] + g, cortes[c + 1] - g
            if c not in (0, len(cortes) - 2): y0, y1 = cortes[c] + g, cortes[c + 1] - g
            yy0 = y0 if c > 0 else -B / 2 - sai; yy1 = y1 if c < len(cortes) - 2 else B / 2 + sai
            def pp(th, rr, y): return Vector((rr * math.sin(th), y, ZC + rr * math.cos(th)))
            a_, b_ = ta + 0.006, tb - 0.006
            cantos = [pp(a_, R, yy0), pp(b_, R, yy0), pp(b_, R, yy1), pp(a_, R, yy1),
                      pp(a_, R + ext, yy0), pp(b_, R + ext, yy0), pp(b_, R + ext, yy1), pp(a_, R + ext, yy1)]
            bloco(mb, cantos, cor_p(), M, Mn, 0.035, sem=k * 3 + c)
        if chave: CHAVE = (0.0, -B / 2 - sai, ZC + R + ext * 0.52)
    # paredes de cada face (pedras em fiadas desencontradas)
    for lado in (-1, 1):
        yf = lado * B / 2; z = -1.7
        while z < zt:
            hrow = r.uniform(0.30, 0.42); x = -LB + r.uniform(-0.4, 0)
            while x < LB:
                cl = r.uniform(0.45, 0.85); x0, x1 = x, min(LB, x + cl); xc = (x0 + x1) / 2; x = x1 + 0.025
                zb, ztop = z, z + hrow
                t0, t1 = min(ztop, deck(x0)), min(ztop, deck(x1))
                if min(t0, t1) - zb < 0.1: continue
                if zb < 0 and abs(xc) < S / 2 + 0.05: continue
                if zb >= -0.05 and any(abs(xx) < S / 2 and zb < intr(xx) + 0.02 for xx in (x0, xc, x1)): continue
                if all(abs(xx) < R2 and zb > intr(xx) and t0 < extr(xx) for xx in (x0, x1)): continue
                esp = r.uniform(0.32, 0.45); sai = r.uniform(-0.01, 0.02)
                yo, yi = yf + lado * sai, yf - lado * esp
                cantos = [Vector((x0, yo, zb)), Vector((x1, yo, zb)), Vector((x1, yi, zb)), Vector((x0, yi, zb)),
                          Vector((x0, yo, t0)), Vector((x1, yo, t1)), Vector((x1, yi, t1)), Vector((x0, yi, t0))]
                if lado > 0: cantos = [cantos[i] for i in (3, 2, 1, 0, 7, 6, 5, 4)]
                bloco(mb, cantos, cor_p(), M, Mn, 0.03, sem=int(x * 10 + z * 7))
            z += hrow + 0.02
        # parapeito: 2 fiadas + capa, com falhas
        x = -LB + 0.3
        while x < LB - 0.3:
            cl = r.uniform(0.5, 0.9); x0, x1 = x, min(LB - 0.3, x + cl); x = x1 + 0.03
            for fi, (h0, h1, esp) in enumerate([(0.0, 0.3, 0.42), (0.32, 0.6, 0.42), (0.62, 0.78, 0.5)]):
                if fi == 2 and r.random() < 0.08: break
                if fi == 1 and r.random() < 0.03: break
                d0, d1 = deck(x0), deck(x1); so = 0.04 if fi == 2 else 0.0
                yo, yi = yf + lado * so, yf - lado * esp
                cantos = [Vector((x0, yo, d0 + h0)), Vector((x1, yo, d1 + h0)), Vector((x1, yi, d1 + h0)), Vector((x0, yi, d0 + h0)),
                          Vector((x0, yo, d0 + h1)), Vector((x1, yo, d1 + h1)), Vector((x1, yi, d1 + h1)), Vector((x0, yi, d0 + h1))]
                if lado > 0: cantos = [cantos[i] for i in (3, 2, 1, 0, 7, 6, 5, 4)]
                bloco(mb, cantos, cor_p(), M, Mn, 0.035, musgo_cima=0.9, sem=int(x * 13 + fi))
    # calçamento do tabuleiro
    x = -LB
    while x < LB:
        cl = r.uniform(0.38, 0.6); x0, x1 = x, min(LB, x + cl); x = x1 + 0.025
        cortes = sorted([-B / 2 + 0.42, B / 2 - 0.42] + [r.uniform(-0.5, 0.5)])
        for c in range(len(cortes) - 1):
            y0, y1 = cortes[c] + 0.012, cortes[c + 1] - 0.012; d0, d1 = deck(x0) + 0.03, deck(x1) + 0.03
            cantos = [Vector((x0, y0, d0 - 0.22)), Vector((x1, y0, d1 - 0.22)), Vector((x1, y1, d1 - 0.22)), Vector((x0, y1, d0 - 0.22)),
                      Vector((x0, y0, d0)), Vector((x1, y0, d1)), Vector((x1, y1, d1)), Vector((x0, y1, d0))]
            cantos = [cantos[i] for i in (3, 2, 1, 0, 7, 6, 5, 4)]
            bloco(mb, cantos, escala(cor_p(), 1.05), M, Mn, 0.03, musgo_cima=0.3, sem=int(x * 17 + c))
    # HRYZ em relevo na chave do arco (face sul, lida da trilha)
    cu = bpy.data.curves.new('HRYZ', 'FONT'); cu.body = 'HRYZ'; cu.size = 0.17; cu.extrude = 0.006; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    to = bpy.data.objects.new('HRYZ', cu); cena.collection.objects.link(to); dg = bpy.context.evaluated_depsgraph_get()
    tm = to.evaluated_get(dg).to_mesh(); Mt = Matrix.Translation(CHAVE) @ Matrix.Translation((0, -0.008, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    for pl in tm.polygons:
        n = (Mn @ (Mt.to_3x3() @ pl.normal)).normalized(); ii = []
        for vi in pl.vertices:
            p = M @ (Mt @ tm.vertices[vi].co); ii.append(mb.v(p, n, (0, 0), escala(PEDRA_VC, 0.42)))
        mb.f(ii, 0)
    to.to_mesh_clear(); bpy.data.objects.remove(to)
    # hera: cortinas que descem do parapeito e do arco
    for k in range(34):
        lado = r.choice((-1, 1)); x0 = r.uniform(-LB + 0.8, LB - 0.8); topo = deck(x0) + 0.78 if r.random() < 0.7 else extr(x0) + 0.05
        comp = r.uniform(0.8, 2.6); z = topo; xx = x0
        while z > topo - comp:
            for c in range(2):
                tam = r.uniform(0.32, 0.5); px = xx + r.gauss(0, 0.18); pz = z + r.gauss(0, 0.06)
                yfc = lado * (B / 2 + (0.12 if abs(px) < S / 2 + 0.3 and pz < zt - 0.4 else 0.05))
                if abs(px) < S / 2 and pz < intr(px): continue
                nn = Vector((0, lado, 0.15)).normalized(); e = Vector((1, 0, 0)); u = Vector((0, 0, 1))
                rot = Matrix.Rotation(r.gauss(0, 0.5), 3, Vector((0, 1, 0)))
                e, u = rot @ e, rot @ u; c0 = Vector((px, yfc, pz))
                cantos = [c0 - e * tam / 2 - u * tam / 2, c0 + e * tam / 2 - u * tam / 2, c0 + e * tam / 2 + u * tam / 2, c0 - e * tam / 2 + u * tam / 2]
                if lado < 0: cantos = cantos[::-1]
                uvs = [(0.504, 0.504), (0.996, 0.504), (0.996, 0.996), (0.504, 0.996)]
                if lado < 0: uvs = uvs[::-1]
                mb.quad_card([M @ q for q in cantos], uvs, [(Mn @ nn).normalized()] * 4, lin(escala((1, 1, 1), r.uniform(0.7, 1.0))), 1)
            z -= r.uniform(0.12, 0.22); xx += r.gauss(0, 0.05)
    return mb.objeto('Ponte', [PEDRA, FOLHA])


# ============================================================================ montagem
log('protótipos')
PROTOS = {}
def proto(ob): ob.location = (0, 0, 0); PROTOS[ob.name] = ob; return ob
for i in range(3): proto(arvore(f'CarvalhoAntigo{i}', CARVALHO_VELHO, 10 + i))
for i in range(3): proto(arvore(f'Carvalho{i}', CARVALHO, 20 + i))
for i in range(2): proto(arvore(f'Arvoreta{i}', ARVORETA, 30 + i))
for i in range(3): proto(arvore(f'Arbusto{i}', ARBUSTO, 40 + i))
log('árvores ok')
for i in range(3): proto(samambaia(f'Samambaia{i}', 50 + i))
for i in range(3): proto(capim(f'Capim{i}', 60 + i))
proto(capim('CapimAlto', 64, nb=(26, 34), alt=(0.5, 0.95)))
for i, c in enumerate([(0.70, 0.56, 0.90), (0.96, 0.95, 0.90), (0.98, 0.84, 0.32)]): proto(flores(f'Flores{i}', 70 + i, c))
for i in range(2): proto(cogumelos(f'Cogumelos{i}', 80 + i))
for i in range(5): proto(rocha(f'Rocha{i}', 90 + i, raio=1.0, achata=0.6 + 0.1 * (i % 3), musgo=0.6))
for i in range(3): proto(rocha(f'Seixo{i}', 95 + i, raio=0.2, achata=0.55, subdiv=2, musgo=0.25))
proto(rocha('Laje0', 99, raio=0.45, achata=0.22, subdiv=2, musgo=0.2, cor=sobre((0.6, 0.57, 0.52), 0.55)))
proto(tronco_caido('TroncoCaido0', 101)); proto(tronco_caido('TroncoCaido1', 102, comp=4.2, raio=0.3, com_cogumelos=False))
for i in range(2): proto(toco(f'Toco{i}', 110 + i))
log('protótipos ok', len(PROTOS))

# ---------------------------------------------------------------------------- onde vai cada coisa
ROT_INST = random.Random(670)                               # giro das instâncias sem gerador próprio (antes usava o random global: cada execução saía diferente)
INST = {k: [] for k in PROTOS}
def poe(nome, x, y, z=None, rot=None, s=1.0, r=None):
    INST[nome].append((x, y, chao(x, y) if z is None else z, (r or ROT_INST).uniform(0, 6.283) if rot is None else rot, s))

CAMS = {'trilha': ((1.2, -30.5, 1.65), (9.0, 12.0, 4.2), 22), 'riacho': ((xs(Y_POCO - 7) - 0.5, Y_POCO - 7.0, 0.9), (PC.x - 1.0, Y_PONTE, 2.0), 24),
        'ponte': ((xs(0.5) - 4.0, 0.5, 1.5), (PC.x - 1.0, PC.y, 2.3), 20), 'carvalho': ((0.5, 3.5, 1.3), (-8.0, 14.0, 3.2), 22)}
for k, (p, a, ln) in CAMS.items():
    CAMS[k] = ((p[0], p[1], chao(p[0], p[1]) + p[2]), (a[0], a[1], chao(a[0], a[1]) + a[2]), ln)
def na_vista(x, y, rt):
    for p, a, ln in CAMS.values():
        if p[2] - chao(p[0], p[1]) > 10: continue
        P0 = Vector((p[0], p[1], 0)); d = Vector((a[0] - p[0], a[1] - p[1], 0)).normalized(); q = Vector((x, y, 0)) - P0
        t = q.dot(d); dist = min(30.0, (Vector((a[0], a[1], 0)) - P0).length)
        if -1.5 < t < dist and (q - d * t).length < 1.2 + rt + t * 0.12: return True
    return False
rng = random.Random(2024)
ARV = []                                                    # (x, y, raio de exclusão, raio de copa)
def livre(x, y, rex, extra=0, rt=None):
    if abs(x) > 88 or abs(y) > 88: return False
    rt = rex * 0.35 if rt is None else rt; d, w, wd, _ = rio_info(x, y)
    if na_vista(x, y, rt): return False
    if d < wd + 0.8 + rt or dist_trilha(x, y) < 1.6 + rt: return False
    a, b = dist_ponte(x, y)
    if a < 2.0 and b < 3.5 + rt: return False
    gx, gy = int((x + 100) // 8), int((y + 100) // 8)
    for cx in range(gx - 2, gx + 3):
        for cy in range(gy - 2, gy + 3):
            for (ax, ay, ar, _) in GRADE.get((cx, cy), ()):
                if (ax - x) ** 2 + (ay - y) ** 2 < (ar + rex + extra) ** 2: return False
    return True
GRADE = {}
def nova_arv(a):
    ARV.append(a); GRADE.setdefault((int((a[0] + 100) // 8), int((a[1] + 100) // 8)), []).append(a)
VISTAS_CAM = {}

# heróis da composição (como numa locação: escolhidos a dedo)
HEROIS = [('CarvalhoAntigo0', -9.5, -12.0, 0.4, 1.1), ('CarvalhoAntigo2', 16.5, -18.0, 2.0, 1.1), ('CarvalhoAntigo1', PC.x + 9.5, PC.y - 6.0, 2.6, 1.0),
          ('CarvalhoAntigo2', -8.0, 14.0, 1.2, 1.1), ('CarvalhoAntigo1', 4.0, 30.0, 4.0, 0.95)]
for nome, x, y, rot, s in HEROIS:
    poe(nome, x, y, chao(x, y), rot, s); nova_arv((x, y, 4.6 * s, PROTOS[nome]['copa_r'] * s))
for nome_t, n, rex, smin, smax in [('CarvalhoAntigo', 170, 4.6, 0.85, 1.15), ('Carvalho', 380, 2.6, 0.85, 1.2), ('Arvoreta', 220, 1.3, 0.8, 1.2), ('Arbusto', 700, 0.9, 0.7, 1.3)]:
    vari = [k for k in PROTOS if k.startswith(nome_t) and k[len(nome_t):].isdigit()]; tent = 0; feitos = 0
    while feitos < n and tent < n * 40:
        tent += 1; x, y = rng.uniform(-88, 88), rng.uniform(-88, 88); s = rng.uniform(smin, smax)
        if not livre(x, y, rex * s, 0.0 if nome_t != 'Arbusto' else -0.3): continue
        nm = rng.choice(vari); poe(nm, x, y, s=s, r=rng); nova_arv((x, y, rex * s, PROTOS[nm]['copa_r'] * s)); feitos += 1
    log(nome_t, feitos)
kd_arv = kdtree.KDTree(len(ARV))
for i, a in enumerate(ARV): kd_arv.insert(Vector((a[0], a[1], 0)), i)
kd_arv.balance()
def _sombra(x, y):
    s = 0.0
    for (p, i, d) in sorted(kd_arv.find_range(Vector((x, y, 0)), 14), key=lambda t: t[1]):   # ordem fixa: a soma em ordem variável mudava o último bit e o sorteio desandava
        cr = ARV[i][3]; s += math.exp(-(d / max(2.5, cr * 0.8)) ** 2)
    return min(1.0, s)
SOMB = np.array([[_sombra(x, y) for x in np.arange(-90, 91, 2.0)] for y in np.arange(-90, 91, 2.0)])   # grade de 2 m
def sombra(x, y):
    fx = min(89.999, max(0, (x + 90) / 2)); fy = min(89.999, max(0, (y + 90) / 2)); j, i = int(fx), int(fy); a, b = fx - j, fy - i
    return float(SOMB[i, j] * (1 - a) * (1 - b) + SOMB[i, j + 1] * a * (1 - b) + SOMB[i + 1, j] * (1 - a) * b + SOMB[i + 1, j + 1] * a * b)


def espalha(nomes, n, prob, smin, smax, z_off=0.0):
    feitos = 0
    for k in range(n):
        x, y = rng.uniform(-88, 88), rng.uniform(-88, 88); p = prob(x, y)
        if p <= 0 or rng.random() > p: continue
        poe(rng.choice(nomes), x, y, chao(x, y) + z_off, s=rng.uniform(smin, smax), r=rng); feitos += 1
    return feitos


def p_capim(x, y):
    d, w, wd, _ = rio_info(x, y); dt = dist_trilha(x, y)
    if d < wd + 0.1 or dt < 0.55: return 0
    return 0.12 + 0.75 * math.exp(-((dt - 2.2) / 1.6) ** 2) + 0.6 * math.exp(-((d - wd - 1.2) / 1.5) ** 2) + 0.35 * (1 - sombra(x, y))
def p_samambaia(x, y):
    d, w, wd, _ = rio_info(x, y); dt = dist_trilha(x, y)
    if d < wd + 0.4 or dt < 1.3: return 0
    a, b = dist_ponte(x, y)
    return 0.08 + 0.7 * sombra(x, y) * (0.5 + 0.5 * noise.noise(Vector((x / 9, y / 9, 1)))) + 0.5 * math.exp(-((d - wd - 1.6) / 1.4) ** 2) + 0.5 * math.exp(-((dt - 2.6) / 1.0) ** 2) * (dt > 1.8)
def p_flor(x, y):
    d, w, wd, _ = rio_info(x, y); dt = dist_trilha(x, y)
    if d < wd + 0.3 or dt < 1.0: return 0
    return (0.6 * math.exp(-((dt - 1.9) / 1.2) ** 2) + 0.3 * (1 - sombra(x, y))) * (0.45 + 0.55 * suave(noise.noise(Vector((x / 6, y / 6, 7))), -0.3, 0.4))

log('chão: capim, samambaias, flores')
log('capim', espalha(['Capim0', 'Capim1', 'Capim2'], 240000, p_capim, 0.7, 1.3))
log('capim alto', espalha(['CapimAlto'], 9000, lambda x, y: p_capim(x, y) * 0.6, 0.7, 1.2))
log('samambaias', espalha(['Samambaia0', 'Samambaia1', 'Samambaia2'], 40000, p_samambaia, 0.65, 1.35))
log('flores', espalha(['Flores0', 'Flores1', 'Flores2'], 12000, p_flor, 0.8, 1.3))

# pedras: margens do riacho, cascata, poço, trilha e soltas
for i, p in enumerate(RIO):
    if i % 2: continue
    for lado in (-1, 1):
        if rng.random() < 0.45:
            tg = (RIO[max(0, i - 1)] - RIO[min(len(RIO) - 1, i + 1)]).normalized(); nrm = Vector((-tg.y, tg.x, 0))
            q = p + nrm * lado * (LARG[i] + rng.uniform(-0.6, 0.8)); s = rng.uniform(0.25, 0.75)
            poe(f'Rocha{rng.randint(0, 4)}', q.x, q.y, chao(q.x, q.y) - 0.25 * s, s=s, r=rng)
        if rng.random() < 0.9:
            q = p + Vector((rng.gauss(0, LARG[i] * 0.5), rng.gauss(0, 0.4), 0)); poe(f'Seixo{rng.randint(0, 2)}', q.x, q.y, chao(q.x, q.y) - 0.04, s=rng.uniform(0.5, 1.6), r=rng)
ic = min(range(len(RIO)), key=lambda i: abs(RIO[i].y - Y_CASC)); tg = (RIO[ic - 2] - RIO[ic + 2]).normalized(); nrm = Vector((-tg.y, tg.x, 0))
for k in range(9):                                          # soleira da cascata
    q = RIO[ic] + nrm * (-LARG[ic] * 1.1 + 2.2 * LARG[ic] * k / 8) - tg * 0.4; s = rng.uniform(0.35, 0.6) if k not in (3, 5) else 0.25
    poe(f'Rocha{rng.randint(0, 4)}', q.x, q.y, WL[ic] - 0.55 * s - 0.05, s=s, r=rng)
for k in range(14):                                          # pedras grandes musgosas perto da trilha e do riacho
    for _ in range(50):
        x, y = rng.uniform(-30, 40), rng.uniform(-40, 40); d, w, wd, _ = rio_info(x, y)
        if (wd + 0.8 < d < wd + 4.5 or 2.0 < dist_trilha(x, y) < 5) and livre(x, y, 0.8):
            s = rng.uniform(0.6, 1.3); poe(f'Rocha{rng.randint(0, 4)}', x, y, chao(x, y) - 0.3 * s, s=s, r=rng); break
log('pedras soltas', espalha([f'Rocha{i}' for i in range(5)], 6000, lambda x, y: 0.05 * (rio_info(x, y)[0] > rio_info(x, y)[2] + 1) * (dist_trilha(x, y) > 2), 0.3, 1.2, -0.15))
for p in TRILHAS[0][::3] + TRILHAS[1][::3]:                  # lajes da trilha
    if rng.random() < 0.55:
        q = p + Vector((rng.gauss(0, 0.5), rng.gauss(0, 0.5), 0)); a, b = dist_ponte(q.x, q.y)
        if a > 0.3 and rio_info(q.x, q.y)[0] > rio_info(q.x, q.y)[2] + 0.5: poe('Laje0', q.x, q.y, chao(q.x, q.y) - 0.03, s=rng.uniform(0.6, 1.2), r=rng)
# troncos caídos, tocos e cogumelos (o principal fica à esquerda da trilha, perto da câmera)
poe('TroncoCaido0', -4.6, -21.0, chao(-4.6, -21.0) - 0.05, 1.3, 1.0)
for nome, n in [('TroncoCaido0', 6), ('TroncoCaido1', 10), ('Toco0', 8), ('Toco1', 8)]:
    k = 0
    while k < n:
        x, y = rng.uniform(-80, 80), rng.uniform(-80, 80)
        if livre(x, y, 2.5): poe(nome, x, y, chao(x, y) - 0.08, s=rng.uniform(0.85, 1.15), r=rng); k += 1
for (ax, ay, ar, cr) in ARV[:200]:
    if rng.random() < 0.35:
        a = rng.uniform(0, 6.28); poe(f'Cogumelos{rng.randint(0, 1)}', ax + math.cos(a) * ar * 0.25, ay + math.sin(a) * ar * 0.25, s=rng.uniform(0.8, 1.3), r=rng)
log('instâncias', sum(len(v) for v in INST.values()))

# ---------------------------------------------------------------------------- terreno (malha + cores)
log('terreno')
mb = Malha(); idx = np.zeros((NG, NG), dtype=np.int64)
GRAMA1, GRAMA2 = sobre((0.33, 0.42, 0.14), 0.6), sobre((0.45, 0.48, 0.18), 0.6); FOLHICO = sobre((0.40, 0.33, 0.22), 0.6)
MUSGO_S = sobre((0.30, 0.40, 0.11), 0.6); TERRA = sobre((0.52, 0.42, 0.29), 0.6); LEITO = sobre((0.42, 0.37, 0.29), 0.6); MOLHADO = sobre((0.25, 0.22, 0.16), 0.6)
for i, y in enumerate(xsg):
    for j, x in enumerate(xsg):
        z = HT[i, j]
        gx = (HT[i, min(NG - 1, j + 1)] - HT[i, max(0, j - 1)]) / (2 * PASSO); gy = (HT[min(NG - 1, i + 1), j] - HT[max(0, i - 1), j]) / (2 * PASSO)
        n = Vector((-gx, -gy, 1)).normalized(); v = Vector((x, y, 0))
        c = mistura(GRAMA1, GRAMA2, suave(noise.noise(v / 7 + Vector((0, 0, 2))), -0.4, 0.6))
        c = mistura(c, MUSGO_S, 0.6 * suave(noise.noise(v / 4 + Vector((0, 0, 5))), 0.1, 0.6))
        c = mistura(c, FOLHICO, 0.85 * suave(sombra(x, y) + 0.25 * noise.noise(v / 3), 0.25, 0.85))
        dt = DT[i, j] + 0.35 * noise.noise(v / 1.5 + Vector((0, 0, 9)))
        c = mistura(c, TERRA, 1 - suave(dt, 0.35, 1.05))
        e = DR[i, j]; c = mistura(c, MOLHADO, 1 - suave(e, 0.2, 1.4)); c = mistura(c, LEITO, 1 - suave(e, -0.4, 0.1))
        idx[i, j] = mb.v((x, y, z), n, (x / 3.0, y / 3.0), c)
for i in range(NG - 1):
    for j in range(NG - 1): mb.f((idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j]), 0)
TERRENO = mb.objeto('Terreno', [SOLO])

# água: fita que segue o riacho (degrau na cascata)
mb = Malha(); fil = []
for i, p in enumerate(RIO):
    tg = (RIO[max(0, i - 1)] - RIO[min(len(RIO) - 1, i + 1)]).normalized(); nrm = Vector((-tg.y, tg.x, 0)); w = LARG[i] + 1.6
    espuma = math.exp(-((p.y - Y_CASC + 0.8) / 1.4) ** 2)
    c = lin(mistura((1, 1, 1), (1, 1, 1), espuma)); c = (espuma, espuma, espuma)
    fil.append([mb.v(p + nrm * w * k + Z * WL[i], Z, (k * w / 4 + 0.5, p.y / 4), c) for k in (-1, -0.5, 0, 0.5, 1)])
for i in range(len(RIO) - 1):
    for k in range(4): mb.f((fil[i][k + 1], fil[i + 1][k + 1], fil[i + 1][k], fil[i][k]), 0)   # face para cima
AGUA_OB = mb.objeto('Agua', [AGUA])
log('ponte')
PONTE = ponte()
log('ponte ok')

# ============================================================================ exportar para o Three.js
def exportar(objs, arq):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    caminho = os.path.join(SAIDA_GLB, arq)
    bpy.ops.export_scene.gltf(filepath=caminho, use_selection=True, export_format='GLB', export_image_format='AUTO',
                              export_jpeg_quality=86, export_apply=True, export_yup=True, export_texcoords=True,
                              export_normals=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    log(f'GLB {arq}: {os.path.getsize(caminho) / 1e6:.1f} MB')

os.makedirs(SAIDA_GLB, exist_ok=True)
exportar(list(PROTOS.values()), 'floresta_plantas.glb')
exportar([TERRENO, AGUA_OB, PONTE], 'floresta_cena.glb')
SOL_AZ, SOL_EL = math.radians(-28), math.radians(36)            # sol baixo, de trás e à esquerda de quem anda na trilha
SOL = Vector((math.cos(SOL_EL) * math.sin(SOL_AZ), math.cos(SOL_EL) * math.cos(SOL_AZ), math.sin(SOL_EL)))
three = lambda v: [round(v[0], 3), round(v[2], 3), round(-v[1], 3)]
meta = {'L': L, 'sol': three(SOL), 'agua_ponte': round(WB, 3), 'ponte': three(PC), 'cameras': {k: {'pos': three(p), 'alvo': three(a), 'lente_mm': ln} for k, (p, a, ln) in CAMS.items()},
        'trilhas': [[three((p.x, p.y, chao(p.x, p.y)))[0::2] for p in t[::4]] for t in TRILHAS],
        'instancias': {k: [[round(x, 2), round(z, 2), round(-y, 2), round(rz, 3), round(s, 3)] for (x, y, z, rz, s) in v] for k, v in INST.items() if v}}
json.dump(meta, open(os.path.join(SAIDA_GLB, 'floresta_instancias.json'), 'w'), separators=(',', ':'))
log('json ok', {k: len(v) for k, v in INST.items()})

# ============================================================================ prévias em Cycles
def preparar_render():
    """só para o Cycles: cor de vértice multiplicando a textura, folha translúcida, verso com a mesma normal, água ondulada"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); Lk = nt.links
        if not b or m.name == 'Agua': continue
        vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        t = nt.nodes.get('Cor')
        if t: Lk.new(t.outputs['Color'], mx.inputs[6])
        else: mx.inputs[6].default_value = (1, 1, 1, 1)
        Lk.new(vc.outputs['Color'], mx.inputs[7]); Lk.new(mx.outputs[2], b.inputs['Base Color'])
        if m.name in ('Folhagem', 'Planta'):
            geo = nt.nodes.new('ShaderNodeNewGeometry'); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'
            fl = nt.nodes.new('ShaderNodeMath'); fl.operation = 'MULTIPLY_ADD'; fl.inputs[1].default_value = -2; fl.inputs[2].default_value = 1
            Lk.new(geo.outputs['Backfacing'], fl.inputs[0]); Lk.new(geo.outputs['Normal'], vm.inputs[0]); Lk.new(fl.outputs[0], vm.inputs['Scale'])
            Lk.new(vm.outputs[0], b.inputs['Normal'])
            out = nt.nodes['Material Output']; tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); Lk.new(mx.outputs[2], tl.inputs['Color'])
            mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = 0.35 if m.name == 'Folhagem' else 0.25
            Lk.new(b.outputs[0], mix.inputs[1]); Lk.new(tl.outputs[0], mix.inputs[2])
            if t:                                                   # recorte também na translucidez
                tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx2 = nt.nodes.new('ShaderNodeMixShader')
                rnd = [n for n in nt.nodes if n.type == 'MATH' and n.operation == 'ROUND'][0]
                Lk.new(rnd.outputs[0], mx2.inputs[0]); Lk.new(tr.outputs[0], mx2.inputs[1]); Lk.new(mix.outputs[0], mx2.inputs[2])
                Lk.new(mx2.outputs[0], out.inputs['Surface'])
            else: Lk.new(mix.outputs[0], out.inputs['Surface'])
    nt = AGUA.node_tree; b = nt.nodes['Principled BSDF']; Lk = nt.links
    tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 3.0; tx.inputs['Detail'].default_value = 6
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0.35, 1); co = nt.nodes.new('ShaderNodeTexCoord')
    Lk.new(co.outputs['Object'], mp.inputs[0]); Lk.new(mp.outputs[0], tx.inputs[0])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; Lk.new(tx.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs[0], b.inputs['Normal'])
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'                  # espuma da cascata
    em = nt.nodes.new('ShaderNodeBsdfDiffuse'); em.inputs['Color'].default_value = (0.9, 0.92, 0.9, 1)
    mix = nt.nodes.new('ShaderNodeMixShader'); sep = nt.nodes.new('ShaderNodeSeparateColor')
    Lk.new(vc.outputs['Color'], sep.inputs[0]); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'
    Lk.new(sep.outputs[0], mt.inputs[0]); Lk.new(tx.outputs['Fac'], mt.inputs[1])
    Lk.new(mt.outputs[0], mix.inputs[0]); Lk.new(b.outputs[0], mix.inputs[1]); Lk.new(em.outputs[0], mix.inputs[2])
    Lk.new(mix.outputs[0], nt.nodes['Material Output'].inputs['Surface'])


def grupo_instancias():
    ng = bpy.data.node_groups.new('Instanciar', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    so = ng.interface.new_socket('Objeto', in_out='INPUT', socket_type='NodeSocketObject')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N_ = ng.nodes; Lk = ng.links; gi = N_.new('NodeGroupInput'); go = N_.new('NodeGroupOutput')
    oi = N_.new('GeometryNodeObjectInfo'); oi.transform_space = 'ORIGINAL'; oi.inputs['As Instance'].default_value = True
    iop = N_.new('GeometryNodeInstanceOnPoints')
    ar = N_.new('GeometryNodeInputNamedAttribute'); ar.data_type = 'FLOAT_VECTOR'; ar.inputs['Name'].default_value = 'rot'
    ae = N_.new('GeometryNodeInputNamedAttribute'); ae.data_type = 'FLOAT'; ae.inputs['Name'].default_value = 'esc'
    e2r = N_.new('FunctionNodeEulerToRotation')
    Lk.new(gi.outputs[0], iop.inputs['Points']); Lk.new(gi.outputs[1], oi.inputs['Object']); Lk.new(oi.outputs['Geometry'], iop.inputs['Instance'])
    Lk.new(ar.outputs['Attribute'], e2r.inputs[0]); Lk.new(e2r.outputs[0], iop.inputs['Rotation']); Lk.new(ae.outputs['Attribute'], iop.inputs['Scale'])
    Lk.new(iop.outputs['Instances'], go.inputs[0]); return ng, so.identifier


if SAIDA_R or BLEND:
    preparar_render(); ng, sid = grupo_instancias()

    def instancias(vista=None):
        """pontos das instâncias; com uma vista, só o que a câmera (ou a sombra) pode ver: no Eevee sem GPU
        cada amostra redesenha toda a geometria, então cortar o resto deixa o render várias vezes mais rápido"""
        for o in [o for o in cena.objects if o.name.startswith('inst_')]:
            me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        if vista:
            p, a, ln = vista; cp = Vector(p); fw = (Vector(a) - cp); fw.z = 0; fw.normalize()
            meia = math.atan(18 / ln) + math.radians(40)            # meio campo horizontal + folga p/ sombras vindas de fora
        for nome, lista in INST.items():
            if vista:
                grande = nome.startswith(('Carvalho', 'Arvoreta'))
                lim = 170 if grande else 60
                def ve(x, y):
                    d = Vector((x - cp.x, y - cp.y, 0)); n = d.length
                    if n < (14 if grande else 4): return True
                    return n < lim and d.normalized().dot(fw) > math.cos(meia)
                lista = [t for t in lista if ve(t[0], t[1])]
            if not lista: continue
            me = bpy.data.meshes.new('pts_' + nome); me.from_pydata([(x, y, z) for (x, y, z, rz, s) in lista], [], [])
            a = me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for (x, y, z, rz, s) in lista for c in (0, 0, rz)])
            e = me.attributes.new('esc', 'FLOAT', 'POINT'); e.data.foreach_set('value', [s for (x, y, z, rz, s) in lista])
            ob = bpy.data.objects.new('inst_' + nome, me); cena.collection.objects.link(ob)
            md = ob.modifiers.new('inst', 'NODES'); md.node_group = ng; md[sid] = PROTOS[nome]
    instancias()
    for o in PROTOS.values(): o.hide_render = True
    w = bpy.data.worlds.new('Ceu'); cena.world = w; w.use_nodes = True; nt = w.node_tree
    sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_disc = False; sky.sun_elevation = SOL_EL
    sky.sun_rotation = math.atan2(SOL.x, SOL.y) + math.pi / 2; sky.air_density = 1.2; sky.dust_density = 2.5
    nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = 0.5
    sol = bpy.data.objects.new('Sol', bpy.data.lights.new('Sol', 'SUN')); cena.collection.objects.link(sol)
    sol.data.energy = 11.0; sol.data.angle = math.radians(1.5); sol.data.color = (1.0, 0.82, 0.58)
    sol.rotation_euler = (-SOL).to_track_quat('-Z', 'Y').to_euler()
    if VOLUME:                                               # névoa só perto da câmera: raios de sol entre as copas
        bpy.ops.mesh.primitive_cube_add(size=1, location=(8, -8, 12)); vol = bpy.context.object; vol.name = 'Nevoa'; vol.scale = (110, 110, 34)
        mv = bpy.data.materials.new('Nevoa'); mv.use_nodes = True; nt = mv.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
        pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = 0.0065; pv.inputs['Anisotropy'].default_value = 0.8
        pv.inputs['Color'].default_value = (1.0, 0.9, 0.72, 1); nt.links.new(pv.outputs[0], nt.nodes['Material Output'].inputs['Volume']); vol.data.materials.append(mv)
    rv = random.Random(7)                                    # vaga-lumes
    for k in range(45):
        x, y = rv.uniform(-6, PC.x + 6), rv.uniform(-26, PC.y + 6); z = chao(x, y) + rv.uniform(0.4, 2.6)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, segments=8, ring_count=4, location=(x, y, z)); vg = bpy.context.object
        if k == 0:
            mg = bpy.data.materials.new('VagaLume'); mg.use_nodes = True; nt = mg.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
            emi = nt.nodes.new('ShaderNodeEmission'); emi.inputs['Color'].default_value = (1.0, 0.85, 0.35, 1); emi.inputs['Strength'].default_value = 60
            nt.links.new(emi.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
        vg.data.materials.append(mg); vg.visible_shadow = False
    cena.render.engine = 'CYCLES'; cy = cena.cycles; cy.device = 'CPU'; cy.samples = AMOSTRAS; cy.use_denoising = True
    cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transmission_bounces = 6; cy.transparent_max_bounces = 32; cy.volume_bounces = 1
    cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 1.0
    if EEVEE:                                                # Eevee Next: sem GPU roda no Mesa (llvmpipe) por EGL
        # Sem GPU o Eevee roda em CPU (Mesa llvmpipe). O que pesa são as sombras virtuais do sol (~60 s/amostra em 640x360
        # na resolução padrão); com texel de 2 cm cai pela metade. Sem sombra uma amostra leva ~1 s, ótimo para testar o visual.
        # Ray tracing só na tela (SCREEN) + Fast GI custa ~1 s/amostra e dá a oclusão que falta (sem ela o céu clareia tudo).
        cena.render.engine = 'BLENDER_EEVEE_NEXT'; ee = cena.eevee; ee.taa_render_samples = AMOSTRAS
        ee.use_shadows = True; ee.shadow_ray_count = 1; ee.shadow_step_count = 4; ee.use_volumetric_shadows = True
        ee.volumetric_tile_size = '8'; ee.volumetric_samples = 48; ee.volumetric_end = 140; ee.volumetric_light_clamp = 0
        ee.use_raytracing = True; ee.ray_tracing_method = 'SCREEN'; ee.ray_tracing_options.resolution_scale = '2'
        ee.fast_gi_method = 'GLOBAL_ILLUMINATION'; ee.fast_gi_distance = 4.0
        sol.data.shadow_maximum_resolution = 0.02
        # sem refração por ray tracing: água escura que só reflete; céu e névoa mais fracos que no Cycles
        b = AGUA.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 0.0
        b.inputs['Base Color'].default_value = (0.022, 0.04, 0.03, 1); b.inputs['Roughness'].default_value = 0.18; b.inputs['Specular IOR Level'].default_value = 0.2
        cena.world.node_tree.nodes['Background'].inputs[1].default_value = 0.11
        if VOLUME: bpy.data.materials['Nevoa'].node_tree.nodes['Principled Volume'].inputs['Density'].default_value = 0.0028
    cena.render.resolution_x, cena.render.resolution_y = RES; cena.render.image_settings.file_format = 'PNG'
    cena.view_settings.view_transform = 'AgX'; cena.view_settings.look = 'AgX - Medium High Contrast'; cena.view_settings.exposure = 0.95
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); cena.collection.objects.link(cam); cena.camera = cam; cam.data.clip_end = 600
    if BLEND: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(BLEND)); log('blend salvo')
    if SAIDA_R:
        os.makedirs(SAIDA_R, exist_ok=True)
        for nome_v in VISTAS:
            p, a, ln = CAMS[nome_v]; log('câmera', nome_v, p, a)
            if EEVEE: instancias(CAMS[nome_v]); log('instâncias visíveis', sum(len(o.data.vertices) for o in cena.objects if o.name.startswith('inst_')))
            cam.location = Vector(p); cam.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = ln
            cena.render.filepath = os.path.join(SAIDA_R, f'floresta_{nome_v}{"_eevee" if EEVEE else ""}.png'); exec(open(os.environ['FLO_EXTRA']).read()) if os.environ.get('FLO_EXTRA') else None; bpy.ops.render.render(write_still=True); log('render', nome_v)
log('fim')
