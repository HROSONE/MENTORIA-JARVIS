"""Céus fotografados da cidade (Poly Haven, CC0). uso: python gerar_ceus.py PASTA   (PASTA tem dia.hdr, chuva.hdr e noite.hdr de 2k)
dia = kloofendal_48d_partly_cloudy_puresky, chuva = overcast_soil_puresky, noite = kloppenheim_02_puresky; o fim de tarde usa o céu da esquina (belfast_sunset_puresky)
cada pixel guarda e = raiz(c / (1 + c)), que cabe em 8 bits e ainda tem o brilho do sol"""
import sys,cv2,numpy as np,os
P=sys.argv[1]; D=os.path.dirname(os.path.abspath(__file__))
for n,alvo in (('dia',.62),('chuva',.42),('noite',.055)):
    c=cv2.imread(f'{P}/{n}.hdr',-1).astype(np.float32); h,w=c.shape[:2]; top=c[:h//2]; pt=np.unravel_index(cv2.GaussianBlur(top.max(2),(0,0),9).argmax(),top.shape[:2]); c=c[:round(h*.51953)]; md=np.median(c[:h//2]); c*=alvo/md
    if n=='noite':                                                                  # tira as estrelas da foto (viravam bolas); o jogo desenha estrelas finas por cima
        f=cv2.erode(c,np.ones((13,13))); f=cv2.GaussianBlur(cv2.dilate(f,np.ones((13,13))),(0,0),9); y=np.arange(c.shape[0])[:,None,None]/h; k=np.clip((.47-y)/.05,0,1); c=c*(1-k)+f*k
        g=c.mean(2,keepdims=True); c=g+(c-g)*1.1
    print(n,'sol u',round(pt[1]/w,4),'altura',round((h/2-pt[0])/h*180,1),'mediana',md,'horizonte (RGB)',[round(float(v),3) for v in np.median(c[int(h*.485):int(h*.497)],axis=(0,1))[::-1]],'zenite',[round(float(v),3) for v in c[:int(h*.15)].mean((0,1))[::-1]])
    e=np.sqrt(np.clip(c,0,40)/(1+np.clip(c,0,40))); e+=(np.random.default_rng(1).random(e.shape)-.5)/255; cv2.imwrite(f'{D}/ceu_{n}.webp',(np.clip(e,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,94])
