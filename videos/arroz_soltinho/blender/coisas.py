"""OBJETOS do Arroz soltinho. Cada um devolve uma raiz (vazio) com a origem no ponto útil, para animar ou prender na mão."""
from cozinha_casa import *
from formas import RP, HP, FP                                                                    # panela: raio de dentro, altura; o fundo de dentro fica em z = FP
def raiz(n): r = ob.raiz(n); return r
def fim(r, loc=(0, 0, 0)): ob.fim(r); q.ATUAL[0] = 'cena'; r.location = loc; return r
def m_panela(): f = lambda n, c, r: D.materials.get(n) or q.mat(n, c, r, 1, trugo=TX + 'dedos.webp', escala=(.30, .16)); return f('metal_pan', (200, 200, 198), .42), f('metal_pan_in', (112, 109, 104), .50)
def perfil_fora(r=RP, h=HP): e = .0035; return [(0, 0), (r * .90, 0), (r * .97, .004), (r + e, .016), (r + e, h - .002), (r + e + .0025, h), (r + e + .0025, h + .0025), (r + .001, h + .003)]
def perfil_dentro(r=RP, h=HP): return [(r + .001, h + .003), (r, h), (r, .022), (r * .965, .0115), (r * .90, FP), (0, FP)]
def panela(nome='panela', loc=(0, 0, 0), giro=0, r=RP, h=HP, corte=None):
    """panela azul de fundo grosso, por dentro de aço. corte = ângulo inteiro cortado fora (meia panela): só a metade de trás (y > 0)"""
    R = raiz(nome); a, b = m_panela(); la = M_('metal_alca', (190, 190, 188), .24, 1)
    if corte is None: q.torno(nome + '_f', perfil_fora(r, h), a, 128); q.torno(nome + '_d', perfil_dentro(r, h), b, 128)
    else: meia(nome + '_f', perfil_fora(r, h), a); meia(nome + '_d', perfil_dentro(r, h), b); fatia(nome + '_c', perfil_fora(r, h) + perfil_dentro(r, h), M_('pan_corte', (206, 208, 210), .3, 1))
    for s in (-1, 1):                                                                          # alças de latão
        x = s * (r + .0035); q.tubo(nome + '_a', [(x - s * .004, -.036, h - .024), (x + s * .022, -.036, h - .020), (x + s * .031, -.018, h - .018), (x + s * .031, .018, h - .018), (x + s * .022, .036, h - .020), (x - s * .004, .036, h - .024)], .0050, la, 12); [q.caixa(nome + '_ap', (x + s * .001, y, h - .024), (.005, .020, .016), la, bisel=.002) for y in (-.036, .036)]
    fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
def meia(nome, pf, m, seg=72, a0=0.0, a1=math.pi):
    P, F = [], []; n = len(pf); A = np.linspace(a0, a1, seg + 1)
    for a in A: P += [(p * math.cos(a), p * math.sin(a), z) for p, z in pf]
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(seg) for j in range(n - 1)]; me = D.meshes.new(nome); me.from_pydata(P, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.uv_layers.new(name='UV'); return q.obj(nome, me, m, liso=True)
def fatia(nome, pf, m):
    """a beirada cortada (parede e fundo) dos dois lados, no plano y = 0"""
    P = [(p, 0, z) for p, z in pf]; n = len(P); o = []
    for s in (1, -1): me = D.meshes.new(nome); me.from_pydata([(s * x, -.0002, z) for x, _, z in P], [], [tuple(range(n))[::s]]); me.uv_layers.new(name='UV'); o.append(q.obj(nome, me, m))
    return o
def tampa(nome='tampa', loc=(0, 0, 0), r=RP, vidro=False):
    """tampa que encaixa na boca da panela; origem no centro da borda"""
    R = raiz(nome); a, b = m_panela(); la = M_('metal_alca', (190, 190, 188), .24, 1); pf = [(r + .0045, .0032), (r + .0065, .0045), (r + .0060, .0075), (r * .97, .0120), (r * .75, .0235), (r * .40, .0320), (0, .0350)]
    q.torno(nome + '_c', pf, a, 128); q.torno(nome + '_i', [(0, .0325), (r * .40, .0296), (r * .75, .0212), (r * .955, .0095), (r - .0030, .0030), (r - .0032, -.0060), (r - .0018, -.0060), (r - .0010, .0030), (r + .0045, .0032)], b, 128)
    q.torno(nome + '_p', [(0, .034), (.0125, .034), (.0125, .0375), (.0070, .0410), (.0068, .0500), (.0150, .0560), (.0185, .0630), (.0165, .0700), (.0090, .0735), (0, .0742)], la, 48); return fim(R, loc)
CHAL = [(.080, 0), (.092, .006), (.098, .024), (.094, .060), (.078, .098), (.056, .118)]
def curva_lisa(P, n=9):
    """perfil de torno sem quinas (Catmull-Rom entre os pontos)"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); L = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.arange(n) / n: L.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return L + [tuple(P[-1])]
def chaleira(nome='chaleira', loc=(0, 0, 0), giro=0):
    """chaleira esmaltada branca com bico e alça de madeira; o bico aponta para +x"""
    R = raiz(nome); a = esmalte('chal', (246, 245, 240), .28, .8); la = M_('metal_alca', (190, 190, 188), .24, 1); md = materiais()['mad2']; q.torno(nome + '_c', [(0, 0)] + curva_lisa(CHAL) + [(.048, .121), (.046, .118), (0, .118)], a, 96); q.torno(nome + '_az', [(r + .0005, z) for r, z in curva_lisa(CHAL) if .0105 < z < .039], esmalte('pan_az', (64, 104, 126), .28, .8), 96); q.torno(nome + '_t', [(0, .138), (.012, .1375), (.030, .133), (.044, .124), (.045, .119), (0, .119)], a, 72); q.torno(nome + '_k', [(0, .136), (.006, .136), (.005, .144), (.011, .150), (.011, .157), (0, .161)], md, 32)
    B = [((.080, 0, .052), .020), ((.108, 0, .070), .0155), ((.128, 0, .096), .0118), ((.146, 0, .120), .0098), ((.158, 0, .124), .0092)]; P, F = [], []; n = 28
    for i, (c, r) in enumerate(B * 1):
        d = V(*B[min(i + 1, 4)][0]) - V(*B[max(i - 1, 0)][0]); d.normalize(); u = V(0, 1, 0); w = d.cross(u); P += [V(*c) + (u * math.cos(t) + w * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(4) for k in range(n)]; me = D.meshes.new(nome + '_b'); me.from_pydata([tuple(p) for p in P], [], F); me.uv_layers.new(name='UV'); o = q.obj(nome + '_b', me, a, liso=True); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0016; so.offset = -1; su_ = o.modifiers.new('u', 'SUBSURF'); su_.levels = su_.render_levels = 2
    for s in (-1, 1): q.tubo(nome + '_h', [(s * .052, 0, .114), (s * .058, 0, .150), (s * .046, 0, .188), (s * .030, 0, .199)], .0034, la, 10)
    q.torno(nome + '_m', [(0, -.040), (.0085, -.039), (.0105, -.030), (.0115, 0), (.0105, .030), (.0085, .039), (0, .040)], md, 40, (0, 0, .200), (0, rad(90), 0)); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
def xicara(nome='xicara', loc=(0, 0, 0), giro=0, r=.043, h=.078, cor=(246, 245, 240)):
    """a xícara de medir do vídeo: branca com HRYZ azul"""
    R = raiz(nome); m = esmalte('xc_%d%d%d' % cor, cor, .22, .8); q.torno(nome + '_c', [(0, 0), (r * .66, 0), (r * .70, .003), (r * .84, .014), (r * .97, .036), (r, h - .002), (r - .0012, h), (r - .0030, h - .0015), (r * .97 - .0032, .036), (r * .82 - .003, .015), (r * .62, .0065), (0, .0060)], m, 112); q.torno(nome + '_f', [(r + .0002, h * .80), (r + .0003, h * .87)], M_('fx_az', (78, 158, 196), .3), 112)
    q.tubo(nome + '_a', [(r - .003, 0, h * .84), (r + .016, 0, h * .86), (r + .027, 0, h * .66), (r + .021, 0, h * .42), (r * .93, 0, h * .30)], .0045, m, 14); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
def pacote(loc=(0, 0, 0), giro=0, w=.125, h=.20, e=.075):
    """saco de arroz de 1 kg em pé: barriga, emenda em cima e embaixo"""
    P, F, U = [], [], []; nu, nv = 48, 40
    for j in range(nv + 1):
        v = j / nv; z = v * h; ba = max(0, math.sin(math.pi * min(1, max(0, (v - .04) / .90)))) ** .55
        for i in range(nu):
            a = 2 * math.pi * i / nu; ca, sa = math.cos(a), math.sin(a); x = math.copysign(abs(ca) ** .42, ca) * w / 2 * (1 - .05 * ba); y = math.copysign(abs(sa) ** .75, sa) * (e / 2 * ba + .0012) * (1 + .05 * math.sin(7 * x / w * 6 + 9 * v)); P.append((x, y, z)); U.append((i / nu, v))
    F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]; me = D.meshes.new('pacote'); me.from_pydata(P, [], F); uv = me.uv_layers.new(name='UV')
    for l in me.loops: p = P[l.vertex_index]; uv.data[l.index].uv = ((.5 + p[0] / w * .98) if p[1] <= 0 else (.5 - p[0] / w * .98), p[2] / h)
    R = raiz('pacote'); q.obj('pacote_m', me, C.verniz(F_('pacote_t', 'pacote', .35), .5, .12), liso=True); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
def oleo(loc=(0, 0, 0), giro=0, nivel=.72):
    """garrafa de óleo com rótulo HRYZ"""
    R = raiz('oleo'); r, h = .034, .215; pf = [(0, .002), (r * .92, .001), (r, .008), (r, h * .60), (r * .86, h * .70), (r * .42, h * .82), (r * .36, h * .88), (r * .36, h * .955)]; q.torno('ol_v', pf, cristal('ol', 100, (250, 252, 248)), 72); q.torno('ol_o', [(0, .004), (r * .88, .004), (r * .955, .010), (r * .955, h * .60), (r * .82, h * .70 - .001), (r * .55, h * nivel), (0, h * nivel)], cristal('oleo', 133, (250, 206, 74)), 64); q.torno('ol_t', [(0, h), (r * .42, h), (r * .44, h - .003), (r * .44, h * .915), (0, h * .915)], M_('tp_az', (60, 140, 184), .35), 40); q.torno('ol_r', [(r + .0004, h * .12), (r + .0004, h * .46)], F_('rot_o', 'rot_oleo', .4), 72); uv_volta(D.objects['ol_r'], h * .12, h * .46); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
def uv_volta(o, z0, z1):
    """rótulo que dá a volta: u pelo ângulo, v pela altura"""
    me = o.data; uv = me.uv_layers['UV'].data
    for p in me.polygons:
        A = [math.atan2(me.vertices[me.loops[i].vertex_index].co.y, me.vertices[me.loops[i].vertex_index].co.x) / (2 * math.pi) % 1 for i in p.loop_indices]; g = max(A) - min(A) > .5
        for i, a in zip(p.loop_indices, A): uv[i].uv = (a + (1 if g and a < .5 else 0), (me.vertices[me.loops[i].vertex_index].co.z - z0) / (z1 - z0))
def saleiro(loc=(0, 0, 0), giro=0):
    R = raiz('sal'); r, h = .040, .062; q.torno('sl_c', [(0, 0), (r * .9, 0), (r, .004), (r, h - .002), (r - .003, h), (r - .005, h - .003), (r - .005, .008), (0, .006)], esmalte('louca_b', (246, 245, 240)), 80); q.torno('sl_s', [(0, h - .012), (r * .5, h - .013), (r - .005, h - .018)], M_('sal_m', (252, 252, 250), .95), 64); q.torno('sl_r', [(r + .0004, h * .16), (r + .0004, h * .84)], F_('rot_s', 'rot_sal', .4), 80); uv_volta(D.objects['sl_r'], h * .16, h * .84); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
