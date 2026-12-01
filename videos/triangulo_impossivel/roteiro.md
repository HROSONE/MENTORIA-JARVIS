# "O triângulo que não pode existir": Short 3D (rascunho para aprovação)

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
1. **Gancho (0–3 s):** a peça já no quadro 0, girando devagar no vazio azul. A linha vermelha corre pela aresta, dobra três cantos e volta ao começo **subindo o tempo todo**. Texto na tela: **"IMPOSSÍVEL?"**
2. **Premissa (3–8 s):** a linha percorre de novo, devagar. Em cada canto, um pequeno marcador de "degrau para cima" mostra que o caminho sobe nos três lados e mesmo assim fecha. Não pode.
3. **Tentativa 1, "as barras são tortas" (8–14 s):** as barras viram curvas para fechar o caminho. A câmera dá meia-volta e as curvas aparecem tortas e feias. Não é a peça da foto: **✗ vermelho** e a peça volta ao normal.
4. **Tentativa 2, "uma barra atravessa a outra" (14–19 s):** uma barra entra "por dentro" da outra. A linha vermelha bate no cruzamento, e no close a solda não existe. **✗**
5. **Tentativa 3, "é um desenho" (19–23 s):** a peça fica achatada como uma folha (escala de profundidade → 0). A câmera gira e a folha some de lado, mas a peça da foto é sólida e faz sombra. **✗**
6. **Revelação (23–31 s):**
   - A câmera sai devagar do ponto de vista "mágico" e faz uma órbita.
   - O canto que parecia soldado se abre: uma barra termina **no ar**, muito mais perto da câmera, e a outra fica longe, atrás.
   - Um raio vermelho tracejado sai do olho (a câmera) e passa pelas duas pontas: estão na **mesma linha de visão**.
   - Texto: **"SÓ DESTE PONTO"**.
7. **Loop (31–34 s):** a câmera volta exatamente ao ponto de vista do começo, o vão some e o triângulo se fecha de novo. É a mesma imagem do quadro 0.

## Decupagem (diretor)
| t (s) | Função | Plano / ângulo / lente | Movimento e motivo | Luz e herói | Transição |
|---|---|---|---|---|---|
| 0–3 | Gancho absurdo | Plano médio, olho a 3/4 de cima, lente normal (fov 30) **no ponto mágico** | Push-in lento enquanto a linha corre | A peça iluminada, aço com reflexo; a grade some na névoa | Corte no movimento |
| 3–8 | Premissa: o caminho sobe nos 3 lados | Close de cada canto (plano detalhe), mesmo eixo de visão | Travelling acompanhando a ponta da linha, sem sair do ponto mágico | Ponta vermelha brilhante, a borda acesa | Whip pan |
| 8–14 | Tentativa 1 (barras tortas) | Plano médio, depois órbita de 120° | Órbita para "testar" a hipótese | As curvas destacadas em vermelho | ✗ + rebobinar |
| 14–19 | Tentativa 2 (barra atravessa) | Plano detalhe no cruzamento, teleobjetiva | Push-in para o defeito | Brilho na interseção | ✗ + whip |
| 19–23 | Tentativa 3 (é desenho) | Plano médio frontal | Giro de 90° mostrando a folha de lado | Folha fina, sem volume | ✗ + flash |
| 23–31 | **Revelação** | Plano geral, de cima em 3/4, grande-angular | Pull-out e órbita lenta: o vão aparece | O raio de visão vermelho tracejado; a câmera "fantasma" (um olho) no ponto mágico | Corte no movimento |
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
- **Texto na tela:** só "IMPOSSÍVEL?", "✗" e "SÓ DESTE PONTO".
- **Narração:** para o dono gravar (cerca de 85 palavras), com os tempos no fim deste arquivo.
- **Marca:** "HRYZ ANIMATION" gravado a laser numa das faces da barra, visível no close e na órbita, e um carimbo "HRYZ" no canto da grade do chão.

## Narração sugerida (para o dono gravar)
- 0,0 s: "Esse triângulo de aço não pode existir."
- 3,0 s: "Siga a linha: ela sobe nos três lados… e volta pro começo."
- 8,0 s: "Barras tortas? Não: de lado, dá pra ver."
- 14,0 s: "Uma atravessa a outra? Não tem solda."
- 19,0 s: "É só um desenho? Mas ele faz sombra."
- 23,0 s: "O segredo: ele nem é fechado. Essa ponta tá bem mais perto de você."
- 28,0 s: "Só deste ponto as duas pontas se encontram."
- 31,0 s: "Volta pro lugar… e é impossível de novo."
