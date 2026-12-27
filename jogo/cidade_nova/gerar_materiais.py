"""Materiais de foto da cidade (Poly Haven, CC0). uso: python gerar_materiais.py PASTA_COM_OS_JPG
camadas: 0 tijolo, 1 reboco, 2 concreto, 3 pedra, 4 asfalto, 5 calçada, 6 grama, 7 telha.  cor: média 0,30 em luz (multiplica a tinta do jogo);  relevo: R,G = normal, B = aspereza"""
import sys,cv2,numpy as np,os
P=sys.argv[1]; D=os.path.dirname(os.path.abspath(__file__)); N=['brick_wall_006','beige_wall_001','concrete_wall_008','stone_block_wall','asphalt_02','concrete_floor_worn_001','leafy_grass','clay_roof_tiles_02']; T=1024; C=[]; R=[]
for n in N:
    l=(cv2.resize(cv2.imread(f'{P}/{n}_d.jpg'),(T,T),interpolation=cv2.INTER_AREA).astype(np.float32)/255)**2.2; m=l.mean((0,1))
    if n=='leafy_grass': g=l.mean(2,keepdims=True); l=g*.8+l*.2; m=l.mean((0,1))                       # a cor vem do jogo; a foto dá só as folhas
    l=l*(.30/m) if n!='brick_wall_006' else l*(.30/m.mean()); f=cv2.GaussianBlur(l,(0,0),T/7,borderType=cv2.BORDER_REFLECT); l=l/(f/f.mean((0,1)))**.7
    C.append((np.clip(l,0,1)**(1/2.2)*255).astype(np.uint8)); no=cv2.resize(cv2.imread(f'{P}/{n}_n.jpg'),(T,T),interpolation=cv2.INTER_AREA); r=cv2.resize(cv2.imread(f'{P}/{n}_r.jpg',0),(T,T),interpolation=cv2.INTER_AREA); R.append(np.dstack([r,no[:,:,1],no[:,:,2]]))
for q,(L,a,b) in {'':(T,78,82),'_512':(512,80,84)}.items():
    j=lambda X:np.vstack([cv2.resize(x,(L,L),interpolation=cv2.INTER_AREA) for x in X]); cv2.imwrite(f'{D}/mat_cor{q}.webp',j(C),[cv2.IMWRITE_WEBP_QUALITY,a]); cv2.imwrite(f'{D}/mat_relevo{q}.webp',j(R),[cv2.IMWRITE_WEBP_QUALITY,b])
