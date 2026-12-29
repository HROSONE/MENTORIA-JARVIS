# Short 3D rápido no RAIO (receita aprovada pelo dono)

Origem: o Short "o homem que segurou o espirro", feito no Claude Duet e aprovado pelo dono em 28/12/2026 (21,2 s, 1080×1920, 30 quadros por segundo, 15 cenas, voz dele, efeitos sonoros, sem música).
**O projeto-modelo deste repositório é `videos/raio_cabeca/`** (mesmas regras, código que roda aqui). Se essa pasta não existir na sua cópia, ela (e o `BRILHO_CABELO` e o `pacote/` do RAIO) ainda está na branch `ccr-e37b66ae-ouzs0h`: `git fetch origin ccr-e37b66ae-ouzs0h && git checkout FETCH_HEAD -- videos/raio_cabeca videos/biblioteca3d/raio videos/biblioteca3d/personagens/realistas`. Itens marcados com (D) vieram do Duet e não foram repetidos aqui: conferir antes de tratar como regra.

## Regras do dono
- Edição: "tem que ser rápido e com zoom in out giro, etc. Nunca nada fica parado e os efeitos não podem ser iguais em sequência".
- Legenda: "poucas palavras por vez tipo uma ou duas".
- Cenário (dito para aquele vídeo): "somente no fundo azul gradeado e só depois trazer o cenário".
- Motor: RAIO (`videos/biblioteca3d/raio`).
- Vídeos em geral: "tem que usar o máximo de imagens e videos reais possíveis e 3D so quando necessário". Esta receita vale para Short em 3D.
- Não mudar palavra nenhuma do texto. A mão, a roupa e o objeto nunca se atravessam.

## Ordem do trabalho
1. **Voz:** tirar repetição e pausa (cerca de 0,09 s entre frases) e achar o início e o fim de cada palavra.
2. **Plano de cenas:** cada cena nasce de uma frase, com tempo e movimento de câmera (`decupagem.md`). Os tempos ficam em `linha.json`, gerado por `linha.py`: trocar a voz só muda esse arquivo.
3. **Teste de uns 4 s** para o dono aprovar, se ele não tiver pedido a versão completa.
4. **Cenas no Blender** (`blender/base.py` + `cenas_*.py`), rascunho de poucos quadros por cena, zoom em cabeça, mãos, barra da roupa e placas.
5. **Render** com `fila.sh cena:q0:q1 …` (retoma de onde parou e exporta a próxima cena enquanto desenha a atual).
6. **`som.py`**, depois **`monta.py`** (cortes, clarão, legenda, som) e conferência.

## Câmera
- Cenas de 1 a 2 s (até 4 s quando a frase é longa). Nunca dois movimentos iguais seguidos. Ordem usada no aprovado: zoom para dentro, giro, zoom para fora, passa de lado, sobe, zoom para dentro, giro, zoom para fora, desce, giro, zoom para fora, desce, passa de lado, zoom para dentro, giro.
- Começa rápido e desacelera: `sai(x,p)=1-(1-x)**p`, p de 2 a 2,4. Inclinar de −16 a 9 graus e mudar a lente (36 a 50 mm).
- Com a câmera quase parada, o corpo treme, respira ou pisca. Nenhum trecho congelado.
- Impacto: tremor que some rápido (`0.0055*exp(-7*t)` metros).
- O que a fala diz precisa estar **dentro do quadro na hora da palavra** (a placa LIGADA saía de quadro quando acendia).
- O final termina no enquadramento do começo (loop).

## Cortes e legenda
- Borrão nos 3 quadros de cada lado do corte (190, 95 e 38 px), do tipo do movimento que vem: lado, vertical, zoom ou giro.
- Clarão branco de 0,12 s só nos grandes impactos (força 0,35 a 0,45), no máximo uns três por vídeo.
- Legenda: `biblioteca3d/fontes/Anton.ttf`, 150 px, maiúsculas, contorno branco de 15 px, sombra suave, centro em y=1345, largura até 90%. Azul-marinho (18,48,102); palavra forte em vermelho (214,28,40).
- Entra em 3 quadros: escala 0,62 → 1,08 → 1,0 e cresce até 1,03; inclina 2 graus, alternando o lado. Tudo já está em `monta.py`.
- Palavra e ação no mesmo quadro: a boca fecha quando ele diz "fechou".

## Visual
- Estúdio azul-claro com grade branca de 25 cm (fina) e 1 m (grossa), grade também nas laterais para o giro, HRYZ ANIMATION na parede, inteira e sem espelhar.
- Raio X: o mesmo corpo em vidro azul com a anatomia por dentro (`anatomia()` e `cristal()` em `raio_cabeca/blender/base.py`).
- Antes de cortar cérebro e crânio ao meio, fundir em peça lisa (remesh de 2,4 mm e 1,3 mm); sem isso saem estilhaços. (D)
- Garganta e rasgo: não existem na anatomia; tubos ao longo do caminho do ar, fundidos e cortados ao meio, e o rasgo é um corte booleano que cresce: [garganta.py](short-raio/garganta.py). (D)
- Mão apertando o nariz: busca automática da pose (polegar e indicador nos dois lados, sem entrar no rosto): [pinca.py](short-raio/pinca.py). (D)
- Ar: 170 a 230 bolinhas com posição calculada pelo tempo. (D)
- Os dois códigos dependem do `base.py` do Duet (classe `Pessoa`), que não está aqui: servem de ponto de partida, não rodam sozinhos.
- Hospital: `videos/sozinho_no_mundo/blender/glb/` (cama e suporte) com parede, janela e monitor por código; pronto em `raio_cabeca/blender/cenas_d.py`.
- Figurante com cabelo pintado: só de costas ou desfocado.

### Frio, neve e hospital (projeto `videos/mulher_congelada/`)
- **Atriz pronta:** Lia, em `biblioteca3d/personagens/realistas/cinema/lia_ator.blend` (casaco em `mulher_congelada/blender/casaco.blend`). Descalça: `realistas/lia_descalca.glb`.
- **Rosto que congela e descongela:** textura `degelo` e `A.estado(quadro, x)` (0 = congelada, 1 = normal). Os cristais no cabelo e nos cílios vêm de `pelos.py <pasta> gelo`.
- **Geada fechando no vidro:** se a câmera chega muito perto, uma camada só some. Usar uma segunda camada fina e densa, com a borda irregular por ruído, senão aparece um anel.
- **Lençol e coberta (`blender/cama.py`, `lencol`):** com a pessoa sentada, passar `teto=` um pouco acima da cintura; sem isso o pano sobe pelo peito até o rosto. Conferir joelho e dedos furando o pano.
- **Avental de hospital:** a camiseta com a textura `bata.webp`; esconder os sapatos com `some_malha(A, 'sapatos')`.
- **Almofada:** malha com barriga no meio e quinas em ponta (`travesseiro` em `cenas_d.py`); uma caixa arredondada parece placa.
- **Rabo de cavalo de frente:** cabelo preso some atrás da cabeça e a pessoa parece raspada. `rabo_na_frente(A)` (em `mulher_congelada/blender/base.py`) traz o rabo por cima do ombro; `colado=True` quando ela está deitada de lado.
- **Figurante de hospital:** `touca_mascara(B)` (em `cenas_c.py`) faz touca e máscara sob medida para qualquer `Gente`; resolve cabelo de peruca e rosto sem expressão. Braços soltos com `frente` negativo, senão a mão entra no colchão.
- **Neve perto da lente:** `neve_caindo(..., livre=, quadros=)` tira os flocos que cruzam a linha entre a câmera e o rosto (um floco tapava o olho por um quadro).
- **Coerência entre cenas:** monitor, relógio e luz contam a história junto com a fala (o monitor marca 8 congelada e 72 acordada).

## RAIO
- `MF=3 raio <dados> <saida> q0 q1 1080 1920 1`: 2 a 3 s por quadro com a máquina livre. Rascunho com `MF=2`.
- `BRILHO_CABELO=.45` quando a luz principal fica atrás da câmera (senão a nuca parece careca).
- O motor aplica a curva `agx.lut` (feita por `biblioteca3d/raio/faz_lut.py`). O Duet passa a cor do fundo pela conta inversa, senão o azul sai lavado (D); aqui o azul foi acertado à mão nas cores de `raio_cabeca/blender/base.py`, conferindo no quadro pronto.
- Instalar em outra máquina: `biblioteca3d/raio/pacote/`. Compilando à mão, um processador diferente pode pedir `-mavx512bf16 -mamx-tile -mamx-bf16 -mamx-int8`. (D)

## Trocar a voz de um Short pronto (regra do dono: NÃO renderizar de novo)
1. Transcrever a narração nova com tempo por palavra e gravar em `voz/palavras.json` (guardar a `linha.json` antiga antes).
2. `python3 linha.py` e `python3 som.py voz.wav som.wav`: linha do tempo e efeitos na voz nova.
3. `python3 videos/core/troca_voz.py linha_antiga.json linha.json pronto.mp4 som.wav saida.mp4`: acelera ou freia o vídeo pronto, com a legenda junto, e exporta em 2K a 60 (a imagem é ampliada de 1080p).
4. Palavra diferente na fala dele ("pro" no lugar de "do", um "só" a mais): trocar o texto na `palavras.json` antiga, rodar `linha.py` e `monta.py` com os quadros prontos (só montagem, uns 2 minutos) e usar esse vídeo como `pronto.mp4`. As duas listas precisam ter o mesmo número de palavras.
5. Narração com tentativas repetidas: ficar com a última tomada completa de cada frase, medir os limites pelo volume a cada 10 ms (estalo de boca fica fora) e emendar com 50 a 70 ms.
Só renderizar outra vez se o dono pedir. Não apagar os quadros de um vídeo antes de ele aprovar a versão com a voz dele.

## Som
Trilha, volume, prévias e lista de músicas aprovadas: [edicao.md](edicao.md).
- **Raio, laser e feixe:** nada de chiado ou estalo elétrico contínuo (`static_electric_crackles`, `0134`): o dono achou "muito irritante" (28/12). Usar batida abafada + sopro grave (`feixe` e `batida` em `raio_cabeca/som.py`).
- **Música só quando o dono pedir.** No Short do raio ele pediu clima de Halloween e "Sneak": Kevin MacLeod (CC BY 4.0, crédito obrigatório), uns 17 dB abaixo da voz. `MUSICA=arquivo,inicio,segundos` no `som.py`: trecho com número inteiro de compassos, ajustado à duração, emenda no loop; a música some no momento de silêncio da história.
- Só som gravado: `biblioteca3d/sons/oga/`, BigSoundBank e efeitos já baixados. O Duet também usou sopros e batidas gerados por código; aqui o dono já reclamou de som gerado, então preferir gravação.
- Sopro curto 0,20 s antes de cada corte, sempre com som ou tom diferente. Grave nos impactos. Sem subida de tensão.
- A voz sempre acima dos efeitos. Pico final perto de −0,7 a −0,9 dB.

## Conferir antes de entregar
- Folha de quadros do vídeo inteiro e outra mais fechada dos primeiros 5 s.
- Nenhum trecho parado, nenhum movimento repetido em sequência, legenda legível e batendo com a ação, final igual ao começo.
- Zoom em mãos, olhos, cabelo por trás, roupa e marca; quadros seguidos para achar tremido.
- Dizer ao dono o que não deu para checar, como ouvir o som.
- Descrição com o crédito da anatomia: BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 Japan.

### Mar, navio e mãos (projeto `videos/bolha_de_ar/`)
- **Fundo do mar:** `mar.dentro()` monta tudo. O truque da luz é uma folha de placas opacas perto da superfície (cada placa é a célula de um ponto que anda) com um sol bem pequeno (`angle = .0035`): o sol passa pelas frestas e desenha as linhas de luz na areia e no casco. Vista de baixo, a mesma folha é a superfície brilhando.
- **Folha `luz_*` não faz sombra:** para o truque acima, o material tem que ser comum.
- **Céu:** o motor só lê `.hdr` RLE de 1024×512. Fora disso o fundo sai preto.
- **Água num quarto visto em corte:** com índice 1,33 as paredes viram espelho torto. Use `agua_dentro(z, ior=100)` (vidro fino) no corte e 1,33 só quando a câmera está dentro do quarto. Ponha uma lâmpada embaixo da água, senão a parte molhada do corpo fica preta.
- **Lâmpada que apaga:** o nome do OBJETO tem que começar com `tela_` (e não só o material).
- **Mão que segura:** `pega(A, lado, raio)` fecha primeiro as três juntas ao mesmo tempo até encostar e depois cada uma sozinha. Fechar uma junta por vez deixa os dedos retos, com cara de garra.
- **Aperto de mãos entre dois atores:** só um pode ter pele completa por cena; o outro vira malha com `so_malha()`. O ator de pele completa tem que ser criado PRIMEIRO, para as peças ficarem com o nome `corpo`.
- **Roupa curta furada:** se a pele aparece no pano, apague só as FACES da pele escondida (`encolhe()` em `base.py`); os pontos ficam e a numeração não muda.
- **Confira os pés e os cabos de luz:** a viga do teto virou chão na cabine virada e atravessava o pé dele. Só apareceu com zoom.

### RAIO: duas armadilhas medidas no Short da bolha de ar
- **Partícula escondida nunca empilhada num ponto só.** Milhares de gotas "guardadas" no mesmo lugar deixaram um quadro 20 vezes mais lento (54 s contra 2,4 s). Cada uma se esconde embaixo do próprio lugar (`bolhas()` em `videos/bolha_de_ar/blender/base.py`).
- **Objeto com foto nunca nasce em escala quase zero.** O motor calcula a nitidez da textura pelo tamanho no primeiro quadro, e a foto fica borrada para sempre. Nascer com 60% do tamanho, escondido atrás ou dentro de outra coisa.
- **Espuma, gota e poeira:** bolinha grande parece pipoca. Usar milhares, bem pequenas, e placas irregulares em cima da onda (`espuma()` em `cenas_b.py`).
- **Escuro sem perder o rosto:** renderizar claro e escurecer na montagem (`penumbra()` em `monta.py`), com o foco no rosto.

### Corpo aberto, campo e emendas (projeto `videos/estomago_aberto/`)
- **De dentro do corpo:** `estomago_dentro()` põe a câmera dentro do estômago com o furo no meio da tela; o segundo ator aparece pelo furo. A comida boia num líquido opaco, sem vidro, e o quadro sai rápido.
- **Grama:** uma malha por tom de verde, com folhas de 5 pontos. 36 mil folhas custam pouco e tiram a cara de chão de terra. A copa dos pinheiros vem de `mulher_congelada/blender/inverno.py` sem a parte `_n` (neve).
- **Envelhecer:** desenhe a mesma cena duas vezes (`e17` e `e17b`), só trocando a pele e a cor do cabelo, e cruze as duas na montagem. O mesmo truque transforma o corpo de vidro em pele (`e20` e `e20x`).
- **Emenda do laço:** meça o desvio entre o último e o primeiro quadro (escala, giro, dx, dy) e corrija na montagem. Aqui eram 48 px por 50 px, e o cruzamento sozinho deixava fantasma.
- **Objeto que entra em cena:** ele tem que nascer FORA do quadro. O teste de brilho entre três quadros seguidos (`|a - 2b + c|`) acusa o que aparece do nada.
- **Fila de coisas pequenas em vídeo em pé:** a câmera corre junto da fila, bem perto, e termina olhando a fila de ponta. De frente e de longe fica tudo miúdo.
- **Clarão e cheiro:** entram na montagem, por fórmula (fumaça de verdade agora é volume no RAIO). Fios finos que sobem ondulando parecem cheiro; mancha larga parece sujeira na madeira.

## Lições do Short do boneco (29/12/2026)
- **Fumaça, vapor e poeira:** usar o volume do RAIO (`fumaca.py` e `fumaca.h`, ver `videos/biblioteca3d/raio/README.md`), nunca bolas opacas. A origem sai da medida do modelo (topo da chaminé), não no olho.
- **Calça furando a camiseta:** `recolhe_calca(A)` em `videos/boneco_do_parque/blender/base.py`. Conferir sempre o quadril de quem está de jeans e camiseta: parece um remendo no tecido.
- **Marca que vem no modelo baixado** (letras em trem, caminhão): cobrir com a placa da HRYZ e dar zoom para conferir.
- **Cena escura já renderizada:** clarear na montagem com `LUZ` em `monta.py` (gama por cena), sem render novo. Média de brilho abaixo de 60 = escura no celular.
- **Trilha que corta a cada assunto** (`ROT` em `som.py`): silêncio curto e a pancada da música em cima da palavra forte. Som que precisa ser ouvido (osso quebrando) fica numa camada que não abaixa com a voz.
- **Disco:** cada cena exportada ocupa cerca de 450 MB. Prévias uma de cada vez quando sobrar menos de 1,5 GB.
