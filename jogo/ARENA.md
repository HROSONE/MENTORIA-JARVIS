# ARENA HRYZ: batalha de heróis vista de cima (plano, 25/12)
Pedido do dono: um modo no gênero do Arena of Valor (heróis contra heróis, torres e núcleo), com os heróis do jogo e espaço para colocar novos. Usamos as **regras do gênero**; mapa, heróis, nomes, desenhos e sons são nossos.

## O que foi estudado
- Vence quem destrói o núcleo inimigo; antes disso é preciso derrubar as torres de uma rota inteira ([ONE Esports](https://www.oneesports.gg/arena-of-valor/arena-of-valor-beginners-guide-tips-and-strategies-everyone-should-know/), [Samurai Gamers](https://samurai-gamers.com/arena-of-valor/match-guide-beginners-guide-part-12/)).
- O 5 contra 5 tem 3 rotas com 3 torres por lado em cada uma; o 3 contra 3 usa mapa bem menor, com 1 torre e o núcleo; o 1 contra 1 tem uma rota só ([modos](https://samurai-gamers.com/arena-of-valor/game-modes-overview/)).
- Entre as rotas fica a selva: monstros dão ouro e força, e dois chefes dão vantagem ao time todo ([rotas e selva](https://samurai-gamers.com/arena-of-valor/lane-jungle-guide/)). Os tempos exatos variam entre as fontes, então os nossos são próprios.
- Tela: direcional à esquerda, ataque grande à direita com as habilidades em volta e a suprema acima ([tela](https://samurai-gamers.com/arena-of-valor/the-in-game-screen/)).

## O mapa (imagem do dono, 26/12)
- 3 contra 3: você + 2 aliados contra 3 inimigos, todos controlados pelo jogo no começo. Três níveis de adversário.
- **Top, Mid e Bot**, com **2 torres por caminho em cada lado** (12 no total). Torre: 5.000 de vida. Núcleo: 15.000 (3 vezes).
- Lago em diagonal, cortado pelo caminho do meio, com duas cachoeiras e uma plataforma em cada metade. Selva com pedras, moitas para se esconder e o **monstro do lado escuro da Lua** (pedido do dono): seis pequenos nos acampamentos e dois gigantes nas plataformas do lago. A cor dos olhos e do anel diz o prêmio. Modelo leve em `videos/biblioteca3d/personagens/arena/monstro_arena.glb` (feito por `enxugar_monstro.py`: ~11,7 mil triângulos, 3 desenhos, 6 animações), com as vozes aprovadas de `jogo/sons/monstro/`. Base metálica com a marca HRYZ ANIMATION.
- Torre de trás só recebe dano depois da da frente; o núcleo, só depois de um caminho inteiro. Torre atira primeiro nos robôs; se você bater num herói perto dela, ela vira para você.
- Morreu: espera e volta na base. Voltar à base: 7 s parado, com barra na tela (andar, atacar ou levar dano cancela). Purificar: devolve 25% da vida e tira lentidão e atordoamento, a cada 45 s.
- **Plataforma dos heróis** (pedido do dono): larga, com seis lugares, no canto **atrás do núcleo** (`MAPA.fontes`). É onde se nasce, se volta e se cura depressa (20% por segundo; perto do núcleo, 10%).
- **Cruz verde** giratória atrás de cada uma das 12 torres (`MAPA.cruzes`, `CRUZ`): devolve 20% da vida, tira a lentidão e volta em 35 s. Qualquer herói machucado pega, dos dois times.
- **Base de cura** nas curvas de Top e de Bot (`MAPA.santuarios`, `SANTO`): aos 40 s nasce um guardião de olhos verdes. Quem vence recupera 35% da vida e ganha poder por 40 s (20% mais dano, 8% mais velocidade); a base fica curando o time dele por 18 s. O guardião volta em 70 s.
- Ouro e nível: robôs, monstros, torres e heróis. A habilidade dourada abre no nível 4. O ouro melhora o herói sozinho.
- Guardiões do lago: um dá força ao time e às tropas, o outro dá ouro.

## Os robôs (imagem do dono)
Infantaria (lâmina e escudo), Atirador (duas armas), Canhão de cerco (80% mais forte contra torre) e Titã (aparece com o caminho aberto). **Mudam com o tempo**: nível I até 2:30, II até 5:00 e III depois; ganham vida, ataque, peças novas e luz mais forte.

## Heróis
| Herói | Papel | 1 | 2 | Suprema |
|---|---|---|---|---|
| Guerreiro HRYZ | Guerreiro | Investida que atordoa | Escudo de plasma | Impacto orbital |
| Kael | Abençoado | Rajada rubra em linha | Pulo celeste | Rocha do destino |
| Ben | Acorrentador | Três correntes (cai de cima, reta, girando) | Gancho (puxão reto ou meia-lua) | Tormenta de correntes |
| Velocista | Ataque rápido | Corte relâmpago (11 m na direção escolhida; deixa uma marca por 4,5 s, apertar de novo volta até ela) | Saraivada (2 s de socos, 10 por segundo) | Ciclone (gira 2,6 s, suga e bate) |

**Herói novo = uma ficha** em `arena_herois.js` (vida, ataque, velocidade e 3 habilidades montadas de blocos: avanço, linha, salto, pedra, escudo, rápido…), o modelo leve em `videos/biblioteca3d/personagens/arena/` (feito com `enxugar.py`: até 18 mil triângulos, uma textura só), os gestos em `GESTOS` (`arena_atores.js`) e 3 ícones em `ICONE` (`arena.js`). Faltam o arqueiro, o atirador e os outros que o dono vai mandar.

### A corrente branca do Ben (pedido do dono, 28/12)
- **Regras** em `arena_regras.js`: `_fio` (3 formas em sequência, `cargas` na ficha), `gancho` (`_anda_gancho` e `_decide`), `tormenta` e a passiva `_correnteViva`. Desenho em `arena_corrente.js` (elos em `InstancedMesh`, sai sempre da mão direita).
- **Gancho:** enrosca em torre, núcleo, muro, cerca, herói ou monstro (robô só apanha). Preso: apertar de novo vai reto; com direção para o lado (arrasto do botão, direcional ou WASD) vai em meia-lua; segurando o botão dá a volta inteira; apertar no ar solta. Sem escolha em 1,2 s, vai reto. Errou: espera pela metade.
- **Passiva:** só enche correndo; não provoca torre nem acorda monstro da selva.
- **Times:** com 4 heróis ou mais, os outros dois do time e os três rivais são sorteados.
- **Testes:** `node jogo/testes/ben.test.mjs` (cada poder em números) e `arena.test.mjs`.

## Controles
- Celular: direcional à esquerda; à direita, ataque (mira sozinho; **tocar num inimigo, torre ou núcleo escolhe o alvo**), 3 habilidades (toque = mira automática; arrastar = mirar), purificar e voltar à base. **Arrastar a metade direita da tela olha em volta** e tocar ou arrastar no minimapa mostra o lugar; ao soltar, a câmera espera 1,3 s e volta para o herói (na hora, se ele andar).
- Computador: WASD ou botão direito anda, clique ou J ataca (vale o alvo sob o mouse), Q/E/R habilidades com mira no mouse, F purifica, B base. Botão do meio do mouse arrasta a câmera; no minimapa, clique mostra e botão direito manda o herói andar até lá.

## Ajustes durante a partida (`ajustes()` em `arena.js`)
Botão ao lado de Pausar (também na pausa e na escolha do herói): Gráfico (Auto, Leve, Médio, Alto, Ultra), Quadros (Auto, 30, 60), Sombras, Câmera, Efeitos sonoros, tamanho dos Botões (celular), Tremor, Números de dano e contador de quadros. O gráfico troca na hora, sem recomeçar. No Auto começa pelo aparelho e desce um nível sozinho se pesar (`aliviar()`). Fica salvo no aparelho.

## Técnica
- `arena_tinta.js`: as pinturas vivas do mapa (chão com grama, terra e lajes nítidas de perto, rocha com musgo, folhas com vento, água com espuma, fogo, sombra de nuvem) e a tabela `NIVEIS` dos gráficos. Vale igual em Lambert (Leve, Médio) e Standard (Alto, Ultra).
- Malhas grandes são cortadas em 15 pedaços (`_fatia`): a câmera só desenha os que aparecem.
- `arena_regras.js`: a partida inteira sem desenho, 30 passos por segundo, movida a comandos (um dia dá para ligar jogadores pela internet; precisa de servidor). Testes: `node jogo/testes/arena.test.mjs`.
- `arena_bots.js` (adversários), `arena_mapa.js` (cenário), `arena_tropas.js` (robôs, monstros, barras, marcas no chão, faíscas), `arena_atores.js` (heróis e gestos), `arena.js` (tela, câmera, controles, som, resultado).
- Página de teste sem carregar a cidade: `/jogo/testes/arena.html?graf=leve|medio|alto|ultra&pr=1` (`&parado` = não anda sozinha).
- Leve para celular: 80 a 90 desenhos e cerca de 230 mil triângulos por quadro. Sombra do cenário calculada uma vez (e de novo quando cai uma torre); robôs desenhados por classe, com os ossos numa textura; barras, marcas e faíscas num desenho cada.
- Quem fica atrás de torre ou pedra aparece como silhueta (desenho extra com teste de profundidade invertido).
- Mapa, robôs e pinturas saem por script: `videos/biblioteca3d/cenarios/arena_hryz/` e `videos/biblioteca3d/personagens/robos_arena/`.

## Próximos passos
Monstros da selva e heróis novos do dono; equilíbrio com gente jogando; partida pela internet.

## Escolha do herói
O herói gira sozinho e gira com o dedo ou o mouse (`giro.js`, o mesmo da sala). O toque vale só na área vazia da tela `.ar-esc`.

## Sons, punhos e equilíbrio (26/12)
- **Sons:** gravações CC0 em `sons/arena/` (uma folha só, `arena.ogg` + `arena.json`, 27 sons e 53 variações). `Som.grava` sorteia a variação e muda um pouco o tom; o sintetizado ficou de reserva. O `_v` do JSON troca a versão no cache.
- **Saraivada:** `arena_punhos.js` assa o antebraço e a mão do próprio herói no auge do soco e repete a malha (2 desenhos por herói). Serve para qualquer herói novo com ossos `lowerarm/hand` ou `Antebraco/Mao`.
- **Guerreiro HRYZ mais fraco:** menos vida, dano, defesa e velocidade. Medir sempre um contra um (vida que sobra) além das partidas inteiras de `testes/arena.test.mjs`.

