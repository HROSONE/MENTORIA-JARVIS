import sys, time; t=time.time(); from pele_tex import *
f=dict(terra=tex_terra,casco=tex_casco,dedo=dedo,palma=palma,ceu=ceu_jardim)[sys.argv[1]]; guardado(sys.argv[1],f); print(sys.argv[1], round(time.time()-t,1))
