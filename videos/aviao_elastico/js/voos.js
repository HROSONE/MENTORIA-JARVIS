// Linha do tempo e voos do Short "Avião de cordão torcido" (módulo puro: roda no navegador e no Node, o som lê os mesmos instantes).
import { voar } from '../../biblioteca3d/brinquedos/aviao_elastico/voo.js';

export const PRE = 0.8;                                                   // pré-roll do lançamento (s antes da soltura)
export const PLANOS = [
  { id: 'gancho', t0: 0, t1: 2.6 }, { id: 'cordao', t0: 2.6, t1: 7.0 }, { id: 'encaixe', t0: 7.0, t1: 12.0 },
  { id: 'voo1', t0: 12.0, t1: 16.4 }, { id: 'ins2', t0: 16.4, t1: 17.4 }, { id: 'voo2', t0: 17.4, t1: 24.4 },
  { id: 'ins3', t0: 24.4, t1: 25.4 }, { id: 'voo3', t0: 25.4, t1: 31.8 }, { id: 'perto', t0: 31.8, t1: 34.4 },
];
export const TOTAL = 34.4;
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];
export const S_GANCHO = 8.2;                                              // instante do voo 3 em que o vídeo "fecha o laço"

// ------------------------------------------------------------------------------------------------ os três voos (simulação)
export const CORDOES = [
  { voltas: 30,  v0: 1.5, y0: 0.9,  gama0: 0.03, rh: 0.0052, passo: 0.020, nos: 0.15 },
  { voltas: 66,  v0: 2.8, y0: 1.35, gama0: 0,    rh: 0.0066, passo: 0.015, nos: 0.55 },
  { voltas: 240, v0: 2.8, y0: 1.35, gama0: 0,    rh: 0.0082, passo: 0.011, nos: 1.1 },
];
export const VOOS = CORDOES.map(c => voar({ voltas: c.voltas, v0: c.v0, y0: c.y0, gama0: c.gama0, empuxo0: 0.020 }));

