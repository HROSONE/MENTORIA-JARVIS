# folha de quadros: PAGINA=... bash ver.sh <pasta> <nome> <t1> <t2> ...
cd "$(dirname "$0")"; S="$1"; N="$2"; shift 2
W=960 H=540 node quadros.js "$S/$N" "$@" 2>&1 | grep -i "erro\|warn\|falta" | grep -v "Specular\|sheen" | head -6
python3 - "$S/$N" "$@" <<'P'
import sys
from PIL import Image, ImageDraw
b,ts=sys.argv[1],sys.argv[2:]; n=len(ts); C=3; o=Image.new('RGB',(640*C,360*((n+C-1)//C)))
for k,t in enumerate(ts):
    im=Image.open(f'{b}_{t}.png').convert('RGB').resize((640,360)); ImageDraw.Draw(im).text((6,4),t,fill=(255,0,0)); o.paste(im,(640*(k%C),360*(k//C)))
o.save(b+'.jpg',quality=88)
P
