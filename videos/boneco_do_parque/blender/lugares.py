"""Os lugares do Short do boneco: fachada do trem fantasma, faroeste com trem, funerária, feira, museu, parque e cemitério"""
from base import *
CEU = lambda n: '../../../boneco_do_parque/blender/tex/ceu_' + n                          # faz_ceus.py
import cenarios as K, quarto as q
cor = lambda n, c, r=.6, m=0, **k: D.materials.get(n) or K.cor(n, c, r, m, **k)
CR = ((255, 196, 96), (255, 84, 64), (110, 220, 255), (255, 110, 200))
def liga_(o, pai): o.parent = pai; return o
def placa(arq, larg, prop, loc, giro=0, rug=.45, lamps=0, prof=.06, cores=CR, nome=None, r=.030, f=10):
    """letreiro com moldura e, se pedir, lâmpadas em volta. prop = altura/largura"""
    v = q.vazio(nome or 'placa', loc, (0, 0, rad(giro))); ve = q.PAI[0]; q.PAI[0] = v; h = larg * prop; q.caixa('pl_c', (0, prof / 2, 0), (larg + .06, prof, h + .06), cor('pl_m', (40, 22, 20), .6), bisel=.01); o = K.quadro('pl', larg, h, D.materials.get('mpl_' + arq) or K.foto('mpl_' + arq, TX + arq + '.png', rug, .35), (0, -.004, 0)); q.PAI[0] = ve; o.parent = v; L = []
    if lamps:
        P = 2 * (larg + h)
        for i in range(lamps): t = P * i / lamps; p = (t - larg / 2, h / 2) if t < larg else (larg / 2, h / 2 - (t - larg)) if t < larg + h else (larg / 2 - (t - larg - h), -h / 2) if t < 2 * larg + h else (-larg / 2, -h / 2 + (t - 2 * larg - h)); l = lampada(V(p[0], -.02, p[1]), cores[i % len(cores)], r, f); l.parent = v; L.append(l)
    return v, L
def varal(a, b, n=16, flecha=.5, cores=CR, r=.05, f=9, fio=True):
    a, b = V(*a), V(*b); L = [a.lerp(b, i / n) - V(0, 0, flecha * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]; q.tubo('fio_v', [tuple(p) for p in L], .008, cor('fio_v', (24, 22, 28), .8), 5) if fio else 0; return [lampada(p - V(0, 0, r), cores[i % len(cores)], r, f) for i, p in enumerate(L[1:-1])]
def roda_gigante(loc, alt=20, giro=0, N=0, vel=1.0, luzes_=True):
    """roda-gigante (David Aganov, CC BY) girando, com lâmpadas nos raios"""
    v, M = peca('roda', alt, loc=loc, giro=giro, filtro=lambda n: 'plane' not in n); P = {o: np.array([x.co[:] for x in o.data.vertices]) for o in M}; g = [o for o in M if np.ptp(P[o][:, 0]) > .5 * v['dim'][0] or True]; c = V(0, 0, alt * .52); L = []
    if luzes_:
        e = q.vazio('roda_l', tuple(c)); e.parent = v; R = alt * .455
        for i in range(48): a = 2 * math.pi * i / 48; l = lampada(V(math.sin(a) * R, -.05 * alt * 0 - .5, math.cos(a) * R), CR[i // 4 % 4], alt * .008, 12); l.parent = e
        for k in range(8):
            for j in range(1, 6): a = 2 * math.pi * k / 8; l = lampada(V(math.sin(a) * R * j / 6, -.5, math.cos(a) * R * j / 6), CR[(k + j) % 4], alt * .006, 12); l.parent = e
        for f in (0, max(1, N)): K.anima(e, f, None, (0, f * 1.2 * vel, 0))
        if N: K.linear(e)
    return v
# ---------------------------------------------------------------- fachada do trem fantasma, de noite
def fachada(N, luzf=1.0, dentro=True, sinal=True, gente=False, expo=.35):
    s = K.novo(.16, neblina=.012, cor_neblina=(.10, .10, .24), ceu=CEU('parque'), forca=1.0, giro=0); s['expo'] = expo; E.AJUSTE[:] = [.16, 0, .012, .10, .10, .24, .55, 1]
    q.caixa('chao', (0, -6, -.05), (60, 44, .1), K.tx('asphalt_02', 2.4, 'asfalto', .34, cor=(120, 120, 130)), bisel=0); rx = cor('fac', (74, 34, 104), .6); li = cor('fac_l', (240, 120, 40), .5); H = 5.0; B_ = 1.05; HB = 2.15
    for x0, x1, z0, z1 in ((-5.2, -B_, 0, H), (B_, 5.2, 0, H), (-B_, B_, HB + .55, H)): q.caixa('parede_f', ((x0 + x1) / 2, .12, (z0 + z1) / 2), (x1 - x0, .24, z1 - z0), rx, bisel=.01)
    for sg in (-1, 1):
        for k in range(7): q.caixa('ripa_f', (sg * (1.75 + k * .55), -.012, H / 2), (.27, .03, H), li if k % 2 else cor('fac_v', (120, 214, 90), .5), bisel=.008)
        [q.caixa('barra_f', (sg * 3.2, -.05, z), (4.1, .09, .16), cor('fac_b', (30, 14, 44), .5), bisel=.02) for z in (.08, H - .08)]
    w = cor('fant_g', (236, 242, 252), .45); pr = cor('fant_n', (10, 6, 18), .35); fantasmao(w, B_, HB); [elips('olho_g', (sg * .62, -.60, 3.72), (.34, .14, .50), pr, 40) for sg in (-1, 1)]; [lampada((sg * .58, -.755, 3.66), (255, 60, 40), .085, 16) for sg in (-1, 1)]
    n = 40; VV = []                                                                            # boca: arco com beiço branco e dentes
    for i in range(n + 1): t = i / n; a = math.pi * t; VV += [(-math.cos(a) * B_, y, HB - .25 + math.sin(a) * .75) for y in (-.42, .2)]
    A_ = [(-B_, 0), *[(-math.cos(math.pi * i / n) * B_, HB - .25 + math.sin(math.pi * i / n) * .78) for i in range(n + 1)], (B_, 0)]; q.tubo('beico', [(x, -.30, z) for x, z in A_], .13, w, 14)
    for i in range(9): x = -B_ + .16 + i * (2 * B_ - .32) / 8; zt = HB - .25 + math.sin(math.acos(max(-1, min(1, -x / B_)))) * .74; o = q.torno('dente_g', [(.10, 0), (.085, -.10), (.04, -.27 - .06 * (i % 2)), (0, -.33 - .06 * (i % 2))], cor('dente_g', (250, 244, 214), .3), 18, (x, -.30, zt))
    if sinal: placa('trem_fantasma', 5.6, .31, (0, -.12, 5.85), lamps=54, prof=.12, r=.045, f=13, nome='sinal')
    if dentro:
        esc = cor('tunel_p', (46, 26, 74), .8); q.caixa('t_chao', (0, 5.2, -.04), (2.6, 10, .1), cor('t_chao', (40, 30, 40), .7), bisel=0); q.caixa('t_teto', (0, 5.2, 2.95), (2.6, 10, .1), esc, bisel=0); q.caixa('t_fundo', (0, 10.2, 1.5), (2.6, .1, 3), esc, bisel=0)
        for sg, n_f in ((-1, 'mural_a'), (1, 'mural_b')): q.caixa('t_lado', (sg * 1.32, 5.2, 1.5), (.1, 10, 3), esc, bisel=0); [K.quadro('t_mur', 4.2, 2.85, D.materials.get('t' + n_f) or K.foto('t' + n_f, TX + n_f + '.png', .7, .2), (sg * 1.262, 2.6 + k * 4.25, 1.45), (0, 0, 90 * -sg)) for k in range(2)]
        for k, y in enumerate((1.4, 3.4, 5.4, 7.4)): K.luz(f'l_t{k}', 'ponto', (.7 * (-1) ** k, y, 2.5), 26 * luzf, ((.35, 1, .5), (1, .25, .75), (.4, .6, 1), (1, .5, .2))[k], raio=.12, reflete=False)
    trilhos(-9, 9.5, 0, 'y'); K.luz('l_boca', 'area', (0, .8, 2.2), 30 * luzf, (.35, 1, .55), (0, -1.5, .4), 1.2, reflete=False); K.luz('l_f1', 'area', (-3.4, -4.6, 5.2), 420 * luzf, (1, .82, .60), (0, 0, 3.0), 1.6, reflete=False); K.luz('l_f2', 'area', (4.4, -3.4, 1.0), 190 * luzf, (.85, .35, 1), (1.5, 0, 3.2), 1.2, reflete=False); K.luz('l_s', 'area', (0, -1.6, 4.9), 70 * luzf, (1, .8, .5), (0, 0, 5.9), 3.6, .5, reflete=False)
    roda_gigante((-10.5, 21, 0), 19, 24, N, 1.0); peca('circo', 8.4, 'z', loc=(11.5, 13, 0), giro=20); [varal((-5.2, -.2, 5.0), (x, -9.5, 5.6), 16, .9) for x in (-7, 7)]; varal((5.2, -.2, 5.0), (7, -9.5, 5.6), 16, .9); K.luz('l_circo', 'area', (8, 6, 3), 700 * luzf, (1, .75, .5), (11.5, 13, 4), 3, reflete=False)
    return s
def fantasmao(m, b, hb):
    """fantasma gigante de lençol em relevo: a boca aberta é a entrada do túnel"""
    n, k = 140, 22; VV = []; X = [(0, (-2.62, .02)), (.16, (-2.10, 1.5)), (.30, (-1.95, 3.0)), (.40, (-1.45, 4.25)), (.5, (0, 4.92)), (.60, (1.45, 4.25)), (.70, (1.95, 3.0)), (.84, (2.10, 1.5)), (1, (2.62, .02))]; ou = cv([(140 * a, V(p[0], 0, p[1])) for a, p in X]); fx = lambda u: ou(140 * u)[0]; fz = lambda u: ou(140 * u)[2]
    for j in range(k):
        t = j / (k - 1)
        for i in range(n):
            u = i / (n - 1); a = min(max((u - .34) / .32, 0), 1); xi, zi = (-b, (hb - .25) * u / .34) if u < .34 else (b, (hb - .25) * (1 - u) / .34) if u > .66 else (-math.cos(math.pi * a) * b, hb - .25 + math.sin(math.pi * a) * .78); x, z = xi + (float(fx(u)) - xi) * t, zi + (float(fz(u)) - zi) * t; dob = .10 * math.sin(x * 9) * max(0, 1 - z / 2.6); VV.append((x, -.06 - .60 * math.sin(math.pi * min(1, .12 + .88 * t)) ** .7 * (1 if t < 1 else 0) + dob * math.sin(math.pi * t), z))
    malha_('fantasmao', VV, grade_f(n, k, False), m); [elips('maozinha', (s_ * 2.35, -.30, 2.75), (.46, .26, .26), m, 36) for s_ in (-1, 1)]
def carro_tf(N=0, traj=None, nome='carro'):
    """carrinho do trem fantasma com cara de fantasma na frente; anda para +X. Assento a 0,48 m"""
    v = q.vazio(nome); ve = q.PAI[0]; q.PAI[0] = v; rx = cor('c_rx', (120, 40, 168), .22, spec=.6); am = cor('c_am', (255, 186, 40), .3); pr = cor('c_pr', (20, 14, 26), .4); es = cor('c_es', (150, 22, 34), .55); ac = D.materials.get('aco_t') or q.mat('aco_t', (150, 150, 158), .28, 1)
    q.caixa('c_base', (0, 0, .26), (1.55, .92, .16), pr, bisel=.04, seg=3); n = 40; perf = [(-.78, .30), (-.80, 1.02), (-.70, 1.10), (-.60, 1.06), (-.50, .80), (-.10, .70), (.30, .72), (.52, .86), (.72, .84), (.90, .62), (.92, .30)]
    for sg in (-1, 1): y0, y1 = sorted((sg * .40, sg * .47)); VV = [(x, y, z) for y in (y0, y1) for x, z in perf]; m = len(perf); F_ = [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]; o = malha_('c_lado', VV, F_, rx, liso=False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); x_m = o.modifiers.new('b', 'BEVEL'); x_m.width = .02; x_m.segments = 2; q.tubo('c_friso', [(x, sg * .435, z + .004) for x, z in perf[1:-1]], .022, am, 10)
    q.caixa('c_frente', (.80, 0, .58), (.20, .86, .60), rx, bisel=.07, seg=4); q.caixa('c_tras', (-.74, 0, .68), (.10, .86, .80), rx, bisel=.04, seg=3); q.caixa('c_ass', (-.36, 0, .42), (.56, .78, .12), es, bisel=.04, seg=3); q.caixa('c_enc', (-.64, 0, .74), (.10, .78, .56), es, bisel=.04, seg=3); q.tubo('c_barra', [(.42, -.40, .80), (.30, -.38, .92), (.30, .38, .92), (.42, .40, .80)], .019, ac, 12)
    e = elips('c_fan', (.93, 0, .70), (.13, .30, .34), cor('fant_g', (236, 242, 252), .45), 40); [elips('c_olho', (1.035, sg * .11, .76), (.035, .055, .085), pr, 24) for sg in (-1, 1)]; elips('c_boca', (1.045, 0, .56), (.03, .07, .10), pr, 24)
    for x in (-.5, .55):
        for sg in (-1, 1): q.torno('c_roda', [(0, .04), (.10, .04), (.12, .03), (.13, -.02), (0, -.03)], ac, 28, (x, sg * .36, .18), (sg * -math.pi / 2, 0, 0))
    q.PAI[0] = ve
    if traj:
        for f in range(N): p, g = traj(f); K.anima(v, f, p, g)
    return v
# ---------------------------------------------------------------- faroeste
def oeste(expo=.10, sol_dir=(-.72, .30, -.30), giro=0, trilho=(-2.2,), pedras=True, x0=-60, x1=60, forca=1.0, ceu=None, cor=(1, 1, 1), nevoa=.0022):
    """deserto no fim da tarde: chão rachado, mesas de pedra ao longe, arbustos e trilhos ao longo de X"""
    s = K.novo(.22, neblina=nevoa, cor_neblina=(.80, .44, .24), ceu=ceu or CEU('oeste'), cor=cor, forca=1.0 * forca, giro=giro, sol=5.5 * forca, sol_cor=(1, .72, .44), sol_dir=sol_dir); s['expo'] = expo; E.AJUSTE[:] = [.22, 0, nevoa, .80, .44, .24, .55, 1]; ch = q.vazio('chao_g'); ve = q.PAI[0]; q.PAI[0] = ch; q.caixa('terra', (0, 60, -.10), (320, 260, .1), K.tx('dry_ground_rocks', 3.4, 'terra', .9, cor=(206, 150, 106)), bisel=0)
    r = np.random.default_rng(5)
    for y in trilho: q.caixa('lastro', (0, y, -.04), (x1 - x0, 2.6, .12), K.tx('gravelly_sand', 1.6, 'lastro', .9) if not D.materials.get('lastro') else D.materials['lastro'], bisel=.03); via(x0, x1, y)
    if pedras:
        for x, y, k, g in ((-46, 92, 13, 20), (-8, 120, 17, 80), (38, 98, 14, 200), (74, 120, 18, 130), (-84, 118, 17, 300)): liga_(K.modelo('namaqualand_cliff_01', (x, y, -2), g, k * .42), ch)
        for i in range(16): liga_(K.modelo(('namaqualand_boulder_02', 'namaqualand_boulder_05')[i % 2], (r.uniform(-50, 50), r.uniform(6, 46), -.1), r.uniform(0, 360), r.uniform(.5, 1.5)), ch) if i < 7 else liga_(K.modelo('shrub_02', (r.uniform(-28, 28), r.uniform(3.5, 26), 0), r.uniform(0, 360), r.uniform(.7, 1.3)), ch)
    q.PAI[0] = ve; return s, ch
def via(x0, x1, y, bitola=1.435):
    a = D.materials.get('aco_v') or q.mat('aco_v', (158, 150, 144), .30, 1); md = D.materials.get('dorm_v') or K.tx('stained_pine', 1.1, 'dorm_v', .9, cor=(120, 90, 70)); [q.caixa('trilho_v', ((x0 + x1) / 2, y + s_ * bitola / 2, .12), (x1 - x0, .07, .13), a, bisel=.012) for s_ in (-1, 1)]; me = None
    for t in np.arange(x0 + .4, x1, .62):
        if me is None: o = q.caixa('dorm_v', (0, 0, 0), (.24, 2.5, .10), md, bisel=.012); me = o.data
        else: o = D.objects.new('dorm_v', me); q.colecao('via').objects.link(o); o.parent = q.PAI[0]
        o.location = (t, y, .035)
def locomotiva(loc=(0, 0, 0), giro=0, N=0, vel=0.0):
    """locomotiva a vapor (Geoffrey, CC BY): 4,6 m de altura; frente para +X. vel em m por quadro (gira as rodas)"""
    v, M = peca('locomotiva', 4.6, 'z', loc=loc, giro=giro, vira=Matrix.Rotation(math.pi / 2, 4, 'Z')); RD = [o for o in M if 'wheel' in o.name.lower()]
    if vel:
        for o in RD:
            P = np.array([x.co[:] for x in o.data.vertices]); c = (P.min(0) + P.max(0)) / 2; R = np.ptp(P[:, 2]) / 2
            if np.ptp(P[:, 0]) > 2.6 * R: continue
            o.data.transform(Matrix.Translation(-Vector(c))); o.location = c
            for f in range(0, N, 1): K.anima(o, f, None, (0, math.degrees(f * vel / R), 0))
    [o.data.materials.append(o.data.materials[0]) for o in []]; [setattr(placa('hryz_trem', l_, .2, (x_l, sg * 1.42, z_l), 0 if sg < 0 else 180, nome='pl_loco')[0], 'parent', v) for sg in (-1, 1) for l_, x_l, z_l in ((2.6, -3.2, 2.52), (1.0, -1.0, 2.31))]; return v
def vagao(loc=(0, 0, 0), cor_=(126, 24, 28), arq='passageiros', comp=11, nome='vagao', aberto=False):
    v = q.vazio(nome, loc); ve = q.PAI[0]; q.PAI[0] = v; m = cor('vg%d_%d' % cor_[:2], cor_, .45); es = cor('vg_e', (44, 34, 32), .6); cr = cor('vg_c', (232, 208, 156), .5); vd = cor('vg_v', (60, 70, 84), .12, spec=.7); q.caixa('vg_base', (0, 0, 1.0), (comp, 2.7, .28), es, bisel=.02)
    if not aberto:
        q.caixa('vg_corpo', (0, 0, 2.25), (comp - .9, 2.6, 2.3), m, bisel=.05); q.caixa('vg_teto', (0, 0, 3.47), (comp - .3, 2.9, .16), es, bisel=.06, seg=3); q.caixa('vg_lant', (0, 0, 3.68), (comp - 1.2, 1.5, .30), m, bisel=.05); q.caixa('vg_teto2', (0, 0, 3.86), (comp - 1.0, 1.75, .09), es, bisel=.03)
        for sg in (-1, 1):
            [(q.caixa('vg_jan', (x, sg * 1.302, 2.55), (.62, .03, .82), vd, bisel=.004), q.caixa('vg_mol', (x, sg * 1.312, 2.98), (.74, .04, .06), cr, bisel=.005), q.caixa('vg_mol', (x, sg * 1.312, 2.12), (.74, .04, .06), cr, bisel=.005)) for x in np.arange(-comp / 2 + 1.1, comp / 2 - .9, .95)]
            q.caixa('vg_fr', (0, sg * 1.31, 1.86), (comp - 1.0, .03, .05), cr, bisel=.004); a, b = {'passageiros': (3.4, .1625), 'ouro': (2.4, .42)}[arq]; p = placa(arq, a, b, (0, sg * 1.36, 1.55 if arq == 'passageiros' else 2.5), 0 if sg < 0 else 180, prof=.04)[0]; p.parent = v
    else: q.caixa('vg_tab', (0, 0, 1.17), (comp - .1, 2.6, .07), K.tx('wood_floor_worn', 1.6, 'vg_tab', .8) if not D.materials.get('vg_tab') else D.materials['vg_tab'], bisel=.01); [q.caixa('vg_est', (x, sg * 1.3, 1.45), (.09, .07, .55), es, bisel=.01) for x in np.arange(-comp / 2 + .3, comp / 2, 1.7) for sg in (-1, 1)]
    ac = D.materials.get('aco_v') or q.mat('aco_v', (158, 150, 144), .30, 1)
    for x in (-comp / 2 + 1.5, comp / 2 - 1.5):
        for d in (-.75, .75):
            for sg in (-1, 1): q.torno('vg_roda', [(0, .06), (.12, .07), (.15, .02), (.38, .01), (.42, .06), (.46, .05), (.47, -.05), (0, -.05)], ac, 36, (x + d, sg * .74, .65), (sg * -math.pi / 2, 0, 0))
        q.caixa('vg_truq', (x, 0, .72), (2.1, 1.75, .18), es, bisel=.02)
    q.PAI[0] = ve; return v
def fumaca(N, chamine, vel, n=26, semente=1, f0=0, dura=34, k=1.0, vento=(-.02, .01), bufa=.55, sig=5.0, albedo=(.84, .67, .53), sub=1.0):
    """fumaça de verdade (biblioteca3d/raio/fumaca.h): bolos que saem da chaminé em bufadas, sobem, crescem e ralam. chamine(f) -> ponto; vel = arrasto por quadro; bufa = força do pulso; sub = altura que ganha"""
    import struct
    bpy.context.view_layer.update(); sol = next((o for o in D.objects if o.type == 'LIGHT' and o.data.type == 'SUN'), None); ds = (sol.matrix_world.to_3x3() @ V(0, 0, 1)).normalized() if sol else V(.5, -.4, .6).normalized(); e = sol.data.energy / math.pi if sol else 1; cs = [c * e * .62 for c in sol.data.color] if sol else (1, 1, 1); f_ = bpy.context.scene.get('ceu_forca', 1.0)
    b = struct.pack('<19f', sig, .35, *ds, *cs, *[c * f_ for c in (.30, .27, .34)], *[c * f_ for c in (.34, .19, .11)], *albedo, .95, .05); r = np.random.default_rng(semente); dt = .5; M = int((N + dura) / dt); P_ = [dict(nasc=f0 - dura + i * dt + r.uniform(-.2, .2), s=r.uniform(0, 40), lado=r.normal(0, 1, 2), k=r.uniform(.8, 1.2), pul=1 - bufa * (.5 + .5 * math.cos(2 * math.pi * i * dt / 6.0))) for i in range(M)]
    b += struct.pack('<i', N)
    for f in range(N):
        L = []
        for p in P_:
            u = f - p['nasc']
            if not 0 <= u < dura: continue
            t = u / dura; o = V(*chamine(p['nasc'])); z = sub * k * (1.7 * (1 - math.exp(-4 * t)) + .8 * t); R = k * (.20 + 1.05 * t ** .62) * p['k'] * (.8 + .35 * p['pul']); c = o + V(vel[0] * u + vento[0] * u + p['lado'][0] * .30 * t * k, vento[1] * u + p['lado'][1] * .55 * t * k, z + .05)
            L.append(struct.pack('<8f', *c, R, p['pul'] * min(1, (1 - t) * 2.2) * (1 - .72 * t) * min(1, .35 + u / 2), p['s'], t, 0))
        b += struct.pack('<2i', f, len(L)) + b''.join(L)
    E.FUMACA = b
# ---------------------------------------------------------------- funerária
def funeraria(luzf=1.0, expo=.12, placa_=True, cadeiras=True):
    """salão da funerária em 1911: lambri de madeira, papel verde, cortina de veludo, velas, lampião e a tabuleta"""
    s = K.novo(.14, neblina=.010, cor_neblina=(.35, .26, .16), ceu='lythwood_room', forca=.16); s['expo'] = expo; E.AJUSTE[:] = [.14, 0, .010, .35, .26, .16, .55]; [q.caixa('viga_t', (0, y, 3.30), (6, .16, .20), K.tx('stained_pine', 1.5, 'viga_f', .5, cor=(96, 62, 46)) if 'viga_f' not in D.materials else D.materials['viga_f'], bisel=.02) for y in (-2.4, -1.2, 0, 1.2)]; pv = K.cor('papel_v', (74, 96, 84), .8); mad = K.tx('stained_pine', 1.5, 'lambri', .42, cor=(120, 80, 60)); H = 3.4; K.sala(-3.0, 3.0, -3.4, 2.4, H, pv, K.tx('wood_floor_worn', 1.8, 'piso_f', .45), K.cor('teto_f', (92, 66, 50), .8), abertas=('y0',), barra=mad, meia=(1.15, mad))
    [q.caixa('mont', (x, 2.375, .6), (.05, .05, 1.1), mad, bisel=.01) for x in np.arange(-2.8, 2.9, .56)]; q.caixa('capa', (0, 2.36, 1.17), (6, .09, .06), mad, bisel=.015); ve_ = K.cor('veludo_r', (110, 18, 30), .85)
    from cenas_ajuda import cortina
    [cortina('cort_f', x, 2.20, .95, 2.9, ve_, dobras=7) for x in (-1.45, 1.45)]; q.tubo('varao', [(-2.1, 2.22, 2.98), (2.1, 2.22, 2.98)], .022, q.mat('latao_f', (206, 160, 80), .3, 1), 12)
    if placa_: placa('funeraria', 2.0, .225, (0, 2.30, 2.62), prof=.05)
    j = K.tela('luz_janf', forca=2.0, cor=(255, 214, 150)); K.quadro('jan_f', 1.0, 1.7, j, (-2.97, -.5, 1.95), (0, 0, 90)); [q.caixa('trv', (-2.95, y, z), sz, mad, bisel=.004) for y, z, sz in ((-.5, 1.95, (.04, .05, 1.7)), (-.5, 1.95, (.04, 1.0, .05)), (-1.02, 1.95, (.06, .07, 1.85)), (.02, 1.95, (.06, .07, 1.85)), (-.5, 2.84, (.06, 1.1, .07)), (-.5, 1.07, (.08, 1.1, .07)))]; K.luz('l_janf', 'area', (-2.8, -.5, 2.0), 120 * luzf, (1, .80, .52), (.3, .6, .9), 1.0, 1.6, reflete=False)
    for x, y, h in ((-.95, 1.55, 1.25), (.95, 1.55, 1.25), (-1.22, 1.75, 1.05), (1.22, 1.75, 1.05)): vela((x, y, 0), h)
    K.luz('l_velas', 'ponto', (0, 1.0, 1.75), 26 * luzf, (1, .68, .34), raio=.2, reflete=False); K.luz('l_frf', 'area', (1.0, -2.6, 2.6), 95 * luzf, (1, .90, .76), (0, .8, 1.2), 1.3, reflete=False); K.luz('l_azf', 'area', (2.6, .2, 2.5), 40 * luzf, (.55, .75, 1), (0, 1.2, 1.3), 1.0, reflete=False)
    if cadeiras: [K.modelo('painted_wooden_chair_01', (x, y, 0), g) for x, y, g in ((-2.2, .7, 120), (2.25, .8, -120))]
    return s
def vela(p, h=1.2, pav=.16):
    """castiçal de chão com vela acesa"""
    la = D.materials.get('latao_v') or q.mat('latao_v', (198, 150, 74), .28, 1); q.torno('cast', [(0, 0), (.13, 0), (.13, .015), (.05, .035), (.018, .07), (.016, h * .5), (.030, h * .52), (.016, h * .55), (.014, h - .03), (.055, h), (.055, h + .012), (0, h + .012)], la, 28, p); q.torno('cera', [(0, 0), (.021, 0), (.020, pav - .006), (.012, pav), (0, pav - .004)], cor('cera_v', (244, 232, 204), .5), 20, V(*p) + V(0, 0, h + .01)); f = K.tela('luz_vela2', forca=26, cor=(255, 190, 100)) if 'luz_vela2' not in D.materials else D.materials['luz_vela2']; o = q.torno('chama', [(0, 0), (.007, .010), (.0075, .018), (.003, .036), (0, .046)], f, 14, V(*p) + V(0, 0, h + pav + .012)); return o
def caixao_em_pe(loc=(0, 0, 0), giro=0, incl=-7, fundo=True, nome='cxp', alt=2.02, larg=.80, prof=.40):
    """caixão de madeira aberto, em pé e um pouco deitado para trás, forrado de cetim; o corpo cabe dentro"""
    v = q.vazio(nome, loc, (rad(incl), 0, rad(giro))); ve = q.PAI[0]; q.PAI[0] = v; m = D.materials.get('mad_cx') or K.tx('stained_pine', .9, 'mad_cx', .5, cor=(130, 86, 60)); ct = cor('cetim', (232, 220, 196), .45); P = [(-.27, 0), (-.27 - .02, 0), (-larg / 2, alt * .70), (-.25, alt), (.25, alt), (larg / 2, alt * .70), (.29, 0)]; P = [(-.29, 0), (-larg / 2, alt * .70), (-.25, alt), (.25, alt), (larg / 2, alt * .70), (.29, 0)]; n = len(P); e = .032
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; d = V(b[0] - a[0], 0, b[1] - a[1]); L = d.length; c = V((a[0] + b[0]) / 2, prof / 2, (a[1] + b[1]) / 2); an = math.atan2(d.z, d.x); q.caixa('cx_l', c, (L + e, prof, e), m, bisel=.006, giro=(0, -an, 0))
    malha_('cx_f', [(x, prof - .01, z) for x, z in P] + [(x, prof + .02, z) for x, z in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], m, liso=False); g = 26; VV, F_ = [], []
    for j in range(g + 1):
        for i in range(g + 1):
            z = alt * j / g; w = np.interp(z, [0, alt * .70, alt], [.27, larg / 2 - .02, .235]); x = (i / g * 2 - 1) * w; VV.append((x, prof - .035 - .018 * abs(math.sin(i * math.pi / 3.25) * math.sin(j * math.pi / 3.25)), z))
    malha_('cx_cet', VV, grade_f(g + 1, g + 1, False), ct); q.PAI[0] = ve; return v
# ---------------------------------------------------------------- feira, museu e parque (mesmo lugar no quadro)
def estrado(tampo=(150, 34, 38)): q.torno('estr', [(0, .30), (.95, .30), (1.0, .27), (1.0, .04), (1.05, 0), (0, 0)], cor('estr_m', tampo, .5), 64); q.torno('estr_f', [(1.012, .20), (1.02, .20), (1.02, .24), (1.012, .24)], cor('estr_o', (236, 196, 96), .35), 64); return [lampada((math.cos(a) * 1.03, math.sin(a) * 1.03, .14), CR[k % 2], .026, 10) for k, a in enumerate(np.linspace(0, 2 * math.pi, 25)[:-1])]
def feira(N, expo=.05):
    s = K.novo(.2, neblina=.004, cor_neblina=(.95, .80, .62), ceu=CEU('feira'), forca=1.0, giro=60, sol=5, sol_cor=(1, .88, .68), sol_dir=(-.5, .55, -.5)); s['expo'] = expo; E.AJUSTE[:] = [.2, 0, .004, .95, .80, .62, .55, 1]; q.caixa('chao', (0, 8, -.05), (60, 60, .1), K.tx('sparse_grass', 2.4, 'grama_f', .95), bisel=0); peca('circo', 9.0, 'z', loc=(-5.6, 12, 0), giro=0); peca('circo', 6.6, 'z', loc=(5.8, 9.5, 0), giro=140)
    v, M = peca('carrossel', 9.5, 'x', loc=(1.2, 20, 0), giro=20); roda_gigante((11, 30, 0), 18, -20, N, 2, False); [varal(a, b, 14, .7, r=.06) for a, b in (((-6, 1.5, 4.6), (6, 3.5, 4.8)), ((-6, 4.5, 5.2), (6, 1.0, 4.4)))]; [q.torno('poste_f', [(.06, 0), (.05, 5.3), (0, 5.3)], cor('poste_f', (226, 60, 50), .5), 16, (sx * 6, y, 0)) for sx, y in ((-1, 1.5), (1, 3.5), (-1, 4.5), (1, 1.0))]; peca('bilheteria', 2.9, 'z', loc=(2.75, 1.4, 0), giro=-24)
    placa('feira', 3.0, .2875, (0, 2.2, 3.75), lamps=26, prof=.1); [q.torno('mastro', [(.05, 0), (.045, 3.7), (0, 3.7)], cor('mastro_f', (240, 226, 190), .5), 16, (sg * 1.35, 2.25, 0)) for sg in (-1, 1)]; bandeirolas((-6, 3, 5.4), (6, 3, 5.4)); return s
def bandeirolas(a, b, n=26):
    a, b = V(*a), V(*b); ms = [cor('bd%d' % i, c, .8) for i, c in enumerate(((220, 40, 44), (250, 206, 70), (60, 130, 210), (244, 240, 230)))]; P = [a.lerp(b, i / n) - V(0, 0, .7 * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]; q.tubo('bd_f', [tuple(p) for p in P], .006, cor('fio_v', (24, 22, 28), .8), 5)
    for i in range(n): p, r = P[i], P[i + 1]; malha_('bd', [tuple(p), tuple(r), tuple((p + r) / 2 - V(0, .04 * math.sin(i), .36))], [(0, 1, 2)], ms[i % 4], liso=False)
def museu(expo=.12, luzf=1.0):
    s = K.novo(.14, neblina=.012, cor_neblina=(.14, .10, .16), ceu='lythwood_room', forca=.10); s['expo'] = expo; E.AJUSTE[:] = [.14, 0, .012, .14, .10, .16, .55]; pa = K.cor('par_m', (46, 58, 92), .75); mad = K.tx('stained_pine', 1.6, 'lamb_m', .35, cor=(110, 70, 54)); K.sala(-4.2, 4.2, -4, 3.2, 4.2, pa, K.tx('laminate_floor_03', 1.6, 'piso_m', .22), K.cor('teto_m', (40, 36, 50), .8), abertas=('y0',), barra=mad, meia=(1.0, mad))
    from cenas_ajuda import cortina
    ve_ = K.cor('veludo_m', (134, 18, 32), .85); [cortina('cort_m', x, 2.7, 1.5, 3.5, ve_, dobras=10) for x in (-1.55, 1.55)]; placa('museu', 3.2, .225, (0, 2.55, 3.55), prof=.06); la = D.materials.get('latao_m') or q.mat('latao_m', (214, 168, 84), .25, 1); P = [(-1.5, -1.25), (-.75, -1.6), (.75, -1.6), (1.5, -1.25)]
    for x, y in P: q.torno('pino', [(0, 0), (.14, 0), (.14, .02), (.03, .05), (.022, .10), (.022, .86), (.035, .88), (.040, .93), (.02, .97), (0, .98)], la, 28, (x, y, 0))
    for (a, b), (c, d) in zip(P[:-1], P[1:]): q.tubo('corda_m', [(a + (c - a) * t, b + (d - b) * t, .88 - .22 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 15)], .021, ve_, 10)
    for x, g, n_ in ((-3.1, 25, 'marble_bust_01'), (3.1, -25, 'marble_bust_01')): q.caixa('ped', (x, 1.7, .55), (.55, .55, 1.1), cor('ped_m', (222, 214, 200), .4), bisel=.02); K.modelo(n_, (x, 1.7, 1.1), g + 0, 1.25)
    K.luz('l_foco', 'area', (.5, -2.2, 3.8), 170 * luzf, (1, .90, .74), (0, 0, 1.4), .8, reflete=False); K.luz('l_fundo', 'area', (0, .8, 3.9), 90 * luzf, (1, .72, .46), (0, 2.8, 2.2), 2.4, reflete=False); K.luz('l_ladm', 'area', (-3.4, -1.0, 2.6), 60 * luzf, (.5, .66, 1), (0, 0, 1.4), 1.0, reflete=False); K.luz('l_contram', 'area', (1.4, 1.6, 2.9), 46 * luzf, (1, .5, .4), (0, 0, 1.6), .6, reflete=False); return s
def parque(N, expo=.30, luzf=1.0):
    s = K.novo(.2, neblina=.008, cor_neblina=(.12, .10, .28), ceu=CEU('parque'), forca=1.0, giro=0); s['expo'] = expo; E.AJUSTE[:] = [.2, 0, .008, .12, .10, .28, .55, 1]; q.caixa('chao', (0, 8, -.05), (60, 60, .1), K.tx('asphalt_02', 2.4, 'asfalto', .30, cor=(120, 120, 130)), bisel=0); roda_gigante((0, 17, 0), 21, 0, N, 2.4); peca('carrossel', 9.0, 'x', loc=(-7.5, 11, 0), giro=20); peca('circo', 7, 'z', loc=(8.5, 12, 0), giro=20); [varal(a, b, 14, .7, r=.06) for a, b in (((-6, 1.5, 4.6), (6, 3.5, 4.8)), ((-6, 4.5, 5.2), (6, 1.0, 4.4)))]
    K.luz('l_p1', 'area', (1.6, -2.6, 3.2), 170 * luzf, (1, .86, .66), (0, 0, 1.4), 1.0, reflete=False); K.luz('l_p2', 'area', (-2.0, 1.2, 2.6), 120 * luzf, (1, .3, .8), (0, 0, 1.5), .8, reflete=False); K.luz('l_p3', 'area', (2.2, 1.4, 2.2), 90 * luzf, (.3, .7, 1), (0, 0, 1.4), .8, reflete=False); K.luz('l_pc', 'area', (-7, 5, 4), 500 * luzf, (1, .8, .55), (-7.5, 11, 2), 3, reflete=False); K.luz('l_pt', 'area', (6, 6, 3), 380 * luzf, (1, .75, .55), (8.5, 12, 3), 3, reflete=False); return s
# ---------------------------------------------------------------- cemitério
def lapide(loc, giro=0, k=1.0, t=0):
    m = D.materials.get('pedra_l') or K.tx('concrete_wall_006', 1.4, 'pedra_l', .85, cor=(150, 152, 156)); n = 22; w, h = .30 * k, .80 * k; P = [(-w, 0)] + [(-math.cos(math.pi * i / n) * w, h - w + math.sin(math.pi * i / n) * w * (1 if t == 0 else .55)) for i in range(n + 1)] + [(w, 0)]; e = .075 * k; VV = [(x, y, z) for y in (-e, e) for x, z in P]; c = len(P); o = malha_('lap', VV, [tuple(range(c)), tuple(range(2 * c - 1, c - 1, -1))] + [(i, c + i, c + (i + 1) % c, (i + 1) % c) for i in range(c)], m, liso=False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); x = o.modifiers.new('b', 'BEVEL'); x.width = .012 * k; x.segments = 2; o.location = loc; o.rotation_euler = (rad(2.5 * math.sin(loc[0] * 7)), rad(3 * math.sin(loc[1] * 5)), rad(giro)); q.caixa('lap_b', (loc[0], loc[1], .05), (.80 * k, .36 * k, .14), m, bisel=.015, giro=(0, 0, rad(giro))); return o
COVA = (1.05, 2.45, 1.55)                                                                       # largura, comprimento e fundura
def cemiterio(expo=.62, cova=True, luzf=1.0, sol=2.4):
    """cemitério ao amanhecer, com névoa azulada, lápides tortas, pinheiros e a cova aberta em (0, 0), comprida em Y"""
    s = K.novo(.18, neblina=.011, cor_neblina=(.42, .36, .42), ceu=CEU('cemiterio'), forca=1.1, giro=0, sol=sol, sol_cor=(1, .74, .50), sol_dir=(-.62, .42, -.36)); s['expo'] = expo; E.AJUSTE[:] = [.18, 0, .011, .42, .36, .42, .55, 1]; g = K.tx('sparse_grass', 2.2, 'relva', .95, cor=(110, 130, 90)); w, c, h = COVA; T = 26
    if cova:
        for a, b in (((-T / 2 - w / 2, 0), (T, 2 * T)), ((T / 2 + w / 2, 0), (T, 2 * T)), ((0, T / 2 + c / 2), (w, T)), ((0, -T / 2 - c / 2), (w, T))): q.caixa('relva', (a[0] * 1.0, a[1] * 1.0, -.06), (b[0], b[1], .12), g, bisel=0)
        t = K.tx('brown_mud_03', 1.5, 'barro', .95, cor=(130, 92, 66)); [q.caixa('cova', p, sz, t, bisel=0) for p, sz in (((-w / 2 - .05, 0, -h / 2 - .10), (.1, c + .2, h)), ((w / 2 + .05, 0, -h / 2 - .10), (.1, c + .2, h)), ((0, c / 2 + .05, -h / 2 - .10), (w + .2, .1, h)), ((0, -c / 2 - .05, -h / 2 - .10), (w + .2, .1, h)), ((0, 0, -h - .05), (w + .2, c + .2, .1)))]; monte((1.75, .1, 0), (.85, 1.5, .62), t); K.luz('l_cova', 'ponto', (.1, -.7, -.35), 9 * luzf, (1, .82, .62), raio=.12, reflete=False)
    else: q.caixa('relva', (0, 0, -.06), (2 * T, 2 * T, .12), g, bisel=0)
    r = np.random.default_rng(8)
    for i in range(26):
        x, y = r.uniform(-9, 9), r.uniform(2.6, 16)
        if abs(x) < 1.0 and y < 4: continue
        lapide((x, y, 0), r.uniform(-9, 9), r.uniform(.8, 1.25), i % 2)
    [arvore_seca((x, y, 0), h_, k) for k, (x, y, h_) in enumerate(((-3.6, 7.5, 6.5), (4.4, 9.0, 7.5), (-8, 14, 9), (9, 16, 9), (.8, 19, 10)))]; K.luz('l_c1', 'area', (-2.0, -2.8, 2.6), 60 * luzf, (1, .86, .70), (0, 0, .6), 1.2, reflete=False); return s
def arvore_seca(loc, h=6, s=0):
    r = np.random.default_rng(30 + s); m = D.materials.get('tronco_s') or cor('tronco_s', (58, 48, 46), .95); c = D.curves.new('seca', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 3
    def galho(p, d, L, r0, n):
        pts = [p]; k = 7
        for i in range(k): d = (d + V(*r.normal(0, .17, 3)) + V(0, 0, .05)).normalized(); pts.append(pts[-1] + d * L / k)
        sp = c.splines.new('POLY'); sp.points.add(k)
        for i, p_ in enumerate(pts): sp.points[i].co = (*p_, 1); sp.points[i].radius = r0 * (1 - .72 * i / k)
        if n:
            for _ in range(4 if n > 1 else 3): i = int(r.integers(2, k + 1)); e = V(*r.normal(0, 1, 3)); e = (e - d * e.dot(d)).normalized(); galho(pts[i], (d * .55 + e * .85 + V(0, 0, .15)).normalized(), L * r.uniform(.45, .7), r0 * (1 - .72 * i / k) * .72, n - 1)
    galho(V(0, 0, -.1), V(r.uniform(-.12, .12), 0, 1).normalized(), h * .55, h * .030, 4); o = D.objects.new('seca', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); me.uv_layers.new(name='UV') if not me.uv_layers else 0; x = q.obj('seca', me, m); x.location = loc; return x
def monte(c, t, m, semente=2):
    n, k = 60, 18; r_ = lambda a, b: .5 * math.sin(a * 3 + b * 5 + semente) + .3 * math.sin(a * 7 - b * 9) + .2 * math.sin(a * 13 + b * 17); VV = [(c[0] + math.cos(a) * t[0] * (1 - j / (k - 1)) * (1 + .12 * r_(a, j / k)), c[1] + math.sin(a) * t[1] * (1 - j / (k - 1)) * (1 + .12 * r_(a, j / k)), c[2] + t[2] * (1 - (1 - j / (k - 1)) ** 2) * (1 + .14 * r_(a, j / k)) - .02) for j in range(k) for a in [2 * math.pi * i / n for i in range(n)]]; return malha_('monte', VV, grade_f(n, k), m, uv=[(x * .8, y * .8 + z * .8) for x, y, z in VV])
