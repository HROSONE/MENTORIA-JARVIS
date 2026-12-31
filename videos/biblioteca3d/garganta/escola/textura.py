# quanto de cada faixa é nota limpa (1) e quanto é ar (0), e a força de cada faixa; compara a gravação com a corda calculada
import sys,numpy as np;from scipy.signal import butter,sosfiltfilt;from aprende import le,altura
F=[(80,1000),(1000,2000),(2000,3500),(3500,5500),(5500,9500)]
def mede(y,h):
    y=y/np.sqrt((y**2).mean());r=[]
    for a,b in F:
        z=sosfiltfilt(butter(4,[a,b],'band',fs=22050,output='sos'),y);c=[];e=[]
        if a>1000: z=abs(z);z=z-np.convolve(z,np.ones(441)/441,'same');z=sosfiltfilt(butter(2,900,fs=22050,output='sos'),z)   # nas faixas altas olha o pulsar do som
        for i in range(8,len(h)-12,2):
            if not(h[i] and h[i-3] and h[i+3]): continue
            T=int(round(22050/h[i]));o=i*110;best=0
            for d in range(T-4,T+5): p,q=z[o:o+2*T],z[o+d:o+d+2*T];best=max(best,p@q/np.sqrt((p@p)*(q@q)+1e-12))
            c.append(best)
        z=sosfiltfilt(butter(4,[a,b],'band',fs=22050,output='sos'),y);v=np.repeat(h>0,110)[:len(z)];r.append((round(float(np.mean(c)),2),round(float(10*np.log10((z[:len(v)][v]**2).mean())),1)))
    return r
y=le('../voz/sai/6-teto.wav')[:14*22050];h,_=altura(y);print('Davi   ',mede(y,h))
for p in sys.argv[1:]: z=le(p);z=z[:len(y)];print(p,mede(z,h[:len(z)//110]))
