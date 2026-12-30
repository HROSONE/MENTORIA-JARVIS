# macaco_na_mala (Short, 30/12)

Ordem: `faz_texturas.py` → `faz_modelos.py` (precisa dos GLB baixados do Sketchfab, fora do Git) → `linha.py` (tempos presos a `voz/palavras.json`) → `fila.sh m01 …` (Blender monta, RAIO desenha) → `som.py voz.wav som.wav` → `monta.py F som.wav saida.mp4`.

- `blender/base.py`: `Macaco` (esqueleto lido do GLB, mãos que seguram com `cabo()`, `rosto()`), `carro(tampa)`, `cacho`, `banana_aberta(resto)`, `casca_chao`, `vila()`, `sitio()`, `mochila_` de alças refeitas.
- `blender/colide.py`: **acusa, quadro a quadro, onde o macaco atravessa** lataria, vidro, tampa e forração. Rodar em toda cena de bicho dentro de objeto.
- Créditos completos em `descricao.md`.
