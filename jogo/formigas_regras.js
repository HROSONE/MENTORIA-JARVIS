// VIDA DE FORMIGA, regras: mundo sólido por distância, andar em qualquer superfície, trilha de cheiro. Sem three.js (testado no Node).
// 1 unidade = 1 cm, cima = +y. "Sólido" é uma função que diz a que distância um ponto está da superfície (negativo = dentro).
// Com isso a formiga só precisa ser puxada de volta para a distância zero depois de cada passo: parede, tronco, teto e quina saem de graça.
export const lim = (v, a, b) => v < a ? a : v > b ? b : v, mix = (a, b, k) => a + (b - a) * k, suave = (a, b, x) => { const k = lim((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); };
export const V = {
  soma: (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], esc: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cruz: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  tam: a => Math.hypot(a[0], a[1], a[2]), dist: (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), mix: (a, b, k) => [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)],
  un: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  /** tira de v a parte que sai da superfície de normal n */
  plano: (v, n) => { const d = v[0] * n[0] + v[1] * n[1] + v[2] * n[2]; return [v[0] - n[0] * d, v[1] - n[1] * d, v[2] - n[2] * d]; },
  /** gira v pela menor rotação que leva a até b (unitários) */
  leva: (v, a, b) => {
    const c = V.dot(a, b); if (c > .99999) return v.slice(); if (c < -.9995) { const e = V.un(V.cruz(a, Math.abs(a[0]) < .8 ? [1, 0, 0] : [0, 0, 1])); return V.soma(V.esc(e, 2 * V.dot(e, v)), v, -1); }
    const k = V.cruz(a, b), q = V.cruz(k, v), r = V.cruz(k, q), s = 1 / (1 + c); return [v[0] + q[0] + r[0] * s, v[1] + q[1] + r[1] * s, v[2] + q[2] + r[2] * s];
  },
};
export function sorte(s) { let a = s >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export const azar = (i, j, k = 0) => { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(k, 1274126177) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };

// ------------------------------------------------------------------------------------------------ formas
export const FORMA = {
  /** caixa de cantos arredondados, girada `ang` em volta de y */
  caixa: ({ c, h, r = .4, ang = 0 }) => { const s = Math.sin(ang), k = Math.cos(ang), a = h[0] - r, b = h[1] - r, d = h[2] - r; return (x, y, z) => { x -= c[0]; y -= c[1]; z -= c[2]; const u = k * x - s * z, w = s * x + k * z, qx = Math.abs(u) - a, qy = Math.abs(y) - b, qz = Math.abs(w) - d; return Math.hypot(qx > 0 ? qx : 0, qy > 0 ? qy : 0, qz > 0 ? qz : 0) + Math.min(Math.max(qx, qy, qz), 0) - r; }; },
  /** cápsula com uma ponta mais fina que a outra */
  capsula: ({ a, b, ra, rb = ra }) => { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l2 = u[0] * u[0] + u[1] * u[1] + u[2] * u[2]; return (x, y, z) => { x -= a[0]; y -= a[1]; z -= a[2]; const t = lim((x * u[0] + y * u[1] + z * u[2]) / l2, 0, 1); return Math.hypot(x - u[0] * t, y - u[1] * t, z - u[2] * t) - ra - (rb - ra) * t; }; },
  /** cilindro em pé */
  cilindro: ({ c, y0, y1, ra, r = .3 }) => { const cy = (y0 + y1) / 2, hy = (y1 - y0) / 2 - r, R = ra - r; return (x, y, z) => { const p = Math.hypot(x - c[0], z - c[1]) - R, q = Math.abs(y - cy) - hy; return Math.hypot(p > 0 ? p : 0, q > 0 ? q : 0) + Math.min(Math.max(p, q), 0) - r; }; },
  /** cano grosso: oco por dentro e aberto nas pontas */
  tubo: ({ a, b, rm, e, r = .8 }) => { const L = V.dist(a, b), u = V.un(V.sub(b, a)); return (x, y, z) => { x -= a[0]; y -= a[1]; z -= a[2]; const t = x * u[0] + y * u[1] + z * u[2], q = Math.abs(Math.hypot(x - u[0] * t, y - u[1] * t, z - u[2] * t) - rm) - e + r, w = Math.abs(t - L / 2) - L / 2 + r; return Math.hypot(q > 0 ? q : 0, w > 0 ? w : 0) + Math.min(Math.max(q, w), 0) - r; }; },
  bola: ({ c, ra }) => (x, y, z) => Math.hypot(x - c[0], y - c[1], z - c[2]) - ra,
  ovo: ({ c, h }) => (x, y, z) => { x -= c[0]; y -= c[1]; z -= c[2]; const p = Math.hypot(x / h[0], y / h[1], z / h[2]), q = Math.hypot(x / h[0] ** 2, y / h[1] ** 2, z / h[2] ** 2); return q < 1e-6 ? -Math.min(...h) : p * (p - 1) / q; },
};
const caixaDe = s => {
  if (s.t === 'caixa') { const R = Math.hypot(s.h[0], s.h[2]), q = s.ang ? [R, s.h[1], R] : s.h; return [V.sub(s.c, q), V.soma(s.c, q)]; }
  if (s.t === 'capsula') { const r = Math.max(s.ra, s.rb ?? s.ra); return [s.a.map((v, i) => Math.min(v, s.b[i]) - r), s.a.map((v, i) => Math.max(v, s.b[i]) + r)]; }
  if (s.t === 'tubo') { const r = s.rm + s.e; return [s.a.map((v, i) => Math.min(v, s.b[i]) - r), s.a.map((v, i) => Math.max(v, s.b[i]) + r)]; }
  if (s.t === 'cilindro') return [[s.c[0] - s.ra, s.y0, s.c[1] - s.ra], [s.c[0] + s.ra, s.y1, s.c[1] + s.ra]];
  if (s.t === 'bola') return [s.c.map(v => v - s.ra), s.c.map(v => v + s.ra)]; return [V.sub(s.c, s.h), V.soma(s.c, s.h)];
};
const CEL = 32, MARGEM = 6;
export class Solidos {
  constructor(altura) { this.altura = altura; this.L = []; this.grade = new Map(); this.cavas = []; this.cx = null; this.quem = null; }
  /** s = { t: 'caixa'|'capsula'|..., ...medidas, mat, tag } */
  poe(s) {
    s.f = FORMA[s.t](s); s.lim = caixaDe(s); s.on = s.on !== false; this.L.push(s); const [a, b] = s.lim;
    for (let i = Math.floor((a[0] - MARGEM) / CEL); i <= Math.floor((b[0] + MARGEM) / CEL); i++) for (let k = Math.floor((a[2] - MARGEM) / CEL); k <= Math.floor((b[2] + MARGEM) / CEL); k++) { const c = i * 4096 + k; let q = this.grade.get(c); if (!q) this.grade.set(c, q = []); q.push(s); }
    return s;
  }
  tira(s) { if (!s) return; this.L = this.L.filter(q => q !== s); for (const [k, q] of this.grade) if (q.includes(s)) this.grade.set(k, q.filter(e => e !== s)); }
  /** câmaras e túneis: L de formas que são VAZIAS dentro do chão; k = quanto as emendas derretem */
  cava(L, k = 2) { this.cavas = L.map(s => ({ ...s, f: FORMA[s.t](s) })); this.kc = k; if (!L.length) { this.cx = null; return; } const B = L.map(caixaDe); this.cx = [0, 1, 2].map(i => [Math.min(...B.map(b => b[0][i])) - 4, Math.max(...B.map(b => b[1][i])) + 4]); }
  vazio(x, y, z) { let d = 1e9; const k = this.kc; for (const s of this.cavas) { const e = s.f(x, y, z); if (e - d > k) continue; if (d - e > k) { d = e; continue; } const h = .5 + .5 * (d - e) / k; d = d + (e - d) * h - k * h * (1 - h); } return d; }
  noVazio(x, y, z) { const c = this.cx; return !!c && x > c[0][0] && x < c[0][1] && y > c[1][0] && y < c[1][1] && z > c[2][0] && z < c[2][1]; }
  chao(x, y, z) { let d = y - this.altura(x, z); if (d < 12 && this.noVazio(x, y, z)) { const v = -this.vazio(x, y, z); if (v > d) d = v; } return d; }
  /** distância até a coisa mais perto; semFino = ignora capim (para a câmera) */
  d(x, y, z, semFino = false) {
    let d = this.chao(x, y, z), quem = null; const q = this.grade.get(Math.floor(x / CEL) * 4096 + Math.floor(z / CEL));
    if (q) for (const s of q) { if (!s.on || semFino && s.fino) continue; const [a, b] = s.lim; if (y < a[1] - MARGEM || y > b[1] + MARGEM || x < a[0] - MARGEM || x > b[0] + MARGEM || z < a[2] - MARGEM || z > b[2] + MARGEM) continue; const e = s.f(x, y, z); if (e < d) { d = e; quem = s; } }
    this.quem = quem; return d;
  }
  /** para onde a superfície "olha" */
  normal(x, y, z, e = .12) { const q = [1, -1, -1, -1, -1, 1, -1, 1, -1, 1, 1, 1]; let a = 0, b = 0, c = 0; for (let i = 0; i < 12; i += 3) { const d = this.d(x + q[i] * e, y + q[i + 1] * e, z + q[i + 2] * e); a += q[i] * d; b += q[i + 1] * d; c += q[i + 2] * d; } const l = Math.hypot(a, b, c); return l < 1e-7 ? [0, 1, 0] : [a / l, b / l, c / l]; }
  /** anda de `a` na direção u até bater em algo ou completar `max`; devolve quanto andou */
  raio(a, u, max, folga = .3) { let t = 0; for (let i = 0; i < 60 && t < max; i++) { const d = this.d(a[0] + u[0] * t, a[1] + u[1] * t, a[2] + u[2] * t, true) - folga; if (d < .02) return t; t += Math.min(d, MARGEM - .5); } return Math.min(t, max); }
}

// ------------------------------------------------------------------------------------------------ quem anda
const G = 420;                                                             // queda: a formiga é tão leve que o ar segura (velocidade limite)
export class Andarilho {
  constructor(S, p, frente = [0, 0, 1]) { this.S = S; this.p = p.slice(); this.n = [0, 1, 0]; this.ns = [0, 1, 0]; this.f = frente.slice(); this.v = [0, 0, 0]; this.preso = true; this.andou = 0; this.noAr = 0; this.vmax = 115; this.quem = null; this.encosta(4); }
  /** cola na superfície mais próxima */
  encosta(alcance = 1.2) { const S = this.S, p = this.p; for (let i = 0; i < 8; i++) { const d = S.d(p[0], p[1], p[2]); if (Math.abs(d) < .01) break; if (Math.abs(d) > alcance) return false; const n = S.normal(p[0], p[1], p[2]); p[0] -= n[0] * d * .95; p[1] -= n[1] * d * .95; p[2] -= n[2] * d * .95; } this.n = S.normal(p[0], p[1], p[2]); S.d(p[0], p[1], p[2]); this.quem = S.quem; return true; }
  solta(v) { this.preso = false; this.v = v.slice(); this.noAr = 0; }
  poe(p, frente) { this.p = p.slice(); this.preso = true; this.v = [0, 0, 0]; if (frente) this.f = frente.slice(); this.encosta(6); this.ns = this.n.slice(); this.f = V.un(V.plano(this.f, this.n)); }
  /**
   * quer = velocidade desejada no plano de quem olha (cima = `cima`); vento = empurrão. Devolve 'pousou' | 'caiu' | null
   */
  passo(dt, quer, cima, vento = null) {
    const S = this.S; let ev = null;
    if (this.preso) {
      const vel = V.tam(quer), L = vel * dt;
      if (L > 1e-5) {
        const N = Math.ceil(L / .3), u = V.esc(quer, 1 / vel);
        for (let i = 0; i < N; i++) {
          const dir = V.un(V.plano(V.leva(u, cima, this.n), this.n)), a = this.p.slice(), n0 = this.n; this.p = V.soma(this.p, dir, L / N);
          if (!this.encosta(1.1)) { this.p = a; this.solta(V.esc(dir, vel * .6)); ev = 'caiu'; break; }
          const g = V.dist(a, this.p); this.andou += Math.min(g, L / N * 1.5); const d2 = V.leva(dir, n0, this.n); this.f = V.un(V.plano(V.mix(this.f, d2, Math.min(1, .9 * L / N + 9 * dt / N)), this.n)); if (!Number.isFinite(this.f[0]) || V.tam(this.f) < .5) this.f = d2;
        }
      } else if (Math.abs(S.d(this.p[0], this.p[1], this.p[2])) > .05 && !this.encosta(2)) { this.solta([0, 0, 0]); ev = 'caiu'; }     // o que estava embaixo saiu do lugar
    } else {
      this.noAr += dt; const h = V.un(quer), m = Math.min(1, V.tam(quer) / 10); this.v[1] -= G * dt; for (const i of [0, 2]) this.v[i] += h[i] * m * 90 * dt;
      if (vento) this.v = V.soma(this.v, vento, dt); const ar = 1 - Math.exp(-G / this.vmax * dt); this.v[1] *= 1 - ar; const k = Math.exp(-1.1 * dt); this.v[0] *= k; this.v[2] *= k;
      const N = Math.max(1, Math.ceil(V.tam(this.v) * dt / .5)); for (let i = 0; i < N; i++) { this.p = V.soma(this.p, this.v, dt / N); if (S.d(this.p[0], this.p[1], this.p[2]) < .08 && (this.noAr > .08 || V.dot(this.v, S.normal(...this.p)) < 0)) { this.encosta(3); this.preso = true; this.queda = -this.v[1]; this.v = [0, 0, 0]; ev = 'pousou'; break; } }
      if (Math.hypot(this.v[0], this.v[2]) > 6) this.f = V.un(V.mix(this.f, V.un([this.v[0], 0, this.v[2]]), Math.min(1, 3 * dt))); if (!this.preso) this.n = V.un(V.mix(this.n, [0, 1, 0], Math.min(1, 5 * dt)));
    }
    const k = 1 - Math.exp(-13 * dt); this.ns = V.un(V.mix(this.ns, this.n, k)); return ev;
  }
}

// ------------------------------------------------------------------------------------------------ caminhos
/** rastro de pontos na superfície: a trilha de cheiro e também o caminho que as seguidoras repetem */
export class Caminho {
  constructor(passo = 1.1, max = 900) { this.passo = passo; this.max = max; this.L = []; this.versao = 0; this.corte = 0; }
  limpa() { this.L = []; this.corte = 0; this.versao++; }
  /** quanto já se andou neste rastro, contando o pedaço que já foi esquecido */
  get fim() { return (this.L.length - 1 + this.corte) * this.passo; }
  get tam() { return (this.L.length - 1) * this.passo; }
  /** acrescenta se já andou o bastante; quem cai longe demais recomeça o rastro (devolve false) */
  poe(p, n, salto = 9) {
    const u = this.L[this.L.length - 1]; if (!u) { this.L.push({ p: p.slice(), n: n.slice() }); this.versao++; return true; } const d = V.dist(u.p, p); if (d > salto) return false;
    const q = Math.floor(d / this.passo); for (let i = 1; i <= q; i++) { const k = i * this.passo / d; this.L.push({ p: V.mix(u.p, p, k), n: V.un(V.mix(u.n, n, k)) }); } if (q) this.versao++; while (this.L.length > this.max) { this.L.shift(); this.corte++; } return true;
  }
  /** apara voltas: se a trilha passa perto de si mesma, corta o laço */
  apara(r = 2.2) { const L = this.L, R = []; for (let i = 0; i < L.length; i++) { let j = i; for (let k = L.length - 1; k > i + 6; k--) if (V.dist(L[k].p, L[i].p) < r) { j = k; break; } R.push(L[i]); i = j; } this.L = R; this.versao++; }
  em(s) { const L = this.L, x = lim(s / this.passo - this.corte, 0, L.length - 1), i = Math.min(Math.floor(x), L.length - 2), k = x - i; if (L.length < 2) return L[0] && { p: L[0].p, n: L[0].n, f: [0, 0, 1] }; const a = L[i], b = L[i + 1]; return { p: V.mix(a.p, b.p, k), n: V.un(V.mix(a.n, b.n, k)), f: V.un(V.sub(b.p, a.p)) }; }
  perto(p) { let m = 1e9, i0 = 0; this.L.forEach((q, i) => { const d = V.dist(q.p, p); if (d < m) { m = d; i0 = i; } }); return { d: m, s: i0 * this.passo }; }
}

/** malha de qualquer sólido por "redes de superfície": pontos no meio das células que a superfície corta */
export function malhar(f, a, n, r) {
  const [nx, ny, nz] = n, D = new Float32Array((nx + 1) * (ny + 1) * (nz + 1)), id = (i, j, k) => i + (nx + 1) * (j + (ny + 1) * k), P = [], I = [], onde = new Int32Array(D.length).fill(-1);
  for (let k = 0; k <= nz; k++) for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) D[id(i, j, k)] = f(a[0] + i * r, a[1] + j * r, a[2] + k * r);
  const AR = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], C = [0, 1, 2, 3, 4, 5, 6, 7].map(c => [c & 1, c >> 1 & 1, c >> 2 & 1]);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    let neg = 0; const v = C.map(c => { const d = D[id(i + c[0], j + c[1], k + c[2])]; if (d < 0) neg++; return d; }); if (!neg || neg === 8) continue; let x = 0, y = 0, z = 0, q = 0;
    for (const [e, g] of AR) if (v[e] < 0 !== v[g] < 0) { const t = v[e] / (v[e] - v[g]); x += mix(C[e][0], C[g][0], t); y += mix(C[e][1], C[g][1], t); z += mix(C[e][2], C[g][2], t); q++; }
    onde[id(i, j, k)] = P.length / 3; P.push(a[0] + (i + x / q) * r, a[1] + (j + y / q) * r, a[2] + (k + z / q) * r);
  }
  const quad = (p, q, s, t, vira) => { if (p < 0 || q < 0 || s < 0 || t < 0) return; if (vira) I.push(p, s, q, p, t, s); else I.push(p, q, s, p, s, t); };
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const d = D[id(i, j, k)] < 0;
    if (j && k && d !== D[id(i + 1, j, k)] < 0) quad(onde[id(i, j - 1, k - 1)], onde[id(i, j, k - 1)], onde[id(i, j, k)], onde[id(i, j - 1, k)], !d);
    if (i && k && d !== D[id(i, j + 1, k)] < 0) quad(onde[id(i - 1, j, k - 1)], onde[id(i - 1, j, k)], onde[id(i, j, k)], onde[id(i, j, k - 1)], !d);
    if (i && j && d !== D[id(i, j, k + 1)] < 0) quad(onde[id(i - 1, j - 1, k)], onde[id(i, j - 1, k)], onde[id(i, j, k)], onde[id(i - 1, j, k)], !d);
  }
  return { P: new Float32Array(P), I: new Uint32Array(I) };
}

/** caminho mais curto POR CIMA das superfícies, de a até b (A* em cubinhos que encostam em algo). Gerador: devolve o controle a cada `fatia` cubos. */
export function* buscarRota(S, a, b, { r = 2, max = 90000, fatia = 1500, peso = 1.35 } = {}) {
  const O = a.map(v => Math.round(v / r)), chave = (i, j, k) => (i - O[0] + 1024) * 4194304 + (j - O[1] + 1024) * 2048 + (k - O[2] + 1024), vale = new Map(), serve = (i, j, k) => { const c = chave(i, j, k); let v = vale.get(c); if (v === undefined) { const d = S.d(i * r, j * r, k * r); vale.set(c, v = d > -.16 * r && d < 1.12 * r); } return v; };
  const perto = p => { const q = p.map(v => Math.round(v / r)); let m = 1e9, o = null; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) for (let k = -2; k <= 2; k++) if (serve(q[0] + i, q[1] + j, q[2] + k)) { const d = i * i + j * j + k * k; if (d < m) { m = d; o = [q[0] + i, q[1] + j, q[2] + k]; } } return o; }, A = perto(a), B = perto(b); if (!A || !B) return null;
  const H = [], sobe = n => { let i = H.push(n) - 1; while (i) { const p = i - 1 >> 1; if (H[p].f <= n.f) break; H[i] = H[p]; i = p; } H[i] = n; }, tira = () => { const t = H[0], u = H.pop(); if (H.length) { let i = 0; for (;;) { let c = i * 2 + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1].f < H[c].f) c++; if (H[c].f >= u.f) break; H[i] = H[c]; i = c; } H[i] = u; } return t; };
  const est = (i, j, k) => Math.hypot(i - B[0], j - B[1], k - B[2]) * peso, G = new Map([[chave(...A), 0]]); sobe({ p: A, g: 0, f: est(...A), pai: null }); let q = 0;
  while (H.length && q < max) {
    const n = tira(), [i, j, k] = n.p; if (n.g > G.get(chave(i, j, k)) + 1e-6) continue; if (i === B[0] && j === B[1] && k === B[2]) { const L = []; for (let e = n; e; e = e.pai) L.push(e.p.map(v => v * r)); L.reverse(); const R = [a.slice()]; for (const p of L) { for (let z = 0; z < 3; z++) { const d = S.d(...p); if (Math.abs(d) < .05) break; const m = S.normal(...p); p[0] -= m[0] * d; p[1] -= m[1] * d; p[2] -= m[2] * d; } R.push(p); } R.push(b.slice()); return R.map((p, i) => { if (!i || i === R.length - 1) return p; const q = V.mix(p, V.mix(R[i - 1], R[i + 1], .5), .5); for (let z = 0; z < 2; z++) { const d = S.d(...q), m = S.normal(...q); q[0] -= m[0] * d; q[1] -= m[1] * d; q[2] -= m[2] * d; } return q; }); }
    for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) { if (!x && !y && !z || !serve(i + x, j + y, k + z)) continue; const g = n.g + Math.sqrt(x * x + y * y + z * z), c = chave(i + x, j + y, k + z), v = G.get(c); if (v !== undefined && v <= g) continue; G.set(c, g); sobe({ p: [i + x, j + y, k + z], g, f: g + est(i + x, j + y, k + z), pai: n }); }
    if (++q % fatia === 0) yield q;
  }
  return null;
}
export function rotaJa(S, a, b, o) { const g = buscarRota(S, a, b, o); for (;;) { const e = g.next(); if (e.done) return e.value; } }

/** leva um andarilho por uma rota; devolve true quando chegou */
export class Guia {
  constructor(L) { this.L = L; this.i = 0; this.parado = 0; }
  passo(a, dt, vel) {
    const L = this.L; let i = this.i; if (i >= L.length) return true; for (let k = Math.min(L.length - 1, i + 6); k > i; k--) if (V.dist(L[k], a.p) < 2.2) { i = k; break; } if (V.dist(L[i], a.p) < 1.5) i++; if (i !== this.i) { this.i = i; this.parado = 0; } else this.parado += dt; if (i >= L.length) return true; if (this.parado > 1.2) { this.parado = 0; a.poe(L[i], a.f); this.i++; return false; }
    const u = V.sub(L[i], a.p); let w = V.plano(u, a.n); const l = V.tam(u); if (V.tam(w) < .2 * l) w = V.soma(w, a.f, l * .5); a.passo(dt, V.esc(V.un(w), vel), a.n); return false;
  }
}
