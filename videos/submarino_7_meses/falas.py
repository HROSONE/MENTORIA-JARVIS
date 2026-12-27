"""Roteiro -> falas para a voz de IA (nova 2). Nenhuma palavra muda; só números por extenso e pausas viram tempo.
falas.json: [{i, parte, diz (texto do roteiro), fala (como a voz lê), antes (pausa em s), jeito}]"""
import re, json, html
s = html.unescape(open('roteiro.md').read()); s = s[s.index('## Abertura'):]; fim = re.search(r'\n## (?!Abertura|\d|Encerramento)', s); s = s[:fim.start()] if fim else s
NUM = {'140': 'cento e quarenta', '2026': 'dois mil e vinte e seis', '1993': 'mil novecentos e noventa e três', '70': 'setenta', '30': 'trinta'}
PARTES, parte, antes, jeito = [], 'Abertura', 0.0, ''
for l in s.split('\n'):
    l = l.strip().replace('\\[', '[').replace('\\]', ']')
    if l.startswith('## '): parte = l[3:]; antes = max(antes, .55); continue
    if not l or l[0] in '>*' or l == '---': continue
    for ped in re.split(r'(\[[^\]]*\])', l):
        ped = ped.strip()
        if not ped: continue
        if ped[0] == '[':
            d = ped[1:-1]
            if 'pausa' in d: antes = max(antes, 1.1 if 'longa' in d else .60)
            else: jeito = d
            continue
        # no máximo ~230 letras por tomada, cortando em fim de frase
        fr = re.findall(r'.+?(?:[.?!…]+["”]?(?=\s|$)|$)', ped); bl = []
        for f in map(str.strip, fr):
            if not f: continue
            if bl and len(bl[-1]) + len(f) < 230: bl[-1] += ' ' + f
            else: bl.append(f)
        for b in bl:
            f = re.sub(r'\b(\d+)\b', lambda m: NUM[m[1]], b); f = re.sub('[“”"]', '', f).replace('’', "'")
            PARTES.append(dict(i=len(PARTES), parte=parte, diz=b, fala=f, antes=round(max(antes, .20), 2), jeito=jeito)); antes = 0
    jeito = ''
json.dump(PARTES, open('falas.json', 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__': print(len(PARTES), 'falas', sum(len(p['fala'].split()) for p in PARTES), 'palavras'); [print(p['i'], p['antes'], p['jeito'], '|', p['fala'][:110]) for p in PARTES]
