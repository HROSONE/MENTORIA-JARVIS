# Hryz City: análise do jogo e roteiro de evolução

Escrito em dezembro de 2026, com base no código da `main` (cerca de 25,8 mil linhas de JavaScript em `jogo/`).
Não medi FPS num celular de verdade; o que está dito sobre desempenho vem de contagem de desenhos e triângulos por quadro.

---

## 1. O que o jogo é hoje

**Resumo:** um mundo aberto em 3D no navegador (Three.js, instalável como app/PWA). O jogador escolhe uma **profissão ou personagem** numa sala de seleção e cada um tem a sua **fase**, ou seja, uma lista curta de objetivos dentro da mesma cidade (ou na Lua e em Marte).

### Fases que existem

| Personagem | Fase | O que se faz | Profundidade hoje |
|---|---|---|---|
| Policial | Resgate na Rotatória | negociar com o bandido por voz (Gemini Live), com cérebro que aprende e guarda mágoa, sniper, policiais que dão dica | **Alta.** É a fase mais original do jogo |
| Astronauta | Rumo a Marte | Terra (células, terminal, foguete) → Lua (cristais, sensores, bandeira) → nave e asteroides com chefe → Marte (amostras, torre, usina, aquífero, biodomo, terraformação) → portal, lado escuro da Lua, monstro com cérebro | **Alta.** É a campanha mais longa e com mais cenas |
| Cão (4 entradas) | Vida de Cachorro | farejar com trilha de bolhas, latir, matilha, ganhar carinho, conquistar a Luna, filhotes | **Média.** Muito sistema, pouco desafio |
| Velocista | Circuito Supersônico | 200 km/h, 5 portais, Mach 1, 2.000 km/h | **Baixa.** É uma lista de velocidades |
| Herói | Patrulha Titânica | super pulo, ir à Selva Jurássica, derrotar o T. rex | **Média.** Tem um chefe, mas só um |
| Bombeiro | Emergência em Hryz | apagar 4 focos fixos | **Baixa.** Os focos são sempre os mesmos |
| Operador | Grande Obra Hryz | entrar numa máquina, operar, visitar o canteiro | **Baixa.** Termina em 2 minutos |
| Explorador (3) | Circuito Urbano, Maratona, Vulto da Cidade | checkpoints, 100 km/h | **Baixa** |

### Sistemas que sustentam tudo
- **Cidade:** bairros, rodovia, aeroporto, estádio, Selva Jurássica, praça, interiores (delegacia, hospital, escola) e minimapa com rota de GPS.
- **Veículos:** 19 dirigíveis (carro, moto, viatura, máquinas de obra e mais), com primeira e terceira pessoa.
- **Armas:** pistola, metralhadora, sniper com câmera que segue a bala e uma loja de munição.
- **NPCs de IA com voz (Gemini Live):** praça, delegacia, hospital (plantão), escola (física e matérias). Têm instrução de atuação, filtro de palavrões e filtro de rubricas.
- **Cérebros:** dois personagens têm memória e emoções que mudam o que fazem (o bandido e o monstro). Nenhum jogo comum tem isso, e é a maior vantagem do Hryz City.
- **Visual:** dia/noite e chuva (ligados por tecla), três níveis de qualidade e cenas em vídeo (MP4).
- **Progresso salvo:** só os **pontos** e o checkpoint atual (`hryz_progresso_v1`), além das memórias dos cérebros e do progresso da escola.

---

## 2. Inspirações (gêneros e mecânicas)

O jogo mistura gêneros conhecidos. Vale saber de onde vem cada parte, para pegar o que esses gêneros fazem bem:

- **Mundo aberto urbano com veículos e armas:** a cidade é o "hub" e as missões acontecem nela. O que esse gênero faz bem e o Hryz City ainda não faz: a cidade **reage** (pedestres fogem, a polícia persegue, o rádio toca), e as missões são **encadeadas** numa história.
- **Simulador de profissões:** bombeiro, operador de máquinas, policial. O que esse gênero faz bem: o trabalho tem **etapas com ferramenta própria** (mangueira com pressão, escada, ventilar o prédio), não só "chegar no lugar".
- **Exploração espacial e terraformação:** a campanha do astronauta. O que esse gênero faz bem: recursos que acabam (oxigênio, energia), construção visível e o planeta mudando aos poucos.
- **Jogo de conversa e negociação:** a missão do refém. O que o gênero faz bem: escolhas com consequência e personagens que lembram. **O Hryz City já está à frente aqui**, porque a conversa é livre, por voz, e o bandido aprende.
- **Jogo de bicho (o cão):** o que o gênero faz bem: ver o mundo pelos sentidos do bicho e ter pequenas tarefas engraçadas na cidade.
- **Chefes gigantes (T. rex, nave inimiga, monstro):** o que o gênero faz bem: o chefe tem **fases** e **pontos fracos**, e você aprende o padrão dele.

**O diferencial que nenhum desses gêneros tem: personagens com IA que ouvem você, respondem com voz e lembram de você.** Esse deve ser o centro do jogo, não um extra de uma fase só.

---

## 3. O que falta (em ordem de impacto)

1. **Progressão de verdade.**
   - Hoje os pontos não compram nada além de munição, e terminar uma fase não libera nada.
   - Falta uma tela de campanha com estrelas por fase, recordes, desbloqueios (trajes, veículos, poderes) e o motivo para voltar amanhã.
2. **Fases rasas.** Velocista, bombeiro, operador e explorador são listas de "chegue em X" ou "atinja Y km/h". Elas acabam antes de ficarem interessantes e não têm falha, tempo nem surpresa.
3. **Falta um fio que ligue tudo.**
   - Cada personagem vive num jogo separado.
   - O portal de Marte, o T. rex na selva e o monstro na Lua pedem uma explicação comum.
   - O policial, o bombeiro e o cão poderiam ser chamados para a mesma crise.
4. **A cidade não reage.** Não há procurado nem perseguição, o trânsito não vê você, pedestres não fogem de tiro e não existem eventos aleatórios (assalto, acidente, incêndio novo).
5. **Música.** O jogo não tem trilha nenhuma. Os sons de efeito são bons (gravações reais), mas falta música que mude com a situação (calma, perigo, chefe, vitória).
6. **Primeiros minutos (onboarding).** São muitas teclas (L, F, N, R, V, C, M, H, K, E…). Quem joga pela primeira vez no celular não sabe o que fazer depois de escolher o personagem.
7. **Desempenho no celular.**
   - Melhorou bastante, mas o usuário ainda relatou calor e lag.
   - Faltam três coisas: LOD (versões simples dos modelos ao longe), texturas comprimidas (KTX2) e um modo "economia" que trave em 30 FPS.
8. **Cérebro só em dois personagens.** Os NPCs da praça, do hospital e da escola têm voz, mas não têm memória nem emoção entre visitas.
9. **Falha e dificuldade.** Poucas fases têm como perder. Sem risco, vencer não dá orgulho.

---

## 4. Como eu melhoraria cada fase

### Policial: Resgate na Rotatória (manter como joia e ampliar)
- **Mais casos com o mesmo sistema:** criar 4 ou 5 negociações diferentes (suicida no prédio, assalto ao banco com dois bandidos que discordam entre si, sequestro no ônibus, homem armado na escola). Cada criminoso tem personalidade, gatilhos e um segredo que o jogador descobre conversando.
- **Investigar antes de negociar:** falar com testemunhas (NPCs de IA) para descobrir o nome da filha, a dívida, o motivo. Essa informação vira "chave" na conversa. Hoje a Bia é dada de graça.
- **Consequências:** se o bandido se rende, ele aparece depois na delegacia e lembra de você. Se você atirou, a imprensa (um NPC repórter) comenta.
- **Nota da operação:** estrelas por tempo, por ninguém ferido e por nenhum tiro disparado.

### Astronauta: Rumo a Marte (dar peso de sobrevivência)
- **Oxigênio e energia** que acabam na Lua e em Marte, com recarga no módulo. Isso transforma andar em decisão.
- **Tempestade de areia** em Marte: um evento que esconde o mapa e obriga a voltar ao biodomo.
- **Terraformação visível em etapas:** o céu muda de cor, aparece água, depois musgo, depois árvores. Parte disso já existe; o que falta é ver cada etapa acontecer como recompensa, com uma cena curta.
- **Lado escuro da Lua como fase própria:** cavernas, cristais que acendem, um segundo portal e pistas de quem construiu o portão antigo. Isso abre a história principal (seção 6).
- **Monstro como companheiro útil:** ele carrega rochas, abre caminho e assusta ameaças. O cérebro dele já decide se ele obedece.

### Cão: Vida de Cachorro (dar objetivo e graça)
- **Missões de faro:** achar a criança perdida no parque, o tênis do dono e a pista do ladrão (liga com o policial).
- **Mundo pelo nariz:** um modo de faro em que a tela fica dessaturada e os cheiros aparecem como fumaça colorida. Parte disso já existe com as bolhas; dá para virar a mecânica central.
- **Cão policial:** uma variação em que ele acompanha o policial e fareja a arma escondida.

### Velocista: Circuito Supersônico (virar corrida de verdade)
- **Rivais e contra-relógio:** um fantasma do seu melhor tempo e um rival com IA que provoca por voz.
- **Pistas desenhadas:** a rodovia, o aeroporto e os telhados, com atalhos.
- **Consequência da velocidade:** o estrondo do Mach 1 quebra vidros e espanta pedestres; acima de certo ponto, a câmera mostra o mundo em câmera lenta enquanto você corre.

### Herói: Patrulha Titânica (chefes em série)
- **T. rex com três fases:** primeiro ataca a cerca, depois entra na cidade, e por fim fica bravo e mais rápido. Os pontos fracos são o olho e a cauda, e o herói usa o cenário (arremessar um carro).
- **Novos chefes:** um robô do canteiro de obras que o operador ajuda a desligar e uma criatura do portal.
- **Salvar civis** durante a luta, valendo estrelas.

### Bombeiro: Emergência em Hryz (virar simulação de incêndio)
- **Fogo que se espalha** para os objetos próximos se demorar, focos sorteados a cada partida e prédios com pessoas presas.
- **Ferramentas:** mangueira com pressão e alcance, escada do caminhão, extintor para fogo elétrico (a água piora) e machado para porta trancada.
- **Vítima com IA:** ela fala com você em pânico, e você precisa acalmá-la para ela andar. É o mesmo sistema do bandido, com outro objetivo.

### Operador: Grande Obra Hryz (virar construção visível)
- **Projeto em etapas:** terraplanar, fundar, erguer e inaugurar. A obra fica de verdade na cidade e muda o mapa.
- **Física de carga:** a carga balança no guindaste, o caminhão tem limite de peso e um erro derruba material.
- **Encomendas:** a prefeitura (NPC de IA) pede a obra e avalia o resultado.

### Explorador: os três circuitos (fundir num modo "Descobertas")
- Trocar os checkpoints soltos por **colecionáveis com história**: 30 lugares secretos, cada um com uma curiosidade real sobre ciência, que é a cara do canal.
- **Fotografia:** um modo câmera para tirar foto dos lugares, com álbum.

---

## 5. Novas fases e missões

Ideias que aproveitam o que o jogo já tem (cidade, IA com voz, cérebros, veículos):

1. **Detetive: o Caso da Praça.** Um furto aconteceu e 4 NPCs de IA são suspeitos. Cada um tem cérebro, um álibi e pode **mentir**. O jogador interroga, cruza depoimentos e acusa. É a evolução natural do cérebro do bandido, e nenhum jogo comum faz isso.
2. **Paramédico: Plantão de Emergência.** A ambulância corre pela cidade (veículo existente) e, no hospital, o paciente com IA descreve sintomas. Junta o `hospital_plantao.js` com direção. O conteúdo é educativo e com fonte.
3. **Repórter: Hryz Notícias.** Entrevistar NPCs (voz), filmar eventos da cidade e montar a matéria. As reportagens comentam o que o jogador fez em outras fases, o que dá coesão ao mundo.
4. **Piloto: Aeroporto Hryz.** Decolar, pousar com vento e levar o astronauta ao centro espacial. Os aviões do aeroporto hoje são cenário.
5. **Professor: Sala de Aula Viva.** Os alunos da escola (IA) têm cérebro: prestam atenção ou dispersam conforme a explicação do jogador. Liga com a escola de física.
6. **Crise na Cidade (missão de todos).** Uma anomalia do portal abre fendas na cidade. O policial isola a área, o bombeiro apaga o fogo, o cão acha pessoas, o operador ergue barreiras e o herói enfrenta o que sai da fenda. O jogador troca de personagem durante a missão.
7. **Europa, a lua de Júpiter (nova parada do astronauta).** Gelo, oceano escondido e um submarino. É a continuação natural depois de Marte.
8. **Eventos aleatórios na cidade:** assalto, acidente, gato na árvore, incêndio pequeno. Cada um aparece no minimapa e dá estrelas para o personagem certo.

---

## 6. Um fio narrativo para unir tudo

**Proposta: "As Fendas".**
- O portão antigo de Marte não é o único: há portais espalhados, criados por uma civilização que sumiu.
- O T. rex da Selva Jurássica chegou por um portal (explica a selva no meio da cidade), e o monstro da Lua também.
- Cada profissão descobre uma peça: o astronauta acha o portão, o policial prende quem vendia peças do portal, o detetive descobre quem abriu a fenda na cidade, o operador escava a câmara subterrânea.
- O final junta os personagens contra a fonte das fendas.
- O monstro (Musgão) pode virar o mascote do jogo, porque ele já tem cérebro, voz e carisma.

---

## 7. Como tornar tudo mais interessante (regras de design)

- **Cérebro em todo NPC importante.** O mesmo `CerebroPlastico`, com memória entre fases: o bandido rendido lembra do policial, o médico lembra que o cão foi atendido. É a assinatura do jogo.
- **Reputação na cidade:** ser gentil ou violento muda como os NPCs de IA falam com você, os preços da loja e quem ajuda numa crise.
- **Toda fase com risco, tempo e nota de 1 a 3 estrelas.** Uma estrela para terminar, duas para terminar bem e três para o desafio extra.
- **Recompensa visível:** trajes, pinturas de veículos e poderes novos que se veem no personagem.
- **Escolhas com consequência:** salvar o refém de jeitos diferentes muda a reportagem, o próximo caso e a conversa na delegacia.
- **Curiosidade real em cada fase,** com fonte, porque é o que o canal faz: o fogo elétrico não se apaga com água, Marte tem 38% da gravidade da Terra, o faro do cão etc.
- **Sessões curtas para celular:** cada missão deve caber em 3 a 8 minutos, com salvamento no fim de cada etapa.

---

## 8. Design (visual, interface, som)

### Identidade
- **Cor do canal:** o azul-claro HRYZ vira a cor da interface (botões, mapa, menus), com o branco e o azul do traje do Soldado HRYZ como segunda cor.
- **Tipografia:** uma fonte só para títulos e outra para textos, em todos os menus. Hoje cada painel tem o seu estilo.
- **Ícones** desenhados para o jogo, em vez de emojis do sistema. Os emojis mudam de aparência em cada celular.

### Interface (HUD)
- **Menos botões na tela:** o celular mostra só o necessário para o personagem atual. Os outros vão para um menu radial (segurar e arrastar).
- **Objetivo sempre visível no topo,** em uma linha, com a seta no minimapa.
- **Tela de campanha:** um mapa estilizado da cidade, da Lua e de Marte com as fases, as estrelas e o que está bloqueado.
- **Avisos contextuais** no lugar da lista de teclas: "Toque em 🚗 para entrar no carro" aparece só quando você está perto de um carro.

### Câmera e cenas
- **Câmera por situação:** mais baixa e larga na corrida, mais alta na construção e mais fechada na conversa com IA (enquadra o rosto do NPC).
- **Cenas curtas no próprio motor** em vez de MP4, sempre que der. Assim aparecem o personagem e o traje que o jogador escolheu, e o download fica menor.

### Mundo
- **Cada bairro com uma cor e uma luz própria** (centro frio e azulado, selva verde e úmida, canteiro amarelo e poeirento), para o jogador saber onde está sem olhar o mapa.
- **Ciclo de dia e noite automático e clima** que mudam a cidade sozinhos, não só por tecla.

### Som
- **Música adaptativa por camadas:** base calma; percussão entra em perigo; tema do chefe; vinheta de vitória. Uma trilha curta por lugar (cidade, Lua, Marte, lado escuro).
- **Rádio nos carros:** estações curtas, incluindo um noticiário que fala do que o jogador fez (liga com o Repórter).

---

## 9. Desempenho no celular (pré-requisito de tudo)

- Medir FPS em 2 ou 3 celulares reais antes de cada fase nova. Sem isso, cada novidade pode trazer o lag de volta.
- **Modo economia:** 30 FPS travados, resolução 0,7× e sombras desligadas, como padrão em celular fraco.
- **LOD:** versões simples dos prédios e personagens ao longe.
- **Texturas comprimidas (KTX2) e malhas comprimidas (meshopt):** reduzem memória e o tempo de abrir.
- **Carregar por região:** Lua e Marte só são baixados quando o jogador vai para lá. Parte disso já acontece.
- **Orçamento por quadro:** até ~300 desenhos e ~500 mil triângulos na cena mais cheia.

---

## 10. Roteiro em ordem de prioridade

| Etapa | O que fazer | Por quê |
|---|---|---|
| **1. Base** | tela de campanha com estrelas, salvamento por fase, avisos contextuais no lugar das teclas, modo economia e medição de FPS no celular | sem isso, novas fases não têm onde morar e o lag volta |
| **2. Música e identidade** | trilha adaptativa, interface no azul HRYZ com ícones próprios | é o que faz o jogo parecer "produto" na primeira impressão |
| **3. Aprofundar as fases rasas** | bombeiro (fogo que espalha + vítima com IA), velocista (rivais e fantasma), operador (obra em etapas) | são as fases que hoje acabam rápido demais |
| **4. Mais IA com cérebro** | Detetive (suspeitos que mentem), mais casos de negociação, reputação na cidade | é o diferencial do jogo, e o sistema já existe |
| **5. Cidade viva** | eventos aleatórios, procurado/perseguição, dia e noite automáticos | dá motivo para andar pela cidade entre fases |
| **6. História "As Fendas"** | missão Crise na Cidade com troca de personagem, lado escuro da Lua expandido, Europa | amarra tudo e dá um final |

**Se for escolher uma coisa só para começar:** a etapa 1 junto com o **Bombeiro com fogo que espalha e vítima com IA**. Ela mostra, numa fase curta, as três ideias que mais valem: risco, estrelas e um personagem de IA com emoção.

---

## Situação (atualizado em dezembro)

**Feito:** campanha com estrelas, modo economia e menu único; música adaptativa baixa; bombeiro, velocista, operador, explorador e T. rex aprofundados; dia e noite, eventos e garagem; Autódromo HRYZ com 3 pistas; aba Mapas e sala com artes próprias.

**Ainda falta:** medir quadros por segundo em celulares reais, Detetive e mais casos de negociação, perseguição policial, versões simples ao longe (LOD), texturas KTX2 e a história "As Fendas".
