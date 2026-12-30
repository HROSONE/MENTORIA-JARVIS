# Descobertas e decisões (com data)

Registro do que funcionou e do que não funcionou, para não repetir erro. As regras de conteúdo do canal estão em `videos/DIRETRIZES.md` e
`videos/ESTILO.md`; aqui ficam sobretudo as técnicas.

## Render e desempenho
- **25/11:** Mesa llvmpipe em vez de SwiftShader deixou o render 20x mais rápido, sem perder qualidade. Detalhes em [render-rapido.md](render-rapido.md).
- **25/11:** paralelo no SwiftShader não ajuda (4 navegadores = mesmo tempo); no llvmpipe, 2 trabalhadores rendem bem.
- **25/11:** o mapa de ambiente PMREM era o item mais caro no SwiftShader (~65% do quadro).
- **26/11: o llvmpipe não acelera o Blender.** O ganho era do navegador, que deixou o SwiftShader pelo Mesa llvmpipe.
  - O Cycles calcula direto na CPU, sem OpenGL, então nada muda para ele.
  - O Eevee Next (4.2) roda sem tela por EGL no próprio Mesa: o aviso `EGL_BAD_MATCH` aparece, mas o render funciona.
  - Medido no boi, a 1080×1920:

    | Motor | Tempo por quadro |
    |---|---|
    | Eevee (16 amostras) | ~8,4 s (o 1º tem a compilação dos shaders) |
    | Cycles (32 amostras, com denoise) | ~16,5 s |
    | Three.js (llvmpipe, 2 navegadores) | ~0,4–0,8 s |

  - Regra: vídeo inteiro no Three.js. Blender para modelar e para stills. Se o vídeo tiver que sair do Blender, usar Eevee (2× o Cycles).
- **09/12 (floresta, Eevee em CPU com mata densa):** com muita sombra o Eevee deixa de ser rápido. Detalhes em `videos/biblioteca3d/cenarios/floresta/README.md`.
  - O caro são as sombras virtuais do sol: cerca de 60 s por amostra em 640×360 contra 1 s sem sombra. Com `shadow_maximum_resolution = 0.02`, cai para cerca de 30 s.
  - Ray tracing `SCREEN` + Fast GI custa ~1 s por amostra e é obrigatório em mata: sem ele o céu ilumina tudo por igual e a água reflete céu branco.
  - Acertar a cor sem sombra (segundos por teste) e só ligar a sombra no render final.
  - Ray tracing completo + névoa fina em 1600×900: cerca de 10 min por amostra (inviável).
- **17/11 (T. rex):** vegetação instanciada era 93% do custo. A correção foi recorte por campo de visão, LOD e sombra só na janela da câmera (`trex_corrida/js/corte.js`).
- **Blender Cycles no Colab (T4):** ~3 h para 1080 quadros 720p e com defeitos. Para vídeo inteiro, Three.js sai melhor.
- **Jogo no celular:** limite de 60 qps, resolução dinâmica (piso por qualidade), sombra a cada 2 quadros, mescla de peças paradas por material e sem luzes pontuais permanentes.

## Modelagem
- **Personagem anime "estilo Dragon Ball" original:**
  - Traços: corpo em V, pescoço grosso, olhos estreitos com delineado, sobrancelha angulada, calça larga que embola na bota.
  - Para ficar original: cores próprias (marinho e carmim, nunca laranja e azul) e cabelo próprio.
  - Medir pela referência do dono lado a lado, na mesma altura.
- **Quadril e calça:** a calça abre logo abaixo da faixa e tem a largura da faixa até as coxas. O volume fica só na canela.
- **Rosto realista com sombreado toon fica estranho.** O que ajudou: nariz curto (`nariz_ponte`), delineado, sobrancelha grossa e contorno fino na pele.
- **Moto:** a carenagem como superfície contínua (meia seção que sobe e curva), e não um "bico" separado. Pinça de freio em arco abraçando o disco. Textos com rotação conferida (eles saíam espelhados).
- **Peças que um vídeo pode precisar soltar** (perna do garfo, para-lama) já saem do Blender como nós separados.

## Vídeo (o dono aprovou ou pediu)
- O dono prefere o modelo do Blender ao procedural, no visual.
- "Só os objetos" quando a pessoa atrapalha a leitura. Fundo azul neutro de estúdio (esfera com degradê + chão).
- Sem legenda e sem som quando ele vai narrar: entregar o MP4 mudo e o roteiro com tempos.
- O dono descreve a ação física, e eu sigo à risca. Ex.: a câmara de ar entra **deitada**, **por cima** do pneu, puxada **por trás**.
- A demora irrita: medir e acelerar antes de deixar o render rodando por horas. Avisar o tempo real (medido), não o estimado.

## Detalhe e movimento (26/11, vídeo do boi: o dono achou as imagens "com poucos detalhes")
- **Carne procedural no shader saiu com cara de plástico**, e o voronoi forte ficou parecendo azulejo.
  - O que resolveu foi gerar as texturas em Python, com numpy e Pillow:
    - feixes de fibra com bordas curvas (deformação em duas escalas);
    - tecido conjuntivo bem discreto;
    - marmoreio em veios ramificados (ruído "crista");
    - normal e rugosidade próprias.
  - O tremor ficou como relevo animado na normal, pelas derivadas de tela (`dFdx(-vViewPosition)`, como o bump do three).
  - O `modelMatrix` não existe no fragment shader.
- **Mixamo pede login da Adobe.** No lugar, usar as capturas da CMU que o projeto já baixa (`biblioteca3d/mocap/baixar.py`).
  - Para o elenco: retarget por direção com os nomes de ossos do elenco (`aplicarCorpo` no `boi_energia/js/acougue.js`), ancorado no lugar.
  - A ação forte (o golpe do cutelo) vai por IK, com preparação, golpe acelerando, parada no impacto e recuperação.
  - Uma captura de martelar dá o peso e a cabeça olhando a peça.
- **Posicionar a raiz do personagem:** somar a diferença (raiz − quadril no mundo) em 2 passadas. A cópia direta deixava o boneco 1 m abaixo do chão.
- **Vertical 9:16:** a largura visível é estreita (~22° com fov 40), então o objeto e o contador precisam estar quase na mesma linha de visão. Pôr o contador como objeto ao lado (cronômetro na mesa), e não um painel ao fundo.
- **Mundo micro legível:** fibra finita com a ponta cortada de frente para a câmera em 3/4, mitocôndrias nos vãos do arranjo e rentes à membrana, casca de vidro com fresnel e cristas que acendem (`emissiveIntensity` pela média das acesas).

## Fogo e raio-x (26/11, vídeo do pneu com fogo)
- **Overlay com `MultiplyBlending` + `premultipliedAlpha` e opacidade 0 deixa o quadro PRETO** (multiplica por preto). Esconder o objeto (`visible = false`) quando não estiver em uso.
- **Tamanho de partícula (`gl_PointSize`) tem que acompanhar a resolução**: `tam * projectionMatrix[1][1] * alturaDoQuadro * 0.5 / -mv.z`. Com um número fixo, a prévia em 540×960 e o render em 1080×1920 saem diferentes (metade do tamanho).
- **Fogo bom sem textura:** partícula em gota no fragment shader (afina em cima, núcleo mais quente), mistura aditiva pura (`One, One`) e cor esfriando com a idade (amarelo → laranja → vermelho escuro). Textura de canvas com manchas virou "bolinhas quadradas".
- **Seção em chamas:** uma malha plana na forma da cavidade, na face do corte, com fbm deformado correndo para fora. Lê muito melhor que partículas sozinhas.
- **Raio-x:** borracha com `transparent`, opacidade ~0,3 e `depthWrite = false`, e as partículas com `renderOrder` maior (desenhadas depois). Sem isso o fogo dentro some.
- **LatheGeometry:** o ponto é `(r·sen θ, y, r·cos θ)`. Partículas posicionadas com `(r·cos, r·sen)` caem do lado errado do corte.
- **Objeto na mão:** fazer o IK do pulso e prender o objeto na mão (posição do osso + direção do antebraço), não o contrário.
- Luz pontual de fogo perto de borracha preta tinge tudo de laranja: intensidade bem baixa (0,25) e o brilho vem das partículas.

## Voz e narração
- **26/11:** pela primeira vez, o dono pediu uma voz criada por mim. Testei estas vozes em português:
  - Piper: faber, cadu, jeff;
  - Kokoro: pm_alex, pm_santa, pf_dora.
- **Teste de clareza:** passei cada voz no Whisper. O Kokoro deu a transcrição mais confiável (logprob médio de −0,14, contra −0,25 do Piper).
- **A "voz Hryz":** mistura dos vetores de estilo (`0.7*pm_alex + 0.3*pm_santa`) a 1,08×.
- **Pronúncia:** escrever como se fala o que o modelo erra. Exemplos: "llvmpipe" → "éli éli vi em paipe", "FFmpeg" → "éfe éfe ém pég", "Three.js" → "Trí djêi ési".
- **Sincronia:** o `voz.py` gera o `tempos.json` com o tempo de cada palavra (Whisper `word_timestamps`) e o `envelope.json`. As batidas da animação usam `P('palavra')`; o orbe-narrador pulsa com o envelope.
- **Mixagem:** a voz entra como base na `Mesa` (`m.por(array, 0)`), com efeitos curtos de −17 a −27 dB, e o `finalizar(media=-19.5)`.

## Avião de cordão torcido (estúdio azul em grade)
- **Cor do shader de grade:** `ShaderMaterial` não converte para sRGB sozinho. Sem `#include <colorspace_fragment>` antes do `fog_fragment`, o chão sai bem mais escuro que o fundo (`scene.background`). Com ele o azul fica realmente claro e o horizonte funde com a névoa (módulo `biblioteca3d/cenarios/estudio_azul/`).
- **Câmera que segue um voo:** posição suavizada com filtro de fase zero (para frente e para trás, só em Node/cena, pré-calculado), mas a **mira vai no avião real**; se a mira usar a posição suavizada, o avião foge do quadro vertical estreito. Mira com avanço de no máximo ~0,02·distância (o quadro 9:16 tem só ~10° de meio-campo horizontal).
- **Mão que abre os dedos sem o braço girar:** `segurar(mao, ponto, eixo, palma, pose, poseRef)` orienta o braço pela pose de referência e só depois aplica a pose atual. Resolver a orientação a cada pose faz o braço trocar de lado quando a pinça abre.
- **Simulação que vira vídeo:** voo pré-calculado em passos de 1/240 s, lido por `estadoEm(voo, s)`; o mesmo módulo puro roda no Node para gerar `eventos.json` e sincronizar o som (rotação da hélice → frequência das pás).
- **Desempenho:** 1080×1920 com sombra e 5 subquadros nos voos custa ~0,6 s/quadro com 2 trabalhadores (1031 quadros ≈ 6 min).

## Processo
- Antes de prometer tempo, renderizar 3 quadros e cronometrar.
- Stills em 540×960 para revisar e folha de contato; teste de 4 s antes do vídeo inteiro.
- Commit e push a cada etapa (o hook de Stop cobra). PR só quando pedido; merge só com o "sim" do dono.


## Jogo: por que o celular esquentava (medido em 9/12)
Medição sem GPU (Chromium + llvmpipe) com `window.__jogo.render()` (chamadas e triângulos do `renderer.info`); o que importa é a **proporção**, não o tempo.
- No começo da cidade (polícia, 146,166): **Leve 696 chamadas / 713 mil triângulos; Médio 1671 / 1,85 milhão; Alto 2211 / 2,2 milhões** por quadro. Para celular o razoável é < 500 chamadas.
- O maior vilão eram **modelos de elenco com 55–96 mil triângulos usados como figurantes** (6 pedestres + 5 policiais ≈ 500 mil) e a moto do Blender (156 mil). Veja `personagens/elenco/npc/README.md`.
- O passe de sombra do sol desenha de novo todas as malhas que projetam sombra dentro do raio (`sombraRaio`): Alto tinha 771 malhas / 873 mil triângulos. Raio menor (Médio 32 m, Alto 42 m) corta isso e deixa a sombra mais nítida.
- **Sombra refeita a cada 2 quadros = corpo "fantasma piscando" no Alto** (a sombra mostra a pose do quadro anterior) e custo alternando leve/pesado. Agora refaz a cada quadro enquanto algo se mexe e a cada 4 parado; o personagem do jogador não recebe a própria sombra (`receiveShadow = false`).
- O jogo desce a qualidade sozinho se ficar < 38 qps por ~6 s já no piso de resolução e, no Leve, passa a 30 qps fixos (`limiteQps`). Mexer na qualidade à mão dá 15 s de folga.
- Reduza triângulos de GLB com `gltf-transform` + `meshoptimizer` (`simplify`), **sem `prune`**. Não tem GPU aqui: valide pelo número de chamadas/triângulos e por fotos, e peça o FPS real no celular.

## Jogo: câmera, movimentação e minimapa (9/12)
- **Câmeras** (`camModo` 0/1/2, tecla V ou botão Câmera): 0 = 3ª pessoa, 1 = **1ª pessoa de verdade** (a pé: olho do personagem com balanço de passada, a cabeça é encolhida a zero no osso `head` para o olho não ficar dentro dela, arrastar olha para cima/baixo; veículo: olho do motorista/capô, arrastar olha ao redor até ~130°, volta sozinho ao soltar, tremor da pista e inclinação do carro; moto esconde a cabeça do piloto), 2 = aérea.
- **3ª pessoa dirigindo**: a câmera anda *colada* ao veículo (`camOff`, posição relativa) e só o giro/altura são suavizados. Antes seguia a posição em coordenadas do mundo com `lerp`, o que a deixava 4–6 m para trás em alta velocidade. O campo de visão abre de 56° a 70° com a velocidade, a câmera olha um pouco à frente e inclina para dentro da curva. De ré, só vira a câmera depois de 0,8 s seguidos (o quique de uma batida girava a câmera 180°).
- **Movimento**: o esterço volta ao centro mais rápido do que gira; balanço e arfagem do carro são suavizados (antes davam degraus); a pé o personagem acelera/freia em ~0,1 s (`jogador.acPe`) em vez de arrancar e parar seco.
- **Minimapa**: ruas claras com contorno escuro e faixa central amarela tracejada; cone de visão; **rota GPS pelas ruas** até o alvo (busca em largura nas células de rua `cidade.mapaInfo.RUA`; sem rua por perto vira linha reta), seta na borda quando o alvo está fora, distância em metros, nome do lugar (`#mm-zona`, pelo ponto de teleporte mais próximo). O alvo é: item da fase ativa → cena do refém → checkpoint. O desenho só é refeito se o jogador andou/girou (ou a cada 0,45 s): poupa celular.

## Jogo: voz dos NPCs, sirene, negociação com o bandido, carros de enfeite (10/12)
- **Sirene "que não parava"**: `missao.sireneProxima()` ligava o som da sirene a até 120 m da cena do refém, e quem escolhe o policial começa a ~116 m. Removido: a sirene só toca se o jogador (tecla L) ou uma viatura com sirene por perto a ligar. A sirene do jogador ainda assusta o bandido a menos de 90 m.
- **NPCs "não me ouvem"**: se o WebSocket do Gemini Live caía uma vez (rede do celular, ociosidade), a `SessaoGeminiLive` ficava com `ws=null, pronta=false, encerrada=false` e `_garantirSessaoLive` devolvia a sessão morta: o áudio do microfone era descartado para sempre. Agora `garantirConexao()` reabre com espera crescente (2,5 s × 2^falhas, máx. 30 s) e é chamado a cada quadro em que o NPC está no alcance. Sem chave do Gemini, o `ReconhecedorFala` (Web Speech do Chrome, pt-BR) transcreve o microfone e o NPC responde como se tivesse sido digitado.
- **Missão do refém, dois caminhos**: não existe mais "limite de aproximação" (antes chegar a 38 m do bandido o fazia atirar). Convencer: falar com o bandido (chat 💬, tecla K) e com os 5 policiais do cerco (dão dicas). `jogo/negociacao.js` mede a confiança por temas (calma, empatia, nome, família, garantia, saída, pedido, oferta), repetição vale menos (×0,45), ameaça/xingamento tira confiança e duas ameaças seguidas causam pânico. A rendição exige confiança 100 **e** ≥ 4 falas **e** ≥ 4 temas diferentes; no modo sem chave também vale a frase de rendição do bandido (confiança ≥ 45). A sniper continua valendo.
- **Condição de corrida na missão**: `desativar()` e `iniciar()` olhavam `this.bandido`, que existe antes de a carga acabar; clicar em Jogar cedo dava `this.pegaveis is not iterable` e **abortava o `aoJogar` inteiro** (a fase policial ficava sem missão). Agora usam `this.pronta`, que só vira true no fim de `carregar()`.
- **Armadilha de teste**: o jogador agora começa dentro da viatura; `irParaPos` não tira ele do carro (a posição é a do veículo). Nos testes escolha `sala.escolher('veic','nenhum')`.
- **Rendição por voz ficava muda**: `_rendicao()` removia o bandido da conversa na hora e o hook `ativo` só valia em `ativa`; a fala de rendição nunca saía. Agora ele fica na conversa até 12 s depois da rendição.
- **Carros de enfeite removidos** (pedido do dono: só ficam os carros que dá para usar): o trânsito da rodovia (20 carros) e os carros estacionados (modelos Kenney, sem colisor, não entra) ficam desligados em `cidade.js` (`CARROS_DE_ENFEITE`, religa com `?carrosenfeite`). Os sorteios continuam acontecendo, então o resto da cidade sai idêntico. Medido na rua central: **416 → 191 chamadas e 505 mil → 308 mil triângulos**. Ficam os 19 veículos dirigíveis (viatura, frota Kenney, frota do canal, motos, máquinas). Aviões do aeroporto e a viatura/ambulância do cerco da missão são cenário de história e ficaram.
- **Voz avançada do bandido (experimental, `jogo/voz_tts.js`, DESLIGADA por padrão; liga com `?tts`)**: duas etapas em vez do Gemini Live. (1) um modelo de texto responde em JSON `{fala, tom}` (tom em inglês); (2) o Gemini TTS fala e o PCM 24 kHz entra no canal espacial do NPC (`enfileirarPcm24k`: volume por distância, estéreo e boca). O jogo escolhe o tom base pela confiança (`tomBandido`) e o modelo refina por frase. Pânico fala direto, sem esperar o texto. Falhas caem na frase pronta + voz do navegador; 3 falhas seguidas pausam 1 min. Padrões: `gemini-2.5-flash` e `gemini-2.5-flash-preview-tts`; no 404/400 lista os modelos da conta; `?modelotexto=`, `?modelotts=`, `?vozbandido=` (Algenib), `?semtts`.
  - **O que deu errado no primeiro teste do dono** (10/12): (a) o TTS **lia a direção de voz em voz alta** ('Diga em português do Brasil que você está com raiva...'), porque ela vinha em português na mesma frase da fala; (b) a resposta era **cortada antes de sair**: o reconhecimento de voz do navegador (microfone) captava a voz do próprio bandido pelo alto-falante e a tratava como fala do jogador, o que cancelava a resposta; (c) o `[Estado emocional: ...]` que eu juntava ao prefixo também ia para o Gemini Live, que pode lê-lo. Correções: prompt em formato 'DIRECTOR'S NOTES / TRANSCRIPT' com a direção em inglês; **guarda de duração** (áudio > fala/9 + 2 s = leu a instrução: refaz só com o texto, que nunca lê instrução); enquanto o NPC pensa ou fala (+0,9 s) o que o reconhecimento capta é descartado e os pedaços de uma frase são juntados (1,1 s); o Live recebe só `[Confiança X%]`.
  - **Só foi testado com a API simulada** (pedidos, tom, planos B, guarda de duração, eco, rendição). Falta ouvir com a chave real: a qualidade do tom e a demora (2 chamadas por fala, ~3–6 s contra ~1 s do Live) só dá para julgar no celular. Se o TTS continuar lendo a direção mesmo com a guarda, o caminho é tirar o tom e deixar só a voz fixa.

### Atuação das vozes e tela cheia no celular (10/12)
- **Gemini TTS descartado no bandido:** demora 3 a 6 s por fala e falha muito; quando falha cai na voz do navegador. Fica o Gemini Live (o TTS só liga com `?tts`).
- **Atuação:** `ATUACAO_VOZ` (em `npcs_ia.js`) entra no fim da instrução de TODO NPC de IA: ficar no papel, emoção na voz (ritmo, respiração, volume), português coloquial, interjeições, nada de fala de atendente, não ler colchetes nem dizer a emoção em palavras. O bandido e os policiais têm ainda um "como você soa" próprio em `negociacao.js`.
- **Tela cheia:** no emulador os botões funcionam; no celular real o canto superior direito (borda arredondada, câmera, faixa que puxa a barra do sistema) engole o toque. Em tela cheia o `body` ganha `tela-cheia` e o `#hud-dir` desce e entra (≥18 px do topo, ≥30 px da direita), com botões maiores.

### PWA do jogo (10/12)
- `manifest.webmanifest` e `sw.js` ficam na raiz (escopo `/`); ícones e capa em `jogo/pwa/`. O app abre em tela cheia, deitado (`orientation: landscape`).
- `jogo/pwa.js` é script comum no `<head>` (pega o `beforeinstallprompt` antes do jogo carregar) e liga os botões `.btn-instalar` (tela de carregamento e sala). No iPhone o botão mostra o passo a passo (Compartilhar → Adicionar à Tela de Início). `?semsw` desliga o service worker.
- Service worker: código (HTML/JS) vem da rede primeiro, cache só offline; modelos, imagens, sons e o Three.js do CDN vêm do cache primeiro. **Ao trocar um GLB ou imagem mantendo o nome, suba `VERSAO` em `sw.js`**, senão quem instalou continua com o arquivo velho. MP4 e pedidos com `Range` não passam pelo cache.

### Monstro do lado escuro da Lua e a história do portal (10/12)
- **Mapa de normais em projeção de caixa** sobre malha de voxel decimada faz **manchas poligonais** claras e escuras na pele (confirmado: as manchas ficam mesmo sem o pelo e somem sem o mapa). `smart_project` com mapa de normais deixou uma "cratera" preta numa ilha degenerada. Ficou só textura de cor.
- **Máscaras de cor** (pelo, rosto, peito) com as normais **suavizadas**; as do voxel são ruidosas. Ruído de cor de alta frequência na malha decimada também vira mancha poligonal.
- **Pelo com direção única** forma redemoinhos (bola cabeluda): onde o fluxo fica paralelo à normal, os cartões ficam em pé; senão sobra careca.
- **Guelras por raio lateral** caíram nos ombros (o raio bate primeiro no deltoide): usar `bvh.find_nearest` a partir de pontos do pescoço.
- **Clonar uma cena glTF escondida copia `visible = false`**: a arma do pedestal sumia porque foi clonada depois de `arma.visible = false`. Clonar antes de esconder (ou ligar o clone).
- **Trocar de ambiente esconde tudo o que está na cena**: `ambienteLua(true)` e `ambienteMarteSolo(true)` escondem todo filho visível da cena que não está na lista `manter`. Módulos novos precisam religar a própria raiz depois da troca (a história faz `raiz.visible = true` todo quadro e controla os subgrupos).
- **`marte.encerrar()` tira a classe `em-cine` do body** (vem de `ambienteLua(false)`): a cena que atravessa uma troca de ambiente precisa repor a classe, senão o HUD de Marte aparece por cima das tarjas.
- **Luz invisível não conta**: `light.visible = false` tira a luz do cálculo dos shaders (a lanterna do lado escuro só existe lá; na cidade não pesa).
- Teste da história: `index.html?direto&semmissao&qualidade=leve&portal`, `__jogo.irParaMarte()`, `supMarte.pularDescida()`, `supMarte.pularCutscenePouso()`, depois `__jogo.historia` (`disparar()`, `pularCine()`, `esgotar()`, `info()`); E de verdade com `keyboard.press('KeyE')`.


## Levar modelos do jogo (Three.js) para o Blender
- **`COLOR_0` muda a cor no Blender:** o Three.js ignora a cor de vértice quando `material.vertexColors` é falso; o importador do Blender multiplica assim mesmo e o carro saía azul-escuro. Remover o atributo na exportação.
- **Pintura feita em `onBeforeCompile` não vai no GLB** (viatura P71, projeção triplanar): na exportação ela é refeita em 3 malhas (lado, topo, frente) com UV e textura comuns.
- **Contorno de desenho (casca invertida)** cobre o personagem no Cycles: não exportar as malhas `Contorno`.
- **Cycles sem placa de vídeo:** com redução de ruído, 26 amostras bastam para fundo e cartão. Com 96, cada imagem de 1600×900 passava de 10 minutos.
- **Arte com texto por cima:** `camera.data.shift_x/shift_y` leva o assunto para a direita e para cima sem mudar a perspectiva.

## Corrida entre carregamentos
- Trocar de personagem baixa o GLB em segundo plano. Se o jogador toca no que **já estava ativo**, nada é baixado, e o pedido anterior terminava depois e trocava o herói pelo errado. Todo toque precisa invalidar o pedido anterior (`pedidoPers`), mesmo quando não há nada para baixar.
- **`modo-touch` precisa valer em celular de verdade:** a classe só era ligada com `?touch`; no aparelho real os ajustes `body.modo-touch …` não valiam (lista do cachorro embaixo do direcional, botões "mais"). Agora liga também com `matchMedia('(pointer: coarse)')`. Ao testar tela de celular, use `hasTouch/isMobile` do Playwright **sem** `?touch`, para ver o que a pessoa vê.
- **Perfil leve escurece:** sem `scene.environment` nem luz de preenchimento, compensar na força do hemisfério e do sol (custo zero), em vez de ligar efeitos.
- **Letreiros criados em código não vão no GLB da cidade:** ao renderizar no Blender, recriar (ver `placa_escola` em `jogo/sala/arte/criar_artes.py`).
- **Teste por script:** abrir o jogo leva ~40 s sem GPU; reaproveitar um navegador para vários personagens e rodar em segundo plano, nunca abrir um por personagem.
- **Arte da sala sem cortar o assunto:** `cover` corta teto e cabeça em celular comprido (o do dono é 2,17:1). Personagem, veículo e lugar mostram a arte 16:9 inteira, encostada à direita, com a própria arte desfocada (`.sf-tras`) atrás do texto; só os mapas usam `cover`. Conferir sempre **todas** as opções em 890×411, 412×890 e 1366×768, não só uma por aba.

## 10 nascimentos (23/12)
- **Mostrar um lugar real sem filmagem:** baixar o relevo (`s3.amazonaws.com/elevation-tiles-prod/terrarium/z/x/y.png`) e o satélite (`tiles.maps.eox.at`, camada `s2cloudless_3857`, a de 2016, CC BY 4.0) e voar por cima em Three.js. Subtrair a névoa azul, multiplicar por amarelo claro e dar ganho; ilha pequena precisa separar terra de mar pela cor. Árvores procedurais vistas de cima ficam com cara de brócolis.
- **Amazônia e outros vistos do espaço:** `images-api.nasa.gov` (domínio público) tem fotos de astronauta em alta.
- **Fontes de mídia neste servidor:** Coverr, iNaturalist (1 pedido por segundo) e NASA funcionam; Pexels, Pixabay e Unsplash recusam; Wikimedia, Openverse e Mixkit limitam por horas. Insistir em laço só prolonga o bloqueio.
- **Plano fantasma com fundo de textura:** o passe de oclusão (GTAO) desenha o fundo como um quadrado na origem. Zerar `scene.background` só durante o passe (`dez_nascimentos/js/base3d.js`).
- **`core/render.js` pula quadros que já existem:** para refazer uma cena, mover a pasta antiga antes. A opção `so` renderiza só os quadros que a edição usa (`usados.py`).
- **Conferir cada cena 3D em folha de contato antes do render final:** foi assim que apareceram o tubarão de barriga para cima, o rabo atravessando a parede do útero e a mordida que não encostava no dedo. Para uma ação de contato (mordida, toque, corte), fotografar o instante exato, não só 4 quadros espalhados.
- **Tempos do vídeo de 9min49 (17.676 quadros, 1080p):** render da edição 33 min com 4 processos, encode 19 min, arquivo de 341 MiB a 4600k.
- **world-atlas:** a Austrália (id 036) vem em dois pedaços; juntar com `addPath`.
- **`THREE.Sprite` escurece um retângulo no passe de oclusão (GTAO):** aparece como uma linha reta na neblina. Usar `placa(material)` de `cinco_casos/js/util3d.js` (malha virada para a câmera com `isLine = true`, que pula o passe).
- **Marca no chão (pegada, mancha) quase da cor do chão some:** usar `MeshBasicMaterial` escuro, translúcido, `depthWrite: false`, 1 cm acima do chão e `isLine = true`.
- **Three 0.160 não tem `scene.environmentIntensity`:** multiplicar `envMapIntensity` dos materiais depois de criar a cena (`cinco_casos/js/base3d.js`).
- **Roupa sob medida:** touca, chapéu e saia feitos com medidas fixas flutuam em alguns atores. Ler os vértices da cabeça (`getVertexPosition`) e construir o tecido por cima (`touca()` em `cinco_casos/js/epoca.js`).
- **`ParadoPro` tem pernas abertas de luta:** para gente em pé normal, `P.emPe(t, ±1)`.

## Movimento fluido (cinco_casos, 24/12)
- **Assar e tratar:** como os quadros saem fora de ordem, molas e trava dos pés não podem depender do quadro anterior. `fluido.js` toca a cena toda antes (60 poses/s), trata a trilha inteira e só depois renderiza.
- **Giro acima de 90° vira o boneco:** ao copiar um quaternion, o Euler XYZ vira (π, y, π); mudar só `rotation.y` depois inverte o corpo quadro sim, quadro não. Usar `grupo.rotation.reorder('YXZ')`.
- **Ombro encolhido na captura:** a clavícula da CMU sobe demais neste esqueleto; deixá-la no repouso (`SEM_OMBRO`).
- **Captura com olhar no chão ou cabeça tombada:** medir para onde a cabeça aponta e corrigir (`P.nivelar(k, alvo)` em `cinco_casos/js/gente.js`), nunca somar um ângulo fixo. A espera 113_21 tomba a cabeça até 30°: usar a 77_02.
- **Antes e depois de verdade:** guardar os quadros antigos (`midia/_velho`); `?mov=0` só desliga o acabamento, não volta às poses antigas.
- **Bicho de malha única sem esqueleto:** dobrar o pescoço no shader (`onBeforeCompile`, também no material de sombra); ver `boi()` em `cinco_casos/js/epoca.js`.

## Edição presa às palavras do roteiro (cinco_casos)
- Planos, títulos, efeitos e trilha usam **âncoras** (pedaço da frase), procuradas em ordem no roteiro. Dá para montar o vídeo inteiro antes da narração, com tempo estimado, e depois encaixar na transcrição com `difflib`. Modelo: `videos/cinco_casos/linha.py` + `planos.py`.
- `gravura.py` transforma um quadro 3D ou foto livre em gravura antiga: três famílias de linhas que engrossam no escuro. Fica muito convincente e resolve quando não há imagem de época com licença.
- Gravação com estalos (fogo, chuva) nivelada por RMS estoura no pico: passar por `tanh` antes de somar.

## Sobrevoo com satélite sem borrão (5 casos)
- O satélite tem 10 m por ponto: a câmera baixa mostra borrão. Em `cinco_casos/js/cen.js`: `detalhar(T, 'rocha' | 'campo')` põe estrias, grão e relevo fino por shader; `mata(T, { area, corte, pinho })` planta 100 mil copas onde a foto é verde-escura.
- **Memória:** cada página 3D pesada usa de 1 a 2 GB. Com a fila de 3 trabalhadores rodando, abrir no máximo UMA foto de teste por vez; duas mataram um render (15 GB no total).
- **Fila calada:** conferir sempre `grep -l ERRO r_*.log` e contar os quadros usados; uma cena com erro de código passa em 10 s sem avisar.

## Humano realista em Cycles (`personagens/realistas/humano_cine.py`)
- **O que tira a cara de boneco, em ordem de efeito:** luz de um ambiente real (HDRI de quarto) no lugar de estúdio liso; olho com íris em alta resolução, córnea que reflete e olhar apontado para a câmera; camiseta simulada como tecido (dobras); cabelo em curvas com mechas que se juntam na ponta; pele com mapa de sangue, poros em relevo e penugem de 1 a 2 mm; cabeça um pouco inclinada.
- **Tecido:** simular a malha com 1 subdivisão (4,7 mil vértices, uns 50 s) e alisar depois. Com 2 subdivisões passa de 75 s sem terminar. O corpo precisa continuar inteiro sob a manga (`bracos_inteiros` na ficha), senão aparece um vão preto.
- **Reflexo do olho:** baixar o brilho da córnea para salvar a cor da íris deixa o olhar morto. Corrigir a cor na textura, não o reflexo.
- **Memória:** cada render do Davi usa uns 3,5 GB. Junto com uma cena de 8 crianças do Three.js estourou os 16 GB e derrubou duas cenas da fila.
- **Rosto:** cantos da boca acima de 0,5, sobrancelha baixa e cabeça inclinada para a frente = cara de vilão. Usar os `ROSTOS` prontos (calmo, simpatico, sono, surpreso) e cabeça nivelada. Cílios de baixo saem (ar de palhaço).
- **Olhar:** mirar 3 vezes além da câmera. Mirar exatamente nela, de perto, deixa a pessoa vesga.
- **Mãos soltas:** `mao_solta` gira antebraço e punho até a palma ficar para a coxa e o polegar para a frente. Sem isso o polegar aponta para o corpo e, na foto, parece furar a camiseta mesmo com folga medida: conferir também com zoom.
- **Olhos:** abrir 6 graus para fora em cada olho; o centro da íris precisa ficar no meio da abertura.
- **Braços:** dois lados em poses diferentes e folga medida contra a roupa já simulada (mudar a pose refaz a camiseta, então medir de novo).
- **Conferir que a etapa anterior gravou o arquivo** antes de renderizar: a prévia pode sair do modelo velho sem dar erro.

## Vídeo longo: emendar as etapas (5 casos, 24/12/2026)
- Um só script espera as cenas 3D, refaz as que faltarem (com 2 trabalhadores), renderiza a edição e junta com o som. Assim não há tempo parado entre etapas.
- **Tempos medidos sem nada pesado ao lado:** 16.654 quadros da edição em 37 min (4 trabalhadores) e montagem em 24 min.
- Teste de outro projeto em paralelo atrasa a entrega e pode derrubar cenas por falta de memória: esperar o vídeo sair.

## Ator de cinema, quarto e terror em Blender Cycles (7 dias sem dormir, 25/12/2026)
- **Onde está:** ator `biblioteca3d/personagens/realistas/ator.py` (monta) + `atuar.py` (atua, veste, confere, renderiza); quarto `sete_dias_sem_dormir/blender/quarto.py`; cenas em `cenas_*.py` com `estudio.py` (luz, porta, relógio, câmera, presença) e `poses.py` (sentar, mãos na cama, câmera em volta do rosto).
- **Roupa:** uma simulação por vez, com `-t 4` (212 quadros em 4 a 5 min). Pinos macios, axila fora da colisão, folga nas costas, `shrink_max` ≥ `shrink_min`. O `vestir` termina com `ROUPA OK` ou `ROUPA FALHA`: não renderizar com falha.
- **Peças soltas** (camiseta, olhos, dentes) precisam andar junto quando o ator muda de lugar: guardar a matriz de quem não tem pai antes de mover o esqueleto. Sem isso o corpo parece sumir por trás da roupa.
- **Câmera no rosto:** nunca chutar a altura. `poses.olhos(A, L, pose, t)` dá o ponto entre os olhos no segundo t; câmera e foco saem dele.
- **Cabeça:** em `poses.corpo`, `baixa` é para onde o rosto aponta no mundo. A inclinação do tronco é compensada sozinha.
- **Olhar de lado:** passando de 60 a 70 graus para longe da câmera a íris some e parece defeito. Girar a cabeça primeiro, depois só deslizar os olhos.
- **Canto escuro só funciona se a câmera e o ator enxergam por dentro dele:** medir o ângulo entre as duas quinas que formam o vão antes de pôr alguma coisa lá.
- **Terror que o dono pediu ("inserções que causam sentimentos"):** a coisa chega mais perto a cada dia (jardim, corredor, atrás dele, frente a frente). Só nas cenas da simulação, nunca nas de estudo real. Sem sangue. Mostrar pouco: porta que abre sozinha, luz que falha, dois pontos que piscam. O susto é a imagem parada que muda, não o grito.
- **Som do terror:** o zumbido do aparelho ligado no fundo e, na hora, ele morre (`desce` em `som/teste.py`). Porta rangendo a 0,42x vira osso torcendo. Respiração a 0,5x, com eco de corredor, vira bicho.
- **Memória:** os meus comandos têm 13,4 GB no total e cada Blender com o quarto e o ator usa de 4 a 5 GB. Máximo de DOIS ao mesmo tempo; o terceiro derruba um deles sem avisar (`dmesg | grep Killed`). Foto de teste durante um render só com `echo 1000 > /proc/self/oom_score_adj` antes, e mesmo assim pode levar outro junto.
- **Testar o caderno do Colab numa cópia limpa** (mesmo `git clone` do caderno, pasta vazia). Pegou um defeito invisível aqui: a pasta das gravações de som não existia lá e o vídeo sairia mudo.
- **Render que "treme" ou "pisca" (o dono viu na prévia do dia 3):** não é o boneco. A limpeza de ruído do Blender trabalha quadro por quadro; com 8 raios ela inventa a pele, o cabelo e a parede um pouco diferentes a cada vez. Medido no rosto, já descontado o movimento: 8 raios = 1,92; 64 raios = 1,14; 192 raios = 0,94; 64 raios + `videos/core/estabiliza.py` = 0,71. **Prévia que vai para o dono passa SEMPRE pelo `estabiliza.py`** (`--vizinhos 6 --forca 2.4 --passes 2` para rascunho de 8 raios; `--vizinhos 4 --forca 1.6` no final). O `roda.py` do Colab já faz isso sozinho.
- **`estabiliza.py`:** alinha os quadros vizinhos por fluxo óptico e soma só o que casa. O `estudio.py` grava `planos_<cena>.json` com os cortes e os trechos de luz que falha, que não podem ser misturados. OpenCV com `fork` trava: usar `spawn`.
- **Desfoque de movimento + corte de câmera:** o primeiro quadro do plano novo saía com fantasma do plano velho. `motion_blur_position = 'START'` resolve.
- **Movimento de gente de verdade:** `mocap/bvh2npz.py` converte captura da CMU em `mocap/giro/*.npz` e `captura.py` aplica no ator (`tronco` menor que 1 tira a inclinação exagerada, mantendo o giro).
- **Clone enxuto para o Colab:** `--filter=blob:none --no-checkout` + `sparse-checkout` só com as pastas da cena: 5 segundos.

## Narração: cortar de ouvido fechado (5 casos e 7 dias)
- O Whisper **esconde frase recomeçada e palavra dobrada**. Depois do corte, conferir com um modelo literal (wav2vec2 português em ONNX) e comparar os dois textos.
- `sem_pausas` tira as pausas sem acelerar a voz. Cena que precisa respirar ganha tempo com ação e som próprios, nunca com silêncio parado (regra do dono).

## 25/12: cena do Blender no Three.js com cara de cinema ("7 dias sem dormir")
- **Decisão do dono:** se passar de 2 h de render, Three.js aqui. Medido na L4 do Colab: 26 s por quadro (Cycles, 1080p, 192 amostras) = 94 h e 161 unidades para 9 min. Na mesma cena, Eevee aqui: 46 a 53 s a 640x360, com a pele manchada. Motor novo em Three.js: 3,8 s a 1080p (o 1º quadro leva uns 13 s).
- **A ponte** é `videos/sete_dias_sem_dormir/blender/leva.py`: abre a cena montada no Blender e grava quarto (.glb), malha do ator já deformada, fios, câmera, luzes, objetos e relógio por quadro. A atuação e a simulação de pano são aproveitadas inteiras (uns 2 s por quadro de exportação).
- **O motor** é `three/js/filme.js` + `three/js/ator.js`; texturas da pele e da camiseta saem de `blender/assa_ator.py`.
- Cabelo: fio opaco com largura mínima em pixels. `alphaToCoverage` com o mesmo alfa em todos os fios dá a mesma máscara e o cabelo fica transparente. Fio fino (cílio, sobrancelha): sortear quais aparecem em vez de alfa.
- A sombra do cabelo na testa vem pronta por vértice (contagem de fios em cubinhos de 4 mm): o mapa de sombra não tem resolução para isso.
- glTF: usar `export_current_frame=True`, senão a porta animada sai fechada. Metade do tempo do quadro é mapa de sombra: usar poucos focos.

## 25/12: motor RAIO, luz por raios no processador, sem placa de vídeo ("7 dias sem dormir")
Guia de uso em `videos/biblioteca3d/raio/README.md`. Imagem quase igual à do Cycles (erro médio de cor 7 em 255) em uns 4 a 5 s por quadro Full HD aqui, contra 26 s na L4.
- **Memória entre quadros:** guardar o quadro limpo e buscar cada ponto onde ele estava no quadro anterior (a posição vem da própria malha, não de fluxo óptico). Oscila menos que o Cycles com 192 amostras. **Limpar antes de somar**; somar antes deixa grão que a limpeza toma por textura.
- **Amostra onde precisa:** um raio de reconhecimento por ponto; fio, olho e contorno ganham 3 a 12 vezes mais amostras.
- **Luz rebatida guardada por lâmpada** (cubos de 8 cm): abajur pode falhar sem refazer a conta. Só refazer quando algo grande anda.
- **Relevo na pele:** a luz que atravessa a pele também precisa receber o relevo da superfície, senão poros e rugas somem.

## 25/12: rosto que aguenta close (`personagens/realistas/rosto_fino.py`)
Nitidez alta mostra defeito que o ruído escondia. Conferir sempre com `blender/cenas_rosto.py` (8 emoções, frente e lado).
- **Vala entre a maçã do rosto e a orelha** (embaixo da costeleta) dá cara de magro. Preencher com a superfície mais lisa entre as duas (bilaplaciano com a borda presa).
- **Pálpebra tem duas beiradas.** Os alvos do MakeHuman só movem a de fora; cílio e borda úmida presos na de dentro ficam parados na piscada. Copiar o movimento de fora para dentro.
- **Cílio gira com a pálpebra em volta do olho**, não com o triângulo.
- **Alvos de sobrancelha do MakeHuman mexem só uns 30 a 50 pontos.** Trocar por campos largos (testa, sobrancelha e bochecha juntas).
- **Sorriso levanta a bochecha**; dobras da pele ficam num mapa de 4 canais e acendem com a expressão (`blender/rugas.py`).
- **Rosto parado não existe:** `Ator.vida` põe movimento mínimo e um lado diferente do outro.
- Sobrancelha cheia não é dobrar os fios (vira borrão pintado): é tirar as falhas, escolhendo mais fio onde há menos.

## 25/12: mãos e pele que não abre
- **Mão fechada:** dobrar 64/92/16 graus (base, meio, ponta). Dobrar demais a ponta (50) enterra o dedo na palma e ele vira toco. O polegar vai por direção (`pol`), deitado por cima dos dedos, e o mindinho precisa girar uns 13 graus para dentro (`junta`). Conferir com `blender/cenas_maos.py` (palma, costas e lado).
- **Fenda no pulso:** modelo vindo de GLB repete pontos na emenda da textura e a suavização abre a pele. Soldar a malha antes (`leva.py`), nunca pelo modificador Weld, que muda a quantidade de pontos quando o olho fecha.
- **Ajuste leve do RAIO:** 1280x720 com `MF=3` e ampliado: 1,6 a 1,9 s por quadro, quase igual ao Full HD de 5 s.

## 25/12: fechar um filme longo em 3D ("7 dias sem dormir", 84 cenas, 9min03)
- **Conferir o arquivo montado, não só os quadros.** A montagem estragou a cor sem ninguém ver: vinheta `PI/7` somada a `contrast=1.04` escureceu os cantos em 30% e amarelou. Usar `vignette=PI/12`, contraste até 1.02 e gravar a cor como **bt709** (`scale=out_color_matrix=bt709` + `-colorspace bt709 -color_primaries bt709 -color_trc bt709`), senão o player adivinha.
- **Achar cena parada por programa:** `freezedetect=n=0.0008:d=1` e `blackdetect` no arquivo final. O aviso de "cenas incompletas" do `edita.py` é erro, não detalhe: faltavam 69 quadros numa cena de duas tomadas.
- **Caneta na mão** (`blender/cenas_mesa.py`, `pega_caneta`): a caneta passa pelas pontas do polegar e do indicador e descansa no vão entre os dois; a mão se ajusta para a ponta cair no papel. Prender a caneta no pulso ou na palma sempre atravessa.
- **Braço que encosta no corpo:** a camiseta simulada sobe por cima do braço. Afastar o braço (cotovelo para a frente e para fora) antes de simular, em vez de corrigir o pano.
- **Envio:** limite de 400 MiB. Filme de 9 min em 1080p24 cabe com `-crf 18 -maxrate 5600k` e áudio de 256k (400 MB).

## Motor RAIO ao ar livre (dezembro de 2026)
- **O céu precisa clarear direto.** `olha()` devolvia zero quando o raio difuso escapava para o céu; a luz só chegava depois de rebater, então a sombra ficava escura e pegava a cor do chão (pele verde na quadra). Com `CEUR = 1` (o `E.AJUSTE.append(1)` das cenas de rua) o céu agora clareia direto. Quarto fechado não muda.
- Nunca pôr comentário `//` no meio das linhas compridas do `raio.cpp`: ele desliga o resto da linha. Sinal do erro: `rebatida 0` no fim do quadro.
- Céus nossos em `videos/sozinho_no_mundo/blender/ceus.py`: `temporal` (nublado) e `vialactea` (mapa da NASA girado para São Paulo, 4K). O preparador só reduz os outros céus.
- Material com nome `luz_*` ou `tela_*` brilha sozinho (olho da onça, vidro da lanterna, lua, estrela). Para piscar, animar a escala do objeto.
- Cena no telhado: descer o cenário inteiro (`telhado()` em `cenas_telhado.py`) em vez de subir o ator; roupa e pose esperam o chão em z = 0. Chamar `view_layer.update()` antes de multiplicar `matrix_world`.
- `Captura(...).ciclo()` repete a passada sem emenda (corrida, caminhada). `frente=` corrige a captura que não anda para onde o quadril aponta (comparar rumo do deslocamento com a frente do quadril).


## Fiscal automático das cenas (pedido do dono: "você tem que notar sem depender que eu fale")
- **Rodar `videos/sozinho_no_mundo/blender/fiscal.py -- <cena>` em TODA cena antes de mostrar ou renderizar** (5 s por cena, sem simular pano). Acusa: olho sem íris, mão/pé/cabeça dentro de objeto, braço dentro do tronco e câmera enterrada. Conferir também a imagem: o fiscal não julga beleza.
- Prova feita: com `SEM_LIMITE=1` ele acusa o "olho branco" (íris 0% visível) nas cenas em que o dono viu o defeito.
- **Olho branco:** o alvo do olhar ficava alto ou de lado demais e a íris sumia na pálpebra. `leva.py` agora limita o giro (28° para o lado, 9° para cima, 24° para baixo) e desce o olho quando a pálpebra cai. A direção da cabeça é `arm.matrix_world @ pose @ rest⁻¹`; multiplicar ainda pela inversa do mundo desfaz o giro do ator.
- **Mão em algo grosso** (garrafa, r = 3,3 cm): `agarra(..., raio=.034)` usa a pose `GARRAFA`, medida com os ossos dele.
- **Pés na escada:** o tornozelo vai 4 cm atrás do meio do degrau, senão o bico do calçado entra no degrau de cima.
- **Cenas de filmes diferentes com o mesmo nome:** vence a pasta em `CENAS`. O pano do pijama é guardado com o nome + um resumo da pose, então mudar a pose recalcula sozinho.

## Filme longo com história: "Sozinho no mundo" (dezembro de 2026, 153 cenas, 15min56)
- **Vão preto no canto do olho:** só aparece em close de lado. A pálpebra do modelo tem 4 mm de fundura e o globo não chega até ela. `biblioteca3d/personagens/realistas/canto_olho.py` põe um fundo de esclera parado atrás das pálpebras (`olhoD_f`, `olhoE_f`). Para achar que peça está atrás de uma mancha, lançar raios da câmera com `scene.ray_cast` e imprimir o nome do objeto.
- **Todo ator nasce olhando para `giro`:** para mudar de costas para de frente, criar outra cena; pose não vira o corpo inteiro.
- **Fila final em dois processos:** um exporta (Blender) e outro calcula a luz (RAIO), com no máximo 10 cenas de folga; apaga a exportação quando a cena fecha e continua de onde parou. Antes de soltar a fila, ampliar um quadro pronto de CADA tipo de plano, principalmente os closes.
- **Edição e som em dois scripts:** `edita.py` (imagem, títulos, selo VIDA REAL com fonte, contador de dia) e `som.py` (ambientes, efeitos, música por emoção). Os dois acham o instante pela palavra falada (`palavras.json`), nunca por tempo escrito à mão.
- **Som de verdade:** BigSoundBank (`https://bigsoundbank.com/search?q=…`), FSD50K/Freesound para voz humana (licença por arquivo) e Scott Buckley para música de cinema (CC BY 4.0, crédito obrigatório). Silêncio antes do susto vale mais que volume. Voz -16 LUFS, efeitos perto de -31, música perto de -37.
- **Miniatura:** `blender/cenas_miniatura.py` (duas fotos) + `miniatura.py` (acabamento e título). Conferir reduzida a 246 px e deixar livre o canto de baixo à direita.

### Mãos, roupa e fila (lições do "Sozinho no mundo", 26/12)
- **O contêiner para quando a resposta termina.** Render em segundo plano morre com ele. Enquanto houver fila, manter o trabalho andando na mesma vez; se cair, jogar fora os 2 últimos quadros da cena interrompida (o RAIO pula os que já existem) e soltar a fila de novo. Depois, apagar os `PRONTO` que sobraram em cenas já feitas: eles contam como folga e travam a exportação.
- **Mão é o que mais dá errado, e o dono sempre vê.** Fazer uma folha só de recortes ampliados das mãos de TODO personagem em cena, antes da fila final. Defeitos que se repetiram: dedos dentro da calça (mão no joelho), punho dobrado demais segurando lanterna, mão solta no ar acima do apoio, mão que não chega ao objeto.
- **Objeto fino (caneta):** é a mão que define o ângulo do objeto, não o contrário. **Lanterna:** só segura quem tem motivo; se atrapalha a ação, as duas mãos vão para o apoio.
- **Capacete:** a alça vinha dentro do queixo. `roupas.capacete` empurra a alça para fora da pele. Atenção: o `corpo` tem a origem a 82 cm do chão, então medir distância até a pele exige `matrix_world`.
- **Boca aberta de perto mostra dente picotado:** em close, `boca` até 0,08. Mais que isso, só em plano médio.
- **Corte dentro da cena:** o primeiro quadro depois do corte sai misturado com o anterior. `cortes.json` lista esses quadros e `edita.py` troca pelo seguinte.
- **Caça ao quadro estragado:** comparar cada quadro com o anterior e o seguinte; valor alto pode ser movimento rápido de verdade (galinha bicando, página virando), então olhar antes de refazer.
- **Título nunca em cima do que a pessoa precisa ler** (bilhete, relógio). Ver o filme montado inteiro em folhas de miniaturas pega isso rápido.
- **Só um trabalho pesado extra por vez** ao lado da fila (4 núcleos, 16 GB).
- **Foto panorâmica como cenário 3D (Marte, 26/12):** projetar o panorama a partir do ponto e da altura (2 m) da câmera do robô num chão plano, com parede e céu ao longe, dá chão real nítido (64 pontos por grau) por quase nada de render. A câmera virtual fica perto desse ponto e entre 1,1 e 1,5 m de altura: mais baixo que isso, as pedras da foto achatam. O sol do 3D segue a sombra das pedras da foto.
- **ShadowMaterial tapa o que vem depois:** pôr `depthWrite: false`, senão pegadas e decalques logo acima do chão somem.
- **Roupa grossa sem costurar:** soma lisa de cápsulas em volta dos ossos (campo de distância) + marching cubes dá traje fechado, com gomos nas juntas, em 10 s (`traje_espacial/malha.py`).
- **Olho com branco embaixo parece susto:** baixar o olhar uns 0,1 rad com `criarOlhar` resolve; não usar `eye-opened-up` em close.
- **Planeta sem malha (26/12/2026):** para Terra e Marte vistos do espaço, calcular raio contra esfera num triângulo que cobre a tela (`marte_volta/js/planeta.js`) dá borda perfeita e ar de verdade por ~0,2 s por quadro em 960x540; malha + textura serrilha na borda. O triângulo fica na profundidade 1 e é desenhado depois da nave, que o tapa de graça.
- **Nuvens reais:** a mesma Terra da Nasa com nuvens menos a sem nuvens (SVS 3615) devolve só as nuvens. O mosaico de Marte da Viking tem cor reforçada (manchas azuis): recolorir pelo brilho.
- **`.exr` da Nasa (DWA):** o OpenCV não abre; o Blender abre e salva em `.npy` (`marte_volta/exr_npy.py`).
- **Objeto no RAIO + fundo no Three.js (26/12, nave de Marte)**: o RAIO ilumina só a nave (`SEM_FUNDO=1 LINEAR=1`, planeta como céu para refletir) e o Three.js desenha planeta e estrelas com a silhueta em preto; as duas luzes cruas são somadas antes da cor final. 0,75 s por quadro em 1080p, com sombra e reflexo de verdade. A máscara preta tem de ser `DoubleSide`, senão tampa virada para dentro fica transparente.
- **Som de cena espacial (26/12)**: duas versões reprovadas pelo dono: (1) só zumbido e motor abafado; (2) orquestra "Titan" com gravações reais esticadas e filtradas. O que fazer: efeitos prontos e nítidos em velocidade normal (whoosh, foguete, impacto, nave passando; Mixkit), cada um com o PICO cravado no movimento, e mandar a cena com várias trilhas numeradas para ele escolher. Celular não toca abaixo de ~200 Hz: conferir a energia de 420 Hz a 9 kHz. Ao comparar trilhas, medir se a música aparece sob os efeitos (senão todas soam iguais).

## Visual de cinema no jogo (esquina "Tempo parado", 26/12)
- Arquivos: `jogo/esquina.js` (controle, câmera, poderes, tela), `esquina_mundo.js` (rua), `esquina_vista.js` (céu, chão molhado, brilho), `esquina_som.js`. Abre direto com `?esquina`.
- **O mundo é função do relógio T:** posição de carro, pessoa, caco, fogo e chuva é calculada de T, nunca acumulada. Parar = não mexer em T; voltar = diminuir T. O som segue junto (`playbackRate` = velocidade do relógio; para trás usa o áudio invertido).
- **O que mais mudou a cara:** reflexo de verdade no asfalto (segunda câmera embaixo do chão, borrada na vertical), janela que decide sozinha se está acesa, brilho em 6 níveis, curva ACES e fogo com tufos calculados em volume (`jogo/esquina/gerar_tufos.py`). Com sombra só em volta do herói.
- A matriz ACES no GLSL é `mat3(...) * x`; ao contrário a imagem fica verde e rosa. `pow` de número negativo vira ponto preto: usar `max(0.0, ...)`.
- Teste rápido sem carregar a cidade: página só com a `Esquina` (modelo em `t_esq.js`: T, par, posição e câmera por argumento).

## Filme longo misto: montagem e revisão (Marte, 26/12/2026)
- **Montar em blocos** (`marte_volta/monta.js`): 45 blocos de 12 s, cada um só começa quando os quadros das cenas dele existem. Corrigir uma cena = apagar só os blocos dela (12 s cada, não o filme inteiro).
- **Conferir o tamanho das cenas antes** (`planos.py` avisa `CURTA`): cena com menos quadros do que o plano pede deixa o bloco esperando para sempre, sem erro na tela.
- **Fila que espera outra com `pgrep -f nome` pode achar a si mesma** e nunca começar: esperar por arquivo de marca (`.luz`), não por nome de processo. O mesmo vale para `pkill -f`, que mata o próprio comando.
- **Revisar com uma folha do filme inteiro (1 quadro a cada 1,5 s com o tempo escrito):** foi ela que mostrou o canto preto de uma foto, a Terra na janela na chegada a Marte e duas naves sobrepostas.
- **Tremida de lançamento:** gerar a cena tremendo pouco. Se passou do ponto, `estabiliza` por tomada tira o excesso sem renderizar de novo.
- **Mão perto da câmera:** se o antebraço aponta para a lente, a mão parece colada no cotovelo. Melhor deixar o braço solto ou virar o antebraço de lado. Mudou o gesto, recalcular a camisa (apagar o `.pc2`).
- **Repetição na voz: nunca confiar só no Whisper.** Ele apaga gaguejo e frase dobrada do texto ("a Terra... a Terra corre..." sai uma vez só). Conferir a voz FINAL com o wav2vec2 literal (`tempo.py`), que escreve cada palavra dita. No vídeo de Marte isso achou 12 repetições já entregues ao dono.
- **Corrigir a voz com o filme pronto** (`marte_volta/cortes2.py` + `refaz.js` + `junta2.py`): corte seco na voz em número inteiro de quadros e a imagem do desenho/foto acelera de leve para alcançar. Só 940 de 12.525 quadros foram refeitos.

## Esquina mais realista, câmera lenta e agarrar por botão (27/12)
- **Fotos no lugar de cor lisa:** céu fotografado em webp com faixa alta (`e = raiz(c/(1+c))`), 6 materiais numa textura em camadas (`sampler2DArray`) e **salas atrás do vidro** (interior mapping com 12 salas feitas no Cycles). Geradores em `jogo/esquina/gerar_*.py`; fontes da Poly Haven (CC0).
- **Gente:** versão leve dos realistas (`gerar_gente.py`, ~1,4 MB cada). A decimação faz a bota furar a calça: encolher o cano da bota antes de reduzir.
- **Colo:** a pessoa fica à frente do peito e reclinada, e os braços do Kael vão até as costas e os joelhos dela com `dobra()` (IK de dois ossos). Nunca prender a pessoa na mão: ela entra no peito.
- **Peso:** no reflexo e a mais de 75 m a parede não lê relevo nem sujeira; `juntar()` une as peças de carros e postes (727 → 554 desenhos). Mesmo assim o quadro custa ~1,5x o da versão anterior; no toque o limite é 30 quadros.
- **Memória:** `dispose()` do material não solta as texturas que estão em `uniforms`, nem ossos, nem o ambiente (PMREM). `_limpa()` solta tudo na troca de gráfico e ao sair (de 148 texturas acumuladas para 0). Conferir com `renderer.info.memory`.
- Gráfico escolhido fica em `localStorage` (`hryz-esquina-grafico`) e o jogo não baixa sozinho o que o jogador escolheu.

## Visual de cinema na cidade inteira (27/12)
- Tudo mora em `jogo/cidade_cinema.js`; `cidade.js` só troca a roupa dos materiais (`usarCinema`) e `jogo.js` escolhe o céu e a luz (`climaCinema`). **Leve não usa nada disso e não baixa nenhum arquivo novo.** `&semcinema` na URL volta ao visual antigo para comparar.
- **Níveis:** Médio = fotos de 512 e céu, sem espelho nem acabamento; Alto = relevo, espelho no chão molhado e brilho; Ultra = espelho maior e sombra de contato.
- **Peso medido aqui (sem GPU, só vale a proporção):** Médio ~1,3 a 1,45x o visual antigo, Alto ~1,7x no seco e ~2x na chuva.
- **Telha, grama e parede são reconhecidas pela cor do vértice.** Tronco marrom caía na regra da telha: a cor viva (`c0.r > .36`) separa os dois. Para achar a regra culpada, pintar `diffuseColor` com a decisão (`t_dbg.js`) em vez de adivinhar.
- **Câmera dentro da copa:** a folha entre a câmera e o personagem some em pontinhos (`SOME`), sem transparência de verdade.
- **Espelho:** ao desenhar o reflexo, tirar a própria textura do espelho dos uniforms (senão o WebGL acusa erro 1282).
- **Comentário `//` no meio de uma linha comprida desliga o resto dela.** Já derrubou a troca de céu inteira sem nenhum erro no console.

## Carro na calçada e poderes do Kael (27/12)
- **Pneu "cortado":** eram dois defeitos. O carro ficava sempre em y = 0 (afundava 15 cm na calçada) e o asfalto e a sombra de contato, com `polygonOffset` negativo, eram pintados por cima da base do pneu. Agora `cidade.alturaPiso(x, z)` lê a altura num mapa de 96 x 96 por ladrilho e `assentar(v, dt)` (jogo.js) inclina o veículo pela altura embaixo de cada roda. As rodas usam um clone do material com `polygonOffset` -1/-1 (kit.js, `api()`).
- **Arena, golpe comum:** `cad` é a velocidade e `forca` é quanto do ataque entra em cada golpe. Para acelerar sem desequilibrar, subir um e baixar o outro. `c.livre` (só jogador) deixa socar sem alvo (`_noAr`); `pedeBate` guarda o toque rápido até o golpe sair.
- **Blocos novos:** `laser` (feixe contínuo que gira devagar até o alvo) e `lanca` com `arranca` (tira o chão, ergue, joga). Desenho em `jogo/arena_poderes.js`; braços apontados por `Ator._aponta` por cima da animação.
- **Objeto na frente do herói:** precisa de `renderOrder` acima de 2, senão a silhueta de raio X aparece através dele.
- **Teste da arena dentro do jogo:** `lib.js` deixa o laço pausado; chamar `__jogo.pausar(false)` antes da foto, senão aparece a cidade.
- **Tiro que não parava:** o toque guardado (`pedeBate`) só era apagado se a recarga já tivesse acabado; tocando durante a recarga, ele se renovava a cada golpe. Agora vale para um golpe só (`recPede`), e todo `touchend` sem dedos na tela solta o botão. Teste: `t_preso.js` (três toques em 0,2 s e depois 4 s sem tocar = zero golpes).
- **Kael de perto e de longe:** `corpo` na ficha troca tiro por soco quando o alvo está colado. Sem ninguém à vista, o botão soca o ar em vez de atirar.
- **Passivas:** campo `passiva` na ficha (`combo`, `embalo`, `couraca`), regras em `arena_regras.js` (`_soco`, `_cad`, `pontos`). Herói novo precisa de uma. Empurrão = `u.joga`, que respeita paredes.
- **Câmera da arena:** deslizar segue o dedo (para cima olha para cima), com velocidade e inversão nos ajustes (`sens`, `desliza`).
- **Multidão leve em vídeo (`submarino_7_meses/js/povo.js`):** personagem de 3 mil triângulos, clipe "fotografado" quadro a quadro ao abrir e desenhado por instância. A casa de bonecas inteira, com 34 pessoas, desenhou em 0,15 a 0,26 s por quadro (1600×900), sem contar o acabamento.
- **Luz gravada no Blender para Three.js (`submarino_7_meses/blender/assa.py`):** por vértice e por grupo de lâmpadas, com grade de sondas para o que se mexe. Uma sala leva de 30 s a 2 min para assar e depois não custa nada no render.
- **Sala inteira preta no Three.js = NaN.** Uma normal zerada no modelo basta: entra na fotografia do reflexo (PMREM) e contamina tudo. Conferir `normal` com comprimento zero ao abrir o cenário.
- **Caneta e dedo na tela:** pose pronta de mão nunca encosta no lugar certo. Calcular o ponto da pinça (ou a ponta do indicador) depois da pose e mover a mão até ele cair no alvo, em 4 passos (`submarino_7_meses/js/gestos.js`: `caneta`, `tocaDedo`).
- **Plano de quem olha (celular na mão):** esconder cabelo e olhos e reduzir o osso da cabeça, senão a câmera fica dentro dela.
- **Narração pelo ElevenLabs:** o dono aprovou a voz do Rafael; gerar em blocos, medir cada palavra e só então prender as cenas.
- **Ritmo se confere antes do render:** `python3 videos/core/ritmo.py videos/pasta` lê a `linha.json`, mede cortes por minuto e aponta plano comprido. Regras em `videos/ESTILO.md`, "Ritmo que prende em vídeo longo".
- **Personagem 3D a partir de folha de 4 vistas:** gerar corpo de frente, corpo de costas e cabeça em separado, juntar por campo de distância e pintar projetando a própria folha. Pele e cabelo se decidem pela direção da superfície: a vista de lado manda na orelha, a de frente manda nas pontas. Passo a passo em `biblioteca3d/personagens/ben/README.md`.
- **Cabeça baixa no Idle:** acontece quando os ossos da coluna do personagem ficam inclinados na pose de descanso; o retarget compensa e curva o corpo. Alinhar as juntas da coluna na vertical resolve.
- **`enxugar.py` estraga rosto pintado** (a redução deforma a textura dos olhos). Reduzir a malha antes e assar a textura de novo.

## Arena: corrente do Ben (28/12)
- **InstancedMesh que muda todo quadro + mapa de sombras fixo (`autoUpdate = false`): `castShadow = false`.** Com sombra ligada, o three r160 atualizou os elos um quadro atrasado e ainda deixaria sombra parada no chão.
- **Nome sobre o herói** tem de ser refeito quando muda o herói, não só o nível (os times agora são sorteados).
- **Quarto herói na escolha:** a lista empurrava o botão Batalhar para fora em 740x360. Linha do meio `minmax(0,1fr)` e lista com rolagem: cabe qualquer quantidade.
- **Corrente que não atravessa o corpo:** girar num plano ao lado do braço esticado (não em volta do corpo); arremesso por cima desvia para o lado do braço enquanto está atrás.
- **Vídeo do jogo com som:** trocar `A.som` por um registrador de (tempo, som, volume) e montar com os pedaços de `arena.ogg`.
- **Trocar um herói por outro é decisão do dono:** o Ben entrou no lugar do Kael e teve de voltar. Herói novo entra ao lado dos outros.

## Short do raio (28/12)
- **Fios escuros atravessando a roupa quando ele anda:** peça escondida (camisa ou calça recolhida num ponto) que continua presa a vários ossos estica em agulhas. Prender a peça inteira num osso só (`veste()` em `raio_cabeca/blender/base.py`).
- **Cérebro cortado parecendo papel amassado:** o do BodyParts3D tem poucos pontos e peças soltas. `raio_cabeca/faz_cerebro.py` faz meio cérebro inteiro, com dobras, corpo caloso, tronco e cerebelo no contorno real (as dobras são desenhadas, não medidas). Usar esse em todo corte de cabeça.
- **Retângulo claro na cabeça de vidro:** era a lâmpada espelhada. Material `cristal_99_nome` = vidro fino que não espelha as lâmpadas.
- **Vídeo em pé saía com a limpeza lenta:** a limpeza rápida (AMX) só aceitava largura múltipla de 16, e 1080 não é. Corrigido em `limpa.h` (completa a borda). Com mais dois cortes de raio repetido, o Short cai de 1,6 a 2,2 para 1,2 a 1,8 s por quadro com o mesmo erro (tabela em `biblioteca3d/raio/README.md`). Conferir no começo do log: `(limpeza AMX)`.
- **Short vertical no RAIO:** 1080x1920 com MF=3 sai a 2,3 s por quadro aqui; 30 s de vídeo dão uns 40 minutos. `raiox`, inchaço e rugas são cenas gêmeas com a mesma câmera, misturadas na montagem (`raio_cabeca/monta.py`): bem mais barato que material animado.
- **Cabelo escuro que fica loiro** sob luz forte: `CABELO=r,g,b` (linear) no motor; .017,.0095,.006 é castanho-escuro, .07,.066,.062 é grisalho.
- **Forma nova por cima de roupa ou corpo já encolhido:** copiar a forma Basis para a chave nova, senão ela nasce da malha crua e a pele rasga a roupa.
- **Olho fechado em close:** conferir sempre com zoom. Cílio preso no triângulo errado fica para trás como uma pinta preta (`conserta_cilios.py`).
- **Lençol sobre o corpo:** grade com altura por raio (corpo e cama), alisada mantendo o máximo (`lencol()` em `raio_cabeca/blender/cenas_d.py`). O raio tem que sair de bem acima, senão nasce dentro do peito e abre um buraco.
- **Nuca clara, parece careca:** com luz grande atrás da câmera o reflexo dos fios estoura. `BRILHO_CABELO=.45` no motor (padrão 2). E medir a altura do fio a partir do couro cabeludo, nunca do centro da cabeça (`baixa_topete.py` afundava 84 mil pontos no crânio).
- **Barra do paletó atravessada pela coxa:** `saia()` em `raio_cabeca/blender/base.py` (Shrinkwrap OUTSIDE numa cópia escondida da calça, só na barra).
- **Figurante com cabelo pintado** (`colega_a`, `professora`) não aguenta ficar ao lado do ator de cinema de frente: usar de costas e desfocado, por cima do ombro.
- **Conferir a miniatura não basta:** ampliar cabeça por trás, mãos, barra da roupa e placas antes de soltar o render final.
- **Mancha avermelhada no redemoinho da nuca:** ali quase não nasce fio e a pele aparece. `torre_vendida/escurece_couro.py` pinta o couro na posição real das raízes, num tom perto do cabelo iluminado (não preto, senão vira outra mancha).
- **Mais de um ator de cinema na mesma cena:** só um fica completo; os outros viram malha com `vira_malha()` + `cabelo_malha()` (`torre_vendida/blender/base.py`), depois de gravar a pose. Cena só com figurante convertido falha no `limita_olhar`: deixar sempre um completo.
- **Trocar a cor do terno do ator completo:** o motor lê a imagem de dentro do `.glb`, não o arquivo solto. Usar `torre_vendida/farda.py`.

## Comida e cozinha realistas no RAIO (29/12, `videos/arroz_soltinho/`)
- **Arroz que não parece borracha:** comparar com foto macro. Material `grao_*` (translúcido, tipo 11), grão levemente amassado e com sulco, três tons, brilho baixo, vapor na frente.
- **Grão sumindo da panela:** quase sempre a física deixou o grão atravessar o fundo. Contar os grãos dentro (`fisicas.py`) antes de renderizar e pôr um disco da cor do arroz embaixo da camada.
- **Superfície de líquido em tigela:** o raio da malha tem de ser o da tigela na altura de cada ponto; com o raio da borda o leite fura a parede quando está raso.
- **Interior de grão:** bola lisa vira plástico. Poliedro convexo com quina quebrada e 1 em cada 8 transparente parece cristal.
- **Rosto estourado perto da janela:** baixar a lâmpada da janela (`l_jan` × 0,3) só naquela cena.
- **Medir a máquina antes do render grande:** ver "Máquina sem AMX" em `videos/biblioteca3d/raio/README.md`.
- **Render em pedaços:** exportar 120 quadros, renderizar, apagar os dados, seguir. Congelar uma cópia das cenas aprovadas para poder continuar editando as outras.

## Conferência de cena (vídeo do arroz, 29/12)
- **Objeto que some sem erro:** quase sempre ficou com o "pai" errado. `raiz(nome)` deixa `q.PAI[0]` apontando para o objeto novo; quem não chama `fim(r)` faz tudo o que é criado depois voar junto com ele. O creme do risoto sumiu assim, preso à colher de pau. Para achar: imprimir, por cena, os filhos de cada objeto que se mexe.
- **Conferir a prévia contra a FALA**, não só contra defeitos: a cena 45 "passou" sem o creme de que a frase fala, e a 40 passou sem a nuvem de "Viu essa nuvem?".
- **Vapor dentro de casa** precisa de luz própria: `fumaca(..., luz=(sol, céu, chão))` branca; com a luz da cena ele fica marrom. Densidade é `sig` (3 a 4 = nuvem forte, .3 = fiapo); `k` é tamanho e subida.
- **Continuidade de objeto revelado** (ímã virado, luz acesa): deixar o cenário decidir pelo número da cena, nunca cena por cena.
- **Rosto de frente para a janela estoura:** baixar só o sol direto (×0,07) e deixar a luz do céu.

## Mãos: conferir uma por uma antes do render (dezembro de 2026, vídeo do arroz)
O dono achou a mão da mãe "deficiente" segurando o pano: num quadro inteiro reduzido o defeito passa. Regras:
- **Achar e ampliar cada mão:** `sozinho_no_mundo/blender/acha_maos.py` diz onde cada mão aparece e quantos graus o pulso dobra. Recortar e olhar todas, em cenas prontas e nas que faltam.
- **Pulso de verdade dobra até uns 70 graus.** `arroz_soltinho/blender/gente_casa.py` limita a 60: o cotovelo gira em volta da linha ombro-mão, a mão solta acompanha o antebraço e, em cabo fino, o punho gira em volta do cabo.
- **Pano, corda, coisa pendurada:** punho em pé, polegar para cima, a coisa sai por baixo do mindinho. Punho virado com o indicador para o corpo parece um toco.
- **Colher ou garfo na boca:** `talher()` (pegada de caneta com `pinca(..., fio=cabo)`), nunca punho fechado.
- **Mãos nas costas (amarrar avental):** os dedos vão para trás com a palma no corpo e só viram para dentro quando já passaram do quadril.
- **Rosto estourado:** a contraluz de comida fica perto do rosto de quem está no fogão; no corte para o rosto usar `luz_troca()`.

## Ouvido em palavras: CLAP (dezembro de 2026)
`python3 videos/core/ouve.py PASTA_DO_MODELO sons… --frases "…" "…"` diz com que descrição (em inglês) um som mais se parece. Modelo grátis de 161 MB (`Xenova/clap-htsat-unfused`: `onnx/model_quantized.onnx` e `tokenizer.json`), roda no processador, cerca de 1 s por som. Precisa de onnxruntime e tokenizers.
- **Acertou:** rugido (78%), grito de homem (99%), música lenta e triste (80%), música rápida e alegre (88%), relógio, água caindo, louça.
- **Erra em texturas parecidas:** a gravação pura de água fervendo (0149) deu 93% "fritura". Qualquer batida curta vira "faca na tábua". Comparar sempre com a gravação original antes de concluir que o som está errado.
- **Uso certo:** pente-fino para achar som trocado ou que não parece nada. Não diz se a trilha combina ou emociona: isso é com o dono.

## Fechamento do vídeo do arroz: defeitos que só aparecem ampliados (30/12)
- **Conferir com `videos/core/confere.py`** (`folha` e `zoom`) TODAS as cenas com gente antes de dizer que está pronto. A revisão em miniatura deixou passar um braço dentro do corpo, dedos furando a esponja e um pulso quebrado.
- **Objeto que a mão leva segue a mão medida, não o alvo.** O braço nem sempre alcança o ponto pedido: gravar `A.P('middle_01_r')` em cada quadro dentro de `gravar()` e só depois animar o objeto com essa posição (esponja da b63).
- **Vaivém na frente do corpo:** no máximo uns 6 cm para cada lado e a 37 cm do tronco. Com 30 cm o cotovelo do outro lado atravessa o corpo (peneira da b22).
- **Mão pousada numa superfície inclinada:** dedos na direção do antebraço, projetados no plano da superfície (b62). Testar 3 ou 4 direções de uma vez, uma por quadro (`t * 24 % 4`), e escolher na folha.
- **Coisa que rola** (alho, limão): a altura vem do ponto mais baixo da malha girada em cada quadro, e o descanso é o giro em que o meio fica mais baixo. Altura fixa afunda.
- **Mancha branca em líquido ou vidro cortado** é o reflexo de uma lâmpada pequena com `brilha()`. Conserto: `visible_glossy = False` só nela; `sem_cartao()` quando não há metal embaixo; `liquido_calmo()` para óleo e água sobre metal (`arroz_soltinho/blender/base_a.py`).
- **Câmera lenta** até 1,12x sem travadinha: `arroz_soltinho/lento.py`. O `monta.py` guarda o resultado por cena. O fluxo óptico puro ondula desenho chapado (placa redonda, marca HRYZ) e mastiga mão e tampa; o padrão novo move a superfície inteira (homografia) e usa o quadro real no que passa rápido. Em cena funda com a câmera andando (borda de panela) é o contrário: `fluxo=True`. Sempre comparar os dois no ponto onde mais diferem, ampliado. Melhor ainda: animar com folga de tempo e não precisar esticar.
- **Máquinas ajudantes (só com ordem do dono):** sessões na nuvem que baixam um pacote cifrado (openssl aes-256-cbc) de um ramo temporário, desenham trechos e devolvem `rem_<cena>_<de>_<ate>.bin`. O GitHub recusa arquivo acima de 100 MB: mandar só os quadros, sem o `memoria.bin`, e partir trechos longos. Um script bash em execução não pode ser editado: parar, editar e ligar de novo. No fim, apagar os ramos e arquivar as sessões.
- **Bicho dentro de carro, caixa ou mala:** `macaco_na_mala/blender/colide.py` compara a pele com lataria, vidro e forração em cada quadro e diz onde fura. Rodar antes do render final. Ao tirar peças internas de um carro baixado, poupar os materiais da pintura: uma caixa de corte arranca pedaço da lataria sem avisar.
- **`K.quadro(nome, larg, alt, mat, loc, rot)` recebe o giro em GRAUS.** Passar `rad(180)` deixa a placa virada de costas e a marca sai espelhada.
- **Export de bicho peludo pesa** (até 1 GB por cena): com o disco curto, uma cena de cada vez e apagar a pasta `x_` logo depois.

## Macaco na mala (30/12): conferências que pegaram defeito antes do dono
- **Olhar o último quadro de cada cena**: a câmera entrou no forro da tampa só nos 5 quadros finais e a tela ficou preta. Medir o brilho médio de todos os quadros (54x96 px) acha isso em segundos.
- **Contar quadros com `jpg$`**: `f00001.jpg.tmp` (gravação interrompida) contava como pronto.
- **Bicho de esqueleto pronto pisca sozinho** (a animação do modelo mexe na pálpebra): congelar os ossos da pálpebra e deixar só o `rosto()` mandar.
- **Mão em chapa (tampa, porta)**: medir a chapa com raio (`scene.ray_cast`) e pôr o punho por fora; o "ponto da borda" fica do lado de dentro.
- **Engordar um personagem**: `Macaco.engorda(k)` em `videos/macaco_na_mala/blender/base.py` incha pele e pelo na pose de repouso só onde os ossos do tronco mandam; `barriga()` devolve o ponto da pele para a mão pousar. Com barriga grande, o cotovelo do braço que segura algo tem que ir para fora.
- **Última palavra de um Short**: legenda curta (18 quadros), para não tapar a piada final.

