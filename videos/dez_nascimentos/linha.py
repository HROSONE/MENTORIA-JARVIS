# Linha do tempo de "Como nascem os 10 animais mais estranhos" (16:9, voz do dono). Tempos em segundos na voz cortada (narracao_cortada).
#   F(t, 'pipa_41', kb)      foto do iNaturalist com movimento lento
#   S(t, 'pipa_a', ini=0)    cena 3D (js/c_*.js), quadros em midia/<cena>; vel = velocidade; pb = preto e branco; sobre = gráfico por cima
#   V(t, 'v_mata', ini=0)    vídeo real (Coverr) em quadros
#   G(t, 'nome', ...)        gráfico 2D de js/g_nasc.js
# sec = número do bicho no canto (10 → 1); tr='chicote' troca de bicho; p=1 clima de perigo.
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__)); FIM = 589.2; P = []
def _a(t, d): assert not P or t > P[-1]['t0'], (t, P[-1]); d['t0'] = t; P.append(d)
def F(t, f, kb='in', **o): _a(t, dict(k='foto', f='i:' + f, kb=kb, **o))
def S(t, src, ini=0, **o): _a(t, dict(k='seq', src=src, ini=ini, **o))
def V(t, src, ini=0, **o): _a(t, dict(k='seq', src=src, ini=ini, **o))
def G(t, g, **o): _a(t, dict(k='g', g=g, **o))
C = 'chicote'
# ---------------------------------------------------------------- abertura
S(0, 'pipa_a'); S(3.7, 'pipa_b'); F(8.0, 'nasa_manaus', 'in'); F(10.4, 'pipa_41', 'in', p=1)
S(13.7, 'girafa_b', tr=C); S(17.9, 'ra_c', 40, tr=C, vel=1.4); F(19.9, 'mangona_51', 'in', p=1, tr=C); S(21.4, 'mangona_b', 270, p=1)
G(23.1, 'misterio'); V(26.0, 'v_horta', 30); G(29.0, 'dez')
# ---------------------------------------------------------------- 10 girafa
F(35.4, 'girafa_21', 'in', sec=10, tr=C); G(37.0, 'meses', f='i:girafa_00', n=15, txt='15 MESES'); F(39.2, 'girafa_02', 'dir'); S(41.7, 'girafa_a'); S(47.7, 'girafa_b', sobre='queda2m')
F(53.6, 'girafa_07', 'in'); S(57.3, 'girafa_c'); F(62.0, 'girafa_13', 'in'); F(65.2, 'girafa_27', 'esq'); S(68.3, 'girafa_d', 75, sobre='alt180'); F(72.5, 'girafa_31', 'out'); F(76.6, 'girafa_20', 'in')
# ---------------------------------------------------------------- 9 cavalo-marinho
F(81.1, 'cavalo_02', 'in', sec=9, tr=C); F(84.0, 'cavalo_52', 'in'); S(87.8, 'cavalo_a', vel=1.4); S(96.4, 'cavalo_b'); G(105.4, 'mil', n=1000); F(110.0, 'cavalo_20', 'dir'); F(111.9, 'cavalo_30', 'in')
G(113.9, 'mil', n=5); F(117.6, 'cavalo_48', 'out')
# ---------------------------------------------------------------- 8 kiwi
G(119.9, 'umOvo'); F(124.5, 'kiwi_01', 'in', sec=8, tr=C); V(126.2, 'v_mata', 0); S(127.9, 'kiwi_raio'); G(135.3, 'pesos', a=60, b=12, quem='mulher'); S(139.9, 'kiwi_ovo'); G(149.7, 'meses', f='i:kiwi_02', n=3, txt='ATÉ 3 DIAS', dias=1)
S(152.1, 'kiwi_ovo', 235); F(154.7, 'kiwi_09', 'in'); S(157.6, 'kiwi_gema', vel=1.4); F(163.8, 'kiwi_22', 'out')
# ---------------------------------------------------------------- 7 canguru-vermelho
F(168.7, 'canguru_02', 'in', sec=7, tr=C); F(170.4, 'canguru_09', 'cima'); S(172.0, 'canguru_a', sobre='grama'); S(184.7, 'canguru_b'); S(197.2, 'canguru_c', sobre='min3'); F(203.5, 'canguru_13', 'in'); S(205.6, 'canguru_d', 40); F(211.2, 'canguru_21', 'in'); F(213.5, 'canguru_41', 'out')
# ---------------------------------------------------------------- 6 tatu-galinha
G(215.9, 'mapa', lon=-54, lat=-13, esc=[110, 56], pais=['076'], sec=6, tr=C); F(217.8, 'tatu_08', 'in'); F(220.8, 'tatu_10', 'dir'); F(222.9, 'tatu_12', 'in'); F(224.6, 'tatu_13', 'esq'); S(227.9, 'tatu_a')
G(234.8, 'dna4', f='i:tatu_12'); G(238.2, 'raro'); F(240.3, 'tatu_14', 'in'); S(243.4, 'tatu_b', sobre='pausa'); G(250.4, 'meses', f='i:tatu_30', n=13, txt='MAIS DE 1 ANO'); F(253.3, 'tatu_31', 'in'); F(255.0, 'tatu_38', 'dir'); F(257.3, 'tatu_05', 'in'); F(259.5, 'tatu_30', 'out')
G(262.1, 'placar')
# ---------------------------------------------------------------- 5 rã de incubação gástrica
S(268.2, 'lugar_australia', sec=5, tr=C); G(270.4, 'mapa', lon=140, lat=-25, esc=[80, 46], pais=['036'], ponto=[148.6, -21.2]); S(272.0, 'ra_a'); S(277.6, 'ra_b', sobre='acido'); S(293.2, 'ra_c', sobre='conta15'); S(304.7, 'ra_c', 300, sobre='conta22', vel=0.6)
S(306.8, 'ra_a', 0, pb=1, vel=0.5); G(309.0, 'extinta'); G(313.7, 'embriao'); S(320.6, 'ra_c', 0, pb=1, vel=0.5); S(323.0, 'ra_c', 110, vel=0.5)
# ---------------------------------------------------------------- 4 mosca-tsé-tsé
F(326.7, 'tse_05', 'in', sec=4, tr=C); G(330.3, 'mapa', lon=20, lat=3, esc=[120, 78], pais=['024', '180', '178', '120', '140', '800', '834', '404', '894', '508', '716', '566', '288', '384', '466', '854', '148', '728', '729', '231', '646', '108', '454', '266', '768', '204', '324', '694', '430', '686', '270', '624', '226', '072']); F(332.4, 'tse_03', 'esq')
F(334.3, 'tse_33', 'in'); F(337.4, 'tse_38', 'dir'); S(339.1, 'mosca_a', vel=1.4); S(348.8, 'mosca_b'); G(353.2, 'pesos', a=60, b=58, quem='mulher'); S(358.8, 'mosca_c', vel=1.6); S(362.4, 'mosca_d', vel=1.5); F(364.5, 'tse_34', 'in')
G(366.5, 'filhotes', n=10, f='i:tse_33')
# ---------------------------------------------------------------- 3 mangona
F(371.2, 'mangona_24', 'in', p=1); F(373.6, 'mangona_51', 'in', p=1); S(377.0, 'mangona_a', sec=3, tr=C, vel=1.6); S(381.6, 'mangona_b', p=1); S(398.7, 'mangona_c'); F(411.6, 'mangona_22', 'dir', sobre='um1m'); S(414.7, 'mangona_d'); F(419.5, 'mangona_52', 'in', p=1)
G(423.5, 'mapa', lon=-45.6, lat=-23.9, esc=[34, 4.2], pais=['076'], ponto=[-45.69, -24.10], est=1, rot='ALCATRAZES'); S(426.0, 'lugar_alcatrazes'); F(431.3, 'mangona_47', 'dir'); F(433.4, 'mangona_33', 'in'); F(436.0, 'mangona_06', 'out')
# ---------------------------------------------------------------- 2 rã do Suriname
F(438.9, 'pipa_12', 'in', sec=2, tr=C); F(441.2, 'pipa_04', 'in'); G(443.8, 'mapa', lon=-58, lat=-6, esc=[90, 44], pais=['076', '740', '328', '862', '170', '604', '218', '068'], bio='amazonia'); F(445.6, 'nasa_negro', 'dir'); F(447.3, 'pipa_45', 'dir'); F(450.5, 'pipa_12', 'out')
F(453.3, 'pipa_43', 'in'); F(455.5, 'pipa_02', 'esq'); S(457.7, 'pipa_danca'); S(462.1, 'pipa_ovos', sobre='conta100'); S(475.6, 'pipa_corte1'); F(480.1, 'pipa_41', 'in', p=1, sobre='aflicao'); S(484.8, 'pipa_corte2'); S(491.7, 'pipa_c'); F(507.3, 'pipa_26', 'in'); F(509.5, 'pipa_24', 'out')
G(512.7, 'misterio', f='i:couve_16')
# ---------------------------------------------------------------- 1 pulgão
V(517.3, 'v_couve', 0, sec=1, tr=C); S(519.0, 'pulgao_a', vel=1.3); F(526.3, 'couve_04', 'in'); F(529.9, 'pulgao_01', 'dir'); S(531.8, 'pulgao_b'); F(541.4, 'couve_27', 'in'); S(544.1, 'pulgao_c'); F(563.4, 'pulgao_12', 'in'); F(565.6, 'pulgao_26', 'esq'); G(567.9, 'dose', f='i:couve_25'); S(572.4, 'pulgao_d', vel=1.9)
S(577.4, 'pipa_c', 250); S(579.6, 'pulgao_c', 130, vel=0.8); G(582.4, 'final')
for a, b in zip(P, P[1:] + [dict(t0=FIM)]): a['t1'] = b['t0']
sec = 0
for p in P: sec = p.get('sec', sec); p['sec'] = sec
T = [(35.4, 'GIRAFA', 'Giraffa camelopardalis', 'nome'), (47.9, 'QUASE 2 METROS', 'de queda', 'perigo'), (81.1, 'CAVALO-MARINHO', 'gênero Hippocampus', 'nome'), (124.5, 'KIWI', 'gênero Apteryx', 'nome'), (142.2, 'DENTE DO OVO', 'o kiwi não tem', 'termo'), (168.7, 'CANGURU-VERMELHO', 'Osphranter rufus', 'nome'), (220.8, 'TATU-GALINHA', 'Dasypus novemcinctus', 'nome'), (230.2, 'POLIEMBRIONIA', 'um óvulo, quatro irmãos', 'termo'), (268.4, 'RÃ DE INCUBAÇÃO GÁSTRICA', 'gênero Rheobatrachus', 'nome'), (320.7, 'EXTINTA', '', 'perigo'), (330.4, 'MOSCA-TSÉ-TSÉ', 'gênero Glossina', 'nome'), (361.6, 'PUPA', 'debaixo da terra', 'termo'), (377.1, 'MANGONA', 'Carcharias taurus', 'nome'), (391.9, 'CANIBALISMO NO ÚTERO', '', 'perigo'), (433.5, 'CRITICAMENTE AMEAÇADO', 'de extinção', 'perigo'), (441.3, 'RÃ DO SURINAME', 'Pipa pipa', 'nome'), (447.4, 'SAPO-PIPA', 'ou sapo-aru', 'nome'), (520.6, 'PULGÃO', 'família Aphididae', 'nome'), (530.0, 'PARTENOGÊNESE', 'nascer sem pai', 'termo'), (554.3, '3 GERAÇÕES', 'uma dentro da outra', 'termo')]
TI = [dict(t0=round(t, 2), t1=round(min(t + 2.7, T[i + 1][0] - 0.1 if i + 1 < len(T) else FIM), 2), txt=a, sub=b, tipo=c) for i, (t, a, b, c) in enumerate(T)]
json.dump(dict(fim=FIM, planos=P, titulos=TI), open(os.path.join(AQUI, 'linha.json'), 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__': print(len(P), 'planos; média', round(FIM / len(P), 2), 's; curtos', [(p['t0'], round(p['t1'] - p['t0'], 1)) for p in P if p['t1'] - p['t0'] < 1.5])
