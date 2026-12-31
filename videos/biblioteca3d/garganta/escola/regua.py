import json,sys,subprocess,numpy as np,wave,numba as nb,time
from aprende import le,altura,tubo,SR,H
from afina import cep_
from marca import marcas
@nb.njit(cache=True)
def dtw(A,B):
    n,m=len(A),len(B);C=np.full((n+1,m+1),1e18);C[0,0]=0;W=np.zeros((n,m),np.int8);r=max(80,abs(n-m)+60)
    for i in range(n):
        c=int(i*m/n)
        for j in range(max(0,c-r),min(m,c+r)):
            d=0.
            for k in range(A.shape[1]): d+=(A[i,k]-B[j,k])**2
            d=d**.5;a,b,e=C[i,j],C[i,j+1]+.35*d,C[i+1,j]+.35*d
            if a<=b and a<=e: w=0;v=a
            elif b<=e: w=1;v=b
            else: w=2;v=e
            W[i,j]=w;C[i+1,j+1]=v+d
    i,j=n-1,m-1;P=np.zeros((n+m,2),np.int64);q=0;P[0]=(i,j);q=1
    while i>0 or j>0:
        w=W[i,j]
        if w==0:i-=1;j-=1
        elif w==1:i-=1
        else:j-=1
        i=max(i,0);j=max(j,0);P[q]=(i,j);q+=1
    return P[:q][::-1],C[n,m]/(n+m)
if __name__=='__main__':
    p=sys.argv[1];L=json.load(open(f'fab/g{p}.json'));g=np.fromfile(f'fab/g{p}.f32',np.float32).astype(float);Y=[np.zeros(H*20)];t=H*20;O=[];t0=time.time()
    N=lambda c:(c-c.mean(0))/(c.std(0)+1e-6)
    for l in L:
        y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',l['arq'],'-ac','1','-ar',str(SR),'-af','highpass=f=60','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float);e=np.sqrt(np.convolve(y**2,np.ones(441)/441,'same'));q=np.where(e>e.max()*.02)[0]
        y=y[max(0,q[0]-900):q[-1]+1800];y=y*.09/np.sqrt((y**2).mean());y=y[:len(y)//H*H];r=g[l['ini']:l['ini']+l['n']];rr=np.random.default_rng(1)
        P,c=dtw(N(cep_(r+3e-4*rr.standard_normal(len(r)))),N(cep_(y+3e-4*rr.standard_normal(len(y)))));u=np.unique(P[:,0]);v=np.array([P[P[:,0]==k,1].mean() for k in u]);f=lambda x:float(np.interp(x,u,v))+t/H
        F=[x for x in l['F']][1:];O.append(dict(arq=f'f{p}',jeito='narrador',custo=float(c),texto=l['texto'],fon=l['fon'],n=l['n'],fones=[dict(s=x['s'],ini=f(x['a']),fim=max(f(x['b']),f(x['a'])+1)) for x in F]));Y+=[y,np.zeros(H*16)];t+=len(y)+H*16
    y=np.concatenate(Y);(np.clip(y,-1,1)*32000).astype(np.int16).tofile(f'au_f{p}.i16')
    with wave.open(f'../voz/sai/f{p}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32000).astype('<i2').tobytes())
    json.dump(O,open(f'fab/p{p}.json','w'),ensure_ascii=False);print(p,'régua',round(time.time()-t0),'s',round(t/SR),'s de voz',flush=True)
    h,c=altura(y);K,G,E=tubo(y,h);np.c_[h,c,G,K].astype(np.float32).tofile(f'an_f{p}.f32');marcas(y,h).astype(np.int32).tofile(f'mk_f{p}.i32');print(p,'medido',round(time.time()-t0),'s',flush=True)
