// Linha do tempo do Short "Centrífuga: ontem e hoje" (módulo puro: roda no navegador e no Node, o som lê os mesmos instantes).
export const PLANOS = [
  { id: 'gancho', t0: 0, t1: 2.5 }, { id: 'geral', t0: 2.5, t1: 5 }, { id: 'encaixe', t0: 5, t1: 8 },
  { id: 'manivela', t0: 8, t1: 11 }, { id: 'relogio', t0: 11, t1: 14 }, { id: 'hoje', t0: 14, t1: 17 },
  { id: 'carga', t0: 17, t1: 21 }, { id: 'deseq', t0: 21, t1: 25 }, { id: 'correcao', t0: 25, t1: 28 },
  { id: 'giro', t0: 28, t1: 33 }, { id: 'comparar', t0: 33, t1: 38 }, { id: 'micro', t0: 38, t1: 44.3 }, { id: 'fecho', t0: 44.3, t1: 45 },
];
export const TOTAL = 45;
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const inv = (a, b, x) => clamp((x - a) / (b - a));
const suave = x => { x = clamp(x); return x * x * (3 - 2 * x); };

// manivela (1900): velocidade em rad/s, sobe de 0 a 12 rad/s (~2 voltas por segundo) entre 8,3 e 10,5 s
export const crankVel = t => 12 * suave(inv(8.3, 10.5, t));
// rotor (hoje): rpm do visor
export function rotorRpm(t) {
  if (t < 21.6) return 0;
  if (t < 23.0) return 900 * suave(inv(21.6, 22.6, t));
  if (t < 24.2) return 900 * (1 - suave(inv(23.0, 24.2, t)));
  if (t < 28.0) return 0;
  if (t < 31.8) return 4000 * suave(inv(28.0, 29.2, t));
  return 4000 * (1 - suave(inv(31.8, 32.6, t)));
}
const rotorVelVis = t => Math.min(45, rotorRpm(t) / 60 * Math.PI * 2);   // rad/s na tela (limitado: acima disso é só borrão)
// ângulos por integração numérica (tabela a 240 Hz, para o vídeo poder ser renderizado em qualquer ordem)
function tabela(vel, ate = 46, hz = 240) { const a = new Float64Array(Math.ceil(ate * hz) + 2); for (let i = 1; i < a.length; i++) a[i] = a[i - 1] + vel((i - 0.5) / hz) / hz; return t => { const f = clamp(t * hz, 0, a.length - 2), i = Math.floor(f); return a[i] + (a[i + 1] - a[i]) * (f - i); }; }
export const crankAng = tabela(crankVel);
export const rotorAng = tabela(rotorVelVis);
// cronômetro do visor (segundos): 10:00 parado; na correria final conta de 10:00 a 0:00 em ~3,6 s
export function timerSeg(t) {
  if (t < 21.6) return 600;
  if (t < 28) return Math.max(0, 600 - Math.floor(Math.max(0, Math.min(t, 23.0) - 21.6)));
  if (t < 28.6) return 600;
  return Math.max(0, Math.round(600 * (1 - inv(28.6, 32.2, t))));
}
