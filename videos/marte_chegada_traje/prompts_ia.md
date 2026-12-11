# Chegada a Marte com o traje novo: decupagem e prompts para IA de vídeo

É a cena que o jogo toca quando o astronauta pousa em Marte (`jogo/cutscenes/marte_chegada.mp4`). A versão nova conta a mesma coisa da antiga (pouso, troca de traje, saída da nave, arma na mão), mas com a armadura branca e azul HRYZ da sua folha de referência.

**O que muda em relação ao vídeo antigo**
- **O rosto nunca aparece.** Na antiga, o homem aparecia sem capacete e a viseira era dourada. Agora o capacete EVA sai e o capacete novo entra **de costas para a câmera**, e todo plano de frente já mostra a viseira azul fechada.
- **Uma história contínua:** um homem, uma nave, uma manhã em Marte. Cada plano começa onde o anterior parou, sem planos soltos.
- **O fim casa com o jogo:** o último plano termina atrás do ombro dele, como a câmera do jogo em 3ª pessoa. Quando o vídeo acaba e o jogo começa, a imagem continua no mesmo enquadramento.

## Como usar
1. **Gere as referências primeiro** (seção A). A mais importante é a **REF-A**: a sua folha de referência (`videos/biblioteca3d/personagens/guerreiro_marte/referencia_traje_v3.webp`) é desenho; gere uma versão fotorrealista dela com o prompt da REF-A e use essa nas cenas.
2. **Anexe as referências** que cada plano pede (marcadas no título do plano, ex.: `[REF-A] [REF-C]`).
3. **Cole cada prompt como está.** Gere cada plano com 5 s, **sem áudio** (ou silencie na edição). O som do jogo entra depois.
4. **Formato:** horizontal **16:9**, em 1080p se a IA tiver a opção (o jogo aceita 720p).
5. **Na edição:** respeite a duração da tabela e a linha **↳**. Se a ação terminar antes, corte no fim da ação; se não couber, use os 5 s e me avise que eu reajusto.
6. **Me mande o MP4 final.** Eu comprimo (fica uns 5 MB) e troco no jogo.

```
NEGATIVE: visible face, human face, eyes, mouth, skin of the face, open visor, gold visor on the new helmet, other people, extra person, crew, subtitles, captions, on-screen text, watermark, logos other than "HRYZ" and "HRYZ ANIMATION", music, speech, voice, dialogue, voice-over, handheld camera shake, jitter, morphing armor, melting plates, extra arms, extra fingers, deformed hands, blue sky on Mars, green plants, water, cartoon, anime, 3D toy look, plastic look, oversaturated, low resolution
```

## Frases fixas (repetir igual em todo prompt, sem trocar por sinônimo)
- **SOLDADO (traje novo):** `the same armored soldier from the reference image: white armor plates with blue stripes over a black under-suit, the word "HRYZ" on the chest plate, white helmet with a closed glowing blue visor and a respirator with two round black filters, brown leather utility belt with pouches`
- **ASTRONAUTA (antes da troca):** `the same astronaut from the reference image: bulky white spacesuit with a closed gold mirrored visor`
- **SEM ROSTO:** `He is the only person in the scene. His face is never visible.`
- **BAÍA:** `a cramped armory bay inside a landing craft with white and light-blue ribbed walls, a suit-up cradle with two slim white robotic arms, a wall panel printed with the brand "HRYZ ANIMATION"`
- **MARTE:** `the surface of Mars: rust-orange dusty ground with scattered dark basalt rocks, a pale butterscotch hazy sky, low morning sun`
- **FUZIL:** `a compact white-and-blue plasma rifle with glowing blue energy cells`

**Fatos visuais que não podem sair errados:** de dia, o céu de Marte é enevoado e avermelhado-caramelo por causa da poeira, nunca azul; o chão é poeira cor de ferrugem com pedras escuras de basalto; não há água nem plantas. A gravidade é cerca de 38% da da Terra, então a poeira levantada sobe alto e cai devagar. Fonte: NASA, "Mars: Facts" (science.nasa.gov/mars/facts): "the sky would be hazy and red because of suspended dust instead of the familiar blue tint".

---

## A. Referências (gerar antes dos planos)

**REF-A · Folha do soldado, fotorrealista** (anexar a sua folha de referência junto)
```
Photorealistic character turnaround sheet, front, side and back views of one armored soldier standing in a neutral A-pose on a plain light-blue seamless studio background: white armor plates with blue stripes and lightly scratched edges over a black flexible under-suit, the word "HRYZ" printed on the chest plate and on the backpack, rounded white helmet with a blue stripe, short antenna and round side ear module, closed glowing blue visor, white respirator with two round black filters, big white shoulder pauldrons with blue trim, forearm guards with glowing blue light strips, brown leather utility belt with pouches, white knee and shin armor, heavy white armored boots, white backpack with glowing blue vents. Face never visible. Clean studio light, 50mm, sharp, high detail.
```

**REF-B · O astronauta que chega** (o personagem do jogo antes da troca)
```
Photorealistic full-body portrait of an astronaut in a bulky white spacesuit with a closed gold mirrored visor, standing on a plain light-blue seamless studio background, front three-quarter view, face never visible behind the gold visor. Clean studio light, 50mm, sharp, high detail.
```

**REF-C · A baía de armadura dentro da nave**
```
Photorealistic interior of a cramped armory bay inside a landing craft: white and light-blue ribbed walls, soft overhead strip lights, a raised circular suit-up cradle in the center with two slim white robotic arms folded above it, a wall rack holding white armor plates with blue stripes and a compact white-and-blue plasma rifle with glowing blue energy cells, a wall panel printed with the brand "HRYZ ANIMATION", a closed loading ramp at the back with a thin line of orange light leaking around it. Empty, no people. 24mm, high detail.
```

**REF-D · A nave pousada em Marte**
```
Photorealistic wide shot of a white landing craft with light-blue stripes standing on four landing legs on the surface of Mars: rust-orange dusty ground with scattered dark basalt rocks, a pale butterscotch hazy sky, low morning sun, long shadows, dust still settling around the legs. No people. 35mm, high detail.
```

---

## B. Planos (16:9, cerca de 25 s, sem fala)

### Ato 1: o pouso (0:00 a 0:02)

**01 · 0:00–0:02 · Detalhe rasante, pata da nave tocando o chão (gancho)** `[REF-D]`
```
16:9. Extreme low-angle close-up at ground level on the surface of Mars: rust-orange dusty ground with scattered dark basalt rocks. A heavy white metal landing foot of a landing craft slams down into the dust right in front of the lens, a ring of rust-orange dust bursts outward and rises high, falling slowly in low gravity. Pale butterscotch hazy sky, low morning sun backlighting the dust. 24mm, shallow depth of field, slow motion, static camera, photorealistic, no shake, no audio.
```
↳ corte seco para dentro da nave, no instante do impacto (a luz interna troca de vermelho para verde)

### Ato 2: a troca de traje (0:02 a 0:14,5)

**02 · 0:02–0:04,5 · Plano médio de costas, ele tira o capacete EVA** `[REF-B] [REF-C]`
```
16:9. Medium shot from directly behind: the same astronaut from the reference image (bulky white spacesuit with a closed gold mirrored visor) stands in a cramped armory bay inside a landing craft with white and light-blue ribbed walls. A red warning light turns green. With both gloved hands he lifts the helmet straight up off his head, showing only the back of his head with short dark hair. He is the only person in the scene. His face is never visible. Soft cool light, 35mm, slow push-in, photorealistic, smooth, no shake, no audio.
```
↳ corte seco (pulo de tempo curto): ele já sem o traje EVA, ainda de costas

**03 · 0:04,5–0:07 · Plano geral de costas, ele sobe no berço de vestir** `[REF-C]`
```
16:9. Wide shot from behind and slightly above: a man seen only from the back, wearing a tight black under-suit, short dark hair, steps up onto a raised circular suit-up cradle in a cramped armory bay inside a landing craft with white and light-blue ribbed walls, and opens his arms to the sides. Two slim white robotic arms unfold and lower toward him. A wall panel printed with the brand "HRYZ ANIMATION". He is the only person in the scene. His face is never visible. Soft cool light, 24mm, slow crane down, photorealistic, smooth, no shake, no audio.
```
↳ corte na ação: o braço robótico desce com o capacete

**04 · 0:07–0:09,5 · Close de costas, o capacete novo desce e trava** `[REF-A] [REF-C]`
```
16:9. Close-up from directly behind the man's head and shoulders, black under-suit, short dark hair: a slim white robotic arm lowers a rounded white helmet with a blue stripe, short antenna and round side ear module down over his head. The helmet seals onto the collar with a small puff of vapor and a ring of blue light at the neck. He is the only person in the scene. His face is never visible. Soft cool light from above, 50mm, shallow depth of field, static camera, photorealistic, smooth, no shake, no audio.
```
↳ corte de eixo (180°): a câmera passa para a frente, já com o capacete fechado

**05 · 0:09,5–0:11,5 · Primeiríssimo plano de frente, a viseira acende** `[REF-A]`
```
16:9. Extreme close-up, front view, centered and symmetrical: the white helmet of the same armored soldier from the reference image, with a closed dark visor and a respirator with two round black filters. The visor lights up from the edges into a glowing blue, and a thin breath of vapor leaves the two filters. Dark armory bay behind, soft cool rim light. His face is never visible. 85mm, very shallow depth of field, very slow push-in, photorealistic, smooth, no shake, no audio.
```
↳ corte para baixo: do capacete para o peito, onde as placas travam

**06 · 0:11,5–0:14,5 · Contra-plongée, as placas do peito e dos ombros travam** `[REF-A] [REF-C]`
```
16:9. Low-angle medium close-up: two slim white robotic arms clamp white armor plates with blue stripes onto the chest and shoulders of the same armored soldier from the reference image (white armor plates with blue stripes over a black under-suit, the word "HRYZ" on the chest plate, white helmet with a closed glowing blue visor and a respirator with two round black filters). The plates lock with small sparks, the blue light strips on his forearm guards switch on. He is the only person in the scene. His face is never visible. Armory bay ceiling lights, 35mm, slow orbit, photorealistic, smooth, no shake, no audio.
```
↳ corte no movimento: a órbita continua e abre para o plano geral

### Ato 3: a saída (0:14,5 a 0:25,5)

**07 · 0:14,5–0:17,5 · Plano geral frontal, ele desce do berço e pega o fuzil** `[REF-A] [REF-C]`
```
16:9. Wide shot, front view, symmetrical: the same armored soldier from the reference image (white armor plates with blue stripes over a black under-suit, the word "HRYZ" on the chest plate, white helmet with a closed glowing blue visor and a respirator with two round black filters, brown leather utility belt with pouches) steps down from the suit-up cradle and takes a compact white-and-blue plasma rifle with glowing blue energy cells from the wall rack. A wall panel printed with the brand "HRYZ ANIMATION" beside him. He is the only person in the scene. His face is never visible. 24mm, slow push-in, photorealistic, smooth, no shake, no audio.
```
↳ olhar: ele vira para a rampa, a câmera vai para trás dele

**08 · 0:17,5–0:20,5 · De costas, a rampa abre e ele desce para a luz** `[REF-A] [REF-C] [REF-D]`
```
16:9. Medium-wide shot from behind: the same armored soldier from the reference image (white armor plates with blue stripes, white backpack with glowing blue vents, brown leather utility belt) holds a compact white-and-blue plasma rifle low and walks toward the loading ramp as it lowers, flooding the bay with warm orange light and drifting rust-orange dust. Outside, the surface of Mars under a pale butterscotch hazy sky. His face is never visible. Backlit silhouette, 35mm, tracking shot following him, photorealistic, smooth, no shake, no audio.
```
↳ corte na ação: o pé dele sai da rampa e toca o chão

**09 · 0:20,5–0:22,5 · Detalhe rasante, a bota pisa a poeira (casa com o plano 01)** `[REF-A] [REF-D]`
```
16:9. Extreme low-angle close-up at ground level on the surface of Mars: rust-orange dusty ground with scattered dark basalt rocks. A heavy white armored boot with blue trim steps off the edge of a metal ramp and presses into the dust, leaving a deep print, a small cloud of dust rising slowly in low gravity. Pale butterscotch hazy sky, low morning sun. 24mm, shallow depth of field, slow motion, static camera, photorealistic, no shake, no audio.
```
↳ corte no movimento: a câmera sobe da bota até o ombro dele

**10 · 0:22,5–0:25,5 · Por cima do ombro, ele ergue o fuzil e olha o horizonte (fecha igual à câmera do jogo)** `[REF-A] [REF-D]`
```
16:9. Over-the-shoulder shot from behind and slightly above, like a third-person game camera: the same armored soldier from the reference image (white armor plates with blue stripes, white helmet with a closed glowing blue visor, white backpack with glowing blue vents) stands on the surface of Mars, raises a compact white-and-blue plasma rifle with glowing blue energy cells to his chest and looks toward the hazy horizon. The white landing craft with light-blue stripes behind him. He is the only person in the scene. His face is never visible. Low morning sun, 35mm, the camera rises from his boots and settles behind his right shoulder, then holds still, photorealistic, smooth, no shake, no audio.
```
↳ fim: o jogo começa neste enquadramento

---

## C. Dicas de edição
- **Planos casados:** o 01 (pata da nave) e o 09 (bota) usam o mesmo enquadramento rasante e o mesmo chão. Gere os dois na mesma sessão e com a mesma REF-D.
- **Plano difícil, o 06 (placas travando):** se a IA deformar as placas, troque por dois planos de 1,5 s: só o peito com "HRYZ" travando e só o antebraço com a faixa azul acendendo.
- **Plano difícil, o 02 (tirar o capacete):** se a IA virar o rosto dele para a câmera, gere de novo; não aceite nenhum quadro com rosto. Alternativa: começar o plano com o capacete já na mão dele, de costas.
- **Cor:** dentro da nave, frio (branco e azul-claro); fora, quente (laranja e caramelo). A troca de cor acontece na rampa, no plano 08.
- **Último quadro:** segure 0,5 s parado no fim do plano 10; o jogo troca para a câmera 3D nesse ponto.
- **Duração:** cerca de 25 s; a antiga tinha 18,7 s. O jogador pode pular com Enter, Esc ou o botão.
