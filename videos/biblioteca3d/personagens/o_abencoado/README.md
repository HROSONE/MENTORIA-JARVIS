# O Abençoado (`o_abencoado`)

Personagem 3D anime-fantasia modelado e esculpido no **Blender 4.0.2** com fidelidade às 4 vistas da folha de referência (`FRENTE | PERFIL DIREITO | COSTAS | PERFIL ESQUERDO`), materiais PBR 2K (preto-carvão nobre, branco-marfim sedoso, ouro metálico e olhos âmbar-dourados) e **esqueleto completo `game_engine` de 53 ossos** (incluindo os **30 ossos de falange dos 10 dedos articulados**, 100% compatível com `biblioteca3d/animacoes/universal.js`).

## Arquivos

- `o_abencoado.blend` — Cena completa no Blender com todas as 14 texturas empacotadas, **6 malhas semânticas limpas** (`Head_Face_Anime`, `Hair_Black_Anime`, `Hands_And_Gloves`, `Tunic_Hood_And_Stole`, `Waist_Coat_And_Ribbons`, `Pants_And_Boots`, 132.408 triângulos) e `Armature` (`AbencoadoRig`, 53 ossos).
- `o_abencoado.glb` — Modelo exportado em glTF 2.0 binário (~6,3 MB) com `Skins: 1`, **53 joints** (**30 joints dos dedos**), 6 malhas validadas sem avisos e materiais PBR pronto para Three.js / WebGL / engines 3D.
- `criar_abencoado.py` — Script Blender reproduzível que recalibra o esqueleto (`realistas/maratonista.glb`), esculpe cabeça/rosto anime com olhos âmbar projetados por raycast, cabelo preto bagunçado em ~78 mechas, mãos com luvas sem dedos e 10 dedos articulados, túnica esguia com gola alta, mangas 3/4 com barra dourada em ponta, capuz branco-marfim em V nas costas, estola diagonal com broche estrela, manto branco no braço direito, pingente central no peito, brasão geométrico dourado nas costas, faixas/cintas/fivela/cordões na cintura, sobretudo longo bipartido com 4 estrelas geométricas douradas, painéis e fitas brancas em S, calça contínua bloused e botas preto/branco/dourado com X dourado nas canelas.
- `gerar_texturas_abencoado.py` — Gerador das 14 texturas PBR 2K/1K (`tex/`).
- `montar_pranchas_abencoado.py` — Compositor das pranchas `turnaround_4views.png` e `comparacao_4views.png`.
- `tex/` — Texturas de tecido preto/marfim, bordados metálicos dourados (`coat_skirt_*`, `back_emblem_*`, `ivory_gold_*`), olhos anime âmbar-dourados (`eye_gold_anime.png`), pele anime e cabelo.
- `previas/` — Renders finais Cycles 36 samples (`comparacao_4views.png`, `turnaround_4views.png`, `hero_3q.png`, `close_head.png`).

## Como regenerar no Blender

```bash
/usr/bin/blender -b --python gerar_texturas_abencoado.py
/usr/bin/blender -b -P criar_abencoado.py -- --samples 36
/usr/bin/blender -b --python montar_pranchas_abencoado.py
```

## Esqueleto (`AbencoadoRig` — 53 ossos `game_engine`)

- **Corpo e cabeça (23 ossos):** `Root`, `pelvis`, `spine_01`, `spine_02`, `spine_03`, `neck_01`, `head`, `clavicle_l/r`, `upperarm_l/r`, `lowerarm_l/r`, `hand_l/r`, `thigh_l/r`, `calf_l/r`, `foot_l/r`, `ball_l/r`.
- **10 dedos articulados (30 ossos):** `thumb_01..03_l/r`, `index_01..03_l/r`, `middle_01..03_l/r`, `ring_01..03_l/r`, `pinky_01..03_l/r` (com luvas pretas sem dedos e punhos/braçadeiras dourados com ponta em V).
