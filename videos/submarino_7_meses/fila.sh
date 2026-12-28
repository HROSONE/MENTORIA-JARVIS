#!/bin/bash
# Renderiza os planos de linha.json, 2 ao mesmo tempo, continuando de onde parou: fila.sh pasta [nomes...]
cd "$(dirname "$0")"; P=$1; shift; mkdir -p "$P"
python3 - "$P" "$@" <<'PY' > "$P/lista.txt"
import json,sys,os
P,N=sys.argv[1],sys.argv[2:]; L=[c for c in json.load(open('linha.json'))['cenas'] if not N or c['n'] in N]
for c in sorted(L,key=lambda c:-c['nq']):
    m=f"{P}/{c['n']}.ok"; chave=f"{c['nq']} {c['q']}"
    if not (os.path.exists(m) and open(m).read().strip()==chave): print(c['n'],c['nq'],c['q'])
PY
xargs -P 2 -L 1 bash -c 'P="$0"; node tira.js "$P/$1" 0 $(($2-1)) "$3" > "$P/$1.log" 2>&1 && echo "$2 $3" > "$P/$1.ok"; echo "$(date +%T) $1 $(tail -n 1 "$P/$1.log" | cut -c1-160)"' "$P" < <(sed "s/[&]/\\\\&/g" "$P/lista.txt")
echo FIM
