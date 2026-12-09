# Short "Avião de cordão torcido" (Hryz Animation)

Vertical 1080×1920, 30 fps, 34,4 s, sem narração, sem legenda, sem música. Só a marca (asa e carimbo no chão) e as faixas de distância pintadas no chão.
Cenário: **estúdio azul-claro neutro com linhas em grade** (o mesmo da "Chave quebrada"; módulo `biblioteca3d/cenarios/estudio_azul/`). Pedido do dono: sem floresta.
Referência do dono: brinquedo de balsa e espuma cujo cordão (supermola amarela) já vem torcido; ao soltar, a hélice gira sozinha e o avião voa.

## O que é real e o que é ilustrativo
- **Real:** o princípio (energia guardada na torção do cordão elástico, que gira a hélice ao desenrolar) é o de qualquer avião de borracha; o desenho do brinquedo segue a foto do dono.
- **Ilustrativo:** a física do voo é um modelo simples nosso (`biblioteca3d/brinquedos/aviao_elastico/voo.js`, massa 10 g, asa de 0,03 m², planeio ~6:1). As distâncias 5 m, 15 m e 30 m **saem da simulação**, não de medida no brinquedo real. As voltas (30, 66, 240) também são do modelo. Não citar como dado do brinquedo.

## Decupagem (função · plano · ângulo/lente · movimento e motivo · luz · transição)
| t (s) | plano | função | enquadramento / lente | movimento | transição |
|---|---|---|---|---|---|
| 0–2,6 | **gancho** | mostrar o resultado: o avião planando, hélice em borrão, HRYZ na asa, sombra no chão em grade | plano médio baixo, atrás e ao lado, 30° vertical | câmera segue o voo 3 (de 8,2 s ao toque no chão); o quadro final do vídeo é igual a este (laço) | corte seco |
| 2,6–7,0 | **cordao** | o objeto-herói: cordão amarelo torcido pendurado na mão, quica como mola | macro, 30°, papel milimetrado azul atrás | entra devagar nas voltas (empurra) | corte |
| 7,0–12,0 | **encaixe** | como se usa: argola no gancho da hélice, estica, argola no gancho da cauda; no fim o avião gira e mostra a asa | macro vertical (o avião de nariz para cima como na foto), 28° | afasta→aproxima levemente, paralaxe da grade | corte |
| 12,0–16,4 | **voo1** | cordão pouco torcido: lançamento fraco, mergulha e desliza (~5 m) | lateral alta 27→30°, segue | câmera acompanha o avião; olha um pouco para baixo (chão e sombra) | corte |
| 16,4–17,4 | **ins2** | cordão mais torcido (voltas maiores) | macro | empurra | corte |
| 17,4–24,4 | **voo2** | voo suave de ~15 m | lateral alta | acompanha | corte |
| 24,4–25,4 | **ins3** | cordão muito torcido, voltas grandes e nós | macro | empurra | corte |
| 25,4–31,8 | **voo3** | o voo longo, ~30 m, passando as faixas de 5, 10, 15… no chão | lateral alta | acompanha | corte |
| 31,8–34,4 | **perto** | o fecho: mesma câmera do gancho, 2,6 s antes dele | atrás/ao lado, baixa | acompanha | laço: último quadro = primeiro |

Luz: luz de estúdio clara (sol branco com sombra suave + céu azul-claro); a sombra do avião no chão dá a altura e a velocidade. Sem tremor de câmera.

## Marca
HRYZ ANIMATION: pintada na **asa** (face de cima, lida de trás para a frente, nunca espelhada) e **carimbada no chão** além da faixa dos 30 m (aparece no gancho e no fecho). Nunca duplicada por dentro e por fora.

## Cenas e arquivos
`js/voos.js` linha do tempo e voos (puro); `js/cena.js` cena, câmeras e mãos; `eventos.mjs` → `eventos.json` (instantes e rotação da hélice para o som); `sfx.py` som; `render.js`, `quadros.js`, `montar.sh`.
Render: `node render.js --trabalhadores 2` (~6 min, 1031 quadros), `W=540 H=960 node quadros.js <pasta>/q t1 t2 …` para conferir quadros; `bash montar.sh quadros som.wav aviao_elastico.mp4` (acabamento `claro`: sem vinheta nem contraste, para manter o azul-claro).

## Som (só gravações reais CC0 da biblioteca)
Ranger do cordão (0322, 0616), argolas de arame encaixando (qubodupImpactMetal + 0445), luva e manga (0576 abafado), ar da mão ao lançar (1800), toque da balsa no chão (qubodupImpactWood) e deslize (0576). A hélice usa a gravação de ar 1486 filtrada e modulada na frequência das pás, seguindo a rotação do `eventos.json` (cai quando o cordão desenrola; some quando a ponta toca o chão).
