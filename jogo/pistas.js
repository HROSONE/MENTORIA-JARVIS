// PISTAS do Autódromo HRYZ: cada pista é uma lista de peças (reta, curva, looping, parafuso, salto) que vira uma fita 3D amostrada.
// Sem Three.js aqui: dá para testar no Node (jogo/testes/pistas.test.mjs).
// Convenção: T = frente, U = para cima da pista, L = esquerda (L = U × T). d > 0 é para a esquerda.
//
// Peças:  { r: metros, y: altura final }                       reta
//         { c: graus (+ esquerda), R: raio, y, b: inclinação } curva
//         { loop: raio, lado: desvio lateral }                 looping
//         { rolo: metros, v: voltas }                          parafuso (a pista gira em volta de si mesma)
//         { salto: vão, rampa, alt, desce, pouso }             rampa + buraco + rampa de pouso
//         { fecha: true }                                      liga o fim ao começo

export const PASSO = 1.5;
const suave = q => q * q * q * (q * (6 * q - 15) + 10);
const V = (x, y, z) => [x, y, z];
const soma = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
const esc = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const n = Math.hypot(...a) || 1; return [a[0] / n, a[1] / n, a[2] / n]; };

export function construirPista(def) {
  const W = def.largura || 15, bruto = [];                    // { p, u?, banco, vazio, cola, peca }
  let x = 0, y = def.y0 ?? 6, z = 0, th = 0, bancoAtual = 0;
  const y0 = y, pecas = [];
  const poe = o => bruto.push(o);
  const marca = (tipo, n0) => pecas.push({ tipo, i0: n0, i1: bruto.length });
  for (const s of def.pecas) {
    const n0 = bruto.length;
    if (s.r) {
      const n = Math.max(2, Math.round(s.r)), ya = y, yb = s.y ?? y, h = s.r / n, b0 = bancoAtual;
      for (let i = 0; i < n; i++) { const q = i / n; poe({ p: V(x + Math.sin(th) * h * i, ya + (yb - ya) * suave(q), z + Math.cos(th) * h * i), banco: b0 * (1 - suave(Math.min(1, i / 25))) }); }
      x += Math.sin(th) * s.r; z += Math.cos(th) * s.r; y = yb; bancoAtual = s.r >= 25 ? 0 : b0 * (1 - suave(s.r / 25)); marca('reta', n0);
    } else if (s.c) {
      const a = s.c * Math.PI / 180, sg = Math.sign(a), comp = Math.abs(a) * s.R, n = Math.round(comp), ya = y, yb = s.y ?? y, bk = sg * (s.b ?? 8) * Math.PI / 180, b0 = bancoAtual;
      const cx = x + Math.cos(th) * s.R * sg, cz = z - Math.sin(th) * s.R * sg;      // centro à esquerda (+) ou à direita (-)
      const ent = Math.min(28, comp * 0.35);
      for (let i = 0; i < n; i++) {
        const q = i / n, t = th + a * q, sai = s.segue ? 1 : Math.min(1, (n - i) / ent);
        const bq = b0 + (bk - b0) * suave(Math.min(1, i / ent));
        poe({ p: V(cx - Math.cos(t) * s.R * sg, ya + (yb - ya) * (s.linear ? q : suave(q)), cz + Math.sin(t) * s.R * sg), banco: bq * (0.45 + 0.55 * suave(sai)) });
      }
      th += a; x = cx - Math.cos(th) * s.R * sg; z = cz + Math.sin(th) * s.R * sg; y = yb; bancoAtual = bk * (s.segue ? 1 : 0.45); marca('curva', n0);
    } else if (s.loop) {
      const R = s.loop, n = Math.round(2 * Math.PI * R), T0 = V(Math.sin(th), 0, Math.cos(th)), L0 = V(Math.cos(th), 0, -Math.sin(th));
      for (let i = 0; i < n; i++) {
        const f = 2 * Math.PI * i / n, d = s.lado * suave(i / n);
        poe({ p: soma(soma(V(x, y + R * (1 - Math.cos(f)), z), T0, R * Math.sin(f)), L0, d), u: norm(soma(V(0, Math.cos(f), 0), T0, -Math.sin(f))), cola: true, banco: 0 });
      }
      x += L0[0] * s.lado; z += L0[2] * s.lado; bancoAtual = 0; marca('loop', n0);
    } else if (s.rolo) {
      const n = Math.round(s.rolo), v = s.v || 1, ya = y, yb = s.y ?? y;
      for (let i = 0; i < n; i++) { const q = i / n; poe({ p: V(x + Math.sin(th) * i * s.rolo / n, ya + (yb - ya) * suave(q), z + Math.cos(th) * i * s.rolo / n), banco: 2 * Math.PI * v * suave(q), cola: true }); }
      x += Math.sin(th) * s.rolo; z += Math.cos(th) * s.rolo; y = yb; bancoAtual = 0; marca('rolo', n0);
    } else if (s.salto) {
      const { rampa = 40, alt = 6, desce = 46, pouso = alt * 0.8, salto } = s, yb = s.y ?? y, tot = rampa + salto + desce, ya = y;
      for (let i = 0; i < tot; i++) {
        let h, vazio = false;
        if (i <= rampa) h = ya + alt * (i / rampa) ** 2;
        else if (i < rampa + salto) { const q = (i - rampa) / salto; h = (ya + alt) * (1 - q) + (yb + pouso) * q; vazio = true; }
        else h = yb + pouso * (1 - (i - rampa - salto) / desce) ** 2;
        poe({ p: V(x + Math.sin(th) * i, h, z + Math.cos(th) * i), vazio, banco: 0, rampa: i <= rampa, pouso: i >= rampa + salto });
      }
      x += Math.sin(th) * tot; z += Math.cos(th) * tot; y = yb; bancoAtual = 0; marca('salto', n0);
    } else if (s.fecha) {                                     // curva suave (Hermite) até a largada
      const D = Math.hypot(x, z), k = s.k ?? 1.1, m0 = [Math.sin(th) * D * k, Math.cos(th) * D * k], m1 = [0, D * k], n = Math.round(D * 1.1), ya = y;
      for (let i = 0; i < n; i++) {
        const t = i / n, t2 = t * t, t3 = t2 * t, h1 = 2 * t3 - 3 * t2 + 1, h2 = t3 - 2 * t2 + t, h4 = t3 - t2;
        poe({ p: V(h1 * x + h2 * m0[0] + h4 * m1[0], ya + (y0 - ya) * suave(t), h1 * z + h2 * m0[1] + h4 * m1[1]), banco: bancoAtual * (1 - suave(Math.min(1, t * 4))) });
      }
      marca('fecha', n0);
    }
  }
  // ---- reamostra com passo fixo pelo comprimento
  const acum = [0], NB = bruto.length;
  for (let i = 1; i <= NB; i++) { const a = bruto[i - 1].p, b = bruto[i % NB].p; acum.push(acum[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2])); }
  const total = acum[NB], N = Math.round(total / PASSO), ds = total / N, P = [], cola = [], vazio = [], banco = [], fixoU = [], tipo = [];
  let k = 0;
  for (let i = 0; i < N; i++) {
    const s = i * ds; while (acum[k + 1] < s) k++;
    const a = bruto[k], b = bruto[(k + 1) % NB], q = (s - acum[k]) / Math.max(1e-6, acum[k + 1] - acum[k]);
    P.push(soma(a.p.map(v => v * (1 - q)), b.p, q)); vazio.push(!!a.vazio); cola.push(!!a.cola);
    banco.push(a.banco + ((Math.abs(b.banco - a.banco) < 1 ? b.banco : a.banco) - a.banco) * q); fixoU.push(a.u ? norm(b.u ? soma(a.u.map(v => v * (1 - q)), b.u, q) : a.u) : null); tipo.push(a.rampa ? 'rampa' : a.pouso ? 'pouso' : a.vazio ? 'vazio' : pecas.find(pc => k >= pc.i0 && k < pc.i1)?.tipo);
  }
  const T = [], U = [], L = [], curv = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    // na borda de um salto a frente usa só o lado que tem pista
    const ant = P[(i - 1 + N) % N], pos = P[(i + 1) % N], t = vazio[(i + 1) % N] && !vazio[i] ? norm(soma(P[i], ant, -1)) : (vazio[(i - 1 + N) % N] && !vazio[i] ? norm(soma(pos, P[i], -1)) : norm(soma(pos, ant, -1)));
    let u = fixoU[i] || V(0, 1, 0); u = norm(soma(u, t, -esc(u, t)));
    if (banco[i]) { const l = cruz(u, t), c = Math.cos(banco[i]), s = Math.sin(banco[i]); u = norm(soma(u.map(v => v * c), l, s)); }
    T.push(t); U.push(u); L.push(norm(cruz(u, t)));
  }
  for (let i = 0; i < N; i++) { const a = T[(i - 2 + N) % N], b = T[(i + 2) % N]; curv[i] = esc(soma(b, a, -1), L[i]) / (4 * ds); }
  const sN = m => { let j = 0; while (j < N && P[j] && acumMenor(j, m)) j++; return j * ds; };   // metros "de projeto" → s real
  const acumMenor = (j, m) => j * ds < m;
  return { def, W, N, ds, total, P, T, U, L, curv, cola, vazio, tipo, sN,
    pecas: pecas.map(pc => ({ tipo: pc.tipo, s0: acum[pc.i0], s1: acum[pc.i1] })) };
}

/** trechos em que a pista passa perto demais de si mesma: devolve [{ i, j, dist, dy }] (vazio = projeto bom) */
export function cruzamentos(pt, folgaY = 6.5) {
  const r = [], { N, P, W, ds } = pt, longe = Math.round(45 / ds);
  for (let i = 0; i < N; i += 3) for (let j = i + longe; j < N; j += 3) {
    if (N - j + i < longe) continue;
    const dx = P[i][0] - P[j][0], dz = P[i][2] - P[j][2], h = Math.hypot(dx, dz); if (h > W + 2.5) continue;
    const dy = Math.abs(P[i][1] - P[j][1]); if (dy < folgaY) r.push({ i: Math.round(i * ds), j: Math.round(j * ds), h: +h.toFixed(1), dy: +dy.toFixed(1), t: pt.tipo[i] + '/' + pt.tipo[j] });
  }
  return r;
}

/** posição no mundo de um ponto (s, d) */
export function indice(pt, s) { const q = ((s % pt.total) + pt.total) % pt.total / pt.ds, i = Math.floor(q) % pt.N; return [i, (i + 1) % pt.N, q - Math.floor(q)]; }

export const PISTAS = [
  {
    id: 'praia', nome: 'Circuito da Praia', desc: 'Curvas inclinadas, um S rápido e a primeira rampa.', voltas: 3, tema: 'praia', dific: 'Fácil', rivais: [0.88, 0.91, 0.935],
    pecas: [
      { r: 140 }, { c: 95, R: 75, b: 16 }, { r: 60 }, { c: -75, R: 60, b: 14 }, { c: 85, R: 60, b: 14 },
      { r: 40, y: 9 }, { salto: 30, rampa: 40, alt: 5, desce: 44, y: 6 }, { r: 40 }, { c: 160, R: 85, b: 32 }, { r: 90, y: 6 }, { c: -70, R: 85, b: 12 }, { c: 70, R: 85, b: 12 }, { fecha: true },
    ],
    turbos: [[90, 0], [505, 2], [960, -2]],
  },
  {
    id: 'canion', nome: 'Cânion Radical', desc: 'Looping gigante, salto sobre o abismo e bolas de aço balançando.', voltas: 3, tema: 'canion', dific: 'Média', rivais: [0.92, 0.95, 0.975],
    pecas: [
      { r: 170, y: 10 }, { loop: 20, lado: 20 }, { r: 60 }, { c: 90, R: 70, b: 22, y: 16 }, { r: 60, y: 20 }, { salto: 58, rampa: 46, alt: 8, desce: 60, y: 14 }, { r: 40 },
      { c: 100, R: 62, b: 26 }, { r: 110, y: 20 }, { c: -90, R: 60, b: 20 }, { r: 40 }, { c: 170, R: 60, b: 28, y: 12 }, { r: 60 }, { fecha: true },
    ],
    turbos: [[105, 0], [488, 0], [1285, 0]], bolas: [[872, 0], [918, 1.7]],
  },
  {
    id: 'orbita', nome: 'Anel de Órbita', desc: 'No espaço: parafuso, dois loopings, espiral e blocos que se mexem.', voltas: 3, tema: 'orbita', dific: 'Difícil', rivais: [0.94, 0.965, 0.99],
    pecas: [
      { r: 150, y: 14 }, { rolo: 130, v: 1 }, { r: 40 }, { c: 90, R: 65, b: 30, y: 24 }, { r: 90 }, { loop: 18, lado: 19 }, { r: 26 }, { loop: 23, lado: 19 }, { r: 40 },
      { c: 450, R: 58, b: 24, y: 64, linear: true }, { r: 50 }, { salto: 78, rampa: 50, alt: 8, desce: 70, pouso: 7, y: 40 }, { r: 110 }, { c: 90, R: 62, b: 28, y: 26 }, { r: 26 }, { rolo: 105, v: -1 }, { r: 26, y: 16 }, { c: 90, R: 62, b: 24 }, { fecha: true },
    ],
    turbos: [[90, 0], [450, 0], [1308, 0]], blocos: [[1588, 0], [1636, 1.5]],
  },
];
