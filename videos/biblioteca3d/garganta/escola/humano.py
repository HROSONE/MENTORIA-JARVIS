import sys,glob,numpy as np;from aprende import le,altura;from textura import mede
from marca import marcas
for nome,g in (('Davi gravado',['../voz/sai/6-teto.wav']),('mais grave',sorted(glob.glob('v/P_*.wav'))[:6]),('batidas reais',sorted(glob.glob('v/O_*.wav'))[:6]),('Faber gravado',['../voz/sai/f0.wav'])):
    y=np.concatenate([le(p)[:14*22050] for p in g]);h,_=altura(y);m=marcas(y,h);A=np.array([abs(y[k-20:k+20]).max() for k in m[2:-2]]);d=np.diff(m[2:-2]);ok=(d[1:]<350)&(d[:-1]<350);j=abs(np.diff(d))/d[1:];s=abs(np.diff(A))/(A[1:]+1e-3)
    print(nome,'| nota varia',round(np.median(j[ok])*100,1),'% força varia',round(np.median(s)*100,1),'% |',[f'{a} {b}' for a,b in mede(y,h)])
