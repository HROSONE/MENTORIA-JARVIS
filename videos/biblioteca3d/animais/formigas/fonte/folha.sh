cd /home/user/w/f
W=${W:-540}; H=${H:-960}
printf '%s\n' "$@" | OMP_NUM_THREADS=2 xargs -P 3 -I{} python3 cenas.py {} $W $H 2>&1 | grep -i "err\|Trace\|PRONTO"
python3 - "$@" <<'P'
from PIL import Image; import sys
n=sys.argv[1:]; o=Image.new('RGB',(540*min(3,len(n)),960*((len(n)+2)//3)))
for i,k in enumerate(n): o.paste(Image.open(f'/home/user/w/pv_{k}.jpg').resize((540,960)),((i%3)*540,(i//3)*960))
o.save('/home/user/w/folha.jpg',quality=90)
P
