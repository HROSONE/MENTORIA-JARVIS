# render final com retomada: fila.sh c1 c2 ...   (monta a cena seguinte no Blender enquanto o RAIO desenha a atual; quadros em $ESTOMAGO/F/<cena>)
export BRILHO_CABELO=${BRILHO_CABELO:-.45}; V=$(cd "$(dirname "$0")/.." && pwd); export ESTOMAGO=${ESTOMAGO:-/tmp/claude-0/s/667494073717/scratchpad/estomago}; BL=${BL:-/tmp/claude-0/s/667494073717/scratchpad/bl/blender-4.2.3-linux-x64/blender}; RAIO=${RAIO:-/tmp/claude-0/s/667494073717/scratchpad/inst/lin/bin/pc_avx512}
export CENAS=$V/estomago_aberto/blender CACHE=$ESTOMAGO/cache; cd $V/sete_dias_sem_dormir; L=${L:-1080}; A=${A:-1920}; O=${O:-$ESTOMAGO/F};
n(){ python3 -c "import json; print(json.load(open('$V/estomago_aberto/linha.json'))['cenas'].get('$1', json.load(open('$V/estomago_aberto/linha.json'))['cenas'].get('$1'[:3]))['n'] - 1)"; }
exporta(){ c=$1; d=$ESTOMAGO/x_$c; mkdir -p $d; [ -e $d/ok ] && return; nice -n 5 $BL -b --python blender/leva.py -- $c $d 0 $(n $c) > $d/log.txt 2>&1 && python3 ../biblioteca3d/raio/prepara.py $d >> $d/log.txt 2>&1 && touch $d/ok; }
python3 -c "import glob,os; from PIL import Image; [Image.open(f).save(f[:-4]+'png') for f in glob.glob('$V/estomago_aberto/blender/tex/*.webp') if not os.path.exists(f[:-4]+'png')]"
T=("$@"); for ((i=0;i<${#T[@]};i++)); do c=${T[i]}; exporta $c; [ -n "${T[i+1]}" ] && exporta ${T[i+1]} &
d=$ESTOMAGO/x_$c; mkdir -p $O/$c; C=.012,.010,.009; case $c in e2|e9|e11|e13|e19) C=.060,.027,.012;; e17b) C=.60,.58,.55;; esac; t=$(date +%s); N=$(n $c)
CABELO=$C MEMO=1 MF=${MF:-3} $RAIO $d $O/$c 0 $N $L $A 1 > $O/$c.log 2>&1; echo "$(date +%T) $c $(ls $O/$c | grep -c jpg) de $((N+1)) quadros em $(( $(date +%s)-t )) s"; wait; [ $(ls $O/$c | grep -c jpg) -ge $((N+1)) ] && find $d -type f -delete; done; echo FIM
