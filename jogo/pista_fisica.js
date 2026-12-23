// FÍSICA E REGRAS do Autódromo HRYZ (sem Three.js: testada em jogo/testes/pistas.test.mjs).
// O carro anda "colado" na fita da pista: tot = metros andados desde a largada, d = posição lateral (+ esquerda), a = ângulo em relação à pista.
// Fora do looping e do parafuso ele também voa de verdade (rampas e lombadas) pela altura do mundo y.
import { indice } from './pistas.js';

export const VMAX = 74, G = 36, MEIO = 1.05;
const lim = (v, a, b) => Math.max(a, Math.min(b, v));

/** curvatura, inclinação e altura do chão em (s, d) */
export function chao(pt, s, d = 0) {
  const [i, j, q] = indice(pt, s), m = (k, e) => pt[k][i][e] + (pt[k][j][e] - pt[k][i][e]) * q;
  return { k: pt.curv[i] + (pt.curv[j] - pt.curv[i]) * q, ty: m('T', 1), uy: m('U', 1), y: m('P', 1) + m('L', 1) * d, cola: pt.cola[i], vazio: pt.vazio[i] && pt.vazio[j], i };
}

export function novoCarro(tot, d, extra = {}) {
  return { tot, d, a: 0, v: 0, y: null, vy: 0, ar: false, tAr: 0, turbo: 0.35, pad: 0, dirS: 0, drift: 0, fora: 0, seguro: tot, fator: 1, tFim: null, batida: 0, girando: 0, usandoTurbo: false, voltaMelhor: null, tVolta: 0, ...extra };
}
/** giro máximo (rad/s) naquela velocidade */
export const giroMax = v => 1.62 / (1 + v / 62);

/** um passo de física. e = { gas, freio, dir (-1 esquerda … +1 direita), drift, turbo }; ajuda 0..1 = quanto a pista "leva" o carro na curva */
export function passoCarro(pt, c, e, dt, ajuda, ev = () => {}) {
  c.batida = Math.max(0, c.batida - dt); c.girando = Math.max(0, c.girando - dt);
  if (c.fora > 0) { c.fora -= dt; if (c.fora <= 0) { c.tot = c.seguro; c.d = 0; c.a = 0; c.v = 46; c.y = null; c.vy = 0; c.ar = false; c.fora = 0; ev('voltou', c); } return; }
  const g0 = chao(pt, c.tot, c.d); if (c.y == null) c.y = g0.y;
  // ---- motor
  c.usandoTurbo = !!(e.turbo && c.turbo > 0 && e.gas); if (c.usandoTurbo) c.turbo = Math.max(0, c.turbo - dt * 0.30);
  c.pad = Math.max(0, c.pad - dt);
  const teto = (c.pad > 0 ? 97 : c.usandoTurbo ? 93 : VMAX) * c.fator, forte = c.pad > 0 || c.usandoTurbo;
  if (!c.ar) {
    if (e.freio) c.v -= 44 * dt; else if (e.gas && c.v < teto) c.v += (forte ? 58 : 27) * (1 - (Math.max(0, c.v) / teto) ** 2.4 * 0.93) * dt; else c.v -= (c.v > teto ? 13 : 8) * dt;
    c.v -= 12 * g0.ty * dt;
  } else c.v -= 1.5 * dt;
  c.v = Math.max(e.freio ? 0 : Math.min(c.v, 6), c.v);
  // ---- volante: a pista inclinada ajuda, o drift gira mais e enche o turbo
  c.dirS += lim(-lim(e.dir, -1, 1) - c.dirS, -dt * 7, dt * 7);
  const der = e.drift && Math.abs(c.dirS) > 0.25 && c.v > 24 && !c.ar;
  if (der) { c.drift += dt; c.turbo = Math.min(1, c.turbo + dt * 0.24); c.v -= 4.5 * dt; } else { if (c.drift > 0.75) { c.pad = Math.max(c.pad, Math.min(0.9, c.drift * 0.4)); ev('miniturbo', c); } c.drift = 0; }
  const leva = Math.min(0.96, ajuda + 0.5 * Math.min(1, Math.abs(1 - Math.abs(g0.uy)) * 5)), w = giroMax(c.v) * (der ? 1.45 : 1) * (c.ar ? 0.35 : 1);
  if (g0.cola) { c.a += (-c.a * 3 + c.dirS * 0.5) * dt; } else c.a += (c.dirS * w - g0.k * c.v * (c.ar ? 0 : 1 - leva) - c.a * (Math.abs(c.dirS) > 0.1 ? 0.9 : 3.2)) * dt;
  c.a = lim(c.a, -0.55, 0.55);
  // ---- anda
  const avanco = c.v * Math.cos(c.a) * dt / Math.max(0.4, 1 - g0.k * c.d), antes = c.tot;
  c.tot += avanco; c.d += c.v * Math.sin(c.a) * dt;
  const lado = pt.W / 2 - MEIO;
  if (Math.abs(c.d) > lado) { const sg = Math.sign(c.d), for_ = Math.max(0, c.a * sg); c.d = sg * lado; if (for_ > 0.02) { c.v *= 1 - Math.min(0.32, for_ * 0.55); if (c.batida <= 0) { ev('muro', c, for_ * c.v); c.batida = 0.35; } c.a = -sg * for_ * 0.25; } c.v -= 7 * dt; }
  // ---- altura
  const g1 = chao(pt, c.tot, c.d);
  if (!c.ar) {
    if (g1.cola || g0.cola || g1.uy < 0.55) { if (g1.cola && g1.uy < 0.2 && c.v < 15) return cair(pt, c, ev); c.y = g1.y; c.vy = 0; }
    else { const yb = c.y + c.vy * dt - 0.5 * G * dt * dt; if (g1.vazio || yb > g1.y + 0.05) { c.ar = true; c.tAr = 0; c.y = Math.max(yb, g1.vazio ? yb : g1.y); c.vy -= G * dt; ev('voou', c); } else { c.vy = lim((g1.y - c.y) / dt, -40, 40); c.y = g1.y; } }
  } else {
    c.tAr += dt; c.y += c.vy * dt - 0.5 * G * dt * dt; c.vy -= G * dt;
    if (!g1.vazio && c.y <= g1.y) { if (g1.y - c.y > 2.2) return cair(pt, c, ev); const pouso = (g1.y - chao(pt, antes, c.d).y) / dt - c.vy; c.y = g1.y; c.ar = false; c.vy = 0; if (c.tAr > 0.35) { c.turbo = Math.min(1, c.turbo + Math.min(0.3, c.tAr * 0.16)); ev('pousou', c, pouso, c.tAr); } }
    else if (g1.vazio && c.y < g1.y - 14) return cair(pt, c, ev);
  }
}
function cair(pt, c, ev) {
  // volta para antes da peça em que caiu
  const s = ((c.tot % pt.total) + pt.total) % pt.total, pc = pt.pecas.find(p => (p.tipo === 'salto' || p.tipo === 'loop' || p.tipo === 'rolo') && s >= p.s0 - 5 && s <= p.s1 + 8);
  c.seguro = pc ? c.tot - s + pc.s0 - 60 : c.tot - 20; c.fora = 1.2; c.v = 0; ev('caiu', c);
}

/** motorista automático: devolve os comandos do carro */
export function piloto(pt, c, outros, ajuda, t) {
  const g = chao(pt, c.tot, c.d); let k = 0, freia = false;
  for (let m = 6; m < 14 + c.v * 0.95; m += 8) {
    const f = chao(pt, c.tot + m); if (f.cola) continue; if (m < 40) k += f.k * 0.25;
    const leva = Math.min(0.96, ajuda + 0.5 * Math.min(1, Math.abs(1 - Math.abs(f.uy)) * 5)); if (Math.abs(f.k) * c.v * (1 - leva) > giroMax(c.v) * 0.92) freia = true;
  }
  let alvo = lim(k * 260, -3.6, 3.6) + Math.sin(t * 0.25 + c.id * 2.1) * 1.6 + (c.id - 2) * 1.1;
  for (const o of outros) { const ds = o.tot - c.tot; if (o !== c && ds > 0 && ds < 17 && Math.abs(o.d - c.d) < 2.6) alvo = o.d + (o.d > 0 ? -3.4 : 3.4); }
  alvo = lim(alvo, -pt.W / 2 + 1.8, pt.W / 2 - 1.8);
  const quer = lim((alvo - c.d) * 0.05, -0.2, 0.2), leva = Math.min(0.96, ajuda + 0.5 * Math.min(1, Math.abs(1 - Math.abs(g.uy)) * 5));
  const dir = -lim((quer - c.a) * 5 + g.k * c.v * (1 - leva) / giroMax(c.v), -1, 1);
  return { gas: !freia, freio: freia && c.v > 40, dir, drift: false, turbo: c.turbo > 0.55 && Math.abs(g.k) < 0.004 && !g.cola };
}

/** uma corrida: carros, voltas, turbos no chão, raios, obstáculos e batidas entre carros */
export class Prova {
  constructor(pt, { ajuda = 0.6, ev = () => {} } = {}) {
    this.pt = pt; this.def = pt.def; this.ajuda = ajuda; this.ev = ev; this.t = 0; this.tempo = 0; this.largou = false; this.fim = false;
    this.carros = [0, 1, 2, 3].map(k => novoCarro(-10 - (3 - k) * 10, k % 2 ? 3 : -3, { id: k }));
    this.eu = this.carros[0]; for (let k = 1; k < 4; k++) this.carros[k].fator = this.def.rivais[k - 1];
    this.turbos = (this.def.turbos || []).map(([s, d]) => ({ s, d }));
    this.raios = []; for (let s = 45, n = 0; s < pt.total - 30; s += 82, n++) { const f = chao(pt, s); if (f.vazio) continue; const c = Math.round(Math.sin(n * 1.7) * 4.6); for (let q = 0; q < 3; q++) if (!chao(pt, s + q * 9).vazio) this.raios.push({ s: s + q * 9, d: c, some: 0 }); }
    this.obst = [...(this.def.bolas || []).map(([s, f]) => ({ tipo: 'bola', s, f, d: 0 })), ...(this.def.blocos || []).map(([s, f]) => ({ tipo: 'bloco', s, f, d: 0 }))];
    this._classifica();
  }
  _classifica() { const o = [...this.carros].sort((a, b) => (a.tFim ?? 1e9) - (b.tFim ?? 1e9) || b.tot - a.tot); o.forEach((c, i) => { c.pos = i + 1; }); this.ordem = o; }
  s(c) { return ((c.tot % this.pt.total) + this.pt.total) % this.pt.total; }
  volta(c) { return lim(Math.floor(c.tot / this.pt.total) + 1, 1, this.def.voltas); }
  passo(dt, e) {
    this.t += dt; const { pt } = this;
    for (const o of this.obst) o.d = Math.sin(this.t * (o.tipo === 'bola' ? 1.7 : 1.25) + o.f) * (o.tipo === 'bola' ? 6.4 : 5);
    if (!this.largou) { for (const c of this.carros) if (c.y == null) c.y = chao(pt, c.tot, c.d).y; return; }
    if (!this.fim) this.tempo += dt;
    const alvoTot = this.def.voltas * pt.total;
    for (const c of this.carros) {
      const antes = c.tot; let cmd = c === this.eu && c.tFim == null && !this.auto ? e : piloto(pt, c, this.carros, 0.72, this.t);
      if (c !== this.eu) {                                    // elástico leve: ninguém dispara nem some
        const dif = c.tot - this.eu.tot; c.fator = this.def.rivais[c.id - 1] * (1 + lim(-dif / 900, -0.055, 0.045)); cmd = { ...cmd, turbo: cmd.turbo && dif < 60 };
      }
      if (c.tFim != null) cmd = { ...cmd, turbo: false, gas: c.v < 50 };
      passoCarro(pt, c, cmd, dt, c === this.eu ? this.ajuda : 0.72, this.ev); if (c.fora > 0) continue;
      const s = this.s(c), s0 = this.s({ tot: antes }), passou = x => s0 <= s ? s0 < x && s >= x : (s0 < x || s >= x);
      if (!c.ar) for (const b of this.turbos) if (passou(b.s) && Math.abs(c.d - b.d) < 3) { c.pad = 1.15; c.v = Math.max(c.v, Math.min(88, c.v + 14)); this.ev('turbo', c); }
      for (const r of this.raios) if (r.some <= 0 && passou(r.s) && Math.abs(c.d - r.d) < 1.9) { r.some = 7; c.turbo = Math.min(1, c.turbo + 0.075); this.ev('raio', c, r); }
      for (const o of this.obst) if (passou(o.s) && Math.abs(c.d - o.d) < 2.7 && c.y - chao(pt, c.tot, c.d).y < 2.6) { c.v *= 0.34; c.girando = 0.9; c.a = Math.sign(c.d - o.d || 1) * 0.3; this.ev('obstaculo', c, o); }
      c.tVolta += dt; const va = Math.floor(antes / pt.total), vb = Math.floor(c.tot / pt.total);
      if (vb > va) { if (va >= 0) { if (c.voltaMelhor == null || c.tVolta < c.voltaMelhor) c.voltaMelhor = c.tVolta; this.ev('volta', c, vb + 1, c.tVolta); } c.tVolta = 0; }
      if (c.tFim == null && c.tot >= alvoTot) { c.tFim = this.tempo - (c.tot - alvoTot) / Math.max(1, c.v); this._classifica(); this.ev('chegou', c); if (c === this.eu) this.fim = true; }
    }
    for (const r of this.raios) if (r.some > 0) r.some -= dt;
    // batidas entre carros
    for (let i = 0; i < 4; i++) for (let j = i + 1; j < 4; j++) {
      const a = this.carros[i], b = this.carros[j]; if (a.fora > 0 || b.fora > 0) continue;
      const ds = b.tot - a.tot, dd = b.d - a.d; if (Math.abs(ds) > 4.7 || Math.abs(dd) > 2.02 || Math.abs((a.y ?? 0) - (b.y ?? 0)) > 1.4) continue;
      const L = pt.W / 2 - MEIO, px = 2.02 - Math.abs(dd), sg = Math.sign(dd) || 1;
      if (px < 1.1 || Math.abs(ds) < 2.5) { a.d = lim(a.d - sg * px / 2, -L, L); b.d = lim(b.d + sg * px / 2, -L, L); a.a -= sg * 0.03; b.a += sg * 0.03; }
      else { const tr = ds > 0 ? a : b, fr = ds > 0 ? b : a, dv = tr.v - fr.v; if (dv > 0) { tr.v -= dv * 0.75; fr.v += dv * 0.45; } const e2 = 4.7 - Math.abs(ds); tr.tot -= e2 * 0.6; fr.tot += e2 * 0.4; }
      if ((a === this.eu || b === this.eu) && this.eu.batida <= 0) { this.eu.batida = 0.4; this.ev('toque', this.eu, a === this.eu ? b : a); }
    }
    this._classifica();
  }
}
