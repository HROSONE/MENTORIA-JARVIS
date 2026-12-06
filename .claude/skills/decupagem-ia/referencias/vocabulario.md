# Vocabulário de direção para prompts (termo em inglês = o que a IA entende)

## Tamanho do plano
| português | no prompt | quando usar |
|---|---|---|
| detalhe / macro extremo | `extreme macro`, `extreme close-up` | gancho, textura, coisa pequena, prova visual |
| primeiríssimo plano | `extreme close-up of the face/eye` | emoção, reação, sintoma |
| close | `close-up` | rosto, objeto com marca, visor |
| plano médio | `medium shot`, `medium close-up` | ação de uma pessoa (sentar, espirrar, pegar) |
| plano geral | `wide shot` | onde estamos, situar antes de mergulhar |
| aérea | `aerial drone shot` | lugar, país, clima, escala grande |

## Ângulo
- `low-angle` (contra-plongée): dá poder ou ameaça, bom para bicho e herói.
- `high-angle`, `top-down overhead` (plongée): mostra padrão, quantidade ou alguém vulnerável.
- `eye-level`, `lens at fabric level` / `at the height of the creature`: põe o espectador dentro do mundo do personagem.
- `side view`, `front view, centered, symmetrical`: bons para comparação e corte casado.
- `POV`: o espectador vira o personagem.

## Lente e foco
- `100mm macro, shallow depth of field`: macro realista.
- `probe macro lens`: lente de sonda; passa rente às coisas, perspectiva de inseto.
- `24mm` / `35mm`: ambiente e ação; `50mm`: neutro; `85mm`: rosto bonito, fundo desfocado.
- `rack focus from A to B`: a troca de foco conduz o olhar (revela ou liga duas coisas).
- `focus stacked`: tudo nítido em macro (bom para imagens de referência).

## Movimento (sempre com motivo; sempre terminar com `smooth, no shake`)
| movimento | no prompt | motivo |
|---|---|---|
| aproximação | `slow push-in` | aumentar a importância, tensão |
| recuo revelando | `pulls back and reveals` | surpresa ("não é um, são dezenas") |
| acompanhar | `tracking shot, the camera tracks with it` | seguir quem anda |
| rasante | `camera skims low across the surface toward` | viagem dentro do mundo pequeno |
| descida | `slowly descends straight down`, `crane down` | entrar na cena por cima |
| órbita | `the camera slowly orbits around it` | mostrar um objeto como produto ou prova |
| mergulho | `fast smooth macro dive into` | trocar de escala para dentro |
| zoom-out contínuo | `one continuous ultra-fast zoom-out, seamless powers of ten` | do micro ao humano num só fôlego |
| seguir partícula | `the camera follows a single particle as it` | câmera impossível, prende muito |
| viagem interna | `inside the human [órgão], realistic medical visualization, camera glides forward` | mostrar o efeito no corpo |
| câmera lenta | `slow motion` | espirro, queda, poeira, respingo |

## Luz
- `soft cool light`, `moonlight`, `beam of moonlight`: noite e mundo micro.
- `backlit` / `rim light`: partículas, pelos e translucidez aparecem.
- `hard key light`: revela mancha, textura e sujeira.
- `bright daylight`, `strong midday sun with natural lens flare`: dicas, solução, alívio.
- `clean studio light on a light-blue seamless background`: produto, objeto ou prova (cor do canal).

## Transições (feitas na edição)
- **Corte seco** no início da frase: é o padrão.
- **Corte casado:** dois planos com o mesmo enquadramento e assunto diferente (ácaro → aranha).
- **Mudança de escala:** zoom-out contínuo ou mergulho macro. Se a IA não conseguir, gerar os dois planos e cortar seco no pico do movimento.

## Bloco NEGATIVE padrão
```
NEGATIVE: other people, extra person, subtitles, captions, on-screen text, watermark, logos other than "HRYZ ANIMATION", music, speech, voice, dialogue, voice-over, handheld camera shake, jitter, morphing, extra legs, deformed hands, extra fingers, cartoon, anime, 3D toy look, plastic look, oversaturated, blurry subject, low resolution
```
Se o vídeo for de propósito em desenho ou estilizado, tirar `cartoon, anime, 3D toy look` do bloco.

## Falhas comuns das IAs e como contornar
- **Letras tortas:** texto curto e entre aspas. Se mesmo assim sair errado, o dono manda o trecho e a marca é aplicada na pós-produção.
- **Patas e dedos a mais:** descrever a quantidade certa ("eight short jointed legs") e evitar mãos em close fazendo coisa complicada.
- **Personagem mudando de cara:** gerar a folha de personagem (REF) e anexar em todo plano; repetir a mesma descrição palavra por palavra.
- **Movimento que não acontece:** um verbo claro por plano, com a câmera descrita no fim.
- **Duração:** a IA gera 5 a 10 s. Pedir 5 s e cortar na edição.
- **A IA desenha o que a fala nega** (lição do vídeo dos ácaros, dez/2026): em "o ácaro não morde nem pica", ela pôs uma marca vermelha de picada embaixo do bicho. Quando a imagem precisa mostrar a **ausência** de algo, dizer explicitamente no prompt: `the skin stays completely normal: no redness, no bump, no bite mark, no blood`.
- **Exagero médico:** pedir "mucosa inflamada" gerou sangue e feridas. Limitar: `only slightly redder and swollen, clear wet mucus, no blood, no wounds`.
- **Bicho real virando monstro:** o ácaro ganhou cauda segmentada e ferrão. Descrever também o que ele NÃO tem (`oval rounded unsegmented body, no tail, no stinger, no eyes`) e anexar a REF em **todo** plano do bicho, inclusive no último.
- **Partícula que vira faísca:** "glowing particle" sai como brasa ou fogo. Usar `a tiny pale grey dust particle, softly backlit (not glowing, not a spark)`.
- **Resolução:** muitas IAs entregam 720×1280 a 24 fps. Pedir 1080p quando houver a opção; se não, dá para subir a resolução na pós-produção.

