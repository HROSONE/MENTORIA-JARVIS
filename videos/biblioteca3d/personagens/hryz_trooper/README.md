# Soldado Tático HRYZ (`hryz_trooper`)

Personagem 3D tático sci-fi modelado e esculpido no **Blender 4.0.2** com placas orgânicas abauladas (SubD + compound curvature), traje base muscular com dobras reais de tecido balístico, materiais PBR, decalques `HRYZ` e **esqueleto completo `game_engine` de 53 ossos** (incluindo os **30 ossos de falange dos 10 dedos articulados**, 100% compatível com `biblioteca3d/animacoes/universal.js`).

## Arquivos

- `hryz_trooper.blend` — Cena completa no Blender com todas as texturas empacotadas, 9 malhas semânticas limpas (`Undersuit_Body`, `Gloves_Articulated`, `Helmet_HRYZ`, `Torso_Armor`, `Backpack_Jetpack`, `Belt_And_Pouches`, `Arms_Armor`, `Legs_And_Boots`, `Decals_HRYZ`) e `Armature` (`HryzTrooperRig`, 53 ossos).
- `hryz_trooper.glb` — Modelo exportado em glTF 2.0 binário (~19,6 MB) com skinning de 53 ossos (30 falanges dos dedos), 9 malhas validadas sem avisos e materiais PBR pronto para Three.js / WebGL / engines 3D.
- `criar_personagem_hryz.py` — Script Blender reproduzível que recalibra a base anatômica (`realistas/maratonista.glb`), esculpe o traje muscular com dobras, molda as placas curvas em SubD, cria as luvas articuladas de 5 dedos, exporta `.blend`/`.glb` e gera os renders de estúdio Cycles (incluindo o close de flexão dos dedos).
- `gerar_texturas.py` — Gerador das 12 texturas PBR e decalques (`tex/`).
- `tex/` — Texturas de albedo, roughness, bump e decalques (`HRYZ` peitoral, costas e ombreiras com emblema circular Y + bordas azuis).
- `previas/` — Renders finais (`turnaround_3views.png`, `hero_3q.png`, `detalhes_close.png`, `close_hand_flex.png`).

## Como regenerar no Blender

```bash
python3 gerar_texturas.py
blender -b -P criar_personagem_hryz.py -- --samples 36
```

## Esqueleto (`HryzTrooperRig` — 53 ossos `game_engine`)

- **Corpo e cabeça (23 ossos):** `Root`, `pelvis`, `spine_01`, `spine_02`, `spine_03`, `neck_01`, `head`, `clavicle_l/r`, `upperarm_l/r`, `lowerarm_l/r`, `hand_l/r`, `thigh_l/r`, `calf_l/r`, `foot_l/r`, `ball_l/r`.
- **10 dedos articulados (30 ossos):** `thumb_01..03_l/r`, `index_01..03_l/r`, `middle_01..03_l/r`, `ring_01..03_l/r`, `pinky_01..03_l/r` (com luvas de 5 dedos separados, placa dorsal curva e 4 protetores de juntas `knuckles` acompanhando cada dedo).

## Versão do jogo (`hryz_trooper_jogo.glb`)

É o **Soldado HRYZ** do jogo Hryz City (personagem `guerreiro_marte` em `jogo/jogo.js`, que o astronauta veste ao pousar em Marte).
- Gerada por `otimizar_jogo.py` (Blender): simplifica cada malha com taxa por peça (capacete 20%, luvas 40%, mochila 45%, cinto 32%, resto 11–15%) e junta tudo numa malha só.
- **88 mil triângulos e 4,9 MB** (o original tem 506 mil e 19,6 MB); 17 materiais, então 17 chamadas de desenho.
- Mantém o esqueleto de 53 ossos: as animações universais do jogo (`animacoes/universal.js`) funcionam direto. Testado no jogo: parado, andar, trotar, correr, pular, rolar e mirar com o fuzil de plasma.
- Ao trocar o `hryz_trooper.glb`, rode de novo: `blender -b -P otimizar_jogo.py`. Se mantiver o mesmo nome do arquivo do jogo, suba a `VERSAO` em `sw.js` para quem instalou o app receber o modelo novo.
