#!/bin/bash
# gera os cinco GLB. Uso: BLENDER=/caminho/blender ./gerar.sh [carro...]
cd "$(dirname "$0")"; B=${BLENDER:-blender}; L=${@:-esportivo formula formula_pista suv jipe}
for c in $L; do "$B" -b -t 1 -P $c.py -- $c.glb > /tmp/carro_$c.log 2>&1 & done; wait; ls -la *.glb
