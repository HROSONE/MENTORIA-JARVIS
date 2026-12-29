# Como refazer (Short "O boneco do parque era um morto de verdade")
1. Atores: `biblioteca3d/personagens/realistas/cinema/{elmer,conde,comprador,nilo,lia}_ator.*` e `*_tex/`. A pasta de trabalho (`TORRE`) espera `ator/`, `terno/<nome>/` e `sk/glb/`. `faz_atores.py <TORRE>` pinta o Elmer de cera e de tinta fluorescente (e o paletó velho).
2. Modelos do Sketchfab: baixar pelos `uid` de `modelos.json` e salvar com o nome da chave em `sk/glb/`.
3. Placas e murais: `faz_texturas.py`. Céus pintados (velho oeste, parque, feira, cemitério): `faz_ceus.py` (gera os `.hdr` em `blender/tex/`, fora do Git).
4. Render: `TORRE=<pasta> bash fila.sh b01 … b30` (RAIO, 1080×1920).
5. Som: `MUS=<pasta das músicas> python3 som.py voz.m4a som.wav`. Músicas: incompetech.com (nomes em `ROT`, dentro de `som.py`). `ABAIXO=12` é quanto a música fica abaixo da voz, medido só acima de 220 Hz.
6. Montagem: `monta.py <TORRE>/F som.wav saida.mp4`. `LER=1 python3 monta.py a b c` mostra as legendas.
7. Trocar a voz: `core/troca_voz.py` no vídeo pronto, sem renderizar de novo.
