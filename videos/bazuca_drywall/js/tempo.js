// Linha do tempo do Short "A bazuca do drywall" (módulo puro: roda no navegador e no Node; o som lê os mesmos instantes).
export const PLANOS = [
  { id: 'gancho', t0: 0, t1: 3 }, { id: 'revela', t0: 3, t1: 7 }, { id: 'encher', t0: 7, t1: 13 },
  { id: 'fita', t0: 13, t1: 16.5 }, { id: 'comeco', t0: 16.5, t1: 20 }, { id: 'dentro', t0: 20, t1: 25 },
  { id: 'corte', t0: 25, t1: 28.5 }, { id: 'canto', t0: 28.5, t1: 32.5 }, { id: 'acabamento', t0: 32.5, t1: 37.5 },
  { id: 'fecho', t0: 37.5, t1: 41 },
];
export const TOTAL = 41;
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];
const cl = x => Math.min(1, Math.max(0, x));
const sv = x => { x = cl(x); return x * x * (3 - 2 * x); };

// Junta 1 (x = 0): a ponta sobe de 0,85 a 2,45 m entre 0 e 6,6 s (a fita começa em 0,25 m, fora de quadro)
export const J1_INI = 0.25;
export const alturaJ1 = t => 0.85 + (2.45 - 0.85) * (0.55 * cl(t / 6.6) + 0.45 * sv(t / 6.6));
// Plano "encher": 9 bombadas entre 0,6 e 5,6 s do plano
export const BOMBADAS = 9, B0 = 0.6, B1 = 5.6;
export const bomba = u => { const k = cl((u - B0) / (B1 - B0)) * BOMBADAS; return { curso: 0.5 - 0.5 * Math.cos(k * Math.PI * 2), nivel: k / BOMBADAS }; };
// Junta 2 (x = −1,2): empurra o controle (fita avança 4 cm) e sobe; corta perto de 2,3 m e termina rolando até 2,48 m
export const J2_INI = 0.2, J2_CORTE = 2.3, J2_FIM = 2.48;
export const alturaJ2 = t => {               // t global, de 16,5 s (comeco) a ~27 s (corte)
  const u = t - 16.5;
  if (u < 1.1) return J2_INI;
  if (u < 3.5) return J2_INI + (1.25 - J2_INI) * sv((u - 1.1) / 2.4) * 0.6 + (1.25 - J2_INI) * 0.4 * cl((u - 1.1) / 2.4);
  if (u < 8.5) return 1.25 + (2.05 - 1.25) * cl((u - 3.5) / 5);
  if (u < 9.4) return 2.05 + (J2_CORTE - 2.05) * sv((u - 8.5) / 0.9);
  if (u < 10.4) return J2_CORTE;                    // pausa: puxa o tubo e corta
  return J2_CORTE + (J2_FIM - J2_CORTE) * sv((u - 10.4) / 0.9);
};
export const gooser = t => sv((t - 16.5 - 0.35) / 0.55);        // fita sai 4 cm empurrando o controle
export const corteK = t => sv((t - 16.5 - 9.6) / 0.5);         // lâmina atravessa a fita
// Canto (x = 1,2): desce de 2,45 a 0,5 m com a roda vincadora para fora
export const alturaCanto = u => 2.45 - (2.45 - 0.5) * (0.6 * cl((u - 0.4) / 3.4) + 0.4 * sv((u - 0.4) / 3.4));
// Acabamento: rolo de canto (0–2,5 s do plano) e espátula na junta 1 (2,5–5 s)
export const rolo = u => 2.4 - 1.7 * sv(u / 2.4);
export const espatula = u => 2.45 - 1.9 * sv((u - 2.55) / 2.35);
