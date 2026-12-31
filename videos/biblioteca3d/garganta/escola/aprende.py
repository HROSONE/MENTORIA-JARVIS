# GARGANTA, a escola: mede nas gravações do Davi a forma do tubo a cada 5 ms (não guarda som nenhum)
import json,numpy as np,subprocess,sys
SR=22050;H=110;N=24;W=int(SR*.026)
def le(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def altura(y):
    J=int(SR*.03);a=SR//330;b=SR//65;n=len(y)//H;h=np.zeros(n);cl=np.zeros(n);z=np.r_[np.zeros(J),y,np.zeros(J+b)]
    for i in range(n):
        o=i*H+J//2;q=z[o:o+J+b];w=q[:J];e=w@w
        if e/J<2e-5: continue
        c=np.correlate(q,w,'valid')[:b+1];s=np.cumsum(np.r_[0,q*q]);en=s[J:J+b+1]-s[:b+1];c=c/np.sqrt(e*en+1e-12);k=a+int(np.argmax(c[a:b+1]))
        for d in range(a+1,k):
            if c[d]>.9*c[k] and c[d]>=c[d-1] and c[d]>=c[d+1]: k=d;break
        cl[i]=c[k];h[i]=SR/k if c[k]>.55 else 0
    v=h[h>0];md=np.median(v);s=12*np.log2(np.where(h>0,h,md)/md);h[s>10]/=2;h[s<-10]=0;return h,cl
def tubo(y,h=None):
    p=np.r_[y[0],y[1:]-.97*y[:-1]];z=np.r_[np.zeros(W//2),p,np.zeros(W)];y0=np.r_[np.zeros(W//2),y,np.zeros(W)];n=len(y)//H;w=np.hanning(W);wc=np.zeros(W);q=int(SR*.013);wc[W//2-q//2:W//2-q//2+q]=np.hanning(q);lag=np.exp(-.5*(2*np.pi*35*np.arange(N+1)/SR)**2);K=np.zeros((n,N));G=np.zeros(n);E=np.zeros(n)
    for i in range(n):
        s=z[i*H:i*H+W]*w
        if h is not None and not h[i]: s=z[i*H:i*H+W]*wc          # sem voz: olha um instante mais curto, pra não borrar o estalo do p, t, k
        r=np.array([s[:W-j]@s[j:] for j in range(N+1)])*lag;r[0]=r[0]*1.0002+1e-7;e=r[0];a=np.zeros(N+1);a[0]=1
        for m in range(1,N+1):
            k=-(a[:m]@r[m:0:-1])/e;K[i,m-1]=k;a[1:m+1]=a[1:m+1]+k*a[m-1::-1][:m] if m>1 else np.array([k]);e*=1-k*k
        ww=w if h is None or h[i] else wc;G[i]=np.sqrt(max(e,0)/(ww@ww));E[i]=np.sqrt(((y0[i*H:i*H+W]*w)**2).sum()/(w@w))
    return K,G,E
if __name__=='__main__':
    for a in sys.argv[1:]:
        y=le(f'../voz/sai/{a}.wav');h,c=altura(y);K,G,E=tubo(y,h);np.savez(f'an_{a}.npz',h=h,c=c,K=K,G=G,E=E);print(a,len(y)/SR,K.shape,abs(K).max().round(3),flush=True)
