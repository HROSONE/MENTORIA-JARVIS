# Jogo Hryz City (index.html + jogo/)

Mundo aberto em Three.js r160, publicado na Vercel. A página inicial do site é o jogo.

## Arquivos
| Arquivo | O que faz |
|---|---|
| `jogo/jogo.js` | Laço principal, renderer, qualidade (Leve/Médio/Alto), entradas teclado + toque ("pata de cachorro"), andar/pular/rolar/soco, dirigir (física de carro e de moto), câmera, minimapa, frota de veículos (`frotaCanal`), sala, missão, debug `window.__jogo` |
| `jogo/cidade.js` | Cidade (setores mesclados, InstancedMesh), céu, chão com variação, postes, NPCs (pedestres) com `atingirNpc`, colisores (com `maxY` = topo dos prédios) |
| `jogo/multidao.js`, `multidao_regras.js` | Pedestres em grupo (14/28/50 por qualidade): animação gravada em textura, 1 desenho por modelo e distância. As regras (calçadas, fuga, desvio de carro, queda) não usam three.js. `?multidao=0` volta aos antigos |
| `jogo/sala.js` / `abertura.js` | Sala de escolha (personagem, veículo, local) e abertura pulável pela cidade |
| `jogo/armas.js`, `balacam.js`, `loja.js`, `missao.js` | Pistola/metralhadora/sniper, câmera da bala, loja de munição, missão do refém |
| `jogo/poderes.js` | Kael: rajada vermelha (mira que trava no alvo; carro explode, rombo em parede, pessoa cai no 2º acerto), super força (levanta e arremessa carro), impacto do super pulo |
| `jogo/pilotar.js` | Piloto montado na moto por IK |
| `jogo/canteiro.js`, `terreno.js`, `dano.js`, `otimizar.js` | Canteiro de obras com terreno cavável, vida/dano/explosões, mescla de peças paradas dos veículos |

## Como testar (headless, sem GPU)
- Abrir `index.html?direto&semmissao&qualidade=medio` no Playwright, com o CDN do three redirecionado para `videos/node_modules/three`.
- Pausar e andar quadro a quadro: `__jogo.pausar(true)` + `__jogo.passo(1/30)`. Isso torna o teste determinístico.
- Ganchos úteis:
  - posição e personagem: `__jogo.irPara(x, z, ang)`, `__jogo.pers('kael')`;
  - estado: `__jogo.veiculo(id)`, `__jogo.poderes()`, `__jogo.fisica()`;
  - câmera de cinema: `__jogo.camFixa([pos], [alvo])`.
- Teclas no teste: `p.keyboard.down('KeyW')` … `up`. Prints com `p.screenshot`.
- Os scripts de teste ficam no scratchpad da sessão. Exemplos do que já foi testado: rajada no táxi, pulo de 32 m até o telhado de 22 m, moto a 209 km/h.

## Coisas que já deram errado (e a correção)
- Raio com sprites na cena: definir `raycaster.camera`, ou o `Sprite.raycast` quebra.
- Mira pela direção da câmera em 3ª pessoa acerta o chão (a câmera olha para baixo, para o personagem). Mirar pelo yaw da câmera,
  saindo da mão, com trava no alvo mais alinhado (até ~12° e 90 m).
- `replace` de texto em código acertou o lugar errado (a manga do Kael em vez da calça): sempre conferir o `git diff` depois de editar por script.
- Veículos com o mesmo raio de colisão estacionados em fila empurram um ao outro: estacionar lado a lado, com distância maior que `(r1 + r2) * 0,72`.
- Celular esquentando: o limite de 60 qps, a resolução dinâmica, a sombra a cada 2 quadros, a mescla de malhas paradas e menos NPCs no Alto resolveram.

## Trânsito, mapa e progresso (26/11)
- **Trânsito da rodovia:** `cidade.trafego`, cada carro com `va`, que é a velocidade atual.
  - Segue o carro da frente e freia para os obstáculos que o jogo passa em `cidade.atualizar(..., obstaculosTransito())`.
  - Buzina quando para por causa do jogador.
- **`interagirTransito`:** batida de verdade, uma por encontro (`tBatida`). Atropela quem está a pé na faixa e derruba pedestres acima de ~18 km/h.
- **`lugarLivre(x, z, r)`:** procura em espiral o ponto livre mais próximo. É usado no início, no teleporte e na sala, para ninguém nascer dentro de carro ou poste.
- **Mapa:** `fundoMapa` é desenhado uma vez (ruas, rodovia, aeroporto, selva e os prédios a partir de `cidade.colisores`, com a cor pela altura).
  - O minimapa é redondo, gira com `camYaw` e muda de zoom pela velocidade.
  - O mapa grande abre com Tab ou toque e tem os pontos clicáveis que teleportam.
- **Sombra:** só as peças de veículo com raio de 0,3 m ou mais projetam sombra (`projetaSombra`). Isso cortou ~68% das peças no passe de sombra.
- **Progresso:** pontos e checkpoint ficam em `localStorage` (`hryz_progresso_v1`).
- **Diagnóstico:** perfil por CDP (`Profiler.start`) mais a contagem de malhas visíveis por grupo da cena (`__jogo.cena()`).
  - No teste use `--ignore-gpu-blocklist` junto do llvmpipe, senão a página não sobe.

## Física da moto (jogo.js)
- Entre-eixos de 1,375 m e esterço menor em alta.
- Inclinação de equilíbrio na curva: `atan(v·ω/g)`, limitada a ±0,85 rad e suavizada. Ela levanta a frente um pouco ao acelerar e afunda ao frear.
- **Velocidade (todos os veículos, 26/11):**
  - **Motor:** `0,4·acel·gás·(1 − (v/vmax)³)`, o que dá 0–100 km/h em ~3 s na moto.
  - **Solto:** perde `0,4 + 0,035v + 0,0006v²` m/s² (o triplo nas máquinas). Vai embalado: na moto, de 169 para 129 km/h em 4 s.
  - **Freio:** `0,3·freio` (~9–10 m/s²). O acelerador sobe em rampa (`gasS`).
  - **Antes:** acelerava a 24 m/s² e parava em 4 s, e o dono reclamou.
- **Botões de toque dirigindo:** ficam em arco em volta do GÁS. Grau fica em cima do GÁS, Babalu em cima do RÉ e Drift à esquerda do RÉ. No carro, o Drift passa para cima do GÁS.
- Parada: descanso abaixado e inclinada 0,11 rad para a esquerda (`estacionarMoto`).
- **Manobras:**
  - **Grau** (Shift + W, ou botão Grau): empina na roda de trás até ~53°, com oscilação, e limita a ~97 km/h. Gira em volta do contato do pneu traseiro.
  - **Babalu** (B na freada, ou botão Babalu): traseira no ar, freando forte. Gira em volta do pneu da frente.
  - **Queimar pneu** (Espaço + W parado): a roda de trás gira no lugar e solta fumaça.
  - A sombra de contato some enquanto a moto está empinada.

## Fase da Lua e foguete (27/11)
- `jogo/lua.js` (`criarFaseLua`). A Lua fica na mesma cena, longe (`ORIGEM` = 30 km): com o jogador lá, a cidade sai do alcance da câmera. `lua.ativa` troca o chão (`alturaChao`), as colisões (`resolverColisoes` → `lua.colidir`: rochas grandes, foguete, borda) e o ambiente (`ambienteLua`: céu preto, sem névoa, sem env map, sol branco a ~23°, `camera.far` = 9000, sem minimapa).
- `jogo/historia_portal.js` (`HistoriaPortal`): história do Astronauta depois de Marte. Libera com Marte 100% terraformado (ou `?portal`): portão antigo com farol roxo perto do pouso → [E] pega a arma de portais → [F]/🌀 abre um buraco de minhoca (a arma cai na areia) → lado escuro da Lua (mesmo terreno lunar, 300 m da base, sem Sol, névoa preta, sem a Terra no céu, lanterna) → fuga do monstro faminto (a fome o derruba em ~45 s; o golpe tira vida mas nunca desmaia) → [E] banana → amigo, entrega a arma dele → [F] portal estável → volta a Marte e o monstro segue o jogador. 6 cenas com tarjas, legenda e Pular (Enter/Esc/Espaço). Ganchos no `jogo.js`: `interacaoAtual`, teclas, câmera da cena (`historia.atualizar`), `historia.aposJogador` e `controlaPose` (o jogo não troca a animação do personagem durante a cena). Sair no meio volta a arma para o pedestal.
- Plataforma na cidade em (590, 520), ao lado do aeroporto (ponto "🚀 Base de Lançamento"). `[E]` perto do pé da escada: `viajar('lua'|'terra')` veste o astronauta, esconde o jogador e roda a cena (`lua.atualizarCine`: contagem, decolagem com fumaça, pernas dobrando, tela preta, pouso com poeira, escotilha abre). A sala tem o local "🌙 Lua" (`irParaLua`, sem a viagem).
- Gravidade na Lua `G_LUA` = 2,9 (1/6 dos 17,5 do jogo), pulo 4,7 m/s (~3,8 m, ~3 s no ar); a queda conta a energia (altura × g/17,5). Pegadas (InstancedMesh de 500) e poeira balística (sem ar: arco e cai, não faz nuvem).
- Teste: `__jogo.irParaLua()`, `__jogo.viajar('lua')`, `__jogo.lua()`; o terreno (8,8 MB) só baixa na primeira viagem; o foguete (1,7 MB) baixa 1,5 s depois do início.
- Lições: o normal map do terreno só pode ter o detalhe que a malha não tem (senão as sombras dobram); a pintura de um cilindro deve ser desenhada em pixel quadrado e depois reduzida; câmera ao sair do foguete com `camYaw` virado para ele (senão nasce dentro do casco); sol de frente para a base (contraluz deixou tudo escuro).

## Tremor e travadas no Alto (27/11)
- **Sombra cintilando ("tremendo"):** a câmera da sombra seguia o jogador em qualquer fração de texel. Agora ela anda em passos de 1 texel no plano da luz (alvo projetado nos eixos da luz e arredondado). Isso também vale na Lua (sol baixo).
- **Sombra do que anda pulando:** o mapa era redesenhado a cada 2 quadros. Agora é a cada quadro quando há movimento rápido: veículo acima de 3 m/s, pulo ou viagem do foguete.
- **Engasgo de 33 ms:** o limite de 60 qps descartava quadros de 16,2 ms (o rAF oscila ±1 ms). A folga agora é de 4 ms.
- **Resolução dinâmica oscilando:** cada troca causa um engasgo. Ela desce abaixo de 46 qps e só sobe depois de 3 janelas seguidas acima de 58 (nunca logo depois de descer).
- **Alto:** a resolução passou de 1,5× para 1,25×.
- **Lua:** a cidade inteira some da cena (`escondidosNaLua`).

## Cutscene em vídeo na chegada a Marte (29/11)
- O vídeo é do dono, feito com IA: a troca de roupa pelo traje de combate e a saída da nave.
  - Arquivo: `jogo/cutscenes/marte_chegada.mp4`, 18,7 s, 720p.
  - Recomprimido de 19 MB para 5,1 MB com `ffmpeg -c:v libx264 -crf 23 -preset slow -movflags +faststart -c:a aac -b:a 128k`.
  - É arquivo do jogo (precisa ir para o deploy), diferente dos MP4 do canal, que não vão para o git.
- **Fluxo:** `SuperficieMarte._concluirPousoNoSolo` → estado `cutscene_traje`.
  - O vídeo cobre a tela (`#cine-pouso-marte`, `object-fit: contain`) e o laço não desenha a cena 3D.
  - Termina ou pula (Enter, Esc, Espaço ou o botão) → `_finalizarDesembarque` → o Guerreiro de Marte aparece no solo.
- O vídeo começa a baixar quando a descida começa (`preload = 'auto'`).
- Se o navegador bloquear o som, o vídeo toca mudo e aparece o botão "🔊 Tocar com som". A tecla M também tira o som do vídeo.

## Marte v2 (30/11): guerreiro, planeta, objetivos e jetpack
- **Guerreiro de Marte:** `videos/biblioteca3d/personagens/guerreiro_marte/criar_guerreiro_v2.py`, feito pela folha de referência do dono. Usa o mesmo esqueleto realista (nomes UE) e as animações do jogo valem.
  - A base `maratonista.glb` tem pele, roupa e sapatos em camadas sobrepostas. A pele não cobre o tronco nem os pés.
  - Por isso a base é juntada, ganha espessura (Solidify 1,4 cm), é fundida por voxel (6,5 mm) e é simplificada.
  - Os pesos são copiados pelos 6 vizinhos mais próximos (o Data Transfer do Blender marcou metade do corpo como "head").
  - As mãos ficam com a malha original, para os dedos animarem.
  - As placas são recortes da superfície por planos (bordas retas), afastados pela normal, com Solidify **sem** "even offset" (com ele a espessura explode nas dobras) e chanfro.
  - Capacete, jetpack e bolsas são peças rígidas, presas a um osso.
- **Terreno de Marte:** `cenarios/marte_superficie/gerar_terreno_marte.py`.
  - Mesas em camadas: terraços de 11 m no próprio relevo, sem listras pintadas.
  - Malha de 401 vértices; `superficie_marte.js` tem `N = 401`.
  - Cascalho de perto: `marte_detalhe_cor.jpg`, que repete a cada 4 m e some até 70 m.
  - Neblina de poeira `FogExp2(0.0008)`.
  - Bug corrigido: pular a descida cedo deixava as estrelas acesas de dia.
- **Planeta do espaço:** `cenarios/marte/gerar_planeta_marte_nasa.py` + `criar_planeta_marte.py`.
  - Usa o mosaico Viking e o relevo MOLA (USGS, 1024 px), alisados por causa dos blocos do JPEG, mais crateras e ruído fino, numa textura de 4096 × 2048.
  - Atenção: o antigo `gerar_marte_asteroides.py` também escreve `marte.glb`.
- **Objetivos em cadeia:** Amostras (4) → Torre da Magnetosfera → Usina Geotérmica → Extrator Aquífero → Biodomo.
  - Cada passo trava o próximo, e o cadeado mostra o motivo (o vento solar, o ponto triplo da água, as plantas precisam de água).
  - Para ligar uma estação é preciso ficar perto 3,5 s (calibração). Sair de perto cancela.
  - A bússola aponta o próximo passo da cadeia, com uma seta relativa à direção do jogador. Só o farol do próximo passo fica aceso.
  - Cada efeito vem da estação certa: céu e pressão da Usina, água do Aquífero, verde e O₂ do Biodomo.
- **Jetpack:** segurar Espaço (do chão também, depois de 0,18 s).
  - O empuxo leva a velocidade vertical a +5 m/s (+3,2 m/s andando), com inércia.
  - Energia para ~9 s de voo. Recarrega no chão depois de 0,7 s. O teto fica a 60 m.
  - No ar a velocidade horizontal é 1,9×.
  - As chamas saem dos bocais (±0,215 m nas costas).
- **Descida pilotada (30/11):** `atualizarDescida` agora é voo livre, em vez do trilho com desvio de ±26 m.
  - Comandos: A/D viram (até ~26°/s); W/S sobem e descem por cima de uma rampa de aproximação automática.
  - Solto, o nariz vira devagar para a base.
  - Raspar no terreno empurra a nave para cima (sem morte).
  - Muito longe, o piloto automático volta.
  - Modo pouso: a ≤ 230 m da base e ≤ 150 m de altura. A ajuda leva ao círculo verde, e fora dele a nave paira a 8 m.
  - O vídeo do traje entra depois do toque.
- **Bug:** o E/"Entrar" durante a descida entrava na viatura que tinha ficado na cidade, e o aviso velho ficava na tela. Agora `entrarOuSairVeiculo` ignora durante cenas.
- **Lua:** `fecharMarteParaLua()` fecha a missão espacial, a superfície e o vídeo antes de embarcar e garante o astronauta.
  - O guerreiro pré-carregado só fica escondido durante o pouso em Marte. Antes ele podia ficar invisível fora dele.

## Soldado HRYZ em Marte (11/12)
- O `guerreiro_marte` do jogo agora usa `videos/biblioteca3d/personagens/hryz_trooper/hryz_trooper_jogo.glb` (modelo do dono feito no Antigravity a partir da folha de referência).
- O original tem 506 mil triângulos (19,6 MB): `otimizar_jogo.py` simplifica por peça e junta numa malha só → 88 mil triângulos, 4,9 MB, 17 materiais.
- O esqueleto é `game_engine` de 53 ossos, então `instalarAnimacoesUniversal` funciona sem adaptação (andar, correr, pular, rolar e mirar testados).
- Lição: modelar armadura "idêntica à arte" por script (placas cortadas do corpo) não chegou ao nível pedido, e o Hunyuan3D com uma vista só deformou as placas. O que funcionou foi um modelo hard-surface completo, só otimizado aqui.
- **Arma em traje volumoso:** a arma aponta para onde a câmera olha (`armas.js`), então foto com câmera de frente põe as mãos nas costas. Para fotos de teste use `__jogo.armaMira([x,y,z])` (null desliga). O Soldado HRYZ tem `armaFrente: 0.2` na def: afasta o fuzil do peitoral, senão a mão direita e a coronha somem dentro da armadura.
- **Fumaça e fogo do foguete (lua.js):** partícula em `THREE.Points` tem tamanho máximo na tela (o código limitava a 64 px), então fumaça grande vira faixa achatada. Agora são quadrados instanciados virados para a câmera (1 chamada de desenho, tamanho em metros, textura de "bolota" feita no canvas). A chama é uma pluma larga no bocal (LatheGeometry), não um cone com a ponta no bocal.

## Cérebro plástico do bandido (missão do refém)
- `jogo/cerebro.js` (lógica pura, testes em `node jogo/testes/cerebro.test.mjs`): sentidos → pesos → emoções (confiança, medo, raiva, curiosidade, cansaço). Os pesos usados se fortalecem (Hebb) e voltam devagar ao normal; até 5 lembranças. Salvo no aparelho em `localStorage['hryz_cerebro_bandido_v1']`, então o bandido lembra do jogador na missão seguinte.
- Em `missao.js`: a negociação continua decidindo a rendição; o cérebro só multiplica o ganho de cada fala (×0,6 a ×1,25) e baixa o limite do pânico com medo alto. O Live recebe `[C.. M.. R.. Q.. K.. lembra:...]` (só números e códigos: palavras de emoção o Live lê em voz alta).
- Mágoa (F): ameaça, xingamento e tiro perto quebram a confiança; enquanto ela não fecha, cada fala convence até ~3× menos, ele exige até 5 falas a mais e nova traição derruba o dobro. Cura com fala boa (−0,02) e com o tempo; atravessa missões a 60%.
- `?cerebro` mostra o painel ao vivo; `?cerebrozero` apaga o cérebro salvo.

## Cérebro do monstro (Musgão, história do portal)
- `jogo/cerebro_monstro.js`: o mesmo `CerebroPlastico` (agora configurável: `new CerebroPlastico(armazem, cfg)`) com emoções afeto, medo, fome, alegria e raiva. Sentidos: banana, carinho, reencontro, ficar junto, ser abandonado (jogador > 25 m), fuga no lado escuro, golpe, tiro perto. Fome sobe sozinha; afeto esquece bem devagar. Salvo em `localStorage['hryz_cerebro_monstro_v1']`.
- Em `historia_portal.js` o cérebro muda o comportamento: distância em que segue (perto quando gosta/tem medo, longe quando bravo/magoado), velocidade (fome), animações (Feliz, Rugir, Cansado) e o ritmo dos golpes na fuga. Em Marte, [E] perto dele dá banana (com fome) ou faz carinho. Tiro perto (`historia.aoTiro`, ligado em `armas.aoAtirar`) assusta e deixa mágoa.
- Painel genérico em `jogo/painel_cerebro.js` (`?cerebro`).

## Bombeiro refeito e tela de campanha (15/12)
- **Fase do Bombeiro** (`jogo/bombeiro.js`, classe `FaseBombeiro`): 3 chamados sorteados em 5 locais (`LOCAIS_BOMBEIRO`), sempre na ordem caçamba → transformador (fogo elétrico) → mercadinho com a Dona Cida presa. O fogo cresce e espalha; o dano do local sobe com a soma das chamas e, a 100%, a operação falha e recomeça em 4 s.
  - Jato: F, clique esquerdo segurado ou o botão 💦 do celular; T troca água/CO₂. O acerto é analítico (cone a partir da câmera, sem raycast). Tanque enche perto do caminhão `bombeiros`.
  - Fogo elétrico: água piora (marca `stats.aguaNoEletrico`); CO₂ apaga; [E] no quadro "CHAVE GERAL" corta a energia e o fogo vira comum.
  - Fogo e fumaça são billboards instanciados (1 desenho por lote, mesmo padrão da fumaça do foguete). Nenhuma PointLight nova: recompila shaders.
  - Teste: `?bombeiroseed=N` fixa o sorteio. `info()` resume o estado.
- **Dona Cida** (`jogo/vitima.js`): `CerebroPlastico` com `CFG_VITIMA` (confiança e pânico). Registrada como NPC externo do Gemini Live (`bombeiro_vitima`, voz Leda); [E] perto dela manda uma frase calma pronta pelo mesmo caminho do chat. Fogo a menos de 2,6 m sobe o pânico; sem fogo perto e com o bombeiro junto, ele desce (`sem_fogo`). Segue quando pânico ≤ 0,42 e confiança ≥ 0,42; trava se o pânico passar de 0,72 no caminho. Lição: com repouso de pânico alto (0,85) e sem o sentido `sem_fogo`, ela nunca se acalmava depois do fogo apagado.
- **Campanha** (`jogo/campanha.js`): `FASES_CAMPANHA`, `ArmazemCampanha` (localStorage `hryz_campanha_v1`, guarda o melhor resultado e soma critérios de partidas diferentes) e `TelaCampanha` (botão 🗺️ Campanha na sala e cartão de resultado com estrelas, recorde, "Jogar de novo"). Policial: 3 critérios da negociação; astronauta: uma estrela por etapa (pouso em Marte, terraformação, volta do lado escuro); fases por tempo usam `criteriosPorTempo`.
  - Lição: o "Jogar ▶" de um cartão chamava `sala.elJogar.click()` logo depois de `sala.escolher`, com o botão ainda desabilitado ("Carregando…") → nada acontecia. Agora espera o botão liberar.
  - Lição: cartão de grade com `overflow:hidden` pode encolher até 0 (mínimo automático do grid vira 0); usar `grid-auto-rows:max-content`.
- Testes no Node: `node jogo/testes/bombeiro_campanha.test.mjs`.

## Atualização grande (dezembro): sala, mapas, corrida, cidade viva
- **Sala** (`jogo/sala.js` + `jogo/sala_fundo.js` + `jogo/interface.css`): abas Mapas, Personagem, Veículo e Local. O que está escolhido aparece em arte de tela cheia, com zoom lento, paralaxe e partículas do lugar. Enquanto a arte cobre a tela (`sala.cobre`), `passo()` não chama `renderer.render`: a sala não esquenta o celular. "A pé" usa a arte do personagem. Sem arte, aparece o mundo 3D.
- **Artes** (`jogo/sala/arte/`), três passos:
  1. `node extrair.js <pasta> pers|veic|cidade|pista|obra` (com `THREE_DIR` e o jogo no ar em `PORTA`): congela os modelos do próprio jogo na pose e exporta GLB.
  2. `blender -b -t 2 -P criar_artes.py -- <pasta_glb> <saida> <arte>… [--rapido]`: monta a cena e renderiza no Cycles. Artes: `pista selva mapa_cidade mapa_rodovia mapa_canteiro lua marte locais pessoas pers_lua pers_marte pers_selva veiculos`. `EX=id1,id2` faz só alguns.
  3. `python3 converter.py <saida>`: grava `jogo/sala/fundos/*.webp` e `jogo/sala/cartas/*.webp`.
- **Autódromo HRYZ** (mapa Pista): `pistas.js` (peças → fita 3D), `pista_fisica.js` (física sem Three.js), `pista_cenario.js` e `autodromo.js`. Cena e câmera próprias; `passo()` sai cedo quando `autodromo.ativa`. Três pistas (praia, cânion, órbita), 4 carros, 3 voltas, recorde em `hryz_pista_v1`. Abrir por script: `__jogo.abrirPista()`, `__jogo.pista()`.
- **Fases aprofundadas:** `corrida.js` (GP Supersônico, 3 provas), `chefe_trex.js` (Rei da Selva em 3 etapas), `obra.js` (HRYZ TOWER em 4 etapas), `descobertas.js` (12 cartões com fonte).
- **Cidade viva** (`vida_urbana.js`): dia de 16 minutos e eventos no passeio livre. `garagem.js`: neon por pontos e rastro por estrelas, nada é gasto. `musica.js`: Kevin MacLeod CC BY 4.0, volume máximo de 30%. `menu.js`: um botão só.
- Testes: `node jogo/testes/{pistas,bombeiro_campanha,cerebro}.test.mjs`.

## Carros HRYZ e versão de longe
- **Carros do Blender:** `videos/biblioteca3d/veiculos/carros_hryz/` (`carrosGLB.js`). Entram no jogo por `frotaCanal` com os ids antigos (`sedan-sports`, `race`, `race-future`, `suv-luxury`, `suv`). `focoAlt` por carro deixa os baixinhos acima do velocímetro; `capoY`/`capoZ` posicionam a 1ª pessoa.
- **GLB quantizado:** no r160 `InterleavedBufferAttribute` não tem `getComponent`; ler com `getX/getY/getZ/getW` ao passar para Float32.
- **Versão de longe** (`jogo/lod_veiculos.js`): junta cada veículo distante em 1 desenho (2 à noite), feito a partir do próprio modelo por agrupamento de vértices. Quem consulta "o veículo está à vista?" deve olhar `v.obj.visible || v.longe?.visible`. Medido em seis pontos da cidade: na fila de carros, leve 268 → 164 desenhos e alto 648 → 417; onde não há carro longe, não muda nada.
- **Arte refeita da sala:** o `sw.js` guarda webp pelo endereço completo. Trocar a imagem no mesmo caminho exige `?v=N` (`novaArte` em `jogo.js`), senão o celular mostra a antiga.

## Desempenho no celular: luz pintada, KTX2, 30 quadros e batida justa
- **Luz pintada** (`jogo/luz_pintada/`): sombra e claridade da cidade já calculadas. `assar.js` fotografa a altura da cidade vista do sol, `preparar.py` gera `chao_dia/noite.ktx2` (R = sol, A = céu aberto) e `altura_dia/noite.png`. `pintar(mat)` ensina o material a ler a luz; `pintarObjeto(obj)` faz isso no objeto inteiro. **Mudou prédio, árvore ou rua: assar de novo.** Se a textura falhar, volta a sombra calculada (`?semluz` força isso).
- Com a luz pintada, a sombra calculada cobre só 12 m (Média) ou 18 m (Alta) em volta do jogador. Lua e Marte continuam com a sombra grande.
- **Materiais simples** (`MAT_MEDIO` em `cidade.js`): chão, parede e vegetação usam Lambert + cor do céu na Média e na Alta. O material realista neles custava metade do quadro e quase não aparecia. Vidro, metal e rua molhada continuam realistas.
- **KTX2** (`jogo/tex/`): cópias dos GLB com textura de celular; `jogo/texturas.js` troca o endereço sozinho pelo `mapa.json` e volta ao original se falhar. Os 15 modelos caem de ~460 MB para ~83 MB de memória. Mudou o modelo: rodar `comprimir.mjs` e subir `VERSAO`. `?semktx` desliga.
- **Relevo cinza ligado como mapa de normais** dá pontos pretos (era o caso do Soldado HRYZ). `comprimir.mjs` converte sozinho.
- **30 quadros firmes** é o padrão no celular; o próximo quadro tem hora marcada. A resolução automática compara com `limiteQps` (antes comparava com 60 e, a 30, a imagem caía sempre para o mínimo).
- **Colisão de veículo**: `formaVeic(v)` mede o modelo e cria uma fila de círculos da largura do carro. Antes era um círculo do comprimento, que batia a 1 m da parede. `moverVeiculo` também anda em passos curtos (não atravessa parede fina) e desliza de raspão.
- **Medir sem GPU:** textura comprimida é lentíssima no llvmpipe; o `getExtension` de compressão deve ser desligado no teste para a medida valer.
- Medição (llvmpipe, 890×411, Média, ms por quadro): praça 173→142, fila 243→186, rotatória 155→137, hospital 177→134, prédios 192→141.

## Cidade nova (23/12): quarteirões, casas em que se entra e condomínio com síndico
- **Peças:** `jogo/quarteiroes.js` (prédios e quarteirões), `jogo/moradias.js` (casas com porta que abre sozinha, móveis e quintal), `jogo/condominio.js` (Vista HRYZ: portaria, elevador, 5º andar, apto 52, síndico), `jogo/cidade_nova/` (fotos das fachadas). `jogo/testes/predios.html` mostra os prédios sem abrir o jogo.
- **Fachada = foto feita no Blender.** `videos/biblioteca3d/cidade_nova/fachadas.py` modela 8 estilos × 8 peças (janela, sacada, loja, entrada…) e fotografa um atlas de 4096 px, mais um de luzes acesas para a noite. Cada prédio usa um material só; a cor de cada um vem do vértice.
- **Colisor exato:** quem cria a parede cria a caixa de colisão. Casa e portaria são ocas: só as paredes seguram, e o vão da porta fica livre. Nunca usar a caixa do modelo inteiro.
- **Miudezas (`new Lote(true)`):** grades, vasos, bancos e flores vão sozinhos para o grupo `finoGroup`, que só aparece de perto, em **todas** as qualidades. Não usar o grupo de decoração para coisa com colisor, porque o Leve o esconde e sobra um banco invisível.
- **Câmera:** `folgaCamera` (jogo.js) aproxima a câmera quando há parede atrás; telhadinho de varanda só existe para ela (`moradias.varandas`). Dentro de cômodo, `comodoEm` limita ao cômodo.
- **Mudou prédio, árvore ou rua? Reassar a luz:** `assar.js` (altura_dia, altura_noite, ceu, em paralelo, ~40 s) → `preparar.py` dia e noite em paralelo (~35 s) → subir `?v=` em `luz_pintada.js`. Também refazer as artes da sala (`extrair.js cidade` → `criar_artes.py mapa_cidade locais` com `fachadas.png` na pasta dos GLB → `converter.py`) e o `?v=` em `novaArte`.
- **Pontos fixos** (missão, incêndios, cães, cones, descobertas): depois de mexer nos quarteirões, conferir se algum caiu dentro de um colisor.
- **Medido:** 176 de 176 casas com entrada e saída andando; viatura, esportivo e moto param a no máximo 8 cm da parede; peso por quadro parecido com o da cidade antiga (casas mais leves, praça um pouco mais pesada no Médio).
- **Arena HRYZ** (mapa Arena, 3 contra 3 visto de cima): tudo em `jogo/ARENA.md`. Módulos `arena*.js`; teste rápido sem a cidade em `/jogo/testes/arena.html?graf=leve|medio|alto|ultra`. Lições: `ShaderMaterial` em plano deitado precisa de `DoubleSide` (as marcas do chão sumiam); mudar os limites da câmera de sombra exige `updateProjectionMatrix()`; luz emissiva forte vira branca no ACES (usar cor cheia com `toneMapped:false` ou intensidade perto de 1); multidão de robôs = um desenho por classe, com as matrizes dos ossos numa textura; herói atrás de parede = cópia da malha com `GreaterDepth` desenhada antes dele; modelo pesado para o jogo = `personagens/arena/enxugar.py` (reduz e assa tudo numa textura).
- **Pelo em cartões, versão leve** (`personagens/arena/enxugar_monstro.py`): sortear mechas inteiras (5.200 → 1.100) e engordar cada uma em volta do próprio meio cobre a mesma área com 1/5 dos triângulos. De cima e de longe o pelo parece mancha preta: clarear a cor do pelo mais que a do corpo.
- **Água em volta de plataforma**: a malha da água tem de passar **por baixo** da pedra; cortada na borda, aparece um recorte serrilhado em quadrados.
- **Arena, chão bonito e leve** (`arena_tinta.js`): textura de baixa resolução só para cor geral + máscaras (laje, terra, água) + grão repetido em coordenada do mundo = nítido de perto com ~1,3 MB. Linhas e juntas de metal são desenhadas por conta no shader. Ruído: ler de uma textura pequena que repete sai mais barato que sortear na conta. Diretiva `#` de GLSL precisa de quebra de linha antes ao juntar textos; avesso de folha fica preto se não usar `normal = normalize(vNormal)`; soma de senos na água vira listra (usar ruído que repete).
- **`onBeforeCompile` + níveis de gráfico:** guardar um conjunto de materiais por nível e só trocar `o.material`: muda na hora, no meio da partida.
- **Arena, golpe de muitos acertos:** somar os números de dano do mesmo alvo num só (`_num` com `soma`), senão viram uma pilha ilegível. Fotografar efeitos em campo aberto, longe das torres (0,0), e esperar ~0,4 s depois de um arrasto por CDP antes de medir.
- **Arena, bloco novo de habilidade:** entra em `arena_regras.js` (regra), no `_evento`/`_desenha` de `arena.js` (visual e som) e em `_habs` de `arena_bots.js` (senão o computador usa errado); depois simular ao menos 8 partidas.

## Palco 3D da sala: o modelo escolhido gira de verdade (26/12)
- `jogo/giro.js` (`Giro`): gira sozinho devagar, o dedo ou o mouse gira na mão com embalo e depois ele volta a rodar. `ligar(elemento, vale(evento))`. Serve à sala e à escolha de herói da arena.
- `jogo/sala_palco.js` (`SalaPalco`): nas abas Personagem e Veículo desenha só o modelo num pedestal com a marca; o fundo é a arte do lugar desfocada. A cidade **não** é desenhada, então cabe resolução cheia (`NITIDEZ_PALCO`) até no Leve. O modelo é **emprestado** do mundo só durante o quadro (`o.parent` trocado e devolvido): não duplicar GLB.
- O tamanho sai do espaço livre real (topo de `#sala-grade`), porque a fila de cartões muda de altura por aba e por aparelho.
- **Armadilha:** `camera.setViewOffset(larguraTotal, alturaTotal, …)` troca `camera.aspect` por larguraTotal/alturaTotal. Passar `innerWidth, innerHeight`; com 1000×1000 o modelo saiu esticado (policial gordo, carro fora da tela).
- Teste: `__jogo.palco().giro.ang` antes e depois de arrastar.

### Arena: força dos heróis, sons e punhos (26/12)
- Medir antes de mexer: partidas inteiras de bots (`node jogo/testes/arena.test.mjs 16 5`) e duelos um contra um. O dono sente o duelo, não a média da partida.
- Sons: gravações reais livres, com 2 ou 3 variações por golpe e um compressor no fim (`jogo/sons/arena/gerar_sons_arena.py`). Sintetizado soa "básico".
- Saraivada: `arena_punhos.js` recorta o antebraço e a mão do próprio herói e repete em `InstancedMesh`. Golpe tem que mostrar a mão, não clarão.

### Multidão de pedestres (30/12)
- O limite de 2/3/5 pedestres vinha do desenho (~22 malhas por pessoa), não do comportamento. Agrupado, 16 pessoas na tela gastam ~9 desenhos.
- Para assustar os pedestres: `cidade.multidao?.povo.perigo(x, z, raio, forca)`. Para outro lugar com gente (parque, estádio): acrescente o caminho em `extras`, em `cidade.js`.
- Cada pessoa mantém o formato antigo (`n.p.obj.position`, `n.p.obj.visible`, `n.morto`), que poderes, cães e atropelamento usam.
- `clipe` que não repete: a última amostra volta para a pose de descanso; grave até 0,08 s antes do fim.
- Contar desenhos: envolva `renderer.renderBufferDirect`. Subtrair `renderer.info` com e sem o objeto engana, porque sombra e reflexo alternam entre os quadros.
- Testes: `node --test jogo/testes/multidao.test.mjs`. Falta medir quadros por segundo e calor em celular de verdade.

## Vida de Formiga (30/12): fase em mapa próprio, escala de formiga
- Abre pela sala (mapa `formigas`) ou por `?formigas`. Só é baixada quando alguém abre. 1 unidade = 1 cm; pessoas ×100.
- Arquivos: `formigas.js` (tela, câmera, desenho), `formigas_vida.js` (regras; roda no Node), `formigas_missoes.js` (6 espécies × 4 missões), `formigas_mapa.js` (o quintal inteiro como formas sólidas), `formigas_regras.js` (andar em qualquer superfície e achar rota), `formigas_cena.js` (materiais e modelos), `formigas_corpo.js` (formigas em grupo), `formigas_lente.js`, `formigas_som.js`.
- Estrelas da campanha: 1, 3 e 6 espécies completas. Progresso no `localStorage`.
- **Teste:** `node jogo/testes/formigas.mjs [espécie] [missão]`: um robô joga cada missão até o fim, sem tela. Rodar as 24 depois de mexer em mapa, regras ou missões.
- Sólido novo no mapa: conferir se não criou fresta mais estreita que a formiga (o robô mostra "empacou").
- Pessoa pisando: `Pessoa.pisaEm(s)` acerta o passo da simulação e `_compasso` acerta o do modelo. Mexeu num, confira o outro.
- Planta com `balanca` some em pontinhos quando fica entre a câmera e a formiga (`LUZ.uJog`).
- Peso por quadro no quintal: Leve 0,5 milhão de triângulos, Médio 1,1, Alto 2,1 (3 com o exército inteiro carregando). Não medido em celular de verdade.
