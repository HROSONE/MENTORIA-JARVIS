#!/usr/bin/env python3
# MONTAGEM do filme (24 qps). Tempos em segundos do filme: a narração (voz_final.wav) já está fechada, com os respiros. Gera linha.json. Conferir arquivos: python3 planos.py falta
#   S(t, 'cena', ini) quadros em midia/f/<cena>    F(t, 'foto', de, ate) foto com câmera [x, y, largura] em fração    G(t, 'desenho') js/g_marte.js    T(t, TÍTULO, sub) título
import json, os, sys
A = os.path.dirname(os.path.abspath(__file__)); P, TT = [], []; FIM = 535.6; AV = 'animação da Nasa'
def S(t, src, ini=0, **o): P.append(dict(k='seq', t0=t, src=src, ini=ini, **o))
def F(t, f, de, ate, **o): P.append(dict(k='foto', t0=t, f=f, de=de, ate=ate, **o))
def G(t, g, **o): P.append(dict(k='g', t0=t, g=g, **o))
def T(t, txt, sub='', dur=2.8, **o): TT.append(dict(t0=t, t1=round(t + dur, 2), txt=txt, sub=sub, tipo='termo', **o))
C, FU, CL, PR = dict(tr='chicote'), dict(tr='fusao'), dict(tr='clarao'), dict(tr='preto')
# ---- abertura
S(0, 'esp', 0, fps=30); S(2.55, 'esp', 345, fps=30, **CL); S(4.62, 'n6', 62)                                    # nave de perto; Marte; o botão que diz AGORA NÃO
S(8.18, 'esp', 150, fps=30, vel=2.2, **C); T(8.5, 'DE 6 A 9 MESES', 'só a ida', 2.0)
S(10.55, 'm_mala'); G(14.45, 'tanque'); F(17.05, 'deserto', [.30, .55, .52], [.62, .50, .46]); T(17.4, 'NENHUMA PESSOA', 'jamais pisou em Marte', 2.3); F(19.72, 'curiosity', [.66, .40, .42], [.66, .36, .34]); G(20.80, 'conta', **C)
# ---- 1 o dia de ir
S(24.85, 'k0'); T(27.75, 'O DIA DE SAIR', 'parte 1', 1.45, estilo='manchete'); G(29.18, 'calend', **C); G(33.0, 'pista')
S(50.05, 'm_campo', **C); S(61.05, 'esp', 40, fps=30, **CL); G(62.66, 'mira'); G(72.88, 'alinha', **FU); T(79.4, 'A CADA 26 MESES', 'dois anos e pouco', 2.2)
G(81.62, 'porta', modo='ciclo'); S(86.12, 'm_onibus', **C); S(92.95, 'base', filtro='brightness(1.55) contrast(.96)', zoom=[1.0, 1.12], foco=[.5, .7]); T(96.0, 'JANELA DE LANÇAMENTO', '', 1.7, estilo='maquina'); G(97.68, 'porta', modo='agora')
G(101.86, 'tres'); F(105.05, 'gemeas1', [.42, .55, .90], [.52, .50, .74]); T(107.2, 'ESCAPADE', 'as gêmeas da Nasa', 2.2, estilo='maquina'); F(109.55, 'ng1', [.5, .80, 1.0], [.5, .22, 1.0], reto=1); F(111.5, 'ng2', [.5, .62, 1.0], [.5, .30, .80]); T(110.0, 'NOVEMBRO DE 2025', 'saíram um ano antes', 2.6); G(113.42, 'gemeas', **C)
F(119.38, 'gemeas2', [.5, .43, 1.0], [.60, .47, .66]); G(123.38, 'plano'); S(127.35, 'qua', 0, **FU)
# ---- 2 a estrada
S(139.35, 'sobe', 6, treme=5, filtro='brightness(1.4)', zoom=[1.1, 1.2], foco=[.5, .75]); S(141.05, 'cab', 0)
S(151.45, 'esp', 0, fps=30); S(155.65, 'esp', 126, fps=30, vel=.8); S(159.12, 'm_bici', **C); G(163.92, 'lua', **C); S(165.78, 'esp', 165, fps=30, vel=1.35); T(166.6, 'DE 6 A 9 MESES', 'quase uma gravidez', 3.0); S(169.72, 'n1')
F(183.14, 'comida', [.5, .55, .95], [.46, .48, .74]); G(186.18, 'agua', **C); S(195.62, 'n2'); G(198.2, 'osso', **C); S(205.2, 'esteira'); S(208.6, 'esteira2'); T(206.6, '2 HORAS POR DIA', 'todo santo dia', 2.0)
F(210.52, 'mir', [.50, .50, .98], [.55, .47, .30]); T(213.2, 'VALERI POLIAKOV', 'médico e cosmonauta russo', 2.6, estilo='maquina'); G(215.95, 'dias', **FU); S(222.28, 'm_poli', **C); T(229.0, '“DÁ PRA IR PRA MARTE”', '', 1.8, estilo='maquina')
G(230.92, 'audios', **FU); S(243.55, 'n3', vel=.98); G(251.05, 'luz', **FU); G(257.62, 'longe', **FU)
# ---- 3 sete minutos
S(260.62, 'n4'); S(265.46, 'edl_capsula', 34, aviso=AV); T(265.7, 'QUASE 20 MIL KM/H', '', 1.8); S(267.5, 'edl_fogo', 4, aviso=AV); T(267.75, '7 MINUTOS', 'pra parar', 1.9, estilo='manchete'); G(269.66, 'socorro', **C); S(278.0, 'k3')
S(283.75, 'edl_paraq', 60, aviso=AV); S(285.65, 'real_chao', vel=1.4); S(287.9, 'real_cabo', 6); T(287.0, '7 MINUTOS DE TERROR', '', 2.8, estilo='manchete')
S(289.98, 'real_perto', vel=1.0, zoom=[1.80, 1.86], foco=[1.0, .62]); F(291.9, 'guindaste', [.44, .52, .92], [.44, .55, .70]); G(294.3, 'pesada', **C); F(301.75, 'encosta', [.36, .60, .66], [.33, .42, .58]); S(306.0, 'esp', 352, fps=30, **FU); S(308.28, 'n4', 68, treme=4)
S(310.15, 'edl_fogo', 40, treme=6, aviso=AV); S(310.95, 'real_paraq', 60); S(311.75, 'edl_cai', 6, aviso=AV); S(312.2, 'edl_motor', 40, treme=5, aviso=AV); S(312.75, 'edl_poeira', 40, treme=4, aviso=AV); S(313.68, 'm_pousou', **CL)
# ---- 4 a porta fechada
S(317.62, 'm_pisa'); S(319.95, 'm_pulo', vel=0.97); S(323.95, 'm_tarde', **FU); S(327.0, 'm_terra_por', **C); S(330.72, 'm_azul', **C); T(332.7, 'PÔR DO SOL AZUL', 'foto de verdade do robô Curiosity', 3.2)
G(339.6, 'pontinho', fs=['terra_ceu']); G(346.4, 'mergulho', fs=['terra_ceu', 'seq:m_bici:36', 'seq:k1:40', 'seq:k3:60', 'seq:m_campo:72', 'seq:k2:150', 'seq:qua:200']); S(353.05, 'm_rosto', **FU); S(355.9, 'm_pedra'); S(359.6, 'm_volta', 10); S(360.45, 'n6')
G(366.72, 'sumiu', **C); G(378.68, 'porta', modo='fechada', **FU); G(385.62, 'linhaT', **C); S(397.05, 'n5', **FU, vel=0.975); G(408.02, 'solmeio', **C); S(417.9, 'm_so', **FU)
# ---- fim
F(422.28, 'rastro', [.18, .60, .44], [.60, .55, .44], reto=1, **FU); F(425.72, 'curiosity', [.64, .50, .30], [.60, .46, .84]); T(426.7, 'CURIOSITY', 'em Marte desde 2012', 3.2, estilo='manchete')
F(430.45, 'selfie1', [.5, .42, .98], [.42, .32, .66], **FU); T(431.2, '1 ANO EM MARTE', '5 de agosto de 2013', 3.0); F(434.52, 'samfoto', [.5, .5, .98], [.80, .18, .50]); G(436.7, 'sam'); F(442.3, 'selfie2', [.62, .44, .52], [.5, .5, 1.0], sobre='festa', **FU)
F(451.0, 'selfie3', [.62, .40, .50], [.60, .42, .62]); T(453.2, 'UMA VEZ SÓ', 'no primeiro ano', 1.8, estilo='manchete'); F(455.05, 'noite', [.42, .42, .98], [.48, .46, .66], filtro='brightness(1.35)', sobre='bateria'); S(458.78, 'm_olha', **FU); G(460.32, 'solsai'); S(467.5, 'k1', vel=.985, **FU)
F(475.45, 'postal', [.58, .55, .98], [.68, .62, .66], tr='preto'); F(479.9, 'roda', [.40, .45, .95], [.62, .42, .62]); T(480.6, 'FEITO PRA 2 ANOS', 'já passou de 14', 3.4); F(484.45, 'curiosity', [.63, .40, .36], [.60, .44, .60]); T(485.2, 'RECORDE', 'o que mais tempo trabalhou no chão de Marte', 2.8, estilo='manchete'); F(488.18, 'encosta', [.30, .55, .60], [.345, .405, .52], **FU); S(493.0, 'm_noite', **FU); F(499.3, 'postal', [.45, .40, .95], [.72, .60, .50], **FU)
# ---- viagem de volta, sem voz
S(503.0, 'm_volta', **FU); S(505.6, 'n7', vel=.975); S(512.55, 'm_sobe', **CL); S(515.9, 'vsai', 4, fps=30); G(519.1, 'volta', **FU); S(521.6, 'vche', 4, fps=30, **FU); S(524.9, 'k2', **FU); T(533.2, 'HRYZ ANIMATION', '', 2.2)
P.sort(key=lambda p: p['t0']); [p.__setitem__('t1', q['t0']) for p, q in zip(P, P[1:] + [dict(t0=FIM)])]
json.dump(dict(fim=FIM, planos=P, titulos=TT), open(A + '/linha.json', 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    print(len(P), 'planos', round(FIM / len(P), 2), 's em média')
    for p in P:
        if p['k'] == 'seq':
            d = f"{A}/midia/f/{p['src']}"; n = len([f for f in os.listdir(d) if f[0] == 'f']) if os.path.isdir(d) else 0; u = p['ini'] + (p['t1'] - p['t0'] + .2) * p.get('fps', 24) * p.get('vel', 1); p['pede'] = round(u)
            if u > n + 1: print('FALTA' if not n else 'CURTA', p['src'], f"{p['t0']}-{p['t1']}", 'pede', round(u), 'tem', n)
        if p['k'] == 'foto' and not os.path.exists(f"{A}/midia/foto/{p['f']}.jpg"): print('SEM FOTO', p['f'])
