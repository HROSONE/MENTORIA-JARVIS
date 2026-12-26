"""Leva as pinturas de gerado/ para o jogo em webp (tex/). uso: python3 texturas_jogo.py  (o chão sai em 2048 e numa versão de 1024 para celular fraco)"""
import os
from PIL import Image
A=os.path.dirname(os.path.abspath(__file__))+'/'; os.makedirs(A+'tex',exist_ok=True); t=0
for n,lados,q in (('chao_cor',(2048,1024),84),('chao_luz',(1024,),80),('chao_normal',(1024,),82),('chao_orm',(1024,),76),('metal_cor',(512,),84),('metal_normal',(512,),82),('metal_orm',(512,),76),('pedra_cor',(512,),84),('pedra_normal',(512,),82)):
    for k,l in enumerate(lados):
        i=Image.open(A+f'gerado/{n}.png').convert('RGB'); i.thumbnail((l,l),Image.LANCZOS); f=A+f'tex/{n}{"_leve" if k else ""}.webp'; i.save(f,quality=q,method=6); t+=os.path.getsize(f); print(n,i.size,os.path.getsize(f)//1024,'KB')
print('total',t//1024,'KB')
