import numpy as np,json
from PIL import Image
D='/tmp/claude-0/s/667494073717/scratchpad/ben/'; R=np.load(D+'h2/alto6.npz')
corpo=np.concatenate([R[k] for k in R.files if k.endswith('_v') and k!='cabeca_v']); cab=R['cabeca_v']; cab=cab[cab[:,2]>.68]
# coordenada horizontal de cada vista (para a direita da imagem)
U={'frente':(1,0),'costas':(-1,0),'direita':(0,-1),'esquerda':(0,1)}
M={}; 
for n in U: M[n]=np.asarray(Image.open(D+f'w_{n}.png'))[...,3]>128
def sil(P,n,s,ox,oz,T=335):     # silhueta em 1/4 de resolução
    u=(P[:,:2]@np.array(U[n]))*s+ox; v=-P[:,2]*s+oz; g=np.zeros((T,T),bool); i=(u/4).astype(int); j=(v/4).astype(int); k=(i>=0)&(i<T)&(j>=0)&(j<T); g[j[k],i[k]]=1; return g
F={}
for parte,P in (('corpo',corpo),('cabeca',cab)):
    for n in U:
        m=M[n][2::4,2::4]; ys=np.where(M[n].any(1))[0]; s0=(ys[-1]-ys[0])/1.985; best=(-1,)
        zc=(P[:,2].max(),P[:,2].min())
        def score(s,ox,oz):
            g=sil(P,n,s,ox,oz); 
            if parte=='cabeca': lim=int((-.70*s+oz)/4); a,b=g[:lim],m[:lim]
            else: lim=int((-.62*s+oz)/4); a,b=g[lim:],m[lim:]
            return (a&b).sum()/max(1,(a|b).sum())
        oz0=ys[-1]-.995*s0; c=(s0,670.,oz0); st=(s0*.03,24.,16.)
        for it in range(5):
            for s in (c[0]-st[0],c[0],c[0]+st[0]):
                for ox in np.linspace(c[1]-st[1]*2,c[1]+st[1]*2,5 if it else 13):
                    for oz in (c[2]-st[2],c[2],c[2]+st[2]):
                        q=score(s,ox,oz)
                        if q>best[0]: best=(q,s,ox,oz)
            c=best[1:]; st=tuple(x/2 for x in st)
        F[parte+'_'+n]=[float(x) for x in best[1:]]; print(parte,n,'encaixe',round(float(best[0]),3),[round(float(x),1) for x in best[1:]])
json.dump(F,open(D+'h2/encaixe.json','w'))
o=Image.new('RGB',(2000,1000))
for k,n in enumerate(('frente','direita','costas','esquerda')):
    im=np.zeros((335,335,3),np.uint8); im[...,0]=M[n][2::4,2::4]*255; im[...,1]=(sil(corpo,n,*F['corpo_'+n])|sil(cab,n,*F['cabeca_'+n]))*255; o.paste(Image.fromarray(im[:,70:265]).resize((500,860),0),(500*k,0))
o.save(D+'h2/ver.png')
