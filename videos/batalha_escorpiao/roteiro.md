# Batalha do escorpião (vídeo longo, 16:9, 1920×1080, 24 fps)

**Situação:** vídeo completo (5min16) montado sobre a narração do dono: `filme.html`. A voz não foi cortada nem limpa.

## Ordem das lutas (definida pelo dono)
| Round | Escorpião | Adversário | Luz |
|---|---|---|---|
| 1 | campeão | louva-a-deus | pôr do sol |
| 2 | escorpião australiano caçador de aranhas | aranha de toca | noite, refletores |
| 3 | campeão | aranha-camelo | noite, tochas |
| 4 | campeão | lacraia | noite, refletores |
| Final | escorpião-da-casca do Arizona | rato-gafanhoto (**vence**) | luz negra: o escorpião brilha |

## Fatos com fonte
- **Rato-gafanhoto (*Onychomys torridus*):** o veneno do escorpião-da-casca se liga ao canal Nav1.8 dele e bloqueia o sinal de dor. Rowe et al. 2013, *Science*: https://pmc.ncbi.nlm.nih.gov/articles/PMC4172297
- **Ele uiva** em pé nas patas de trás, cabeça para cima: https://www.livescience.com/animals/land-mammals/southern-grasshopper-mouse-the-tiny-super-predator-that-howls-at-the-moon-before-it-kills . O uivo pode ser ouvido a mais de 100 m: https://news.nau.edu/?p=48048 e https://www.sciencedaily.com/releases/2017/07/170719090250.htm
- **Escorpião caçador de aranhas (*Isometroides vescus*):** australiano, cerca de 5 cm, especialista em aranhas de toca: https://museum.wa.gov.au/explore/articles/meet-spider-hunting-scorpion
- **Aranha-camelo (solífugo):** não tem veneno nem ferrão, só as quelíceras; corre cerca de 50 cm/s: https://en.wikipedia.org/wiki/Solifugae . Escorpiões, aranhas e solífugos comem uns aos outros com frequência (Polis & McCormick 1986): https://link.springer.com/doi/10.1007/BF00377328
- **Lacraia:** há registro na natureza do escorpião-da-casca comendo uma lacraia: https://scorpion-files.blogspot.com/2014/03/centruroides-preying-on-large-centipede.html
- **Escorpião-da-casca do Arizona (*Centruroides sculpturatus*):** o mais venenoso da América do Norte, brilha na luz ultravioleta: https://www.nps.gov/articles/bark-scorpion.htm

- **Louva-a-deus:** o bote leva de 60 a 290 ms e ele faz uma pausa no meio para corrigir (Rossoni & Niven 2020, *Biology Letters* 16:20200098): https://www.livescience.com/mantis-strikes-deadly-precision-video.html
- **Argélia:** fêmea de *Buthus apiatus* comendo um solífugo adulto (*Galeodes*) em Aïn Deheb, Tiaret (Benali et al. 2024): https://scorpion-files.blogspot.com/2024/12/an-algerian-buthus-seen-preying-on.html . É estepe, não duna.
- **Lacraia, 14 casos:** levantamento de 2025 citado no blog Scorpion Files.
- **Tarântula:** 115 testes de *Brachypelma vagans* com *Centruroides* (Dor, Calmé & Hénaut 2011). O "nenhuma vitória do escorpião" veio de matéria de imprensa; não foi conferido no texto completo do estudo.

## O que NÃO tem prova
- **Louva-a-deus × escorpião:** não achei registro científico de quem vence. Falar "pode" ou "provavelmente".
- **Aranha-camelo e lacraia:** os dois lados podem vencer na natureza, depende do tamanho.

## Liberdades de imagem
- A arena é fantasia. O modelo da lacraia é uma espécie asiática (*Scolopendra*), não a do deserto americano. A aranha é uma aranha-lobo, uma das presas de toca. Os tamanhos entre os bichos são aproximados do real.

- Os desertos, a toca, a casa e o laboratório são recriações em 3D. Os mapas são da NASA (domínio público). O nervo (canal de sódio) é ilustração, fora de escala.
- Tarântula e camundongo são versões dos modelos da aranha-lobo e do rato.
- O assobio do uivo foi recriado uma oitava abaixo do real, para não incomodar. O uivo de "lobisomem" é gravação de cães.

## Decupagem (cada plano começa na palavra que ilustra)
Os planos estão em `js/cenas1.js` (0 a 124,7 s) e `js/cenas2.js` (124,7 a 316,4 s), com o instante de início, o mundo, quem aparece e a câmera.
| Trecho | O que se vê |
|---|---|
| 0–25 s | luz negra acende o escorpião; pinças, armadura e gota de veneno; os 5 adversários; silhueta do vencedor |
| 25–56 s | regra do jogo, laboratório, 3 escorpiões, globo com os lugares; como ele luta (larva); pinça grande que esmaga |
| 56–92 s | Round 1, louva-a-deus: reza, bote, câmera lenta de 60 ms, pausa, luta |
| 92–125 s | Round 2, toca em corte; Austrália (globo → voo aéreo → chão); invasão da toca; "imagina": o escorpião gigante entra na casa e fica com ela |
| 125–170 s | Round 3, aranha-camelo; Argélia (globo → voo → registro de 2024); as duas versões do fim; ferroada decisiva |
| 170–215 s | Round 4, lacraia: forcípulas, enrosco; EUA (globo → voo); pessoa contra gigante de 3 m; 14 casos; escapa no fim |
| 215–231 s | por que a tarântula ficou de fora |
| 231–298 s | Final: rato, picada no focinho, lambida, laboratório, nervo, vitória, uivo na lua, lobisomem |
| 298–316 s | resumo, recado sério (escorpião em casa, atendimento) e "qual round te enganou?" |

## Como gerar
1. Mapas: `midia/mapas/` (fora do git): `paises.json`, `topojson-client.min.js` e as texturas da NASA.
2. Quadros: `node render.js --pagina "filme.html?aomeio=1&msaa=0" --saida <pasta> --trabalhadores 3` (4 podem estourar 16 GB de memória).
3. Som: `python3 som.py <narração> <pasta das faixas> <saida.wav>`. Faixas Mixkit 676, 677, 678, 679, 680 e 686: `https://assets.mixkit.co/music/<id>/<id>.mp3`.
4. MP4: `../core/montar.sh` com `--fps 24`.

## Prévia
`apresenta.html` (23 s): `node render.js --pagina apresenta.html --largura 1280 --altura 720 --saida <pasta>` e `python3 som_apresenta.py <som.wav>`. Quadros soltos: `bash folha.sh <saida.jpg> "apresenta.html?w=960&h=540" <t1> <t2> ...`
