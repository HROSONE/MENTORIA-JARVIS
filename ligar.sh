#!/bin/bash
# Máquina ajudante do render "Arroz soltinho". uso: SENHA=... bash ligar.sh ramo_de_saida "b53 b55 ..."
set -u; RAMO=$1; LISTA=$2; S=/tmp/claude-0/s/667494073717/scratchpad; A=$S/arroz; AQUI=$(cd $(dirname $0); pwd); P=/home/user/MENTORIA-JARVIS; mkdir -p $A/seg $S/bl $S/envio; echo $$ > $S/ligar.pid
diz() { echo "$(date +%T) $*" | tee -a $S/ajudante.log; }
[ -d $P/videos/arroz_soltinho ] || { diz "ERRO: o repositório precisa estar em $P"; exit 1; }
grep -q avx512_vnni /proc/cpuinfo || { diz "ERRO: processador sem avx512_vnni"; exit 1; }
diz "instalando"
( [ -x $S/bl/blender-4.2.3-linux-x64/blender ] || curl -sL --retry 4 https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz | tar -xJ -C $S/bl ) & B=$!
( [ -x $S/cvenv/bin/python ] || { python3 -m venv $S/cvenv && $S/cvenv/bin/pip install -q numpy==2.5.3 scipy==1.18.1 opencv-python-headless numba pillow || $S/cvenv/bin/pip install -q numpy scipy opencv-python-headless numba pillow; }; python3 -c "import numpy, PIL" 2>/dev/null || pip install -q --break-system-packages numpy pillow; which ffmpeg >/dev/null || (apt-get update -qq; apt-get install -y -qq ffmpeg) ) > $S/pip.log 2>&1 & C=$!
[ -s $A/fila4.sh ] || cat $AQUI/pacote.* | openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass env:SENHA | tar -xzf - -C / || { diz "ERRO: pacote não abriu (senha?)"; exit 1; }
wait $B $C; ldd $S/bl/blender-4.2.3-linux-x64/blender | grep -q "not found" && { diz "bibliotecas do Blender"; (apt-get update -qq; apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libsm6 libice6 libxkbcommon0) >> $S/pip.log 2>&1; }
ldd $S/bl/blender-4.2.3-linux-x64/blender $S/inst/lin/bin/r2_avx512 | grep "not found" && { diz "ERRO: biblioteca faltando"; exit 1; }
$S/cvenv/bin/python -c "import cv2, scipy, numpy" || { diz "ERRO: python"; exit 1; }
echo $LISTA > $A/lista.txt; diz "renderizando: $LISTA"
cd $S/envio; [ -d .git ] || { git init -q -b $RAMO; git remote add origin "$(git -C $P remote get-url origin)"; cp $AQUI/vercel.json .; git add vercel.json; git commit -q -m "cenas trancadas (temporário)"; }
( while :; do for m in $A/seg/*.mp4; do [ -e "$m" ] || continue; case $m in *.tmp.mp4) continue;; esac; c=$(basename $m .mp4); [ -e $S/envio/$c.bin ] && continue
   openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -pass env:SENHA -in $m -out $S/envio/$c.bin && git add $c.bin && git commit -q -m "$c"; for k in 1 2 3 4; do git push -q origin HEAD:refs/heads/$RAMO >> $S/push.log 2>&1 && { diz "ENVIADA $c"; break; }; sleep $((k*4)); done; done; sleep 10; done ) & E=$!
for v in 1 2 3; do PD=60 bash $A/fila4.sh; F=0; for c in $LISTA; do [ -e $A/seg/$c.mp4 ] || F=1; done; [ $F = 0 ] && break; diz "nova tentativa $v"; done
sleep 60; for c in $LISTA; do [ -e $S/envio/$c.bin ] || diz "FALTOU $c"; done; git push -q origin HEAD:refs/heads/$RAMO; kill $E; diz "TERMINEI"
