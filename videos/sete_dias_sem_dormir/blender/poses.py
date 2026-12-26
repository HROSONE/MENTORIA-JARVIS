"""Poses do Henrizinho prontas para as cenas do filme. L = Lugar(pos, giro): L.F (frente dele), L.E (esquerda dele), L(f, e, z) = ponto do mundo. Ângulos em graus, t em segundos.
Regras do dono: braço nunca colado no corpo nem atravessando; nada parado de verdade (respira e balança); expressão natural."""
import math, numpy as np
from atuar import curva, rot, un
Z = np.array([0, 0, 1.])
_D = lambda i, m, r, p, t, leque=0: dict(index=i, middle=m, ring=r, pinky=p, polegar=t, leque=leque); _R, _F, _G = (-15, -8, -7), (64, 92, 16), (65, 93, 18)      # em repouso os dedos já têm uns 40 graus de curva: reto = negativo
APONTA, ABERTA, DOIS = _D(_R, _F, _G, _G, .95), _D((-14, -8, -7), (-16, -7, -4), (-15, -6, -5), (-13, -8, -1), -.10, 7), _D(_R, (-16, -7, -4), _G, _G, .95, 9)
_P = [(.70, .20, .62), (.48, -.80, .30), (.12, -.98, -.18)]                                   # polegar deitado por cima dos dedos dobrados
for _k in (APONTA, DOIS): _k['pol'] = _P; _k is APONTA and _k.update(junta=dict(ring=4, pinky=13))
CONVERSA = _D((-4, 2, 0), (0, 6, 4), (4, 9, 5), (6, 10, 6), .05, 4)                # mão de quem está explicando: aberta, mole
PINCA = _D((34, 40, 18), (46, 48, 24), (56, 56, 30), (60, 58, 32), .72)                         # polegar e indicador segurando um fio, uma chave
PINCA['pol'] = [(.45, .35, .82), (.75, -.10, .65), (.80, -.58, .10)]; PINCA['junta'] = dict(pinky=10)
CONTROLE = _D((22, 40, 24), (48, 58, 34), (54, 62, 36), (56, 62, 36), .80)                       # em volta da pega do controle, polegares em cima
class Lugar:
    def __init__(s, pos, giro): g = math.radians(giro); s.pos, s.giro = pos, giro; s.o = np.array([pos[0], pos[1], 0.]); s.F = np.array([math.sin(g), -math.cos(g), 0]); s.E = np.array([math.cos(g), math.sin(g), 0])
    def __call__(s, f, e, z): return s.o + s.F * f + s.E * e + Z * z
LADOS = (('l', 1), ('r', -1))
def corpo(A, L, t, alt, frente=0, lado=0, torce=0, baixa=0, vira=0, inclina=0, resp=1.0, desloca=(0, 0), vida=1.0, ritmo=3.4):
    """bacia na altura alt, coluna e cabeça, com respiração e micromovimento; devolve a respiração (-1..1). frente = quanto o tronco se inclina; baixa = para onde o ROSTO aponta no mundo (0 = reto em frente, + = chão)"""
    v = A.vivo; r = math.sin(t * 2 * math.pi / ritmo) * resp; A.anda('pelvis', L.F * desloca[0] + L.E * (desloca[1] + lado * .002) + Z * (alt - .729)); X, Y = A._eixos(); f = float(frente) + vida * .5 * v(0, t) + .6 * r
    A.gira('pelvis', rot(X, f * .35)); A.tronco(frente=f * .85, lado=lado + vida * .4 * v(1, t), torce=torce); A.cabeca(baixa=max(-38, min(38, baixa - f * 1.2)) + vida * .6 * v(2, t), vira=vira + vida * .8 * v(3, t), inclina=inclina + vida * .5 * v(4, t)); return r
def pes_sentado(A, L, frente=.36, abre=.115, fora=.15, dif=.02):
    for l, s in LADOS: A.perna(l, L(frente + s * dif, s * abre, .057), L.F + L.E * s * .12 + Z * .5, L.F + L.E * s * fora)
def pes_em_pe(A, L, frente=0.0, abre=.095, fora=.18, dif=.03, desloca=(0, 0)):
    for l, s in LADOS: A.perna(l, L(desloca[0] + frente + s * dif, desloca[1] + s * abre, .057), L.F + L.E * s * .15, L.F + L.E * s * fora)
def na_beirada(A, L, topo, r=0, t=0, abre=.275, frente=.05, ombro=6, so=None, aperta=0.0):
    """mãos agarradas na beirada da cama, cotovelos para fora"""
    for l, s in LADOS:
        if so and l != so: continue
        A.braco(l, L(frente + .003 * A.vivo(6 + s, t), s * abre, topo + .040), L.E * s - L.F * .75, L.F * .80 - Z * .52 + L.E * s * .22, -Z * .85 - L.F * .45, pose='segura', ombro=ombro + 1.2 * r + aperta)
def nas_coxas(A, L, alt, r=0, t=0, frente=.215, abre=.135, ombro=2, so=None, pose='mesa', cot=.55):
    for l, s in LADOS:
        if so and l != so: continue
        A.braco(l, L(frente + .003 * A.vivo(6 + s, t), s * abre, alt + .062), L.E * s * cot - L.F * .60 - Z * .2, L.F * .95 - L.E * s * .22 - Z * .22, -Z - L.E * s * .12, pose=pose, ombro=ombro + 1.2 * r)
def olhos(A, L, pose, t):
    """ponto do mundo entre os dois olhos no segundo t (para a câmera e o foco seguirem o rosto de verdade)"""
    A.zera(); pose(A, t); i = A.ix['head']; p0 = np.append(L.o + rot(Z, L.giro) @ np.asarray(A.D['olho'], float), 1.0); return (A.M[i] @ np.linalg.inv(A.R0[i]) @ p0)[:3]
def em_volta(centro, L, giro, sobe, dist):
    """câmera em volta de um ponto: giro 0 = de frente para ele, + = para a esquerda DELE (graus); sobe em graus"""
    g, e = math.radians(giro), math.radians(sobe); return np.asarray(centro) + (L.F * math.cos(g) + L.E * math.sin(g)) * math.cos(e) * dist + Z * math.sin(e) * dist
def palma(A, l):
    """centro da palma, direção dos dedos, para onde a palma olha e o lado do indicador"""
    h, m = A.P('hand_' + l), A.P('middle_01_' + l); d = un(m - h); la = un(A.P('index_01_' + l) - A.P('pinky_01_' + l)); n = un(np.cross(d, la) * (1 if l == 'l' else -1)); return h * .35 + m * .65, d, n, un(la - d * (la @ d))
def prende(o, p, x, z, f):
    """põe o objeto no ponto p com o eixo X dele em x e o Z em z (mundo), no quadro f"""
    from mathutils import Matrix as Mx
    z = un(z); x = un(np.asarray(x, float) - z * (np.asarray(x, float) @ z)); y = np.cross(z, x); o.rotation_mode = 'QUATERNION'; qt = Mx(np.stack([x, y, z], 1).tolist()).to_quaternion()
    if o.get('_f') is not None and o.rotation_quaternion.dot(qt) < 0: qt.negate()
    o['_f'] = f; o.location = p; o.rotation_quaternion = qt; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
def mao_alta(A, L, l, p, dd, pa, pose, w=1.0, cot=.42, ombro=1):
    """leva a mão até p (frente, esquerda, altura) misturando com a pose que já estava; cotovelo para baixo e um pouco para fora, longe da costela"""
    from captura import mistura
    if w <= 0: return
    s = 1 if l == 'l' else -1; Ma = A.M.copy(); A.braco(l, L(*p), L.E * s * cot - Z - L.F * .30, dd, pa, pose=pose, ombro=ombro); A.M = mistura(A, Ma, A.M, w)
PAPEL = dict(PINCA, index=(42, 40, 10), middle=(44, 42, 14), ring=(46, 44, 16), pinky=(49, 46, 18))      # polegar de um lado e dedos quase juntos do outro: folha, barra, tampa
def pinca(A, L, l, alvo, dd, pa, pose=None, w=1.0, cot=.5, ombro=2, voltas=5, diz=None, eixo=None, fio=None):
    """a mão se ajeita até o MEIO entre a ponta do polegar e a do indicador cair em alvo (no espaço em que a pose está sendo feita): segura papel, barra, tampa sem furar nem boiar.
    eixo = direção do polegar para o indicador, atravessando a coisa segurada; com ele, dd é só a preferência de para onde os dedos apontam e pa é ignorado"""
    from captura import mistura
    if w <= 0: return
    pose = PINCA if pose is None else pose; s = 1 if l == 'l' else -1; M0 = A.M.copy(); alvo = np.asarray(alvo, float); pta = lambda n: A.P(n) + un(A.P(n) - A.P(n.replace('_03_', '_02_'))) * (.019 if 'thumb' in n else .016); base = lambda a, b: np.stack([un(a), un(np.cross(a, b)), np.cross(un(a), un(np.cross(a, b)))], 1)
    def faz(m, dd, pa): A.M = M0.copy(); A.braco(l, m, L.E * s * cot - Z - L.F * .30, dd, pa, pose=pose, ombro=ombro); return pta('thumb_03_' + l), pta('index_03_' + l)
    m = alvo - un(dd) * .10
    if fio is not None:                                                                    # caneta, cabo, corda: dd e pa mandam, e a mão só gira o mínimo para a pinça ficar atravessada no fio
        a, b = faz(m, dd, pa); x = un(b - a); h = un(np.asarray(fio, float)); y = un(x - h * (x @ h)); v_ = np.cross(x, y); c_ = float(x @ y); K_ = np.array([[0, -v_[2], v_[1]], [v_[2], 0, -v_[0]], [-v_[1], v_[0], 0]]); R = np.eye(3) + K_ + K_ @ K_ / (1 + c_); d1 = un(dd); p1 = un(np.asarray(pa, float) - d1 * (np.asarray(pa, float) @ d1)); dd, pa = R @ d1, R @ p1; m = alvo - dd * .10
    if eixo is not None:
        a, b = faz(m, dd, pa); d1 = un(dd); p1 = un(np.asarray(pa, float) - d1 * (np.asarray(pa, float) @ d1)); R = base(eixo, dd) @ base(b - a, d1).T; dd, pa = R @ d1, R @ p1; m = alvo - dd * .10
    for _ in range(voltas): a, b = faz(m, dd, pa); m = m + alvo - (a + b) / 2
    if diz and not getattr(A, 'dito_' + diz, 0): setattr(A, 'dito_' + diz, 1); print('PINCA', diz, 'erro', np.round(np.linalg.norm(alvo - (a + b) / 2), 4), 'abertura', np.round(np.linalg.norm(a - b), 4), 'eixo', np.round(un(b - a), 2), 'dedos', np.round(dd, 2), 'punho', np.round(A.P('hand_' + l), 3))
    A.M = mistura(A, M0, A.M, w)
