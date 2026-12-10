# Animações do monstro (executado por criar_monstro.py, que já tem ARM, OSSOS, cena, Vector, Euler, math).
# Cada osso gira em torno dos eixos do MUNDO na pose de repouso (como se o pai estivesse parado) e o pai carrega o filho.
# Eixos: X = esquerda/direita (girar em +X inclina para baixo o que aponta para a frente e joga para trás o que aponta para baixo),
#        Y = frente/trás (rolar de lado), Z = vertical (virar). O monstro olha para -Y.
# Atalhos: braço/perna para a frente = X negativo; cabeça para baixo = X positivo; mandíbula abre com X positivo;
#          afastar o braço do corpo: lado L (x>0) = Y negativo, lado R = Y positivo (a função abd() já cuida disso).
FPS = 30
cena.render.fps = FPS
REPOUSO = {b.name: b.matrix_local.to_3x3() for b in ARM.data.bones}
PB = ARM.pose.bones
for pb in PB: pb.rotation_mode = 'QUATERNION'

def rot_local(nome, rx=0.0, ry=0.0, rz=0.0):
    B = REPOUSO[nome]; R = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix()
    return (B.inverted() @ R @ B).to_quaternion()
def suave(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
def mix(a, b, t):
    """mistura duas poses (dicionários osso -> (rx, ry, rz) e 'loc' -> (x, y, z))."""
    out = {}
    for k in set(a) | set(b):
        va = a.get(k, (0, 0, 0)); vb = b.get(k, (0, 0, 0)); out[k] = tuple(va[i] + (vb[i] - va[i]) * t for i in range(3))
    return out
def soma(*ps):
    out = {}
    for p in ps:
        for k, v in p.items():
            o = out.get(k, (0, 0, 0)); out[k] = tuple(o[i] + v[i] for i in range(3))
    return out
def abd(lado, graus): return -graus if lado == 'L' else graus      # afastar o braço/perna do corpo (rotação em Y)

def aplicar(pose, quadro):
    for pb in PB:
        r = pose.get(pb.name, (0, 0, 0))
        pb.rotation_quaternion = rot_local(pb.name, *r); pb.keyframe_insert('rotation_quaternion', frame=quadro)
    loc = Vector(pose.get('loc', (0, 0, 0)))
    PB['Raiz'].location = REPOUSO['Raiz'].inverted() @ loc; PB['Raiz'].keyframe_insert('location', frame=quadro)

def clipe(nome, quadros, f, laco=True, passo=1):
    act = bpy.data.actions.new(nome); act.use_fake_user = True
    if ARM.animation_data is None: ARM.animation_data_create()
    ARM.animation_data.action = act
    ultimo = quadros if laco else quadros - 1                 # no laço o último quadro repete o primeiro
    for q in list(range(0, ultimo, passo)) + [ultimo]:
        aplicar(f(q / quadros if laco else q / max(1, quadros - 1)), q + 1)
    for fc in act.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
    tr = ARM.animation_data.nla_tracks.new(); tr.name = nome; tr.strips.new(nome, 1, act); tr.mute = True
    log('animação', nome, quadros, 'quadros')
    return act

def cauda(fase, amp_z=6.0, amp_x=0.0, base_x=0.0):
    return {f'Cauda{i + 1}': (base_x + amp_x * math.sin(fase - i * 0.6), 0, amp_z * math.sin(fase - i * 0.55)) for i in range(6)}

# ------------------------------------------------------------------ poses-base
DEITADO = {'loc': (0, 0.10, -0.62), 'Quadril': (40, 0, 0), 'Coluna1': (6, 0, 0), 'Peito': (4, 0, 0), 'Pescoco': (-14, 0, 0), 'Cabeca': (-14, 0, 8),
           'Braco.L': (-58, abd('L', 22), 0), 'Braco.R': (-58, abd('R', 22), 0), 'Antebraco.L': (-12, 0, 0), 'Antebraco.R': (-12, 0, 0),
           'Mao.L': (35, 0, 0), 'Mao.R': (35, 0, 0), 'Coxa.L': (62, abd('L', 8), 0), 'Coxa.R': (62, abd('R', 8), 0),
           'Canela.L': (-18, 0, 0), 'Canela.R': (-18, 0, 0), 'Pe.L': (40, 0, 0), 'Pe.R': (40, 0, 0), 'Mandibula': (6, 0, 0),
           **{f'Cauda{i + 1}': (-4 if i == 0 else 0, 0, 4 * i) for i in range(6)}}
SENTADO = {'loc': (0, 0.12, -0.34), 'Quadril': (-34, 0, 0), 'Coluna2': (4, 0, 0), 'Peito': (6, 0, 0), 'Pescoco': (8, 0, 0), 'Cabeca': (12, 0, 0),
           'Coxa.L': (-62, abd('L', 14), 0), 'Coxa.R': (-62, abd('R', 14), 0), 'Canela.L': (88, 0, 0), 'Canela.R': (88, 0, 0),
           'Pe.L': (-30, 0, 0), 'Pe.R': (-30, 0, 0), 'Braco.L': (24, abd('L', 14), 0), 'Braco.R': (24, abd('R', 14), 0),
           'Antebraco.L': (-10, 0, 0), 'Antebraco.R': (-10, 0, 0), 'Cauda1': (32, 0, 0), 'Cauda2': (8, 0, 0)}

# ------------------------------------------------------------------ clipes
def parado(t):
    r = math.sin(2 * math.pi * t)
    return soma({'loc': (0, 0, 0.012 * r), 'Coluna2': (-1.5 * r, 0, 0), 'Peito': (-2.0 * r, 0, 0), 'Pescoco': (1.5 * r, 0, 0),
                 'Cabeca': (2 * math.sin(2 * math.pi * t + 1), 0, 6 * math.sin(2 * math.pi * t * 1)), 'Mandibula': (3 + 2 * r, 0, 0),
                 'Braco.L': (1.2 * r, 0, 0), 'Braco.R': (1.2 * r, 0, 0)}, cauda(2 * math.pi * t, 4))

def membros(t, amp_b, amp_p, lev_b, lev_p, ofs):
    p = {}
    for nome, lado, o in (('b', 'L', ofs[0]), ('b', 'R', ofs[1]), ('p', 'L', ofs[2]), ('p', 'R', ofs[3])):
        th = 2 * math.pi * (t + o); s = math.sin(th); lev = max(0.0, math.cos(th)) ** 1.5
        if nome == 'b':
            p['Braco.' + lado] = (-amp_b * s, 0, 0); p['Antebraco.' + lado] = (lev_b * lev, 0, 0); p['Mao.' + lado] = (-0.6 * lev_b * lev, 0, 0)
            p['Dedos.' + lado] = (-0.3 * lev_b * lev, 0, 0)
        else:
            p['Coxa.' + lado] = (-amp_p * s, 0, 0); p['Canela.' + lado] = (lev_p * lev, 0, 0); p['Pe.' + lado] = (-0.7 * lev_p * lev + 6 * s, 0, 0)
    return p

def andar(t):
    w = 2 * math.pi * t
    return soma(membros(t, 20, 18, 34, 34, (0.0, 0.5, 0.5, 0.0)),
                {'loc': (0, 0, 0.035 * math.cos(2 * w)), 'Quadril': (0, 0, 4 * math.sin(w)), 'Peito': (0, 3 * math.sin(w), -5 * math.sin(w)),
                 'Cabeca': (2 * math.cos(2 * w), 0, 4 * math.sin(w)), 'Mandibula': (4, 0, 0)}, cauda(w, 7))

def correr(t):
    w = 2 * math.pi * t
    return soma(membros(t, 32, 28, 55, 55, (0.0, 0.07, 0.5, 0.57)),
                {'loc': (0, 0, 0.09 * max(0.0, math.sin(w + 0.6)) - 0.04), 'Quadril': (5 * math.sin(w), 0, 0), 'Coluna1': (7 * math.sin(w), 0, 0),
                 'Peito': (-6 * math.sin(w), 0, 0), 'Cabeca': (6 * math.sin(w) + 8, 0, 0), 'Mandibula': (14 + 6 * math.sin(2 * w), 0, 0)},
                cauda(w, 5, 6, 8))

def rugir(t):
    k = suave(t / 0.22) * (1 - suave((t - 0.80) / 0.20)); tremor = math.sin(t * 90) * (0.22 < t < 0.80)
    alto = {'loc': (0, 0.05, 0.12), 'Quadril': (-24, 0, 0), 'Peito': (-6, 0, 0), 'Pescoco': (-10, 0, 0), 'Cabeca': (-22, 0, 0), 'Mandibula': (40, 0, 0),
            'Braco.L': (-28, abd('L', 30), 0), 'Braco.R': (-28, abd('R', 30), 0), 'Antebraco.L': (-30, 0, 0), 'Antebraco.R': (-30, 0, 0),
            'Mao.L': (-20, 0, 0), 'Mao.R': (-20, 0, 0), 'Dedos.L': (-30, 0, 0), 'Dedos.R': (-30, 0, 0), **cauda(0, 0, 0, 10)}
    p = mix({}, alto, k)
    return soma(p, {'Cabeca': (0, 0, 4 * tremor * k), 'Mandibula': (4 * tremor * k, 0, 0), 'Peito': (1.5 * tremor * k, 0, 0)}, cauda(t * 20, 6 * k))

def atacar(t):
    if t < 0.42: k = suave(t / 0.42); a = mix({}, {'Braco.R': (-125, abd('R', 18), 0), 'Antebraco.R': (40, 0, 0), 'Peito': (-6, 0, 14), 'Quadril': (-12, 0, 0),
                                                    'Cabeca': (-8, 0, -6), 'Mandibula': (28, 0, 0), 'Braco.L': (-10, 0, 0)}, k)
    elif t < 0.60:
        k = suave((t - 0.42) / 0.18)
        a = mix({'Braco.R': (-125, abd('R', 18), 0), 'Antebraco.R': (40, 0, 0), 'Peito': (-6, 0, 14), 'Quadril': (-12, 0, 0), 'Cabeca': (-8, 0, -6), 'Mandibula': (28, 0, 0), 'Braco.L': (-10, 0, 0)},
                {'loc': (0, -0.30, -0.06), 'Braco.R': (-30, abd('R', 5), 0), 'Antebraco.R': (-5, 0, 0), 'Peito': (14, 0, -10), 'Quadril': (8, 0, 0), 'Cabeca': (10, 0, 4), 'Mandibula': (34, 0, 0), 'Braco.L': (8, 0, 0)}, k)
    else:
        k = suave((t - 0.60) / 0.40)
        a = mix({'loc': (0, -0.30, -0.06), 'Braco.R': (-30, abd('R', 5), 0), 'Antebraco.R': (-5, 0, 0), 'Peito': (14, 0, -10), 'Quadril': (8, 0, 0), 'Cabeca': (10, 0, 4), 'Mandibula': (34, 0, 0), 'Braco.L': (8, 0, 0)}, {}, k)
    return soma(a, cauda(t * 8, 8))

def cansado(t):
    r = math.sin(2 * math.pi * t)
    return soma({'loc': (0, 0, -0.10 + 0.02 * r), 'Quadril': (6, 0, 0), 'Coluna2': (4 + 3 * r, 0, 0), 'Peito': (8 - 3 * r, 0, 0), 'Pescoco': (14, 0, 0),
                 'Cabeca': (22 + 3 * r, 0, -6), 'Mandibula': (14 + 8 * r, 0, 0), 'Braco.L': (8, abd('L', 4), 0), 'Braco.R': (8, abd('R', 4), 0),
                 'Antebraco.L': (10, 0, 0), 'Antebraco.R': (10, 0, 0), 'Canela.L': (8, 0, 0), 'Canela.R': (8, 0, 0)}, cauda(0, 0, 0, -6))

def cair(t):
    if t < 0.55: k = suave(t / 0.55) ** 1.6
    else: k = 1 + 0.06 * math.sin((t - 0.55) / 0.45 * math.pi * 2) * (1 - (t - 0.55) / 0.45)   # quica no chão
    meio = mix({}, {'Cabeca': (30, 0, 15), 'Pescoco': (10, 0, 0), 'Mandibula': (30, 0, 0)}, min(1, t / 0.3))
    return soma(mix(meio, DEITADO, k), {})

def deitado(t):
    r = math.sin(2 * math.pi * t)
    return soma(DEITADO, {'Coluna2': (1.5 * r, 0, 0), 'Peito': (-1.5 * r, 0, 0), 'Mandibula': (2 + 3 * r, 0, 0), 'Cabeca': (0, 0, 2 * r)})

def sentado(t):
    r = math.sin(2 * math.pi * t)
    return soma(SENTADO, {'Coluna2': (-1.5 * r, 0, 0), 'Peito': (-1.5 * r, 0, 0), 'Cabeca': (0, 0, 8 * math.sin(math.pi * t * 2 + 1))}, cauda(2 * math.pi * t, 3))

def comer(t):
    w = 2 * math.pi * t; mastiga = max(0.0, math.sin(2 * w))
    braco = {'Braco.R': (6, abd('R', -20), 0), 'Antebraco.R': (-122, 0, 0), 'Mao.R': (-20, 0, 0), 'Dedos.R': (-35, 0, 0),
             'Braco.L': (14, abd('L', 4), 0), 'Antebraco.L': (-30, 0, 0)}
    leva = 0.5 - 0.5 * math.cos(w)                                               # leva a mão à boca e volta um pouco
    return soma(SENTADO, mix({'Braco.R': (14, 0, 0), 'Antebraco.R': (-80, 0, 0)}, braco, 0.5 + 0.5 * leva),
                {'Mandibula': (6 + 16 * mastiga, 0, 0), 'Cabeca': (-6 + 4 * mastiga, 0, 0)})

def feliz(t):
    w = 2 * math.pi * t; bL = math.sin(2 * w); bR = math.sin(2 * w + math.pi)
    return soma({'loc': (0, 0.06, 0.10 + 0.03 * abs(math.sin(2 * w))), 'Quadril': (-30, 0, 0), 'Peito': (-4, 0, 0), 'Cabeca': (-18, 0, 8 * math.sin(w)),
                 'Mandibula': (24 + 6 * math.sin(4 * w), 0, 0),
                 'Braco.L': (12 - 12 * bL, abd('L', -28), 0), 'Braco.R': (12 - 12 * bR, abd('R', -28), 0),
                 'Antebraco.L': (-118 + 12 * bL, 0, 0), 'Antebraco.R': (-118 + 12 * bR, 0, 0), 'Mao.L': (-20, 0, 0), 'Mao.R': (-20, 0, 0)}, cauda(w * 2, 12, 6, 8))

CLIPES = [('Parado', 60, parado, True), ('Andar', 40, andar, True), ('Correr', 24, correr, True), ('Rugir', 72, rugir, False),
          ('Atacar', 36, atacar, False), ('Cansado', 60, cansado, True), ('Cair', 40, cair, False), ('Deitado', 60, deitado, True),
          ('Comer', 60, comer, True), ('Feliz', 48, feliz, True), ('Sentado', 60, sentado, True)]
for nome, nq, f, laco in CLIPES: clipe(nome, nq, f, laco)
ARM.animation_data.action = bpy.data.actions['Parado']
cena.frame_start = 1; cena.frame_end = 60
