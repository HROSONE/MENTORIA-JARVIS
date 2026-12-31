# dá uma nota pra cada som da memória: quanto ele parece com os outros iguais a ele (ruim = mal falado ou mal marcado)
import json,sys,numpy as np
from afina import feats
from aprende import le
U=json.load(open(sys.argv[1]));X={}
for f in U:
    if f['arq'] not in X: X[f['arq']]=feats(le(f"../voz/sai/{f['arq']}.wav"))
t=np.concatenate(list(X.values()));m,s=t.mean(0),t.std(0);X={k:(v-m)/s for k,v in X.items()};A={}
def tr(x,p):
    a,b=int(round(p['ini'])),max(int(round(p['ini']))+3,int(round(p['fim'])));x=x[a:b];c=np.array_split(x[:,:13],3) if len(x)>=3 else [x[:,:13]]*3;return np.concatenate([k.mean(0) if len(k) else np.zeros(13) for k in c]+[[1.2*np.log(max(3,b-a))]])
for f in U:
    for p in f['fones']: p['v']=tr(X[f['arq']],p);A.setdefault(p['s'],[]).append(p)
for k,L in A.items():
    V=np.array([p['v'] for p in L]);c=np.median(V,0);d=np.sqrt(((V-c)**2/(V.var(0)+.15)).mean(1));o=d.argsort().argsort()/max(1,len(L)-1)
    for p,r,x in zip(L,o,d): p['ruim']=round(float(max(0,r-.6)*2.5 if len(L)>8 else 0),2);del p['v']
json.dump(U,open(sys.argv[1],'w'),ensure_ascii=False);print('ok',len(U))
