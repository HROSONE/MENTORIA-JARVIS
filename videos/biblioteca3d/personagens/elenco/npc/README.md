# Versões leves dos pedestres (`elenco/npc/`)

Os modelos de `elenco/*.glb` têm de 54 mil a 96 mil triângulos cada (só o corpo, `Corpo_1/M_pele`, tem 15–37 mil) e 25 malhas com pele.
No jogo, 6 pedestres da cidade + 5 policiais do cerco da missão do refém somavam ~500 mil triângulos por quadro: era o que mais pesava
no celular (lento e quente). Estas cópias têm **5,7–8,9 mil triângulos** (≈ 10 %) e ~450 KB (os originais têm ~3 MB: carrega bem mais rápido).

Usadas por: `jogo/cidade.js` (NPCS_DEFS) e `jogo/missao.js` (os 5 policiais). O bandido, a refém, o vendedor da loja e o personagem do jogador
continuam com o modelo completo (a bullet cam e a conversa chegam perto).

## Como gerar de novo
```bash
mkdir -p /tmp/gt && cd /tmp/gt && npm init -y && npm i @gltf-transform/core @gltf-transform/functions @gltf-transform/extensions meshoptimizer
cp <repo>/videos/biblioteca3d/personagens/elenco/npc/gerar_lod.mjs .
node gerar_lod.mjs <repo>/videos/biblioteca3d/personagens/elenco/homem.glb <repo>/videos/biblioteca3d/personagens/elenco/npc/homem.glb 0.09 0.02
```
Os dois últimos números são a fração de triângulos que fica (0,09) e o erro máximo da simplificação (0,02). **Sem `prune`**: ele apaga nós vazios
que o jogo procura pelo nome. Os nomes dos nós (esqueleto incluído) saem idênticos aos do original, então as animações do `instalarAnimacoesUniversal` servem.

Mesmo comando serviu para `videos/biblioteca3d/veiculos/moto/moto.glb` (156 mil → 41 mil triângulos, fração 0,12 / erro 0,02).
`criar_moto.py` gera a moto completa de novo: se rodar o script, aplique a simplificação outra vez.
