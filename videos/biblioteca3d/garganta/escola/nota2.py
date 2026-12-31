# prova: quantas palavras ele falou certo, ouvidas por um transcritor
import sys,json,re,unicodedata
from faster_whisper import WhisperModel
m=WhisperModel('../voz/m/whisper',device='cpu',compute_type='int8',cpu_threads=2);n=lambda s:re.sub(r'[^\w ]','',unicodedata.normalize('NFD',s.lower())).split()
pre=sys.argv[1];T=json.load(open('teste2.json'));e=t=0
def d(a,b):
    D=list(range(len(b)+1))
    for i,x in enumerate(a):
        P=D;D=[i+1]
        for j,y in enumerate(b): D.append(min(P[j]+(x!=y),P[j+1]+1,D[j]+1))
    return D[-1]
for k,x,*_ in T:
    s,_=m.transcribe(f'{pre}{k}.wav',language='pt',beam_size=2,condition_on_previous_text=False);h=' '.join(q.text for q in s).strip();c=d(n(x),n(h));e+=c;t+=len(n(x))
    if c: print(k,c,'|',h)
print('PROVA',pre,f'{100*(1-e/t):.0f}% das palavras ({t-e} de {t})')
