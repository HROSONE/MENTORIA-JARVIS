"""cor dos cílios e sobrancelhas da Lia (o motor aceita fio chamado pelo:r:g:b): pelos.py pasta_da_cena [gelo]"""
import json, sys
f = sys.argv[1] + '/mov.json'; m = json.load(open(f)); g = len(sys.argv) > 2; C = dict(cilio='pelo:.78:.84:.92' if g else 'pelo:.030:.018:.011', sobrancelha='pelo:.46:.46:.46' if g else 'pelo:.080:.050:.030')
for x in m['fios']: x['nome'] = C.get(x['nome'], x['nome'])
json.dump(m, open(f, 'w'))
