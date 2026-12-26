"""COZINHA DA ESCOLA (Parte 8). Sala x ±2.4, y ±2.0, H 2.9. Janela e bancada de inox em y+, fogão industrial em x = -1.25 (y+), despensa em x+ , geladeira em x- olhando para +x, mesa de inox no meio."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, mercado as ME
D = bpy.data; T = C.T; V = lambda *a: Vector(a); X, Y, H = 2.4, 2.0, 2.9; JA = (-.55, 1.25, 1.22, 2.35); BA = .88; FOG = (-1.35, 1.62); MESA = (.25, -.55); NIV = (.12, .55, .98, 1.41, 1.84)
def liga(m, cor, f): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*cor, 1); b.inputs['Emission Strength'].default_value = f; return m
def cristal(nome, ior=100, cor=(250, 252, 252)): return K.cor(f'cristal_{ior}_{nome}', cor, .05)
def cozinha(hora='dia', despensa=True, gela=True, mesa=True):
    s = K.novo(.12, **dict(dia=dict(ceu='kloofendal_48d_partly_cloudy_puresky', forca=2.1, sol=8.0, sol_cor=(1, .92, .78), sol_dir=(-.42, -1, -.72)), noite=dict(ceu='kloofendal_48d_partly_cloudy_puresky', forca=.05))[hora]); C.carrega_rua(); C.materiais()
    M = dict(azu=q.mat('azulejo', rug=.16, tex=T + 'c_azulejo.png', escala=1.2, spec=.55), par=q.mat('par_coz', rug=.88, tex=C.tinge('painted_plaster_wall', (226, 214, 180), 'par_coz'), escala=2.4, spec=.3), chao=q.mat('chao_coz', rug=.35, tex=C.tinge('terrazzo_tiles', (158, 150, 138), 'chao_coz'), escala=1.6, relevo=.3), teto=K.cor('teto_coz', (222, 220, 210), .9), inox=K.cor('inox', (176, 180, 184), .30, 1), inox2=K.cor('inox_e', (120, 124, 128), .42, 1), az=K.cor('esq_coz', (44, 92, 150), .45), pre=K.cor('ferro_coz', (28, 28, 30), .55), mad=q.mat('mad_coz', rug=.5, tex=C.tinge('oak_veneer_01', (176, 132, 84), 'mad_coz'), escala=1.2), rod=K.cor('rod_coz', (92, 62, 42), .5), muro=K.cor('muro_coz', (206, 190, 150), .9), piso_f=K.cor('piso_coz_f', (150, 142, 126), .9), cano=K.cor('cano_coz', (206, 176, 60), .5))
    G = C.Malha(); G.folha('chao', (-X, -Y, 0), (X, -Y, 0), (X, Y, 0), (-X, Y, 0)); G.caixa('teto', (0, 0, H + .05), (2 * X + .4, 2 * Y + .4, .1)); hz = 1.8
    def parede(o, sx, n, larg, bur=None):
        F = C.Malha(); f = lambda m, a, b, c, d: b > a and d > c and F.folha(m, (a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d), [(a, c), (b, c), (b, d), (a, d)]); fx = lambda a, b, c, d: (f('azu', a, b, c, min(d, hz)), f('par', a, b, max(c, hz), d))
        if bur: a, b, c, d = bur; fx(0, a, 0, H); fx(b, larg, 0, H); fx(a, b, 0, c); fx(a, b, d, H)
        else: fx(0, larg, 0, H); F.caixa('teto', (larg / 2, .10, H / 2), (larg + .3, .02, H))
        G.junta(F, C.lado(o, sx, n))
    parede((-X, Y, 0), (1, 0), (0, -1), 2 * X, (JA[0] + X, JA[1] + X, JA[2], JA[3])); parede((X, -Y, 0), (-1, 0), (0, 1), 2 * X); parede((-X, -Y, 0), (0, 1), (1, 0), 2 * Y); parede((X, Y, 0), (0, -1), (-1, 0), 2 * Y)
    a, b, c, d = JA; [G.caixa('par', (x, Y + .10, (c + d) / 2), (.02, .20, d - c)) for x in (a, b)]; G.caixa('par', ((a + b) / 2, Y + .10, d), (b - a, .20, .02)); G.caixa('inox2', ((a + b) / 2, Y + .08, c - .01), (b - a + .06, .30, .03))
    for z in (c + .02, d - .02): G.caixa('az', ((a + b) / 2, Y + .13, z), (b - a, .04, .04))
    for x in np.linspace(a + .02, b - .02, 4): G.caixa('az', (x, Y + .13, (c + d) / 2), (.035, .04, d - c))
    fo = (b - a - .04) / 3                                                                # duas folhas basculantes abertas para fora
    for i in range(3):
        F = C.Malha(); w = fo - .05; [F.caixa('az', p, t) for p, t in (((0, 0, 0), (w, .025, .025)), ((0, 0, -.98), (w, .025, .025)), ((-w / 2, 0, -.49), (.025, .025, 1.0)), ((w / 2, 0, -.49), (.025, .025, 1.0)), ((0, 0, -.49), (w, .02, .02)))]; G.junta(F, np.array(Matrix.Translation((a + .02 + fo * (i + .5), Y + .15, d - .05)) @ Matrix.Rotation(math.radians(38 if i != 1 else 32), 4, 'X')))
    # bancada de inox com cuba, torneira e prateleira de baixo
    G.caixa('inox', (.72, Y - .30, BA - .02), (3.0, .60, .04)); G.caixa('inox', (.72, Y - .02, BA + .05), (3.0, .03, .12)); G.caixa('inox2', (.72, Y - .30, .28), (2.9, .54, .03)); [G.caixa('inox2', (x, y, BA / 2), (.04, .04, BA)) for x in (-.74, .72, 2.18) for y in (Y - .06, Y - .55)]
    for p, t in (((1.72, Y - .30, BA + .002), (.50, .40, .004)),): G.caixa('pre', p, t)
    q.tubo('torneira', [(1.72, Y - .06, BA), (1.72, Y - .06, BA + .26), (1.72, Y - .10, BA + .31), (1.72, Y - .22, BA + .31), (1.72, Y - .25, BA + .27)], .011, M['inox'], 14)
    # fogão industrial de 4 bocas
    fx, fy = FOG; G.caixa('inox', (fx, fy, .80), (.92, .72, .10)); G.caixa('inox2', (fx, fy, .30), (.86, .66, .03)); [G.caixa('inox2', (fx + i * .42, fy + j * .32, .40), (.045, .045, .80)) for i in (-1, 1) for j in (-1, 1)]
    for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        bx, by = fx + i * .22, fy + j * .17; q.torno('boca', [(0, .855), (.030, .855), (.052, .862), (.055, .874), (.030, .882), (0, .882)], M['pre'], 28, (bx, by, 0)); q.torno('bacia', [(0, .851), (.10, .851), (.12, .858)], M['inox2'], 28, (bx, by, 0))
        for g in range(4): u = V(math.cos(g * math.pi / 2 + .785), math.sin(g * math.pi / 2 + .785), 0); q.tubo('grelha', [V(bx, by, .902) + u * .035, V(bx, by, .902) + u * .15], .006, M['pre'], 8)
        q.tubo('aro_g', [(bx + .15 * math.cos(k), by + .15 * math.sin(k), .902) for k in np.linspace(0, 2 * math.pi, 28, endpoint=False)], .006, M['pre'], 8, True)
        q.torno('botao', [(0, 0), (.022, 0), (.020, .026), (0, .026)], M['pre'], 20, (fx + (i * .30 + j * .08), fy - .36, .80), (math.pi / 2, 0, 0))
    q.tubo('gas', [(fx - .44, fy + .30, .78), (fx - .60, fy + .34, .78), (fx - .60, fy + .34, .06), (-X + .02, fy + .34, .06)], .010, M['cano'], 10)
    # coifa e relógio
    K.quadro('relogio_f', .34, .34, K.foto('relogio_c', T + 'c_relogio.png', .4), (1.78, Y - .030, 2.25)) if False else None
    if mesa: mx, my = MESA; G.caixa('inox', (mx, my, .85), (1.60, .75, .035)); G.caixa('inox2', (mx, my, .25), (1.50, .66, .02)); [G.caixa('inox2', (mx + i * .74, my + j * .32, .42), (.04, .04, .84)) for i in (-1, 1) for j in (-1, 1)]
    # despensa
    if despensa:
        for z in NIV: G.caixa('mad', (X - .21, -.35, z - .015), (.40, 2.90, .03))
        for y in (-1.80, -.83, .13, 1.10): G.caixa('mad', (X - .21, y, 1.02), (.40, .03, 2.04))
        G.caixa('muro', (X - .012, -.35, 1.02), (.012, 2.9, 2.0))
    G.cria('coz', M); F = C.Malha(); F.folha('piso_f', (-30, Y + .22, -.3), (30, Y + .22, -.3), (30, 30, -.3), (-30, 30, -.3)); F.caixa('muro', (0, 8.5, .9), (40, .2, 2.4)); F.cria('fora_c', M); [C.copia('arvore_longe', (x, y, -.3), g, e) for x, y, g, e in ((-9.5, 13.0, 20, .9), (6.0, 14, 200, .9))]
    if hora == 'dia': K.luz('luz_j', 'area', ((a + b) / 2, Y - .03, (c + d) / 2), 85, (.92, .96, 1), ((a + b) / 2, -1, .7), 1.7, 1.0, reflete=False); K.luz('luz_t', 'area', (0, -.3, H - .06), 62, (1, .96, .90), (0, -.3, 0), 2.8, reflete=False)
    s['expo'] = dict(dia=.55, noite=1.0)[hora]; return dict(s=s, M=M, G=G)
def enche_despensa(R=None):
    """4 vãos: arroz, feijão, macarrão, latas"""
    R = R or random.Random(5); P = ME.produtos(); vao = ((-1.79, -.85), (-.81, .11), (.15, 1.08)); L = {0: [('arroz', 'arroz2'), ('feijao', 'feijao2'), ('massa', 'massa')], 1: [('arroz2', 'arroz2'), ('feijao', 'feijao'), ('massa', 'massa')], 2: [('arroz2', 'arroz'), ('feijao2', 'feijao'), ('massa', 'milho')], 3: [('arroz2', 'arroz2'), ('feijao', 'feijao2'), ('massa', 'milho')]}
    for n in range(4):
        for (a, b), par in zip(vao, L[n]):
            y = a + .02
            while True:
                nm = par[0] if y < (a + b) / 2 else par[1]; p = P[nm]; w, h, d = p.tam
                if y + w > b - .01: break
                pil = 2 if nm in ('milho', 'molho') else 1
                for j in range(int(.36 / (d * 1.06))):
                    for k in range(pil): p.põe(X - .40 + .015 + d / 2 + j * d * 1.06 + R.uniform(-.004, .004), y + w / 2, NIV[n] + .001 + k * (h + .0005), -90 + R.uniform(-4, 4))
                y += w * 1.04
    for n, p in P.items(): p.cria(ME.tex(n, p.rug, p.ver)) if p.L else None
    return P
# ------------------------------------------------ latas
def lata(nome, tipo='boa', rotulo='milho', loc=(0, 0, 0), giro=0, R=.037, h=.108):
    """lata com rótulo; tipo: boa, estufada, vaza, amassada. Devolve o vazio que segura tudo"""
    M_ = lambda n, *a, **k: D.materials.get(n) or K.cor(n, *a, **k); r = q.vazio(nome); me_ = M_('lata_m', (188, 190, 192), .28, 1); mt = D.materials.get('rot_' + rotulo) or C.verniz(K.foto('rot_' + rotulo, T + f'c_rot_{rotulo}.png', .4, .4), .35, .12)
    def f(P):
        P = np.array(P, float); x, y, z = P.T; ra = np.hypot(x, y); an = np.arctan2(y, x)
        if tipo == 'estufada': k = 1 + .075 * np.sin(np.pi * np.clip(z / h, 0, 1)) ** 1.0; x, y = x * k, y * k; dom = np.clip(1 - (ra / (R * .93)) ** 2, 0, 1); z = np.where(z > h * .9, z + .0125 * dom, np.where(z < h * .1, z - .006 * dom, z)); z = z + .006
        if tipo == 'amassada':
            for a0, z0, fu, la, az in ((-1.25, .066, .017, .50, .011), (-1.0, .040, .012, .42, .009), (-1.9, .080, .006, .30, .008), (-2.3, .030, .005, .30, .010)): da = np.angle(np.exp(1j * (an - a0))); g = np.exp(-(da / la) ** 2 - np.abs((z - z0 - .010 * da) / az) ** 1.3) * fu * np.clip(ra / R, 0, 1); x, y = x - np.cos(a0) * g, y - np.sin(a0) * g
            z = z - .0035 * (x / R) * np.clip(z / h, 0, 1) - .0025 * np.clip(z / h, 0, 1)
        return np.stack([x, y, z], 1)
    zz = np.linspace(.006, h - .006, 40); P, F, U = ME.f_giro([(R, z) for z in zz], 72); U = U.copy(); U[..., 1] = (U[..., 1] * zz[-1]) / h; o = ME.malha(nome + '_r', f(P), F, U, mt); o.parent = r
    be = [(0, h - .0045)] + [(x, h - .0045 + (.0008 if i % 2 else 0)) for i, x in enumerate(np.linspace(.004, R * .90, 14))] + [(R * .93, h - .004), (R * .95, h + .0006), (R * 1.02, h + .0008), (R * 1.025, h - .003), (R * 1.0, h - .0062)]; bb = [(0, .0045)] + [(x, .0045 - (.0008 if i % 2 else 0)) for i, x in enumerate(np.linspace(.004, R * .90, 14))] + [(R * .93, .004), (R * .95, -.0002), (R * 1.02, -.0002), (R * 1.025, .003), (R * 1.0, .0062)]
    for i, pf in enumerate((be, bb[::-1])): P, F, U = ME.f_giro(pf, 72); o = ME.malha(nome + f'_t{i}', f(P), F, U, me_); o.parent = r
    r.location = loc; r.rotation_euler = (0, 0, math.radians(giro)); return r
def poca(nome, c, r, cor, z=.0008, semente=1, est=(1, 1)):
    """poça com borda redonda e brilho; c no plano da mesa"""
    g = np.random.default_rng(semente); n = 90; a = np.linspace(0, 2 * np.pi, n, endpoint=False); k = 1 + sum(g.uniform(.03, .12) * np.sin(j * a + g.uniform(0, 6)) for j in (2, 3, 4, 5)); P = [(c[0], c[1], c[2] + z + .0016)]; F = []
    for i, (e, al) in enumerate(((.55, .0016), (.85, .0013), (.96, .0007), (1.0, 0))): P += [(c[0] + r * e * kk * math.cos(t) * est[0], c[1] + r * e * kk * math.sin(t) * est[1], c[2] + z + al - .0008) for t, kk in zip(a, k)]
    F = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n) for i in range(3) for j in range(n)]; me = D.meshes.new(nome); me.from_pydata(P, [], F); return q.obj(nome, me, C.verniz(K.cor('m_' + nome, cor, .12), 1, .03), liso=True)
def panela(nome, c, R=.145, h=.17, cor=(188, 190, 192), agua_=None):
    m = K.cor('m_' + nome, cor, .26, 1); o = q.torno(nome, [(0, 0), (R * .93, 0), (R, .012), (R, h), (R + .006, h + .003), (R + .002, h + .006), (R - .004, h), (R - .004, .014), (R * .9, .006), (0, .006)], m, 72, c)
    for e in (-1, 1): q.tubo(nome + '_alca', [(c[0] + e * (R - .002), c[1] - .045, c[2] + h * .78), (c[0] + e * (R + .035), c[1] - .040, c[2] + h * .82), (c[0] + e * (R + .035), c[1] + .040, c[2] + h * .82), (c[0] + e * (R - .002), c[1] + .045, c[2] + h * .78)], .006, m, 10)
    return o
def chama(c, forca=1.0, R=.050):
    """coroa de chamas azuis, por quadro"""
    n = 26; m = K.tela('luz_gas', forca=5.5 * forca, cor=(52, 116, 255)); m2 = K.tela('luz_gas2', forca=7 * forca, cor=(150, 200, 255)); g = np.random.default_rng(3); fa = g.uniform(0, 6.28, n); a = np.linspace(0, 2 * np.pi, n, endpoint=False); pf = np.array([(0.0, 1.0), (.35, 1.25), (.7, .62), (1.0, .02)]); O = []
    for nm, mt, al, es, ex in (('chama_a', m, .034, .0058, .020), ('chama_b', m2, .015, .0034, .006)):
        base = []; F = []
        for i in range(n):
            for z_, w_ in pf:
                for k in range(5): base.append((i, z_, w_, 2 * np.pi * k / 5))
            b = i * 20; F += [(b + j * 5 + k, b + j * 5 + (k + 1) % 5, b + (j + 1) * 5 + (k + 1) % 5, b + (j + 1) * 5 + k) for j in range(3) for k in range(5)]
        B = np.array(base); me = D.meshes.new(nm); me.from_pydata([(0, 0, 0)] * len(B), [], F); me.materials.append(mt); o = q.obj(nm, me); o['viva'] = 1
        def fz(fr, B=B, o=o, al=al, es=es, ex=ex):
            t = fr / 24; i = B[:, 0].astype(int); h = al * (1 + .22 * np.sin(t * 17 + fa[i]) + .12 * np.sin(t * 31 + 2 * fa[i])); rr = R + ex * B[:, 1] ** 1.4; u = np.stack([np.cos(a[i]), np.sin(a[i])], 1); v = np.stack([-u[:, 1], u[:, 0]], 1); w = es * B[:, 2]; P = np.zeros((len(B), 3)); P[:, :2] = np.array(c[:2]) + u * (rr + np.cos(B[:, 3]) * w)[:, None] + v * (np.sin(B[:, 3]) * w)[:, None]; P[:, 2] = c[2] + B[:, 1] * h; o.data.vertices.foreach_set('co', P.astype('f4').ravel()); o.data.update()
        K.por_quadro(fz); O.append(o)
    K.luz('luz_ch', 'ponto', (c[0], c[1], c[2] + .02), .8 * forca, (.35, .55, 1), raio=.04, reflete=False); return O
def jato(nome, traj, r0=.007, r1=.0045, t0=0, t1=99, mt=None, n=26, seg=12):
    """fio de água: traj(u, t) = ponto do jato (u de 0 em cima a 1 embaixo); nasce em t0 e acaba em t1"""
    mt = mt or cristal('jato', 133, (236, 244, 248)); me = D.meshes.new(nome); me.from_pydata([(0, 0, 0)] * (n * seg), [], [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(n - 1) for k in range(seg)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mt); o = q.obj(nome, me); o['viva'] = 1; an = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    def f(fr):
        t = fr / 24; a = np.clip((t - t1) / .16, 0, 1); b = np.clip((t - t0) / .16, 0, 1); u = a + (b - a) * np.linspace(0, 1, n); C_ = np.array([traj(x, t) for x in u], float); on = b > a; rr = (r0 + (r1 - r0) * u) * (1 + .10 * np.sin(u * 40 - t * 60) + .07 * np.sin(u * 23 - t * 44)); rr = np.where(on, rr, 0); C_ = C_ if on else C_ * 0 + [0, 0, -50]
        P = C_[:, None] + np.stack([np.cos(an)[None] * rr[:, None], np.sin(an)[None] * rr[:, None], 0 * rr[:, None] * an[None]], 2); o.data.vertices.foreach_set('co', P.astype('f4').ravel()); o.data.update()
    K.por_quadro(f); return o
def garrafa(nome, c, nivel=None, tampa=True, R=.040, h=.27):
    """garrafa de vidro limpa; nivel(t) 0..1 = quanto de água"""
    r = q.vazio(nome); pf = [(R * .55, .004), (R * .92, .001), (R, .010), (R, h * .62), (R * .86, h * .72), (R * .46, h * .84), (R * .36, h * .90), (R * .36, h * .975), (R * .42, h * .98), (R * .42, h * .995), (R * .32, h)]; v = D.materials.get('cristal_100_v') or cristal('v', 100, (232, 244, 242)); ag = D.materials.get('cristal_133_a') or cristal('a', 133, (226, 240, 246)); o = q.torno(nome + '_v', pf, v, 56); o.parent = r
    if nivel is not None:
        Pz = np.array([(.002, .008), (R * .90, .008), (R * .955, .014), (R * .955, h * .62), (R * .81, h * .72), (R * .42, h * .84), (R * .32, h * .92)]); n, seg = 24, 48; an = np.linspace(0, 2 * np.pi, seg, endpoint=False); nv = n * seg + 2; F = [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(n - 1) for k in range(seg)] + [(n * seg, (k + 1) % seg, k) for k in range(seg)] + [(n * seg + 1, (n - 1) * seg + k, (n - 1) * seg + (k + 1) % seg) for k in range(seg)]; me = D.meshes.new(nome + '_a'); me.from_pydata([(0, 0, 0)] * nv, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(ag); o = q.obj(nome + '_a', me); o['viva'] = 1; c_ = np.array(c, float); fixo = [None]
        def f(fr):
            k = nivel(fr / 24)
            if k == fixo[0]: return
            fixo[0] = k; top = .0085 + (h * .86 - .0085) * max(0, k); z = np.linspace(.008, max(.0085, top), n); rr = np.interp(z, Pz[1:, 1], Pz[1:, 0]); P = np.concatenate([np.stack([np.cos(an) * r_, np.sin(an) * r_, 0 * an + z_], 1) for r_, z_ in zip(rr, z)] + [[[0, 0, .008], [0, 0, z[-1]]]]) + c_; P = P if k > .002 else P * 0 + [0, 0, -50]; o.data.vertices.foreach_set('co', P.astype('f4').ravel()); o.data.update()
        K.por_quadro(f)
    if tampa: t = q.torno(nome + '_t', [(0, h + .003), (R * .44, h + .003), (R * .47, h), (R * .47, h * .925), (R * .43, h * .922)], D.materials.get('tampa_az') or K.cor('tampa_az', (34, 92, 160), .45), 36); t.parent = r
    r.location = c; return r
