"""Nuvens de fogo e fumaça: 16 tufos (4x4) calculados de verdade, com a luz atravessando um volume de ruído.
R = luz de cima (volume), G = luz de lado, B = calor das fendas, A = densidade. Uso: puffs.py saida.webp"""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, sys
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from PIL import Image
N=72; R=256; at=np.zeros((R*4,R*4,4),np.float32); g=np.linspace(-1,1,N); X,Y,Z=np.meshgrid(g.astype(np.float32),g.astype(np.float32),g.astype(np.float32),indexing='ij')   # x, y (cima), z (para a câmera)
def ruido(rng,b,oit=5,bil=True):
    y=np.zeros((N,N,N),np.float32); a=1.; t=0
    for o in range(oit):
        c=b*2**o
        if c>N//2: break
        v=zoom(rng.random((c+3,)*3).astype(np.float32),N/c,order=1 if c>20 else 3)[:N,:N,:N]; v=abs(v*2-1) if bil else v
        y+=a*v; t+=a; a*=.55
    return y/t
def tufo(k):
    rng=np.random.default_rng(40+k); n=ruido(rng,4); w=ruido(rng,3,3,False)-.5
    r=np.sqrt((X*1.02)**2+Y**2+Z**2)+w*.42; d=np.clip((.80-r)*3.2-(1-n)*1.0+.62*(n-.45),0,1)*(np.sqrt(X**2+Y**2+Z**2)<.97); d=gaussian_filter(d,.5).astype(np.float32)
    s=22/N; cima=np.exp(-s*np.cumsum(d[:,::-1,:],1)[:,::-1,:]*1.25); lado=np.exp(-s*np.cumsum(d,0)*1.25)              # luz vinda de cima e da esquerda
    calor=np.clip(1.25-r*1.1,0,1)*np.clip((.62-n)*3.0,0,1)                                                              # as fendas mostram o miolo
    T=np.ones((N,N),np.float32); L=np.zeros((N,N,3),np.float32)
    for z in range(N-1,-1,-1):
        a=1-np.exp(-d[:,:,z]*s*7); L[:,:,0]+=T*a*cima[:,:,z]; L[:,:,1]+=T*a*lado[:,:,z]; L[:,:,2]+=T*a*calor[:,:,z]; T*=1-a
    A=1-T; L/=np.maximum(A,1e-3)[...,None]; im=np.dstack([L,A])[:,::-1].transpose(1,0,2); im=np.dstack([zoom(im[...,c],R/N,order=1) for c in range(4)])
    return np.clip(im,0,1)
if __name__=='__main__':
    from multiprocessing import Pool
    for k,im in enumerate(Pool(3).map(tufo,range(16),1)): y,x=divmod(k,4); at[y*R:y*R+R,x*R:x*R+R]=im
    for c in range(3):
        v=at[...,c][at[...,3]>.2]; lo,hi=np.percentile(v,[2,99]); at[...,c]=np.clip((at[...,c]-lo)/(hi-lo),0,1)
    o=(at*255).astype(np.uint8); Image.fromarray(o[...,:3]).save(sys.argv[1].replace('.webp','_cor.webp'),quality=88); Image.fromarray(o[...,3]).save(sys.argv[1].replace('.webp','_alfa.webp'),quality=88)
    fogo=np.array([1,.42,.08])*at[...,2:3]*2.2+np.array([.30,.32,.36])*(at[...,:1]*.9+.12); Image.fromarray((np.clip(fogo*at[...,3:]+(1-at[...,3:])*np.array([.35,.42,.52]),0,1)**.8*255).astype(np.uint8)).save(sys.argv[1].replace('.webp','_ver.jpg'),quality=92)
