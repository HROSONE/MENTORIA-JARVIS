# Ácaros no travesseiro: decupagem completa + prompts para IA de imagem e vídeo

Versão "IA gera tudo". O texto do dono continua igual, palavra por palavra. A voz é gravada por cima.
São 37 planos em cerca de 91 s, com média de 2,5 s por plano: cortes rápidos, câmera sempre com motivo e sem tremer.

## Como usar
1. **Primeiro gere as 5 referências** (seção A). Elas mantêm o mesmo homem, o mesmo ácaro e o mesmo quarto em todos os planos. Em cada plano que pede `[REF-X]`, anexe essa imagem como referência de personagem ou estilo.
2. **Cole o prompt de cada plano exatamente como está.** Os prompts ficam em inglês porque as IAs de vídeo seguem melhor em inglês. Cada um é completo sozinho, porque a IA não lembra do plano anterior.
3. **Gere cada vídeo com 5 s**, mesmo que o plano seja mais curto, e depois corte para a duração da tabela. Na edição, os cortes caem no começo de cada frase.
4. **Formato:** vertical 9:16, 1080×1920. Se a IA tiver opção de áudio, use "sem música, sem voz".
5. **Marca HRYZ ANIMATION:** vai impressa no higrômetro, na balança e no painel da máquina. Se a IA entortar as letras, me manda o vídeo que eu aplico a marca certinha por cima.
6. **Cole este bloco no campo de "negative prompt"** quando a IA tiver esse campo. Quando não tiver, cole no fim do prompt.

```
NEGATIVE: subtitles, captions, on-screen text, watermark, logos other than "HRYZ ANIMATION", music, voice-over, handheld camera shake, jitter, morphing, extra legs, deformed hands, extra fingers, cartoon, anime, 3D toy look, plastic look, oversaturated, blurry subject, low resolution
```

## Bíblia visual (vale para todos os planos)
- **Estilo:** cinema realista, documentário científico de alto orçamento, luz física, grão de filme leve.
- **Macro:** lente macro 100 mm ou lente "probe" (sonda), profundidade de campo bem curta.
- **Cenário:** azul-claro, a cor do canal. Paredes do quarto azul-claro, fronha e lençol azul-claro.
- **Movimento de câmera:** sempre suave, de dolly ou gimbal, nunca na mão.
- **Ácaro real (Dermatophagoides):**
  - corpo oval translúcido creme, cerca de 0,3 mm;
  - 8 patas curtas articuladas e cutícula com estrias finas;
  - poucos pelos longos (cerdas);
  - **não tem olhos**;
  - aparelho bucal pequeno na frente, com o intestino escuro aparecendo através do corpo.
- **Fezes:** bolinhas marrons bem menores que o ácaro.
- **Personagem:** homem brasileiro de uns 30 anos, pele morena, cabelo escuro curto e encaracolado, barba rala, camiseta de algodão azul-claro.

---

## A. Referências (gerar primeiro, como imagem)

**REF-A: o homem (folha de personagem)**
```
Character reference sheet, photorealistic. Brazilian man about 30 years old, warm brown skin, short dark curly hair, light stubble, friendly tired face, wearing a light-blue cotton t-shirt. Front view, 3/4 view and profile side by side on a plain light-blue background, soft even studio light, natural skin texture with pores, 85mm lens, sharp focus.
```

**REF-B: o ácaro**
```
Scientific macro photograph of a single house dust mite (Dermatophagoides pteronyssinus) on a light-blue cotton weave, photorealistic, full color (not electron microscope gray). Oval translucent creamy-white body with fine striated cuticle, eight short jointed legs, a few long sparse hairs, no eyes, tiny mouthparts at the front, darker gut faintly visible through the body. 100mm macro lens, f/4, focus stacked, soft diffused light from above, shallow background blur.
```

**REF-C: o quarto**
```
Photorealistic Brazilian bedroom at night, light-blue painted walls, double bed with light-blue pillowcases and white sheets, wooden nightstand with a small digital thermo-hygrometer, window with thin curtains showing palm tree silhouettes and warm city lights outside, cool blue moonlight through the window, warm humid atmosphere, cinematic 35mm, soft haze.
```

**REF-D: o higrômetro HRYZ**
```
Product photo of a small white digital thermo-hygrometer standing on a wooden nightstand, grey-green LCD screen showing "24.0 °C" on top and "78 %" below, the brand "HRYZ ANIMATION" printed in navy blue above the screen, photorealistic, macro 100mm, soft side light, shallow depth of field.
```

**REF-E: a máquina HRYZ**
```
Photorealistic white front-load washing machine in a bright laundry room with light-blue tiles, round chrome door with glass, control panel with a small digital display showing "60 °C", the brand "HRYZ ANIMATION" printed on the panel, soft daylight from a window, 35mm lens.
```

---

## B. Os 37 planos

### Gancho: 0:00 a 0:05
> Fala: "TEM BICHO VIVO DENTRO DO TEU TRAVESSEIRO? Sim. E não é um ou dois."

**01 · 0:00–0:02 · Detalhe macro, nível do chão, a pata entra na lente** `[REF-B]`
```
Vertical 9:16. Extreme macro, lens at fabric level: the jointed leg of a house dust mite steps toward the camera and almost touches the lens, giant light-blue cotton threads around like logs, the translucent creamy body looming above. Rack focus from the leg tip to the mite's body. Probe macro lens, very shallow depth of field, soft cool light, photorealistic scientific documentary, smooth slow push-in, no camera shake.
```

**02 · 0:02–0:03,5 · Recuo macro revelando a colônia** `[REF-B]`
```
Vertical 9:16. Extreme macro of a light-blue pillowcase weave, the camera pulls back smoothly and reveals dozens of translucent creamy house dust mites crawling between the threads, tiny white skin flakes and brown pellets scattered around. 100mm macro, shallow depth of field, cool soft light, photorealistic, smooth dolly-out, no shake.
```

**03 · 0:03,5–0:05 · Zoom-out de uma vez: do tecido ao quarto escuro** `[REF-C]`
```
Vertical 9:16. One continuous ultra-fast zoom-out: from the microscopic weave of a light-blue pillowcase out to the full pillow, then to the whole bed in a dark Brazilian bedroom at night with a man sleeping, moonlight from the window. Seamless "powers of ten" style pull-back, photorealistic, cinematic, smooth, no shake.
```
*Se a IA não conseguir o zoom contínuo:* gere só o quarto, com a câmera recuando rápido, e corte seco do plano 02 para ele.

### O que são: 0:05 a 0:17,5
> Fala: "Ácaros da poeira doméstica, bichinhos microscópicos de 0,3 mm, invisíveis a olho nu, parentes das aranhas."

**04 · 0:05–0:08 · Travelling lateral, câmera na altura do ácaro** `[REF-B]`
```
Vertical 9:16. Side tracking shot at the height of the creature: a single house dust mite walks along a thick light-blue cotton thread from left to right, its eight jointed legs moving in a realistic alternating gait, the camera tracks with it at the same speed. Translucent creamy body, fine hairs catching the backlight. 100mm macro, shallow depth of field, photorealistic, smooth, no shake.
```

**05 · 0:08–0:10 · Olho humano: "invisíveis a olho nu"** `[REF-A]`
```
Vertical 9:16. Extreme close-up of the man's brown eye opening and looking down, then rack focus to the light-blue pillow in front of him, which looks perfectly clean and empty. Morning soft window light, photorealistic skin texture, 100mm macro, shallow depth of field, smooth, no shake.
```

**06 · 0:10–0:11 · Ácaro de frente, contra-plongée** `[REF-B]`
```
Vertical 9:16. Low-angle front view of a house dust mite facing the camera, front legs slightly raised, centered, symmetrical, dark soft background, rim light outlining its translucent body. 100mm macro, photorealistic, static for one second then a tiny push-in.
```

**07 · 0:11–0:12 · Mesmo enquadramento, agora uma aranha (corte casado)**
```
Vertical 9:16. Low-angle front view of a small brown house spider facing the camera, front legs slightly raised, centered, symmetrical, same framing and same dark soft background with rim light. Macro lens, photorealistic, tiny push-in.
```

> Fala: "Eles vivem no travesseiro e no colchão porque é lá que tem comida:"

**08 · 0:12–0:14,5 · Plongée total: a cama à noite, descendo** `[REF-A] [REF-C]`
```
Vertical 9:16. Top-down overhead shot of the man sleeping on his back in bed, light-blue pillow and sheets, cool moonlight stripes from the window across the bed. The camera slowly descends straight down toward the pillow. Photorealistic, cinematic night, 24mm, smooth crane down, no shake.
```

**09 · 0:14,5–0:17,5 · Câmera rasante no travesseiro até o rosto** `[REF-A]`
```
Vertical 9:16. Camera skims low across the surface of a light-blue pillow toward the sleeping man's cheek, ending in an extreme close-up of his skin with visible pores and tiny peeling flakes, moonlight. Probe macro lens, shallow depth of field, photorealistic, smooth slow glide, no shake.
```

### Comida: 0:17,5 a 0:22,5
> Fala: "a pele morta que tu solta dormindo, cerca de 1,5 g por dia por pessoa."

**10 · 0:17,5–0:20 · Câmera lenta: flocos de pele caindo no feixe de luar** `[REF-A]`
```
Vertical 9:16. Slow motion macro: tiny translucent flakes of dead skin detach from the sleeping man's cheek and drift down through a beam of moonlight onto the light-blue pillow, glittering like dust. Backlit, dark background, 100mm macro, photorealistic, smooth, no shake.
```

**11 · 0:20–0:22,5 · Ácaros comendo uma escama de pele** `[REF-B]`
```
Vertical 9:16. Extreme macro: three house dust mites gather around a large flat translucent flake of human skin lying on light-blue cotton threads and nibble at its edge with their tiny mouthparts. Slow push-in, 100mm macro, shallow depth of field, soft cool light, photorealistic, no shake.
```

### Clima: 0:22,5 a 0:31,5
> Fala: "Quente e úmido, entre 20 e 26°C com umidade de 70 a 80%, é o paraíso deles, ou seja, o clima do Brasil."

**12 · 0:22,5–0:25 · Vidro embaçado com gotas, noite tropical lá fora** `[REF-C]`
```
Vertical 9:16. Macro of a bedroom window glass covered in condensation droplets, one drop running down, behind it out of focus: palm tree silhouettes and warm city lights of a hot humid Brazilian night. Rack focus from the droplets to the palms. Photorealistic, 100mm, smooth, no shake.
```

**13 · 0:25–0:28,5 · Aproximação lenta do higrômetro HRYZ** `[REF-D]`
```
Vertical 9:16. Slow push-in on a small white digital thermo-hygrometer on a wooden nightstand at night, grey-green LCD showing "24.0 °C" and "78 %", the brand "HRYZ ANIMATION" printed above the screen, faint moonlight and a dim glow from the display, bed blurred in the background. Photorealistic, 100mm macro, shallow depth of field, smooth, no shake.
```

**14 · 0:28,5–0:30 · A colônia prosperando no calor úmido** `[REF-B]`
```
Vertical 9:16. Low macro dolly gliding forward through a thriving colony of house dust mites on a light-blue pillow weave, warm humid haze, tiny water droplets on the threads, mites crawling in every direction. 100mm macro, photorealistic, smooth, no shake.
```

**15 · 0:30–0:31,5 · Aérea: cidade brasileira quente e úmida**
```
Vertical 9:16. Aerial drone shot at dusk over a Brazilian coastal city, palm trees, apartment buildings, humid haze in the warm orange and blue light, the camera glides forward smoothly. Photorealistic, cinematic, no shake.
```

### Quantos: 0:31,5 a 0:45,5
> Fala: "Travesseiro: 1.000 a 5.000 ácaros por grama de poeira"

**16 · 0:31,5–0:33,8 · Balança de precisão com 1 g de poeira**
```
Vertical 9:16. Top-down then slow push-in: a black precision jewelry scale on a light-blue seamless background, a small pile of grey house dust with fibers and hair on the steel plate, green LED display showing "1.00 g", the brand "HRYZ" printed on the scale. Clean studio light, photorealistic, macro 60mm, smooth, no shake.
```

**17 · 0:33,8–0:35,5 · Mergulho macro: a poeira está viva** `[REF-B]`
```
Vertical 9:16. Fast smooth macro dive into a pile of grey house dust: fibers like a tangled forest, and it is crawling with dozens of translucent house dust mites. Probe macro lens, photorealistic, shallow depth of field, no shake.
```

> Fala: "Colchão: pode passar de 10 milhões no total"

**18 · 0:35,5–0:38,8 · Colchão em corte, pontinhos acendendo**
```
Vertical 9:16. A mattress cut in half in a dark studio showing its layers: fabric, foam and pocket springs. Thousands of tiny glowing points light up one by one throughout the fabric and foam layers, like stars appearing. The camera tracks sideways along the cut. Photorealistic, cinematic dark studio, 50mm, smooth, no shake.
```

> Fala: "Um travesseiro com 6 anos de uso pode ter até 10% do peso formado por ácaros mortos e detritos deles"

**19 · 0:38,8–0:41,4 · Travesseiro velho girando no estúdio azul**
```
Vertical 9:16. An old worn pillow, yellowed with large brownish sweat stains and flattened shape, on a light-blue seamless studio background. The camera slowly orbits around it, hard key light revealing the stains and lumpy texture. Photorealistic product cinematography, 50mm, smooth, no shake.
```

**20 · 0:41,4–0:43,5 · O corte revela o recheio**
```
Vertical 9:16. The same old yellowed pillow is cleanly sliced in half, the two halves separate and reveal the inside: grey matted filling full of dust, dark specks and debris. Light-blue seamless studio background, photorealistic, slow motion, 50mm, smooth, no shake.
```

**21 · 0:43,5–0:45,5 · Macro dentro do corte: cascas mortas** `[REF-B]`
```
Vertical 9:16. Extreme macro push into the cut surface of an old pillow filling: tangled grey fibers full of dead dust mite husks, broken legs, brown pellets and dust. Probe macro lens, photorealistic, harsh side light, smooth, no shake.
```

### O perigo: 0:45,5 a 0:57
> Fala: "O perigo não é o bicho, é o cocô dele:"

**22 · 0:45,5–0:48 · O ácaro sai e deixa as bolinhas** `[REF-B]`
```
Vertical 9:16. Extreme macro: a house dust mite walks away from the camera across light-blue cotton threads, leaving a trail of tiny round brown fecal pellets behind. Rack focus from the mite to the pellets in the foreground. 100mm macro, photorealistic, smooth, no shake.
```

> Fala: "O ácaro não morde nem pica."

**23 · 0:48–0:51 · Ácaro passando na pele, sem morder** `[REF-B]`
```
Vertical 9:16. Extreme macro of human forearm skin with giant hairs like a forest, a house dust mite wanders slowly across it harmlessly, the skin calm and untouched. Soft warm light, 100mm macro, photorealistic, shallow depth of field, smooth tracking, no shake.
```

> Fala: "O problema são as fezes: cada um produz umas 20 por dia. São elas que causam alergia."

**24 · 0:51–0:53 · Plongée: campo de bolinhas no tecido**
```
Vertical 9:16. Top-down extreme macro of a light-blue cotton weave covered with hundreds of tiny round brown fecal pellets of dust mites, slow rotating descent toward them. 100mm macro, photorealistic, cool soft light, smooth, no shake.
```

**25 · 0:53–0:55 · Ele vira na cama e a poeira sobe no luar** `[REF-A] [REF-C]`
```
Vertical 9:16. The sleeping man turns his head on the light-blue pillow, the pillow puffs, and a cloud of fine dust particles rises into a beam of moonlight, glowing, slow motion. Backlit, dark bedroom, photorealistic, 50mm, smooth, no shake.
```

**26 · 0:55–0:57 · Seguindo uma partícula até a narina** `[REF-A]`
```
Vertical 9:16. Macro: the camera follows a single glowing dust particle as it floats slowly toward the sleeping man's nostril and is drawn in with his breath. Moonlit, dark, shallow depth of field, photorealistic, smooth, no shake.
```

### Alergia: 0:57 a 1:09,5
> Fala: "Os ácaros respondem por 70 a 80% dos casos de rinite alérgica no Brasil, e são um dos maiores gatilhos de asma."

**27 · 0:57–1:01 · Dentro do nariz: a mucosa reage**
```
Vertical 9:16. Inside the human nasal cavity, realistic medical visualization: wet glossy pink mucous membrane with fine blood vessels, tiny brown particles land on it and the tissue slowly turns redder and swells. Camera glides forward through the passage. Photorealistic, endoscope look, soft light, smooth, no shake.
```

**28 · 1:01–1:05 · Brônquio fechando**
```
Vertical 9:16. Inside a human bronchial airway, realistic medical visualization: the ringed tube walls are glossy and pink, then they tighten and swell, narrowing the passage while mucus appears. Camera moves slowly forward. Photorealistic, endoscope look, smooth, no shake.
```

> Fala: "Espirro, nariz entupido, olho coçando de manhã: pode ser o travesseiro."

**29 · 1:05–1:07,5 · Manhã: o espirro em câmera lenta** `[REF-A] [REF-C]`
```
Vertical 9:16. Morning in a bedroom with light-blue walls, sunlight through the window. The man sits up in bed, his face tenses, he inhales twice and sneezes, slow motion, a fine spray backlit by the sunbeam. Medium close-up, photorealistic, 50mm, smooth, no shake.
```

**30 · 1:07,5–1:09,5 · Olho vermelho e foco no travesseiro** `[REF-A]`
```
Vertical 9:16. Close-up of the man rubbing his red itchy eye in the morning light, then rack focus to the light-blue pillow in the foreground. Photorealistic skin, 85mm, shallow depth of field, smooth, no shake.
```

### O que fazer: 1:09,5 a 1:29
> Fala: "Lavar fronha e lençol toda semana, de preferência em água a 60°C, que mata os ácaros"

**31 · 1:09,5–1:12 · A fronha entra na máquina** `[REF-E] [REF-A]`
```
Vertical 9:16. Close-up of hands pushing a light-blue pillowcase and white sheet into a front-load washing machine and closing the round glass door with a firm click. Bright laundry room with light-blue tiles, daylight, photorealistic, 35mm, smooth, no shake.
```

**32 · 1:12–1:15,5 · Painel em 60 °C, corte para o tambor girando** `[REF-E]`
```
Vertical 9:16. Close-up of the washing machine panel: a finger presses a button and the display shows "60 °C", the brand "HRYZ ANIMATION" printed on the panel. Then the view through the round glass door: the drum spinning with the light-blue pillowcase tumbling in hot foamy water, steam on the glass. Photorealistic, macro 60mm, smooth, no shake.
```

> Fala: "Usar capa antiácaro no travesseiro e no colchão"

**33 · 1:15,5–1:19 · Zíper da capa antiácaro fechando**
```
Vertical 9:16. Macro tracking shot along the zipper of a tight-weave white anti-mite pillow cover, the zipper slider moves forward and closes the teeth one by one, sealing the pillow inside. Soft daylight, 100mm macro, photorealistic, smooth, no shake.
```

> Fala: "Deixar o travesseiro no sol, que o sol mata ácaro"

**34 · 1:19–1:22,5 · Travesseiro no varal, sol forte**
```
Vertical 9:16. Low-angle shot of a light-blue pillow hanging on a clothesline with wooden pins in a sunny Brazilian backyard, bright blue sky, strong midday sun with a natural lens flare, slight breeze moving the pillow. Photorealistic, 24mm, smooth slow push-in, no shake.
```

> Fala: "Trocar o travesseiro a cada 2 anos"

**35 · 1:22,5–1:25 · O velho sai, o novo cai** `[REF-C]`
```
Vertical 9:16. On a bed with light-blue sheets in a sunny bedroom: an old yellowed stained pillow is pulled out of frame, and a brand-new white fluffy pillow drops onto the bed and bounces softly, slow motion. Photorealistic, 35mm, smooth, no shake.
```

> Fala: "Manter a umidade do quarto abaixo de 50% quando der"

**36 · 1:25–1:29 · O número da umidade baixando** `[REF-D]`
```
Vertical 9:16. Close-up of the white digital thermo-hygrometer "HRYZ ANIMATION" on a wooden nightstand in a bright sunny bedroom with the window open, the humidity reading on the LCD counts down from "78 %" to "45 %", the temperature shows "23.5 °C". Photorealistic, macro 100mm, shallow depth of field, smooth slow push-in, no shake.
```

### Fecho e loop: 1:29 a 1:31

**37 · 1:29–1:31 · Volta ao plano 01** `[REF-B]`
```
Vertical 9:16. Extreme macro, lens at fabric level: a house dust mite walks toward the camera across giant light-blue cotton threads, its jointed leg reaching for the lens. Probe macro lens, very shallow depth of field, soft cool light, photorealistic, smooth slow push-in, no shake.
```
*Corte no exato momento em que a pata encosta na lente, para o vídeo emendar no começo quando repetir.*

---

## Dicas de edição
- **Cortes:** sempre seco, no começo de cada frase. Nas frases longas, corte também no meio, onde a fala respira.
- **Casados:** 06→07 (ácaro → aranha, mesmo enquadramento) e 03 (zoom-out contínuo).
- **Ritmo:** planos curtos no gancho (1,5 a 2 s) e mais longos onde a fala explica (nariz, brônquio).
- **Números na tela:** só os que a imagem mostra de verdade (higrômetro, balança, máquina). Os números fortes da fala (1,5 g, 20 por dia, 10 milhões, 10%, 70 a 80%) ficam só na voz.
- **Som:** sem música. Se a IA gerar som ambiente, deixe bem baixo por baixo da voz.
