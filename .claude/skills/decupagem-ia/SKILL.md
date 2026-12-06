---
name: decupagem-ia
description: Transforma o texto de um vídeo do canal Hryz Animation em decupagem completa (plano a plano, com tempo, fala, enquadramento, ângulo, lente e movimento) e em prompts prontos para IAs de imagem e vídeo (Seedance, Kling, Veo, Hailuo, Runway, Sora, Midjourney etc.). Use quando o dono pedir "os quadros e o prompt", "prompts para a IA", "roteiro para IA de vídeo", "decupagem para gerar na IA", ou quiser fazer um vídeo gerado por IA em vez de renderizado em código. Serve para qualquer tema e formato (Short 9:16 ou longo 16:9).
---

# Decupagem + prompts para IA de imagem e vídeo

O dono grava a voz e manda o roteiro. O nosso trabalho é dirigir: dividir o vídeo em planos curtos e envolventes e escrever, para cada plano, um prompt que a IA dele siga sem inventar.
O resultado aprovado pelo dono ("ficou insanamente bom") está em `videos/acaros_travesseiro/prompts_ia.md`. **Leia esse arquivo antes de começar: ele é o padrão de qualidade e de formato.**

## Regras fixas do canal (valem sempre)
- **Nunca trocar nenhuma palavra do texto do dono.** As falas aparecem citadas como estão, inclusive pontuação.
- **Sem legenda e sem texto na tela.** O único texto permitido é diegético: marca e números em visor, etiqueta ou placa.
- **Sem música e sem narração gerada pela IA.** A voz é do dono.
- **A marca "HRYZ ANIMATION" aparece dentro da cena**, impressa num objeto real (visor, etiqueta, painel, placa), pelo menos uma vez.
- **Sem câmera tremendo.** O movimento é sempre suave, de dolly, gimbal, grua ou drone.
- **Azul-claro** é a cor do canal: use no cenário sempre que couber (paredes, tecidos, fundo infinito de estúdio).
- **Fatos com fonte** (regra do CLAUDE.md): a imagem não pode mentir. Checar a aparência real de bichos, objetos e lugares. Números da fala que não têm fonte forte **não** vão para a tela.
- Formato padrão: Short **vertical 9:16, 1080×1920**. Vídeo longo é 16:9.

## Processo
1. **Ler** `videos/DIRETRIZES.md` e a seção "Direção de cena" de `videos/ESTILO.md` (gancho, retenção, gramática de câmera).
2. **Medir o tempo da fala:** português falado dá cerca de **2,5 a 3 palavras por segundo**. Some frase por frase e anote o início e o fim de cada uma. O total é a duração do vídeo.
3. **Checar os fatos visuais:** como o assunto é de verdade (anatomia, cor, escala, lugar). Anotar o que não pode aparecer errado.
4. **Escrever a bíblia visual:** estilo, lente, paleta, personagens, objetos que se repetem (com a marca) e locais. Ver [modelo.md](referencias/modelo.md).
5. **Escrever as referências (REF-A, REF-B…):** prompts de imagem para gerar **antes** dos planos, como folha de personagem, o bicho ou objeto principal, o cenário e os objetos com a marca. É isso que mantém a cara igual entre planos.
6. **Decupar:** para cada frase, 1 a 3 planos. Seguir as regras de ritmo e de câmera de [vocabulario.md](referencias/vocabulario.md).
7. **Escrever o prompt de cada plano** pela fórmula abaixo.
8. **Fechar com as dicas de edição:** cortes, planos casados, alternativas para os planos difíceis e o loop do fim.
9. **Entregar:**
   - salvar em `videos/<nome>/prompts_ia.md`;
   - enviar ao dono com SendUserFile;
   - fazer commit e push na branch da sessão;
   - explicar em poucas linhas o que tem no arquivo e como usar.

## Ritmo e direção (o que deixou o trabalho bom)
- **Gancho nos 2 primeiros segundos:** a imagem mais forte e estranha do vídeo, de muito perto (macro, rosto, impacto). Nada de plano de abertura geral.
- **Planos de 1,5 a 4 s** (média de cerca de 2,5 s). Plano curto no gancho e nas listas; mais longo quando a fala explica algo complexo.
- **Cada corte muda de tamanho de plano ou de ângulo.** Nunca dois planos seguidos iguais.
- **O corte cai no começo da frase.** Nas frases longas, corte também onde a fala respira.
- **Todo movimento tem motivo:** revelar (recuo), aproximar o que importa (push-in), acompanhar quem anda (travelling), mudar de escala (zoom-out "powers of ten", mergulho macro), ligar duas ideias (corte casado com o mesmo enquadramento).
- **Variedade de escala:** alternar o micro, o humano e o geral/aéreo. Câmera "impossível" (dentro do corpo, seguindo uma partícula) prende muito.
- **Mostrar, não ilustrar a palavra:** para "invisível a olho nu", mostrar um olho olhando o travesseiro que parece limpo, em vez de um sinal de proibido.
- **Final em loop:** o último plano repete o enquadramento do primeiro, com o corte no ponto que emenda.

## Fórmula do prompt de cada plano (em inglês)
```
Vertical 9:16. [TAMANHO DO PLANO + ÂNGULO]: [SUJEITO com a descrição da bíblia] [UMA ação clara]. [CENÁRIO]. [LUZ]. [LENTE + profundidade de campo]. [MOVIMENTO DE CÂMERA]. Photorealistic, [estilo], smooth, no shake.
```
- **Em inglês:** as IAs de vídeo obedecem melhor. O resto do arquivo fica em português.
- **Cada prompt é completo sozinho**, porque a IA não lembra do plano anterior. Repita sempre as mesmas palavras da bíblia para o mesmo personagem ou objeto (ex.: "light-blue cotton t-shirt"), não sinônimos.
- **Uma ação por plano**, no máximo duas em sequência. Uma ação a mais costuma sair deformada.
- **Texto em visor vai entre aspas** e curto: `display showing "60 °C"`, `the brand "HRYZ ANIMATION" printed on the panel`.
- Entre 40 e 90 palavras. Mais que isso, a IA ignora o fim.
- **Marque as referências** no título do plano: `[REF-A] [REF-C]`.
- **Não usar:** nomes de pessoas reais, personagens ou marcas de terceiros, estilos de diretores ou de jogos específicos.

## Formato da entrega
Seguir a estrutura de `videos/acaros_travesseiro/prompts_ia.md`:
1. título;
2. "Como usar" (passos curtos para o dono);
3. bloco NEGATIVE;
4. bíblia visual;
5. A. Referências;
6. B. Planos, agrupados por bloco do roteiro. Cada plano tem um título `**NN · início–fim · tipo de plano e ângulo** [REFs]`, a fala citada acima do grupo e o prompt num bloco de código, para copiar com um toque no celular;
7. dicas de edição.

O bloco NEGATIVE padrão e o vocabulário de planos e movimentos estão em [vocabulario.md](referencias/vocabulario.md). O esqueleto pronto para preencher está em [modelo.md](referencias/modelo.md).
