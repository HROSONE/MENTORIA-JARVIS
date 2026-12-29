# RAIO: motor próprio de luz por raios

Calcula o caminho da luz direto no processador, sem placa de vídeo, sem Cycles e sem llvmpipe. Recebe a cena montada no Blender (pose, roupa, câmera, luzes) e devolve os quadros prontos.


## Instalar em qualquer computador (28/12)
`pacote/` é o RAIO pronto para usar, sem compilar nada: `bash pacote/instalar.sh` (Linux e nuvem) ou dois cliques em `pacote/instalar.bat` (Windows 10/11). Depois: `raio cena.blend [--rascunho | --final]`. Detalhes em `pacote/LEIA.md`.
- O instalador confere o processador (AVX2) e o sistema, baixa Embree, Open Image Denoise e, se faltar, o Blender 4.2 com sha256 oficial, e só diz PRONTO depois de desenhar 2 quadros de prova. Medido aqui: 6 s com o Blender já instalado.
- **Testado só no Linux.** O programa do Windows compila, mas nunca rodou num Windows de verdade.
- `bash empacota.sh saida.zip` junta tudo num arquivo só para enviar. Mexeu no `raio.cpp`? Rode antes `compila.sh`.

## Como usar
Comandos dados de dentro da pasta do vídeo (`videos/sete_dias_sem_dormir`, que tem o `blender/leva.py` e é o exemplo completo). As texturas do ator vêm de `three/ator` desse vídeo; para outro ator, `ATOR_TEX=<pasta>`.

**Ajuste aprovado para filme longo:** 1280×720 com `MF=3`, ampliado para 1080p na montagem. Uns 1 a 2 s por quadro; `MF=6` em 1080p leva 4 a 5 s e quase não muda a imagem.

```bash
CACHE=<panos> blender -b --python blender/leva.py -- <cena> <pasta> <de> <ate>   # exporta quarto.glb, ator, fios e movimento
python3 ../biblioteca3d/raio/prepara.py <pasta>                                                    # junta em cena.raio e mov.raio
bash ../biblioteca3d/raio/compila.sh <trabalho> <pasta_do_blender>                                 # uma vez por máquina
MF=6 <trabalho>/raio <pasta> <saida> <de> <ate> 1920 1080 1                        # quadros JPEG; continua de onde parou
```
- Último número = amostras por ponto. `MF` multiplica as amostras em fio, olho e contorno.
- `MEMO=8` = quantos quadros a memória soma (0 desliga). `LINEAR=1` grava também a luz crua. `GANHO<n>` multiplica a lâmpada n.
- A memória precisa de quadros seguidos: dividir por trechos, nunca intercalar.

## Compilar
Precisa de g++, dos cabeçalhos do Embree 4.4 e do OIDN 2.3 (`<trabalho>/inc`), do pacote `embreex` do pip (traz o `libembree4`) e do Blender (traz o `libOpenImageDenoise`).
`rtcore_config.h` e `config.h` são gerados na instalação oficial; aqui foram escritos à mão com as mesmas versões.

- `SEM_FUNDO=1`: o céu ilumina e reflete, mas não aparece. Com `LINEAR=1` sai a luz crua sobre preto, pronta para somar a um fundo feito em outro motor (exemplo: `marte_volta/nave_raio.py` + `espaco.js`, parâmetro `raio=`). O fundo precisa ter a silhueta do objeto recortada em preto, dos dois lados das faces.
- `TEXMAX=4096` no `prepara.py`: textura grande sem reduzir (o padrão é 2048 e borra letra de perto).
- **Nunca esconder um objeto com escala quase zero**: a densidade da textura é medida no primeiro quadro, e ela fica borrada o filme inteiro. Esconder longe (embaixo do chão) ou começar o render no corte em que ele aparece.
- Objeto que se move inteiro: deixar parado e mover a câmera; a memória entre quadros fica perfeita.

## O que ele calcula
| Parte | Como |
|---|---|
| Sombra | raio até um ponto sorteado de cada lâmpada (tamanho real da lâmpada) |
| Luz rebatida | um raio por amostra, que consulta a luz do quarto guardada **por lâmpada** em cubos de 8 cm (4 rebatidas). A lâmpada pode piscar sem refazer a conta |
| Pele | a luz entra num ponto e sai em outro: 3 mm no vermelho, 0,7 mm no verde e azul |
| Cabelo | brilho da casca, luz que atravessa o fio e brilho interno; só pega de leve a luz grande da janela, como no Blender |
| Olho | córnea reflete o quarto de verdade |
| Vidro da janela | barra a luz inclinada, conforme o ângulo |
| Lente | abertura real, com o foco da câmera do Blender |
| Cor final | tabela copiada do AgX do Blender (`faz_lut.py`) |

## Por que é rápido e não treme
1. Uma amostra por ponto, e mais só onde há fio, olho ou contorno.
2. Limpeza (OIDN) guiada pela cor e pelo relevo da cena.
3. Memória entre quadros: cada ponto do rosto volta exatamente para onde estava no quadro anterior (o movimento vem da própria malha). **Primeiro limpa, depois soma**: ao contrário, o grão vira textura.

> Próximos passos para chegar perto de 1 s por quadro: [ESTUDO_VELOCIDADE.md](ESTUDO_VELOCIDADE.md).

## Eficiência: o que foi pesquisado e medido (25/12)
Medido na cena a7, 1280x720, `MF=3`, processador livre: 2,3 s -> 1,9 s por quadro.
- **Limpeza no modo rápido** (`OIDN_QUALITY_FAST`): de 0,55 para 0,28 s, imagem quase igual (diferença média 1,3 em 255) porque a memória entre quadros já estabiliza. É o padrão; `FINO=1` volta ao modo caprichado. O modo equilibrado não ganhou nada.
- **Metade dos fios de cabelo, mais grossos** (simplificação da Pixar): não ganhou tempo. O raio já acha o fio depressa; o custo está nas amostras, não na quantidade de fios.
- **ReSTIR** (reaproveitar luz entre pontos vizinhos): feito para placa de vídeo e cenas com muitas luzes; aqui são poucas lâmpadas. Não vale o trabalho.
- **Nunca rodar outro teste junto com a fila**: dobra o tempo dos dois. Para medir, pausar a fila.

**Cena ao ar livre:** ponha `1` como 8º número do `ajuste` (`E.AJUSTE[:] = [cubinho, 0, neblina, r, g, b, .55, 1]`): o motor passa a guardar a luz do céu que rebate entre paredes. Sem isso a sombra da rua fica quase preta.

## Revisão das ferramentas e do método (25/12, medido na cena de rua a8, 6,4 milhões de triângulos, e na de interior b9)
| O que foi testado | Resultado | Decisão |
|---|---|---|
| Objeto que anda ao ar livre apagava TODA a luz rebatida guardada e remontava o cenário parado | 9,9 s → 2,7 s por quadro, e some o clarão que piscava na parede (quadro 2 da a8) | adotado: coisas que andam ficam numa cena própria (`CM`) e só vence a luz guardada a menos de 80 cm delas (só com `CEUR = 1`; em quarto continua refazendo tudo) |
| Recorte de folha dentro da busca do raio (`rtcSetGeometryIntersectFilterFunction`, como manda a documentação do Embree) | sozinho não ganhou nada mensurável | mantido por ser o jeito certo e mais simples |
| Malha viva cujos pedaços se espalham (grãos caindo, gotas): árvore refeita quando passa de 4 mm (grãos) ou 2 cm, em vez de só esticada | de minutos para 1,5 s por quadro na cena do arroz caindo; imagem igual | adotado |
| Cenário parado com `RTC_BUILD_QUALITY_HIGH` | perto de 5%, na margem do ruído | adotado |
| Páginas grandes de memória (`GLIBC_TUNABLES=glibc.malloc.hugetlb=1`) | abre a cena em 1,3 s em vez de 1,9; luz ~5% | adotado (só ligar a variável) |
| OIDN 2.4.1 e 2.5.1 no lugar do 2.3.0 | igual: a novidade delas para processador é AMX-FP16, que este não tem | ficar no 2.3.0 |
| Compilação guiada por medição (PGO) | igual | não usar |
| Embree usa AVX-512 aqui? | sim (`rtcNewDevice("verbose=1")`); o Embree que vem no Blender não | ficar com o do pacote `embreex` |

**Lição:** antes de trocar de biblioteca, medir o que o nosso próprio código refaz à toa. O ganho grande estava ali. Cuidado: resultado parado pode sair idêntico e a SEQUÊNCIA mudar; comparar quadros seguidos também.

## Menos raios, mesma imagem (28/12)
Medido em 1080x1920 no Short do raio (6 quadros seguidos, MF=3), com o erro calculado contra uma imagem de 30 a 45 amostras por ponto:

| Cena | Antes | Agora | Erro antes / agora |
|---|---|---|---|
| estúdio de dia, corpo inteiro | 1,63 s | 1,17 s (28% menos) | 3,59 / 3,59 |
| rosto à noite, muito cabelo | 2,23 s | 1,77 s (21% menos) | 2,04 / 2,04 |

- **Limpeza rápida em qualquer largura (`limpa.h`)**: 1080 não é múltiplo de 16 e o vídeo em pé caía na limpeza lenta sem avisar. A borda agora é completada. Foi o maior ganho.
- **Um raio a menos por ponto (`toca` + `pinta`)**: o raio que via o que tem no ponto era jogado fora e outro igual era solto para pintar. Agora ele já é a 1ª amostra (só com `MEMO=1`; com a memória ligada continua o caminho antigo).
- **Lâmpada que quase não pesa no ponto (`FRACA`, 5%)**: a sombra dela é testada só de vez em quando, com o peso corrigido. `FRACA=0` desliga.
- **Não valeu**: sorteio de raios combinado entre vizinhos (Sobol em ordem Z): mesma mancha, mais lento. O mesmo corte de lâmpada fraca no cabelo: 4% mais rápido e cabelo 5% mais ruidoso.
- **Ao comparar**: uma cena pode sair com manchas em outros lugares sem estar pior. Rodar o motor antigo duas vezes para saber a variação dele e comparar os dois com a imagem de muitas amostras.

## Três frentes de velocidade (25/12): o que entrou e onde está o teto
Medido na pista de 6 quadros em 1280x720, contra o motor de antes, com a mesma estabilidade entre quadros:

| Cena | Antes | Agora | Ganho |
|---|---|---|---|
| lanterna na mão (luz que anda) | 40,3 s | 14,7 s | 2,75x |
| rua | 22,0 s | 15,9 s | 1,4x |
| quarto (na mesma hora) | 8,6 s | 5,2 s | 1,65x |
| close do rosto (na mesma hora) | 11,9 s | 8,8 s | 1,35x |

- **Luz rebatida (`enche`, `guardada`)**: a célula começa com 8 caminhos e só ganha mais (até 64) se for muito usada; da 2ª rebatida em diante aproveita a célula vizinha; lâmpada que anda refaz só a parte dela. O céu tem limite também dentro das células (sem isso, o sol da imagem acendia células ao acaso).
- **Limpeza própria (`limpa.h`)**: a mesma rede do OIDN rodando em AMX num núcleo só. `limpa_rapida.tza` tem de ficar ao lado do binário (o registro diz `limpeza AMX`); sem ele ou sem AMX volta ao OIDN.
- **Máquina sem AMX (29/12):** a nuvem às vezes entrega um processador sem AMX (`grep -c amx /proc/cpuinfo` dá 0) e o render fica 3 vezes mais lento. O OIDN reserva brigava com a luz pelos núcleos (1 s sozinho virava 40 s); agora usa um núcleo só, solto (`LIMPA_N` muda). Medir `TEMPOS=1` no começo de todo render grande.
- **Acabamento em paralelo (`acaba.h`)**: limpar, somar com o quadro anterior e gravar acontecem enquanto o próximo já é traçado.
- **Não valeu**: tinybvh, pacotes de raios em luz espalhada, Embree com outras opções, pano com menos qualidade (a roupa atravessou o corpo). O custo por raio está perto do teto; ainda há espaço em traçar menos raios.
- **Fila**: `nice` não separa comandos nesta máquina (sched_autogroup); usar `echo 19 > /proc/$$/autogroup`. O pano usa um núcleo só: rodar 2 a 3 preparadores ao mesmo tempo, com trava por cena.

### Vidro fino na frente de um rosto (capacete, janela)
A memória entre quadros seguia a superfície do vidro: o rosto atrás dele, quando se mexia, virava um borrão (olhos e sobrancelhas sumiam). Agora o primeiro raio atravessa vidro fino (`cristal_100_*`) e a memória segue o que está atrás. Vidro grosso ou água (`cristal_133_*` etc.) continua como antes.

## Fumaça com volume (`fumaca.h`, 29/12)
Chaminé, vapor, poeira: nuvem de verdade em vez de bolas opacas. A cena grava `fumaca.raio` (ajustes + lista de bolos por quadro: centro, raio, densidade, semente, idade) e o motor desenha por cima do quadro já limpo, em luz linear, com sombra por dentro e passando atrás de quem está na frente.
- **Usar:** `from fumaca import fumaca` (`fumaca.py`, nesta pasta) e `fumaca(N, chamine, vel, dura=, k=, sub=, sig=, albedo=)`; ela põe os dados em `E.FUMACA` e o `leva.py` grava o arquivo. Sem o arquivo, nada muda no motor.
- **Custo:** cerca de 1 a 2 s por quadro em 1080x1920, só nos quadros com fumaça.
- **Um raio a cada 3 pontos (29/12):** a partir de 700 linhas a fumaça é calculada em 1/9 dos pontos e completada por interpolação; só as bordas de objeto ganham raio próprio. Vapor que enche a tela caiu de 10 s para 2,7 s por quadro, com diferença média de 0,5 em 255. `FUMO_E=1` volta à conta cheia. Os programas de `pacote/bin` já têm isso (o do Windows foi compilado, mas não testado num Windows).
- **Programas prontos:** os três de `pacote/bin` já têm a fumaça (29/12). AVX2 e AVX-512 dão a mesma imagem, e cena sem fumaça continua igual à da versão anterior, no mesmo tempo. O do Windows foi compilado, mas ainda não rodou num Windows de verdade.
- **Não faz:** sombra da fumaça no chão nem reflexo dela em espelho.
- **Cor:** `albedo` claro = vapor; mais escuro = carvão. No fim de tarde, (.84, .67, .53) pega o dourado do sol.

## Grão translúcido (`grao_*`, tipo 11)
Material cujo nome começa com `grao_` deixa a luz entrar, andar 1 a 2 mm e sair mais quente (arroz, e serve para alho, cebola, sal grosso). Dentro do monte a luz pula até 4 vezes de grão em grão: com um pulo só, arroz branco vira argila cinza. Duas regras que fizeram a diferença:
- luz pequena que **aparece no reflexo** (`brilha(luz)` em `arroz_soltinho/blender/arroz.py`; a luz de `E.preenche` não reflete) dá o molhado;
- panela escura por dentro e exposição baixa: o branco do arroz fica sem estourar.

