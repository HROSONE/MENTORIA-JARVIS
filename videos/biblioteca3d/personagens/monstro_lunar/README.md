# Monstro do lado escuro da Lua

Gorila-réptil verde coberto de pelo, feito no Blender por script a partir da imagem de referência do dono: em pé sobre os nós dos dedos, peito alto, braços enormes, pernas curtas, chifres curvos, placas de réptil das costas até a ponta da cauda, guelras no pescoço e olhos verdes que brilham.

![três quartos](previas/monstro_tq.webp)

| Arquivo | O que é |
|---|---|
| `criar_monstro.py` | Modelo inteiro: corpo, esqueleto, pesos, cor por vértice, pelo, chifres, placas, dentes, olhos, guelras e exportação |
| `animar_monstro.py` | As 11 animações (chamado pelo `criar_monstro.py`) |
| `previa_monstro.py` | Prévias em Eevee (luz de estúdio, pedestal) |
| `monstro_lunar.glb` | Resultado para o jogo: ~35 mil triângulos, 4,4 MB, esqueleto de 32 ossos, 11 animações |
| `previas/` | Frente, três quartos, lado, costas e rosto |

## Gerar de novo
```
blender -b -P criar_monstro.py -- --glb monstro_lunar.glb --previa pasta --vistas tq,frente,lado,costas,rosto --amostras 32 --res 756x1344
```
Opções: `--tufos` (cartões de pelo, padrão 5200), `--alvo` (triângulos do corpo, padrão 20000), `--voxel` (0,03), `--sem-anim`,
`--pose Atacar:18,Comer:30` (prévia numa pose), `--blend arquivo.blend`.

## Animações
Parado, Andar, Correr, Rugir, Atacar, Cansado, Cair (termina deitado), Deitado, Comer (mão até a boca, mastigando), Feliz (bate no peito), Sentado. 30 quadros por segundo.

## No Three.js
- Olha para +Z, y para cima, a esquerda dele fica em +X. Altura ~2,6 m (3 m com os chifres).
- O GLTFLoader tira o ponto dos nomes dos ossos: `Mao.L` vira `MaoL`.
- O pelo exporta como `BLEND`: no jogo, trocar por `alphaTest = 0.5`, `transparent = false` e `DoubleSide` (mais leve e sem erro de ordem).
- Não projeta sombra no jogo (poupa o celular): usa uma sombra de contato redonda.

## Onde é usado
`jogo/historia_portal.js`: a história do portal (Marte → buraco de minhoca → lado escuro da Lua → fuga → banana → amizade → volta a Marte).

## Lições (ver também `.claude/skills/hryz-estudio/referencias/descobertas.md`)
- Mapa de normais em projeção de caixa sobre malha de voxel decimada faz manchas poligonais claras e escuras. Ficou só a textura de cor.
- Máscaras de cor calculadas com as normais suavizadas da malha (as do voxel são ruidosas).
- Pelo que "cai" numa direção forma redemoinhos (teorema da bola cabeluda): nesses pontos os cartões ficam em pé, senão sobra uma careca.
