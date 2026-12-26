#!/bin/bash
# gera um personagem a partir da ficha: MH=<pasta com mpfbx e mhdata> BL=<blender> bash gerar.sh nome [nome...]   (em paralelo)
cd "$(dirname "$0")"; for n in "$@"; do ( T="$MH/tex_$n"; python3 texturas.py fichas/$n.json --dados "$MH/mpfbx/data" --assets "$MH/mhdata" --saida "$T" && "$BL" -b --python criar.py -- --ficha fichas/$n.json --dados "$MH/mpfbx/data" --assets "$MH/mhdata" --texturas "$T" --saida "$PWD/$n.glb" ) 2>&1 | grep -E "PRONTO|Error|error|Traceback|File " & done; wait
