"""junta as 12 salas numa folha 4x3. uso: python juntar_salas.py PASTA_DAS_SALAS"""
import sys,os
from PIL import Image
o=Image.new('RGB',(2048,1536))
for k in range(12): o.paste(Image.open(f'{sys.argv[1]}/sala{k:02d}.png').convert('RGB').resize((512,512)),(512*(k%4),512*(k//4)))
o.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'salas.webp'),quality=86,method=6)
