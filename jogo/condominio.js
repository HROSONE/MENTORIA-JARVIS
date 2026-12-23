// CONDOMÍNIO VISTA HRYZ (quadra 0,2): torre com portaria, elevador, corredor do 5º andar e apartamento 52, tudo no lugar de verdade.
// O síndico (Seu Osvaldo) espera na portaria. Quem chega como polícia é acompanhado até a porta do 52; as outras pessoas também podem visitar.
import * as THREE from 'three';
import { edificio, Lote, VAO, cor, sorteio } from './quarteiroes.js';
import { LoteInterno, planta } from './moradias.js';
import { Personagem } from '../videos/biblioteca3d/personagens/elenco/elenco.js';
import { instalarAnimacoesUniversal } from '../videos/biblioteca3d/animacoes/universal.js';

const BASE = 0.15, W = 7 * VAO, X = 72, ZF = 190.8, ANDAR = 5, Y5 = BASE + ANDAR * VAO + 0.02, Y0 = BASE + 0.02, H = 2.93;
export const CONDO = { portao: { x: 72, z: 236.5 }, porta: { x: X, z: ZF } };
const F = planta(X, ZF, 0), P = (a, b) => { const [x, z] = F.pt(a, b); return { x, z }; };

/** peças fixas do condomínio (prédios, muro, jardim, piscina, quadra) para a cidade mesclar */
export function construirCondominio() {
  const lotes = [], cols = [], V = new Lote(true), R = sorteio(4242), b = (x0, x1, y0, y1, z0, z1, c) => V.caixa(x0, x1, BASE + y0, BASE + y1, z0, z1, typeof c === 'number' ? cor(c) : c, false), s = (x0, x1, z0, z1, h = 1) => cols.push({ minX: x0, maxX: x1, minZ: z0, maxZ: z1, maxY: BASE + h });
  const torre = edificio({ x: X - W / 2, z: ZF - 4 * VAO, nx: 7, nz: 4, andares: 9, est: 3, rua: 'SNEW', porta: { lado: 'S', vao: 3 }, lojas: false, semente: 77, aberta: true });
  const oeste = edificio({ x: 43.6, z: 184, nx: 4, nz: 6, andares: 7, est: 7, rua: 'EW', porta: { lado: 'E', vao: 3 }, lojas: false, semente: 78 }), leste = edificio({ x: 100.4 - 4 * VAO, z: 184, nx: 4, nz: 6, andares: 7, est: 5, rua: 'WE', porta: { lado: 'W', vao: 2 }, lojas: false, semente: 79 });
  for (const p of [torre, oeste, leste]) { lotes.push(p); cols.push(...p.colisores); }
  // gramado, caminho central e praça de entrada
  for (const [x0, x1, z0, z1] of [[42.4, 60.8, 174.4, 233.6], [83.2, 101.6, 174.4, 233.6], [60.8, 83.2, 174.4, 178], [60.8, 83.2, 190.8, 233.6]]) b(x0, x1, -0.02, 0.03, z0, z1, 0x639f42); b(69.2, 74.8, 0, 0.045, ZF, 234, 0xcfc4b0); for (let z = ZF + 1; z < 233; z += 2) b(69.2, 74.8, 0.045, 0.05, z, z + 0.12, 0xa8977c); b(57, 87, 0, 0.045, 193.5, 196.5, 0xcfc4b0); b(56.2, 57.2, 0, 0.045, 186, 196.5, 0xcfc4b0); b(86.8, 87.8, 0, 0.045, 186, 196.5, 0xcfc4b0);
  // piscina com deque, borda e espreguiçadeiras
  b(79, 97, 0, 0.12, 205, 219, 0xb98a5c); b(81.6, 94.4, 0.12, 0.2, 207.6, 216.4, 0xf1f4f2); b(82, 94, 0.19, 0.205, 208, 216, 0x2fa9d6); for (let i = 0; i < 9; i++) b(82.5 + i * 1.3, 82.6 + i * 1.3, 0.205, 0.207, 208, 216, 0x6fd0ea); s(82, 94, 208, 216, 0.6);
  for (let i = 0; i < 4; i++) { const x = 82.5 + i * 3.3; b(x, x + 0.7, 0.12, 0.42, 217, 218.7, 0xf4f1e8); b(x, x + 0.7, 0.42, 0.95, 218.6, 218.75, 0xf4f1e8); V.tubo(x + 1.4, 218, BASE, BASE + 2.3, 0.035, 0.035, cor(0xe8e4da), 5); V.tubo(x + 1.4, 218, BASE + 2.1, BASE + 2.6, 1.25, 0.05, cor([0xe0563f, 0x2f7fa8, 0xf2c14e, 0x3f8f6f][i]), 10); }
  // quadra poliesportiva
  b(46, 64, 0, 0.05, 207, 219, 0x2f7f6b); b(46.6, 63.4, 0.05, 0.052, 207.6, 218.4, 0xffffff); b(46.75, 63.25, 0.052, 0.054, 207.75, 218.25, 0xc9653f); b(54.93, 55.07, 0.054, 0.056, 207.75, 218.25, 0xffffff); V.tubo(55, 213, BASE + 0.054, BASE + 0.057, 1.8, 1.8, cor(0xffffff), 22); V.tubo(55, 213, BASE + 0.057, BASE + 0.059, 1.66, 1.66, cor(0xc9653f), 22);
  for (const [x, k] of [[46.5, 1], [63.5, -1]]) { b(x - 0.08, x + 0.08, 0, 3.4, 212.92, 213.08, 0x39424a); b(x + k * 0.1 - 0.04, x + k * 0.1 + 0.04, 2.7, 3.7, 212.2, 213.8, 0xffffff); b(x + k * 0.3 - 0.2, x + k * 0.3 + 0.2, 2.95, 2.99, 212.8, 213.2, 0xe2562c); s(x - 0.1, x + 0.1, 212.9, 213.1, 3); }
  // guarita e portão
  b(76.6, 79.4, 0, 2.6, 229.6, 232.4, 0xf1efe8); b(76.2, 79.8, 2.6, 2.8, 229.2, 232.8, 0xb07a48); b(76.55, 76.6, 1, 2.1, 230, 232, 0x7fb4cf); b(77, 79, 1, 2.1, 232.4, 232.45, 0x7fb4cf); s(76.6, 79.4, 229.6, 232.4, 2.8); for (const x of [68.7, 75.3]) { b(x - 0.35, x + 0.35, 0, 3.6, 233.2, 233.9, 0xf1efe8); s(x - 0.35, x + 0.35, 233.2, 233.9, 3); } b(68.2, 75.8, 3.6, 4.5, 233.15, 233.95, 0x3a4654); b(68, 76, 4.5, 4.62, 233.05, 234.05, 0xb07a48);
  // muro em volta (vão só no portão)
  const M = 0xe6dcc6, muro = (x0, x1, z0, z1) => { b(x0, x1, 0, 1.0, z0, z1, M); const hor = x1 - x0 > z1 - z0, L = hor ? x1 - x0 : z1 - z0, n = Math.round(L / 0.42); b(x0 - 0.04, x1 + 0.04, 1.0, 1.08, z0 - 0.04, z1 + 0.04, 0xffffff); for (let i = 0; i <= n; i++) { const t = L * i / n; hor ? b(x0 + t - 0.02, x0 + t + 0.02, 1.08, 2.2, (z0 + z1) / 2 - 0.02, (z0 + z1) / 2 + 0.02, 0x33383b) : b((x0 + x1) / 2 - 0.02, (x0 + x1) / 2 + 0.02, 1.08, 2.2, z0 + t - 0.02, z0 + t + 0.02, 0x33383b); } s(x0, x1, z0, z1, 2.2); };
  muro(42.2, 68.4, 233.5, 233.75); muro(75.6, 101.8, 233.5, 233.75); muro(42.2, 101.8, 174.2, 174.45); muro(42.2, 42.45, 174.45, 233.5); muro(101.55, 101.8, 174.45, 233.5);
  // cercas vivas e árvores
  const moita = (x, z, r, c = 0x4f8f3a) => V.moita(x, BASE + r * 0.55, z, r, cor(c, 0.9 + R() * 0.2), R, 0.9); for (let z = 198; z < 232; z += 1.7) { moita(68.6, z, 0.5); moita(75.4, z, 0.5); if (R() < 0.5) moita(68.1, z + 0.8, 0.22, [0xe0394b, 0xf5c945, 0xf2a5bd][Math.floor(R() * 3)]); }
  for (const [x, z] of [[48, 201], [55, 200], [62, 201], [82, 201], [90, 200], [97, 202], [47, 225], [54, 228], [61, 224], [84, 226], [91, 229], [98, 225], [62, 178.5], [82, 176.5]]) { const h = 2.4 + R(), c = [0x4c8b37, 0x3d7a3a, 0xe3b92f, 0xd77fa6, 0x5d9c40][Math.floor(R() * 5)]; V.tubo(x, z, BASE, BASE + h, 0.2, 0.13, cor(0x6d4c33), 6); for (let i = 0; i < 5; i++) V.moita(x + (R() - 0.5) * 2, BASE + h + 0.4 + R() * 1.4, z + (R() - 0.5) * 2, 1 + R() * 0.5, cor(c, 0.9 + R() * 0.2), R, 0.85); s(x - 0.2, x + 0.2, z - 0.2, z + 0.2, 2.4); }
  lotes.push({ volumes: V }); cols.push(...portaria(null)); return { lotes, colisores: cols, caixas: [torre, oeste, leste].map(p => p.caixa) };
}

const cx = (L, y) => (a0, a1, y0, y1, b0, b1, c) => { if (L) F.cx(L, a0, a1, y + y0, y + y1, b0, b1, typeof c === 'number' ? cor(c) : c, false); };
function elevadores(b, bb) { for (const a of [-1.3, 1.3]) { b(a - 0.72, a + 0.72, 0, 2.35, bb - 0.05, bb, 0x3a4147); b(a - 0.58, a - 0.01, 0, 2.2, bb - 0.07, bb - 0.05, 0xb9c1c6); b(a + 0.01, a + 0.58, 0, 2.2, bb - 0.07, bb - 0.05, 0xc7ced2); b(a - 0.2, a + 0.2, 2.42, 2.6, bb - 0.05, bb, 0x14181b); b(a - 0.05, a + 0.05, 2.46, 2.56, bb - 0.06, bb - 0.05, 0xff8a3a); } b(-0.07, 0.07, 1.05, 1.3, bb - 0.04, bb, 0xd8dde0); b(-0.03, 0.03, 1.14, 1.2, bb - 0.05, bb - 0.04, 0xffd36a); }
/** térreo: sem L devolve só os colisores */
function portaria(L) {
  const b = cx(L, Y0), C = [], s = (a0, a1, b0, b1, h = 3) => C.push({ ...F.ret(a0, a1, b0, b1), maxY: Y0 + h }), A = 5.6, D = 8;
  if (L) { for (let i = 0; i < 8; i++) for (let j = 0; j < 6; j++) b(-A + i * 1.4, -A + (i + 1) * 1.4, -0.02, 0, 0.2 + j * 1.3, 0.2 + (j + 1) * 1.3, (i + j) % 2 ? 0xd9d2c4 : 0xc3b8a4); b(-A, A, H - 0.02, H, 0.2, D, 0xfbf7ef); for (const a of [-3, 0, 3]) for (const c of [2, 5.5]) b(a - 0.6, a + 0.6, H - 0.05, H - 0.02, c - 0.1, c + 0.1, cor(0xfff6dc, 1.3)); }
  for (const [a0, a1, b0, b1, c] of [[-A - 0.15, -A, 0.2, D, 0xf0e8d8], [A, A + 0.15, 0.2, D, 0xf0e8d8], [-A, A, D, D + 0.15, 0xb07a48]]) { b(a0, a1, 0, H, b0, b1, c); s(a0, a1, b0, b1); } b(-A, -0.75, 0, H, 0.18, 0.22, 0xf0e8d8); b(0.75, A, 0, H, 0.18, 0.22, 0xf0e8d8); b(-0.75, 0.75, 2.4, H, 0.18, 0.22, 0xf0e8d8); for (let i = 0; i < 26; i++) b(-A + i * 0.44, -A + i * 0.44 + 0.04, 0, H, D - 0.03, D, 0x8f5f36);
  for (const q of [-1, 1]) for (const [u, v] of [[-0.95, -0.02], [0.02, 0.95]]) b(q * 3.2 + u, q * 3.2 + v, 0.75, 2.4, 0.2, 0.25, 0xc9e8fa); elevadores(b, D);
  // balcão, sofás, tapete, caixas de correio e plantas
  b(3.1, 3.6, 0, 1.05, 2.4, 5.4, 0x7a4f30); b(3.0, 3.7, 1.05, 1.11, 2.3, 5.5, 0xf3f1ec); b(3.0, 5.2, 0, 1.05, 5.0, 5.4, 0x7a4f30); b(3.0, 5.2, 1.05, 1.11, 4.95, 5.5, 0xf3f1ec); s(3.0, 3.7, 2.3, 5.5, 1.1); s(3.7, 5.2, 4.95, 5.5, 1.1); b(3.3, 3.36, 1.11, 1.5, 3.4, 4.0, 0x1b2025); b(-2.6, 2.4, 0, 0.012, 2.2, 5.2, 0x3f5f78); b(-2.4, 2.2, 0.012, 0.016, 2.4, 5.0, 0x53789a);
  b(-A, -A + 0.9, 0.08, 0.42, 1.6, 4.4, 0xc7603f); b(-A, -A + 0.25, 0.42, 0.9, 1.6, 4.4, cor(0xc7603f, 0.9)); s(-A, -A + 0.9, 1.6, 4.4, 0.9); b(-4.2, -3.6, 0, 0.36, 2.5, 3.5, 0x7a4f30); s(-4.2, -3.6, 2.5, 3.5, 0.4); for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) b(-A, -A + 0.12, 1.0 + j * 0.34, 1.3 + j * 0.34, 5.6 + i * 0.5, 6.05 + i * 0.5, (i + j) % 2 ? 0x9aa6ad : 0xaab5bb);
  if (L) for (const [a, c] of [[-4.9, 0.8], [4.9, 0.8], [-4.9, 7.5], [2.6, 7.5]]) { const p = P(a, c), R = sorteio(a * 100 + c | 0); L.tubo(p.x, p.z, Y0, Y0 + 0.5, 0.2, 0.27, cor(0x3a4147), 9); L.moita(p.x, Y0 + 1.05, p.z, 0.45, cor(0x4f8f3a), R, 1.4); } return C;
}
/** 5º andar: corredor + apartamento 52 (a frente dá para o jardim) */
const APTO = { a: 5, a0: 0.15, a1: 10.9, b1: 6.05 };
function andar5(L) {
  const b = cx(L, Y5), C = [], s = (a0, a1, b0, b1, h = 3) => C.push({ ...F.ret(a0, a1, b0, b1), maxY: Y5 + h }), A = 10.95, { a: pa, a0, a1, b1 } = APTO, cr = 0xefe6d6;
  // corredor
  b(-A, A, -0.02, 0, b1, 8, 0x9c8a72); b(-A, A, 0, 0.012, 6.5, 7.6, 0x7a3b3b); b(-A, A, H - 0.02, H, 0.2, 8, 0xfbf7ef); b(-A, A, 0, H, 8, 8.05, cr); b(-A - 0.02, -A, 0, H, b1, 8, cr); b(A, A + 0.02, 0, H, b1, 8, cr); elevadores(b, 8); for (let a = -9; a <= 9; a += 3.6) b(a - 0.5, a + 0.5, H - 0.05, H - 0.02, 6.95, 7.15, cor(0xfff6dc, 1.3));
  b(-A, pa - 0.5, 0, H, b1 - 0.1, b1, cr); b(pa + 0.5, A, 0, H, b1 - 0.1, b1, cr); b(pa - 0.5, pa + 0.5, 2.2, H, b1 - 0.1, b1, cr); s(-A, pa - 0.5, b1 - 0.1, b1); s(pa + 0.5, A, b1 - 0.1, b1); s(-A, a0, 0, b1);
  for (const [a, bb, k] of [[-6, b1, 1], [-7, 8, -1], [7, 8, -1]]) { const z0 = k > 0 ? bb : bb - 0.05, z1 = k > 0 ? bb + 0.05 : bb; b(a - 0.55, a + 0.55, 0, 2.25, z0, z1, 0xffffff); b(a - 0.47, a + 0.47, 0, 2.17, k > 0 ? z1 : z0 - 0.02, k > 0 ? z1 + 0.02 : z0, 0x7a4a2c); b(a - 0.35, a + 0.35, 0, 0.02, k > 0 ? 6.12 : 7.45, k > 0 ? 6.5 : 7.85, 0x4b4a55); }
  for (const q of [-1, 1]) b(pa + q * 0.54 - 0.05, pa + q * 0.54 + 0.05, 0, 2.27, b1 - 0.13, b1 + 0.04, 0xffffff); b(pa - 0.59, pa + 0.59, 2.2, 2.28, b1 - 0.13, b1 + 0.04, 0xffffff); b(pa - 0.4, pa + 0.4, 0.012, 0.03, 6.15, 6.55, 0xc9653f);
  // apartamento da Dona Neide
  const p1 = 0xf6dfc8, p2 = 0xd7e6d8; for (let i = 0; i < 24; i++) b(a0 + (a1 - a0) * i / 24, a0 + (a1 - a0) * (i + 1) / 24, -0.02, 0, 0.2, b1 - 0.1, cor(0xb98556, 0.92 + 0.14 * ((i * 7) % 5) / 5)); b(a0 - 0.02, a0, 0, H, 0.2, b1 - 0.1, p1); b(a1, a1 + 0.02, 0, H, 0.2, b1 - 0.1, p2); b(a0, 7, 0, H, 0.18, 0.2, p1); b(7, a1, 0, H, 0.18, 0.2, p2); b(a0, pa - 0.5, 0, H, b1 - 0.12, b1 - 0.1, p1); b(pa + 0.5, a1, 0, H, b1 - 0.12, b1 - 0.1, p1);
  b(6.95, 7.05, 0, H, 0.2, 2.6, p2); b(6.95, 7.05, 0, H, 3.6, b1 - 0.1, p2); b(6.95, 7.05, 2.2, H, 2.6, 3.6, p2); s(6.95, 7.05, 0.2, 2.6); s(6.95, 7.05, 3.6, b1 - 0.1);
  const jan = (u, v, k) => { b(u - 0.08, v + 0.08, 0.5, 2.5, 0.2, 0.24, 0xffffff); b(u, v, 0.58, 2.42, 0.24, 0.26, 0xc6e6fa); b(u, v, 0.58, 1.05, 0.26, 0.262, 0x8fb56f); for (let x = u; x < v; x += 0.95) b(x + 0.4, x + 0.55, 0.58, 1.05 + 0.5 * ((x * 13) % 1), 0.262, 0.264, [0xd9c0a0, 0xc98a6f, 0xb5c3cd][Math.floor(x * 7) % 3]); b((u + v) / 2 - 0.03, (u + v) / 2 + 0.03, 0.58, 2.42, 0.26, 0.28, 0xffffff); for (const [x, w] of [[u - 0.3, 0.42], [v - 0.12, 0.42]]) b(x, x + w, 0.1, 2.6, 0.28, 0.36, k); }; jan(1.4, 4.4, 0xd98f7a); jan(8, 10, 0x9ab7a0);
  // sala: sofá, tapete, tevê, poltrona, estante, quadros; cozinha aberta
  b(1.4, 4.2, 0, 0.015, 1.2, 3.7, 0x8f3f4f); b(1.55, 4.05, 0.015, 0.02, 1.35, 3.55, 0xd9b98a); b(1.6, 3.9, 0.08, 0.42, 3.5, 4.3, 0x6f8f5b); b(1.6, 3.9, 0.42, 0.88, 4.08, 4.3, cor(0x6f8f5b, 0.88)); for (const a of [1.6, 3.7]) b(a, a + 0.2, 0.42, 0.62, 3.5, 4.3, cor(0x6f8f5b, 0.8)); for (const [a, c] of [[1.95, 0xf2c14e], [3.1, 0xc7603f]]) b(a, a + 0.42, 0.42, 0.78, 3.9, 4.06, c); s(1.6, 3.9, 3.5, 4.3, 0.9);
  b(1.9, 3.7, 0.05, 0.5, 0.45, 0.85, 0x7a5233); s(1.9, 3.7, 0.4, 0.85, 0.5); b(a0, a0 + 0.35, 0, 2.0, 1.0, 3.0, 0x7a5233); if (L) { const R = sorteio(52); for (let j = 0; j < 4; j++) for (let x = 1.08; x < 2.9;) { const w = 0.05 + R() * 0.08; b(a0 + 0.1, a0 + 0.37, 0.12 + j * 0.47, 0.34 + j * 0.47 + R() * 0.1, x, x + w, [0xa33b32, 0x2f5f86, 0x3f7350, 0xd8a83c, 0xe8e0d0][Math.floor(R() * 5)]); x += w + 0.01; } } s(a0, a0 + 0.35, 1, 3, 2);
  for (const [a, c, k] of [[1.2, 5.93, 0xe07a4f], [2.4, 5.93, 0x3f8f9f], [3.5, 5.93, 0xe3b23c]]) { b(a - 0.35, a + 0.35, 1.3, 1.9, c - 0.03, c, 0x4a3526); b(a - 0.28, a + 0.28, 1.36, 1.84, c - 0.04, c - 0.03, k); }
  b(6.3, 6.95, 0, 0.88, 3.8, 5.9, 0xf2efe8); b(6.27, 6.95, 0.88, 0.93, 3.8, 5.9, 0x5a4636); s(6.27, 6.95, 3.8, 5.9, 0.95); b(6.6, 6.95, 1.5, 2.2, 3.9, 5.85, 0x3f7f73); b(6.35, 6.8, 0.93, 0.95, 4.2, 4.8, 0x15181c); if (L) { const p = P(6.55, 4.5); L.tubo(p.x, p.z, Y5 + 0.95, Y5 + 1.13, 0.1, 0.12, cor(0xb8432f), 10); } b(5.2, 6.1, 0.7, 0.75, 1.0, 2.2, 0x7a5233); b(5.58, 5.72, 0, 0.7, 1.52, 1.68, 0x5f4029); s(5.2, 6.1, 1, 2.2, 0.8);
  // quarto
  b(9.1, 10.85, 0.1, 0.38, 3.6, 5.8, 0x7a5233); b(9.14, 10.8, 0.38, 0.6, 3.65, 5.75, 0xf6f3ec); b(9.12, 10.83, 0.4, 0.63, 3.62, 5.0, 0xb06fa0); for (const a of [9.25, 10.05]) b(a, a + 0.65, 0.6, 0.72, 5.2, 5.65, 0xffffff); s(9.1, 10.85, 3.6, 5.8, 0.7); b(7.05, 7.6, 0, 2.1, 4.2, 5.9, 0x7a5233); s(7.05, 7.6, 4.2, 5.9, 2.1);
  if (L) for (const [a, c] of [[3, 2.6], [5.6, 4], [9, 2.6]]) { const p = P(a, c); L.tubo(p.x, p.z, Y5 + H - 0.1, Y5 + H - 0.03, 0.22, 0.22, cor(0xfff3cf, 1.25), 12); L.tubo(p.x, p.z, Y5 + H - 0.101, Y5 + H - 0.1, 0.2, 0, cor(0xfff3cf, 1.25), 12); } return C;
}

const placa = (txt, w, h, fundo, letra, px = 512) => { const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * h / w); const g = c.getContext('2d'); g.fillStyle = fundo; g.fillRect(0, 0, c.width, c.height); g.fillStyle = letra; g.textAlign = 'center'; g.textBaseline = 'middle'; let t = c.height * 0.62; g.font = `800 ${t}px Arial`; const k = (c.width * 0.9) / g.measureText(txt).width; if (k < 1) g.font = `800 ${t * k}px Arial`; g.fillText(txt, c.width / 2, c.height * 0.53); const x = new THREE.CanvasTexture(c); x.colorSpace = THREE.SRGBColorSpace; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: x })); };

export class Condominio {
  /** ctx: { scene, camera, jogador, som, toast, irPara(pos, plataforma), comFade(f), ehPolicia(), travar(v), noVeiculo(), aoResolver() } */
  constructor(ctx) {
    Object.assign(this, ctx); this.g = new THREE.Group(); this.g.name = 'Condominio'; this.scene.add(this.g); this.etapa = 'espera'; this.falas = []; this.t = 0; this.dentro = null; this.portaAberta = 0; this.fila = []; this.visitas = 0;
    this.zona = { ...F.ret(-5.6, 5.6, 0.2, 8), y: Y0, teto: Y0 + H, interior: true, camDistMax: 3.6 };
    this.obst = andar5(null); this.obstPorta = { ...F.ret(APTO.a - 0.5, APTO.a + 0.5, APTO.b1 - 0.1, APTO.b1) }; const r = F.ret(-10.95, 10.95, 0.2, 8);
    this.andar = { ...r, y: Y5, teto: Y5 + H, interior: true, camDistMax: 3.0, obst: [...this.obst, this.obstPorta], id: 'condominio5' };
    const p = placa('VISTA HRYZ', 6.4, 0.66, '#3a4654', '#ffe9b8'); p.position.set(72, BASE + 4.05, 233.98); this.g.add(p); const q = placa('VISTA HRYZ', 6.4, 0.66, '#3a4654', '#ffe9b8'); q.position.set(72, BASE + 4.05, 233.12); q.rotation.y = Math.PI; this.g.add(q);
  }
  _montar() {
    if (this.pronto) return; this.pronto = true; const mat = new THREE.MeshBasicMaterial({ vertexColors: true });
    const T = new LoteInterno(); portaria(T); this.gT = new THREE.Group(); this.gT.add(new THREE.Mesh(T.geometria(), mat)); const A = new LoteInterno(); andar5(A); this.gA = new THREE.Group(); this.gA.add(new THREE.Mesh(A.geometria(), mat)); this.gA.visible = false; this.g.add(this.gT, this.gA);
    const pos = (m, a, bb, y, dentro = true) => { const p = P(a, bb); m.position.set(p.x, y, p.z); m.rotation.y = dentro ? 0 : Math.PI; return m; };
    this.gT.add(pos(placa('CONDOMÍNIO VISTA HRYZ', 3.4, 0.36, '#8f5f36', '#ffe9b8'), 0, 7.94, Y0 + 2.75), pos(placa('PORTARIA', 1.2, 0.24, '#7a4f30', '#fff6e0', 256), 4.1, 4.94, Y0 + 0.7));
    for (const [n, a, bb, d] of [['51', -6, 6.13, false], ['52', APTO.a, 6.1, false], ['53', -7, 7.92, true], ['54', 7, 7.92, true]]) this.gA.add(pos(placa(n, 0.26, 0.15, '#2b3136', '#ffd98a', 128), a, bb, Y5 + (n === '52' ? 2.42 : 1.75), d)); this.gA.add(pos(placa('5º ANDAR', 1.0, 0.24, '#8f5f36', '#ffe9b8', 256), 0, 7.94, Y5 + 1.75));
    // porta do 52 (gira pela dobradiça), folha da entrada do prédio e a tevê da sala
    const L = new Lote(), w = cor(0x8f4f35); L.caixa(0, 1, 0.01, 2.19, -0.03, 0.03, w, false); for (const [a, c] of [[0.2, 1.0], [1.15, 2.05]]) for (const k of [-1, 1]) L.caixa(0.14, 0.86, a, c, k > 0 ? 0.03 : -0.045, k > 0 ? 0.045 : -0.03, cor(0x7a4029), false); for (const k of [-1, 1]) L.caixa(0.86, 0.93, 1.0, 1.12, k > 0 ? 0.03 : -0.09, k > 0 ? 0.09 : -0.03, cor(0xf2c65a), false);
    this.folha = new THREE.Mesh(L.geometria(), mat); const d = P(APTO.a - 0.5, APTO.b1 - 0.05); this.folha.position.set(d.x, Y5, d.z); this.gA.add(this.folha);
    const c = document.createElement('canvas'); c.width = 256; c.height = 144; this.tv = { g: c.getContext('2d'), tex: new THREE.CanvasTexture(c), on: true, t: 0 }; this.tv.tex.colorSpace = THREE.SRGBColorSpace; const caixaTv = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.0, 0.07), new THREE.MeshBasicMaterial({ color: 0x121418 })), tela = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.9), new THREE.MeshBasicMaterial({ map: this.tv.tex })); const q = P(2.8, 0.62); caixaTv.position.set(q.x, Y5 + 1.03, q.z); tela.position.set(q.x, Y5 + 1.03, q.z - 0.04); tela.rotation.y = Math.PI; this.gA.add(caixaTv, tela); this._tela();
    this._gente();
  }
  async _gente() {
    const um = async (arq, acoes) => { const p = await Personagem.carregar(`./videos/biblioteca3d/personagens/elenco/${arq}.glb`); try { await instalarAnimacoesUniversal(p, { preCarregar: acoes }); } catch (_) {} p.obj.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = false; }); p.piscarAuto(true); this.g.add(p.obj); return { p, obj: p.obj, x: 0, y: Y0, z: 0, ry: 0, rota: [], acao: '' }; };
    try { this.sindico = await um('terno2', ['ParadoPro', 'AndarPro', 'ConversarEmPe']); const a = P(1.7, 3.6); this._por(this.sindico, a.x, Y0, a.z, 0); } catch (e) { console.warn('síndico', e); }
    try { this.neide = await um('velha', ['ParadoPro', 'AndarPro', 'ConversarEmPe']); const a = P(4.6, 4.4); this._por(this.neide, a.x, Y5, a.z, Math.PI); this.neide.obj.visible = false; } catch (e) { console.warn('Dona Neide', e); }
  }
  _por(n, x, y, z, ry) { Object.assign(n, { x, y, z, ry: ry ?? n.ry, rota: [] }); n.obj.position.set(x, y, z); n.obj.rotation.y = n.ry; this._acao(n, 'ParadoPro'); }
  _acao(n, a) { if (n.acao !== a) { n.acao = a; try { n.p.tocar(a, 0.25); } catch (_) { n.p.tocar('ParadoPro'); } } }
  _tela() { const { g, tex, on } = this.tv, t = this.tv.t; if (!on) { g.fillStyle = '#0a0c10'; g.fillRect(0, 0, 256, 144); } else { const k = Math.floor(t / 2.4) % 3; g.fillStyle = ['#7b2f4f', '#23546b', '#6b4b1f'][k]; g.fillRect(0, 0, 256, 144); g.fillStyle = '#f4d6bd'; for (const [x, r] of [[88, 24], [168, 21]]) { g.beginPath(); g.arc(x + Math.sin(t * 5 + x) * 3, 66, r, 0, 7); g.fill(); g.fillRect(x - r * 1.2, 92, r * 2.4, 60); } g.fillStyle = '#c9252f'; g.fillRect(0, 118, 256, 26); g.fillStyle = '#fff'; g.font = '800 17px Arial'; g.textAlign = 'center'; g.fillText('NOVELA DAS SETE', 128, 137); } tex.needsUpdate = true; }
  /** fala em balão sobre a cabeça */
  falar(quem, nome, txt, dur) { const el = document.getElementById('baloes-missao'); if (!el || !quem) return; for (const f of this.falas) if (f.quem === quem) f.vida = 0; const d = document.createElement('div'); d.className = 'balao b-policia'; d.innerHTML = '<span class="b-nome"></span><span class="b-txt"></span>'; d.querySelector('.b-nome').textContent = nome; el.appendChild(d); this.falas.push({ quem, el: d, txt, t: 0, vida: dur ?? Math.max(2.6, txt.length * 0.065) }); }
  _balões(dt) { const v = Condominio.v; this.falas = this.falas.filter(f => { f.t += dt; f.vida -= dt; if (f.vida <= 0) { f.el.remove(); return false; } f.el.querySelector('.b-txt').textContent = f.txt.slice(0, Math.floor(f.t * 34)); v.set(f.quem.x, f.quem.y + 2.02, f.quem.z).project(this.camera); const on = v.z < 1 && Math.abs(v.x) < 1.1 && Math.abs(v.y) < 1.2; f.el.style.opacity = on ? 1 : 0; if (on) f.el.style.transform = `translate(${Math.max(140, Math.min(innerWidth - 140, (v.x * 0.5 + 0.5) * innerWidth)).toFixed(0)}px, ${Math.max(innerHeight * 0.36, (-v.y * 0.5 + 0.5) * innerHeight).toFixed(0)}px) translate(-50%, -100%)`; return true; }); }
  static v = new THREE.Vector3();
  /** roteiro: lista de [espera em segundos, função] */
  _cena(...passos) { this.fila = passos.map(([t, f]) => ({ t, f })); }
  _S(t, d) { this.falar(this.sindico, 'Seu Osvaldo · síndico', t, d); } _N(t, d) { this.falar(this.neide, 'Dona Neide · 52', t, d); }
  get noAndar() { return this.jogador.plataforma === this.andar; }
  _rota(n, ...ps) { n.rota = ps.map(([a, b]) => P(a, b)); }
  /** o que a tecla E faz aqui (ou null) */
  interacao() {
    const j = this.jogador; if (!this.pronto || this.noVeiculo() || (j.plataforma && !this.noAndar)) return null; const n = this.sindico, perto = (a, b, r) => { const p = P(a, b); return Math.hypot(j.x - p.x, j.z - p.z) < r; };
    if (this.noAndar) {
      if (this.etapa === 'tv' && perto(2.8, 1.5, 1.7)) return { texto: '[E] Abaixar a tevê', fazer: () => this._baixarTv() };
      if (this.etapa === 'tv' && this.neide && Math.hypot(j.x - this.neide.x, j.z - this.neide.z) < 1.9) return { texto: '[E] Falar com a Dona Neide', fazer: () => { this._N('Hein? Fala mais alto, que a novela está boa demais!'); } };
      if (perto(0, 7.4, 1.7)) return { texto: '[E] Elevador: descer para a portaria', fazer: () => this._descer() }; return null;
    }
    if (n && this.etapa === 'espera' && Math.hypot(j.x - n.x, j.z - n.z) < 2.5) return { texto: '[E] Falar com o síndico', fazer: () => this._comecar() };
    if (perto(0, 7.2, 2.0)) return { texto: this.etapa === 'elevador' ? '[E] Subir com o síndico' : '[E] Elevador: 5º andar', fazer: () => this._subir() }; return null;
  }
  _comecar() {
    this.etapa = 'conversa'; const pol = this.ehPolicia();
    if (pol) this._cena([0, () => this._S('Que bom que a polícia chegou! A vizinhança ouviu gritos no apartamento 52.')], [4.6, () => this._S('Eu sou o síndico, o Osvaldo. Faço questão de acompanhar até a porta.')], [4.4, () => { this._S('Por aqui, o elevador é logo ali.', 3); this._irElevador(); }]);
    else this._cena([0, () => this._S('Opa, tudo bem? Eu sou o Osvaldo, o síndico daqui.')], [3.4, () => this._S('A Dona Neide do 52 adora uma visita. Eu levo você até lá!')], [4, () => this._irElevador()]);
  }
  _irElevador() { this.etapa = 'elevador'; this._rota(this.sindico, [0.6, 5.8], [0.5, 7.1]); this.toast('🛗 Vá até o elevador e suba com o síndico.'); }
  _subir() {
    const junto = this.etapa === 'elevador'; this.som?.tocarBeep?.(); this.comFade(() => {
      this.gA.visible = true; const p = P(-0.3, 7.2); this.irPara({ x: p.x, z: p.z, ry: Math.PI / 2 }, this.andar); if (this.neide) this.neide.obj.visible = true;
      if (junto && this.sindico) { const s = P(1.2, 7.1); this._por(this.sindico, s.x, Y5, s.z, Math.PI / 2); this.etapa = 'corredor'; this._rota(this.sindico, [3, 6.95], [5.75, 6.75]); this._cena([0.6, () => this._S('É no fim deste lado, o 52. Venha comigo.')]); }
    });
  }
  _descer() { this.som?.tocarBeep?.(); this.comFade(() => { const p = P(0, 6.8); this.irPara({ x: p.x, z: p.z, ry: 0 }, null); this.gA.visible = false; if (this.neide) this.neide.obj.visible = false; if (this.sindico) { const s = P(1.7, 3.6); this._por(this.sindico, s.x, Y0, s.z, 0); } this._zerar(); }); }
  /** volta tudo ao começo (saiu do prédio, trocou de fase...) */
  _zerar() { this.etapa = 'espera'; this.fila = []; this.abrir = false; this.portaAberta = 0; this.folha.rotation.y = 0; if (!this.andar.obst.includes(this.obstPorta)) this.andar.obst.push(this.obstPorta); this.tv.on = true; if (this.neide) { const a = P(4.6, 4.4); this._por(this.neide, a.x, Y5, a.z, Math.PI); } }
  _bater() {
    this.etapa = 'batendo'; const s = this.sindico, pol = this.ehPolicia(); s.ry = Math.PI; const toc = () => this._toc(); s.olha = P(APTO.a, 5.5); 
    this._cena([0.5, toc], [0.28, toc], [0.28, toc], [0.7, () => this._S(pol ? 'Dona Neide? É o síndico. A polícia está aqui comigo, pode abrir?' : 'Dona Neide? É o Osvaldo! Trouxe uma visita.')], [4.2, () => this._N('Já vai, já vai! Um minutinho…', 2.4)], [2.4, () => { this.abrir = true; this.som?.tocarPorta?.(true); this.andar.obst.splice(this.andar.obst.indexOf(this.obstPorta), 1); this._rota(this.neide, [5.0, 5.3]); }],
      [1.6, () => this._N(pol ? 'Gritos? Ah, minha gente! É a novela. Eu escuto no volume máximo!' : 'Que alegria! Pode entrar, só não repara na tevê alta.')], [4.8, () => { this._rota(this.neide, [4.4, 3.2]); this._S(pol ? 'Ufa! Pode entrar e conferir. Se der, abaixe essa tevê, por favor.' : 'Fique à vontade. Aproveita e abaixa essa tevê, por favor!'); }], [1, () => { this.etapa = 'tv'; this.toast('📺 Entre no apartamento 52 e abaixe a tevê.'); }]);
  }
  _baixarTv() {
    this.tv.on = false; this._tela(); this.som?.tocarBeep?.(); this.etapa = 'fim'; const pol = this.ehPolicia();
    this._cena([0.4, () => this._N(pol ? 'Pronto, agora eu escuto vocês! Desculpa o susto. Aceita um café?' : 'Ah, agora sim dá para conversar! Aceita um café?')], [4.8, () => this._S(pol ? 'Chamado resolvido, e com educação. O condomínio agradece!' : 'Obrigado pela visita. Volte sempre ao Vista HRYZ!')], [2.2, () => { this.visitas++; this.toast(pol ? '✅ Chamado do 52 resolvido!' : '✅ Visita concluída!'); this.aoResolver?.(pol); }]);
  }
  _toc() { const c = this.som?.ctx; if (!c || this.som.mudo) return; const t = c.currentTime, o = c.createOscillator(), g = c.createGain(); o.type = 'triangle'; o.frequency.setValueAtTime(190, t); o.frequency.exponentialRampToValueAtTime(85, t + 0.07); g.gain.setValueAtTime(0.5, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.12); o.connect(g).connect(c.destination); o.start(t); o.stop(t + 0.13); }
  _andar(n, dt) {
    const j = this.jogador; let vel = 0; if (n.rota.length && !(n === this.sindico && this.etapa === 'corredor' && Math.hypot(j.x - n.x, j.z - n.z) > 5.5)) { const q = n.rota[0], dx = q.x - n.x, dz = q.z - n.z, d = Math.hypot(dx, dz), v = 1.55 * dt; if (d <= v) { n.x = q.x; n.z = q.z; n.rota.shift(); if (!n.rota.length) n.chegou?.(); } else { n.x += dx / d * v; n.z += dz / d * v; n.alvo = Math.atan2(dx, dz); } vel = 1; }
    else { const o = n.olha || j; if (Math.hypot(o.x - n.x, o.z - n.z) < 7) n.alvo = Math.atan2(o.x - n.x, o.z - n.z); }
    if (n.alvo !== undefined) { let k = n.alvo - n.ry; k = Math.atan2(Math.sin(k), Math.cos(k)); n.ry += k * Math.min(1, dt * 7); } n.obj.position.set(n.x, n.y, n.z); n.obj.rotation.y = n.ry; this._acao(n, vel ? 'AndarPro' : this.falas.some(f => f.quem === n) ? 'ConversarEmPe' : 'ParadoPro'); if (n.obj.visible) n.p.atualizar(dt);
  }
  atualizar(dt, ativo = true) {
    const j = this.jogador, d = Math.hypot(j.x - X, j.z - ZF), perto = ativo && d < 62; if (perto && !this.pronto) this._montar(); this.g.visible = perto || (ativo && this.noAndar); if (!this.pronto) return; if (!perto) { if (this.falas.length) { for (const f of this.falas) f.el.remove(); this.falas = []; } if (this.etapa !== 'espera') { this._zerar(); if (this.sindico) { const s = P(1.7, 3.6); this._por(this.sindico, s.x, Y0, s.z, 0); } } return; }
    if (!this.noAndar) this.gT.visible = d < 45; else this.gT.visible = false;
    if (this.fila.length) { const f = this.fila[0]; f.t -= dt; if (f.t <= 0) { this.fila.shift(); f.f(); } }
    if (this.sindico) { this.sindico.olha = this.etapa === 'batendo' && !this.abrir ? P(APTO.a, 5.5) : null; this._andar(this.sindico, dt); this.sindico.obj.visible = this.noAndar ? this.sindico.y > 5 : this.sindico.y < 5 && d < 40; if (this.etapa === 'corredor' && !this.sindico.rota.length && Math.hypot(j.x - this.sindico.x, j.z - this.sindico.z) < 4.5) this._bater(); }
    if (this.neide && this.noAndar) this._andar(this.neide, dt); if (this.abrir && this.portaAberta < 1) { this.portaAberta = Math.min(1, this.portaAberta + dt * 1.8); const u = this.portaAberta; this.folha.rotation.y = -1.6 * u * u * (3 - 2 * u); }
    if (this.noAndar && this.tv.on) { this.tv.t += dt; if ((this._tt = (this._tt || 0) + dt) > 0.12) { this._tt = 0; this._tela(); } } this._balões(dt);
  }
  /** ponto do mapa e do GPS enquanto o chamado está aberto */
  get alvo() { return CONDO.portao; }
}
