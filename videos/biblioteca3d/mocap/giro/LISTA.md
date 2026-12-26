# Capturas com giro (para o ator de cinema do Blender)

Movimento de gente de verdade, da CMU Graphics Lab Motion Capture Database (http://mocap.cs.cmu.edu, uso livre, inclusive comercial; não revender os dados brutos).
Convertidas por `../bvh2npz.py` (o giro de cada junta vem junto, então a cabeça e a palma da mão olham para o lado certo). Quem usa é `personagens/realistas/captura.py`.
O site da CMU às vezes fica fora do ar; o espelho é `https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/113/113_23.bvh` (pasta com 3 dígitos). Catálogo: `../catalogo_cmu.tsv`.

| Arquivo | O que a pessoa faz | Duração |
|---|---|---|
| 113_04 | dança | 8,1 s |
| 113_08 | deita no chão e levanta | 15,4 s |
| 113_10 | anda arrastando os pés, desanimado | 11,1 s |
| 113_15 | senta e levanta | 8,0 s |
| 113_16 | dá de ombros | 5,8 s |
| 113_23 | espreguiça e boceja | 8,4 s |
| 113_27 | acena (o aceno vai de 0,5 a 1,8 s) | 3,0 s |
| 79_69 | muito feliz | 6,8 s |
| 79_70 | rindo | 6,4 s |
| 79_72, 80_45 | chorando | 8,0 e 13,4 s |
| 79_73 | com medo | 7,4 s |
| 82_10 | anda triste | 4,7 s |
| 90_17 | escorrega | 5,1 s |
| 93_03 | charleston (0,5 a 3,1 s) | 3,7 s |
| 15_04_repolho | dança com os antebraços girando na frente | 8 s |
| 15_04_giro | twist | 5 s |
| 15_04_passos | passos rápidos com balanço de braços | 8,5 s |
| 15_04_mergulho | "mergulho" com agachamento | 3,8 s |
| 77_20 | manca da perna direita, anda pela sala | 13,1 s |
| 09_02 | corrida reta (um passo e meio; usar `.ciclo()` para correr sem parar) | 1,1 s |
| 16_08 | corre e para de repente | 2,0 s |
