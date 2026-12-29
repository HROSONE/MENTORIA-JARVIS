"""MELHOR ENTRADA DE CADA MÚSICA: acha as pancadas fortes seguidas de trecho cheio, para a batida cair em cima da palavra.
uso: pontos_musica.py pasta_dos_mp3 Nome_do_arquivo:segundos ...      (segundos = quanto da música a cena vai usar)
Mostra até 4 entradas por música: (segundo, nível em dB acima de 220 Hz, salto em dB na entrada). Só ouve acima de 220 Hz, que é o que o celular toca."""
import subprocess,sys,numpy as np
from scipy.signal import stft
M=sys.argv[1]
for q in sys.argv[2:]:
    f,d=q.split(':'); d=float(d); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{M}/{f}.mp3','-ac','1','-ar','22050','-t','200','-f','f32le','-'],capture_output=True).stdout,np.float32)
    F,t,Z=stft(x,22050,nperseg=1024,noverlap=768); Z=abs(Z); hi=F>220; e=(Z[hi]**2).sum(0); dt=t[1]; fl=np.maximum(0,np.diff(np.log1p(80*Z[hi]),axis=1,prepend=0)).sum(0); fl/=np.percentile(fl,99.5)
    n=int(d/dt); cs=np.cumsum(np.r_[0,e]); cf=np.cumsum(np.r_[0,fl]); r=[]
    for i in range(2,len(e)-n-1):
        if fl[i]<.6 or fl[i]<fl[max(0,i-8):i+9].max(): continue
        L=10*np.log10((cs[i+n]-cs[i])/n+1e-12); a=e[max(0,i-20):i].mean(); salto=10*np.log10((e[i:i+20].mean()+1e-12)/(a+1e-12)); r.append((L+.5*min(salto,12)+20*(cf[i+n]-cf[i])/n,round(float(t[i]),2),round(L),round(salto)))
    r.sort(reverse=True); o=[]
    for z in r:
        if all(abs(z[1]-y[1])>2 for y in o): o.append(z)
        if len(o)==4: break
    print(f.ljust(40),[(z[1],f'nível {z[2]}',f'salto {z[3]}') for z in o])
