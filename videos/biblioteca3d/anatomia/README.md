# Anatomia humana (órgãos, esqueleto e dentes)

`anatomia.glb` traz 208 ossos, 37 cartilagens, 28 dentes e 13 órgãos (estômago, pâncreas, intestinos delgado e grosso, fígado,
coração, pulmões, rins, cérebro e olhos), cada peça como uma malha separada com nome `categoria__nome` (ex.: `osso__left_femur`,
`dente__right_upper_secondary_canine_tooth`, `orgao__cerebro`). Medidas em metros, de um adulto.

## Crédito obrigatório (licença CC BY-SA 2.1 Japão)
Modelos derivados do **BodyParts3D**, © The Database Center for Life Science (DBCLS), licenciado sob
Creative Commons Attribution-Share Alike 2.1 Japan. Todo vídeo que usar estas peças deve trazer este crédito
(na descrição ou nos créditos finais). Obras derivadas do GLB seguem a mesma licença.

## Como usar
- `anatomia.js` → `encaixarAnatomia(ator)`: carrega o GLB e prende cada peça ao osso certo de um personagem realista
  (`criarLucasReal`), por ajuste de semelhança por segmento (tronco, coxa, perna, pé, braço, antebraço, mão). O personagem
  precisa estar em pose de repouso e sem transformação de grupo na hora do encaixe; depois pode ser posado à vontade.
- `criar_anatomia.py` (Blender 4.2) refaz o GLB a partir dos OBJ do BodyParts3D 4.0 (conjuntos is-a e part-of).
  Exemplo: `blender -b --python criar_anatomia.py -- --isa <pasta isa> --partof <pasta partof obj> --elem partof_elem.txt --saida anatomia.glb`.

Usado no Short `videos/decomposicao/` (O que sobra de você).
