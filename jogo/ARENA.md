# ARENA HRYZ: batalha de heróis vista de cima (plano, 25/12)
Pedido do dono: um modo no gênero do Arena of Valor (heróis contra heróis, torres e núcleo), com os heróis do jogo e espaço para colocar novos. Usamos as **regras do gênero**; mapa, heróis, nomes, desenhos e sons são nossos.

## O que foi estudado
- Vence quem destrói o núcleo inimigo; antes disso é preciso derrubar as torres de uma rota inteira ([ONE Esports](https://www.oneesports.gg/arena-of-valor/arena-of-valor-beginners-guide-tips-and-strategies-everyone-should-know/), [Samurai Gamers](https://samurai-gamers.com/arena-of-valor/match-guide-beginners-guide-part-12/)).
- O 5 contra 5 tem 3 rotas com 3 torres por lado em cada uma; o 3 contra 3 usa mapa bem menor, com 1 torre e o núcleo; o 1 contra 1 tem uma rota só ([modos](https://samurai-gamers.com/arena-of-valor/game-modes-overview/)).
- Entre as rotas fica a selva: monstros dão ouro e força, e dois chefes dão vantagem ao time todo ([rotas e selva](https://samurai-gamers.com/arena-of-valor/lane-jungle-guide/)). Os tempos exatos variam entre as fontes, então os nossos são próprios.
- Tela: direcional à esquerda, ataque grande à direita com as habilidades em volta e a suprema acima ([tela](https://samurai-gamers.com/arena-of-valor/the-in-game-screen/)).

## Primeiro mapa: 3 contra 3, cerca de 8 minutos
- Você + 2 aliados contra 3 inimigos, todos controlados pelo jogo no começo.
- 2 rotas, 2 torres por rota em cada lado, 1 núcleo por time, rio no meio, 4 acampamentos de monstros, moitas para se esconder e 1 chefe.
- A cada 25 s saem robozinhos dos dois núcleos e marcham pelas rotas. Torre atira primeiro no robozinho; se você bater num herói perto dela, ela vira para você.
- Torre de trás só recebe dano depois da torre da frente; núcleo, só depois de uma rota inteira.
- Ouro e nível: último golpe em robozinho, monstro, torre e herói. Níveis 1 a 10; a suprema abre no 4. Ouro melhora o herói sozinho (ataque, vida ou velocidade), sem loja complicada.
- Morreu: espera de 6 a 25 s e volta na base. Botão de voltar à base (6 s parado).
- Chefe do rio (aos 3 min): o time que derrota ganha força e uma onda de robôs grandes.

## Heróis do lançamento (modelos já existem)
| Herói | Papel | 1 | 2 | Suprema |
|---|---|---|---|---|
| Kael | mago | Rajada vermelha em linha | Super pulo que cai batendo | Levanta uma pedra gigante e arremessa |
| Velocista | assassino | Corte rápido que atravessa | Vulto: fica rápido e difícil de acertar | Supersônico: 5 golpes em volta |
| Soldado HRYZ | atirador | Tiro perfurante | Granada | Chuva de tiros em leque |
| Musgão | tanque | Soco no chão que atordoa | Casca: segura dano | Rugido que puxa a atenção de todos |
| Bombeiro | suporte | Jato de água que empurra | Kit que cura aliados | Muralha de espuma que deixa lento |
| Astronauta | controle | Granada de gravidade que puxa | Mochila a jato | Portal: teleporta o time |

**Herói novo = um arquivo de ficha** (modelo, vida, ataque, velocidade, 3 habilidades montadas de blocos prontos: linha, área, salto, cura, escudo, puxar, empurrar, lento, atordoar). Não mexe no resto.

## Controles
- Celular: direcional à esquerda; à direita, ataque (mira sozinho no mais próximo), 3 habilidades (toque = mira automática; arrastar = mirar), curar e voltar à base.
- Computador: WASD, clique ou J ataca, Q/E/R habilidades com mira no mouse, F cura, B base.

## Técnica
- Cena e câmera próprias, como a pista de corrida (`autodromo.js`): a cidade fica parada.
- `arena_regras.js`: a partida inteira sem desenho (roda e é testada no Node, com heróis de computador jogando entre si para equilibrar).
- `arena_mapa.js` (cenário), `arena_herois.js` (fichas), `arena_bots.js` (inteligência), `arena.js` (tela, câmera, efeitos).
- Celular: câmera fixa de cima, luz pintada, robozinhos desenhados todos de uma vez, 30 quadros.
- Partida pensada em "comandos" (andar, usar habilidade), para um dia dar para ligar jogadores pela internet. Isso precisa de servidor e fica para depois.

## Etapas
1. Regras e partida testada só em números. 2. Mapa, câmera e controles jogáveis com Kael e Velocista. 3. Os 6 heróis e a inteligência dos adversários. 4. Efeitos, sons, tela de escolha, resultado. 5. Teste no celular, equilíbrio e entrega. Depois: mapa 5 contra 5 com 3 rotas.
