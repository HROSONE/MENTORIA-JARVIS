import sys,glob
from PIL import Image, ImageDraw
d,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 4
fs=sorted(glob.glob(d+'/s*.png')); w,h=480,270
rows=(len(fs)+cols-1)//cols
im=Image.new('RGB',(cols*w,rows*(h+18)),'#222')
dr=ImageDraw.Draw(im)
for i,f in enumerate(fs):
    x=(i%cols)*w; y=(i//cols)*(h+18)
    im.paste(Image.open(f).convert('RGB').resize((w,h)),(x,y+18)); dr.text((x+4,y+3),f.split('/s')[-1][:-4].replace('_','.'),fill='white')
im.save(out)
