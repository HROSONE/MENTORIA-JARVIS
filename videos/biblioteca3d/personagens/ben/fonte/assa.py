import sys; sys.path.insert(0,'/tmp/claude-0/s/667494073717/scratchpad/ben')
from pinta import *
import time,os; SX='_l' if os.environ.get('LEVE') else ''; t0=time.time(); T=int(sys.argv[1]) if len(sys.argv)>1 else 2048
Z=np.load(D+'h2/baixo'+SX+'.npz'); R=np.load(D+'h2/alto6.npz'); prof=Prof(np.concatenate([R['corpo_v'],R['cabeca_v']])); uv=Z['uv']*T; ix=np.full((T,T),-1,np.int32); bc=np.zeros((T,T,3),np.float32)
for k,(a,b,c) in enumerate(uv):
    x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-.5).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+.5).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,T-1),min(y1,T-1)
    d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9 or x1<x0 or y1<y0: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); v=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; u=1-v-w; m=(u>=-.02)&(v>=-.02)&(w>=-.02)
    if m.any(): j,i=(Y[m]-.5).astype(int),(X[m]-.5).astype(int); ix[j,i]=k; bc[j,i]=np.stack([u[m],v[m],w[m]],-1)
m=ix>=0; k=ix[m]; q=bc[m][:,:,None]; P=(Z['P'][k]*q).sum(1).astype(float); N=(Z['N'][k]*q).sum(1).astype(float); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; pu=(Z['pano'][k]*q).sum(1); pa=Z['parte'][k]; C=np.zeros((len(P),3)); print('texels',len(P),round(len(P)/T/T,2),round(time.time()-t0,1))
for i,n in enumerate(('corpo','cabeca','faixa_frente','faixa_curta','cauda','estola')):
    g=pa==i; C[g]=np.clip(pinta(P[g],N[g],n,prof,pu[g])[0],0,1); print(n,int(g.sum()),round(time.time()-t0,1))
im=np.zeros((T,T,3)); im[m]=C; _,j=nd.distance_transform_edt(~m,return_indices=True); im=im[j[0],j[1]]; Image.fromarray((im[::-1]*255+.5).astype(np.uint8)).save(D+'h2/ben_cor'+SX+'.png'); print('FIM',round(time.time()-t0,1))
