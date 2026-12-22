# folha rápida em 3 processos paralelos: bash folha.sh <saida.jpg> <params da página> <t1> ... <t9>
cd "$(dirname "$0")"; O="$1"; P="$2"; shift 2; D=$(dirname "$O"); T=("$@"); N=${#T[@]}; K=$(( (N+2)/3 ))
for i in 0 1 2; do L=("${T[@]:$((i*K)):$K}"); [ ${#L[@]} -gt 0 ] && (PAGINA="$P" timeout 100 bash ver.sh "$D" "_f$i" "${L[@]}") & done; wait
python3 - "$D" "$O" "$@" <<'P'
import sys,glob,os
from PIL import Image,ImageDraw
d,o,ts=sys.argv[1],sys.argv[2],sys.argv[3:]; n=len(ts); im=Image.new('RGB',(1920,360*((n+2)//3))); K=(n+2)//3
for k,t in enumerate(ts):
    f=f'{d}/_f{k//K}_{t}.png'; q=Image.open(f).convert('RGB').resize((640,360)); ImageDraw.Draw(q).text((6,4),t,fill=(255,0,0)); im.paste(q,(640*(k%3),360*(k//3)))
im.save(o,quality=88)
P
