# Soldado Tático HRYZ (`hryz_trooper`)

Personagem 3D hard-surface modelado no **Blender 4.0.2** com materiais PBR, decalques `HRYZ` e rig humanoide completo (22 ossos no padrão UE/Three.js).

## Arquivos

- `hryz_trooper.blend` — Cena completa no Blender com todas as texturas empacotadas, materiais PBR (cerâmica branca desgastada, azul cobalto, viseira metálica safira-ciano, emissores ciano, tecido ripstop charcoal, lona marrom-oliva e metais gunmetal/aço) e `Armature` (`HryzTrooperRig`).
- `hryz_trooper.glb` — Modelo exportado em glTF 2.0 binário (~3,5 MB) com skinning e materiais PBR pronto para Three.js / WebGL / engines 3D.
- `criar_personagem_hryz.py` — Script Blender reproduzível que reconstrói toda a malha, aplica o rig, exporta `.blend`/`.glb` e gera os renders de estúdio.
- `gerar_texturas.py` — Gerador das 12 texturas PBR e decalques (`tex/`).
- `tex/` — Texturas de albedo, roughness, bump e decalques (`HRYZ` peitoral, costas e ombreiras com emblema circular).
- `previas/` — Renders finais (`turnaround_3views.png`, `hero_3q.png`, `detalhes_close.png`).

## Como regenerar no Blender

```bash
python3 gerar_texturas.py
blender -b -P criar_personagem_hryz.py -- --samples 40
```

## Esqueleto (`HryzTrooperRig`)

22 ossos no padrão humanoide UE/Three.js:
`pelvis`, `spine_01`, `spine_02`, `spine_03`, `neck_01`, `head`, `clavicle_l/r`, `upperarm_l/r`, `lowerarm_l/r`, `hand_l/r`, `thigh_l/r`, `calf_l/r`, `foot_l/r`, `ball_l/r`.
