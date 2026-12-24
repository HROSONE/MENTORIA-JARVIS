# creditos.md: créditos obrigatórios das fotos, trilha e dados do vídeo. uso: python3 creditos.py <usadas.json das fotos>
import json, sys, re
X = json.load(open(sys.argv[1])); U = {p['f'][2:] for p in json.load(open('linha.json'))['planos'] if p.get('f')} | {'lobo_4', 'dingo_3'}; N = {'naja': 'Naja', 'vib': 'Víbora-de-russell', 'pap': 'Papagaio-cinzento', 'dingo': 'Dingo', 'lobo': 'Lobo', 'tig': 'Tubarão-tigre'}
L = ['# Créditos (não apagar da descrição do YouTube)', '', '**Fotos (iNaturalist)**']
for k, x in sorted(X.items()):
    if k in U and x['l'] != 'cc0': L.append(f"- {N[k.split('_')[0]]}: {re.sub(r'^.c. |, some rights.*', '', x['a'])}, CC BY 4.0, {x['p']}")
L += ['', '**Música**', "- 'Signal to Noise' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au", '- "A Voice from The Past", "The Farewell" e "Nield Grohm Hanging 1", Eugenio Mininni (Mixkit)', '', '**Satélite e relevo**', '- Sentinel-2 cloudless by EOX (s2maps.eu), contém dados modificados do Copernicus Sentinel; relevo: Terrain Tiles (AWS/Mapzen)', '', '**Efeitos sonoros:** BigSoundBank (Joseph Sardin)', '', 'Modelos 3D: ver `../biblioteca3d/animais/CREDITOS.md`.']
open('creditos.md', 'w').write('\n'.join(L) + '\n'); print(len(L), 'linhas')
