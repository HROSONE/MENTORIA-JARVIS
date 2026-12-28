#!/bin/bash
# junta o pacote num zip só: empacota.sh saida.zip
set -e; R=$(cd "$(dirname "$0")" && pwd); Z=$(realpath -m "$1"); T=$(mktemp -d); mkdir $T/RAIO $T/RAIO/bin; cd $R/pacote; cp instalar.sh instalar.ps1 instalar.bat LEIA.md raio.py cena_teste.py $T/RAIO/; cp bin/raio-avx2 bin/raio-avx512 bin/raio-avx2.exe $T/RAIO/bin/; chmod +x $T/RAIO/instalar.sh $T/RAIO/bin/raio-*; rm -f "$Z"
python3 - "$T" "$Z" <<'P'
import sys, os, zipfile
with zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z: [z.write(os.path.join(d, f), os.path.relpath(os.path.join(d, f), sys.argv[1])) for d, _, F in os.walk(sys.argv[1]) for f in sorted(F)]
P
rm -r $T; ls -la "$Z"
