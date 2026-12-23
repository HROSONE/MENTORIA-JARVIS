// MORADIAS: casas em que se entra de verdade, no próprio lugar (sem tela preta). Parede a parede tem o seu colisor, com o vão da porta livre.
// O interior (sala, cozinha, quarto e banheiro) só é montado quando alguém chega perto, então a cidade inteira cabe no celular.
import * as THREE from 'three';
import { edificio, Lote, VAO, ESTILOS, sorteio, cor } from './quarteiroes.js';

/** Lote de interior: já sai iluminado (lâmpada acesa), sem depender do sol lá fora */
export class LoteInterno extends Lote {
  quad(a, b, c, d, nx, ny, nz, uv, k) { const f = ny > 0.5 ? 1 : ny < -0.5 ? 0.66 : Math.abs(nx) > 0.5 ? 0.84 : 0.93; super.quad(a, b, c, d, nx, ny, nz, uv, LoteInterno.t.copy(k).multiplyScalar(f * 1.16)); const t = LoteInterno.t; t.r *= 1.05; t.b *= 0.94;
    const n = this.c.length - 18, alto = Math.abs(ny) < 0.5; for (let i = 0; i < 6; i++) { const e = alto && (i === 0 || i === 1 || i === 3) ? 0.8 : 1; this.c[n + i * 3] *= 1.05 * e; this.c[n + i * 3 + 1] *= e; this.c[n + i * 3 + 2] *= 0.93 * e; } }
  static t = new THREE.Color();
  geometria() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); return g; }
}
/** coordenadas da planta: a = ao longo da fachada (esquerda negativo, para quem olha de fora), b = para dentro a partir da fachada, v = virada (0 = +z, 1 = +x, 2 = -z, 3 = -x) */
export function planta(X, Z, v) {
  const pt = (a, b) => v === 0 ? [X + a, Z - b] : v === 1 ? [X - b, Z - a] : v === 2 ? [X - a, Z + b] : [X + b, Z + a];
  const ret = (a0, a1, b0, b1) => { const p = pt(a0, b0), q = pt(a1, b1); return { minX: Math.min(p[0], q[0]), maxX: Math.max(p[0], q[0]), minZ: Math.min(p[1], q[1]), maxZ: Math.max(p[1], q[1]) }; };
  return { pt, ret, ang: v * Math.PI / 2, cx: (L, a0, a1, y0, y1, b0, b1, c, base) => { const r = ret(a0, a1, b0, b1); L.caixa(r.minX, r.maxX, y0, y1, r.minZ, r.maxZ, c, base); } };
}
export const LADOS = ['S', 'E', 'N', 'W'];
export const CASA = { L: 9.6, P: 8.0, recuo: 3.1 };

/**
 * Uma casa num lote de 12 x 12 m. (cx, cz): centro do lote; v: para onde a frente olha (0 = +z, 1 = +x, 2 = -z, 3 = -x).
 * Devolve o que a cidade precisa: lotes de geometria, colisores, a porta e a ficha para montar o interior depois.
 */
export function casa({ cx, cz, v, semente, base = 0.15 }) {
  const R = sorteio(semente * 6151 + 3), est = [0, 3, 4, 6, 6, 2, 7, 3][Math.floor(R() * 8)], andares = R() < 0.45 ? 2 : 1, { L, P, recuo } = CASA, f = planta(cx, cz, v), [fx, fz] = f.pt(0, recuo - 6), F = planta(fx, fz, v), r = F.ret(-L / 2, L / 2, 0, P), deitada = v % 2 === 1;
  // a planta da casa tem 3 vãos de frente; a lateral mede 8 m (3 vãos um pouco mais estreitos)
  const e = edificioCasa({ r, est, andares, lado: LADOS[v], deitada, semente, base }), E = ESTILOS[est], V = e.volumes, det = cor(E.det), ferro = cor(E.ferro), cols = [...e.colisores], g = (c, k = 1) => cor(c, k), y = base;
  // varanda na entrada
  const est2 = est === 3 || est === 2 || est === 7;
  F.cx(V, -1.7, 1.7, y + 2.72, y + 2.9, -1.5, 0, det, false); if (!est2) for (const s of [-1, 1]) { F.cx(V, s * 1.55 - 0.09, s * 1.55 + 0.09, y, y + 2.72, -1.42, -1.24, det); F.cx(V, s * 1.55 - 0.15, s * 1.55 + 0.15, y, y + 0.35, -1.48, -1.18, det); cols.push({ ...F.ret(s * 1.55 - 0.12, s * 1.55 + 0.12, -1.45, -1.21), maxY: y + 2.9 }); }
  F.cx(V, -1.6, 1.6, y, y + 0.035, -1.45, 0, g(0xb98d6b)); F.cx(V, -0.45, 0.45, y + 0.035, y + 0.05, -0.95, -0.4, g([0x7c3f34, 0x3f5f56, 0x4b4a55][Math.floor(R() * 3)]));
  // jardim: gramado, caminho de pedra, canteiros, muro baixo com portão e árvore
  const J = -recuo - 0.05 + 0.1; F.cx(V, -5.85, -0.85, y - 0.02, y + 0.03, J, 0, g(0x5f9a3f)); F.cx(V, 0.85, 5.85, y - 0.02, y + 0.03, J, 0, g(0x67a344)); for (let i = 0; i < 3; i++) F.cx(V, -0.6, 0.6, y, y + 0.04, J + 0.2 + i * 0.5, J + 0.6 + i * 0.5, g(0xc9bfae));
  const m = cor(E.cor, 0.95), grade = R() < 0.55; for (const [a, b] of [[-5.9, -0.9], [0.9, 5.9]]) {
    F.cx(V, a, b, y, y + (grade ? 0.45 : 0.95), J, J + 0.16, m); F.cx(V, a - 0.03, b + 0.03, y + (grade ? 0.45 : 0.95), y + (grade ? 0.52 : 1.03), J - 0.03, J + 0.19, det); if (grade) { for (let k = 0; k <= 14; k++) F.cx(V, a + 0.05 + (b - a - 0.13) * k / 14, a + 0.08 + (b - a - 0.13) * k / 14, y + 0.52, y + 1.25, J + 0.06, J + 0.09, ferro); F.cx(V, a, b, y + 1.2, y + 1.25, J + 0.05, J + 0.1, ferro); } cols.push({ ...F.ret(a, b, J, J + 0.16), maxY: y + 1.2 }); }
  for (const s of [-1, 1]) { F.cx(V, s * 0.9 - 0.16, s * 0.9 + 0.16, y, y + 1.45, J - 0.06, J + 0.24, m); F.cx(V, s * 0.9 - 0.21, s * 0.9 + 0.21, y + 1.45, y + 1.53, J - 0.11, J + 0.29, det); }
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const [px, pz] = F.pt(s * (2 + i * 0.95), -0.42); V.moita(px, y + 0.3, pz, 0.34 + R() * 0.12, g([0x4f8f3a, 0x3f7f3c, 0x6fa343][Math.floor(R() * 3)]), R); if (R() < 0.6) { const [qx, qz] = F.pt(s * (2.4 + i * 0.95), -0.85); V.moita(qx, y + 0.16, qz, 0.16, g([0xe0394b, 0xf2a5bd, 0xf5c945, 0xffffff, 0xb06fd0][Math.floor(R() * 5)]), R); } }
  { const s = R() < 0.5 ? -1 : 1, [px, pz] = F.pt(s * 4.5, -1.75), h = 1.7 + R() * 0.8, c = [0x4c8b37, 0x3d7a3a, 0xe3b92f, 0xd77fa6, 0x5d9c40][Math.floor(R() * 5)]; V.tubo(px, pz, y, y + h, 0.13, 0.09, g(0x6d4c33), 6); for (let i = 0; i < 4; i++) V.moita(px + (R() - 0.5) * 1.1, y + h + 0.3 + R() * 0.8, pz + (R() - 0.5) * 1.1, 0.62 + R() * 0.3, g(c, 0.9 + R() * 0.2), R, 0.85); cols.push({ minX: px - 0.14, maxX: px + 0.14, minZ: pz - 0.14, maxZ: pz + 0.14, maxY: 2.2 }); }
  // muros laterais e do fundo só até a frente da casa (o corredor lateral fica fechado para o vizinho)
  for (const s of [-1, 1]) { F.cx(V, s * 5.92 - 0.06, s * 5.92 + 0.06, y, y + 1.5, J, P + 0.9, m); cols.push({ ...F.ret(s * 5.92 - 0.06, s * 5.92 + 0.06, J, P + 0.9), maxY: y + 1.5 }); }
  const D = F.ret(-L / 2 + 0.2, L / 2 - 0.2, 0.2, P - 0.2), [px, pz] = F.pt(0, 0.1);
  const ficha = { varanda: { ...F.ret(-1.7, 1.7, -1.5, 0), minY: y + 2.6, maxY: y + 2.95 }, F, est, semente, y: base + 0.02, zona: { ...D, y: base + 0.02, teto: base + 2.95, interior: true, camDistMax: 3.3 }, porta: { x: px, z: pz, ang: v * Math.PI / 2, larg: 1.5, alt: 2.4, y: base, cor: [0x7a4a2c, 0x2f5d6b, 0x8f2f2f, 0x3f6b45, 0xe0b04a, 0x5a3f6b][Math.floor(R() * 6)] }, x: cx, z: cz };
  cols.push(...moveis(ficha, null)); return { fachada: e.fachada, volumes: V, colisores: cols, caixa: e.caixa, ficha };
}
/** corpo da casa: usa o mesmo gerador dos prédios, com a planta oca */
function edificioCasa({ r, est, andares, lado, deitada, semente, base }) {
  const n = 3, nx = deitada ? n : n, vx = (r.maxX - r.minX) / nx / VAO, comum = { x: r.minX, z: r.minZ, nz: 3, andares, est, rua: lado, porta: { lado, vao: 1 }, lojas: false, base, semente: semente + 5000, aberta: true, limpo: true, sacadas: andares > 1 };
  return edificio({ ...comum, nx: 3, vaoX: (r.maxX - r.minX) / 3, vaoZ: (r.maxZ - r.minZ) / 3 });
}

/** monta os móveis: com L = Lote desenha; sem L só devolve os colisores (paredes internas e móveis grandes) */
export function moveis(f, L) {
  const R = sorteio(f.semente * 977 + 11), y = f.y, C = [], H = 2.93, { F } = f, B = CASA.L / 2 - 0.2, P = CASA.P - 0.2;
  const b = (a0, a1, y0, y1, b0, b1, c) => { if (L) F.cx(L, a0, a1, y + y0, y + y1, b0, b1, typeof c === 'number' ? cor(c) : c, false); }, s = (a0, a1, b0, b1, h = 1) => C.push({ ...F.ret(a0, a1, b0, b1), maxY: y + h });
  const T = l => l[Math.floor(R() * l.length)], par = T([0xf3e6cf, 0xe9ede6, 0xf1ddd0, 0xdfe8ee, 0xf4ecd8]), par2 = T([0xc9dbe6, 0xe6d3dc, 0xd3e2cc, 0xf0e2c0]), piso = T([0xb98556, 0x9c6b42, 0xc79a69]), sofa = T([0x3f7f8f, 0xc7603f, 0x5b6b8f, 0x8f9a5b, 0xa8485a]), mad = T([0x7a5233, 0x5f4029, 0xa87a4c]);
  // piso, teto e paredes por dentro
  if (L) {
    for (let i = 0; i < 24; i++) { const a = -B + i * (2 * B / 24); b(a, a + 2 * B / 24, -0.02, 0, 0, P, cor(piso, 0.92 + 0.14 * ((i * 7) % 5) / 5)); }
    b(-B, B, H - 0.02, H + 0.05, 0.2, P, 0xfaf6ee); for (const [a0, a1, b0, b1] of [[-B - 0.02, -B + 0.02, 0.2, P], [B - 0.02, B + 0.02, 0.2, P], [-B, B, P - 0.02, P + 0.02], [-B, -0.75, 0.18, 0.22], [0.75, B, 0.18, 0.22]]) { b(a0, a1, 0, H, b0, b1, b0 > 4 ? par2 : par); b(a0 - 0.015, a1 + 0.015, 0, 0.11, b0 - 0.015, b1 + 0.015, 0xffffff); } b(-0.75, 0.75, 2.4, H, 0.18, 0.22, par);
    const jan = (a, bb, lat) => { const w = 0.62; lat ? (b(a - 0.05, a + 0.05, 0.92, 2.42, bb - w - 0.08, bb + w + 0.08, 0xffffff), b(a - 0.06, a + 0.06, 1, 2.34, bb - w, bb - 0.03, 0xbfe4fa), b(a - 0.06, a + 0.06, 1, 2.34, bb + 0.03, bb + w, 0xd4eefc)) : (b(a - w - 0.08, a + w + 0.08, 0.92, 2.42, bb - 0.05, bb + 0.05, 0xffffff), b(a - w, a - 0.03, 1, 2.34, bb - 0.06, bb + 0.06, 0xbfe4fa), b(a + 0.03, a + w, 1, 2.34, bb - 0.06, bb + 0.06, 0xd4eefc)); const k = T([0xe8c98a, 0xd98f7a, 0x9ab7a0]); if (!lat) for (const q of [-1, 1]) b(a + q * (w + 0.2) - 0.16, a + q * (w + 0.2) + 0.16, 0.3, 2.55, bb + 0.02 * Math.sign(4 - bb), bb + 0.1 * Math.sign(4 - bb), k); };
    jan(-3.2, 0.24); jan(3.2, 0.24); jan(-B + 0.03, 6.4, true); jan(B - 0.03, 2.2, true);
  }
  // divisórias: quarto (esquerda) e banheiro (direita)
  const D = 4.75, e = 0.1, pare = (a0, a1, b0, b1) => { b(a0, a1, 0, H, b0, b1, par); s(a0, a1, b0, b1, 3); }; pare(-B, -0.9, D, D + e); pare(0.1, 2.5, D, D + e); pare(3.5, B, D, D + e); pare(1.7, 1.8, D, P); b(-0.9, 0.1, 2.2, H, D, D + e, par); b(2.5, 3.5, 2.2, H, D, D + e, par);
  for (const [p, q] of [[-0.9, 0.1], [2.5, 3.5]]) { b(p - 0.07, p, 0, 2.2, D - 0.03, D + e + 0.03, 0xffffff); b(q, q + 0.07, 0, 2.2, D - 0.03, D + e + 0.03, 0xffffff); b(p - 0.07, q + 0.07, 2.2, 2.28, D - 0.03, D + e + 0.03, 0xffffff); }
  // sala: tapete, sofá, tevê, quadro, planta
  b(-3.75, -2.2, 0, 0.02, 1.1, 3.7, T([0xd9c7a2, 0x8fa3b5, 0xc98a6f])); b(-2.05, -1.25, 0.08, 0.42, 1.2, 3.5, sofa); b(-1.5, -1.25, 0.42, 0.85, 1.2, 3.5, cor(sofa, 0.9)); for (const q of [1.2, 3.28]) b(-2.05, -1.25, 0.42, 0.62, q, q + 0.22, cor(sofa, 0.85)); for (const q of [1.55, 2.95]) b(-1.72, -1.52, 0.42, 0.78, q - 0.16, q + 0.24, T([0xf2c14e, 0xf4efe4, 0x2f7f8f])); s(-2.05, -1.25, 1.2, 3.5, 0.85);
  b(-B, -B + 0.42, 0.05, 0.5, 1.2, 3.5, mad); b(-B + 0.03, -B + 0.09, 0.75, 1.65, 1.5, 3.2, 0x15181c); b(-B + 0.09, -B + 0.1, 0.8, 1.6, 1.55, 3.15, 0x3f8fd8); b(-B + 0.1, -B + 0.105, 0.8, 1.1, 1.55, 3.15, 0x4fa04a); s(-B, -B + 0.42, 1.2, 3.5, 0.5); b(-3.1, -2.55, 0.3, 0.36, 2.0, 2.8, mad); b(-2.9, -2.75, 0, 0.3, 2.3, 2.5, cor(mad, 0.8)); s(-3.1, -2.55, 2.0, 2.8, 0.36);
  if (L) { const [px, pz] = F.pt(-4.1, 4.3); L.tubo(px, pz, y, y + 0.4, 0.17, 0.22, cor(0xe9e2d4), 8); L.moita(px, y + 0.95, pz, 0.45, cor(0x4f8f3a), R, 1.3); b(-3.6, -2.4, 1.2, 1.95, D - 0.05, D, 0x4a3526); b(-3.53, -2.47, 1.27, 1.88, D - 0.06, D - 0.045, T([0xe07a4f, 0x3f8f9f, 0xe3b23c])); b(-3.2, -2.75, 1.38, 1.7, D - 0.065, D - 0.055, T([0xf4efe4, 0x22333f])); }
  // cozinha: bancada, fogão, pia, geladeira, armários e mesa
  b(B - 0.6, B, 0, 0.86, 0.35, 3.75, 0xf2efe8); b(B - 0.62, B, 0.86, 0.91, 0.35, 3.75, 0x4b4f54); b(B - 0.615, B - 0.6, 0.12, 0.8, 1.75, 2.35, 0x2a2d31); for (const q of [1.9, 2.2]) for (const w of [0.18, 0.42]) b(B - w - 0.07, B - w + 0.07, 0.91, 0.93, q - 0.07, q + 0.07, 0x111315); b(B - 0.48, B - 0.12, 0.9, 0.918, 0.75, 1.3, 0xb9c2c6); b(B - 0.1, B - 0.06, 0.91, 1.22, 1.0, 1.04, 0xd5dadd); b(B - 0.36, B, 1.55, 2.25, 2.95, 3.75, T([0x3f7f73, 0xc96f4a, 0x4a6b8f, 0xe2b04a])); b(B - 0.36, B, 1.55, 2.25, 0.3, 1.45, T([0x3f7f73, 0xc96f4a, 0x4a6b8f, 0xe2b04a])); b(B - 0.68, B, 0, 1.85, 3.85, 4.6, 0xd9dee1); b(B - 0.7, B - 0.68, 0.7, 1.4, 3.95, 3.99, 0x7d868b); s(B - 0.68, B, 0.3, 4.6, 1.85);
  b(1.75, 2.95, 0.72, 0.77, 1.7, 2.9, mad); b(2.28, 2.42, 0, 0.72, 2.23, 2.37, cor(mad, 0.8)); s(1.75, 2.95, 1.7, 2.9, 0.77); for (const [p, q] of [[2.35, 1.35], [2.35, 3.25]]) { b(p - 0.2, p + 0.2, 0.42, 0.47, q - 0.2, q + 0.2, 0xf2efe8); for (const [u, w] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) b(p + u * 0.17 - 0.02, p + u * 0.17 + 0.02, 0, 0.42, q + w * 0.17 - 0.02, q + w * 0.17 + 0.02, cor(mad, 0.8)); b(p - 0.2, p + 0.2, 0.47, 0.9, q < 2 ? q - 0.2 : q + 0.16, q < 2 ? q - 0.16 : q + 0.2, 0xf2efe8); s(p - 0.2, p + 0.2, q - 0.2, q + 0.2, 0.5); }
  if (L) { const [px, pz] = F.pt(2.35, 2.3); L.tubo(px, pz, y + 0.77, y + 0.85, 0.1, 0.17, cor(0xffffff), 8); for (let i = 0; i < 4; i++) L.moita(px + (R() - 0.5) * 0.14, y + 0.9, pz + (R() - 0.5) * 0.14, 0.055, cor(T([0xd93a34, 0xe8a12f, 0x6fae3f])), R, 1); }
  // quarto: cama, criado-mudo com abajur, guarda-roupa
  const cama = T([0x5f86b5, 0xc96f7f, 0x7f9f6f, 0xe0b45a]); b(-B + 0.1, -B + 1.75, 0.1, 0.38, P - 2.1, P - 0.05, mad); b(-B + 0.14, -B + 1.71, 0.38, 0.58, P - 2.05, P - 0.1, 0xf6f3ec); b(-B + 0.12, -B + 1.73, 0.4, 0.61, P - 2.07, P - 0.75, cama); for (const q of [0.25, 0.98]) b(-B + q, -B + q + 0.62, 0.58, 0.7, P - 0.58, P - 0.18, 0xffffff); b(-B + 0.05, -B + 1.8, 0.1, 1.1, P - 0.08, P, cor(mad, 0.85)); s(-B + 0.1, -B + 1.75, P - 2.1, P, 0.6);
  b(-B + 1.9, -B + 2.35, 0, 0.5, P - 0.45, P, mad); s(-B + 1.9, -B + 2.35, P - 0.45, P, 0.5); if (L) { const [px, pz] = F.pt(-B + 2.12, P - 0.22); L.tubo(px, pz, y + 0.5, y + 0.72, 0.03, 0.03, cor(0xc9a45a), 6); L.tubo(px, pz, y + 0.72, y + 0.95, 0.15, 0.1, cor(0xffe9b8), 10); } b(0.1, 1.68, 0, 2.15, P - 0.6, P, mad); for (const q of [0.12, 0.9]) b(q, q + 0.76, 0.06, 2.1, P - 0.62, P - 0.6, cor(mad, 1.18)); s(0.1, 1.68, P - 0.6, P, 2.1);
  // banheiro: azulejo, pia com espelho, vaso e box
  b(1.8, B, 0, 0.012, D + e, P, 0xe4eef0); b(2.0, 2.6, 0, 0.82, P - 0.45, P, 0xffffff); b(2.05, 2.55, 1.15, 1.9, P - 0.05, P - 0.03, 0xbfe0ea); s(2.0, 2.6, P - 0.45, P, 0.8); b(2.9, 3.25, 0, 0.42, P - 0.62, P - 0.12, 0xffffff); b(2.88, 3.27, 0.42, 0.85, P - 0.2, P, 0xffffff); s(2.88, 3.27, P - 0.62, P, 0.8); b(3.55, 3.58, 0, 1.95, P - 1.5, P, 0xbfe3ee); b(3.58, B, 0, 0.05, P - 1.5, P, 0xcfd8da); s(3.55, B, P - 1.5, P, 2);
  for (const [p, q] of [[-2.4, 2.3], [2.4, 2.3], [-2.2, 6.2], [2.9, 6]]) if (L) { const [px, pz] = F.pt(p, q); L.tubo(px, pz, y + H - 0.1, y + H - 0.02, 0.2, 0.2, cor(0xfff3cf, 1.25), 12); L.tubo(px, pz, y + H - 0.101, y + H - 0.1, 0.19, 0.0, cor(0xfff3cf, 1.25), 12); }
  return C;
}

const MAT_INTERNO = new THREE.MeshBasicMaterial({ vertexColors: true });
/** Portas que abrem sozinhas e interiores montados só perto de quem joga */
export class Moradias {
  constructor(mundo, fichas) {
    this.f = fichas; this.g = new THREE.Group(); this.g.name = 'Moradias'; mundo.add(this.g); this.vivos = new Map(); this.abre = new Float32Array(fichas.length); this.t = 9;
    // folhas: madeira com almofadas e maçaneta, presas pela dobradiça
    const L = new Lote(), w = 1.46, b = cor(0xffffff); L.caixa(0, w, 0.03, 2.36, -0.03, 0.03, b, false); for (const [y0, y1] of [[0.25, 1.0], [1.2, 2.15]]) for (const z of [-1, 1]) L.caixa(0.2, w - 0.2, y0, y1, z > 0 ? 0.03 : -0.05, z > 0 ? 0.05 : -0.03, cor(0xffffff, 0.8), false); for (const z of [-1, 1]) L.caixa(w - 0.17, w - 0.09, 1.0, 1.14, z > 0 ? 0.03 : -0.1, z > 0 ? 0.1 : -0.03, cor(0xf2c65a), false);
    this.portas = new THREE.InstancedMesh(L.geometria(), new THREE.MeshLambertMaterial({ vertexColors: true }), Math.max(1, fichas.length)); this.portas.frustumCulled = false; this.portas.receiveShadow = true;
    fichas.forEach((f, i) => { this._folha(i, 0); this.portas.setColorAt(i, new THREE.Color(f.porta.cor)); }); this.g.add(this.portas);
  }
  _folha(i, k) { const p = this.f[i].porta, m = Moradias.m, c = Math.cos(p.ang), s = Math.sin(p.ang), a = p.ang + k * 1.75; m.makeRotationY(a); m.setPosition(p.x - c * p.larg / 2, p.y, p.z + s * p.larg / 2); this.portas.setMatrixAt(i, m); this.portas.instanceMatrix.needsUpdate = true; }
  static m = new THREE.Matrix4();
  /** casa em que o ponto está (ou null) */
  zona(x, z) { for (const f of this.f) { const c = f.zona; if (x > c.minX - 0.1 && x < c.maxX + 0.1 && z > c.minZ - 0.1 && z < c.maxZ + 0.1) return c; } return null; }
  /** telhadinhos de entrada perto do ponto (só para a câmera não ficar presa neles) */
  varandas(x, z) { return this.f.filter(f => Math.hypot(f.porta.x - x, f.porta.z - z) < 14).map(f => f.varanda); }
  atualizar(dt, x, z, ativo = true) {
    this.g.visible = ativo; if (!ativo) return; this.t += dt; const rever = this.t > 0.25; if (rever) this.t = 0; let montei = false;
    for (let i = 0; i < this.f.length; i++) {
      const f = this.f[i], dx = x - f.porta.x, dz = z - f.porta.z, d2 = dx * dx + dz * dz; if (d2 > 3600 && !this.abre[i] && !this.vivos.has(i)) continue;
      const quer = d2 < 6.2 ? 1 : 0, k = this.abre[i]; if (k !== quer) { this.abre[i] = quer ? Math.min(1, k + dt * 3.2) : Math.max(0, k - dt * 2.4); const u = this.abre[i]; this._folha(i, u * u * (3 - 2 * u)); if (!k && quer) this.aoAbrir?.(); }
      if (!rever) continue;
      if (d2 < 520 && !this.vivos.has(i) && !montei) { const L = new LoteInterno(); moveis(f, L); const m = new THREE.Mesh(L.geometria(), MAT_INTERNO); m.matrixAutoUpdate = false; this.g.add(m); this.vivos.set(i, m); montei = true; }
      else if (d2 > 1100 && this.vivos.has(i)) { const m = this.vivos.get(i); this.g.remove(m); m.geometry.dispose(); this.vivos.delete(i); }
    }
  }
}
