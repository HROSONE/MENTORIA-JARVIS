# Como refazer (Short "Ele vendeu a Torre Eiffel")
1. Atores e ternos: `biblioteca3d/personagens/realistas/cinema/{conde,comprador,chefao}_ator.*` e `*_tex/`. A pasta de trabalho (`TORRE`) espera `ator/`, `terno/<nome>/` e `sk/glb/`.
2. Modelos do Sketchfab: baixar pelos `uid` de `modelos.json` e salvar com o nome da chave em `sk/glb/`.
3. Texturas: `faz_texturas.py`. Couro cabeludo: `escurece_couro.py`. Farda: `farda.py`.
4. Render: `TORRE=<pasta> bash fila.sh t1 … t25` (RAIO, cerca de 1,3 s por quadro em 1080×1920).
5. Som: `som.py voz.wav som.wav`. Montagem: `monta.py <pasta F> som.wav saida.mp4`.
6. Trocar a voz: `core/troca_voz.py` no vídeo pronto, sem renderizar de novo.
