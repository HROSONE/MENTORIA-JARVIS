# Gera creditos.md e descricao_youtube.md a partir da linha do tempo. Uso: python3 creditos.py <inat.json> <modelos.json>
import json, re, sys
L = json.load(open('linha.json')); C = {c['id']: c for c in json.load(open(sys.argv[1]))}; M = json.load(open(sys.argv[2])); CART = json.load(open('cartoes.json'))
usadas = sorted({p['f'][2:] for p in L['planos'] if p.get('f')} | {v[2:] for v in CART.values() if ':' in v}); foto = [u for u in usadas if u in C]; print('sem crédito:', [u for u in usadas if u not in C and not u.startswith('nasa')])
LIC = {'cc-by': 'CC BY 4.0', 'cc0': 'CC0', 'cc-by-sa': 'CC BY-SA 4.0'}
aut = lambda c: re.sub(r'^\(c\)\s*|,?\s*(some|no) rights reserved.*$', '', c['aut']).strip() or 'autor anônimo'
por = {}; [por.setdefault((aut(C[u]), LIC.get(C[u]['lic'], C[u]['lic'])), []).append(C[u]['obs']) for u in foto]
UID = 'b8a7cf34d2614b8c93e76d5300f9aaaa 2651aa6a55944f34abdd12f29dcf99a2 a803bd39df534becb587453c27a0a9a9 8645dee0d01f462cbdf622122623337e 1f5fa3c8fcbb46b0941b2f28787c8b68 e9bae0fdbd614c7e94098a7c20e8706a fa980b0e38b643849ae396ec6e30a815 a3e1dfd0a6134060a0e23d5772edb42f 157900941156422fbd9dcdfc38a3be19 d2bd700430134b2f9febfc1de0873493 7965851eaaab44af9db80d1713859d54'.split()
mod = [f"\"{M[u]['name'].strip()}\", {M[u]['user']['displayName']} ({'CC0' if 'CC0' in M[u]['license']['label'] or 'Public' in M[u]['license']['label'] else 'CC BY 4.0'})" for u in UID if u in M]; print('modelos fora do json:', [u for u in UID if u not in M])
mus = ['"Curiosity", Diego Nava', '"Infinity", Arulo', '"Forest Walk", Eugenio Mininni', '"Vertigo", Eugenio Mininni']
sat = 'Satélite: Sentinel-2 cloudless (https://s2maps.eu) by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016), CC BY 4.0, adaptado. Relevo: Terrain Tiles (Mapzen/AWS). Fotos da Amazônia vista do espaço: NASA (ISS009-E-15488 e ISS017-E-013856).'
open('creditos.md', 'w').write('# Créditos de "10 nascimentos"\n\n## Fotos (iNaturalist, recortadas e com cor ajustada)\n' + '\n'.join(f'- {a} ({l}): ' + ', '.join(f'https://www.inaturalist.org/observations/{o}' for o in sorted(set(O))) for (a, l), O in sorted(por.items())) + '\n\n## Modelos 3D (Sketchfab, modificados)\n' + '\n'.join('- ' + m for m in mod) + '\n\n## Músicas (Mixkit)\n' + '\n'.join('- ' + m for m in mus) + '\n\n## Lugares\n' + sat + '\n\n## Outros\nVídeos de mata e horta: Coverr. Texturas e céus: Poly Haven (CC0). Efeitos: BigSoundBank (CC0).\n')
t0 = {}; [t0.setdefault(p['sec'], p['t0']) for p in L['planos']]; f = lambda s: f'{int(s) // 60:02d}:{int(s) % 60:02d}'
NOME = {10: 'Girafa', 9: 'Cavalo-marinho', 8: 'Kiwi', 7: 'Canguru-vermelho', 6: 'Tatu-galinha', 5: 'Rã que engolia os ovos', 4: 'Mosca tsé-tsé', 3: 'Tubarão-mangona', 2: 'Rã do Suriname', 1: 'O número 1'}
d = '''Um filhote que cai de quase 2 metros, um que sai pela boca da mãe e um que come os próprios irmãos antes de nascer. Neste vídeo você conhece os 10 nascimentos mais estranhos do reino animal, do mais tranquilo até o mais absurdo. E o número 1 pode estar na sua casa agora mesmo.

⏱️ CAPÍTULOS
00:00 Introdução
''' + '\n'.join(f'{f(t0[n])} {n}. {NOME[n]}' for n in range(10, 0, -1)) + '''

💬 Qual desses partos te deu mais agonia? Conta nos comentários!

🔔 Inscreva-se no canal para mais curiosidades sobre animais e natureza.

ℹ️ A rã que engolia os ovos está extinta: ninguém filmou a mãe engolindo, é o que os cientistas concluíram. As cenas dela, as do corpo por dentro e as do útero são ilustrações em 3D. As comparações com o peso de uma pessoa são contas de proporção.

#animais #curiosidades #natureza

CRÉDITOS
Músicas (Mixkit): ''' + '; '.join(mus) + '.\nModelos 3D (Sketchfab, modificados): ' + '; '.join(mod) + '.\nFotos (iNaturalist, recortadas): ' + '; '.join(f'{a} ({l})' for a, l in sorted(por)) + '.\nLicenças: https://creativecommons.org/licenses/by/4.0/ e https://creativecommons.org/licenses/by-sa/4.0/\n' + sat + '\n'
open('descricao_youtube.md', 'w').write(d); print(len(d), 'caracteres'); print(d)
