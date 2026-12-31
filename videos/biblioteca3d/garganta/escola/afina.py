# acerta sozinho onde cada som começa: aprende como cada som soa e refaz as marcas, várias vezes
import json,sys,numpy as np
from scipy.fftpack import dct
H,SR=110,22050
sys.path.insert(0,'.');sys.path.insert(0,'../leve')
from aprende import le
def cep_(y): return feats(y)
def feats(y):
    N=512;f=lambda m:700*(10**(m/2595)-1);p=np.floor((N+1)*f(np.linspace(100,2595*np.log10(1+9500/700),29))/SR).astype(int);F=np.zeros((27,N//2+1))
    for i in range(27):
        a,b,c=p[i:i+3];F[i,a:b]=(np.arange(a,b)-a)/max(1,b-a);F[i,b:c]=(c-np.arange(b,c))/max(1,c-b)
    W=330;z=np.r_[np.zeros(W//2),y[0],y[1:]-.97*y[:-1],np.zeros(W)];n=len(y)//H;I=np.arange(W)+H*np.arange(n)[:,None];L=np.log(abs(np.fft.rfft(z[I]*np.hanning(W),N))**2@F.T+1e-5);c=dct(L,norm='ortho')[:,:13]
    d=np.zeros_like(c);d[3:-3]=(c[6:]-c[:-6]);return np.c_[c,d*.8]
if __name__!='__main__': raise_=1
arqs=sys.argv[2:] if __name__=='__main__' else [];U=[];X={}
for a in arqs:
    for f in json.load(open(a)):
        if f['arq'] not in X: X[f['arq']]=feats(le(f"../voz/sai/{f['arq']}.wav"))
        U.append(f)
def main():
    global X
    tot=np.concatenate(list(X.values()));mg,sg=tot.mean(0),tot.std(0)
    for k in X: X[k]=(X[k]-mg)/sg
    ST=3
    def seg(p): return np.linspace(p['ini'],p['fim'],ST+1)
    for it in range(7):
        A={}
        for f in U:
            x=X[f['arq']]
            for p in f['fones']:
                q=np.round(seg(p)).astype(int)
                for s in range(ST):
                    a,b=q[s],max(q[s]+1,q[s+1]);A.setdefault((p['s'],s),[]).append(x[a:b])
        G={}
        for k,v in A.items():
            v=np.concatenate(v);
            if len(v)==0: v=np.zeros((1,26))
            w=len(v)/(len(v)+12);m=v.mean(0);G[k]=(m,np.maximum(.08,w*v.var(0)+(1-w)*.6))
        mud=0;n=0
        for f in U:
            x=X[f['arq']];P=f['fones'];a0=max(0,int(P[0]['ini'])-3);b0=min(len(x),int(np.ceil(P[-1]['fim']))+3);T=b0-a0;K=len(P)*ST
            L=np.stack([-.5*(((x[a0:b0]-G[(p['s'],s)][0])**2/G[(p['s'],s)][1]).sum(1)+np.log(G[(p['s'],s)][1]).sum()) for p in P for s in range(ST)],1)
            J=[28,20,14,12,10,10,10][it]
            for i,p in enumerate(P):
                q=seg(p)-a0
                for s in range(ST):
                    t=np.arange(T);L[(t<q[s]-J)|(t>q[s+1]+J),i*ST+s]-=60
            D=np.full(K,-1e12);D[0]=L[0,0];B=np.zeros((T,K),bool)
            for t in range(1,T):
                an=np.r_[-1e12,D[:-1]];m=an>D;B[t]=m;D=np.where(m,an,D)+L[t]
            k=K-1;ini=np.zeros(K,int)
            for t in range(T-1,0,-1):
                if B[t,k]: ini[k]=t;k-=1
            for i,p in enumerate(P):
                na=float(ini[i*ST]+a0) if i else p['ini'];mud+=abs(na-p['ini']);n+=1;p['ini']=na
            for i,p in enumerate(P[:-1]): p['fim']=P[i+1]['ini']
        print(it,'mudou em média',round(mud/n*5,1),'ms',flush=True)
    json.dump(U,open(sys.argv[1],'w'),ensure_ascii=False)
    
if __name__=='__main__': main()
