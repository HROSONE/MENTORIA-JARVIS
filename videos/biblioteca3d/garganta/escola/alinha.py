# onde cada som acontece em cada gravação do Davi (compara com uma fala de tempo conhecido)
import base2 as B,json,re,subprocess,numpy as np
from scipy.fftpack import dct
from scipy.signal import resample_poly
SR=22050;H=110
def mel(n=26,N=512):
    f=lambda m:700*(10**(m/2595)-1);p=np.floor((N+1)*f(np.linspace(100,2595*np.log10(1+8000/700),n+2))/SR).astype(int);F=np.zeros((n,N//2+1))
    for i in range(n):
        a,b,c=p[i:i+3];F[i,a:b]=(np.arange(a,b)-a)/max(1,b-a);F[i,b:c]=(c-np.arange(b,c))/max(1,c-b)
    return F
MF=mel()
def cep(y):
    y=np.r_[y[0],y[1:]-.95*y[:-1]];n=1+(len(y)-512)//H;I=np.arange(512)+H*np.arange(n)[:,None];S=abs(np.fft.rfft(y[I]*np.hanning(512)))**2
    L=np.log(S@MF.T+1e-6);c=dct(L,norm='ortho')[:,:14];c-=c.mean(0);c/=c.std(0)+1e-6;d=np.gradient(c,axis=0);return np.c_[c,1.5*d]
def dtw(A,Bm):
    D=((A[:,None]-Bm[None])**2).sum(2)**.5;n,m=D.shape;C=np.full((n+1,m+1),1e9);C[0,0]=0;W=np.zeros((n,m),np.int8)
    for i in range(n):
        for j in range(m):
            o=(C[i,j],C[i,j+1]+.35*D[i,j],C[i+1,j]+.35*D[i,j]);k=int(np.argmin(o));W[i,j]=k;C[i+1,j+1]=o[k]+D[i,j]
    i,j=n-1,m-1;P=[(i,j)]
    while i or j:
        k=W[i,j]
        if k==0:i-=1;j-=1
        elif k==1:i-=1
        else:j-=1
        i=max(i,0);j=max(j,0);P.append((i,j))
    return P[::-1],C[n,m]/(n+m)
if __name__=='__main__':
    import sys
    arqs=sys.argv[2:];T=[]
    for a in arqs:
        d=json.load(open(f'../voz/sai/{a}.json'))
        raw=subprocess.run(['ffmpeg','-v','error','-i',f'../voz/sai/{a}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;y=np.frombuffer(raw,np.float32)
        for f in d['falas']:
            if f['voz']!='davi' or f['jeito'] in('sussurro',): continue
            for s in [f['texto']]: T.append((a,f['jeito'],s,y,max(0,f['inicio']-.06),f['fim']+.12))
    frases=[t[2] for t in T];json.dump(frases,open(sys.argv[1]+'.t.json','w'))
    js="import {cru} from './novo.mjs';import fs from 'fs';const T=JSON.parse(fs.readFileSync(process.argv[2]));const N={'70':'setenta','45':'quarenta e cinco'};const o=[];for(const t of T){const p=t.replace(/\\d+/g,x=>N[x]||x).match(/[^.!?,;:]+[.!?,;:]*/g),q=[];for(const x of p){const m=x.match(/^(.*?)([.!?,;:]*)\\s*$/s);if(m[1].trim())q.push((await cru(m[1].trim()))+(m[2][0]||''))}o.push(q.join(' '))}console.log(JSON.stringify(o));process.exit(0)"
    open('ph_'+__import__('os').path.basename(sys.argv[1])+'.mjs','w').write(js);ph=json.loads(subprocess.run(['node','ph_'+__import__('os').path.basename(sys.argv[1])+'.mjs',sys.argv[1]+'.t.json'],capture_output=True,text=True).stdout)
    out=[]
    for (a,j,s,y,i0,i1),p in zip(T,ph):
        r,m=B.gerad(p,.3,1.,.2);seg=y[int(i0*SR):int(i1*SR)]
        P,c=dtw(cep(r+1e-5*np.random.randn(len(r))),cep(seg+1e-5*np.random.randn(len(seg))));P=np.array(P);u=np.unique(P[:,0]);q=np.array([P[P[:,0]==k,1].mean() for k in u])
        g=lambda t:float(np.interp((t-256)/H,u,q)*H+256)/SR+i0
        out.append(dict(arq=a,jeito=j,texto=s,fon=p,custo=round(float(c),3),sons=[[ch,round(g(x),4),round(g(z),4)] for ch,x,z in m]));print(j,round(float(c),2),p[:110],flush=True)
    json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False)
