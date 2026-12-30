// VIDA DE FORMIGA, corpo: centenas de formigas em um desenho só. O modelo e o andar são os do Short (videos/biblioteca3d/animais/formigas).
// Cada formiga é um monte de peças rígidas; a placa de vídeo lê a posição de cada peça numa textura já gravada (6 espécies x 6 movimentos).
import * as THREE from 'three';
const B = './videos/biblioteca3d/animais/formigas/jogo/';
export const ESP = ['cortadeira', 'lavape', 'domestica', 'correicao', 'tecela', 'carpinteira'];
let D = null;
export async function carregarCorpo() {
  if (D) return D; const [j, b, o] = await Promise.all([fetch(B + 'formiga.json').then(r => r.json()), fetch(B + 'formiga.bin').then(r => r.arrayBuffer()), fetch(B + 'ossos.bin').then(r => r.arrayBuffer())]), n = j.pecas.length, cru = new Uint16Array(o), linhas = cru.length / (n * 12), px = new Uint16Array(n * 3 * 4 * linhas);
  px.set(cru); D = { j, b, n, linhas, px }; const pal = []; for (const e of ESP) for (const c of j.cores[e]) { const k = new THREE.Color(c); pal.push(new THREE.Vector3(k.r, k.g, k.b)); } D.pal = pal; return D;
}
const meia = h => { const s = h & 32768 ? -1 : 1, e = h >> 10 & 31, f = h & 1023; return s * (e ? 2 ** (e - 15) * (1 + f / 1024) : 2 ** -14 * f / 1024); };
/** ponto preso numa peça (ex.: a boca) no referencial da formiga de tamanho 1 */
export function pontoDaPeca(esp, clipe, quadro, peca, v) { const c = D.j.clipes[clipe], l = esp * D.j.quadros + c[0] + Math.floor(quadro) % c[1], o = (l * D.n * 3 + D.j.pecas.indexOf(peca) * 3) * 4, m = i => meia(D.px[o + i]); return [0, 1, 2].map(r => m(r * 4) * v[0] + m(r * 4 + 1) * v[1] + m(r * 4 + 2) * v[2] + m(r * 4 + 3)); }
const VERT = `uniform highp sampler2D tOssos; uniform vec3 uPal[42]; attribute vec4 jm; attribute vec4 iPos; attribute vec4 iRot; attribute vec4 iQd; attribute vec4 iEx; varying vec3 vCor; varying float vOlho; varying vec3 vLocal;
vec3 giraQ(vec3 v, vec4 q) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void formiga(out vec3 P, out vec3 N) {
  int pc = int(jm.x + .5), m = int(jm.y + .5), es = int(iEx.x + .5); vec3 q = position, n = normal; if (pc >= 6 && pc < 30) { int perna = (pc - 6) / 4; if (((int(iEx.y + .5) >> perna) & 1) == 1 && (pc - 6) % 4 > 0) { q = vec3(0.0); pc = 6 + perna * 4; } }
  vec4 a = mix(texelFetch(tOssos, ivec2(pc * 3, int(iQd.x + .5)), 0), texelFetch(tOssos, ivec2(pc * 3, int(iQd.y + .5)), 0), iQd.z), b = mix(texelFetch(tOssos, ivec2(pc * 3 + 1, int(iQd.x + .5)), 0), texelFetch(tOssos, ivec2(pc * 3 + 1, int(iQd.y + .5)), 0), iQd.z), c = mix(texelFetch(tOssos, ivec2(pc * 3 + 2, int(iQd.x + .5)), 0), texelFetch(tOssos, ivec2(pc * 3 + 2, int(iQd.y + .5)), 0), iQd.z);
  if (iQd.w > 1.01 && (pc == 5)) q *= iQd.w; vec4 h = vec4(q, 1.0); P = vec3(dot(a, h), dot(b, h), dot(c, h)); N = vec3(dot(a.xyz, n), dot(b.xyz, n), dot(c.xyz, n)); vLocal = q + float(pc);
  P.y *= iEx.z; P.xz *= 1.0 + (1.0 - iEx.z) * .22; N.y /= max(iEx.z, .2); P = giraQ(P * iPos.w, iRot) + iPos.xyz; N = giraQ(normalize(N), iRot); vCor = uPal[es * 7 + m] * iEx.w; vOlho = m == 6 ? 1.0 : 0.0;
}
`;
const poeCorpo = (sh, u) => { Object.assign(sh.uniforms, u); sh.vertexShader = VERT + sh.vertexShader; };
export class Bando {
  /** nivel: 'perto' (a do jogador) ou 'multidao' (com versão de longe); vestir = luz do mapa */
  constructor(max, nivel, vestir, { sombra = true } = {}) {
    const m = D.j.malhas[nivel], g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(D.b, m.v, m.n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(D.b, m.no, m.n * 4), 4, true)); g.setAttribute('jm', new THREE.BufferAttribute(new Uint8Array(D.b, m.jm, m.n * 4), 4));
    if (!D.tx) { D.tx = new THREE.DataTexture(D.px, D.n * 3, D.linhas, THREE.RGBAFormat, THREE.HalfFloatType); D.tx.needsUpdate = true; } const u = { tOssos: { value: D.tx }, uPal: { value: D.pal } }, mat = this.mat = new THREE.MeshStandardMaterial({ roughness: .36, metalness: 0, envMapIntensity: .9 }); this.max = max; this.grupos = [];
    vestir(mat, { extra: sh => { poeCorpo(sh, u); sh.vertexShader = sh.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 pF, nF; formiga(pF, nF); vec3 objectNormal = nF;').replace('#include <begin_vertex>', 'vec3 transformed = pF;'); sh.fragmentShader = 'varying vec3 vCor; varying float vOlho; varying vec3 vLocal;\n' + sh.fragmentShader.replace('#include <color_fragment>', 'float grao = fract(sin(dot(floor(vLocal * 150.0), vec3(12.9, 78.2, 37.7))) * 43758.5); diffuseColor.rgb = vCor * (.86 + .28 * grao * step(length(fwidth(vLocal)), .012));').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(roughness, .08, vOlho);'); }, chave: 'formiga' });
    const dep = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); dep.onBeforeCompile = sh => { poeCorpo(sh, u); sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', 'vec3 pF, nF; formiga(pF, nF); vec3 transformed = pF;'); }; dep.customProgramCacheKey = () => 'formiga-sombra';
    for (const k of ['i', 'l']) { if (!m.indices[k]) continue; const [o, q] = m.indices[k], ig = new THREE.InstancedBufferGeometry(); ig.setIndex(new THREE.BufferAttribute(new Uint16Array(D.b, o, q), 1)); for (const a in g.attributes) ig.setAttribute(a, g.attributes[a]); const A = {}; for (const a of ['iPos', 'iRot', 'iQd', 'iEx']) { A[a] = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); A[a].setUsage(THREE.DynamicDrawUsage); ig.setAttribute(a, A[a]); } ig.instanceCount = 0; const me = new THREE.Mesh(ig, mat); me.frustumCulled = false; me.castShadow = sombra && k === 'i'; me.receiveShadow = k === 'i'; me.customDepthMaterial = dep; this.grupos.push({ me, A, n: 0, ig }); }
    this.obj = new THREE.Group(); this.obj.add(...this.grupos.map(x => x.me)); this.dep = dep; this.fr = new THREE.Frustum(); this.bola = new THREE.Sphere(); this.m4 = new THREE.Matrix4(); this.LONGE = 34;
  }
  comeca(camera) { for (const g of this.grupos) g.n = 0; this.cam = camera; camera.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.m4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); }
  /** f = { p, n, f, tam, esp, clipe, fase (0..1), pernas, achata, tom, barriga } */
  poe(f) {
    const p = f.p, c = this.cam.position; this.bola.center.set(p[0], p[1], p[2]); this.bola.radius = f.tam * 1.6; const d = Math.hypot(p[0] - c.x, p[1] - c.y, p[2] - c.z); if (d > 420 || d > 12 && !this.fr.intersectsSphere(this.bola)) return; const g = this.grupos[this.grupos.length > 1 && d > this.LONGE * f.tam ? 1 : 0]; if (g.n >= this.max) return;
    const i = g.n++ * 4, A = g.A, cl = D.j.clipes[f.clipe], q = (f.fase - Math.floor(f.fase)) * cl[1], b = f.esp * D.j.quadros + cl[0], a = Math.floor(q) % cl[1]; A.iPos.array[i] = p[0]; A.iPos.array[i + 1] = p[1]; A.iPos.array[i + 2] = p[2]; A.iPos.array[i + 3] = f.tam; quatDe(f.n, f.f, A.iRot.array, i);
    A.iQd.array[i] = b + a; A.iQd.array[i + 1] = b + (a + 1) % cl[1]; A.iQd.array[i + 2] = q - Math.floor(q); A.iQd.array[i + 3] = f.barriga || 1; A.iEx.array[i] = f.esp; A.iEx.array[i + 1] = f.pernas || 0; A.iEx.array[i + 2] = f.achata ?? 1; A.iEx.array[i + 3] = f.tom ?? 1;
  }
  termina() { for (const g of this.grupos) { g.ig.instanceCount = g.n; g.me.visible = g.n > 0; if (g.n) for (const k in g.A) { const a = g.A[k]; a.clearUpdateRanges(); a.addUpdateRange(0, g.n * 4); a.needsUpdate = true; } } }
  descarta() { for (const g of this.grupos) g.ig.dispose(); this.mat.dispose(); this.dep.dispose(); }
}
/** quaternion com y = n e z = f */
export function quatDe(n, f, o, i = 0) {
  let zx = f[0], zy = f[1], zz = f[2]; const yx = n[0], yy = n[1], yz = n[2], d = zx * yx + zy * yy + zz * yz; zx -= yx * d; zy -= yy * d; zz -= yz * d; const l = Math.hypot(zx, zy, zz) || 1; zx /= l; zy /= l; zz /= l; const xx = yy * zz - yz * zy, xy = yz * zx - yx * zz, xz = yx * zy - yy * zx, t = xx + yy + zz; let x, y, z, w;
  if (t > 0) { const s = .5 / Math.sqrt(t + 1); w = .25 / s; x = (yz - zy) * s; y = (zx - xz) * s; z = (xy - yx) * s; } else if (xx > yy && xx > zz) { const s = 2 * Math.sqrt(1 + xx - yy - zz); w = (yz - zy) / s; x = .25 * s; y = (yx + xy) / s; z = (zx + xz) / s; } else if (yy > zz) { const s = 2 * Math.sqrt(1 + yy - xx - zz); w = (zx - xz) / s; x = (yx + xy) / s; y = .25 * s; z = (zy + yz) / s; } else { const s = 2 * Math.sqrt(1 + zz - xx - yy); w = (xy - yx) / s; x = (zx + xz) / s; y = (zy + yz) / s; z = .25 * s; }
  o[i] = x; o[i + 1] = y; o[i + 2] = z; o[i + 3] = w; return o;
}
