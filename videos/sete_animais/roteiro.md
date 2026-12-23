# 7 animais que parecem inofensivos mas podem matar (edição 16:9)

Edição de **8 min 33 s** (1920×1080, 30 fps) sobre a narração do dono, que entra **intacta**. Cada frase tem imagem no mesmo instante:
foto real quando existe em boa qualidade, 3D quando precisa de movimento (tubarão do gancho, irukandji) e 2D para o que não dá para fotografar
(sintomas no corpo, veneno nos nervos, comparações de tamanho, mapas, relógios).

## Como foi feito
1. `palavras.json`: transcrição com tempo de cada palavra (faster-whisper; grafia do whisper, ex.: "povo", "irucante").
2. `linha.py` → `linha.json`: 180 planos ancorados nas palavras (`'@palavra'`), média de 2,85 s por plano.
   Planos de perigo (`p=1`) ganham cor mais escura e vermelha com soco de zoom; troca de animal usa o chicote com o número do canto mudando.
3. `placas.py`: deixa cada foto em 2304×1296 (corte no assunto; fotos em pé ficam inteiras sobre uma cópia desfocada).
4. `index.html` + `js/`: editor em canvas (`editor.js`), gráficos 2D (`g_corpo.js`, `g_bichos.js`), mapas (`mapa.js`).
   3D: `tubarao3d.html` (tubarão da biblioteca) e os quadros da animação da irukandji (`../irukandji`).
   Segunda rodada (21/12, "melhorar a edição e as animações"):
   - **Corpo em raio X 3D em tempo real** (`js/corpo3d.js` + `js/g_corpo3d.js`): pele de vidro (`vidro.glb`), 208 ossos e 13 órgãos do BodyParts3D; todos os sintomas, pulmões, coração, pressão, rins, UTI.
   - **Cenas 3D pré-renderizadas** (30 fps, trechos em `segs_*.json`): `quarto3d.html` → `midia/qto` (quarto e morcego), `mar3d.html` → `midia/mar` (caracol-cone, peixe-pedra, picada), `micro3d.html` → `midia/mic` (mão nas fotos, vaso sanguíneo, vírus). Antes: `texturas_mar.py` e `../biblioteca3d/polyhaven/baixar.py`.
     `node render.js --pagina "mar3d.html?q=1" --saida midia/mar`
   - **Pele em corte** ilustrada (`js/g_pele.js`), efeitos por cima das cenas 3D (`SOBRE`) e vida nas fotos (`vidaFoto`: neve marinha, raios de luz, poeira).
5. `render.js` → quadros; `som.py` → voz original decodificada em float (sem EQ: o dono preferiu a original às limpas de `core/voz.py`) + efeitos por plano + trilha ("Curiosity", Diego Nava, Mixkit, uns 20 dB abaixo da voz: `--arranjo 0:0,2:24,3:0,4:24,5:0,6:12,7:0 --lufs -35 --fx 2`, reentrando a cada animal); `../core/montar.sh --acabamento padrao`.

## Seções (início)
| # | animal | início |
|---|---|---|
| — | gancho: tubarão, "sete animais", cova, quarto | 0:00 |
| 1 | polvo-de-anéis-azuis | 0:15 |
| 2 | caracol-cone (*Conus geographus*) | 1:16 |
| 3 | água-viva irukandji (*Carukia barnesi*) | 2:23 |
| 4 | peixe-pedra | 3:35 |
| 5 | lagarta *Lonomia* | 4:42 |
| 6 | carrapato-estrela (febre maculosa) | 6:01 |
| 7 | morcego-vampiro (raiva) | 7:12 |

## Notas de fato (para o dono)
- **Raiva "não tem cura"**: verdade depois que os sintomas começam; depois da mordida, vacina e soro antirrábico evitam a doença (OMS).
- **Polvo "10 a 20 cm"**: vale para o polvo-de-anéis-azuis-do-sul (*H. maculosa*, 12,7–20 cm segundo a PBS). O polvo-de-linhas-azuis é menor (cerca de 15 cm com os braços, Australian Museum).
- **Peixe-pedra**: mortes são raras (a maioria dos casos é dor forte e inchaço); existe soro, usado só nos casos graves.
- **Ilustração, não escala real:** íons, toxinas, bactérias, vírus e o disparo dos nematocistos são desenhos.

## Fontes
- Polvo e tetrodotoxina: [Australian Museum](https://australian.museum/learn/animals/molluscs/blue-lined-octopus/), [PBS Nature](https://www.pbs.org/wnet/nature/animal-guide-blue-ringed-octopus/2177)
- Caracol-cone: [Wikipédia, Conus geographus](https://en.wikipedia.org/wiki/Conus_geographus), [Toxicon 2016, mortes por cone](https://pubmed.ncbi.nlm.nih.gov/27285461/)
- Irukandji: [PMC4429964](https://pmc.ncbi.nlm.nih.gov/articles/PMC4429964), [Wikipédia, Carukia barnesi](https://en.wikipedia.org/wiki/Carukia_barnesi), [UTMSI](https://utmsi.utexas.edu/?p=4906)
- Peixe-pedra: [StatPearls (NCBI)](https://www.ncbi.nlm.nih.gov/books/NBK482204/), [MedlinePlus](https://medlineplus.gov/ency/article/002854.htm)
- Lonomia: [Butantan, soro antilonômico](https://butantan.gov.br/assets/arquivos/soros-e-vacinas/soros/Soro%20antilon%C3%B4mico.pdf), [Ministério da Saúde, boletim](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/a/animais-peconhentos/boletins-epidemiologicos/boletim-epidemiologico-volume-55-no-10)
- Febre maculosa: [Ministério da Saúde](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/f/febre-maculosa)
- Morcego-vampiro: [PMC3685427](https://pmc.ncbi.nlm.nih.gov/articles/PMC3685427), [Nature Lab Animal](https://www.nature.com/articles/laban.238); raiva: [OMS](https://www.who.int/news-room/fact-sheets/detail/rabies)

Créditos das imagens para a descrição: `creditos_descricao.txt`.
