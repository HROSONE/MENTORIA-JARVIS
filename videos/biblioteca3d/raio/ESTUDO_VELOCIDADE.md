# RAIO: estudo para chegar perto de 1 segundo por quadro (29/12)

Pedido do dono: "queria que cada quadro demorasse no máximo 1 segundo", sem perder qualidade. Isto é leitura e plano. **Nada daqui foi testado ainda**; os ganhos são estimativas até serem medidos. Testar só com a fila de render parada.

## Onde o tempo vai hoje (medido no vídeo do arroz, 1600x900, 4 núcleos, `SP=2`, `MEMO=1`)
| Cena | Total por quadro | Luz (4 núcleos) | Limpeza (1 núcleo, ao mesmo tempo) |
|---|---|---|---|
| b22 (mãe na ilha) | 2,6 a 3,4 s | 2,7 a 3,0 s | 2,0 a 2,8 s |
| b27 (sala, dois atores) | 4,4 s | 4,2 s | 2,2 s |
| b77 (dentro da panela, fumaça) | 6,9 a 8,3 s | 6,6 a 7,4 s | 3,8 a 4,4 s |

**A máquina de hoje não tem AMX** (`grep -c amx /proc/cpuinfo` = 0). A limpeza própria (`limpa.h`) só usa AMX, então caiu no OIDN reserva e ocupa um núcleo inteiro. Mesmo que a luz caísse para 1 s, a limpeza sozinha prenderia o quadro em 2 s ou mais.

## O que os estúdios fazem
- **Menos pontos com luz cheia, e o resto guiado por mapas baratos.** Calcular a luz em resolução menor, com mais raios, limpar e ampliar usando cor, relevo e distância em resolução cheia ([Alpay e Akyuz, SIGGRAPH 2022](https://history.siggraph.org/wp-content/uploads/2023/12/2022-Actual-Poster_Alpay_Denoising-and-Guided-Upsampling-of-Monte-Carlo-Path-Traced-Low-Resolution-Renderings.pdf); [Hou e Liu, 2023](https://arxiv.org/abs/2310.13235)). Ampliar só a imagem pronta não recupera detalhe fino; são os mapas em resolução cheia que devolvem.
- **Duas imagens que se completam:** uma pequena com muitos raios e uma grande com poucos ([Hou e outros, 2021](https://arxiv.org/abs/2106.12802)).
- **Render menor e ampliação por rede treinada**, na produção da Pixar ([Vavilala e Meyer](https://graphics.pixar.com/library/SuperResolution)). Precisa de rede treinada e placa de vídeo: não serve aqui.
- **Pular quadros e completar com os mapas baratos** ([Disney, 2021](https://studios.disneyresearch.com/2021/11/30/neural-frame-interpolation-for-rendered-content/)). O próprio artigo avisa que falha onde o mapa não representa a imagem, como em volumes (o nosso vapor).
- **Pular só as partes paradas de cada quadro** ([Disney, 2023](https://studios.disneyresearch.com/2023/07/23/kernel-based-frame-interpolation-for-spatio-temporally-adaptive-rendering/)): o erro se concentra em objetos pequenos e rápidos; o fundo quase parado sai certo.
- **Luz difusa guarda bem, brilho não:** a luz difusa não muda com o ângulo da câmera e aceita memória longa; reflexo precisa de memória curta ([patente sobre traçado interativo](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11429690)).

## Plano de testes, do melhor para o pior
1. **Limpeza própria sem AMX, com VNNI.** Este processador tem `avx512_vnni` (contas de 8 bits). Mesma rede de `limpa.h`, pesos em 8 bits. Sem isso não existe quadro de 1 s em máquina sem AMX. Conferir: diferença média contra o OIDN menor que a que já aceitamos no modo rápido (1,3 em 255).
2. **Segundo raio só onde precisa.** Hoje todo ponto liso leva `SP=2`. Soltar 1, comparar com os vizinhos e só dar o 2º onde a luz varia (sombra, borda, brilho). Parede e azulejo bem iluminados ficam com 1.
3. **Luz difusa guardada entre quadros, só nas partes paradas.** Nós já sabemos o movimento exato de cada ponto. No quadro ímpar, metade dos pontos difusos e parados reaproveita a luz do anterior, em xadrez que alterna. Fora disso: gente, cabelo, olho, vidro, metal, vapor e ponto que acabou de aparecer.
4. **Luz em meia resolução com cor em resolução cheia**, só em superfície lisa e fosca (é o que a fumaça já faz com 1 raio a cada 3 pontos).
5. **Várias máquinas na nuvem ao mesmo tempo**, cada uma com um pedaço da fila. Ganho quase proporcional ao número de máquinas e nenhuma perda de qualidade, mas gasta mais do plano do dono: **só com o OK dele**.

## Como medir (sem se enganar)
- Cenas: b22 (simples), b27 (dois atores), b40 (água e vapor) e b77 (fumaça e rostos), 6 quadros seguidos cada.
- Comparar com uma imagem de 40 raios por ponto, e olhar os quadros em SEQUÊNCIA: cintilar entre quadros é o defeito que o dono mais nota.
- Só entra no motor o que for mais rápido com erro igual ou menor.
- **Antes de todo render longo:** ver se a máquina tem AMX e rodar `TEMPOS=1` em um quadro.

## O que já foi feito (29/12/2026) e medido
Ligado com `MEMO=8` e 1 amostra por ponto (último argumento `1`). Sem `MEMO`, o motor se comporta como antes. Tempos no vídeo do arroz, 1600x900, 4 núcleos, com o motor anterior em 2 amostras:

| Cena | Antes | Agora | Observação |
|---|---|---|---|
| b22 cozinha | 2,67 s | 2,09 s | medido alternando os dois motores |
| b27 cozinha com objeto grande andando | ~4,3 s | 2,2 a 2,6 s | medido em sequência, não alternado |
| b40 água e vapor | 3,22 s | 2,46 s | medido em sequência |
| b77 dois rostos e fumaça | 5,28 s | 3,37 s | medido em sequência |
| b01 grãos no garfo | 5,16 s | 4,5 a 4,7 s | só 3 quadros; é onde menos ganha |

A velocidade desta máquina oscila de 20 a 40%: os números medidos em sequência têm essa margem.

**O que mudou no código**
- `limpa.h`: a rede que limpa o grão roda em números inteiros (AVX-512 VNNI) quando o processador não tem AMX: cerca de 2,0 s para 1,0 s num núcleo, com diferença média de 0,03 em 255.
- `raio.cpp`: memória entre quadros também com o primeiro raio reaproveitado; contorno sem memória e com 3x mais amostras (2x em monte de grãos); água, vidro grosso e espelho sem memória; objeto grande andando não refaz mais a luz da casa toda.
- `acaba.h` (e `simples.h`, para computador comum): a memória é corrigida onde a luz mudou, senão a sombra deixa rastro.
- `memoria.bin` na pasta de saída: um trecho novo continua o anterior. Exportar o trecho a partir do quadro anterior ao primeiro.

**Qualidade** (b04, b22, b27, contra uma referência de 28 amostras): erro igual (0,84/2,34/0,67 contra 0,83/2,30/0,67) e cintilação menor nas três cenas.

**Tentado e descartado**
- Xadrez (calcular pontos alternados): só alcançou 11% da imagem da cozinha e o erro subiu de 2,34 para 4,01.
- Segunda amostra só onde há grão (`EXTRA`) e pular lâmpada fraca: nenhum ganho.

**Falta:** testar num Windows de verdade. O `.exe` foi compilado, não executado.
