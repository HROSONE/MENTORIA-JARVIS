# Formigas (6 espécies) e quintal em escala de formiga

Saiu do Short "trilha de formiga" (motor RAIO) e virou a fase **Vida de Formiga** do Hryz City (`jogo/formigas.js`). 1 unidade = 1 cm.

| Pasta | O que tem |
|---|---|
| `fonte/`, `previas/`, `LEIA-ME.md` | O pacote original do Short, como o dono mandou. Só para renderizar vídeo (não vai para o site). |
| `jogo/` | O que o jogo carrega: `formiga.bin/json` (malha de perto e de multidão, 6 espécies), `ossos.bin` (animações), texturas do chão. |
| `jogo/real/` | Texturas e modelos de foto do Poly Haven, e os bichos escaneados do Sketchfab, já reduzidos. |

## Refazer os arquivos do jogo
- `forja_jogo.py`: transforma a formiga do RAIO em malha com esqueleto para o jogo. `simplifica.mjs` faz as versões leves.
- `forja_real.py` e `forja_real.mjs`: texturas, plantas e comidas do Poly Haven (ids em `../../polyhaven/LISTA.md`).
- `forja_bichos.py` e `forja_bichos.mjs`: besouro, lagartixa, grilo, joaninha e esponja do Sketchfab (links em `../CREDITOS.md`).
  Os originais não ficam no git: baixar de novo pelos links.

## Usar em outro lugar
`jogo/formigas_corpo.js`: `carregarCorpo()` e `new Bando(quantas, 'perto' | 'multidao', vestir)`. A cada quadro: `comeca(camera)`, `poe({ p, n, f, tam, esp, clipe, fase })` por formiga, `termina()`.
Centenas de formigas saem em poucos desenhos. Clipes: parado, andar, carregar, trabalhar, agitar, agarrar.
