# pinta pontos (P,N) com as 4 vistas da folha; usado na prévia (vértices) e na textura final (texels)
import numpy as np,json
from PIL import Image,ImageFilter
from scipy.spatial import cKDTree
from scipy import ndimage as nd
D='/tmp/claude-0/s/667494073717/scratchpad/ben/'
F=json.load(open(D+'h2/encaixe.json')); U={'frente':np.array([1.,0]),'costas':np.array([-1.,0]),'direita':np.array([0,-1.]),'esquerda':np.array([0,1.])}
DIR={'frente':np.array([0,-1.,0]),'costas':np.array([0,1.,0]),'direita':np.array([-1.,0,0]),'esquerda':np.array([1.,0,0])}
IMG={}
for n in U:
    a=np.asarray(Image.open(D+f'w_{n}.png')).astype(np.float32)/255; m=nd.binary_erosion(a[...,3]>.6,iterations=3); d,ix=nd.distance_transform_edt(~m,return_indices=True); rgb=a[...,:3][ix[0],ix[1]]; IMG[n]=(rgb,nd.distance_transform_edt(m)-d)
def am(img,u,v):
    return np.stack([nd.map_coordinates(img[...,k],[v,u],order=1,mode='nearest') for k in range(3)],-1)
class Prof:   # mapa de profundidade por vista, a partir dos vértices do modelo detalhado
    def __init__(s,V):
        s.g={}; s.r=.0045
        for n in U:
            u=V[:,:2]@U[n]; q=V@DIR[n]; i=((u+.7)/s.r).astype(int); j=((V[:,2]+1.1)/s.r).astype(int); g=np.full((500,330),-9.,np.float32); np.maximum.at(g,(j,i),q); s.g[n]=nd.maximum_filter(g,3)
    def ve(s,n,P,tol=.02):
        u=P[:,:2]@U[n]; i=np.clip(((u+.7)/s.r).astype(int),0,329); j=np.clip(((P[:,2]+1.1)/s.r).astype(int),0,499); return (P@DIR[n])>s.g[n][j,i]-tol
COSTAS=np.asarray(Image.open(D+'w_costas.png').convert('RGB')).astype(np.float32)/255
BRUTA=np.asarray(Image.open(D+'w_frente.png').convert('RGB')).astype(np.float32)/255
PANO={'estola':([(566,566),(548,752),(527,922)],[(576,566),(614,715),(617,858)]),'cauda':([(481,676),(451,744),(394,806),(374,848)],[(486,716),(447,806),(440,857),(433,908)]),'faixa_curta':([(669,572),(681,651),(691,712)],[(698,584),(746,651),(781,736)]),'faixa_frente':([(716,740),(731,805),(751,916)],[(764,752),(794,821),(834,942)])}
def lum(c): return c@np.array([.3,.59,.11])
def pinta(P,N,parte,prof,uv=None):
    f='cabeca_' if parte=='cabeca' else 'corpo_'; cor=np.zeros((len(P),3)); tot=np.zeros(len(P)); x,y,z=P.T
    if parte in PANO:
        E,Q=(np.array(k,float) for k in PANO[parte]); a,t=uv[:,0],1-uv[:,1]
        def cv(K,t): k=np.linspace(0,1,len(K)); return np.stack([np.interp(t,k,K[:,q]) for q in (0,1)],-1)
        t=np.clip((t-.33)/.67,0,1) if parte=='faixa_frente' else t
        a=.07+.86*a; p=cv(E,t)*(1-a[:,None])+cv(Q,t)*a[:,None]; return am(COSTAS if parte=='estola' else BRUTA,p[:,0],p[:,1]),np.ones(len(P),bool)
    if parte=='corpo':
        zz=[-.19,-.12,-.06,0,.06,.14,.26,.40,.50]; braco=((x>np.interp(z,zz,[.345,.322,.293,.272,.260,.238,.225,.225,.22]))|(x<np.interp(z,zz,[-.235,-.208,-.178,-.156,-.140,-.120,-.10,-.11,-.12])))&(z>-.19)
        lado=np.where(braco,1.,np.where(z<-.62,.9,np.where(z>.50,.5,0.)))
    else: lado=np.ones(len(P))
    for n in U:
        s,ox,oz=F[f+n]; u=P[:,:2]@U[n]*s+ox; v=-z*s+oz; c=np.clip(N@DIR[n],0,1); w=np.clip((c-.12)/.88,0,1)**(4.5 if parte=='cabeca' else 2.6)
        if n in('direita','esquerda'): w=w*lado
        if parte=='cabeca' and n!='frente': w=w*np.where((y<-.050)&(abs(x-.052)<.105)&(z<.815),.004,1)
        if parte=='cabeca' and n=='frente': w=w*np.where((y>-.058)&(z<.815)&(abs(N[:,0])>.25),.01,1)
        dist=nd.map_coordinates(IMG[n][1],[v,u],order=1,mode='constant',cval=-99); w=w*(dist>-7)*prof.ve(n,P); cor+=am(IMG[n][0],u,v)*w[:,None]; tot+=w
    ok=tot>.02; cor[ok]/=tot[ok,None]
    if (~ok).any():
        T=cKDTree(np.c_[P[ok],N[ok]*.03]); dd,ii=T.query(np.c_[P[~ok],N[~ok]*.03],k=4,workers=3); cor[~ok]=np.median(cor[ok][ii],axis=1)
    if parte=='cabeca':
        dx=abs(x-.052); L=lum(cor); cro=cor[:,0]-cor[:,2]; quente=(cro>.055)|(L>.42)
        neutro=(L<.22)&(cro<.03)&(cro>-.05)&(z>.72); rng=np.random.default_rng(1)
        def troca(alvo,fonte,k):
            f=np.where(fonte)[0]; f=f if len(f)<60000 else rng.choice(f,60000,False); T=cKDTree(P[f]); _,ii=T.query(P[alvo],k=k,workers=3); cor[alvo]=cor[f][ii].mean(1)
        orelha=(y>-.012)&(y<.050)&(z>.712)&(z<.800)&(dx>.070)&(dx<.116)
        franja=.752+.016*abs(((y*38)%1)*2-1)                                     # as mechas da têmpora terminam em pontas
        errada=quente&~orelha&(z>.664)&((dx>np.where((y>-.062)&(y<.050)&(z<.806)&(z>.715),np.where(((abs(N[:,0])>.45)|(N[:,2]<-.30))&(N[:,1]>-.45),.170,.100),.108))|(z>.835)|((y>.050)&(z>.695)))
        troca(errada,neutro,5); L=lum(cor); cro=cor[:,0]-cor[:,2]
        boca=(dx<.030)&(z>.692)&(z<.716)&(y<-.09); pele=(L>.70)&(cro>.08)&(z>.67)&(z<.80)&(dx<.09)&(y<.02)
        face=(y<.046)&(z>np.where(y<-.050,.664,.716+.35*np.clip(y+.05,0,.1)))&(z<np.where(y<-.055,.735+.020*abs(((dx*42)%1)*2-1),.722))&(dx<.106)&~orelha; troca(face&(L<.64)&~boca,pele,30)
        liso=face&~boca&((dx>.055)|(y>-.09))&(lum(cor)>.5); troca(liso,pele&(y<-.05),260)
    if parte=='corpo':
        r=np.hypot(x-.06,y); fora=((N[:,0]*(x-.06)+N[:,1]*y)/np.maximum(r,.01)>.2); perna=np.interp(z,[-.7,-.45,-.24,0],[.30,.25,.215,.17])
        saia=(z<.05)&(z>-.80)&~braco&(r>perna-.02)&fora
        suja=saia&~((y<-.125)&(x>-.02)&(z>-.075))&(lum(cor)>.56)&(cor[:,0]-cor[:,2]<.16)&((x<.03)|(y<.12)); fraca=saia&~((y<-.125)&(x>-.02)&(z>-.075))&((tot<.09)|suja)&(y<np.interp(z,[-.45,-.32,-.24,-.12,.06],[.36,.30,.27,.23,.18])); ang=((np.arctan2(y,x-.06)+np.pi)/(2*np.pi)*180).astype(int)%180; base=np.full(180,9.); np.minimum.at(base,ang[saia],z[saia]); base=nd.maximum_filter1d(nd.minimum_filter1d(base,3,mode='wrap'),3,mode='wrap')
        ruido=(np.sin(z*31+x*9)+np.sin(y*47-z*13))*.006; pano=np.array([.135,.132,.138])[None]+ruido[:,None]
        hem=(z-base[ang]<.020); cor[fraca]=np.where(hem[fraca][:,None],np.array([[.66,.52,.31]]),pano[fraca])
        # o que nenhuma vista mostra: axila e calça escuras, sem manchas
        axE=np.interp(z,[-.86,-.47,.03],[.22,.20,.15]); axD=np.interp(z,[-.86,-.47,.03],[-.10,-.08,-.04]); ayE=np.interp(z,[-.86,-.47,.03],[.03,.02,.0]); per=np.minimum(np.hypot(x-axE,y-ayE),np.hypot(x-axD,y-ayE))<.125
        sombra=((per&(z<.03)&(z>-.66)&(tot<.12)&(lum(cor)>.20))|(~braco&(z>-.02)&(z<.42)&(tot<.12)&(lum(cor)>.22)&((x>.17)|(x<-.05)))); cor[sombra]=pano[sombra]*.9
    return np.clip(cor,0,1),ok
