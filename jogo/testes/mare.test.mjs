// robô que joga a Maré Viva inteira: node --no-warnings jogo/testes/mare.test.mjs [lugar]
import { Vida, dist, chao } from '../mare_vida.js'; import { LUGARES } from '../mare_historia.js';
let ruim = 0; const so = process.argv[2];
for (let i = 0; i < LUGARES.length; i++) { const L = LUGARES[i]; if (so && L.id !== so) continue; const tempos = [];
  for (const semente of [7, 21, 99]) { const V = new Vida(i, { semente }), dt = 1 / 30; let erro = '', foge = 0;
    while (!V.fim && V.t < 600 && !erro) { const e = V.eu, a = V.alvo(); let d = [a[0] - e.p[0], a[1] - e.p[1], a[2] - e.p[2]], n = Math.hypot(...d) || 1; d = d.map(x => x / Math.max(1, n)); let corre = false;
      if (V.P.t === 'agir') { if (V.podeAgir) V.agir(); else if (!V.longe) d = [.5, .4, .8]; } if (V.fim) break;
      if (V.P.t === 'ficar' && n < 3) d = [0, 0, 0];
      for (const b of V.caca) if (dist(b.p, e.p) < b.ve + 3 && !(V.cardume?.rota && V.P.t === 'ficar')) { if (b.parado) { if (b.modo === 'caca' || dist(b.p, e.p) < 14) { if (!b.cansa) d = [0, 0, 0]; } } else if (b.modo === 'caca') corre = true; }
      for (const h of V.helices) { const dz = e.p[2] - h.em[2]; if (dz > 0 && dz < 9 && Math.hypot(e.p[0] - h.em[0], e.p[1] - h.em[1]) < h.raio + 2) { const c = h.liga + h.desliga, f = (V.t + h.f) % c; if (dz > 3.4 && !(f > h.liga && f < h.liga + 1)) d = [0, 0, dz < 5 ? .5 : 0]; else corre = true; } }
      for (const z of V.anzois) if (z.x && dist(z.x, e.p) < 5) { d[1] -= .9; d[0] += e.p[0] > z.x[0] ? .7 : -.7; }
      V.passo(dt, { d, corre }); V.ev.length = 0; if (!e.p.every(Number.isFinite) || e.p[1] < chao(L.fundo, e.p[0], e.p[2]) - .1 || e.p[1] > L.fundo.teto) erro = 'posição inválida ' + e.p; }
    if (!V.fim) { erro ||= `parou na parte ${V.parte + 1} (${V.P?.t}), n=${V.n}, em ${V.eu.p.map(x => x | 0)}`; ruim++; } tempos.push(erro || `${V.t | 0}s/${V.sustos} sustos`); }
  console.log(tempos.every(t => t.includes('sustos')) ? 'ok   ' : 'FALHA', L.id.padEnd(11), tempos.join('  |  ')); }
console.log(ruim ? `${ruim} falhas` : 'Maré Viva: todos os lugares terminam'); process.exit(ruim ? 1 : 0);
