#!/usr/bin/env python3
"""Converte capturas da CMU em BVH (espelho github.com/una-dinosauria/cmu-mocap) para o mesmo JSON de amc2json.py, a 30 fps.
Usar quando mocap.cs.cmu.edu estiver fora do ar.   uso: python3 -I bvh2json.py entrada.bvh saida.json [fps da captura]"""
import json, sys
import numpy as np
NOME = {'Hips': 'root', 'LeftUpLeg': 'lhipjoint', 'LeftLeg': 'lfemur', 'LeftFoot': 'ltibia', 'LeftToeBase': 'lfoot', 'LeftToeBase_fim': 'ltoes', 'RightUpLeg': 'rhipjoint', 'RightLeg': 'rfemur', 'RightFoot': 'rtibia', 'RightToeBase': 'rfoot', 'RightToeBase_fim': 'rtoes',
        'Spine': 'lowerback', 'Spine1': 'upperback', 'Neck': 'thorax', 'Neck1': 'lowerneck', 'Head': 'upperneck', 'Head_fim': 'head', 'LeftArm': 'lclavicle', 'LeftForeArm': 'lhumerus', 'LeftHand': 'lradius', 'LeftFingerBase': 'lwrist', 'LeftHandIndex1': 'lhand', 'RightArm': 'rclavicle', 'RightForeArm': 'rhumerus', 'RightHand': 'rradius', 'RightFingerBase': 'rwrist', 'RightHandIndex1': 'rhand'}
ORDEM = 'root lhipjoint lfemur ltibia lfoot ltoes rhipjoint rfemur rtibia rfoot rtoes lowerback upperback thorax lowerneck upperneck head lclavicle lhumerus lradius lwrist lhand rclavicle rhumerus rradius rwrist rhand'.split()
PEITO = [0.0405, 1.0058, 0.0229]                                        # medido comparando 18_08 nos dois formatos
def rot(e, a):
    a = np.radians(a); c, s, z, u = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
    m = {'X': [[u, z, z], [z, c, -s], [z, s, c]], 'Y': [[c, z, s], [z, u, z], [-s, z, c]], 'Z': [[c, -s, z], [s, c, z], [z, z, u]]}[e]
    return np.moveaxis(np.array(m), 2, 0)
def main(ent, sai, fps=None):
    L = open(ent, encoding='latin1').read().split('\n'); J = []; pilha = []; k = 0
    while not L[k].strip().startswith('MOTION'):
        p = L[k].split(); k += 1
        if not p: continue
        if p[0] in ('ROOT', 'JOINT'): J.append(dict(n=p[1], pai=pilha[-1] if pilha else -1, can=[])); at = len(J) - 1
        elif p[0] == 'End': J.append(dict(n=J[pilha[-1]]['n'] + '_fim', pai=pilha[-1], can=[])); at = len(J) - 1
        elif p[0] == '{': pilha.append(at)
        elif p[0] == '}': pilha.pop()
        elif p[0] == 'OFFSET': J[at]['off'] = np.array([float(x) for x in p[1:4]])
        elif p[0] == 'CHANNELS': J[at]['can'] = p[2:]
    dt = float(L[k + 2].split()[-1]); D = np.array([[float(x) for x in l.split()] for l in L[k + 3:] if l.strip()]); f = float(fps) if fps else round(1 / dt); D = D[1::max(1, round(f / 30))]      # o quadro 0 do BVH é a pose T
    c = 0; N = len(D); R = []; P = []
    for j in J:
        r = np.repeat(np.eye(3)[None], N, 0); o = np.repeat(j['off'][None], N, 0)
        for q in j['can']:
            v = D[:, c]; c += 1
            if q.endswith('position'):
                o = o.copy(); i = 'XYZ'.index(q[0]); o[:, i] = v
            else: r = r @ rot(q[0], v)
        if j['pai'] < 0: R.append(r); P.append(o)
        else: a = j['pai']; R.append(R[a] @ r); P.append(P[a] + np.einsum('nij,nj->ni', R[a], o))
    # o BVH omite o osso do peito (thorax): recoloca o pedaço entre Spine1 e o pescoço, no eixo do peito, e sobe tudo que vem acima dele
    n = {j['n']: i for i, j in enumerate(J)}; s1 = n['Spine1']; alt = np.linalg.norm(J[s1]['off']); peito = np.einsum('nij,j->ni', R[s1], np.array(PEITO) * alt)
    for i, j in enumerate(J):
        a = i
        while a > 0 and a != s1: a = J[a]['pai']
        if a == s1 and i != s1: P[i] = P[i] + peito
    I = {NOME[j['n']]: i for i, j in enumerate(J) if j['n'] in NOME}; falta = [x for x in ORDEM if x not in I]; assert not falta, falta
    E = 0.0254 / 0.45; Q = np.concatenate([P[I[n]] for n in ORDEM], 1) * E
    json.dump(dict(fps=30, juntas=ORDEM, quadros=np.round(Q, 4).tolist()), open(sai, 'w'), separators=(',', ':')); print(sai, N / 30, 's')
main(*sys.argv[1:])
