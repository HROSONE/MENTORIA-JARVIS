"""Folha com 4 tufos (2 x 2) para as copas da cidade, desenhados folha por folha. uso: python gerar_folhas.py [previa.jpg]
Cada raminho tem um galho fino e 7 a 11 folhas com nervura; os de trás são escuros e os da frente claros. A cor é neutra (média 0,42 em luz): o jogo pinta de verde, amarelo ou rosa."""
import sys,cv2,numpy as np,os
D=os.path.dirname(os.path.abspath(__file__)); T=512; K=3; N=T*K; g=np.random.default_rng(12)
def folha(c,a,p,an,L,W,luz):
    t=np.linspace(0,1,9); w=W*np.sin(np.pi*t**.75)**.9; e=np.array([np.cos(an),np.sin(an)]); n=np.array([-e[1],e[0]]); cur=(t**2)[:,None]*n*L*g.uniform(-.18,.18); m=p+t[:,None]*L*e+cur
    for s,k in ((1,1.0),(-1,.78)):
        q=np.vstack([m,(m+s*w[:,None]*n)[::-1]]); cv2.fillPoly(c,[np.round(q*16).astype(np.int32)],float(luz*k),cv2.LINE_AA,4); cv2.fillPoly(a,[np.round(q*16).astype(np.int32)],1.0,cv2.LINE_AA,4)
    cv2.polylines(c,[np.round(m*16).astype(np.int32)],False,float(luz*1.25),max(1,K//2),cv2.LINE_AA,4)
def tufo(n,L,W,flor=False):
    c=np.zeros((N,N),np.float32); a=np.zeros((N,N),np.float32); f=[(g.uniform(.03,.10),k,g.uniform(0,6.28)) for k in range(2,8)]
    for i in range(n):
        z=i/n; an=g.uniform(0,6.28); R=(.66+sum(x*np.cos(k*an+o) for x,k,o in f))*N/2; r=R*np.sqrt(g.uniform(0,1)) if g.random()>.35*(1-z) else R*g.uniform(.8,1); d=an+g.normal(0,.7); luz=(.16+.62*z**1.2)*g.uniform(.75,1.25)*(1.12-.30*(.5+np.sin(an)*r/N)); q=int(g.integers(6,10)); tam=K*L*q*.42; p=np.array([N/2+np.cos(an)*r,N/2+np.sin(an)*r])-np.array([np.cos(d),np.sin(d)])*tam*.6
        e=np.array([np.cos(d),np.sin(d)]); cv2.line(c,tuple(int(v) for v in p*16),tuple(int(v) for v in (p+e*tam)*16),float(luz*.55),K,cv2.LINE_AA,4); cv2.line(a,tuple(int(v) for v in p*16),tuple(int(v) for v in (p+e*tam)*16),1.0,K,cv2.LINE_AA,4)
        for j in range(q): lado=1 if j%2 else -1; folha(c,a,p+e*tam*(j+.6)/q,d+lado*g.uniform(.5,1.05) if j<q-1 else d,K*L*g.uniform(.8,1.15),K*W*g.uniform(.85,1.15),luz*g.uniform(.72,1.28))
    c=cv2.resize(c,(T,T),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(T,T),interpolation=cv2.INTER_AREA); c=c/np.maximum(a,.05); return c,a
F=[]
for n,L,W in ((150,30,6.4),(120,36,7.4),(210,24,4.4),(180,26,6.0)):
    c,a=tufo(n,L,W); m=a>.5; c=c/c[m].mean()*.42; c=np.where(a>.04,c,.22); cor=np.dstack([c*.90,c,c*.95]); print('cheio',round(float(m.mean()),2)); F.append(np.dstack([(np.clip(cor,0,1)**(1/2.2)*255),np.clip(a,0,1)*255]).astype(np.uint8))
o=np.vstack([np.hstack(F[:2]),np.hstack(F[2:])]); cv2.imwrite(f'{D}/ramos.webp',o,[cv2.IMWRITE_WEBP_QUALITY,80])
if len(sys.argv)>1: cv2.imwrite(sys.argv[1],(((o[...,:3]/255.)**2.2*np.array([.16,.55,.28])*(o[...,3:]/255.)+np.array([.7,.35,.12])*(1-o[...,3:]/255.)).clip(0,1)**(1/2.2)*255).astype(np.uint8))
