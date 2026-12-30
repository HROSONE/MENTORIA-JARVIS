// MARÉ VIVA, as regras: nado, perigos, amigos e missões, sem tela (roda no Node). Quem desenha é mare.js.
import { LUGARES, HEROIS } from './mare_historia.js';
export const lim = (x, a, b) => Math.min(b, Math.max(a, x)), dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const azar = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const soma = (p, v, k) => { p[0] += v[0] * k; p[1] += v[1] * k; p[2] += v[2] * k; }, rumo = (a, b) => { const d = dist(a, b) || 1; return [(b[0] - a[0]) / d, (b[1] - a[1]) / d, (b[2] - a[2]) / d]; };
/** altura do chão: dunas suaves; no tanque é chapa lisa */
export const chao = (F, x, z) => F.h + F.onda * (Math.sin(x * .043 + 1.3) * Math.cos(z * .037) + .4 * Math.sin(x * .11 + z * .09));
export class Vida {
  constructor(i, { semente = 7, salvo = null } = {}) {
    const L = this.L = LUGARES[i]; this.i = i; this.t = 0; this.az = azar(semente + i * 97); this.H = HEROIS[L.heroi]; this.ev = []; this.parte = 0; this.fim = false; this.sustos = 0; this.itens = 0;
    this.eu = { p: [...(salvo || L.inicio)], v: [0, 0, 0], d: [0, 0, -1], folego: 1, tonto: 0, imune: 0, quieto: 0 }; this.volta = [...this.eu.p];
    this.amigos = (L.amigos || []).map((a, k) => ({ ...a, p: [...(a.em || [L.inicio[0] + 2 + k * 2, L.inicio[1] + 1, L.inicio[2] + 2])], d: [0, 0, -1], v: [0, 0, 0] }));
    this.presos = (L.presos || []).map(p => ({ p: [...p], casa: [...p], d: [0, 0, -1], v: [0, 0, 0], segue: false, salvo: false }));
    this.caca = (L.caca || []).map(c => ({ ...c, p: [...c.em], casa: [...c.em], d: [1, 0, 0], v: 0, modo: 'ronda', f: this.az() * 6 }));
    this.helices = (L.helices || []).map((h, k) => ({ ...h, f: k * 1.7, on: false })); this.anzois = (L.anzois || []).map(p => ({ p: [...p], f: this.az() * 6 }));
    this.cardume = L.cardume ? { ...L.cardume, p: [...L.cardume.em], k: 0 } : null; this.baleia = L.baleia ? { p: [...L.baleia.em], v: L.baleia.v } : null; this.limpos = 0; this._abre();
  }
  diz(t, x = {}) { this.ev.push({ t, ...x }); }
  get P() { return this.L.partes[this.parte]; }
  _abre() { const P = this.P; this.n = 0; this.cont = 0; this.longe = true; this.restam = P?.em && Array.isArray(P.em[0]) ? P.em.map(() => true) : null; this.volta = [...this.eu.p]; this.relogio = P?.tempo || 0; if (P?.t === 'levar') this.presos.forEach(a => { if (!a.salvo) a.solto = true; }); if (P?.carona) this.carona = { p: [...P.de] }; this.diz('parte', { k: this.parte }); }
  /** onde a seta aponta */
  alvo() {
    const P = this.P, e = this.eu.p; if (!P) return null; const perto = L => L.reduce((a, b) => !a || dist(e, b) < dist(e, a) ? b : a, null);
    if (P.t === 'ir') return P.carona && dist(this.carona.p, P.em) > 14 ? this.carona.p : P.em; if (P.t === 'pegar') return perto(P.em.filter((_, k) => this.restam[k]));
    if (P.t === 'agir') return P.em[this.n]; if (P.t === 'aneis') return P.em[this.n]; if (P.t === 'ficar') return P.alvo === 'cardume' ? this.cardume.p : P.alvo === 'baleia' ? this.ladoBaleia() : P.alvo;
    const s = this.presos.filter(a => !a.segue && !a.salvo); return s.length && !(P.tempo && this.relogio < 25 && this.presos.some(a => a.segue)) ? perto(s.map(a => a.p)) : P.ate;
  }
  total() { const P = this.P; return P?.t === 'pegar' || P?.t === 'agir' || P?.t === 'aneis' ? P.em.length : P?.t === 'levar' ? P.n : P?.t === 'ficar' ? P.dura : 0; }
  _passou() { this.diz('feito', { k: this.parte }); this.parte++; if (this.parte >= this.L.partes.length) { this.fim = true; this.diz('fim', { cena: this.L.fim || null }); } else this._abre(); }
  _susto(q, de) { const e = this.eu; if (e.imune > 0 || this.fim) return; this.sustos++; e.imune = 3.2; e.tonto = .7; const r = rumo(de, e.p); e.v = r.map(x => x * 16); e.folego = Math.max(.35, e.folego); this.diz('susto', { q }); if (q === 'mordida' || q === 'helice') { e.p = [...this.volta]; e.v = [0, 0, 0]; this.caca.forEach(c => { c.p = [...c.casa]; c.modo = 'ronda'; c.cansa = 4; }); } }
  /** ponto ao lado do olho da baleia, onde se nada com ela */
  ladoBaleia() { const B = this.baleia, n = Math.hypot(B.v[0], B.v[2]) || 1, x = B.v[0] / n, z = B.v[2] / n; return [B.p[0] + z * 34 + x * 24, B.p[1] + 6, B.p[2] - x * 34 + z * 24]; }
  /** empurra um ponto para fora do corpo da baleia (elipse comprida) */
  foraBaleia(p, f = 1) { const B = this.baleia; if (!B) return p; const n = Math.hypot(B.v[0], B.v[2]) || 1, x = B.v[0] / n, z = B.v[2] / n, d = [p[0] - B.p[0], p[1] - B.p[1], p[2] - B.p[2]], l = d[0] * x + d[2] * z, r = [d[0] - x * l, d[1], d[2] - z * l], R = Math.hypot(...r), m = 21 * f * Math.sqrt(Math.max(0, 1 - (l / (68 * f)) ** 2)); if (R >= m) return p; if (R < .01) { r[0] = z; r[1] = 0; r[2] = -x; } const k = R < .01 ? m : m / R - 1; for (let i = 0; i < 3; i++) p[i] += r[i] * k; return p; }
  /** botão de ação */
  agir() { const P = this.P, e = this.eu; if (P?.t !== 'agir' || this.fim) return false; const a = P.em[this.n]; if (dist(e.p, a) > 5.5 || !this.longe) return false; this.n++; this.longe = !P.sai; if (P.limpa) this.limpos = this.n / P.em.length; this.diz('agiu', { n: this.n, em: a, P }); if (this.n >= P.em.length) this._passou(); return true; }
  get podeAgir() { const P = this.P; return P?.t === 'agir' && this.longe && dist(this.eu.p, P.em[this.n]) <= 5.5; }
  /** c = { d: [x,y,z] direção desejada no mundo (0..1), corre } */
  passo(dt, c) {
    if (this.fim) return; const e = this.eu, L = this.L, P = this.P, F = L.fundo; this.t += dt; e.imune = Math.max(0, e.imune - dt); e.tonto = Math.max(0, e.tonto - dt);
    const m = Math.hypot(...c.d), corre = c.corre && e.folego > .02 && m > .1 && !e.cansado; e.folego = lim(e.folego + (corre ? -dt / 3.2 : dt / 4.5), 0, 1); if (e.folego <= .02) e.cansado = true; if (e.folego > .3) e.cansado = false; e.corre = corre;
    const vm = e.tonto > 0 ? 0 : corre ? this.H.arranco : this.H.vel, q = 1 - Math.exp(-dt * (corre ? 5 : 3.4)); for (let k = 0; k < 3; k++) e.v[k] += (c.d[k] / Math.max(1, m) * vm - e.v[k]) * q;
    const puxa = [0, 0, 0]; if (P.puxa && P.t === 'ir') P.puxa.forEach((x, k) => puxa[k] += x); if (P.t === 'aneis' && this.n > 0) rumo(P.em[this.n - 1], P.em[this.n]).forEach((x, k) => puxa[k] += x * P.puxa); soma(e.p, e.v, dt); soma(e.p, puxa, dt);
    if (m > .1) { const g = 1 - Math.exp(-dt * 7); for (let k = 0; k < 3; k++) e.d[k] += (c.d[k] / m - e.d[k]) * g; const n = Math.hypot(...e.d) || 1; e.d = e.d.map(x => x / n); } e.quieto = m < .1 && Math.hypot(...e.v) < 1.6 ? e.quieto + dt : 0;
    this.foraBaleia(e.p); this._cabe(e.p, 1); if (this._parede(e.p)) e.v[2] = 0; this._vizinhos(dt); this._perigos(dt); this._missao(dt, P);
  }
  _cabe(p, r) { const F = this.L.fundo; p[1] = lim(p[1], chao(F, p[0], p[2]) + r, F.teto - r); if (F.caixa) { p[0] = lim(p[0], -F.caixa[0] + r, F.caixa[0] - r); p[2] = lim(p[2], -F.caixa[1] + r, 6 - r); } }
  /** a rede barra a passagem até os nós serem cortados */
  _parede(p) { const R = this.L.rede; if (!R || this.parte > 1) return false; if (p[2] < R.em[2] + 1.5 && p[2] > R.em[2] - 6) { p[2] = R.em[2] + 1.5; return true; } return false; }
  _segue(a, alvo, folga, v, dt) { const d = dist(a.p, alvo), r = rumo(a.p, alvo), k = lim((d - folga) / 4, 0, 1.6), q = 1 - Math.exp(-dt * 3); for (let i = 0; i < 3; i++) a.v[i] += (r[i] * v * k - a.v[i]) * q; soma(a.p, a.v, dt); const s = Math.hypot(...a.v); if (s > .6) for (let i = 0; i < 3; i++) a.d[i] += (a.v[i] / s - a.d[i]) * (1 - Math.exp(-dt * 5)); this.foraBaleia(a.p); this._cabe(a.p, .7); }
  _vizinhos(dt) {
    const e = this.eu, t = this.t; this.amigos.forEach((a, k) => { if (a.espera != null && this.parte >= 2) a.segue = 1; if (a.segue) { const l = [e.p[0] - e.d[2] * (k % 2 ? 2.6 : -2.6) - e.d[0] * 2.4, e.p[1] + .5 + Math.sin(t + k) * .4, e.p[2] + e.d[0] * (k % 2 ? 2.6 : -2.6) - e.d[2] * 2.4]; this._segue(a, l, .4, 20, dt); } });
    const lev = this.P.t === 'levar'; let k = 0; for (const a of this.presos) { if (a.salvo) { this._segue(a, [this.P.ate?.[0] ?? a.p[0], a.casa[1], this.P.ate?.[2] ?? a.p[2]].map((x, j) => x + Math.sin(t * .6 + a.casa[0] + j * 2) * 5), 1, 6, dt); continue; } if (lev && !a.segue && dist(a.p, e.p) < 5.5) { a.segue = true; this.diz('juntou'); } if (a.segue) { const f = k++; this._segue(a, [e.p[0] - e.d[0] * (3 + f * .8) + Math.sin(f * 2.4) * 2, e.p[1] + Math.cos(f * 2.4) * 1.6, e.p[2] - e.d[2] * (3 + f * .8) + Math.cos(f * 1.7) * 2], .5, 19, dt); } else this._segue(a, a.casa.map((x, j) => x + Math.sin(t * .5 + j * 2 + a.casa[0]) * 1.6), .4, 3, dt); }
    const C = this.cardume; if (C?.rota) { const r = C.rota[Math.min(C.k, C.rota.length - 1)], lento = this.P.t === 'ficar' && dist(e.p, C.p) > C.raio ? .35 : 1; if (this.parte > 0) { if (dist(C.p, r) > 3) soma(C.p, rumo(C.p, r), C.v * lento * dt); else if (C.k < C.rota.length - 1) C.k++; } } else if (C && this.L.rede && this.parte > 1) C.p[2] -= dt * 9;
    if (this.baleia && this.P.t === 'ficar') soma(this.baleia.p, this.baleia.v, dt); if (this.carona && this.P.carona && dist(e.p, this.carona.p) < 13) soma(this.carona.p, rumo(this.carona.p, this.P.em), dt * 5.5);
  }
  _perigos(dt) {
    const e = this.eu, t = this.t, C = this.cardume, coberto = C?.rota && dist(e.p, C.p) < C.raio;
    for (const b of this.caca) { b.cansa = Math.max(0, (b.cansa || 0) - dt); const d = dist(b.p, e.p), some = b.parado ? e.quieto > .35 : coberto, longe = dist(b.p, b.casa) > 120;
      if (b.modo === 'ronda' && d < b.ve && !some && !b.cansa && e.imune <= 0) { b.modo = 'caca'; b.fome = 6; this.diz('viu', { esp: b.esp }); } if (b.modo === 'caca') { b.fome -= dt; if (some || b.fome < 0 || longe) { b.modo = 'ronda'; b.cansa = some ? 3.5 : 6; this.diz('perdeu', { esp: b.esp }); } }
      const r = b.parado ? 14 : 34, al = b.modo === 'caca' ? e.p : [b.casa[0] + Math.sin(t * .25 + b.f) * r, b.casa[1] + Math.sin(t * .4 + b.f) * 3, b.casa[2] + Math.cos(t * .25 + b.f) * r], v = b.modo === 'caca' ? b.v || 1 : 0, vm = b.modo === 'caca' ? this.L.caca[this.caca.indexOf(b)].v : 5; b.vel = (b.vel || 0) + (vm - (b.vel || 0)) * (1 - Math.exp(-dt * 1.4)); const u = rumo(b.p, al), g = 1 - Math.exp(-dt * (b.modo === 'caca' ? 2 : 1.4)); for (let k = 0; k < 3; k++) b.d[k] += (u[k] - b.d[k]) * g; const n = Math.hypot(...b.d) || 1; b.d = b.d.map(x => x / n); soma(b.p, b.d, b.vel * dt); this._cabe(b.p, 2);
      if (b.modo === 'caca' && dist([b.p[0] + b.d[0] * b.tam * .4, b.p[1] + b.d[1] * b.tam * .4, b.p[2] + b.d[2] * b.tam * .4], e.p) < 1.4 + b.tam * .07) this._susto('mordida', b.p); }
    for (const h of this.helices) { const c = h.liga + h.desliga, f = (t + h.f) % c, on = f < h.liga; if (on !== h.on) { h.on = on; if (dist(h.em, e.p) < 60) this.diz(on ? 'ligou' : 'desligou'); } h.giro = lim((h.giro || 0) + (on ? dt * 3 : -dt * 3), 0, 1); if (on && Math.abs(e.p[2] - h.em[2]) < 3 && Math.hypot(e.p[0] - h.em[0], e.p[1] - h.em[1]) < h.raio) this._susto('helice', h.em); }
    for (const a of this.anzois) { a.x = [a.p[0] + Math.sin(t * .5 + a.f) * 2, a.p[1] + Math.sin(t * .9 + a.f) * 1.4, a.p[2]]; if (dist(a.x, e.p) < 1.5) this._susto('anzol', a.x); }
  }
  _missao(dt, P) {
    const e = this.eu; if (this.fim || P !== this.P) return;
    if (P.t === 'ir') { if (dist(e.p, P.em) < P.raio) this._passou(); }
    else if (P.t === 'pegar') { P.em.forEach((q, k) => { if (this.restam[k] && dist(e.p, q) < 2.6) { this.restam[k] = false; this.n++; this.itens++; this.diz('pegou', { item: P.item, em: q }); } }); if (this.n >= P.em.length) this._passou(); }
    else if (P.t === 'agir') { if (!this.longe && dist(e.p, P.em[this.n]) > P.sai) this.longe = true; }
    else if (P.t === 'aneis') { if (dist(e.p, P.em[this.n]) < P.raio) { this.n++; this.diz('anel', { n: this.n }); if (this.n >= P.em.length) this._passou(); } }
    else if (P.t === 'ficar') { const a = this.alvo(); if (dist(e.p, a) < P.raio) this.cont += dt; this.n = Math.min(P.dura, Math.floor(this.cont)); if (this.cont >= P.dura) this._passou(); }
    else if (P.t === 'levar') { if (P.tempo) { this.relogio -= dt; if (this.relogio <= 0) { this.relogio = P.tempo; this.diz('tempo'); this.presos.forEach(a => { if (!a.salvo) { a.segue = false; a.p = [...a.casa]; } }); e.p = [...this.volta]; } } if (dist(e.p, P.ate) < P.raio) for (const a of this.presos) if (a.segue && dist(a.p, P.ate) < P.raio + 6) { a.segue = false; a.salvo = true; this.n++; this.diz('salvou', { n: this.n }); } if (this.n >= P.n) this._passou(); }
  }
}
