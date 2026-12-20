// Linha do tempo do Short "O banjo do drywall" (módulo puro: roda no navegador e no Node; o som lê os mesmos instantes).
// Uso segundo o manual do fabricante: carrega o rolo e passa a fita pela fenda até ~15 cm além da lâmina, põe a massa, fecha;
// regula o parafuso; sacode a frente para baixo (a massa vai para a ponta); cola a ponta no começo da junta e segura com a
// espátula; puxa 25–30 cm de fita e desliza a espátula por cima, repetindo até o fim; segura com a espátula e corta na lâmina;
// tira o excesso de massa com a espátula.
export const PLANOS = [
  { id: 'gancho', t0: 0, t1: 3 }, { id: 'revela', t0: 3, t1: 6.5 }, { id: 'montagem', t0: 6.5, t1: 20.5 },
  { id: 'sacode', t0: 20.5, t1: 22.5 }, { id: 'inicio', t0: 22.5, t1: 26 },
  { id: 'puxa', t0: 26, t1: 30 }, { id: 'dentro', t0: 30, t1: 34.2 }, { id: 'corte', t0: 34.2, t1: 37.2 },
  { id: 'limpa', t0: 37.2, t1: 41.5 }, { id: 'fecho', t0: 41.5, t1: 45 },
];
export const TOTAL = 45;
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];
const cl = x => Math.min(1, Math.max(0, x));
export const sv = x => { x = cl(x); return x * x * (3 - 2 * x); };

// junta horizontal da parede do fundo: trecho 1 (feito no gancho/revelação) e trecho 2 (a demonstração inteira)
export const SEG1 = { x0: -2.35, x1: -1.25 };
export const SEG2 = { x0: -1.25, x1: 0.75 };   // termina antes do canto: o corpo do banjo (45 cm atrás da ponta) cabe até a parede verde
export const PASSO = 0.25, CICLO = 1.1, PUXA = 0.5;

/** passada no tempo p (s): ciclos de "puxa a fita (banjo anda) → desliza a espátula por cima"; devolve as posições em x */
export function passada(p, x0, xMax) {
  const i = Math.max(0, Math.floor(p / CICLO)), f = p - i * CICLO;
  const faca0 = x0 + i * PASSO, ini = i === 0 ? 0.15 : 0.04;
  let faca = faca0, ponta, desliza = 0;
  if (p < 0) ponta = x0 + 0.15;
  else if (f < PUXA) ponta = faca0 + ini + (0.34 - ini) * sv(f / PUXA);
  else { desliza = sv((f - PUXA) / (CICLO - PUXA)); faca = faca0 + PASSO * desliza; ponta = faca0 + 0.34; }
  ponta = Math.min(ponta, xMax); faca = Math.min(faca, ponta - 0.04);
  return { faca, ponta, desliza: f >= PUXA ? 1 : 0, ciclo: i, fase: f };
}
// trecho 1: gancho (p = 0,2 … 3,2) e revelação (p = 3,2 … 6,7)
export const pGancho = t => 0.2 + t;
// trecho 2: começa em t = 21 (puxa) e vai até a última puxada (t = 29,2: ponta no canto)
export const T_PASSADA = 26, P_FIM = 8.2;
export const pSeg2 = t => Math.min(P_FIM, t - T_PASSADA);
// corte (t global): segura com a espátula, torce o banjo (a fita rasga na lâmina serrilhada), afasta e passa a espátula no rabo
export const CORTE = { torce: 34.2 + 1.25, afasta: 34.2 + 1.65, rabo: 34.2 + 2.1 };
// limpeza: a espátula corre a junta inteira tirando o excesso (de −2,3 a 0,73 m)
export const limpaX = t => -2.3 + (0.73 + 2.3) * (0.15 * cl((t - 37.5) / 3.7) + 0.85 * sv((t - 37.5) / 3.7));
// montagem (u do plano, 0…14): o banjo no ar, peça por peça; depois a fita passa pela fenda, a massa entra, a fita é puxada
// (sai com massa nas costas), o parafuso abre (lâmina dosadora sobe, mais massa), tampa fecha, trava, alça, marca; desce à tábua
export const MONT = {
  peca: i => 0.3 + i * 0.62,                     // peças 0…7 (costas … rolo): cada uma leva 0,6 s
  fita: [5.35, 6.35], massa: [6.45, 7.45], puxa: [7.7, 9.5], parafuso: [9.5, 10.7],
  tampa: [10.85, 11.35, 11.95], trava: 11.95, alca: 12.35, placa: 12.75, desce: [13.2, 14.0],
};
