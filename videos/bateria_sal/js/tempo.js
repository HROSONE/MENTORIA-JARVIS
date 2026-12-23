// Linha do tempo do Short "Bateria de sal grosso" (módulo puro: roda no navegador e no Node; o som lê os mesmos instantes).
export const PLANOS = [
  { id: 'mascara', t0: 0, t1: 2.5 }, { id: 'pote', t0: 2.5, t1: 5 }, { id: 'drone', t0: 5, t1: 8 },
  { id: 'copos', t0: 8, t1: 11 }, { id: 'celula', t0: 11, t1: 14 }, { id: 'serie', t0: 14, t1: 19 },
  { id: 'led', t0: 19, t1: 22 }, { id: 'dentro', t0: 22, t1: 27 }, { id: 'fonte', t0: 27, t1: 30 },
  { id: 'cloro', t0: 30, t1: 34 }, { id: 'visor', t0: 34, t1: 39 }, { id: 'fecho', t0: 39, t1: 45 },
];
export const TOTAL = 45;
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];

// Plano 1: tempo da captura CMU 02_06 (curvar, pegar do chão, levantar). Toca 0,45 → 1,57 s do clipe em 2,5 s (câmera lenta 0,45x).
export const clipeMascara = u => 0.45 + u * 0.45;
// Plano 2: a pá inclina e os cristais caem no pote entre 0,25 e 1,9 s do plano
export const inclinaPa = u => Math.min(1, Math.max(0, (u - 0.15) / 0.7));
export const QUEDA0 = 0.3, QUEDA1 = 1.9;
