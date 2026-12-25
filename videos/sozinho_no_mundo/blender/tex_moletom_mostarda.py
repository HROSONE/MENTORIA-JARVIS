from PIL import Image, ImageFilter
import numpy as np
i=Image.open('tex/moletom.png').convert('RGB'); a=np.asarray(i).astype(float)/255; mx,mn=a.max(2),a.min(2); sat=(mx-mn)/(mx+1e-6); print(i.size,[np.percentile(a[...,k],(5,50,95)).round(2) for k in range(3)],(sat<.35).mean())
base=np.median(a.reshape(-1,3),0); l=a.mean(2)/base.mean(); m=Image.fromarray(((sat<.45)*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)); m=np.asarray(m)>0; l[m]=1+np.random.default_rng(1).normal(0,.03,m.sum())
def faz(cor,n): Image.fromarray((np.clip(l[...,None]*np.array(cor)/255,0,1)*255).astype('uint8')).save(n)
faz((206,142,38),'tex/moletom_mostarda.png'); Image.open('tex/moletom_mostarda.png').resize((500,500)).save('/tmp/claude-0/s/667494073717/scratchpad/z.jpg')
