#!/bin/bash
# Instala o RAIO no Linux (computador, WSL ou nuvem). Uso: bash instalar.sh [--pasta DIR] [--blender /caminho/do/blender] [--desinstalar]
# Não precisa de senha de administrador nem de placa de vídeo. Rodar de novo só completa o que falta.
set -euo pipefail; A=$(cd "$(dirname "$0")" && pwd); P=${RAIO_PASTA:-$HOME/.local/share/raio}; B=${RAIO_BLENDER:-}; TIRA=0
while [ $# -gt 0 ]; do case $1 in --pasta) P=$(realpath -m "$2"); shift 2;; --blender) B=$(realpath "$2"); shift 2;; --desinstalar) TIRA=1; shift;; *) echo "opção desconhecida: $1"; exit 2;; esac; done
CMD=${RAIO_CMD:-$HOME/.local/bin}; diz(){ echo "RAIO | $*"; }; erro(){ echo "RAIO | ERRO: $*" >&2; exit 1; }
if [ $TIRA = 1 ]; then [ -e "$P/.raio" ] || erro "não achei o RAIO em $P"; for x in bin lib blender; do rm -rf "${P:?}/$x"; done; rm -f "$P/raio.py" "$P/cena_teste.py" "$P/.raio" "$CMD/raio"; rmdir "$P" 2>/dev/null || true; diz "desinstalado"; exit 0; fi
[ "$(uname -s)-$(uname -m)" = Linux-x86_64 ] || erro "este instalador é para Linux de 64 bits (Intel ou AMD). No Windows use instalar.bat"
for f in avx2 fma f16c bmi2; do grep -qw $f /proc/cpuinfo || erro "o processador é antigo demais (falta $f; precisa ser de 2013 em diante)"; done
v=$(getconf GNU_LIBC_VERSION 2>/dev/null | awk '{print $2}'); [ -n "$v" ] && [ "$(printf '2.28\n%s' "$v" | sort -V | head -1)" = 2.28 ] || erro "este Linux é antigo demais (glibc ${v:-desconhecida}; precisa da 2.28, de 2018 em diante)"
command -v curl >/dev/null || command -v wget >/dev/null || erro "falta o curl ou o wget"; command -v sha256sum >/dev/null || erro "falta o sha256sum"
mkdir -p "$P/bin" "$P/lib" "$CMD"; T="$P/.baixando"; mkdir -p "$T"; trap 'rm -rf "$T/abre"; rmdir "$T" 2>/dev/null || true' EXIT
pega(){ # endereço arquivo sha256
  [ -s "$T/$2" ] && echo "$3  $T/$2" | sha256sum -c --quiet 2>/dev/null && return; diz "baixando $2"; for k in 1 2 3; do if command -v curl >/dev/null; then curl -fL --retry 3 -sS -o "$T/$2.parte" "$1" && break; else wget -q -O "$T/$2.parte" "$1" && break; fi; [ $k = 3 ] && erro "não consegui baixar $1"; sleep 2; done
  echo "$3  $T/$2.parte" | sha256sum -c --quiet || { rm -f "$T/$2.parte"; erro "o arquivo $2 veio diferente do oficial; tente de novo"; }; mv "$T/$2.parte" "$T/$2"; }
G=https://github.com/RenderKit; L="$P/lib"
if [ ! -s "$L/.ok-4.4.0-2.3.0" ]; then
  [ "$(df -Pm "$P" | awk 'NR==2{print $4}')" -gt 700 ] || erro "faltam 700 MB livres em $P"
  pega $G/embree/releases/download/v4.4.0/embree-4.4.0.x86_64.linux.tar.gz embree.tgz cb3d4402537fc9165c76c3316b8953dcfea523cd1eaf588e2de7639864ee3c57 & a=$!
  pega $G/oidn/releases/download/v2.3.0/oidn-2.3.0.x86_64.linux.tar.gz oidn.tgz 02693c3eb3888eeb0c59c9bb1142b28b899ac8dd02bad4397beaffb5f8bef863 & b=$!; wait $a; wait $b
  mkdir -p "$T/abre/e" "$T/abre/o"; tar xzf "$T/embree.tgz" -C "$T/abre/e"; tar xzf "$T/oidn.tgz" -C "$T/abre/o"; O=$(echo "$T"/abre/o/*/lib)
  cp -L "$T/abre/e/lib/libembree4.so.4" "$L/"; cp -L "$O/libOpenImageDenoise.so.2" "$O/libOpenImageDenoise_core.so.2.3.0" "$O/libOpenImageDenoise_device_cpu.so.2.3.0" "$O/libtbb.so.12" "$L/"
  find "$T/abre" -iname "LICENSE*" | head -4 | while read -r f; do cp "$f" "$L/$(echo "$f" | grep -q /e/ && echo embree || echo oidn)-$(basename "$f")"; done; echo ok > "$L/.ok-4.4.0-2.3.0"; rm -f "$T/embree.tgz" "$T/oidn.tgz"
fi
[ "$A" = "$P" ] || { cp "$A"/bin/raio-avx2 "$A"/bin/raio-avx512 "$P/bin/"; cp "$A/raio.py" "$A/cena_teste.py" "$A/instalar.sh" "$P/"; }; chmod +x "$P"/bin/raio-*
serve(){ local x; x=$("$1" --version 2>/dev/null | sed -n 's/^Blender \([0-9]*\)\.\([0-9]*\).*/\1 \2/p' | head -1); set -- $x; [ $# = 2 ] && { [ "$1" -gt 4 ] || { [ "$1" = 4 ] && [ "$2" -ge 2 ]; }; }; }
if [ -n "$B" ]; then serve "$B" || erro "$B não abriu ou é mais velho que o Blender 4.2"; else for x in "$P/blender/blender" "$(command -v blender || true)" /opt/blender*/blender "$HOME"/blender*/blender /snap/bin/blender; do [ -n "$x" ] && [ -x "$x" ] && serve "$x" && B=$x && break; done; fi
if [ -z "$B" ]; then
  diz "não achei o Blender 4.2 ou mais novo; vou baixar o oficial (320 MB)"; [ "$(df -Pm "$P" | awk 'NR==2{print $4}')" -gt 1900 ] || erro "faltam 1,9 GB livres em $P para o Blender"; command -v xz >/dev/null || erro "falta o programa xz (pacote xz-utils)"
  pega https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz blender.txz 3a64efd1982465395abab4259b4091d5c8c56054c7267e9633e4f702a71ea3f4; mkdir -p "$P/blender"; tar xJf "$T/blender.txz" -C "$P/blender" --strip-components=1; rm -f "$T/blender.txz"; B="$P/blender/blender"
  serve "$B" || erro "o Blender não abriu. Costuma faltar biblioteca do sistema: sudo apt install libx11-6 libxxf86vm1 libxfixes3 libxi6 libxkbcommon0 libsm6 libgl1 libegl1"
fi
cat > "$CMD/raio" <<FIM
#!/bin/bash
# RAIO: raio cena.blend [opções]   (raio --ajuda)
B=\${RAIO_BLENDER:-$(printf %q "$B")}; R=$(printf %q "$P/raio.py"); C=()
if [ \$# -gt 0 ] && [[ \$1 != -* ]]; then [ -f "\$1" ] || { echo "RAIO | ERRO: não achei o arquivo \$1"; exit 2; }; C=("\$(realpath "\$1")"); shift; fi
[ \${#C[@]} = 0 ] && [ \$# = 0 ] && set -- --ajuda
"\$B" -b "\${C[@]}" --python-exit-code 3 --python "\$R" -- "\$@" 2>&1 | grep --line-buffered -a "^RAIO\|^  \|^Op\|^Parou\|Error\|^\$" ; exit \${PIPESTATUS[0]}
FIM
chmod +x "$CMD/raio"; echo "$B" > "$P/.raio"; rmdir "$T" 2>/dev/null || true
diz "conferindo com uma cena de prova..."; X=$(mktemp -d); if "$CMD/raio" --teste --rascunho --quadros 1-2 --sem-video --saida "$X" > "$X/log.txt" 2>&1 && [ -s "$X/rascunho/f00002.jpg" ]; then grep "s cada" "$X/log.txt" | tail -1; rm -rf "$X"; else tail -15 "$X/log.txt"; erro "a cena de prova falhou (registro em $X/log.txt)"; fi
diz "PRONTO. Use:  raio cena.blend"; case ":$PATH:" in *":$CMD:"*) ;; *) diz "abra outro terminal, ou rode antes:  export PATH=\"$CMD:\$PATH\""; grep -qs 'local/bin' "$HOME/.profile" "$HOME/.bashrc" || [ -n "${RAIO_CMD:-}" ] || echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc";; esac
