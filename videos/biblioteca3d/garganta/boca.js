// GARGANTA, parte 2: do texto (em sons) aos movimentos. A memória guarda só formas de boca, força do ar e melodia: nenhum áudio.
import { Garganta, SR, N } from './corda.js';
export const H = 110, C = N + 3, LM = 3.4;
const PR = 1, PH = .5, PB = .4;   // peso de: som mal falado, salto de nota na emenda, emenda em si
const TIL = '\u0303', VOG = 'aeiouɐɛɪɔʊ', CL = {};
[['oral', 'ptk'], ['orals', 'bdɡ'], ['chia', 'fsʃx'], ['zune', 'vzʒ'], ['nasal', 'mnɲŋ'], ['liq', 'lɾʎ'], ['semi', 'jwʲ'], ['frente', 'eiɛɪ'], ['meio', 'aɐ'], ['tras', 'ouɔʊ'], ['pausa', '_']].forEach(([n, s]) => { for (const c of s) CL[c] = n; });
const PERTO = { a: 'ɐ', ɐ: 'a', i: 'ɪ', ɪ: 'i', u: 'ʊ', ʊ: 'u', e: 'ɛ', ɛ: 'e', o: 'ɔ', ɔ: 'o', w: 'ʊ', j: 'ɪ', ʲ: 'ɪ', ŋ: 'n', ʎ: 'l', ɲ: 'n', ɡ: 'k', x: 'ʃ' };
export const base = p => p[0], vogal = p => VOG.includes(p[0]), classe = p => p ? CL[p[0]] || 'pausa' : 'pausa';
/** lista de sons [[letra, inicio, fim]] ou texto de sons -> fones {s, forte, ini, fim, pal} */
export function fones(l) {
  if (typeof l === 'string') l = [...l.normalize('NFD')].map(c => [c, 0, 0]);
  const r = []; let forte = 0, desde = null, pal = true;
  for (const [c, a, b] of l) {
    if (c === 'ˈ' || c === 'ˌ') { forte = c === 'ˈ' ? 2 : 1; desde ??= a; continue; }
    if (c === ' ') { pal = true; desde ??= a; continue; }
    if (c === TIL || c === 'ː') { const u = r[r.length - 1]; if (u) { if (c === TIL) u.s = u.s[0] + TIL; u.fim = b; } continue; }
    if ('.,!?;:'.includes(c)) { r.push({ s: '_', p: c, forte: 0, ini: desde ?? a, fim: b, pal: true }); desde = null; pal = true; continue; }
    const u = { s: c, forte: 0, ini: desde ?? a, fim: b, pal }; if (vogal(u.s)) { u.forte = forte; forte = 0; } r.push(u); desde = null; pal = false;
  }
  return r;
}
export const lar = k => Math.max(-LM, Math.min(LM, Math.atanh(Math.max(-.9985, Math.min(.9985, k)))));
/** monta a memória a partir do que veio do arquivo */
export function abre({ info, q, som, bat }) {
  const nf = q.length / C, uni = [], por = {};
  info.forEach((f, fi) => f.fones.forEach((p, i) => {                                                      // cada som vira duas metades: a emenda cai no meio, onde a boca está parada
    const m = (p.a + p.b) >> 1, e = f.fones[i - 1], d = f.fones[i + 1];
    [[p.a, Math.max(p.a + 1, m)], [Math.max(p.a + 1, m), Math.max(p.a + 2, p.b)]].forEach(([a, b], lado) => { const u = { s: p.s, lado, a, b: Math.min(b, nf), e: e?.s || '_', d: d?.s || '_', forte: p.forte, fi, n: uni.length, jeito: f.jeito, ruim: p.r || 0, dur: p.b - p.a, fimf: d?.s === '_' }; uni.push(u); (por[p.s + lado] ||= []).push(u); });
  }));
  const dura = {}; for (const u of uni) if (!u.lado) for (const k of [u.s + (u.forte ? 1 : 0) + (u.fimf ? 1 : 0), u.s]) (dura[k] ||= []).push(u.dur); for (const k in dura) { dura[k].sort((a, b) => a - b); dura[k] = [dura[k][dura[k].length >> 1], dura[k].length]; }
  return { info, q, som, bat, nf, uni, por, dura };
}
const viz = (a, b) => a === b ? 0 : a[0] === b[0] ? .25 : classe(a) === classe(b) ? .5 : 1;
export function escolhe(M, F, { jeito = 'narrador' } = {}) {
  const { q, por, dura } = M, alvo = []; F.forEach((p, i) => { for (const lado of [0, 1]) alvo.push({ p, lado, e: F[i - 1]?.s || '_', d: F[i + 1]?.s || '_', fimf: F[i + 1]?.s === '_' }); });
  const Q = (fr, j) => q[fr * C + j] / 127 * LM, junta = (a, b) => { let s = 0; const x = a.b - 1, y = b.a; for (let j = 0; j < 14; j++) { const d = Q(x, 3 + j) - Q(y, 3 + j); s += d * d * (j < 8 ? 1 : .5); } const g = (q[x * C + 2] - q[y * C + 2]) / 25; const h1 = q[x * C], h2 = q[y * C]; return PB + 1.5 * Math.sqrt(s / 10) + (h1 && h2 ? PH * Math.min(1.2, Math.abs(h1 - h2) / 14) : 0) + .3 * Math.abs(g); };
  let ant = null; const tras = [];
  for (const t of alvo) {
    let c = por[t.p.s + t.lado] || [], ex = 0; const sub = t.p.s[1] ? [t.p.s[0]] : [PERTO[t.p.s[0]], t.p.s[0] + TIL]; if (c.length < 4) c = c.concat(...sub.map(s => (por[s + t.lado] || []).map(u => ({ ...u, sub: 1.5 }))));
    if (!c.length) c = por['ɐ' + t.lado];
    const dm = (dura[t.p.s] || [16])[0];
    const v = c.map(u => { const perto = t.lado ? viz(u.d, t.d) : viz(u.e, t.e), longe = t.lado ? viz(u.e, t.e) : viz(u.d, t.d); return { u, c: (u.sub || 0) + PR * u.ruim + 1.6 * perto + .35 * longe + (vogal(t.p.s) ? .5 * Math.abs((u.forte > 1) - (t.p.forte > 1)) : 0) + (u.fimf === t.fimf ? 0 : .4) + (u.jeito === jeito ? 0 : .45) + .35 * Math.abs(Math.log(Math.max(2, u.dur) / dm)) }; }).sort((a, b) => a.c - b.c).slice(0, 45);
    for (const x of v) { if (!ant) { x.t = x.c; continue; } let m = 1e9, w = 0; ant.forEach((y, i) => { const k = y.t + (y.u.n + 1 === x.u.n && y.u.fi === x.u.fi ? 0 : junta(y.u, x.u)); if (k < m) { m = k; w = i; } }); x.t = m + x.c; x.w = w; }
    tras.push(v); ant = v;
  }
  let i = ant.reduce((m, x, k) => x.t < ant[m].t ? k : m, 0); const r = []; for (let k = tras.length - 1; k >= 0; k--) { r[k] = tras[k][i].u; i = tras[k][i].w; } return { alvo, r, custo: Math.min(...ant.map(x => x.t)) / tras.length };
}
const sil = F => F.map((p, i) => ({ i, forte: p.forte, v: vogal(p.s) })).filter(x => x.v);
/** melodia: copia o sobe e desce de uma frase parecida, sílaba por sílaba */
function melodia(M, F, fr, tq, { jeito, tom, vida, sorte }) {
  const grupos = []; let g = []; F.forEach((p, i) => { if (p.s === '_') { if (g.length) grupos.push({ g, p: p.p }); g = []; } else g.push(i); }); if (g.length) grupos.push({ g, p: '.' });
  M.mel ||= M.info.flatMap(f => { const o = []; let l = []; f.fones.forEach((p, i) => { if (p.s === '_') { if (l.length > 2) o.push({ l, p: p.p, jeito: f.jeito }); l = []; } else if (vogal(p.s)) { const h = []; for (let k = p.a; k < p.b && k < M.nf; k++) if (M.q[k * C]) h.push(M.q[k * C]); h.sort((a, b) => a - b); if (h.length) l.push({ forte: p.forte, h: h[h.length >> 1] }); } }); if (l.length > 2) o.push({ l, p: 0, jeito: f.jeito }); return o; });
  const pts = []; let usado = -1;
  grupos.forEach((G, gi) => {
    const v = G.g.filter(i => vogal(F[i].s)); if (!v.length) return; const fim = '.!'.includes(G.p) ? '.' : G.p === '?' ? '?' : ',', cand = M.mel.map((m, k) => { const f2 = !m.p ? ',' : '.!'.includes(m.p) ? '.' : m.p === '?' ? '?' : ','; return { m, k, c: Math.abs(Math.log(m.l.length / v.length)) * 3 + (f2 === fim ? 0 : 1.5) + (m.jeito === jeito ? 0 : 2) + (k === usado ? 1 : 0) + ((k * 7919 + gi * 104729 + sorte * 31) % 97) / 97 * .8 }; }).sort((a, b) => a.c - b.c)[0]; usado = cand.k; const L = cand.m.l, A = v.length, B = L.length;
    const D = Array.from({ length: A }, () => new Float64Array(B)), W = D.map(() => new Int8Array(B)); for (let a = 0; a < A; a++) for (let b = 0; b < B; b++) { const c = Math.abs((F[v[a]].forte > 1) - (L[b].forte > 1)) + 1.5 * Math.abs(a / Math.max(1, A - 1) - b / Math.max(1, B - 1)); const o = [a && b ? D[a - 1][b - 1] : a || b ? 1e9 : 0, a ? D[a - 1][b] + .3 : 1e9, b ? D[a][b - 1] + .3 : 1e9], k = o.indexOf(Math.min(...o)); D[a][b] = c + o[k]; W[a][b] = k; }
    const y = Array(A).fill(0).map(() => []); let a = A - 1, b = B - 1; for (;;) { y[a].push(L[b].h); if (!a && !b) break; const k = W[a][b]; if (k === 0) { a--; b--; } else if (k === 1) a--; else b--; }
    v.forEach((i, k) => { let s = y[k].reduce((p, c) => p + c) / y[k].length; if (fim === '?' && k >= A - 1) s += 8; pts.push([(tq[i][0] * .4 + tq[i][1] * .6), s]); if (k === A - 1) pts.push([tq[i][1], s + (fim === '.' ? -3 : fim === '?' ? 6 : 1.5)]); });
  });
  const med = M.med ||= (() => { const h = []; for (let i = 0; i < M.nf; i++) if (M.q[i * C]) h.push(M.q[i * C]); h.sort((a, b) => a - b); return h[h.length >> 1]; })();
  const f0 = new Float32Array(fr); let k = 0; for (let i = 0; i < fr; i++) { while (k < pts.length - 1 && pts[k + 1][0] <= i) k++; const [x, a] = pts[k] || [0, med], [z, b] = pts[k + 1] || [x + 1, a], m = Math.max(0, Math.min(1, (i - x) / Math.max(1, z - x))), s = m * m * (3 - 2 * m); f0[i] = a + (b - a) * s; }
  for (let v = 0; v < 2; v++) for (let i = 2; i < fr - 2; i++) f0[i] = (f0[i - 2] + f0[i - 1] * 2 + f0[i] * 3 + f0[i + 1] * 2 + f0[i + 2]) / 9;
  return f0.map(s => 440 * 2 ** ((med + (s - med) * vida + tom * 4 + 126 - 276) / 48));                          // nota guardada em quartos de semitom
}
/** devolve o som, a nota e a abertura das cordas em cada instante, e onde está cada letra */
export function fala(M, sons, o = {}) {
  const { jeito = 'narrador', tom = 0, vida = 1, ritmo = .95, abre = .6, incl = .05, ar = 2.2, cons = 2, nitido = 1, presenca = 3, sorte = 1, nota } = o, F = fones(sons); if (F[F.length - 1]?.s !== '_') F.push({ s: '_', p: '.', forte: 0 }); F.unshift({ s: '_', p: 'i', forte: 0 });
  const { r, custo } = escolhe(M, F, { jeito }), T = [], tq = []; let t = 0;
  F.forEach((p, i) => { let d; if (p.s === '_') d = { i: 10, '.': 62, '!': 62, '?': 62 }[p.p] || 34; else { const m = M.dura[p.s + (p.forte ? 1 : 0) + (F[i + 1]?.s === '_' ? 1 : 0)], md = m && m[1] > 3 ? m[0] : (M.dura[p.s] || [15])[0], u = (r[2 * i].dur + r[2 * i + 1].dur) / 2; d = Math.max(md * .6, Math.min(md * 1.6, md * .5 + u * .5)); d = Math.max(5, d); } d = Math.round(d / ritmo); tq.push([t, t + d]); T.push(d); t += d; });
  const X = new Float32Array(t * C), or = new Float32Array(t), ju = []; let p = 0;
  F.forEach((f, i) => { for (const l of [0, 1]) { const u = r[2 * i + l], d = l ? T[i] - (T[i] >> 1) : T[i] >> 1, n = u.b - u.a; for (let k = 0; k < d; k++) { const x = u.a + (d > 1 ? k * (n - 1) / (d - 1) : 0), a = Math.floor(x), m = x - a, _ = (or[p + k] = x), b = Math.min(u.b - 1, a + 1); for (let j = 0; j < C; j++) X[(p + k) * C + j] = j ? M.q[a * C + j] * (1 - m) + M.q[b * C + j] * m : (M.q[(m < .5 ? a : b) * C] ? 1 : 0); if (f.s === '_') X[(p + k) * C + 2] = -127; } const w = r[2 * i + l - 1]; if (p && !(w && w.n + 1 === u.n && w.fi === u.fi)) ju.push(p); p += d; } });
  F.forEach((f, i) => { if (f.s === '_' ) return; const v = vogal(f.s); for (let k = tq[i][0]; k < tq[i][1]; k++) { if (!v && cons) X[k * C + 2] = Math.min(127, X[k * C + 2] + cons / 8.686 / 5 * 127); if (nitido !== 1) for (let j = 1; j < 12; j++) X[k * C + 3 + j] = Math.max(-127, Math.min(127, X[k * C + 3 + j] * nitido)); } });
  for (const x of ju) { const L = 7; for (let j = 1; j < C; j++) { const d = X[x * C + j] - X[(x - 1) * C + j]; for (let k = 0; k < L; k++) { const g = .5 * (1 - (k + .5) / L); if (x + k < t) X[(x + k) * C + j] -= d * g; if (x - 1 - k >= 0) X[(x - 1 - k) * C + j] += d * g; } } }   // a boca desliza de uma forma para a outra
  if (o.real ?? M.som) return { ...toca(M, F, X, or, ju, t, tq, melodia(M, F, t, tq, { jeito, tom, vida, sorte }), o), F: F.map((f, i) => ({ s: f.s, a: tq[i][0], b: tq[i][1] })), X, custo, emendas: ju.length };
  const f0 = melodia(M, F, t, tq, { jeito, tom, vida, sorte }), g = new Garganta(5), y = new Float32Array(t * H), k = new Float64Array(N), ab = new Float32Array(t);
  let gv = 0, gs = 0; for (let i = 0; i < t - 1; i++) { const A = i * C, B = A + C, voz = X[A], c0 = X[A + 1] / 127, G0 = X[A + 2] <= -126 ? 0 : Math.exp(X[A + 2] / 127 * 5 - 5), hz = nota ? nota(i / 200, f0[i]) : f0[i], c = Math.min(1, Math.max(0, c0)), mv = voz ? G0 * Math.sqrt(c) : 0, ms = voz ? G0 * (Math.sqrt(1 - c)  * 1.2 + ar) : G0;
    for (let s = 0; s < H; s++) { const m = s / H; for (let j = 0; j < N; j++) k[j] = Math.tanh((X[A + 3 + j] * (1 - m) + X[B + 3 + j] * m) / 127 * LM); gv += (mv - gv) * .012; gs += (ms - gs) * .03; y[i * H + s] = g.passo(k, hz, gv > 1e-5 && (voz || gv > .002) ? gv : 0, gs, abre, incl); if (g.ab > ab[i]) ab[i] = g.ab; } }
  if (presenca) { const w = 2 * Math.PI * 2900 / SR, A = 10 ** (presenca / 40), al = Math.sin(w) / 1.6, c = -2 * Math.cos(w), a0 = 1 + al / A, b0 = (1 + al * A) / a0, b2 = (1 - al * A) / a0, b1 = c / a0, a2 = (1 - al / A) / a0; let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < y.length; i++) { const x = y[i], z = b0 * x + b1 * x1 + b2 * x2 - b1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = z; y[i] = z; } }   // a faixa que o ouvido usa pra separar as letras
  let mx = 1e-6; for (const v of y) mx = Math.max(mx, Math.abs(v)); for (let i = 0; i < y.length; i++) y[i] = Math.tanh(y[i] / mx * 1.6) / Math.tanh(1.6) * .9;
  return { y, f0, ab, X, F: F.map((f, i) => ({ s: f.s, a: tq[i][0], b: tq[i][1] })), custo, emendas: ju.length };
}

/** toca batidas de verdade das cordas, uma por uma, na nota e no tempo pedidos (como tecla de piano gravado) */
function toca(M, F, X, or, ju, t, tq, mel, { segue = .3, desce = -3 }) {
  const { q, som, bat } = M, y = new Float32Array(t * H), f0 = new Float32Array(t), ab = new Float32Array(t), S = 4096, z = new Float32Array(t);
  const nota = i => q[Math.min(M.nf - 1, i) * C], hz = v => 440 * 2 ** ((v + 126 - 276) / 48);
  for (let i = 0; i < t; i++) { let v = 0; for (let d = 0; d < 6 && !v; d++) v = nota(Math.max(0, Math.round(or[i]) - d)) || nota(Math.round(or[i]) + d); z[i] = v ? Math.log2(hz(v)) : 0; }
  let ant = Math.log2(mel[0]); for (let i = 0; i < t; i++) ant = z[i] = z[i] || ant; const li = z.slice(); for (let i = 0; i < t; i++) { let s = 0, w = 0; for (let d = -9; d <= 9; d++) if (z[i + d]) { const g = 10 - Math.abs(d); s += z[i + d] * g; w += g; } li[i] = s / w; }
  for (let i = 0; i < t; i++) f0[i] = 2 ** (li[i] * (1 - segue) + Math.log2(mel[i]) * segue + desce / 12);
  const acha = p => { let a = 0, b = bat.length - 1; while (a < b) { const m = (a + b) >> 1; if (bat[m] < p) a = m + 1; else b = m; } return a && p - bat[a - 1] < bat[a] - p ? a - 1 : a; };
  // perto de cada emenda, os dois lados tocam juntos e um vai virando o outro
  const J = 4, ou = new Float32Array(t).fill(-1), me = new Float32Array(t); for (const x of ju) for (let k = 1; k <= J; k++) { const w = .5 * (1 - (k - .5) / J); if (x + k - 1 < t) { ou[x + k - 1] = or[x - 1] + k; me[x + k - 1] = w; } if (x - k >= 0) { ou[x - k] = or[x] - k; me[x - k] = w; } }
  const pe = new Float32Array(t * H), alvoG = i => X[i * C + 2], G = p => q[Math.max(0, Math.min(M.nf - 1, Math.round(p))) * C + 2];
  const batida = (m, o, i, src, peso, T) => { const c = bat[m], a = bat[m - 1], d = bat[m + 1], e = c - a < 420 ? c - a : d - c < 420 ? d - c : T | 0, g = d - c < 420 ? d - c : e, v = Math.min(3, 10 ** ((alvoG(i) - G(src)) / 127 * 5 / 2.3026)); for (let k = -e; k <= g; k++) { const w = (.5 + .5 * Math.cos(Math.PI * k / (k < 0 ? e : g))) * peso, x = o + k; if (x >= 0 && x < y.length) { y[x] += (som[c + k] || 0) / 32000 * w * v; pe[x] += w; } } return g; };
  let u = 0, ult = -1;
  while (u < t * H - 1) {
    const i = Math.min(t - 1, Math.floor(u / H)), p = (or[i] + (u / H - i)) * H, voz = X[i * C] > .5, quieto = alvoG(i) <= -126; let m = voz ? acha(p) : -1;
    if (voz && Math.abs(bat[m] - p) < 400) {
      if (m === ult && Math.abs(bat[m + 1] - p) < 330) m++; const T0 = SR / f0[i], o = Math.round(u); let w2 = 0;
      if (me[i] && ou[i] >= 0) { const p2 = ou[i] * H, m2 = acha(p2); if (Math.abs(bat[m2] - p2) < 300) { w2 = me[i]; batida(m2, o, i, ou[i], w2, T0); } }
      const g = batida(m, o, i, or[i], 1 - w2, T0), nat = SR / 2 ** li[i], q1 = Math.max(.93, Math.min(1.07, g / nat)); ult = m; ab[i] = 1; u += T0 * q1;      // guarda a irregularidade da batida de verdade
    } else { const L = 88; if (!quieto) { const c = Math.round(p), o = Math.round(u); for (let k = -L; k <= L; k++) { const w = .5 + .5 * Math.cos(Math.PI * k / L), x = o + k; if (x >= 0 && x < y.length) { y[x] += (som[c + k] || 0) / 32000 * w; pe[x] += w; } } } u += L; ult = -1; }
  }
  for (let i = 0; i < y.length; i++) if (pe[i] > 1) y[i] /= pe[i];
  let mx = 1e-6; for (const v of y) mx = Math.max(mx, Math.abs(v)); for (let i = 0; i < y.length; i++) y[i] = y[i] / mx * .9;
  return { y, f0, ab };
}
