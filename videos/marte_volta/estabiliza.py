# estabiliza.py origem destino ini fim resto : tira o tremor quadro a quadro (só deslocamento), respeita cortes, deixa 'resto' do tremor
import cv2,numpy as np,sys,os
o,d,a,b,k=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]); os.makedirs(d,exist_ok=True); w=cv2.createHanningWindow((960,540),cv2.CV_32F)
g=lambda f: cv2.resize(cv2.imread(f'{o}/f{f:05d}.jpg',0),(960,540)).astype(np.float32); G=[g(f) for f in range(a,b+1)]; S=[0]+[i+1 for i in range(len(G)-1) if np.abs(G[i+1]-G[i]).mean()>30]+[len(G)]; print('tomadas',[x+a for x in S])
D=np.zeros((len(G),2))
for s,e in zip(S,S[1:]):
    p=np.zeros((e-s,2))
    for i in range(s+1,e): m,_=cv2.phaseCorrelate(G[i-1],G[i],w); p[i-s]=p[i-s-1]+np.array(m)*2
    t=np.arange(e-s); K=np.exp(-.5*((t[:,None]-t[None])/5.)**2); K/=K.sum(1,keepdims=True); D[s:e]=(K@p-p)*(1-k)
z=1+2*max(np.abs(D[:,0]).max()/1920,np.abs(D[:,1]).max()/1080)+.002; print('zoom',round(z,3),'correção máx',np.abs(D).max(0).round(1))
for i in range(len(G)):
    M=np.float32([[z,0,(1-z)*960+D[i,0]*z],[0,z,(1-z)*540+D[i,1]*z]]); cv2.imwrite(f'{d}/f{i+a:05d}.jpg',cv2.warpAffine(cv2.imread(f'{o}/f{i+a:05d}.jpg'),M,(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),[1,95])
P=[]
H=[cv2.resize(cv2.imread(f'{d}/f{f:05d}.jpg',0),(960,540)).astype(np.float32) for f in range(a,b+1)]
for i in range(1,len(H)):
    if i not in S: P.append(np.abs(np.array(cv2.phaseCorrelate(H[i-1],H[i],w)[0])*2))
print('tremor agora',np.mean(P,0).round(2))
