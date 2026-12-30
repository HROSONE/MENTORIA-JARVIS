// VIDA DE FORMIGA, mapa único em escala real (1 unidade = 1 cm): quintal, árvore, tronco oco, vala com água, calçada, prédio e cozinha.
// Só medidas e pontos (sem three.js): os mesmos sólidos servem para andar, para a câmera e para desenhar (formigas_cena.js).
import { Solidos, V, mix, suave, sorte, azar } from './formigas_regras.js';
export const LIMITE = { x0: -556, x1: 440, z0: -336, z1: 556 }, CASA = { x0: -560, x1: -180, z0: -194, z1: 194, alto: 262, piso: 4 }, PORTA = { z0: 28, z1: 116, alto: 207 };
export const PREDIO = { x0: 60, x1: 420, z0: 352, z1: 556, alto: 800 }, CALCADA = { z0: 262, z1: 342, y: 5 }, VALA = { z0: -288, z1: -262, agua: -3.2 }, ILHA = -290;
export const SOL = V.un([.62, .66, -.44]);
// ruído que não depende de nada além da posição
const rl = (x, z, k) => { const i = Math.floor(x), j = Math.floor(z), a = x - i, b = z - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b); return mix(mix(azar(i, j, k), azar(i + 1, j, k), u), mix(azar(i, j + 1, k), azar(i + 1, j + 1, k), u), v) * 2 - 1; };
export const PASSO_CHAO = 4;
const bruta = (x, z) => {
  let h = 1.9 * rl(x / 62, z / 62, 1) + 1.0 * rl(x / 24, z / 24, 2) + .35 * rl(x / 9, z / 9, 3);
  h *= suave(-180, -150, x) * (1 - suave(236, 258, z)); h = mix(h, 1.5, 1 - suave(16, 34, Math.hypot(x + 140, (z - 150) * .16)));                          // caminho de pedras da porta
  h -= 9 * suave(VALA.z0 - 3, VALA.z0 + 6, z) * (1 - suave(VALA.z1 - 6, VALA.z1 + 3, z)) * suave(-182, -170, x); return h;
};
/** chão: grade de 4 cm com os mesmos triângulos do desenho, para o pé encostar exatamente onde se vê */
const memo = new Map(), no = (i, j) => { const k = i * 65536 + j; let h = memo.get(k); if (h === undefined) memo.set(k, h = bruta(i * PASSO_CHAO, j * PASSO_CHAO)); return h; };
export function chaoLiso(x, z) { const u = x / PASSO_CHAO, v = z / PASSO_CHAO, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; if (a + b < 1) { const h = no(i, j); return h + (no(i + 1, j) - h) * a + (no(i, j + 1) - h) * b; } const h = no(i + 1, j + 1); return h + (no(i, j + 1) - h) * (1 - a) + (no(i + 1, j) - h) * (1 - b); }

/** formigueiro debaixo da terra: túneis e salas em volta de (0, 0); some a posição do ninho */
const TUNEL = (a, b, ra, rb = ra) => ({ t: 'capsula', a, b, ra, rb }), SALA = (c, h) => ({ t: 'ovo', c, h });
const CAVAS = [TUNEL([0, 9, 0], [1, -5, 2], 2.3, 2.1), TUNEL([1, -5, 2], [9, -13, 9], 2.2), TUNEL([9, -13, 9], [14, -19, 11], 2.3), SALA([15, -21, 12], [12, 5.5, 9]), TUNEL([8, -23, 14], [-10, -29, 17], 2.4), SALA([-16, -31, 17], [11, 6.5, 10]),
  TUNEL([20, -23, 5], [19, -31, -8], 2.4), SALA([18, -34, -14], [12, 6.8, 10]), TUNEL([6, -23, 8], [-12, -24, -10], 2.2), SALA([-16, -25, -14], [10, 5, 8.5]), TUNEL([25, -22, 14], [34, -20, 22], 2.1), SALA([35, -21, 24], [6, 4, 6])];
export const SALAS = { entrada: [0, 6, 6], salao: [15, -25.5, 12], rainha: [-17, -36, 17], jardim: [18, -40, -14], bercario: [-16, -29, -14], lixo: [35, -24.5, 24], tampao: [19.6, -27.5, -1.5] };
const NINHOS = { cortadeira: [0, 0], lavape: [48, 168] };

const TRONCO = [[170, -8, -150], [172, 60, -151], [168, 130, -148], [173, 210, -152], [176, 300, -150]], RT = [19, 13.5, 11.5, 8.5, 4];
const GALHOS = [ // [de, joelho, ponta, raio, raio]
  [[170, 104, -149], [128, 122, -116], [86, 116, -84], 5.4, 1.9], [[170, 140, -149], [214, 164, -116], [252, 160, -82], 5, 1.8], [[172, 176, -150], [138, 204, -190], [98, 214, -226], 4.6, 1.6], [[173, 214, -152], [222, 240, -186], [262, 254, -220], 4, 1.4], [[174, 236, -151], [146, 268, -104], [132, 284, -58], 3.6, 1.2]];

export class Mapa {
  constructor(especie) {
    this.esp = especie; const n = NINHOS[especie] || null; this.ninho = n; this.monte = n ? 5 : 0; this.montes = Object.entries(NINHOS).filter(([k]) => k !== especie).map(([k, p]) => ({ esp: k, p }));
    this.S = new Solidos((x, z) => this.altura(x, z)); this.base = n ? chaoLiso(n[0], n[1]) : 0; if (n) this.S.cava(CAVAS.map(s => { const o = q => [q[0] + n[0], q[1] + this.base, q[2] + n[1]]; return s.a ? { ...s, a: o(s.a), b: o(s.b) } : { ...s, c: o(s.c) }; }));
    this.pontos = {}; this.fontes = {}; this._solidos(); this._pontos();
  }
  /** montinho de terra em volta da boca do formigueiro */
  altura(x, z) { const h = chaoLiso(x, z), n = this.ninho; if (!n || !this.monte) return h; const d = Math.hypot(x - n[0], z - n[1]); return d > 17 ? h : h + this.monte * Math.exp(-(((d - 3.2) / 5.4) ** 2)) * (d < 3.2 ? 1 : 1); }
  _solidos() {
    const S = this.S, cx = (c, h, mat, o = {}) => S.poe({ t: 'caixa', c, h, mat, ...o }), cap = (a, b, ra, rb, mat, o = {}) => S.poe({ t: 'capsula', a, b, ra, rb, mat, ...o }), cil = (x, z, y0, y1, ra, mat, o = {}) => S.poe({ t: 'cilindro', c: [x, z], y0, y1, ra, mat, ...o });
    // árvore
    for (let i = 0; i < 4; i++) cap(TRONCO[i], TRONCO[i + 1], RT[i], RT[i + 1], 'casca', { tag: 'arvore' });
    for (const [a, b, c, r, q] of GALHOS) { cap(a, b, r, (r + q) / 2, 'casca', { tag: 'arvore' }); cap(b, c, (r + q) / 2, q, 'casca', { tag: 'arvore' }); }
    for (let i = 0; i < 7; i++) { const g = i * .9 + .3, l = 34 + 12 * azar(i, 3); cap([170 + Math.cos(g) * 9, 11, -150 + Math.sin(g) * 9], [170 + Math.cos(g) * l, -2.5, -150 + Math.sin(g) * l], 6.5, 2.2, 'casca', { tag: 'arvore' }); }
    // tronco caído e oco (a oficina das carpinteiras)
    this.toco = { a: [212, 11.4, 46], b: [292, 10.4, 92] }; S.poe({ t: 'tubo', ...this.toco, rm: 9.9, e: 3.4, mat: 'tronco', tag: 'toco' });
    // cerca, muro, calçada, rua
    cx([130, 40, -338], [312, 62, 4], 'muro'); cx([442, 40, 0], [4, 62, 340], 'muro'); cx([-60, -7, 309], [502, 12, 47], 'calcada', { r: 1.2 });
    for (let i = 0; i < 7; i++) cil(-140 + 7 * Math.sin(i * 2.1), 66 + i * 32, -4, 3.4, 12.5, 'pedra', { r: 1 });
    // prédio: fachada com janelas fundas, sacadas, cano de descida, ar-condicionado e terraço
    const P = PREDIO; cx([(P.x0 + P.x1) / 2, P.alto / 2 - 4, (P.z0 + P.z1) / 2], [(P.x1 - P.x0) / 2, P.alto / 2 + 4, (P.z1 - P.z0) / 2], 'fachada', { r: 1.5, tag: 'predio' }); cx([240, 806, P.z0 + 5], [181, 8, 5], 'cornija', { r: 1.2, tag: 'predio' }); cx([P.x0 + 5, 806, 454], [5, 8, 102], 'cornija', { r: 1.2 }); cx([P.x1 - 5, 806, 454], [5, 8, 102], 'cornija', { r: 1.2 });
    this.janelas = []; for (let a = 0; a < 3; a++) for (let k = 0; k < 3; k++) { const x = 120 + k * 120, y = 150 + a * 250; if (a === 0 && k === 1) continue; this.janelas.push([x, y]); cx([x, y - 63, P.z0 - 3], [40, 3, 7], 'cornija', { r: 1, tag: 'predio' }); cx([x - 37, y, P.z0], [3, 60, 3], 'cornija', { r: .8 }); cx([x + 37, y, P.z0], [3, 60, 3], 'cornija', { r: .8 }); cx([x, y + 61, P.z0], [40, 3, 3], 'cornija', { r: .8 }); }
    cx([240, 104, P.z0 - 2], [44, 104, 3], 'porta', { r: 1 }); cx([240, 218, P.z0 - 16], [66, 4, 18], 'cornija', { r: 1.4 }); cil(84, P.z0 - 5, 4, 806, 4.2, 'cano', { tag: 'predio' }); for (let y = 90; y < 800; y += 140) cx([84, y, P.z0 - 3], [7, 1.8, 6], 'cano', { r: .6 }); cx([360, 300, P.z0 - 17], [36, 25, 16], 'ar', { r: 2, tag: 'predio' }); cx([120, 550, P.z0 - 17], [36, 25, 16], 'ar', { r: 2 });
    cil(236, 392, 798, 826, 17, 'vaso', { r: 1.5 }); cap([236, 824, 392], [238, 868, 390], 1.7, 1.1, 'caule'); cap([236, 838, 392], [222, 856, 386], 1, .7, 'caule'); S.poe({ t: 'ovo', c: [238, 870, 389], h: [6, 2.2, 6], mat: 'miolo' }); cx([330, 820, 470], [40, 22, 40], 'fachada', { r: 1.5 });
    // casa: piso, paredes com porta, rodapé com a fresta das doceiras
    const C = CASA, g = 7, ym = (C.piso + C.alto) / 2 - 4, hy = C.alto / 2 + 4; cx([-370, C.piso - 8, 0], [190, 8, 194], 'piso', { r: .3 }); cx([-370, ym, C.z0 + g], [190, hy, g], 'parede', { r: .5 }); cx([-370, ym, C.z1 - g], [190, hy, g], 'parede', { r: .5 }); cx([-370, C.alto, 0], [194, 5, 198], 'teto', { r: 1 });
    cx([-187, ym, (C.z0 + PORTA.z0) / 2], [g, hy, (PORTA.z0 - C.z0) / 2], 'parede', { r: .5 }); cx([-187, ym, (C.z1 + PORTA.z1) / 2], [g, hy, (C.z1 - PORTA.z1) / 2], 'parede', { r: .5 }); cx([-187, (PORTA.alto + C.alto) / 2, 72], [g, (C.alto - PORTA.alto) / 2, 46], 'parede', { r: .5 }); cx([-176, 1.6, 72], [6, 2.6, 46], 'pedra', { r: .8 });
    const fz = 62; cx([-553, ym, (C.z0 + fz - 7) / 2], [g, hy, (fz - 7 - C.z0) / 2], 'parede', { r: .5 }); cx([-553, ym, (C.z1 + fz + 7) / 2], [g, hy, (C.z1 - fz - 7) / 2], 'parede', { r: .5 }); cx([-553, (14 + C.alto) / 2, fz], [g, (C.alto - 14) / 2, 9], 'parede', { r: .5 }); cx([-566, 20, fz], [6, 24, 12], 'parede', { r: .5 });
    for (const [z0, z1] of [[C.z0 + 14, fz - 7], [fz + 7, C.z1 - 14]]) cx([-545, 8.5, (z0 + z1) / 2], [1.4, 4.8, (z1 - z0) / 2], 'rodape', { r: .5 });
    // mesa posta, cadeira, bancada, geladeira, lixeira
    const m = this.mesa = [-400, 78, 34]; cx([m[0], m[1] - 2, m[2]], [62, 2, 40], 'mesa', { r: 1.2, tag: 'mesa' }); for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) cil(m[0] + x * 54, m[2] + z * 32, 3, 76, 3.2, 'mesa', { tag: 'mesa' }); cx([m[0], 70, m[2]], [55, 4, 33], 'mesa', { r: .6 });
    cx([-398, 45, 98], [21, 2, 20], 'cadeira', { r: 1.2 }); for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) cil(-398 + x * 17, 98 + z * 16, 3, z > 0 ? 96 : 44, 2, 'cadeira'); cx([-398, 84, 114], [18, 9, 1.6], 'cadeira', { r: .8 });
    cx([-396, 45, -158], [126, 43, 26], 'armario', { r: 1, tag: 'bancada' }); cx([-396, 90, -156], [129, 2.4, 30], 'granito', { r: 1, tag: 'bancada' }); cx([-228, 92, -148], [34, 90, 32], 'geladeira', { r: 3 }); cil(-214, 158, 3, 46, 15, 'lixeira', { r: 1.5 }); cil(-214, 158, 46, 49, 16, 'lixeira', { r: 1 });
    cap([-396, 91, -178], [-396, 122, -178], 2, 1.7, 'metal'); cap([-396, 122, -178], [-396, 121, -156], 1.7, 1.5, 'metal'); cap([-396, 121, -156], [-396, 115, -155], 1.6, 1.5, 'metal');
    // comidas que também se escalam
    cil(-420, 24, 77.6, 79.4, 15, 'prato', { r: .7 }); cil(-420, 24, 79, 86.6, 11.9, 'bolo', { r: 1.4, tag: 'bolo' }); cil(-366, 18, 77.6, 85.6, 5, 'acucareiro', { r: 1.2 }); cil(-440, 52, 77.6, 91, 4, 'copo', { r: .5 }); S.poe({ t: 'ovo', c: [-376, 80.9, 54], h: [9.8, 3.3, 3.9], mat: 'pao', tag: 'pao' }); S.poe({ t: 'bola', c: [-350, 82, 46], ra: 4.6, mat: 'fruta' });
    cil(-318, -158, 92, 106, 5.5, 'mel', { r: 1, tag: 'mel' }); cil(-470, -160, 92, 113, 8, 'pote', { r: 1 }); cx([-356, 93.4, -152], [21, 1.2, 11.6], 'tabua', { r: .5 });
    // folhas secas, pedras e gravetos espalhados, talos de capim em que dá para subir
    const r = sorte(12), livre = (x, z, q = 0) => Math.hypot(x, z) > 40 + q && Math.hypot(x - 48, z - 168) > 34 + q && Math.hypot(x - 170, z + 150) > 48 && !(x < -112 && z > 40) && z < 244 && z > -250 && x > -166 && x < 425 && !(x > 196 && x < 306 && z > 30 && z < 108); this.livre = livre; this.secas = []; this.capins = [];
    const seca = (x, z, L, W, ang, m) => { const s = cx([x, chaoLiso(x, z) + 1.6, z], [W / 2, .5, L / 2], 'seca', { r: .4, ang, folha: m, tag: 'folha' }); this.secas.push(s); return s; }; this.abrigo = seca(86, 196, 26, 15, .5, 0); this.abrigo.c[1] += 3.2; this.S.tira(this.abrigo); this.S.poe(this.abrigo); seca(20, 40, 15, 8, 1.1, 2); seca(-46, -20, 17, 8, 2.2, 4);
    for (let i = 0; i < 34; i++) { const x = mix(-150, 420, r()), z = mix(-245, 235, r()); if (livre(x, z)) seca(x, z, 9 + 9 * r(), 4.5 + 4 * r(), r() * 6.3, Math.floor(r() * 5)); }
    for (let i = 0; i < 46; i++) { const x = mix(-150, 425, r()), z = mix(-250, 240, r()), q = 1.4 + 5.5 * r() ** 3; if (livre(x, z, q)) S.poe({ t: 'ovo', c: [x, chaoLiso(x, z) + q * .25, z], h: [q * 1.25, q * .8, q], mat: 'pedra', tag: 'pedra' }); }
    for (let i = 0; i < 90; i++) { const x = mix(-150, 425, r()), z = mix(-250, 240, r()); if (!livre(x, z) || !this.gramado(x, z)) continue; const h = 11 + 11 * r(), g2 = r() * 6.3, y = chaoLiso(x, z), t = 2 + 3 * r(), m1 = [x + Math.cos(g2) * t * .35, y + h * .6, z + Math.sin(g2) * t * .35], fim = [x + Math.cos(g2) * t * 1.6, y + h, z + Math.sin(g2) * t * 1.6]; cap([x, y - 1, z], m1, .42, .36, 'talo', { fino: true, tag: 'capim' }); cap(m1, fim, .36, .2, 'talo', { fino: true, tag: 'capim' }); this.capins.push([x, z]); }
    // planta dos pulgões e a flor do quintal
    this.planta = [332, -36]; const [px, pz] = this.planta, py = chaoLiso(px, pz); cap([px, py - 2, pz], [px + 3, py + 34, pz + 2], 1.5, 1.2, 'caule', { tag: 'planta' }); cap([px + 3, py + 34, pz + 2], [px - 2, py + 62, pz + 5], 1.2, .8, 'caule', { tag: 'planta' }); this.folhasPlanta = []; for (let i = 0; i < 5; i++) { const g2 = i * 2.4, y = py + 14 + i * 9.5, c = [px + 1 + Math.cos(g2) * 10, y + 2.5, pz + 2 + Math.sin(g2) * 10]; cap([px + 1.5, y, pz + 2], [c[0], c[1], c[2]], .6, .45, 'caule', { tag: 'planta' }); this.folhasPlanta.push([c, g2]); S.poe({ t: 'ovo', c: [px + 1 + Math.cos(g2) * 15, y + 3, pz + 2 + Math.sin(g2) * 15], h: [7, .8, 7], mat: 'folha', tag: 'planta' }); }
    // bivaque das correições: um arco de raiz seca
    cap([36, -3, -224], [60, 21, -232], 3.4, 3, 'casca'); cap([60, 21, -232], [86, -3, -226], 3, 3.4, 'casca'); cap([60, 21, -232], [64, -4, -248], 2.6, 3, 'casca');
    // ninho das tecelãs: folhas costuradas na ponta do segundo galho
    this.casulo = [240, 172, -92]; S.poe({ t: 'ovo', c: this.casulo, h: [10, 7, 12], mat: 'casulo', tag: 'casulo', oculto: true });
  }
  gramado(x, z) { return rl(x / 46, z / 46, 7) + .25 * rl(x / 14, z / 14, 8) > -.12 && Math.hypot(x, z) > 30 && !(this.ninho && Math.hypot(x - this.ninho[0], z - this.ninho[1]) < 30) && Math.hypot(x - 48, z - 168) > 26 && Math.hypot(x + 140, (z - 150) * .16) > 24 && x > -166 && x < 434 && z > -258 && z < 252 && Math.hypot(x - 170, z + 150) > 30; }
  /** o que tem neste lugar do chão (para pedrinhas e capim) */
  zona(x, z) { if (x < -176 || x > 436 || z < -332 || z > 258) return null; if (z > VALA.z0 - 4 && z < VALA.z1 + 4) return 'vala'; return this.gramado(x, z) ? 'grama' : 'terra'; }
  _cola(p, sobe = 0) { const q = p.slice(); for (let i = 0; i < 14; i++) { const d = this.S.d(...q), n = this.S.normal(...q); if (Math.abs(d) < .02) break; q[0] -= n[0] * d * .9; q[1] -= n[1] * d * .9; q[2] -= n[2] * d * .9; } const n = this.S.normal(...q); return { p: V.soma(q, n, sobe), n }; }
  _pontos() {
    // bichos mortos: a forma simples em que se sobe; a tela põe o modelo escaneado por cima
    { const cap = (o, ry, L, ra, vira = 1) => { const sn = Math.sin(ry), cs = Math.cos(ry), g = ([x, h, z]) => [o[0] + x * cs + z * sn, o[1] + h, o[2] - x * sn + z * cs]; for (let i = 1; i < L.length; i++) this.S.poe({ t: 'capsula', a: g(L[i - 1]), b: g(L[i]), ra: ra[i - 1], rb: ra[i], mat: 'bicho', oculto: true, tag: 'bicho' }); }, b = [112, this.altura(112, -30), -30], l = [6, this.altura(6, -312), -312], g = [128, this.altura(128, 204), 204]; this.carcacas = { besouro: { p: b, ry: .8 }, lagartixa: { p: l, ry: 2.2 }, grilo: { p: g, ry: -.6 } };
      cap(b, .8, [[0, 1.5, -2.4], [0, 1.5, .4], [0, 1.4, 1.9]], [1.2, 1.35, .75]); cap(l, 2.2, [[-.8, .9, 5.3], [.3, .8, 3], [.7, .7, .4], [.7, .7, -2.1], [-.6, .5, -5.4], [-2.9, .3, -3.3]], [.6, .75, .8, .7, .35, .15]); cap(g, -.6, [[0, .8, 1.6], [0, .8, -1.4]], [.55, .6]); }
    const P = this.pontos, F = this.fontes, c = (nome, p) => { P[nome] = this._cola(p); }, f = (nome, L) => { F[nome] = L.map(p => this._cola(p)); }, y = (x, z) => this.altura(x, z), e = this.esp;
    if (this.ninho) { const [nx, nz] = this.ninho; for (const [k, s] of Object.entries(SALAS)) P[k] = this._cola([s[0] + nx, s[1] + this.base, s[2] + nz]); P.casa = P.entrada; P.largada = this._cola([nx + 9, y(nx + 9, nz + 12) + .3, nz + 12]); P.fora = this._cola([nx + 13, y(nx + 13, nz - 6), nz - 6]); }
    if (e === 'domestica') { c('casa', [-548, 4.2, 62]); c('rainha', [-556, 4.2, 62]); c('largada', [-526, 4.2, 70]); c('fora', [-530, 4.2, 40]); }
    if (e === 'correicao') { c('casa', [60, y(60, -216), -216]); c('rainha', [60, y(60, -231), -231]); c('largada', [70, y(70, -200), -200]); c('fora', [50, y(50, -205), -205]); }
    if (e === 'tecela') { c('casa', [229, 173, -94]); c('rainha', [240, 181, -92]); c('largada', [212, 172, -118]); c('fora', [218, 170, -112]); }
    if (e === 'carpinteira') { const { a, b } = this.toco, m = V.mix(a, b, .5); c('casa', V.soma(a, [2, -4.8, 1])); c('rainha', [m[0], m[1] - 5, m[2]]); c('largada', [198, y(198, 36), 36]); c('fora', [200, y(200, 52), 52]); }
    c('pe_arvore', [146, y(146, -130), -130]); c('tronco', [156, 70, -140]); c('copa', [104, 124, -98]); f('folhas', [[88, 119, -85.5], [92, 120, -88], [98, 121, -93], [105, 123, -98], [112, 124, -104], [119, 125, -109]]);
    c('calcada', [-60, 5.2, 300]); c('trilha_gente', [-140, 4, 150]); c('perto_calcada', [30, 5.2, 276]); c('lixao', [212, y(212, 176), 176]); c('abrigo', [86, y(86, 196) + .2, 196]);
    c('mesa', [-372, 78.2, 6]); c('pe_mesa', [-451, 4.2, 66]); c('acucar', [-375, 78.2, 14]); f('acucar', [[-374, 78.2, 25], [-371, 78.2, 9], [-376, 78.2, 13], [-359, 78.2, 27], [-377, 78.2, 20]]); f('farelos', [[-398, 78.2, 34], [-405, 78.2, 44], [-390, 78.2, 22], [-431, 78.2, 38], [-386, 78.2, 44], [-412, 78.2, 8], [-352, 78.2, 32], [-440, 78.2, 14]]); f('bolo', [[-407, 80, 28], [-412, 80, 35], [-422, 80, 10.4], [-409, 80, 16]]);
    f('chao_cozinha', [[-420, 4.2, 76], [-370, 4.2, 70], [-330, 4.2, 40], [-300, 4.2, 96], [-460, 4.2, 20], [-350, 4.2, -20], [-480, 4.2, 96], [-410, 4.2, 128]]); c('lixeira', [-233, 4.2, 150]); c('bancada', [-450, 92.6, -140]); c('pia', [-396, 92.6, -146]); c('mel', [-318, 92.6, -146]); f('mel', [[-318, 92.6, -150], [-312, 92.6, -151], [-325, 92.6, -152]]); c('pe_bancada', [-452, 4.2, -128]);
    c('besouro', [112, y(112, -30), -30]); c('vala', [30, y(30, -257), -257]); c('ilha', [30, y(30, -294), -294]); c('lagartixa', [6, y(6, -312), -312]); f('grilo', [[128, y(128, 206), 206], [133, y(133, 201), 201], [124, y(124, 199), 199], [130, y(130, 196), 196]]);
    c('predio', [100, 6, 351]); c('meio_predio', [100, 420, 351]); c('terraco', [236, 798.4, 368]); c('flor', [238, 872, 389]); c('beirada', [236, 814.4, 357]); c('planta', [324, y(324, -36), -36]); f('pulgoes', [[331.8, 30, -35.2], [335, 38, -33], [333, 46, -31.5], [331, 54, -30.5], [335, 24, -34]]);
    f('sementes', [[-60, y(-60, 70), 70], [-30, y(-30, 96), 96], [20, y(20, 88), 88], [66, y(66, 60), 60], [84, y(84, 96), 96], [-70, y(-70, 40), 40], [120, y(120, 120), 120], [160, y(160, 60), 60]]); c('graveto', [96, y(96, -44), -44]);
  }
}
