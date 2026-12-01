# "O triângulo que não pode existir": Short 3D

- **Formato:** vertical 1080×1920, 30 qps, cerca de 34 s.
- **Cenário:** estúdio azul com chão e paredes em grade de linhas claras (estilo "sala de projeto"), como o dono pediu.
- **Peça:** a da foto do dono: três barras de tubo quadrado de aço escovado que, de um ponto de vista, formam um triângulo fechado.
- **Linha vermelha:** um traço vermelho luminoso que "caminha" pela aresta das barras, mostrando o caminho impossível.
- **Pergunta central:** como uma peça de aço de verdade pode ser um triângulo impossível? A resposta só vem no fim.

## Fatos (com fonte)
- **Origem da figura:**
  - O sueco Oscar Reutersvärd desenhou a primeira versão em 1934, com uma fileira de cubos.
  - Lionel Penrose e o filho Roger Penrose chegaram a ela sem conhecer Reutersvärd e a publicaram em 1958, no *British Journal of Psychology* ("Impossible objects: a special type of visual illusion").
  - Fontes: [Wikipedia: Penrose triangle](https://en.wikipedia.org/wiki/Penrose_triangle), [Illusions Index](https://www.illusionsindex.org/i/impossible-triangle), [Wikipedia: Oscar Reutersvärd](https://en.wikipedia.org/wiki/Oscar_Reutersv%C3%A4rd).
- **Peças de verdade:**
  - As barras **não se ligam** no espaço: uma ponta fica bem mais perto de quem olha.
  - De um único ponto de vista, as duas pontas se alinham e o triângulo parece fechado. Andando um pouco para o lado, a ilusão desmonta.
  - Exemplo real: a escultura de 13,5 m de Brian McKay e Ahmad Abas em East Perth (1999).
  - Fontes: [Perth Walkabout](https://perthwalkabout.com/Places-of-Interest/impossible-triangle-part-one), [Scientific American: "Sculpting the Impossible"](https://www.scientificamerican.com/article/sculpting-the-impossible/).
- **O que o vídeo NÃO afirma:** como foi feita exatamente a peça da foto. Ela é mostrada como "uma peça assim"; o segredo explicado é o princípio geral, que vale para todas.

## Estrutura (Premissa, Previsão, Tragédia, Concerto)
Sem narração e sem texto na tela (pedido do dono): a história é contada só pela imagem, pela linha vermelha, pelos ✗ e pelo som. A única palavra é a marca.
1. **Gancho (0–3 s):** a peça já no quadro 0, vista do ponto mágico. A linha vermelha corre pela aresta, vira três cantos e volta ao começo como se o caminho fosse fechado.
2. **Premissa (3–8 s):** do mesmo ponto, a câmera só gira e segue a cabeça da linha em close: em cada canto o aço parece soldado de verdade.
3. **Tentativa 1, "a barra de cima é curva" (8–13,5 s):** a barra vira uma curva que desce até fechar. A câmera gira e a curva fica escancarada, não é a peça da foto. **✗**
4. **Tentativa 2, "a barra tomba no canto" (13,5–18,5 s):** a barra dobra no canto e desce; o triângulo deforma na frente da câmera. **✗**
5. **Tentativa 3, "é só um desenho" (18,5–23 s):** a peça achata como uma folha. Do ponto mágico parece igual; girando, é uma placa sem volume. **✗**
6. **Revelação (23–31 s):**
   - A câmera sai em arco do ponto mágico e para de lado, perpendicular à linha de visão.
   - A barra de cima termina **no ar**, muito mais perto do olho, e a ponta de baixo fica longe: o triângulo nem é fechado.
   - Uma câmera "fantasma" fica no ponto mágico, e um raio vermelho tracejado desce dela passando pelas duas pontas: estão na **mesma linha de visão**.
7. **Loop (31–34 s):** a câmera volta ao ponto mágico, o vão some e a linha recomeça. É a mesma imagem do quadro 0.

## Decupagem (diretor)
| t (s) | Função | Plano / ângulo / lente | Movimento e motivo | Luz e herói | Transição |
|---|---|---|---|---|---|
| 0–3 | Gancho absurdo | Plano médio, olho a 3/4 de cima, lente normal (fov 30) **no ponto mágico** | Push-in lento enquanto a linha corre | A peça iluminada, aço com reflexo; a grade some na névoa | Corte no movimento |
| 3–8 | Premissa: o caminho sobe nos 3 lados | Close de cada canto (plano detalhe), mesmo eixo de visão | Travelling acompanhando a ponta da linha, sem sair do ponto mágico | Ponta vermelha brilhante, a borda acesa | Whip pan |
| 8–13,5 | Tentativa 1 (barra curva) | Plano médio, depois órbita de 50° em volta da peça | Órbita para "testar" a hipótese | A curva com a linha vermelha | ✗ + flash |
| 13,5–18,5 | Tentativa 2 (barra tomba) | Plano médio, teleobjetiva fechando no canto | Push-in enquanto a barra desce | A linha vermelha tentando fechar no ar | ✗ + flash |
| 18,5–23 | Tentativa 3 (é desenho) | Plano médio frontal | Giro de 55° mostrando a folha sem volume | Placa clara, sem sombra própria | ✗ + flash |
| 23–31 | **Revelação** | Plano geral perpendicular à linha de visão (de cima e de trás), grande-angular | Arco saindo do ponto mágico e giro lento em volta da linha de visão: o vão aparece | O raio de visão vermelho tracejado; a câmera "fantasma" (um olho) no ponto mágico | Corte no movimento |
| 31–34 | Loop | O mesmo enquadramento do quadro 0 | A câmera volta ao ponto mágico e fecha o triângulo | Igual ao começo | Loop |

## Elementos
- **Peça:**
  - Três barras de tubo quadrado 50 × 50 mm, aço escovado com riscos de lixa e manchas de solda, como na foto.
  - Modelo em Three.js, procedural: tubo oco com quina arredondada.
  - A geometria do truque: uma das barras termina num corte inclinado que, visto do ponto mágico, encaixa no contorno da outra.
- **Linha vermelha:** um tubo fino emissivo que cresce pela aresta (curva por parâmetro t) e deixa um rastro que esmaece.
- **Cenário:** chão e fundo azul (#1f4e9a → #0e2c63) com grade de linhas claras a cada 50 cm, ficando mais fraca ao longe.
- **Som (só gravações CC0):**
  - whoosh nos giros;
  - um clique metálico quando a linha dobra um canto;
  - um "clang" grave de metal em cada ✗;
  - um ronco suave na revelação.
  - Sem música, sem bipes.
- **Texto na tela:** nenhum (só o ✗ vermelho, que é desenho).
- **Narração:** nenhuma.
- **Marca:** "HRYZ ANIMATION" gravado a laser na face da barra de baixo e carimbado na grade do chão (o carimbo some na revelação, que é vista de trás e o mostraria espelhado).
- **Som:** `sfx.py` (tempos dos cantos calculados do caminho da linha).
