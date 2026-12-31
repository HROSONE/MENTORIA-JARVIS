// GARGANTA, parte 3: o desenho. Lê os mesmos números que fazem o som, então o que aparece é o que toca.
import { C, LM } from './boca.js';import { N, Garganta } from './corda.js';
/** largura do tubo em cada fatia, dos lábios (0) até as cordas (N) */
export function tubo(X, i) { const a = [1]; for (let j = 0; j < N; j++) { const k = Math.tanh(X[i * C + 3 + j] / 127 * LM); a.push(a[j] * (1 - k) / (1 + k)); } let m = 0; const l = a.map(v => Math.log(v)); for (const v of l) m += v / l.length; const s = l.map((_, j) => { let q = 0, w = 0; for (let d = -2; d <= 2; d++) if (l[j + d] !== undefined) { const g = 3 - Math.abs(d); q += (l[j + d] - m) * g; w += g; } return q / w; }); return s.map(v => .5 + .5 * Math.tanh(v * .55)); }
const el = (c, x, y, a, b, cor) => { c.fillStyle = cor; c.beginPath(); c.ellipse(x, y, a, b, 0, 0, 7); c.fill(); };
/** cordas vistas de cima: abre 0..1, agudo 0..1, respira 0..1 */
export function cordas(c, x, y, R, e) {
  for (const [k, cor] of [[1, '#6d2430'], [.94, '#8a3340'], [.87, '#a34450'], [.8, '#8a3340']]) el(c, x, y, R * k, R * k * .97, cor);
  c.save(); c.beginPath(); c.ellipse(x, y, R * .74, R * .72, 0, 0, 7); c.clip(); c.fillStyle = '#1c060b'; c.fillRect(x - R, y - R, 2 * R, 2 * R); const t = y - R * .74, p = y + R * .74, f = R * (.2 - .09 * e.agudo);
  for (const s of [-1, 1]) { const bo = k => s * R * (e.respira * .42 * k + e.abre * .24 * Math.sin(Math.PI * k)); for (const [cor, l] of [['#8f3a45', R], ['#b9565f', R * .42], ['#d98a8a', f * 1.5], ['#f3d3c9', f]]) { c.fillStyle = cor; c.beginPath(); for (let i = 0; i <= 24; i++) c.lineTo(x + bo(i / 24), t + (p - t) * i / 24); for (let i = 24; i >= 0; i--) c.lineTo(x + bo(i / 24) + s * l, t + (p - t) * i / 24); c.fill(); } } c.restore();
}
/** o tubo da garganta aos lábios; onda = pulso que está andando (0..1) */
export function boca(c, x, y, w, h, a, forca, onda) {
  const n = a.length, P = s => a.map((v, i) => [x + w * (1 - i / (n - 1)), y + s * h * (.07 + .4 * v)]), linha = p => { c.moveTo(...p[0]); for (let i = 1; i < p.length - 1; i++) { const q = [(p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2]; c.quadraticCurveTo(...p[i], ...q); } c.lineTo(...p[p.length - 1]); };
  const u = P(-1), d = P(1).reverse(); c.beginPath(); linha(u); for (const q of d) c.lineTo(...q); c.closePath(); c.lineJoin = 'round'; c.lineWidth = h * .15; c.strokeStyle = '#a34450'; c.stroke(); c.lineWidth = h * .07; c.strokeStyle = '#d98a8a'; c.stroke(); c.fillStyle = '#2a0b12'; c.fill();
  c.save(); c.clip(); for (let k = 0; k < 5; k++) { const f = (onda + k / 5) % 1, X = x + w * f; const g = c.createLinearGradient(X - w * .06, 0, X + w * .06, 0); g.addColorStop(0, '#ffd86600'); g.addColorStop(.5, `rgba(255,216,102,${.85 * forca})`); g.addColorStop(1, '#ffd86600'); c.fillStyle = g; c.fillRect(X - w * .06, y - h, w * .12, 2 * h); } c.restore();
}
export { Garganta };
