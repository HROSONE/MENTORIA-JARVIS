"""Base comum das cenas do arroz: duração por fala, luz de comida, ímã que vira, mãos."""
from gente_casa import *
from louca import *
from coisas import *
from arroz import *
from papa import *
import sys; sys.path.insert(0, AQ + '/..'); import roteiro as RT
def sv(t, a, b): u = max(0., min(1., (t - a) / (b - a))); return u * u * (3 - 2 * u)
def dur(i): b = RT.B[i - 1]; b = b if isinstance(b, dict) else dict(zip(('parte', 'fala', 'respiro'), b)); return int(round((len(b['fala'].split()) / 2.72 + b['respiro']) * 24 * 1.12))
def luz_comida(P, k=1.0, expo=-.30, lado=-1):
    """luz de foto de comida: contraluz pequena que brilha no molhado e uma lateral quente"""
    P = np.array(P, float); bpy.context.scene['expo'] = expo; brilha(E.preenche('contra', tuple(P + [lado * .30, .55, .42]), tuple(P), 17 * k, .16, (1, .95, .86))); brilha(E.preenche('frente_l', tuple(P + [-lado * .50, -.35, .54]), tuple(P), 3.0 * k, .22, (1, .93, .84)))
    for n, f in (('l_fr', .35), ('l_teto', .5)): D.objects[n].data.energy *= f
def sem_cartao():
    """líquido liso e parado espelha a luminária como um cartão branco boiando: aqui nenhuma luminária aparece no reflexo"""
    for o in D.objects:
        if o.type == 'LIGHT': o.visible_glossy = False
def liquido_calmo(ior=99):
    """óleo e água parados em cima de metal: o metal precisa das luminárias, então quem espelha menos é o líquido (cristal_99 não espelha luminária, então some o cartão branco)"""
    for m in D.materials:
        if m.name.startswith('cristal_') and m.name.split('_', 2)[2] in ('oleo_s', 'agua'): m.name = f"cristal_{ior}_{m.name.split('_', 2)[2]}"
def luz_panela(P, k=1.0):
    """luz que entra pela boca da panela: sem ela o fundo fica preto"""
    P = np.array(P, float); brilha(E.preenche('pan_l', tuple(P + [-.16, .14, .62]), tuple(P), 5.5 * k, .22, (1, .97, .92)))
def luz_gel(k=1.0):
    """luz da geladeira: macia de lado, com reflexo nos ímãs"""
    g = np.array([GEL[0] + .03, YIMA, ZIMA]); E.preenche('gel_1', tuple(g + [-.9, -1.3, .5]), tuple(g), 8.5 * k, .7, (1, .95, .88)); brilha(E.preenche('gel_2', tuple(g + [-.25, -.9, .75]), tuple(g), 3 * k, .25, (1, .97, .92)))
def vira_ima(I, k, t, N, tempo=.45):
    """o ímã k dá um pulo, vira e gruda de novo com um tranquinho"""
    o = I[k]; b = o.location.copy(); r0 = o.rotation_euler.z
    for f in range(N): u = min(1, max(0, (f / 24 - t) / tempo)); e = u * u * (3 - 2 * u); d = f / 24 - t - tempo; o.location = b + V(0, -.055 * math.sin(math.pi * u), 0); o.rotation_euler = (0, .10 * math.exp(-d * 9) * math.sin(d * 40) if d > 0 else 0, r0 + math.pi * e); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def treme(o, t0, t1, N, k=1.0, fase=0):
    r0 = o.rotation_euler.copy()
    for f in range(N): t = f / 24; w = max(0, min(1, (t - t0) * 6)) * max(0, min(1, (t1 - t) * 6)); o.rotation_euler = (r0.x, r0.y + .09 * k * w * math.sin(t * 38 + fase), r0.z + .16 * k * w * math.sin(t * 31 + fase)); o.keyframe_insert('rotation_euler', frame=f)
def colher_na_mao(A, LM, N, extra=None, zc=.060, lado=-.10, frente=.33):
    """Henrizinho sentado, colher em pé na mão direita e a esquerda na mesa. extra(A, t) muda a pose depois"""
    co = colher('colh', .0225, .0165); Q_ = lambda t: LM(frente, lado, MESA[2] + zc) + [0, 0, .012 * max(0, math.sin(t * 7.5)) ** 6]
    def pm(A, t): senta(A, LM, t, frente=8, baixa=-4); extra and extra(A, t); punho(A, LM, 'r', Q_(t), Z, LM.F * .2 + LM.E * .9, .0045); pousa(A, LM, 'l', LM(.30, .13, MESA[2] + .012), LM.F * .9 - LM.E * .3)
    A.gravar(0, N - 1, lambda t: pm(A, t))
    for f in range(N): segue_um(co, Q_(f / 24) + Z * .080, -Z, f, (0, 1, 0))
    return co
