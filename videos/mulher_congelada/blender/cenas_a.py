"""c1 a c4: estúdio azul gradeado"""
from base import *
H = .98; T0 = T_(np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float), (0, 0, H)); ROSTO = V(0, OLHO, H + .115)      # deitada de costas: pés em y=0, cabeça em +Y, rosto para cima
def cavalete(y, m):
    q.caixa('trave', (0, y, H - .105 - .03), (.86, .09, .06), m, bisel=.006)
    for s in (-1, 1):
        for e in (-1, 1): q.tubo('perna_c', [(s * .34, y + e * .03, H - .16), (s * .42, y + e * .24, 0)], .022, m)
        q.tubo('trava', [(s * .385, y - .14, .42), (s * .385, y + .14, .42)], .014, m)
def palco_tabua():
    s = estudio(14, 7); m = q.mat('pinho', (232, 190, 132), .5, tex=q.TEX + 'madeira_clara.jpg' if hasattr(q, 'TEX') and os.path.exists(q.TEX + 'madeira_clara.jpg') else None, escala=.6); cavalete(.36, m); cavalete(1.34, m); A = moca(tex='gelo', neve=True); A.gravar(0, 1, lambda t: (dura(A), leva(A, T0)), pre=0, segura=0); A.estado(0, 0, 0); A.cara(0, eye_left_opened_up=.45, eye_right_opened_up=.45, mouth_open=.05); A.olhar(0, ROSTO + V(.02, -.35, 3)); A.ligar(); bpy.context.scene.frame_set(0); geada(A); fios_gelo(A); luzes(V(0, 1.2, H), .9, (.8, -.6)); return s, m, A
N1 = n_('c1')
@E.cena('c1', N1)
def c1(cache):
    """gancho: rosto congelado de olhos abertos; a câmera desenrosca e recua"""
    palco_tabua(); camera(N1, lambda u: ROSTO + V(lerp(.03, .20, sai(u)), lerp(-.13, -.36, sai(u)), lerp(.27, .40, sai(u))), lambda u: ROSTO + V(0, lerp(-.022, -.06, sai(u)), 0), 50, ab=10, inclina=lambda u: lerp(14, -10, sm(u)))
N2 = n_('c2')
@E.cena('c2', N2)
def c2(cache):
    """o corpo inteiro duro, apoiado em dois cavaletes; uma tábua cai do lado e fica igual"""
    s, m, A = palco_tabua(); tb = pal('c2', 'tábua'); o = q.caixa('tabua', (0, 0, 0), (.24, 1.80, .045), m, bisel=.004); x = -.34; zf = H - .105 + .0225
    for f in range(N2):
        k = f - (tb - 9); z = zf + 1.5 if k < 0 else max(zf, zf + 1.5 - 9.8 / 2 * (k / 30 * 2.05) ** 2 * 1.0); q0 = tb - 9 + 8
        if f >= q0: z = zf + .05 * abs(math.sin((f - q0) * .62)) * math.exp(-(f - q0) * .22)
        K.anima(o, f, (x, .86, z), (0, 6 * math.exp(-max(0, f - q0) * .5) * (f < q0 + 8), 0))
    o.hide_render = False; camera(N2, lambda u: V(lerp(.62, 1.12, sai(u)), lerp(.95, .42, sai(u)), lerp(1.62, 2.42, sm(u))), lambda u: V(-.06, lerp(1.45, .84, sai(u)), H - .05), lambda u: lerp(36, 30, u), ab=9, inclina=lambda u: lerp(-10, 42, sai(u)))
N3 = n_('c3')
@E.cena('c3', N3)
def c3(cache):
    """o gelo cai do rosto e ela já sai falando"""
    s = estudio(14, 7); luzes(V(0, 0, 1.45), 1.0, (.5, -1)); A = moca(tex='degelo', neve=False); a_ = pal('c3', 'acordou')
    def pose(t):
        u = sm((t * 30 - a_) / 16); tr = 1.6 * math.sin(t * 46) * math.exp(-((t * 30 - a_ - 2) / 4) ** 2); pose_pe(A, t, frente=2 + 3 * u, cabeca=(-6 * (1 - u) - 2, tr + 8 * u * math.sin(t * 5), tr * .6 + 4 * u), vivo=u)
        for l, s_ in (('l', 1), ('r', -1)):
            g = .035 * math.sin(t * 9 + s_); A.solto(l, abre=13, frente=9 - 3 * u, dobra=16, afasta=5)
            if u > .02 and l == 'l': Ma = A.M.copy(); A.braco(l, V(.24, -.34, 1.16 + g), atuar.un(np.array([.9, .1, -.8])), atuar.un(np.array([-.25, -.75, .62])), atuar.un(np.array([-.35, .30, .9])), pose='solta', ombro=2); from captura import mistura; A.M = mistura(A, Ma, A.M, u)
    A.gravar(0, N3 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(abre=.5)), (a_, x_(abre=.5)), (a_ + 3, x_(fecha=1)), (a_ + 6, x_(sobe=.5, abre=.2)), (N3 - 1, x_(sobe=.4, dentro=.2))]); fala(A, a_ + 6, N3 - 1, 4, 1.0, sorri=.45); A.estado(0, 0, 0); A.estado(a_, 0, 0); A.estado(a_ + 11, 1, 0); [A.olhar(f, V(.35, -3, 1.55)) for f in (0, N3 - 1)]; A.ligar()
    r = np.random.default_rng(6); n = 1500; al = r.uniform(0, 6.28, n); z = np.where(r.random(n) < .55, r.uniform(1.42, 1.62, n), r.uniform(.95, 1.38, n)); ra = np.where(z > 1.40, .085, .19); P0 = np.stack([np.cos(al) * ra, np.sin(al) * ra * .85 - .035, z], 1); W = np.stack([np.cos(al) * r.uniform(.3, 1.5, n), np.sin(al) * r.uniform(.3, 1.5, n), r.uniform(-.2, 1.5, n)], 1); g0 = a_ + r.uniform(0, 7, n)
    def onde(f): t = (f - g0) / 30; p = P0 + W * t[:, None] - np.array([0, 0, 4.9]) * (t ** 2)[:, None]; p[:, 2] = np.maximum(p[:, 2], .006); return np.where((t > 0)[:, None], p, np.nan)
    particulas('cacos', n, K.cor('caco', (228, 240, 252), .2, spec=.6), onde, .0055, 3); camera(N3, lambda u: orb((0, -.02, 1.50), lerp(-38, 26, sm(u)), lerp(.62, .92, sm(u)), lerp(-.10, .06, u)), lambda u: V(0, -.03, lerp(1.515, 1.44, sm(u))), 45, ab=9, inclina=lambda u: lerp(-8, 3, u))
N4 = n_('c4')
def numero(txt, alt, loc, m, ml):
    c = D.curves.new('num', 'FONT'); c.body = txt; import glob; c.font = D.fonts.load(sorted(x for x in glob.glob(q.BIB + '/fontes/**/*.ttf', recursive=True) if 'nton' in x)[0]); c.size = alt * 1.18; c.extrude = .11; c.bevel_depth = .018; c.bevel_resolution = 3; c.align_x = 'CENTER'; o = D.objects.new('num_t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); me.transform(Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); zz = min(v.co.z for v in me.vertices); me.transform(Matrix.Translation((0, 0, loc[2] - zz))); me.materials.clear(); me.materials.append(m); return q.obj('numero', me)
@E.cena('c4', N4)
def c4(cache):
    """19 gigante de lâmpadas; a câmera sobe em grua e desce o olhar até ela"""
    s = estudio(14, 7); m = K.cor('num_b', (22, 58, 122), .30, spec=.5); numero('19', 2.35, (-.34, 1.05, 0), m, None); k = pal('c4', '19'); A = moca((.34, -.25, 0)); luzes(V(.3, -.25, 1.45), 1.0, (.5, -1)); lam = K.tela('luz_lampada', None, 9, (255, 226, 160)); off = K.cor('lampada_off', (250, 236, 200), .3)
    import bmesh; me = D.objects['numero'].data; yf = min(v.co.y for v in me.vertices); from mathutils.bvhtree import BVHTree; bv = BVHTree.FromObject(D.objects['numero'], bpy.context.evaluated_depsgraph_get()); pts = [(x, z) for x in np.arange(-1.6, 1.21, .115) for z in np.arange(.08, 2.35, .115) if all((lambda h: h[0] and h[0].y < yf + .01)(bv.ray_cast(V(x + dx, -3, z + dz), V(0, 1, 0))) for dx, dz in ((0, 0), (.035, 0), (-.035, 0), (0, .035), (0, -.035)))]
    for x, z in pts: f = k + int(8 * z / 2.35); [K.some(o, c) for o, c in ((q.torno('lamp', [(0, .022), (.012, .018), (.018, .006), (.016, -.004), (0, -.004)], lam, 14, (x, yf, z), (math.pi / 2, 0, 0)), [(0, 0), (f, 1)]), (q.torno('lampo', [(0, .022), (.012, .018), (.018, .006), (.016, -.004), (0, -.004)], off, 14, (x, yf, z), (math.pi / 2, 0, 0)), [(0, 1), (f, 0)]))]
    L = K.luz('l19', 'area', (0, yf - .25, 1.0), 0, (1, .82, .5), (0, -2, 1.2), 1.6, reflete=False); K.energia(L, [(0, 0), (k, 0), (k + 8, 26)])
    def pose(t):
        u = sm((t * 30 - k + 4) / 14); pose_pe(A, t, pos=(.34, -.25), giro=lerp(-24, 6, u), frente=2, cabeca=(-1, lerp(-20, 6, u), 4 * u), vivo=.8); [A.solto(l, abre=12, frente=5 + 4 * math.sin(t * 3 + s_), dobra=20 + 6 * u, afasta=5) for l, s_ in (('l', 0), ('r', 2))]
    A.gravar(0, N4 - 1, pose, pre=0, segura=0); caras(A, [(0, x_()), (k - 2, x_()), (k + 6, x_(sobe=.45, aperta=.2, mouth_corner_puller=.85, mouth_parling=.25)), (N4 - 1, x_(sobe=.3, aperta=.25, mouth_corner_puller=1.0, mouth_parling=.35))]); A.estado(0, 0, .1); A.olhar(0, V(-1.2, -3, 1.5)); A.olhar(k, V(-.4, -3, 1.5)); A.olhar(k + 8, V(.3, -3, 1.6)); A.ligar()
    camera(N4, lambda u: V(lerp(.95, .02, sm(u)), lerp(-1.55, -2.15, sm(u)), lerp(.42, 1.66, sm(u))), lambda u: V(lerp(.20, .10, u), .1, lerp(1.34, 1.24, sm(u))), lambda u: lerp(30, 40, u), foco=lambda u: lerp(1.5, 1.95, u), ab=8, inclina=lambda u: lerp(9, -3, sm(u)))
