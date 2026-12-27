"""CORREDOR DO SUBMARINO (cenário principal). blender -b --python corredor.py -- saida.blend
Corredor de 1,06 m de largura útil, 12 m de comprimento; chão de aço em z=0; as latas e os estrados entram no Three.js (nível variável).
Fundo (y=0): porta estanque redonda. Frente (y=12): anteparo com vão. Paredes: armários, painéis, canos, quadros, extintor, placas da marca."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pecas import *
limpa(); R = random.Random(7); L, W, H = 12.0, .56, 2.34          # comprimento, meia largura, altura do teto de canos
FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../biblioteca3d/fontes/'); F = next((FONTE + f for f in sorted(os.listdir(FONTE)) if f.lower().endswith('.ttf') and ('oswald' in f.lower() or 'bebas' in f.lower() or 'condensed' in f.lower())), None)
creme, branco, verde, cinza, escuro = mat('creme', (222, 217, 200), .42), mat('branco', (226, 225, 216), .38), mat('verdeagua', (150, 172, 158), .45), mat('cinza', (120, 126, 128), .45), mat('escuro', (38, 41, 44), .5)
aco, latao, verm, azul, preto = mat('aco', (150, 152, 152), .33, .9), mat('latao', (176, 138, 74), .34, .9), mat('vermelho', (168, 26, 20), .38), mat('azul', (52, 84, 122), .45), mat('borracha', (24, 24, 25), .7)
luz, vermL, chao, tinta = mat('luz', (255, 248, 236), .4, 0, 13.), mat('luzverm', (255, 34, 18), .4, 0, 5.), mat('chapa', (70, 76, 78), .5, .6), mat('tinta', (28, 34, 44), .6)
ambar, verdL = mat('luzambar', (255, 160, 40), .4, 0, .9), mat('luzverde', (70, 255, 130), .4, 0, .7)
# casca: chão, paredes de fundo e teto
caixa((0, L / 2, -.03), (2.2, L, .06), chao, 0, nome='chao'); caixa((0, L / 2, H + .24), (2.6, L, .05), cinza, 0, nome='teto')
for s in (-1, 1): caixa((s * (W + .47), L / 2, 1.3), (.05, L, 2.7), creme, 0, nome='parede')
# cavernas (costelas do casco) a cada 1,5 m, no teto
for k in range(9): y = .75 + k * 1.5; caixa((0, y, H + .15), (2.1, .05, .16), creme, .006); caixa((0, y, H + .07), (2.1, .13, .02), creme, .005)
# paredes em módulos: armário, painel elétrico, prateleira de equipamento, porta
def armario(s, y, w, z0, z1, m, prof=.0):
    x = s * (W + .22 + prof); caixa((x, y, (z0 + z1) / 2), (.44, w - .012, z1 - z0), m, .012); fx = s * (W + prof - .004); caixa((fx, y, (z0 + z1) / 2), (.018, w - .06, z1 - z0 - .06), m, .008)
    caixa((fx - s * .016, y + s * (w / 2 - .09), (z0 + z1) / 2), (.022, .022, .11), aco, .006); [caixa((fx - s * .008, y - s * (w / 2 - .045), z), (.016, .03, .07), aco, .004) for z in (z0 + .14, z1 - .14)]
    if z1 - z0 > .8: [caixa((fx - s * .011, y, z0 + .16 + k * .022), (.006, w * .45, .008), escuro, 0) for k in range(6)]
def etiqueta(s, y, z, t, w=.17, h=.045, tam=.022, m=None): fx = s * (W - .016); caixa((fx, y, z), (.006, w, h), m or preto, .002); texto(t, (fx - s * .0036, y, z), (0, -s, 0), (0, 0, 1), tam, branco if not m else tinta, F)
def painel(s, y, w, z0, z1):
    x = s * (W + .2); caixa((x, y, (z0 + z1) / 2), (.40, w - .012, z1 - z0), verde, .012); fx = s * W; [parafuso((fx, y + a * (w / 2 - .035), z), (-s, 0, 0), aco) for a in (-1, 1) for z in (z0 + .035, z1 - .035)]
    nz = int((z1 - z0 - .12) / .115); ny = int((w - .1) / .095)
    for i in range(nz):
        z = z1 - .1 - i * .115; tipo = R.choice('mbbcls')
        if tipo == 'm':
            for k in range(max(1, int((w - .1) / .15))): yy = y - (w - .1) / 2 + .075 + k * .15; roda((fx, yy, z), [(.046, 0), (.05, .012), (.045, .02), (.042, .016), (0, .014)], (-s, 0, 0), escuro, 24); roda((fx - s * .0135, yy, z), [(.040, .002), (0, .0025)], (-s, 0, 0), branco, 20); caixa((fx - s * .018, yy + .008, z + .009), (.002, .004, .036), verm, 0, rot=(R.uniform(-1.2, 1.2), 0, 0)); 
            continue
        for k in range(ny):
            yy = y - (ny - 1) * .0475 + k * .095
            if tipo == 'b': roda((fx, yy, z), [(.017, 0), (.017, .01), (.012, .014), (0, .015)], (-s, 0, 0), R.choice([escuro, escuro, verm, azul, latao]), 14)
            elif tipo == 'c': roda((fx, yy, z), [(.024, 0), (.024, .004), (.014, .005), (.012, .026), (0, .028)], (-s, 0, 0), escuro, 16); caixa((fx - s * .028, yy, z + .006), (.002, .003, .012), branco, 0)
            elif tipo == 'l': roda((fx, yy, z), [(.012, 0), (.012, .005), (.008, .012), (0, .014)], (-s, 0, 0), R.choice([ambar, verdL, vermL, escuro, escuro]), 12)
            else: caixa((fx - s * .004, yy, z), (.008, .03, .05), escuro, .002); caixa((fx - s * .018, yy, z + R.choice([-.008, .008])), (.024, .01, .014), aco, .003)
def porta(s, y, w=.70):   # porta de camarote recuada, com maçaneta
    x = s * (W + .1); caixa((s * (W + .06), y - w / 2 - .02, 1.05), (.14, .05, 2.1), creme, .012); caixa((s * (W + .06), y + w / 2 + .02, 1.05), (.14, .05, 2.1), creme, .012); caixa((s * (W + .06), y, 2.08), (.14, w + .09, .05), creme, .012); caixa((x, y, 1.03), (.04, w, 2.02), azul, .012); caixa((x - s * .022, y, .62), (.012, w - .18, .8), azul, .02); caixa((x - s * .022, y, 1.55), (.012, w - .18, .66), azul, .02)
    roda((x - s * .02, y + s * (w / 2 - .08), 1.02), [(.026, 0), (.026, .008), (.012, .01), (.012, .045)], (-s, 0, 0), aco, 16); cano([(x - s * .062, y + s * (w / 2 - .08), 1.02), (x - s * .062, y + s * (w / 2 - .20), 1.02)], .010, aco, 10); [caixa((x - s * .023, y, .2 + k * .025), (.006, w * .55, .010), escuro, 0) for k in range(5)]
Y = .62; ESQ = [('p', .8), ('a', .62), ('porta', .80), ('a', .62), ('p', .9), ('a', .62), ('a', .62), ('porta', .80), ('p', .9), ('a', .62), ('p', .8), ('a', .62), ('p', .8), ('a', .62), ('p', .9)]
DIR = [('a', .62), ('p', .9), ('a', .62), ('p', .8), ('porta', .80), ('a', .62), ('p', .9), ('a', .62), ('p', .8), ('porta', .80), ('a', .62), ('a', .62), ('p', .9), ('a', .62), ('p', .8)]
NOM = ['REDE 3', 'AR LIMPO', 'BOMBA 2', 'RADIO', 'AGUA DOCE', 'FUSIVEIS', 'SOBRESSALENTES', 'CABOS', 'LUZ 4']
for s, lista in ((-1, ESQ), (1, DIR)):
    y = Y
    for t, w in lista:
        c = y + w / 2
        if y + w > L - .2: break
        if t == 'a': corte = R.choice([.86, 1.02, 1.22]); m = R.choice([creme, creme, branco]); armario(s, c, w, .02, corte, m); armario(s, c, w, corte + .012, 2.06, R.choice([creme, branco])); etiqueta(s, c, corte + .30, R.choice(NOM))
        elif t == 'p': k = R.choice([.78, .9]); armario(s, c, w, .02, k, creme); painel(s, c, w, k + .012, 2.06)
        else: porta(s, c); 
        y += w
    # corrimão, canos do teto e rodapé
    for yy in (3.0, 9.4): pass
    cx = [(.50, 2.17, .036, creme), (.40, 2.23, .026, latao), (.31, 2.25, .020, verm if s > 0 else azul), (.24, 2.20, .030, branco), (.56, 2.11, .016, aco)]
    for x, z, r, m in cx:
        q = R.uniform(2, 9); cano([(s * x, .1, z), (s * x, q, z), (s * x, q + .14, z - .05), (s * x, L - .1, z - .05)], r, m, 14, .06)
        for k in range(9): yy = .75 + k * 1.5; z1 = z if yy < q else z - .05; caixa((s * x, yy, z1), (r * 2 + .012, .024, r * 2 + .012), aco, .006); caixa((s * x, yy, (z1 + H + .1) / 2), (.012, .02, H + .1 - z1), aco, .003)
        for yy in (q - .6, q + 1.7): roda((s * x, yy, z if yy < q else z - .05), [(r, -.022), (r * 1.55, -.022), (r * 1.55, .022), (r, .022)], (0, 1, 0), m, 18)
    for k in range(4): valvula((s * (.50 - .036), 1.6 + k * 2.7 + (s > 0) * 1.1, 2.17), (-s, 0, -.5), .055, verm, latao)
# feixe de cabos pretos
for k in range(5): cano([(-.12 + k * .022, .1, 2.27 + .012 * (k % 2)), (-.12 + k * .022, 5, 2.255), (-.12 + k * .022, L - .1, 2.27)], .010, preto, 8)
# luminárias: caixa com tubo, grade e luz de área
LUZES = [1.5 + k * 1.5 for k in range(7)]
for k, y in enumerate(LUZES):
    caixa((0.06, y, 2.245), (.20, .64, .05), branco, .012); caixa((.06, y, 2.214), (.17, .60, .02), luz, .008, nome='lampada')
    for j in range(5): cano([(-.045, y - .24 + j * .12, 2.198), (.165, y - .24 + j * .12, 2.198)], .003, aco, 6)
# lâmpada vermelha de alerta com gaiola, no fundo
for y in (.42, 6.9): roda((.30, y, 2.12), [(.05, .06), (.05, .03), (.038, .02), (.036, -.03), (.022, -.05), (0, -.055)], (0, 0, 1), vermL, 18, 'alerta'); [cano([(.30 + .05 * math.cos(a), y + .05 * math.sin(a), 2.16), (.30 + .052 * math.cos(a), y + .052 * math.sin(a), 2.08), (.30, y, 2.05)], .003, aco, 6) for a in [k * math.pi / 3 for k in range(6)]]
# fundo: anteparo com porta estanque redonda (vão de 0,66 m de raio, centro z=.98)
def anteparo(y, r, cz, esp=.10, m=creme):
    n = 56; v, f = [], []
    for yy in (y - esp / 2, y + esp / 2):
        for k in range(n):
            a = 2 * math.pi * k / n; c, s_ = math.cos(a), math.sin(a); v.append((r * c, yy, cz + r * s_)); t = min(1.15 / abs(c) if abs(c) > 1e-6 else 9, ((2.6 - cz) if s_ > 0 else (cz + .05)) / abs(s_) if abs(s_) > 1e-6 else 9); v.append((t * c, yy, cz + t * s_))
    for k in range(n): k2 = (k + 1) % n; f += [(2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1), (2 * n + 2 * k, 2 * n + 2 * k + 1, 2 * n + 2 * k2 + 1, 2 * n + 2 * k2), (2 * k, 2 * n + 2 * k, 2 * n + 2 * k2, 2 * k2)]
    novo('anteparo', v, f, m); roda((0, y, cz), [(r - .02, -.09), (r + .055, -.09), (r + .055, .09), (r - .02, .09), (r - .02, -.09)], (0, 1, 0), aco, 56); roda((0, y, cz), [(r - .021, -.03), (r - .035, 0), (r - .021, .03)], (0, 1, 0), preto, 56)
    for k in range(18): a = 2 * math.pi * k / 18; [parafuso(((r + .085) * math.cos(a), y + e * esp / 2, cz + (r + .085) * math.sin(a)), (0, e, 0), aco, .013) for e in (-1, 1)]
anteparo(.35, .60, 1.02)
# a porta redonda, aberta para o lado de lá, encostada na parede
def disco(p, eixo, r): e = Vector(eixo); roda(p, [(0, .05), (r * .55, .045), (r * .86, .02), (r, .02), (r, -.03), (0, -.03)], eixo, creme, 48); [parafuso(Vector(p) + (Vector((0, math.cos(a), math.sin(a))) if abs(e.x) > .5 else Vector((math.cos(a), 0, math.sin(a)))) * r * .92 + e * .02, eixo, aco, .012) for a in [k * math.pi / 8 for k in range(16)]]; valvula(Vector(p) + e * .06, eixo, .17, aco, latao)
disco((-.67, -.70, 1.02), (1, .06, 0), .57); [caixa((-.63, -.10 - k * .05, 1.02 + e * .16), (.10, .16, .05), aco, .01) for k in (0,) for e in (-1, 1)]
# sala além da porta: continuação do corredor, para dar fundo
caixa((0, -2.2, -.03), (2.2, 4.9, .06), chao, 0); caixa((0, -2.2, 2.42), (2.2, 4.9, .05), cinza, 0); caixa((0, -4.6, 1.2), (2.2, .06, 2.5), creme, 0)
for s in (-1, 1):
    for k in range(6): armario(s, -.95 - k * .62, .62, .02, 2.06, [creme, branco, verde][k % 3], .1)
    cano([(s * .45, -4.5, 2.2), (s * .45, .3, 2.2)], .035, creme if s < 0 else azul, 12); cano([(s * .33, -4.5, 2.25), (s * .33, .3, 2.25)], .022, latao, 10)
for y in (-1.3, -3.2): caixa((0, y, 2.31), (.20, .64, .05), branco, .012); caixa((0, y, 2.28), (.15, .58, .02), luz, .008, nome='lampada')
painel(1, -4.2, .5, .9, 1.9)
# extintor, quadro de avisos, placa da marca
ex = (W - .075, 4.02, .62)
# placa HRYZ (na parede da esquerda, em cima de um armário) e de compartimento
for s, y, z in ((-1, 5.0, 1.72), (1, 8.2, 1.70)): caixa((s * (W - .012), y, z), (.010, .44, .15), azul, .006); texto('HRYZ ANIMATION', (s * (W - .0185), y, z + .022), (0, -s, 0), (0, 0, 1), .052, branco, F); texto('CONVÉS 2  ·  CORREDOR B', (s * (W - .0185), y, z - .042), (0, -s, 0), (0, 0, 1), .026, branco, F); [parafuso((s * (W - .017), y + a * .20, z + b * .056), (-s, 0, 0), aco, .006) for a in (-1, 1) for b in (-1, 1)]
texto('2-B', (-.80, .41, 2.02), (-1, 0, 0), (0, 0, 1), .10, tinta, F)
# frente: anteparo com vão alto (a câmera começa perto dele)
caixa((0, L + .02, 2.40), (2.2, .08, .5), creme, .01)
for s in (-1, 1): caixa((s * (W + .28), L + .02, 1.2), (.52, .08, 2.5), creme, .01)
sai = sys.argv[sys.argv.index('--') + 1]
dg = C.evaluated_depsgraph_get(); print('OBJETOS', len(D.objects), 'TRI', sum(len(o.evaluated_get(dg).to_mesh().loop_triangles) if (o.evaluated_get(dg).to_mesh().calc_loop_triangles() or True) else 0 for o in D.objects if o.type in ('MESH', 'FONT')))
bpy.ops.wm.save_as_mainfile(filepath=sai)
