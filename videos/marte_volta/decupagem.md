# Se você fosse pra Marte hoje, quando ia voltar?

Vídeo longo, 16:9, 1920x1080, 30 quadros por segundo no material real da Nasa e no 3D. Three.js com llvmpipe, modelos feitos no Blender.
Roteiro do dono em `roteiro.md` (nenhuma palavra muda sem ele pedir). São 1.416 palavras: 8 a 9 minutos de voz sem as pausas, mais os momentos em que a ação corre sozinha.


> **Regra nova do dono (26/12):** fazer todas as cenas direto, sem pedir para passar à próxima. Quando uma cena ganhar trilha, perguntar se a trilha está boa, sem parar as outras. A narração dele já chegou.

> **Jeito de trabalhar (dono, 26/12): cena por cena.** Mandar cada cena pronta, com som; ele aprova ou diz o que mudar (imagem e som). Só seguir para a próxima depois disso.
> **Som (dono, 26/12):** a primeira prévia do espaço, só com zumbido e motor abafado, foi reprovada. Som tem de ter trilha de cinema, impacto e um efeito para cada movimento, sempre gravação real. Fontes e créditos em `som_espaco.py`.


> **Cena 1 (espaço): APROVADA pelo dono em 26/12.** trilha **Epical Drums 01** (Mixkit), a opção 5. Reprovadas: "Titan" e os sons lentos e abafados. Efeito nº 15, "tensão subindo" (riser), reprovado e tirado: não usar riser nas outras cenas. Ele ouviu os 19 efeitos um por um (`lista_fx.py` gera o vídeo numerado).

> **Cena 2 (quarto, b13+b14): APROVADA pelo dono em 26/12, com a música A (violão).** 14,4 s, `blender/cenas_quarto_m.py` + `som_quarto.py`. Duas músicas para o dono escolher: A = Our Journey (Mixkit 1073, violão, trecho 9,9 s, -28,5 dB), B = Happy Home (Mixkit 801, trecho 1,9 s, -29,5 dB). Sem riser.

> **Cena 3 (cabine, c2+c3): trilha APROVADA pelo dono em 26/12/2026** (“Ta boa sim”). Fazer todas as outras cenas sem esperar; perguntar só da trilha.


> **Segundo corte (26/12):** o dono conferiu a lista de erros e mandou tirar só os itens 1 a 12 (repetições e sobras da voz), mantendo o vídeo acima de 8 minutos. Imagens repetidas e dúvidas ficam como estão. Recados soltos da gravação: conferidos, nenhum entrou. Tempos novos em `cortes2.py`; `linha.json` continua no tempo antigo.

## 1. Fatos conferidos (26/12/2026)

| Frase do roteiro | Situação | Fonte |
|---|---|---|
| Ida de seis a nove meses; Lua em poucos dias | certo | [Nasa, Patrick Chai](https://www.nasa.gov/general/what-it-takes-to-get-us-to-mars-and-back-featuring-patrick-chai/) |
| Janela a cada dois anos e pouco (26 meses) | certo | mesma |
| Espera de um ano a um ano e meio; uns três anos no total | certo: 300 a 500 dias lá; 3 a 3,5 anos no caminho econômico | mesma |
| Três naves a caminho: uma do Japão e as gêmeas da Nasa | certo: MMX saiu em 20/10/2026; Escapade chega em setembro de 2027 | [Jaxa](https://global.jaxa.jp/press/2026/10/20261020-1_e.html), [Nasa](https://science.nasa.gov/science-research/heliophysics/nasas-escapade-completes-powered-earth-flybys-now-en-route-to-mars/) |
| Gêmeas esperaram quase um ano | certo: saíram em 13/11/2025 e partiram em 7 e 9/11/2026 | mesma da Nasa |
| Gente em Marte não tem data | certo | [Mars Progress](https://marsprogress.com/learn/when-will-humans-land-on-mars/) |
| Duas horas de exercício por dia | certo, mas a página citada no roteiro não diz isso; trocar a fonte | [Nasa](https://www.nasa.gov/general/astronaut-exercise/) |
| Xixi e suor viram água limpa | certo: 98% da água volta | [Nasa](https://www.nasa.gov/missions/station/iss-research/nasa-achieves-water-recovery-milestone-on-international-space-station) |
| Polyakov: médico, mais de um ano, saiu andando, "dá pra ir pra Marte" | certo: 438 dias. A frase é relatada ("teria dito") | [Space.com](https://www.space.com/valery-polyakov-cosmonaut-obituary) |
| Quase vinte mil por hora; sete minutos | certo: 19.500 km/h | [Nasa](https://www.jpl.nasa.gov/news/press_kits/mars_2020/landing/mission) |
| Pedido de socorro demora mais que o pouso | certo: na chegada de setembro de 2027 o recado leva uns 16 minutos (conta nossa) | conta com as órbitas |
| Paraquedas sozinho não segura nave com gente | certo: robô de 1 tonelada contra 50 a 100 | [Planetary Society](https://planetary.org/articles/challenges-facing-the-human-exploration-of-mars) |
| Pôr do sol azul; Terra como a estrela mais forte | certo | [Nasa](https://science.nasa.gov/resource/sunset-at-mars-gale-crater-curiosity), [Nasa](https://www.jpl.nasa.gov/news/nasa-mars-rover-curiosity-sees-evening-star-earth/) |
| O Sol no meio, de dois em dois anos, umas duas semanas | certo | [Nasa](https://www.jpl.nasa.gov/news/whats-mars-solar-conjunction-and-why-does-it-matter/) |
| Parabéns só uma vez, no primeiro ano | certo: agosto de 2013 | [Nasa](https://svs.gsfc.nasa.gov/11331), [Nextgov](https://nextgov.com/emerging-tech/2017/08/why-curiosity-rover-stopped-singing-happy-birthday-itself/140176) |
| "o robô que ficou mais tempo trabalhando **em Marte**" | **ajustar**: o recorde é **no chão** de Marte. A sonda Odyssey ficou 25 anos em volta do planeta | [Nasa](https://www.jpl.nasa.gov/news/nasas-curiosity-mars-rover-becomes-longest-operating-surface-mission/) |

### Sugestões (o dono decide)
1. **Ajuste necessário:** "Agora em dezembro ele virou o robô que ficou mais tempo trabalhando **no chão de** Marte."
2. **Responder o título com um ano:** depois de "uns três anos da sua vida", dizer "Se você saísse hoje, só voltava lá por 2029 ou 2030."
3. **O silêncio cai na estadia:** quem saísse agora pegaria o Sol na frente em **março de 2028**. Dá para dizer a data.
4. **Hora certa de postar:** Marte fica mais brilhante em 19 de fevereiro de 2027 ([Sky at Night](https://www.skyatnightmagazine.com/advice/skills/mars-opposition)). Postando em janeiro, quem procurar o pontinho laranja encontra fácil à noite.

## 2. Direção

- **Protagonista:** o Henrizinho é o "você". Uma história só, da mala na cama até a porta de casa.
- **Objeto que conta a história:** o pote de pão de queijo. Cheio na mala, voando na nave, vazio na porta.
- **Segundo fio:** o celular com os áudios da mãe. A espera entre um e outro mostra a distância.
- **Cor por lugar:** casa quente; nave azul-clara; Marte laranja com céu cor de areia; pôr do sol azul; noite azul-escura com o rosto iluminado.
- **Nada escuro demais:** no espaço, a nave e o rosto têm sempre luz de lado.
- **Títulos na tela:** máquina de escrever para data e lugar, documentário para os números.
- **Marca:** HRYZ no foguete, no traje, na mala e no pote. Nenhum logotipo de agência.
- **Sem peso é sem peso:** cabelo, cordão, pote e mala flutuam, e ninguém pisa no chão da nave.

## 3. Cenas

Plano: GPG geral aberto, PG geral, PM médio, PC close, PD detalhe.

### Começo
| Nº | Feito com | Fala | Plano e câmera | Passagem |
|---|---|---|---|---|
| a1 | **real + 3D** | quanto tempo ia levar pra chegar em Marte? | GPG: Marte inteiro, enorme, já girando; a nave minúscula entra pela frente; avanço | mergulho até o chão |
| a2 | 3D | por que ninguém pode ir no dia que quer... nem voltar | PC de baixo: a mão bate no botão de voltar e a tela não obedece | corte no gesto |
| a3 | **real + 3D** | você chega lá e não pode voltar | GPG: nave inteira parada no chão vermelho, ele sentado na mala, de costas; recuo lento | vento de poeira |
| a4 | 3D | Nem com o tanque cheio | PD: ponteiro do tanque no máximo | corte seco |
| a5 | **real** | Nenhuma pessoa pisou... Só robô | PG rente ao chão: marcas de roda, nenhuma pegada | seguir a marca |
| a6 | **real + 3D** | já tocou um parabéns em Marte | PD: uma peça metálica treme, sem mostrar de quem é | escurece rápido + título |

### 1. O dia de ir
| Nº | Feito com | Fala | Plano e câmera | Passagem |
|---|---|---|---|---|
| b1 | 3D | Tudo começa no dia de sair | PM no quarto: ele com a mala, olha o calendário | o círculo do calendário vira órbita |
| b2 | **real + 3D** | Imagina uma pista de corrida | GPG de cima: pista de verdade com duas raias, um carro azul e um vermelho | os carros viram Terra e Marte |
| b3 | desenho | pertinho... um de cada lado | Vista de cima das órbitas; câmera gira com a Terra | contínuo |
| b4 | 3D | jogar uma bola pra um amigo correndo | PG no campinho: ele joga onde o amigo está e a bola passa atrás | mesma ação de novo |
| b5 | 3D | Você joga na frente | PG lateral: agora a bola e o amigo se encontram | a bola vira a nave |
| b6 | **real** | A nave é a bola | PM: a nave cruza o quadro, Terra atrás | contínuo |
| b7 | desenho | miram num pedaço vazio do espaço | Ponto de vista da nave: mira num vazio; Marte entra devagar pelo lado | encaixe no centro |
| b8 | desenho | É uma porta... E fecha | GPG simbólico: porta de luz entre as órbitas, abre e fecha | batida da porta |
| b9 | **real** | ônibus de interior | PG: ponto na estrada de terra, ele chega correndo e o ônibus já vai longe | poeira |
| b10 | desenho | três naves no caminho | GPG: três pontos de luz na mesma curva; título "26/12/2026" | aproximação |
| b11 | **real** | As outras duas são gêmeas... dando volta | PG: as duas sondas em volta de um ponto vazio, a Terra ao fundo | giro |
| b12 | **real** | E quem tá dentro? Ninguém | PD: avanço até a janela... é só uma placa de metal com circuitos | corte seco |
| b13 | 3D | tinha uma vaga. E ela era sua | PC dele, a luz acende no rosto | olhar para a mala |
| b14 | 3D | Sua mãe enfia um pote de pão de queijo | PM: as mãos da mãe acomodam o pote entre as roupas; ele ri; ação corre sem voz | fecha a mala |

### 2. A estrada
| Nº | Feito com | Fala | Plano e câmera | Passagem |
|---|---|---|---|---|
| c1 | **real** | O foguete sobe, treme tudo | GPG de baixo: decolagem HRYZ, fumaça enchendo o quadro | subida |
| c2 | 3D | a mala voa, o pão de queijo voa | PM na cabine: ele afundado no banco, tudo sacode | clarão |
| c3 | 3D | E desliga. Silêncio | GPG: nave pequena, sem som; dentro, o pote sobe devagar | respira 3 s |
| c4 | 3D | Igual bicicleta na descida | PG: ele de bicicleta na ladeira, pés parados | mesma direção de movimento |
| c5 | desenho | aqueles seis a nove meses | Linha do tempo na parede da nave, riscos que se acumulam | contínuo |
| c6 | 3D | É quase uma gravidez. Dentro de uma lata | Corte da nave visto de lado, como casa de boneca | aproximação |
| c7 | 3D | tampar ela com o dedão... pontinho | Ponto de vista na janela: Terra enorme, dedão, pontinho (três tempos) | fusão |
| c8 | desenho | O xixi vira água limpa | PG do circuito de água em corte, gota viajando até o copo | segue a gota |
| c9 | 3D | O café de hoje é o café de ontem | PC: ele olha a bolha de café flutuando e bebe mesmo assim | corte no gole |
| c10 | desenho | o osso e o músculo vão sumindo | Perna em corte, osso ficando poroso | sobreposição |
| c11 | **real** | exercício todo santo dia | PM: ele corre na esteira preso por elásticos | ritmo dos passos |
| c12 | **real** | Valery Polyakov | PG: estação russa, um homem na janela; título com nome e 438 dias | janela |
| c13 | 3D | Levantou, saiu andando | PG no campo: equipe oferece a cadeira, ele passa andando (rosto de lado, sem imitar foto) | passo |
| c14 | desenho | "Já comeu?" "Comi, mãe." | PC do celular: áudios chegando na hora | contínuo |
| c15 | desenho | um minuto. Depois, cinco | O relógio ao lado acelera a cada áudio; a janela atrás mostra a Terra sumindo | contínuo |
| c16 | 3D | dá tempo de tomar banho. Passar um café... | Quatro ações curtas na nave, celular sempre calado no canto | corte em cada ação |
| c17 | 3D | "Tá, sim. E você?" | PC do rosto dele quando toca | recuo |
| c18 | desenho | velocidade da luz | GPG: um ponto de luz atravessa o vazio, demora de verdade | contínuo |
| c19 | 3D | o quanto tá longe | GPG: nave minúscula, muito preto em volta, luz na janela | luz vermelha entra |

### 3. Sete minutos
| Nº | Feito com | Fala | Plano e câmera | Passagem |
|---|---|---|---|---|
| d1 | **real + 3D** | Marte cresce na janela | PM por trás dele, Marte enchendo o vidro | avanço |
| d2 | animação da Nasa | Quase vinte mil por hora | PG lateral da nave em chamas; título 19.500 km/h e relógio 7:00 | contínuo |
| d3 | desenho | O pedido de socorro demora mais | Tela dividida: recado andando devagar, nave descendo rápido | a nave chega antes |
| d4 | 3D | "tô descendo, mãe", já acabou | PC da mãe na cozinha, olhando o celular que ainda não tocou | silêncio |
| d5 | **real** | sete minutos de terror | PG: robô do tamanho de um carro descendo por cabos | comparação |
| d6 | 3D | Nave com gente dentro é muito mais pesada | PG: robô ao lado da nave, paraquedas pequeno demais | corte seco |
| d7 | **real** | Fogo. Paraquedas. Tranco. Motor. Poeira | Um plano por palavra, cada vez mais curto | escala |
| d8 | **real + 3D** | Pousou | Tudo laranja; a poeira baixa e revela o horizonte; ação corre sem voz | poeira |

### 4. A porta fechada
| Nº | Feito com | Fala | Plano e câmera | Passagem |
|---|---|---|---|---|
| e1 | **real + 3D** | Você pisa. Você tá leve | PD da bota; depois PG do pulinho em câmera normal, queda lenta de verdade (38% do peso) | contínuo |
| e2 | **real** | O sol se põe azul | GPG: ele pequeno, pôr do sol azul (como na foto do robô); segura 4 s | anoitece no mesmo plano |
| e3 | **real** | Só que não é estrela. É a Terra | PC dele, o reflexo do pontinho no visor | olhar para cima |
| e4 | **real + 3D** | A sua rua, a sua casa, a sua mãe | Mergulho do pontinho até a janela acesa da casa, e volta | ida e volta |
| e5 | **real + 3D** | já encheu o bolso de pedra | PM: fecha o bolso, faz a mala | corte no gesto |
| e6 | 3D | Aperta o botão. Agora não | PD da tela: AGORA NÃO (repete a2) | corte seco |
| e7 | desenho | a Terra foi embora lá na frente | Órbitas: a nave chega no lugar e está vazio | contínuo |
| e8 | **real + 3D** | esperar a porta abrir de novo | A porta de luz fechada (repete b8), ele sentado na mala na frente | passagem de dias |
| e9 | desenho | Ida, espera e volta: uns três anos | Linha do tempo com os três pedaços | contínuo |
| e10 | 3D | esperando o áudio da sua mãe... nada | Três planos iguais: manhã, almoço, noite; celular calado | fusão |
| e11 | desenho | O Sol entrou na frente | GPG: Terra, Sol e Marte em linha, o recado se desfaz no Sol | contínuo |
| e12 | **real + 3D** | azar o seu | PM: vela feita de lanterna em cima de uma pedra | sopro |

### Fim
| Nº | Feito com | Fala | Plano e câmera | Passagem |
|---|---|---|---|---|
| f1 | **real** | Um aniversário sem bolo | Marcas de roda na areia, câmera segue (volta a a5) | contínuo |
| f2 | **real** | Um robô. O nome dele é Curiosity | Revelação: o robô de baixo, sujo de poeira | giro lento |
| f3 | **real** | essa peça tremer no ritmo | PD: a peça de a6, agora sabemos de quem é; grãos pulando | contínuo |
| f4 | **real** | o robô tocou parabéns. Pra ele mesmo | GPG: robô pequeno, imenso em volta; parabéns muito fraquinho em vibração | segura 5 s |
| f5 | **real** | Uma. Só no primeiro ano | PM: a peça para; ele volta a perfurar a pedra | corte no trabalho |
| f6 | 3D | bater na porta de casa, com o pote vazio | PM: porta, ele mais velho no jeito, pote vazio; a mãe abre; ação corre sem voz | luz quente enche |
| f7 | **real** | O robô, não | Corte seco para o GPG do robô ao anoitecer | silêncio de verdade |
| f8 | **real** | Já passou de catorze | Rodas gastas, poeira nos painéis; dias passando no mesmo plano | contínuo |
| f9 | **real + 3D** | procura um pontinho meio laranja | Ele no telhado de casa apontando; o pontinho no céu | mergulho até Marte |
| f10 | **real** | Canta pra ele | O robô vira a câmera para o céu; Terra brilhando | escurece |
| f11 | 3D | escreve parabéns aqui embaixo | PM dele olhando para nós; marca HRYZ ANIMATION | fim |

## 4. O que já temos e o que falta

**Pronto na biblioteca:** Henrizinho e mãe com esqueleto, foguete HRYZ e plataforma, planeta Marte, terreno de Marte com relevo da Nasa, quarto, casa e telhado, bicicleta, celular, motor de Three.js com sombra guardada e sem ondas.

**Resolvido no teste:** chão de Marte de perto (foto real projetada, 1 a 2 mm por ponto), céu na cor certa, traje espacial HRYZ (`biblioteca3d/personagens/realistas/traje_espacial/`), pegadas e poeira.

**Fazer no Blender:** cabine da nave por dentro (banco, janela, esteira, botão de voltar), nave de pouso, as três sondas (desenho), pote e mala, estação russa por fora.

## 5. Vídeo misto e tempo de render (pedido do dono, 26/12: "não vou querer 100% renderizado")
De 70 cenas: **20 com vídeo ou foto real**, 1 com animação da Nasa, **12 com foto real de fundo e o Henrizinho em 3D**, **14 em desenho animado leve** (órbitas, relógio, linha do tempo) e **23 em 3D completo**.
- O que é real vem de material livre da Nasa (crédito "NASA/JPL-Caltech" etc. na descrição) e de vídeo com licença livre para rua, ônibus e pista. Nada da Jaxa: a licença deles é mais fechada, então a MMX entra como desenho.
- O vídeo só mostra como real o que é real. Animação da Nasa (d2) não entra como se fosse filmagem.
- Teste de 10 s feito com pouso real + foto real com ele em 3D (`index.html`, `js/`): **1 segundo por quadro em Full HD** (dois renders ao mesmo tempo).
- Conta: as cenas com 3D somam uns 9000 quadros (30 por segundo), ou seja, **cerca de 2 horas e meia**, dentro do limite de 5 horas. Os desenhos somam mais uns 20 a 30 minutos (estimativa).

### Cenas do espaço (pedido do dono, 26/12): Terra, nave, trajetória e Marte em 3D
Prontas em `espaco.html`, com mapas reais dos planetas e trajetória calculada pelas órbitas do JPL (`orbita.py`): saída em 15/11/2026, chegada em 12/08/2027, 270 dias, 595 milhões de km. É um exemplo da janela atual, não a data de uma missão. Na vista de cima os planetas, o Sol e a nave estão aumentados; as órbitas estão em escala.
- **Saída da Terra** (sobre o Brasil, liga os motores): b6 e c3.
- **Trajetória vista de cima** (contador de dias): b3, b7, c5; com outro texto, e7.
- **Chegada em Marte:** a1 e c19.

**Como são feitas (pedido do dono: usar o RAIO).** A nave é iluminada no RAIO: Sol, sombra da antena no casco, planeta refletido no dourado. Planeta, estrelas e jato vêm de `espaco.html`, e as duas camadas são somadas. A trajetória é quase só linha e texto e fica no motor leve.
Ordem: `cameras.js` (câmera de cada quadro) → `nave_raio.py` (cena para o RAIO; `TEXMAX=4096`) → `raio` com `LINEAR=1 SEM_FUNDO=1 MF=6`, 2 amostras → `tira.js` com `&junta=0&raio=<pasta em midia/>` → `monta_espaco.py`. Cerca de 0,75 s por quadro de luz em 1080p, mais 0,5 s para juntar.

### Corte do 3D completo para 12 cenas (26/12)
- **Ficam em 3D completo:** b1, b13, b14 (mesmo quarto), c2, c7, c9, c16, c17, e10 (mesma cabine), d4 (cozinha), f6 e f11 (porta de casa).
- **Viram desenho:** b4, b5, c4, c6, d6, e6. **c13** vira desenho ou imagem real livre.
- **Usam as cenas do espaço:** c3 (parte de fora) e c19.

### Material real já achado (images.nasa.gov)
| Cena | Material |
|---|---|
| d5, d7, d8 | JPL-20210222-M2020f-0001: câmeras do pouso real do Perseverance |
| d2 | JPL-20201221-M2020f-0002: animação da entrada |
| a3, d8, e1, e5, e8, e12 | PIA24663: panorama do Perseverance que serve de chão e fundo |
| a5, f1 | PIA25920, PIA24663: marcas de roda |
| f2, f7, f8 | PIA22486, PIA24173, PIA20316: retratos do Curiosity; PIA20284: panorama com a duna |
| f3, f4 | GSFC_20130805_HappyBirthday_m11331_Curiosity |
| e2, e3 | pôr do sol na cratera Gale; PIA17936: a Terra vista de Marte |
| c11 | jsc2023m000211: exercício na estação |
| som | JPL-20210222-M2020f-0003b: vento de Marte gravado de verdade |
