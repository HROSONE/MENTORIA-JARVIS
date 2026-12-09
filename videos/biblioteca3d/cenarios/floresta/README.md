# Floresta encantada (Blender → Three.js)

Uma floresta antiga autoral, feita toda por código. Nada foi baixado: as texturas são pintadas em numpy e as plantas são geradas no Blender. A referência de clima foi a imagem de IA que o dono mandou: carvalhos velhos e retorcidos com musgo, ponte de pedra em arco coberta de hera, riacho com cascata, trilha de terra, samambaias, luz dourada em fachos e vaga-lumes.

![ponte](previas/floresta_ponte_eevee.webp)
![trilha](previas/floresta_trilha_eevee.webp)
![riacho](previas/floresta_riacho_eevee.webp)
![carvalho](previas/floresta_carvalho_eevee.webp)
![no Three.js](previas/three_ponte.webp)

## Arquivos
| Arquivo | O que é |
|---|---|
| `gerar_texturas.py` | Pinta as texturas em `gerado/`. O atlas `folhagem.png` tem 4 quadrantes: ramo de carvalho, hera, fronde de samambaia e barba-de-velho. Também gera casca, pedra (cor + normal) e solo. |
| `criar_floresta.py` | Monta tudo no Blender, exporta os GLB e o JSON e renderiza as prévias (Eevee com `--eevee`, senão Cycles). |
| `floresta_cena.glb` (8,8 MB) | `Terreno` (180 × 180 m, grade de 0,75 m, cor por vértice × textura de solo), `Agua` (fita que segue o riacho, com o degrau da cascata) e `Ponte` (arco de pedra com cerca de 900 blocos chanfrados, parapeito com falhas, calçamento, hera e **HRYZ** em relevo na pedra-chave da face sul). |
| `floresta_plantas.glb` (6,8 MB) | 36 protótipos na origem: `CarvalhoAntigo0-2`, `Carvalho0-2`, `Arvoreta0-1`, `Arbusto0-2`, `Samambaia0-2`, `Capim0-2`, `CapimAlto`, `Flores0-2` (lilás, branca e amarela), `Cogumelos0-1`, `Rocha0-4`, `Seixo0-2`, `Laje0`, `TroncoCaido0-1` (o 0 tem cogumelos) e `Toco0-1`. |
| `floresta_instancias.json` | `instancias[nome] = [[x, y, z, giroY, escala], …]`, cerca de 61 mil itens em coordenadas do Three. Também traz `sol`, `ponte`, `cameras` (as vistas das prévias) e `trilhas`. |
| `floresta.js` | `carregarFloresta({ base, cena, renderer, densidade })` devolve `{ grupo, meta, sol, altura(x, z), atualizar(dt, camera) }`. |
| `floresta.html` | Visualizador com botões das vistas, órbita e "Passear" (WASD + arrastar, a câmera segue o chão). `?vista=trilha` abre numa vista e `?leve` corta 60% do capim e das samambaias. |

## Como é feita
- **Árvores**: cada uma é feita de tubos com transporte paralelo:
  - tronco com sapopemas (lóbulos alinhados às raízes que entram no chão);
  - galhos em até 3 níveis, tortos por ruído, que sobem e caem com o peso;
  - folhas em cartões do atlas com normais esféricas da copa, para a copa sombrear como uma massa só.
  - Os carvalhos grandes não têm folha abaixo de cerca de 4 m, então dá para ver o tronco por baixo da copa, como na referência.
  - Musgo pela cor de vértice: aparece em cima dos galhos e no pé do tronco.
  - Hera subindo o tronco e barba-de-velho pendurada nos galhos horizontais.
- **Terreno e riacho**:
  - o nível da água segue o chão e só desce rio abaixo, com um degrau de 0,6 m que forma a cascata;
  - o leito é cavado com margens que sobem;
  - a trilha afunda um pouco e tem lajes;
  - a cor do chão mistura capim, musgo, folhiço embaixo das copas, terra da trilha e margem molhada.
- **Onde vai cada coisa**:
  - árvores por amostragem com distância mínima, em grade espacial, longe da trilha, do riacho e da ponte e fora do caminho das câmeras;
  - capim, samambaia e flores por probabilidade (sombra das copas, beira da trilha e da margem).

## Three.js (`floresta.js`)
- **Instâncias:** `InstancedMesh` em blocos de 30 m. Capim, samambaia, flores e seixos somem a mais de cerca de 50 m, onde a névoa já esconde, e não fazem sombra. Árvores somem a 140 m. São 17 milhões de triângulos no total, mas só os blocos perto da câmera desenham.
- **Vento:** no vertex shader das folhas e plantas, proporcional à altura e com fase por instância.
- **Folhas:** o verso usa a mesma normal da frente, como no Blender.
- **Água:** física com normal map de ruído que corre. A espuma da cascata é uma segunda camada aditiva (a cor de vértice marca o degrau).
- **Luz e efeitos:**
  - fachos de sol em planos aditivos que giram em torno do eixo do sol para olhar a câmera;
  - 160 vaga-lumes piscando;
  - névoa exponencial dourada e céu azul-claro em degradê (também é o ambiente das reflexões);
  - bloom leve.

## Refazer
```
python3 gerar_texturas.py
blender -b -P criar_floresta.py -- [--glb pasta] [--render pasta --res 1280x720 --amostras 8 --vistas ponte,trilha,riacho,carvalho] [--eevee] [--sem-volume] [--blend floresta.blend]
```
- **Prévias em Eevee (`--eevee`):** as prévias desta pasta são Eevee Next, 1280×720 e 8 amostras. Sem GPU o Eevee roda em CPU pelo Mesa llvmpipe (4 núcleos), e cada vista levou de 4 a 6 min (cerca de 19 min as quatro).
  - O que pesa são as sombras virtuais do sol: sem elas uma amostra leva cerca de 1 s; com texel de 2 cm (`shadow_maximum_resolution = 0.02`), cerca de 30 s em 640×360. Para acertar cor e luz, teste sem sombra e só ligue a sombra no fim.
  - Ray tracing só na tela (`SCREEN`) com Fast GI custa cerca de 1 s por amostra e é obrigatório: sem ele o céu ilumina tudo por igual (mata lavada, sombra das copas clara) e a água reflete o céu como se não houvesse árvores.
  - A água no Eevee é escura e só reflete (sem refração), o céu fica mais fraco (0,11) e a névoa mais rala (0,0028).
  - Cortar as instâncias fora da vista (61 mil → 13 mil) não mudou o tempo, mas economiza memória.
- **Cycles (sem `--eevee`):** mesma cena com refração na água e névoa mais densa. Em CPU é bem mais lento: em 1600×900 não terminou nem a primeira vista em 25 min.
- **Testes rápidos:** `FLO_EXTRA=ajuste.py` roda um script Python logo antes de cada render (por exemplo, desligar as sombras para acertar a cor em segundos).
- **Montagem:** a montagem e a exportação levam cerca de 1 min. A cena é determinística: o giro das instâncias usa gerador com semente (antes usava o `random` global, e cada execução saía diferente).
- **Glb e cor de vértice:** o glTF leva só a textura no `baseColor` e a cor de vértice em `COLOR_0`; o Three multiplica as duas sozinho. Para o Cycles, `preparar_render()` liga o multiplicar, a translucidez das folhas, o verso com a mesma normal e a ondulação da água. Isso só acontece depois da exportação, para não confundir o exportador.
- **Prévias:** foram feitas em `.png` e convertidas para `.webp`. A pasta `previas/*.png` fica fora do git.
- **Lição:** câmera baixa em mata fechada cai dentro de copas e galhos. A solução foi reservar o corredor de visão de cada câmera antes de espalhar as árvores (`na_vista`) e conferir com prévias pequenas (640×360, Eevee sem sombra, poucos segundos cada) antes do render grande.
