#!/bin/bash
# refaz trechos corrigidos numa ajudante. uso: SENHA=... [PARA=1] bash refaz_aj.sh ramo "b16 0 64;b18 0 211;..."
set -u; RAMO=$1; S=/tmp/claude-0/s/667494073717/scratchpad; A=$S/arroz; AQUI=$(cd $(dirname $0); pwd)
diz() { echo "$(date +%T) $*" | tee -a $S/ajudante.log; }
if [ "${PARA:-0}" = 1 ]; then kill $(cat $S/ligar.pid) 2>/dev/null; pkill -f arroz/fila4.sh; pkill -f "blender/leva.py"; pkill -f r2_avx512; sleep 3
else while kill -0 $(cat $S/ligar.pid) 2>/dev/null; do sleep 5; done; fi
openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass env:SENHA -in $AQUI/correcoes.bin | tar -xzf - -C / || { diz "ERRO: correcoes nao abriu"; exit 1; }
cd $S/envio; IFS=';' read -ra L <<< "$2"
for x in "${L[@]}"; do set -- $x; n=rem_$1_$2_$3; [ -e $S/envio/$n.bin ] && continue; diz "refazendo $x"; for v in 1 2; do bash $A/remenda.sh $1 $2 $3 && break; done
 q=$(ls $A/rem/F_$1/f*.jpg | wc -l); [ $q = $(($3-$2+1)) ] || { diz "FALTOU $x ($q quadros)"; continue; }
 tar -C $A/rem -cf - F_$1 | openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -pass env:SENHA -out $n.bin; find $A/rem -type f -delete
 git add $n.bin; git commit -q -m "$n"; for k in 1 2 3 4; do git push -q origin HEAD:refs/heads/$RAMO >> $S/push.log 2>&1 && { diz "ENVIADO $n"; break; }; sleep $((k*4)); done; done; diz "TERMINEI AS CORRECOES"
