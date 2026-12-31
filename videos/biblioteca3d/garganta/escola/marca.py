# acha cada batida das cordas vocais nas gravações (o instante em que elas fecham)
import numpy as np,sys
from aprende import le,altura,SR,H
from scipy.signal import butter,sosfiltfilt
def marcas(y,h):
    z=sosfiltfilt(butter(2,[60,1000],'band',fs=SR,output='sos'),y);n=len(h);sg=1 if (z**3).mean()>0 else -1;z=z*sg;M=[];i=0
    while i<n:
        if not h[i]: i+=1;continue
        j=i
        while j<n and h[j]: j+=1
        a,b=i*H,min(len(y),j*H);C=[];per=lambda t:SR/h[min(n-1,max(i,min(j-1,int(t//H))))]
        # caminho de picos com passo perto do período
        pk=[k for k in range(a+1,b-1) if z[k]>z[k-1] and z[k]>=z[k+1] and z[k]>0]
        if len(pk)>2:
            pk=np.array(pk);v=z[pk]/(abs(z[a:b]).max()+1e-9);D=v.copy();W=-np.ones(len(pk),int)
            for q in range(len(pk)):
                T=per(pk[q]);r=np.where((pk[:q]>pk[q]-1.6*T)&(pk[:q]<pk[q]-.55*T))[0]
                if len(r):
                    s=D[r]+v[q]+.6-6*np.log((pk[q]-pk[r])/T)**2;m=int(np.argmax(s))
                    if s[m]>D[q]: D[q]=s[m];W[q]=r[m]
            q=int(np.argmax(D));c=[]
            while q>=0: c.append(int(pk[q]));q=W[q]
            M+=c[::-1]
        i=j
    return np.array(M)
if __name__=='__main__':
    for a in sys.argv[1:]:
        y=le(f'../voz/sai/{a}.wav');h,_=altura(y);m=marcas(y,h);m.astype(np.int32).tofile(f'mk_{a}.i32');(np.clip(y/abs(y).max(),-1,1)*32000).astype(np.int16).tofile(f'au_{a}.i16');d=np.diff(m);d=d[d<400];print(a,len(m),'batidas; variação de uma pra outra',round(float(np.median(abs(np.diff(d))/d[1:])*100),2),'%')
