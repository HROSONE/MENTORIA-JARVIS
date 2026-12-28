# Ben (herói da Arena, luta com a corrente branca)

Feito a partir da folha de 4 vistas do dono (`fonte/folha.webp`). Substitui a versão recusada em `../o_abencoado/`.

- `ben.glb`: versão principal, 31 mil triângulos, textura 2048 (cerca de 2 MB).
- `ben_arena.glb`: versão leve da Arena, 15,5 mil triângulos, textura 1536 (cerca de 1,2 MB).
- `ben.blend`: modelo com esqueleto, para editar.

Altura 1,99 m, frente em -Y no Blender. Os ossos têm os mesmos nomes do elenco (`Raiz`, `Quadril`, `Coluna`...), então
`instalarAnimacoesUniversal` funciona sem ajuste e o GLB entra no lugar de `kael_arena.glb`.

## Como foi feito (`fonte/`)
1. `hy.py`: três formas pelo Hunyuan3D gratuito, uma por imagem (frente, costas e cabeça). A cota é diária.
2. `campos_b.py` + `junta6.py`: junta as formas como campo de distância; os panos brancos são feitos à mão.
3. `pinta.py`: projeta as 4 vistas da folha na superfície, com regras para cabelo, pele, orelha e forro.
4. `tudo.sh` (`baixo.py`, `assa.py`, `rig.py`): reduz, assa a textura e põe o esqueleto. `LEVE=1 T=1536 bash tudo.sh` gera a da Arena.

Os scripts apontam para uma pasta de rascunho: trocar o caminho `D` no começo de cada um antes de rodar.

## O que ainda não está perfeito
De bem perto há manchas pequenas na cintura e na barra do casaco, e o cordão do casaco é simples. De longe não aparece.
