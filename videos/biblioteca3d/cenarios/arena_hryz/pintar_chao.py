#!/usr/bin/env python3
"""Pinta o chão da ARENA HRYZ (cor, relevo, brilho e luzes) a partir das medidas de arena_mapa.json, e a chapa de metal das peças.
uso: python3 pintar_chao.py [largura=4096] [--solo]   ->  gerado/chao_{cor,normal,orm,luz}.png  metal_{cor,normal,orm}.png"""
import json,sys,os,math,numpy as np,cv2
A=os.path.dirname(os.path.abspath(__file__)); G=A+'/gerado/'; os.makedirs(G,exist_ok=True); M=json.load(open(A+'/arena_mapa.json')); PH=A+'/../../polyhaven/textura/'
LX,LZ=132.,104.; SOLO='--solo' in sys.argv; W=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 4096;   # --solo: chão sem as lajes (elas saem nítidas no jogo) e as máscaras
H=int(round(W*LZ/LX/4)*4); E=W/LX; rng=np.random.default_rng(7)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=(xx+.5)/E-LX/2; Z=(yy+.5)/E-LZ/2; U=lambda x,z:((x+LX/2)*E,(z+LZ/2)*E)
def ruido(esc,sem,oit=4):
    r=np.random.default_rng(sem); s=np.zeros((H,W),np.float32); a=1; t=0
    for o in range(oit):
        n=max(2,int(LX/esc*2**o)); m=max(2,int(LZ/esc*2**o)); s+=a*cv2.resize(r.random((m+3,n+3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); t+=a; a*=.5
    return s/t
def tex(nome,metros,mapa='diff',lin=True):
    d=PH+nome+'/'; f=[q for q in os.listdir(d) if ('_'+mapa) in q][0]; i=cv2.imread(d+f).astype(np.float32)/255; n=max(8,int(metros*E)); i=cv2.resize(i,(n,n),interpolation=cv2.INTER_AREA); i=np.tile(i,(H//n+2,W//n+2,1))[:H,:W]; return i
suave=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1)); mix=lambda a,b,k:a+(b-a)*(k[...,None] if a.ndim==3 else k)
def longe(P,fecha=False):                                                                 # distância (m) até a linha
    m=np.full((H,W),255,np.uint8); cv2.polylines(m,[np.array([[int(v*16) for v in U(*p)] for p in P],np.int32)],fecha,0,1,cv2.LINE_8,4); return cv2.distanceTransform(m,cv2.DIST_L2,5)/E
R=[[(p['x'],p['z']) for p in r] for r in M['rotas']]; dr=np.min([longe(r) for r in R],0); g=ruido(9,1); f=ruido(1.4,2); mi=ruido(.35,3,3)
lum=lambda i:i.mean(2,keepdims=True)
def tinge(i,cor,k=.75): L=lum(i); L=L/L.mean(); return np.clip(np.array(cor[::-1],np.float32)*L*k+i*(1-k),0,1)
def cantos(ex,ez,rf,rb):                                                                    # distância até a borda de um retângulo de cantos redondos (rf: cantos sem base)
    r=np.where(X*Z>0,rf,rb); qx=np.abs(X)-(ex-r); qz=np.abs(Z)-(ez-r); return np.where((qx>0)&(qz>0),r-np.hypot(qx,qz),np.minimum(ex-np.abs(X),ez-np.abs(Z)))
fo=cantos(M['meio']['x'],M['meio']['z'],M['meio']['rFora'],M['meio']['rBase'])
sgn=np.where(X-Z*.0<0,1,-1)*1.; XB=np.where((X<0),X,-X); ZB=np.where((X<0),Z,-Z)              # lado vermelho girado para cima do azul
def praca(x0=-20.4,z0=13.2,r=12.): qx=XB-(x0-r); qz=(z0+r)-ZB; return np.where((qx>0)&(qz>0),r-np.hypot(np.maximum(qx,0),np.maximum(qz,0)),np.minimum(x0-XB,ZB-z0))
pr=np.minimum(praca(),fo+1.2); dn=np.hypot(XB+42,ZB-29); an=np.arctan2(ZB-29,XB+42)
# ------------------------------------------------ grama
gr=tex('sparse_grass',5); fl=tex('forrest_ground_01',5.5)
grama=mix(tinge(gr,(.20,.33,.13),.8),tinge(gr,(.33,.42,.16),.8),suave(.38,.64,g)); mata=mix(tinge(fl,(.12,.22,.11),.75),tinge(fl,(.20,.24,.12),.65),suave(.45,.7,f)); par=np.full((H,W),99,np.float32)
for m in M['muros']: par=np.minimum(par,longe([(p['x'],p['z']) for p in m['pts']])-m['r'])
cor=mix(grama,mata,np.maximum(1-suave(-.2,1.7,par+(f-.5)*2),1-suave(-1.2,.8,fo+(f-.5)*2))); alt=lum(gr)[...,0]*.5+f*.6; asp=np.full((H,W),.92,np.float32); met=np.zeros((H,W),np.float32); luz=np.zeros((H,W,3),np.float32); AZ=np.array((1.,.55,.10),np.float32); VM=np.array((.10,.16,1.),np.float32); time=lambda x:np.where(x[...,None]<0,AZ,VM)   # BGR
# ------------------------------------------------ lago
dl=np.full((H,W),99.,np.float32); LG=M['lago']
for a,b in zip(LG,LG[1:]):                                                                  # cápsulas de raio variável, juntas de leve
    for k in np.linspace(0,1,9): c=[a[i]+(b[i]-a[i])*k for i in range(3)]; d=np.hypot(X-c[0],Z-c[1])-c[2]; h=np.clip(.5+.5*(dl-d)/1.2,0,1); dl=dl+(d-dl)*h-1.2*h*(1-h)
dl=dl+(g-.5)*2.2+(f-.5)*.8; seco=suave(3.9,4.5,dr); kl=(1-suave(-.35,.35,dl))*seco
# ------------------------------------------------ terra batida: o meio dos corredores da selva e a volta das estradas
terra=mix(tinge(tex('brown_mud_leaves_01',4.5),(.40,.31,.21),.7),tinge(tex('dry_ground_rocks',5),(.47,.38,.26),.7),suave(.4,.65,g)); moi=np.full((H,W),99,np.float32)
for m in M['moitas']: moi=np.minimum(moi,(np.sqrt(((X-m['x'])/m['rx'])**2+((Z-m['z'])/m['rz'])**2)-1)*min(m['rx'],m['rz']))
vao=np.minimum(np.minimum(par,moi+.6),np.minimum(dl,fo)); kt=suave(1.15,2.1,vao+(f-.5)*1.7+(mi-.5)*.5)*suave(3.2,4.6,dr)*.9; kt=np.maximum(kt,(1-suave(3.5,4.7,dr+(f-.5)*2.4))*.95)
cp=np.full((H,W),99,np.float32)
for a in M['acampamentos']: cp=np.minimum(cp,np.hypot(X-a['x'],Z-a['z']))
kt=np.maximum(kt,1-suave(1.9,3.0,cp+(f-.5)*1.4)); tuf=suave(.56,.66,ruido(.8,9,3)); kt=kt*(1-.55*tuf); cor=mix(cor,terra,kt); alt=mix(alt,f*.32+mi*.1,kt); cor=mix(cor,terra*.72,(1-suave(1.2,2.4,cp+(f-.5)*1.4))*.8)
# margem e fundo
areia=tinge(tex('coast_sand_01',4),(.50,.44,.32),.7); ka=(1-suave(.15,1.5,dl+(mi-.5)*1.2))*seco; cor=mix(cor,areia,ka); asp=mix(asp,np.full_like(asp,.55),ka*.7); seixo=tinge(tex('coral_gravel',3.4),(.30,.36,.35),.7); fundo=np.clip(-dl/4.5,0,1); cor=mix(cor,mix(seixo,seixo*np.array((.62,.50,.24),np.float32),fundo),kl); alt=mix(alt,lum(seixo)[...,0]*.4,ka)
# ------------------------------------------------ estrada de lajes
LE=2.75
def ao_longo(r):
    P=np.array(r,np.float32); c=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.zeros((H,W),np.float32); m=np.full((H,W),1e9,np.float32); la=np.zeros((H,W),np.float32)
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; d=b-a; L=np.hypot(*d); x0,x1=min(a[0],b[0])-5,max(a[0],b[0])+5; z0,z1=min(a[1],b[1])-5,max(a[1],b[1])+5; i0,i1=[int(np.clip((v+LX/2)*E,0,W)) for v in (x0,x1)]; j0,j1=[int(np.clip((v+LZ/2)*E,0,H)) for v in (z0,z1)]; sl=np.s_[j0:j1,i0:i1]; px,pz=X[sl]-a[0],Z[sl]-a[1]; k=np.clip((px*d[0]+pz*d[1])/L**2,0,1); q=np.hypot(px-d[0]*k,pz-d[1]*k); w=q<m[sl]; m[sl]=np.where(w,q,m[sl]); s[sl]=np.where(w,c[i]+L*k,s[sl]); la[sl]=np.where(w,(px*d[1]-pz*d[0])/L,la[sl])
    return s,m,la
pedra=tinge(tex('rocky_terrain_02',6),(.45,.44,.41),.9); hsh=lambda a,b:np.mod(np.sin(a*127.1+b*311.7)*43758.5453,1).astype(np.float32)
LSD=np.zeros((H,W),np.float32); LTO=np.full((H,W),.5,np.float32)
for i,r in enumerate(R):
    s,m,la=ao_longo(r); s=s+(f-.5)*.16; la=la+(mi-.5)*.10; fi=np.floor(s/1.25); u=s/1.25-fi; n=2+np.floor(hsh(fi,i+1.)*3); de=hsh(fi,i+9.)-.5; q=(la+LE)/(2*LE)*n+de; co=np.floor(q); v=q-co; h=hsh(fi+co*7.3,co+i); bo=np.minimum(np.minimum(u,1-u)*1.25,np.minimum(v,1-v)*2*LE/n); aqui=suave(.03,.085,bo-(mi-.5)*.05); some=(h>.90)|((np.abs((co+.5-de)/n*2-1)>.62)&(h>.52)); k=aqui*(~some)*(m<LE+1.2)*(np.abs((co+.5-de)/n*2-1)<1.02); fica=(~some)&(m<LE+1.2)&(np.abs((co+.5-de)/n*2-1)<1.02); LSD=np.where(fica,np.maximum(LSD,np.clip((bo-(mi-.5)*.05-(f-.5)*.09)/.5,0,1)),LSD); LTO=np.where(fica,hsh(fi*3.1,co*5.7+i),LTO); k=cv2.GaussianBlur(k.astype(np.float32),(0,0),.7)
    pe=pedra*(.74+.42*hsh(fi*3.1,co*5.7+i))[...,None]*(.80+.35*g[...,None]); musgo=suave(.55,.72,f+(1-suave(0,.35,bo))*.12); pe=mix(pe,pe*np.array((.50,.86,.70),np.float32),musgo*.6); cor=mix(cor*(1-.35*(1-suave(.0,.1,bo))[...,None]*((m<LE)&~some)[...,None]),pe,k*(0 if SOLO else 1)); alt=mix(alt,.72+lum(pedra)[...,0]*.2-.12*(1-suave(.05,.2,bo)),k); asp=mix(asp,np.full_like(asp,.74),k)
# ------------------------------------------------ praças de metal das bases
risco=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),sigmaX=9,sigmaY=.6); risco=(risco-risco.mean())/risco.std(); fer=suave(.56,.80,ruido(3.2,12,4))
def chapa(base,var): c=np.array(base[::-1],np.float32)*(1+(var[...,None]-.5)*.36)*(1+risco[...,None]*.03)*(.86+.28*g[...,None]); return np.clip(mix(c,c*np.array((.62,.78,1.10),np.float32),fer*.55),0,1)
az_=np.where(X<0,1.,0.)[...,None].astype(np.float32); base_=np.where(X<0,0,1)
nr=np.floor(np.clip((dn-4.6)/4.2,0,9)); ns=np.array([12,12,16,24,24,32,32,32,32,32],np.float32)[nr.astype(int)]; aa=an/(2*math.pi)*ns; sa=np.floor(aa); va=hsh(sa+nr*13.7,nr+3.); ja=np.minimum(aa-sa,1-(aa-sa))*2*math.pi/ns*np.maximum(dn,1); jr=np.abs(np.mod(dn-4.6,4.2)-2.1); jr=2.1-jr; j=np.minimum(ja,jr); junta=1-suave(.035,.09,j); ch=chapa((.37,.39,.43),va); ch=ch*(.92+.08*az_)+0; sub=(hsh(sa*3.3+nr,nr*9.1)>.62)&(j>.34); borda_=(1-suave(.02,.05,np.abs(j-.34)))*(hsh(sa*3.3+nr,nr*9.1)>.62); ch=mix(ch,ch*.55,borda_); ch=mix(ch,ch*1.16,sub*.8); ch=mix(ch,ch*.2,junta)
kb=suave(-.05,.05,pr); cor=mix(cor,ch,kb); met=mix(met,np.full_like(met,.82),kb); asp=mix(asp,.40+.22*va+.18*fer,kb); alt=mix(alt,.80-junta*.55-borda_*.2,kb); fr=np.abs(pr-.32); kf=1-suave(.34,.38,fr); cor=mix(cor,np.full_like(cor,.12),kf); alt=mix(alt,np.full_like(alt,.98),kf)
fio=lambda d,l:1-suave(l,l+.05,np.abs(d)); tra=np.abs(np.sin(an*12))>.2
luz+=time(X)*((fio(dn-8.8,.045)*tra+fio(dn-17.2,.04)*tra)*(pr>1)+fio(pr-.32,.05)*(np.mod(XB+ZB,4)>.35)*(pr<1))[...,None]*.95; raio_=(1-suave(.03,.07,np.abs(np.mod(an+math.pi/8,math.pi/4)-math.pi/8)*dn))*(dn>8.8)*(dn<13)*(pr>1); luz+=time(X)*raio_[...,None]*.6
for bx,bz in ((-49.5,22),(-32,22),(-32,35.5),(-49.5,35.5)): d=np.hypot(XB-bx,ZB-bz); k=1-suave(1.95,2.0,d); cor=mix(cor,chapa((.30,.33,.38),hsh(np.floor(np.arctan2(ZB-bz,XB-bx)/(math.pi/4)),d*0)),k); luz=mix(luz,np.zeros_like(luz),k); luz+=time(X)*(fio(d-1.75,.05))[...,None]
# discos das torres e ilhas dos chefes
for t in M['torres']:
    d=np.hypot(X-t['x'],Z-t['z']); k=1-suave(2.45,2.52,d); at=np.arctan2(Z-t['z'],X-t['x']); jun=np.maximum(1-suave(.04,.09,np.abs(np.mod(at,math.pi/4)-math.pi/8)*np.maximum(d,.3)),1-suave(.03,.07,np.abs(d-1.9))); c=chapa((.33,.35,.39),hsh(np.floor(at/(math.pi/4)),d*0+t['x'])); c=mix(c,c*.22,jun); cor=mix(cor,c,k); met=mix(met,np.full_like(met,.82),k); asp=mix(asp,np.full_like(asp,.45),k); alt=mix(alt,.9-jun*.5,k); luz=mix(luz,np.zeros_like(luz),k); luz+=(AZ if t['time']==0 else VM)*fio(d-2.24,.05)[...,None]
for c in M['chefes']:
    d=np.hypot(X-c['x'],Z-c['z'])+(f-.5)*.5; at=np.arctan2(Z-c['z'],X-c['x']); k=1-suave(4.1,4.35,d); nn=np.where(d<1.7,5,np.where(d<3,9,14)); q=at/(2*math.pi)*nn+hsh(nn*1.,nn*2.); v=q-np.floor(q); jr=np.minimum(np.minimum(np.abs(d-1.7),np.abs(d-3)),np.minimum(v,1-v)*2*math.pi/nn*np.maximum(d,.3)); pe=pedra*(.62+.45*hsh(np.floor(q),nn*3.))[...,None]; pe=mix(pe,pe*np.array((.50,.86,.70),np.float32),suave(.5,.7,f)*.6); pe=mix(pe*.3,pe,suave(.03,.10,jr)); cor=mix(cor,pe,k); alt=mix(alt,.8-.5*(1-suave(.03,.1,jr)),k); asp=mix(asp,np.full_like(asp,.7),k); c_=np.array((1.,.25,.62) if c['poder']=='forca' else (.2,.72,1.),np.float32); luz+=c_*(fio(d-2.35,.05)*(np.sin(at*7)>-.4)*k)[...,None]*.9; kl=kl*(1-k)
# ------------------------------------------------ borda de metal da plataforma
EX,EZ,CH=63.5,49.5,9.; dq=np.minimum(np.minimum(EX-np.abs(X),EZ-np.abs(Z)),(EX+EZ-CH-np.abs(X)-np.abs(Z))/math.sqrt(2)); k=1-suave(4.6,4.66,dq); lado=np.where((EZ-np.abs(Z)<EX-np.abs(X)),X,Z); q=lado/5; jun=np.maximum(1-suave(.05,.11,np.abs(np.mod(q,1)-.5)*5),1-suave(.04,.09,np.abs(dq-2.6))); c=chapa((.33,.34,.36),hsh(np.floor(q+.5),np.floor(dq/2.6))); c=mix(c,c*.22,jun); cor=mix(cor,c,k); met=mix(met,np.full_like(met,.82),k); asp=mix(asp,.45+.2*fer,k); alt=mix(alt,.9-jun*.5,k); luz=mix(luz,np.zeros_like(luz),k)
ocl=np.minimum(par,np.maximum(fo,-fo)); cor=cor*(1-.42*(1-suave(-.3,1.1,ocl))*(1-kb*0)*(fo>-1.5))[...,None]                                               # sombra de contato no pé dos muros
sol=np.clip(.80+.30*cv2.GaussianBlur(alt,(0,0),1.2),.7,1.1); cor=np.clip(cor*sol[...,None]*1.14,0,1)
def normal(h,forca): h=cv2.GaussianBlur(h.astype(np.float32),(0,0),.8); gx=cv2.Sobel(h,cv2.CV_32F,1,0)*forca; gy=cv2.Sobel(h,cv2.CV_32F,0,1)*forca; n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return (n[...,::-1]*.5+.5)
grava=lambda n,i:cv2.imwrite(G+n+'.png',(np.clip(i,0,1)*255+.5).astype(np.uint8))
if SOLO:                                                                                    # solo e máscaras (cinza): distância até a borda da laje, tom de cada laje, terra batida e distância até a água
    livre=(1-suave(-.1,.1,pr)); g2=lambda a:cv2.resize(a.astype(np.float32),(W//2,H//2),interpolation=cv2.INTER_AREA); grava('chao_solo',cor); grava('m_laje',g2(LSD*livre*(1-kl))); grava('m_tom',g2(cv2.dilate(LTO,np.ones((3,3))) if 0 else LTO)); grava('m_terra',g2(np.clip(kt,0,1)*livre)); ilha=9*(1-suave(4,5.4,np.min([np.hypot(X-c['x'],Z-c['z']) for c in M['chefes']],0))); grava('m_agua',g2((np.where(seco>0,dl+ilha,3)+(1-seco)*6+3)/6))
    n=1024
    for nome,t_,forca in (('g_grama','sparse_grass',1.),('g_terra','brown_mud_leaves_01',1.),('g_pedra','rocky_terrain_02',1.),('g_areia','coral_gravel',1.)):
        d=PH+t_+'/'; q=[q for q in os.listdir(d) if '_diff' in q][0]; L=cv2.resize(cv2.imread(d+q),(n,n),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)/255; L=L/(cv2.GaussianBlur(np.tile(L,(3,3)),(0,0),90)[n:2*n,n:2*n]+1e-3); L=(L-L.mean())/L.std(); grava(nome,.5+.17*L)
    print('solo',W,H); sys.exit()
w2=(W//2,H//2); grava('chao_cor',cor); grava('chao_normal',cv2.resize(normal(alt,1.0),w2,interpolation=cv2.INTER_AREA)); grava('chao_orm',cv2.resize(np.dstack([met,asp,np.ones_like(met)]),w2,interpolation=cv2.INTER_AREA)); hal=cv2.GaussianBlur(luz,(0,0),E*.3)*.5; grava('chao_luz',cv2.resize(np.clip(luz+hal,0,1),w2,interpolation=cv2.INTER_AREA)); np.savez_compressed(G+'lago.npz',dl=cv2.resize(dl+9*(1-suave(4,5.4,np.min([np.hypot(X-c['x'],Z-c['z']) for c in M['chefes']],0))),(528,416),interpolation=cv2.INTER_AREA))
# pedra dos muros (4 m, repete)
i=cv2.resize(cv2.imread(PH+'rocky_terrain_02/'+[q for q in os.listdir(PH+'rocky_terrain_02') if '_diff' in q][0]),(1024,1024)).astype(np.float32)/255; L=i.mean(2,keepdims=True); L=L/L.mean(); grava('pedra_cor',np.clip(np.array((.44,.43,.42),np.float32)*(L*.8+.2),0,1)); grava('pedra_normal',cv2.resize(cv2.imread(PH+'rocky_terrain_02/'+[q for q in os.listdir(PH+'rocky_terrain_02') if '_nor_gl' in q][0]),(1024,1024)).astype(np.float32)/255); grava('pedra_orm',np.dstack([np.zeros((64,64)),np.full((64,64),.86),np.ones((64,64))]))
# ------------------------------------------------ chapa das peças (4 m, repete)
n=1024; y,x=np.mgrid[0:n,0:n].astype(np.float32)/n; h=np.full((n,n),.7,np.float32); c=np.full((n,n),.52,np.float32); r=np.random.default_rng(3)
def ret(x0,y0,x1,y1,dv):
    d=np.minimum(np.minimum(x-x0,x1-x),np.minimum(y-y0,y1-y)); k=suave(.0015,.006,d); m=d>-.001; h[m]=(.25+.5*k)[m]; c[m]=((.52+dv)*(.35+.65*k))[m]
    for px_,py_ in ((x0,y0),(x1,y0),(x0,y1),(x1,y1)): e=np.hypot(x-px_-(.014 if px_==x0 else -.014),y-py_-(.014 if py_==y0 else -.014)); q=e<.0042; h[q]=.95; c[q]=.68
def parte(x0,y0,x1,y1,k):
    if k==0 or (k<3 and r.random()<.25): ret(x0,y0,x1,y1,r.uniform(-.07,.07)); return
    t=r.choice([.33,.5,.67])
    if x1-x0>y1-y0: parte(x0,y0,x0+(x1-x0)*t,y1,k-1); parte(x0+(x1-x0)*t,y0,x1,y1,k-1)
    else: parte(x0,y0,x1,y0+(y1-y0)*t,k-1); parte(x0,y0+(y1-y0)*t,x1,y1,k-1)
parte(0,0,1,1,5); z=cv2.GaussianBlur(np.tile(r.random((n,n)).astype(np.float32),(3,3)),(0,0),sigmaX=14,sigmaY=.7)[n:2*n,n:2*n]; z=(z-z.mean())/z.std(); s=cv2.GaussianBlur(np.tile(r.random((n,n)).astype(np.float32),(3,3)),(0,0),26)[n:2*n,n:2*n]; s=(s-s.min())/(s.max()-s.min()); c=np.clip(c*(1+.03*z)*(1-.25*suave(.55,.9,s)),0,1); grava('metal_cor',np.dstack([c*1.06,c*1.0,c*.95])); grava('metal_normal',normal(h,2.2)); grava('metal_orm',np.dstack([np.full_like(c,.88),np.clip(.36+.05*z+.25*suave(.5,.9,s),0,1),np.ones_like(c)])); print('chão',W,H)
