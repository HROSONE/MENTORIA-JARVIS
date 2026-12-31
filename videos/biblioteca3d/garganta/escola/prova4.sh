# prova.sh nome memoria 'opções' ... ; pausa a gravação enquanto corrige
P=$(pgrep -f "motor-de-voz|casa/py" | tr '\n' ' '); kill -STOP $P 2>/dev/null; trap 'kill -CONT $P 2>/dev/null' EXIT
while [ $# -gt 0 ]; do python3 - "$3" <<'PY'
import json,sys
T=json.load(open('teste2.json'));json.dump([[a,b,json.loads(sys.argv[1])] for a,b in T],open('tt.json','w'))
PY
env ${4:-A=1} node diz.mjs $2 tt.json v/$1_ >/dev/null; L="$L $1"; shift 4; done
i=0; for l in $L; do (timeout 48 ../voz/ou/bin/python nota2.py v/${l}_ > v/$l.txt 2>&1) & i=$((i+1)); done; wait
for l in $L; do tail -1 v/$l.txt; done
