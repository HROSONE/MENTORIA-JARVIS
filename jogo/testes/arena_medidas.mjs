// grava as medidas do mapa para o Blender: node jogo/testes/arena_medidas.mjs
import { writeFileSync } from 'node:fs'; import { MAPA } from '../arena_regras.js';
writeFileSync(new URL('../../videos/biblioteca3d/cenarios/arena_hryz/arena_mapa.json', import.meta.url), JSON.stringify(MAPA)); console.log('ok');
