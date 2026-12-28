# render final com retomada: fila.sh cena:q0:q1 ...   (exporta a próxima enquanto desenha a atual)
export BRILHO_CABELO=${BRILHO_CABELO:-.45}; S=/tmp/claude-0/s/667494073717/scratchpad; P=/home/user/MENTORIA-JARVIS/videos/sete_dias_sem_dormir; export CENAS=/home/user/MENTORIA-JARVIS/videos/raio_cabeca/blender CACHE=$S/raiocab/cache; cd $P; L=${L:-1080}; A=${A:-1920}; O=${O:-$S/raiocab/F}
exporta(){ IFS=: read c a b <<< "$1"; d=$S/raiocab/x_$c; mkdir -p $d; [ -e $d/ok ] && return; nice -n 5 $S/bl/blender-4.2.3-linux-x64/blender -b --python blender/leva.py -- $c $d $a $b > $d/log.txt 2>&1 && python3 ../biblioteca3d/raio/prepara.py $d >> $d/log.txt 2>&1 && touch $d/ok; }
T=("$@"); for ((i=0;i<${#T[@]};i++)); do IFS=: read c a b <<< "${T[i]}"; exporta ${T[i]}; [ -n "${T[i+1]}" ] && exporta ${T[i+1]} & 
d=$S/raiocab/x_$c; mkdir -p $O/$c; case $c in s13) C=.115,.108,.102;; *) C=.022,.0125,.008;; esac; t=$(date +%s)
CABELO=$C MEMO=1 MF=${MF:-3} $S/inst/lin/bin/raio12 $d $O/$c $a $b $L $A 1 > $O/$c.log 2>&1; echo "$(date +%T) $c $(ls $O/$c | grep -c jpg) quadros em $(( $(date +%s)-t )) s"; wait; [ $(ls $O/$c | grep -c jpg) -ge $((b-a+1)) ] && find $d -type f -delete; done; echo FIM
