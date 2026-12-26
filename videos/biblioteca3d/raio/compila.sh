#!/bin/bash
# compila o motor (precisa de g++ e do Blender, de onde vêm as bibliotecas OIDN e TBB; o Embree vem do pacote embreex do pip): compila.sh pasta_de_trabalho pasta_do_blender
set -e; AQ=$(cd "$(dirname "$0")" && pwd); T=$1; BL=$2; mkdir -p $T/inc/OpenImageDenoise; cp $T/inc/oidn.h $T/inc/OpenImageDenoise/ 2>/dev/null || true
sed -e 's/@OIDN_VERSION_MAJOR@/2/g; s/@OIDN_VERSION_MINOR@/3/g; s/@OIDN_VERSION_PATCH@/0/g; s/@OIDN_VERSION_NUMBER@/20300/; s/@OIDN_VERSION_NOTE@//; s/#cmakedefine.*//' $T/inc/config.h.in > $T/inc/OpenImageDenoise/config.h
EM=$T/emb/x/embreex.libs; g++ -O3 -march=native -ffast-math -fno-finite-math-only -std=c++17 -I$T/inc $AQ/raio.cpp -o $T/${3:-raio} -L$EM -lembree4 -L$BL/lib -lOpenImageDenoise -Wl,-rpath,$EM -Wl,-rpath,$BL/lib -Wl,--allow-shlib-undefined -pthread -lmvec; cp $AQ/agx.lut $T/; python3 $AQ/pesos.py $BL/lib/libOpenImageDenoise_core.so.2.3.0 $T; echo COMPILOU
