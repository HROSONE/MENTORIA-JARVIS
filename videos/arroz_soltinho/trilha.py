"""MAPA DE SOM (cue sheet) do Arroz soltinho. Cada entrada responde "por que tem música aqui?".
Tudo é a mesma família de som (orquestra e quarteto de verdade, Musopen, CC0) e cada TEMA quer dizer uma coisa:
  amanhecer (Grieg)  = o ARROZ PERFEITO        rei (Grieg, Rei da Montanha) = o ERRO, que cresce a cada ímã até a panela queimar
  moldava (Smetana)  = a ÁGUA entrando no grão  figaro / lark4 / dvorak4     = as MÃOS trabalhando contra o relógio
  anitra (Grieg)     = a tentação de abrir a tampa        aase (Grieg)       = o adeus (sério de propósito) à colher de pau
Cue: (música, entra, sai, âncora, ganho dB, jeito de sair). Tempo = (cena, segundo); segundo negativo conta do fim da cena.
Âncora = (segundo da música, cena, segundo): esse ponto da música cai EXATAMENTE nesse instante. Sair: 'seco' (para no corte), ou segundos de cauda."""
CUES = [
 ('amanhecer', ('b01', 0), ('b02', 0), (48.65, 'b01', .45), 0, 'seco'),          # a orquestra já abre cheia na primeira garfada; morre no corte para a papa
 # b02: silêncio. O PLOF da papa cai no vazio
 ('rei', ('b03', -.20 - 99), ('b04', 99), (3.99, 'b03', -.20), 0, .5),           # nasce o tema do erro, pé ante pé; o 1º ímã bate junto com a nota
 ('figaro', ('b05', 0), ('b07', 99), (8.78, 'b06', 1.05), 0, .7),                # só tique-taque, a correria nasce baixinho e estoura na palma da mãe
 ('lark4', ('b08', 0), ('b16', 99), (.45, 'b08', 0), -1, .8),
 ('rei', ('b17', 0), ('b19', 99), (3.99, 'b17', .55), 0, .6),                    # erro 1. b20 fica sem música: descanso do ouvido
 ('dvorak4', ('b21', 0), ('b22', 99), (12.0, 'b22', 0), 0, .3),
 ('moldava', ('b23', 0), ('b24', 99), (2.0, 'b23', 0), 0, 'seco'),               # a água leitosa. Corta em seco para "quase nada"
 ('moldava', ('b26', 0), ('b28', 99), (62.0, 'b26', 2.5), 1, 1.0),               # mergulho no grão = entrada do tema grande
 ('dvorak4', ('b29', 0), ('b31', 99), (91.2, 'b30', 0), 0, 'seco'),              # a faca entra no trecho mais batido. Para antes do alho
 # b32: só o chiado do alho
 ('amanhecer', ('b33', 0), ('b35', 99), (.3, 'b33', 0), 0, .5),
 ('rei', ('b36', 0), ('b36', 99), (12.93, 'b36', .6), 1, .5),                    # erro 2
 ('lark4', ('b37', 0), ('b38', 99), (28.63, 'b37', 0), -1, 'seco'),
 # b39: "Escuta só". Nenhuma música
 ('moldava', ('b40', 0), ('b41', 99), (102.33, 'b40', 2.3), 2, 1.5),             # a nuvem de vapor explode junto com a orquestra
 ('lark4', ('b42', 0), ('b42', 99), (59.54, 'b42', 0), -1, .4),
 ('aase', ('b43', 0), ('b43', 99), (3.6, 'b43', 0), 0, 'seco'),                  # adeus à colher
 ('rei', ('b44', 0), ('b45', 99), (21.83, 'b44', .5), 2, .5),                    # erro 3
 ('dvorak4', ('b46', 0), ('b48', 99), (224.25, 'b46', 0), 0, 1.0),
 ('moldava', ('b49', 0), ('b51', 99), (333.0, 'b49', 2.6), 0, 1.5),              # dentro da panela: o trecho do luar, parado e misterioso
 ('anitra', ('b52', 0), ('b54', 99), (.5, 'b52', 0), 0, 'seco'),                 # a mão chegando na tampa
 ('dvorak4', ('b55', 0), ('b57', 99), (298.05, 'b55', 0), 0, .8),
 ('amanhecer', ('b58', 0), ('b58', 99), (.3, 'b58', 0), 0, 'seco'),              # o cheiro pela casa; o erro 4 corta no meio
 ('rei', ('b59', 0), ('b60', 99), (30.66, 'b59', .45), 3, .6),                   # erro 4
 ('amanhecer', ('b61', 0), ('b62', 99), (162.0, 'b61', 0), 0, 1.2),
 ('figaro', ('b63', 0), ('b63', 99), (59.36, 'b63', 0), 0, 'seco'),              # três cortes, três acentos
 # b64: só o tique-taque
 ('amanhecer', ('b65', 0), ('b68', 99), (48.75, 'b65', 1.10), 3, 1.0),           # a tampa sobe: volta o tema do arroz perfeito, inteiro
 ('figaro', ('b69', 0), ('b70', .10), (59.36, 'b69', 0), 1, 'seco'),             # um acento por número. Silêncio na primeira garfada
 ('rei', ('b71', 0), ('b72', -6.0), (3.99, 'b71', .80), 0, .04),                 # o tema do erro volta do comecinho...
 ('rei', ('b72', -6.0), ('b74', 0), (104.5, 'b74', 0), 5, 'seco'),               # ...e dispara junto com o relógio. Para em seco: "tá sentindo esse cheiro?"
 ('rei', ('b75', 0), ('b75', 1.10), (136.05, 'b75', .15), 6, .20),               # a tampa sobe: pancada. O TOC TOC fica sozinho
 ('rei', ('b76', 0), ('b76', 99), (143.85, 'b76', .35), 5, .8),                  # o ímã 5 vira com as duas últimas pancadas
 ('rei', ('b77', 3.70), ('b77', 99), (149.30, 'b77', 3.75), 6, 1.6),             # acorde final em cima do corte para o preto
]

# batidas medidas na gravação (s), para emendar trechos da mesma música sem tropeço
BATIDAS = dict(rei=[0.93, 1.44, 2.03, 2.55, 3.04, 3.52, 3.99, 4.47, 5.05, 5.62, 6.18, 6.72, 7.3, 7.85, 8.44, 9.02, 9.64, 10.16, 10.73, 11.24, 11.81, 12.38, 12.93, 13.47, 14.05, 14.58, 15.17, 15.7, 16.3, 16.8, 17.38, 17.95, 18.48, 19.03, 19.57, 20.1, 20.67, 21.22, 21.83, 22.36, 22.92, 23.44, 24.06, 24.59, 25.15, 25.67, 26.24, 26.78, 27.34, 27.88, 28.46, 28.95, 29.52, 80.18, 80.68, 81.12, 81.59, 82.07, 82.56, 83.01, 83.48, 83.92, 84.38, 84.82, 85.29, 85.73, 86.17, 86.61, 87.06, 87.49, 87.93, 88.36, 88.82, 89.27, 89.69, 90.09, 90.53, 90.95, 91.39, 91.79, 92.23, 92.65, 93.05, 93.51, 93.89, 94.3, 94.73, 95.16, 95.55, 95.97, 96.34, 96.89, 97.44, 97.88, 98.59, 99.0, 99.5, 100.1, 100.47, 100.86, 101.2, 101.6, 101.99, 102.35, 102.76, 103.11, 103.49, 103.86, 104.55, 104.94, 105.35, 106.01, 106.39, 106.78, 107.14, 107.48, 107.87, 108.23, 108.87, 109.25, 109.64, 110.27, 110.63, 111.03, 111.65, 112.0, 112.45, 113.03, 113.49, 113.93, 114.42, 114.77])
