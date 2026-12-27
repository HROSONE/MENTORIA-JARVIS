"""Texturas de foto da esquina (Poly Haven, CC0). uso: python gerar_texturas.py PASTA_COM_OS_JPG_E_O_CEU
camadas: 0 tijolo, 1 reboco, 2 concreto, 3 pedra, 4 asfalto, 5 calçada.  cor: 4 empilhadas em cinza-cor normalizadas;  relevo: R,G = normal, B = aspereza"""
import sys,cv2,numpy as np,os
P=sys.argv[1]; D=os.path.dirname(os.path.abspath(__file__)); N=['brick_wall_006','beige_wall_001','concrete_wall_008','stone_block_wall','asphalt_02','concrete_floor_worn_001']; T=1024
C=[];R=[]
for n in N:
    d=cv2.resize(cv2.imread(f'{P}/{n}_d.jpg'),(T,T),interpolation=cv2.INTER_AREA).astype(np.float32)/255; l=(d**2.2)
    # cada camada fica com a média 0,30 (em luz) para multiplicar a tinta da fachada sem escurecer; o tijolo guarda a cor dele
    m=l.mean((0,1)); l=l*(.30/m) if n!='brick_wall_006' else l*(.30/m.mean()); f=cv2.GaussianBlur(l,(0,0),T/7,borderType=cv2.BORDER_REFLECT); l=l/(f/f.mean((0,1)))**.7
    C.append((np.clip(l,0,1)**(1/2.2)*255).astype(np.uint8)); no=cv2.resize(cv2.imread(f'{P}/{n}_n.jpg'),(T,T),interpolation=cv2.INTER_AREA); r=cv2.resize(cv2.imread(f'{P}/{n}_r.jpg',0),(T,T),interpolation=cv2.INTER_AREA)
    R.append(np.dstack([r,no[:,:,1],no[:,:,2]]))                                # BGR no arquivo = RGB (nx, ny, aspereza)
cv2.imwrite(f'{D}/materiais_cor.webp',np.vstack(C),[cv2.IMWRITE_WEBP_QUALITY,80]); cv2.imwrite(f'{D}/materiais_relevo.webp',np.vstack(R),[cv2.IMWRITE_WEBP_QUALITY,84])
c=cv2.imread(f'{P}/ceu.hdr',-1).astype(np.float32); h=c.shape[0]; c=c[:h//2+int(h*.02)]; md=np.median(c); c*=.42/md; sol=np.unravel_index(cv2.GaussianBlur(c.max(2),(0,0),9).argmax(),c.shape[:2]); print('sol em u=',sol[1]/c.shape[1],'altura(graus)',(h/2-sol[0])/h*180,'max',c.max(),c.shape)
e=np.sqrt(np.clip(c,0,40)/(1+np.clip(c,0,40))); e+= (np.random.default_rng(1).random(e.shape)-.5)/255; cv2.imwrite(f'{D}/ceu.webp',(np.clip(e,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,96]); print(c.shape[0]/h)
