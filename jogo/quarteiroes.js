// QUARTEIRÕES da cidade nova: prédios montados por código com o atlas de fachadas (videos/biblioteca3d/cidade_nova/fachadas.py).
// Cada vão (3,2 m) de cada andar é 1 quadrado com a foto da fachada; sacadas, cornijas, platibandas e o topo são volumes de verdade.
// O colisor é a planta exata do prédio, então ninguém bate no ar.
import * as THREE from 'three';

export const VAO = 3.2;
const CEL = 1 / 8, INS = 2.5 / 4096;
export const ESTILOS = [
  { id: 'deco', cor: 0xecd9b0, det: 0xfbf3df, ferro: 0x4d6f61, toldo: 0xb8432f, tons: [0xffffff, 0xffe9e2, 0xeaf3e6], topo: 'caixa' },
  { id: 'vidro', cor: 0x3c4a58, det: 0xcfd6da, ferro: 0x2b333b, toldo: 0x2b333b, tons: [0xffffff, 0xe6fff8, 0xfff2e2], topo: 'maquinas' },
  { id: 'tijolo', cor: 0x9a5239, det: 0xd8c9ae, ferro: 0x22282b, toldo: 0x1f3d36, tons: [0xffffff, 0xfff0d8, 0xe9e2e2], topo: 'caixa' },
  { id: 'branco', cor: 0xf1efe8, det: 0xb07a48, ferro: 0x33383b, toldo: 0x2f6d57, tons: [0xffffff, 0xf3f8ff, 0xfff6ea], topo: 'jardim' },
  { id: 'colonial', cor: 0x5f9cc4, det: 0xfffaf0, ferro: 0x1f4f86, toldo: 0xd2688c, tons: [0xffffff, 0xf4fff4, 0xfff0f6], topo: 'telha' },
  { id: 'concreto', cor: 0xb7b4ac, det: 0x9d9a92, ferro: 0x2c2f31, toldo: 0x1e1e22, tons: [0xffffff, 0xfff4e4, 0xe8f0f4], topo: 'jardim' },
  { id: 'terracota', cor: 0xd98155, det: 0xf6e3c4, ferro: 0x6b3f2a, toldo: 0x4f8a36, tons: [0xffffff, 0xfff0c8, 0xffe4e0], topo: 'telha' },
  { id: 'pedra', cor: 0xcfc3ab, det: 0xece4d2, ferro: 0x3a4654, toldo: 0x1d6b4b, tons: [0xffffff, 0xf0f4ff, 0xfff4e6], topo: 'maquinas' },
];
export const sorteio = s => () => ((s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x6D2B79F5 | 0, (s ^ (s >>> 13)) >>> 0) / 4294967296);

/** junta quadrados e caixas numa geometria só: posição, normal, uv e cor */
export class Lote {
  /** separa = true: miudezas (grades, vasos, flores) vão para this.fino, que o jogo só mostra de perto */
  constructor(separa = false) { this.p = []; this.n = []; this.u = []; this.c = []; this.fino = separa ? new Lote() : null; this.folhas = null; this.copa = null; }
  tri(a, b, c, nx, ny, nz, cor) { for (const k of [a, b, c]) { this.p.push(k[0], k[1], k[2]); this.n.push(nx, ny, nz); this.c.push(cor.r, cor.g, cor.b); this.u.push(0, 0); } }
  quad(a, b, c, d, nx, ny, nz, uv, cor) {
    for (const k of [a, b, c, a, c, d]) { this.p.push(k[0], k[1], k[2]); this.n.push(nx, ny, nz); this.c.push(cor.r, cor.g, cor.b); }
    const [u0, v0, u1, v1] = uv; this.u.push(u0, v1, u1, v1, u1, v0, u0, v1, u1, v0, u0, v0);
  }
  caixa(x0, x1, y0, y1, z0, z1, cor, semBase = true) {
    if (this.fino) { const d = [x1 - x0, y1 - y0, z1 - z0].map(Math.abs).sort((a, b) => a - b); if (d[1] < 0.13 || (d[2] < 0.8 && d[1] < 0.5)) return this.fino.caixa(x0, x1, y0, y1, z0, z1, cor, semBase); }
    const o = [0, 0, 0, 0], A = [x0, y0, z1], B = [x1, y0, z1], C = [x1, y1, z1], D = [x0, y1, z1], E = [x1, y0, z0], F = [x0, y0, z0], G = [x0, y1, z0], H = [x1, y1, z0];
    this.quad(A, B, C, D, 0, 0, 1, o, cor); this.quad(E, F, G, H, 0, 0, -1, o, cor); this.quad(B, E, H, C, 1, 0, 0, o, cor); this.quad(F, A, D, G, -1, 0, 0, o, cor); this.quad(D, C, H, G, 0, 1, 0, o, cor); if (!semBase) this.quad(F, E, B, A, 0, -1, 0, o, cor);
  }
  /** cilindro em pé (vasos, caixas-d'água, troncos) */
  tubo(x, z, y0, y1, r0, r1, cor, n = 10) {
    if (this.fino && Math.max(r0, r1) < 0.25 && y1 - y0 < 1.5 && y1 - y0 > 0.03) return this.fino.tubo(x, z, y0, y1, r0, r1, cor, n);
    const o = [0, 0, 0, 0]; for (let i = 0; i < n; i++) { const a = i / n * 6.2832, b = (i + 1) / n * 6.2832, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), m = (a + b) / 2;
      this.quad([x + cb * r0, y0, z + sb * r0], [x + ca * r0, y0, z + sa * r0], [x + ca * r1, y1, z + sa * r1], [x + cb * r1, y1, z + sb * r1], Math.cos(m), 0, Math.sin(m), o, cor); if (r1 > 0.04) this.tri([x, y1, z], [x + cb * r1, y1, z + sb * r1], [x + ca * r1, y1, z + sa * r1], 0, 1, 0, cor); }
  }
  /** moita/copa irregular */
  moita(x, y, z, r, cor, rnd, ach = 0.8) {
    if (this.fino && r < 0.46) return this.fino.moita(x, y, z, r, cor, rnd, ach);
    const g = new THREE.IcosahedronGeometry(1, r < 0.44 ? 0 : 1).toNonIndexed(), p = g.attributes.position, h = new Map(), o = [0, 0, 0, 0], v = [];
    for (let i = 0; i < p.count; i++) { const k = `${p.getX(i).toFixed(2)},${p.getY(i).toFixed(2)},${p.getZ(i).toFixed(2)}`; let f = h.get(k); if (!f) h.set(k, f = 0.86 + rnd() * 0.3); v.push([p.getX(i) * f, p.getY(i) * f, p.getZ(i) * f]); }
    const m = r, K = r < 6 ? (this.copa ??= new Lote()) : this; if (r < 6) copaDeFolhas(this.folhas ??= new Lote(), x, y, z, r, cor, ach);     // o miolo vai à parte: no visual de cinema ele encolhe (uv.x) e escurece, e as folhas ficam por fora
    const c = new THREE.Color(); for (let i = 0; i < v.length; i += 3) for (let j = 0; j < 3; j++) { const q = v[i + j], l = Math.hypot(...q) || 1; K.p.push(x + q[0] * r, y + q[1] * r * ach, z + q[2] * r); K.n.push(q[0] / l, q[1] / l, q[2] / l); c.copy(cor).multiplyScalar(0.72 + 0.34 * (q[1] * 0.5 + 0.5)); K.c.push(c.r, c.g, c.b); K.u.push(m * .42, 0); }
    g.dispose();
  }
  geometria() { const g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', this.p, 3], ['normal', this.n, 3], ['uv', this.u, 2], ['color', this.c, 3]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); return g; }
  get vazio() { return !this.p.length; }
}
let sf = 1; const aF = () => { sf = (sf * 16807) % 2147483647; return sf / 2147483647; };        // sorteio próprio: não mexe na posição de nada da cidade
/** um cartão com tufo de folhas (jogo/cidade_nova/ramos.webp, 2 x 2 tufos). p: centro; n: lado de fora da copa (a luz é a da copa inteira, por isso não aparece "papel") */
export function cartaoFolha(L, p, n, t, cor, k = 1) {
  const a = aF() * 6.28, e = aF() * 1.1 - .2, f = new THREE.Vector3(n.x + (aF() - .5) * 1.5, n.y * .7 + (aF() - .5) * 1.0, n.z + (aF() - .5) * 1.5).normalize(), u = new THREE.Vector3(Math.cos(a), e, Math.sin(a)).cross(f).normalize(), v = new THREE.Vector3().crossVectors(f, u), q = Math.floor(aF() * 4), u0 = (q & 1) * .5 + .004, v0 = (q >> 1) * .5 + .004, d = .492, h = t / 2;
  const P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => { const w = [p.x + (u.x * i + v.x * j) * h, p.y + (u.y * i + v.y * j) * h, p.z + (u.z * i + v.z * j) * h], m = new THREE.Vector3(n.x + (u.x * i + v.x * j) * .35, n.y + .25 + (u.y * i + v.y * j) * .35, n.z + (u.z * i + v.z * j) * .35).normalize(); return { w, m, t: [u0 + (i + 1) / 2 * d, v0 + (j + 1) / 2 * d], c: k * (.80 + .30 * (n.y * .5 + .5) + (aF() - .5) * .08) }; });
  for (const i of [0, 1, 2, 0, 2, 3]) { const c = P[i]; L.p.push(...c.w); L.n.push(c.m.x, c.m.y, c.m.z); L.u.push(...c.t); L.c.push(cor.r * c.c, cor.g * c.c, cor.b * c.c); }
}
function copaDeFolhas(L, x, y, z, r, cor, ach) {
  const N = r < .2 ? 3 : r < .46 ? 8 : r < 1 ? 15 : 24, n = new THREE.Vector3(), p = new THREE.Vector3(); for (let i = 0; i < N; i++) { const h = 1 - 1.75 * (i + .5) / N, a = i * 2.39996 + x * 3.1 + z, s = Math.sqrt(Math.max(0, 1 - h * h)); n.set(Math.cos(a) * s, h, Math.sin(a) * s); p.set(x + n.x * r * .80, y + n.y * r * ach * .80, z + n.z * r * .80); cartaoFolha(L, p, n, r * (N > 6 ? 1.12 : 1.35) * (.85 + aF() * .4), cor); }
}
/** cobre de folhas a copa de um modelo pronto (as árvores do kit) */
export function folhasNaCopa(geo, cor, porM2 = 1.5, tam = .95) {
  const g = geo.index ? geo.toNonIndexed() : geo, P = g.attributes.position, L = new Lote(), A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), n = new THREE.Vector3(), p = new THREE.Vector3(); let resto = .5;
  for (let i = 0; i < P.count; i += 3) { A.fromBufferAttribute(P, i); B.fromBufferAttribute(P, i + 1); C.fromBufferAttribute(P, i + 2); n.crossVectors(p.copy(B).sub(A), C.clone().sub(A)); const area = n.length() / 2; if (area < 1e-6) continue; n.normalize(); resto += area * porM2; while (resto >= 1) { resto--; let a = aF(), b = aF(); if (a + b > 1) { a = 1 - a; b = 1 - b; } p.copy(A).addScaledVector(B.clone().sub(A), a).addScaledVector(C.clone().sub(A), b).addScaledVector(n, .10); cartaoFolha(L, p, n, tam * (.8 + aF() * .5), cor); } }
  return L.geometria();
}
export const cor = (h, k = 1) => new THREE.Color(h).multiplyScalar(k);
export const uvCel = (est, col, v0 = 0, v1 = 1, u0 = 0, u1 = 1) => [(col + u0) * CEL + INS, (est + v0) * CEL + INS, (col + u1) * CEL - INS, (est + v1) * CEL - INS];

/**
 * Levanta um prédio. x, z: canto menor da planta; nx, nz: vãos em cada lado; andares; est: índice de ESTILOS.
 * rua: lados que dão para a rua, ex. 'S' ou 'SE' (S = +z, N = -z, E = +x, W = -x); porta: { lado, vao } da entrada; lojas: enche o térreo de lojas.
 * Devolve { fachada: Lote, volumes: Lote, colisor, topo, porta: { x, z, ang } }
 */
export function edificio({ x, z, nx, nz, andares, est, rua = 'S', porta = null, lojas = true, base = 0.15, semente = 1, tom = null, aberta = false, maquina = null, limpo = false, vaoX = VAO, vaoZ = VAO, telhado = true, sacadas = true }) {
  const E = ESTILOS[est], R = sorteio(semente * 7919 + est * 131 + 17), F = new Lote(), V = new Lote(true), W = nx * vaoX, D = nz * vaoZ, tinta = cor(tom ?? E.tons[Math.floor(R() * E.tons.length)]), det = cor(E.det), ferro = cor(E.ferro), H = andares * VAO, y0 = base, yT = base + H, PL = telhado && andares <= 5 && ESTILOS[est].topo === 'telha' ? 0.4 : 0.95;
  const lados = { S: { n: nx, o: [x, z + D], t: [1, 0], m: [0, 1], v: vaoX }, N: { n: nx, o: [x + W, z], t: [-1, 0], m: [0, -1], v: vaoX }, E: { n: nz, o: [x + W, z + D], t: [0, -1], m: [1, 0], v: vaoZ }, W: { n: nz, o: [x, z], t: [0, 1], m: [-1, 0], v: vaoZ } };
  porta ??= { lado: rua[0], vao: Math.floor(lados[rua[0]].n / 2) }; let portaPos = null;
  for (const [l, L] of Object.entries(lados)) {
    const VL = L.v || VAO, naRua = rua.includes(l), P = (s, y, f = 0) => [L.o[0] + L.t[0] * s + L.m[0] * f, y, L.o[1] + L.t[1] * s + L.m[1] * f];
    const cx = (s0, s1, y, h, f0, f1, c) => { const a = P(s0, y, f0), b = P(s1, y, f1); V.caixa(Math.min(a[0], b[0]), Math.max(a[0], b[0]), y, y + h, Math.min(a[2], b[2]), Math.max(a[2], b[2]), c, false); };
    const sac = new Set(); if (sacadas && naRua && est !== 1) for (let b = 0; b < L.n; b++) if ((est === 3 || est === 5 || est === 6 ? 0.42 : 0.24) > R() && !sac.has(b - 1)) sac.add(b);
    const cego = !naRua && R() < 0.35;
    for (let f = 0; f < andares; f++) for (let b = 0; b < L.n; b++) {
      let col; const y = y0 + f * VAO, ehPorta = f === 0 && l === porta.lado && b === porta.vao;
      if (ehPorta) { col = 6; const c = P((b + 0.5) * VL, 0, 0); portaPos = { x: c[0], z: c[2], nx: L.m[0], nz: L.m[1], ang: Math.atan2(L.m[0], L.m[1]) }; }
      else if (f === 0 && naRua && lojas) col = 5;
      else if (f === 0) col = naRua ? 1 : 4;
      else if (sac.has(b)) col = 3;
      else if (cego && (b % 2 === 0)) col = 4;
      else { const q = R(); col = est === 1 ? Math.floor(q * 3) : q < 0.42 ? 0 : q < 0.76 ? 1 : 2; }
      let linhaLoja = est; if (col === 5) { if (R() < 0.45) R(); const c = P((b + 0.5) * VL, 0, 0); linhaLoja = ((Math.round((c[0] + c[2]) / VAO) * 3 + Math.round((L.m[0] ? c[0] : c[2]) / 60)) % 8 + 8) % 8; }   // a vizinha nunca é a mesma loja
      if (ehPorta && aberta) {                                                     // vão livre de 1,5 x 2,4 m: parede dos dois lados e em cima, com batente
        const s = b * VL, g0 = VL / 2 - 0.75, g1 = VL / 2 + 0.75, pd = (a0, a1, h0, h1) => F.quad(P(s + a0, y + h0), P(s + a1, y + h0), P(s + a1, y + h1), P(s + a0, y + h1), L.m[0], 0, L.m[1], uvCel(est, 4, Math.max(h0 / VAO, 0.06), h1 / VAO, a0 / VL * 0.4, a1 / VL * 0.4), tinta);
        pd(0, g0, 0, VAO); pd(g1, VL, 0, VAO); pd(g0, g1, 2.4, VAO); cx(s + g0 - 0.16, s + g0, y, 2.4, -0.2, 0.07, det); cx(s + g1, s + g1 + 0.16, y, 2.4, -0.2, 0.07, det); cx(s + g0 - 0.2, s + g1 + 0.2, y + 2.4, 0.16, -0.2, 0.1, det); cx(s + g0, s + g1, y - 0.02, 0.05, -0.2, 0.3, det);
        continue;
      }
      F.quad(P(b * VL, y), P((b + 1) * VL, y), P((b + 1) * VL, y + VAO), P(b * VL, y + VAO), L.m[0], 0, L.m[1], uvCel(linhaLoja, col), col === 5 ? cor(0xffffff) : tinta);
      if (col === 3) {                                                             // sacada de verdade
        const s0 = b * VL + 0.12, s1 = (b + 1) * VL - 0.12, p = 1.15; cx(s0, s1, y - 0.12, 0.14, 0, p, det);
        if (est === 3 || est === 5) cx(s0, s1, y + 0.02, 0.92, p - 0.07, p, est === 3 ? cor(0xa9c4cf) : cor(E.cor)); else { cx(s0, s1, y + 0.92, 0.06, p - 0.06, p, ferro); for (let k = 0; k <= 8; k++) cx(s0 + (s1 - s0 - 0.03) * k / 8, s0 + (s1 - s0 - 0.03) * k / 8 + 0.03, y + 0.02, 0.9, p - 0.05, p - 0.02, ferro); }
        for (const s of [s0, s1 - 0.05]) cx(s, s + 0.05, y + 0.02, 0.92, 0, p, est === 3 || est === 5 ? cor(E.cor) : ferro);
        if (R() < 0.5) { const c = P(s0 + 0.4 + R() * 2, 0, p - 0.35); V.tubo(c[0], c[2], y + 0.02, y + 0.36, 0.14, 0.18, cor(0xa8603c), 7); V.moita(c[0], y + 0.6, c[2], 0.32, cor([0x4f8f3a, 0x3a7a44, 0x77a83f][Math.floor(R() * 3)]), R, 1.1); }
      }
    }
    for (let b = 0; b < L.n; b++) F.quad(P(b * VL, yT), P((b + 1) * VL, yT), P((b + 1) * VL, yT + PL), P(b * VL, yT + PL), L.m[0], 0, L.m[1], uvCel(est, 7, PL < 0.9 ? 0.66 : 0, PL < 0.9 ? 0.86 : PL / VAO), tinta);
    const w = L.n * VL; cx(-0.18, w + 0.18, yT + PL - 0.02, 0.16, -0.22, 0.2, det); cx(-0.1, w + 0.1, yT - 0.14, 0.2, 0, 0.14, det); if (naRua) cx(0, w, y0 + VAO - 0.07, 0.16, 0, 0.2, det);
    { const a = P(0, yT, -0.2), b = P(w, yT, -0.2), o = [0, 0, 0, 0]; V.quad(b, a, [a[0], yT + PL, a[2]], [b[0], yT + PL, b[2]], -L.m[0], 0, -L.m[1], o, cor(E.cor, 0.86)); }
  }
  const fim = () => { const c = { minX: x, maxX: x + W, minZ: z, maxZ: z + D, maxY: yT + PL }; let cs = [c];
    if (aberta) {                                                                  // só as paredes seguram; o vão da porta fica livre
      const e = 0.2, h = { maxY: yT + PL, aberto: true }; cs = []; for (const [l, L] of Object.entries(lados)) { const t = L.n * (L.v || VAO), m = (porta.vao + 0.5) * (L.v || VAO), pt = l === porta.lado ? [[0, m - 0.75], [m + 0.75, t]] : [[0, t]];
        for (const [a, b] of pt) { const A = [L.o[0] + L.t[0] * a, L.o[1] + L.t[1] * a], B = [L.o[0] + L.t[0] * b - L.m[0] * e, L.o[1] + L.t[1] * b - L.m[1] * e]; cs.push({ minX: Math.min(A[0], B[0]), maxX: Math.max(A[0], B[0]), minZ: Math.min(A[1], B[1]), maxZ: Math.max(A[1], B[1]), ...h }); } } }
    return { fachada: F, volumes: V, porta: portaPos, colisores: cs, caixa: c, topo: yT, est, cx: mx, cz: mz }; };
  const mx = x + W / 2, mz = z + D / 2;
  // topo: laje, casa de máquinas, caixa-d'água, jardim ou telhado
  const lj = cor(0xb9b2a6); V.quad([x, yT, z + D], [x + W, yT, z + D], [x + W, yT, z], [x, yT, z], 0, 1, 0, [0, 0, 0, 0], lj);
  if (telhado && E.topo === 'telha' && andares <= 5) {
    const t = cor(0xb5573a), t2 = cor(0x9c4830), a = 0.35, yb = yT + PL + 0.12, h = Math.min(W, D) * 0.28, X0 = x - a, X1 = x + W + a, Z0 = z - a, Z1 = z + D + a, o = [0, 0, 0, 0], m = Math.min(W, D) / 2 + a, q = W >= D ? [[X0 + m, mz], [X1 - m, mz]] : [[mx, Z0 + m], [mx, Z1 - m]], c = Math.cos(0.5), s = Math.sin(0.5);
    const T0 = [q[0][0], yb + h, q[0][1]], T1 = [q[1][0], yb + h, q[1][1]], A = [X0, yb, Z1], B = [X1, yb, Z1], C2 = [X1, yb, Z0], D2 = [X0, yb, Z0];
    if (W >= D) { V.quad(A, B, T1, T0, 0, c, s, o, t); V.quad(C2, D2, T0, T1, 0, c, -s, o, t2); V.quad(B, C2, T1, T1, s, c, 0, o, t2); V.quad(D2, A, T0, T0, -s, c, 0, o, t); } else { V.quad(A, B, T1, T1, 0, c, s, o, t); V.quad(C2, D2, T0, T0, 0, c, -s, o, t2); V.quad(B, C2, T0, T1, s, c, 0, o, t2); V.quad(D2, A, T1, T0, -s, c, 0, o, t); }
  } else {
    let cw = Math.min(4.4, W * 0.36), cd = Math.min(3.6, D * 0.36), ex = x + 0.8 + R() * (W - cw - 1.6), ez = z + 0.8 + R() * (D - cd - 1.6); if (maquina) [ex, ez, cw, cd] = maquina; V.caixa(ex, ex + cw, yT, yT + 2.7, ez, ez + cd, cor(E.cor, 0.94)); V.caixa(ex - 0.15, ex + cw + 0.15, yT + 2.7, yT + 2.86, ez - 0.15, ez + cd + 0.15, det); V.caixa(ex + cw * 0.3, ex + cw * 0.3 + 0.95, yT, yT + 2.1, ez + cd, ez + cd + 0.04, ferro);
    const solta = (n, f) => { for (let i = 0, t = 0; i < n && t < 40; t++) { const px = x + 1.2 + R() * (W - 2.4), pz = z + 1.2 + R() * (D - 2.4); if (px > ex - 1.1 && px < ex + cw + 1.1 && pz > ez - 1.1 && pz < ez + cd + 1.1) continue; f(px, pz); i++; } };
    if (limpo) return fim(); if (E.topo === 'caixa') { V.tubo(ex + cw / 2, ez + cd / 2, yT + 2.86, yT + 4.4, 1.0, 1.12, cor(0x3f6f9c), 14); solta(3, (a, b) => V.caixa(a - 0.45, a + 0.45, yT, yT + 0.7, b - 0.35, b + 0.35, cor(0xcfd2d0))); }
    if (E.topo === 'maquinas') solta(Math.max(3, Math.floor(nx * nz / 4)), (a, b) => { V.caixa(a - 0.8, a + 0.8, yT + 0.1, yT + 1.25, b - 0.6, b + 0.6, cor(0xc3c9cb)); V.tubo(a, b, yT + 1.25, yT + 1.4, 0.42, 0.42, cor(0x4b5358), 10); });
    if (E.topo === 'jardim') { solta(Math.max(4, Math.floor(nx * nz / 3)), (a, b) => { const r = 0.45 + R() * 0.5; V.caixa(a - r - 0.1, a + r + 0.1, yT, yT + 0.42, b - r * 0.6 - 0.1, b + r * 0.6 + 0.1, cor(0x8d6a4a)); V.moita(a, yT + 0.75, b, r, cor([0x4f8f3a, 0x3a7a44, 0x86ad48][Math.floor(R() * 3)]), R, 0.9); }); solta(1, (a, b) => { V.tubo(a, b, yT, yT + 2.4, 0.04, 0.04, cor(0xe8e4da), 5); V.tubo(a, b, yT + 2.2, yT + 2.75, 1.5, 0.05, cor([0xe0563f, 0xf2f0e8, 0x2f7fa8][Math.floor(R() * 3)]), 10); }); }
  }
  return fim();
}

/** reparte n vãos em prédios de a..b vãos */
function repartir(n, a, b, R) { const r = []; while (n > 0) { let k = a + Math.floor(R() * (b - a + 1)); if (n - k < a) k = n <= b ? n : n - a; r.push(k); n -= k; } return r; }
/**
 * Enche uma quadra (60 x 60 m) de prédios colados na rua, com pátio no meio. alt: [mín, máx] de andares.
 * pular(lado, i): devolve true para deixar um terreno livre. Devolve { predios, patio: { x0, x1, z0, z1 } }
 */
export function quarteirao({ x0, z0, lado = 60, alt = [3, 7], semente = 1, estilos = [0, 1, 2, 3, 4, 5, 6, 7], recuo = 1.2, fundo = 4, lojas = true, reservar = [] }) {
  const R = sorteio(semente * 104729 + 7), N = Math.floor((lado - 2 * recuo) / VAO), X0 = x0 + (lado - N * VAO) / 2, Z0 = z0 + (lado - N * VAO) / 2, predios = []; let ant = -1, s = 0;
  const estilo = () => { let e; do e = estilos[Math.floor(R() * estilos.length)]; while (e === ant && estilos.length > 1); return (ant = e); }, andar = e => { let a = alt[0] + Math.floor(R() * (alt[1] - alt[0] + 1)); if (e === 4 || e === 6) a = Math.min(a, 4); if (e === 1) a = Math.max(a, alt[1]); return a; };
  const livre = b => !reservar.some(r => b.x < r.maxX && b.x + b.nx * VAO > r.minX && b.z < r.maxZ && b.z + b.nz * VAO > r.minZ);
  const por = b => { if (livre(b)) { const e = b.est ?? estilo(); predios.push(edificio({ ...b, est: e, andares: b.andares ?? andar(e), lojas, semente: semente * 100 + s })); } s++; };
  for (const [ld, zz] of [['N', Z0], ['S', Z0 + (N - fundo) * VAO]]) { let i = 0; const L = repartir(N, 4, 6, R); L.forEach((n, k) => { por({ x: X0 + i * VAO, z: zz, nx: n, nz: fundo, rua: ld + (k === 0 ? 'W' : '') + (k === L.length - 1 ? 'E' : '') }); i += n; }); }
  for (const [ld, xx] of [['W', X0], ['E', X0 + (N - fundo) * VAO]]) { let i = fundo; for (const n of repartir(N - 2 * fundo, 4, 6, R)) { por({ x: xx, z: Z0 + i * VAO, nx: fundo, nz: n, rua: ld }); i += n; } }
  const f = fundo * VAO; return { predios, patio: { x0: X0 + f, x1: X0 + N * VAO - f, z0: Z0 + f, z1: Z0 + N * VAO - f } };
}
