#!/bin/bash
# Gera os programas do RAIO para qualquer computador (Linux e Windows) com um compilador só, o zig: compila.sh pasta_de_trabalho [linux|windows|tudo]
# Quem só usa o motor NÃO precisa disto: os programas prontos estão em pacote/bin. É para quem mexe no raio.cpp.
set -e; R=$(cd "$(dirname "$0")" && pwd); T=$(realpath -m "$1"); O=${2:-tudo}; mkdir -p "$T"; cd "$T"; EV=4.4.0; OV=2.3.0; G=https://github.com/RenderKit
pega(){ [ -s "$2" ] || { curl -fsSL -o "$2.tmp" "$1"; mv "$2.tmp" "$2"; }; echo "$3  $2" | sha256sum -c --quiet; }
[ -x zig/ziglang/zig ] || { python3 -m pip download -q --no-deps -d zigw ziglang==0.17.1; python3 -m zipfile -e zigw/*.whl zig; chmod +x zig/ziglang/zig; }
[ -s inc/stb_image_write.h ] || { mkdir -p inc; curl -fsSL -o inc/stb_image_write.h https://raw.githubusercontent.com/nothings/stb/master/stb_image_write.h; }
pega $G/embree/releases/download/v$EV/embree-$EV.x86_64.linux.tar.gz embree.tgz cb3d4402537fc9165c76c3316b8953dcfea523cd1eaf588e2de7639864ee3c57
pega $G/oidn/releases/download/v$OV/oidn-$OV.x86_64.linux.tar.gz oidn.tgz 02693c3eb3888eeb0c59c9bb1142b28b899ac8dd02bad4397beaffb5f8bef863
[ -d inc/embree4 ] || { mkdir -p el ol; tar xzf embree.tgz -C el; tar xzf oidn.tgz -C ol; cp -r el/include/embree4 ol/*/include/OpenImageDenoise inc/; }
F="-O3 -ffast-math -fno-finite-math-only -fno-sanitize=all -std=c++17 -w -Iinc -s"; Z=zig/ziglang/zig; B=$R/pacote/bin; mkdir -p $B; P=()
lin(){ $Z c++ -target x86_64-linux-gnu.2.28 -mcpu=$1 $F $R/raio.cpp -o $B/raio-$2 el/lib/libembree4.so.4 ol/*/lib/libOpenImageDenoise.so.$OV $3 -Wl,-rpath,'$ORIGIN/../lib' -Wl,--allow-shlib-undefined -pthread; }
if [ $O != windows ]; then lin x86_64_v3 avx2 & P+=($!); lin x86_64_v4+amx_tile+amx_bf16+avx512bf16+avx512vnni avx512 $(ls /lib/x86_64-linux-gnu/libmvec.so.1 /lib64/libmvec.so.1 2>/dev/null | head -1) & P+=($!); fi
if [ $O != linux ]; then
  pega $G/embree/releases/download/v$EV/embree-$EV.x64.windows.zip embree.zip d951e5e6bd295c54cdd66be9cdb44a4e8c42fb38a99f94f79305e48765fc3454; pega $G/oidn/releases/download/v$OV/oidn-$OV.x64.windows.zip oidn.zip 272781c9398eec7aeef9cd1be5b5aad7bb3debfc574308ce930b8e55ee51effd
  [ -d ew ] || { python3 -m zipfile -e embree.zip ew; python3 -m zipfile -e oidn.zip ow; }
  $Z c++ -target x86_64-windows-gnu -mcpu=x86_64_v3 $F $R/raio.cpp -o $B/raio-avx2.exe ew/lib/embree4.lib ow/*/lib/OpenImageDenoise.lib & P+=($!); fi
for p in ${P[@]}; do wait $p; done; rm -f $B/*.pdb $B/*.lib; ls -la $B
