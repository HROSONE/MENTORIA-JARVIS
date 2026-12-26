// ARENA HRYZ, cenário: junta o que saiu do Blender (videos/biblioteca3d/cenarios/arena_hryz) e veste com as pinturas.
// Nada aqui se mexe por conta própria além da água, dos cristais e do fogo: as sombras do sol são calculadas uma vez só (e de novo quando cai uma torre).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MAPA } from './arena_regras.js';
import { NIVEIS, empacota, ruidos, tintaChao, tintaPronta, assaChao, tintaRocha, tintaFolha, agua, fogo } from './arena_tinta.js';
const A = './videos/biblioteca3d/cenarios/arena_hryz/', F = './videos/biblioteca3d/cenarios/floresta/';
/** cores dos times: pintura das tropas, luz e texto */
export const TIME = [{ tinta: new THREE.Color(.045, .125, .33), luz: new THREE.Color(.1, .55, 1), css: '#43b4ff' }, { tinta: new THREE.Color(.36, .03, .024), luz: new THREE.Color(1, .2, .1), css: '#ff5a4d' }, { tinta: new THREE.Color(.3, .28, .2), luz: new THREE.Color(1, .72, .2), css: '#ffc94a' }];
const lim = (v, a, b) => Math.max(a, Math.min(b, v));

/** luz de ambiente para o metal ter o que refletir: céu frio em cima, chão quente, dois painéis claros */
export function ambiente(renderer) {
  const c = new THREE.Scene(), g = new THREE.SphereGeometry(20, 24, 16), n = g.attributes.position.count, cor = new Float32Array(n * 3), a = new THREE.Color(.62, .80, 1.0), m = new THREE.Color(.36, .42, .46), b = new THREE.Color(.12, .11, .09), q = new THREE.Color();
  for (let i = 0; i < n; i++) { const y = g.attributes.position.getY(i) / 20; q.copy(m).lerp(y > 0 ? a : b, Math.min(1, Math.abs(y) * 1.6)); q.toArray(cor, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(cor, 3)); c.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  for (const [x, y, z, w, h, f] of [[9, 12, -6, 9, 5, 7], [-11, 9, 5, 6, 4, 3.4], [2, 15, 8, 10, 3, 3]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(f, f * .97, f * .9), side: THREE.DoubleSide })); p.position.set(x, y, z); p.lookAt(0, 0, 0); c.add(p); }
  const pm = new THREE.PMREMGenerator(renderer), t = pm.fromScene(c, .03, .1, 100).texture; pm.dispose(); return t;
}
/** relevo de ondinhas para a água, feito na hora */
function ondas(n = 256) {
  const h = new Float32Array(n * n), f = t => t * t * t * (t * (t * 6 - 15) + 10); let sem = 7; const ale = () => (sem = (sem * 16807) % 2147483647) / 2147483647;   // ruído que repete sem emenda e sem direção: seno fazia listras no brilho
  for (const [c, k] of [[5, 3], [11, 1.9], [23, 1], [41, .42]]) { const g = Float32Array.from({ length: c * c }, ale); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * c, v = y / n * c, i = u | 0, j = v | 0, a = f(u - i), b = f(v - j), I = (i + 1) % c, J = (j + 1) % c; h[y * n + x] += k * ((g[j * c + i] * (1 - a) + g[j * c + I] * a) * (1 - b) + (g[J * c + i] * (1 - a) + g[J * c + I] * a) * b); } }
  const d = new Uint8Array(n * n * 4), H = (x, y) => h[((y + n) % n) * n + (x + n) % n]; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const X = (H(x - 1, y) - H(x + 1, y)) * 2.2, Y = (H(x, y - 1) - H(x, y + 1)) * 2.2, l = Math.hypot(X, Y, 1), i = (y * n + x) * 4; d[i] = (X / l * .5 + .5) * 255; d[i + 1] = (Y / l * .5 + .5) * 255; d[i + 2] = (1 / l * .5 + .5) * 255; d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

/** direção do sol (o mesmo usado na sombra e no brilho da água) */
export const SOL = new THREE.Vector3(-58, 62, 12);

export class MapaArena {
  constructor(renderer, { nivel = 'medio' } = {}) { this.r = renderer; this.nivel = NIVEIS[nivel] ? nivel : 'medio'; this.g = new THREE.Group(); this.t = 0; this.vestidas = []; this.mato = []; this.conj = {}; }

  async carregar(aviso = () => {}) {
    const gl = new GLTFLoader(); let feito = 0; const conta = p => p.then(v => { aviso(++feito / 19); return v; }), im = n => conta(new THREE.ImageLoader().loadAsync(`${A}tex/${n}.webp`));
    const [mapa, pecas, flora, plantas, L, so, cl, co, mc, ...I] = await Promise.all([conta(gl.loadAsync(A + 'arena_mapa.glb')), conta(gl.loadAsync(A + 'arena_pecas.glb')), conta(gl.loadAsync(A + 'arena_flora.glb')), conta(gl.loadAsync(F + 'floresta_plantas.glb')), conta(fetch(A + 'arena_plantas.json').then(r => r.json())), conta(this._tex('chao_solo', true)), conta(this._tex('chao_luz', true)), conta(this._tex('chao_orm')), conta(this._tex('metal_cor', true)), ...['m_laje', 'm_tom', 'm_terra', 'm_agua', 'g_grama', 'g_terra', 'g_pedra', 'g_areia'].map(im)]);
    this.T = { so, cl, co, mc }; const [la, to, te, ag, ...G] = I, W = la.width, H = la.height, D = this._metal(co.image, W, H);   // máscaras: laje, tom de cada laje, terra (0 a .7) ou metal (1), distância até a água
    const masc = empacota([la, to, te, ag], W, H, d => { this.dl = new Float32Array(132 * 104); for (let p = 2, q = 0; p < d.length; p += 4, q++) d[p] = Math.max(d[p] * .7, D[q]); for (let z = 0; z < 104; z++) for (let x = 0; x < 132; x++) this.dl[z * 132 + x] = d[(Math.floor((z + .5) / 104 * H) * W + Math.floor((x + .5) / 132 * W)) * 4 + 3] / 255 * 6 - 3; }); masc.wrapS = masc.wrapT = THREE.ClampToEdgeWrapping; masc.anisotropy = 4;
    const grao = empacota(G, 512, 512); grao.anisotropy = 4; this.U = { uT: { value: 0 }, masc: { value: masc }, grao: { value: grao }, onda: { value: ondas() }, ruido: { value: ruidos() } }; if (NIVEIS[this.nivel].pbr) await this._finas();
    this._materiais(); this._relevo(mapa.scene.getObjectByName('Chao')); this._fixo(mapa.scene); this._torres(pecas.scene); this._curas(); this._plantas(L, flora.scene, plantas.scene); this._mato(); aviso(1); return this;
  }
  async _tex(n, srgb) { const t = await new THREE.TextureLoader().loadAsync(`${A}tex/${n}.webp`); t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; }
  _metal(img, w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data, r = new Uint8Array(w * h); for (let i = 0; i < r.length; i++) r[i] = Math.min(255, d[i * 4 + 2] * 1.25); return r; }
  /** relevo e brilho do metal: só baixa quando o gráfico escolhido usa */
  async _finas() { if (this.T.mn) return; const [cn, mn, mo] = await Promise.all([this._tex('chao_normal'), this._tex('metal_normal'), this._tex('metal_orm')]); Object.assign(this.T, { cn, mn, mo }); }
  /** troca o gráfico na hora, sem recarregar a partida */
  async mudar(nivel) { if (!NIVEIS[nivel] || nivel === this.nivel) return; if (NIVEIS[nivel].pbr) await this._finas(); this.nivel = nivel; this._materiais(); for (const [o, n] of this.vestidas) o.material = this.M[n]; this._mato(); }
  _mato() { const k = NIVEIS[this.nivel].mato; for (const o of this.mato) { o.count = Math.max(1, Math.ceil(o.userData.n * k)); } }
  _materiais() {
    const N = NIVEIS[this.nivel], id = N.pbr + '' + N.fino; if (this.conj[id]) { this.M = this.conj[id]; return; } const t = this.T, U = this.U, L = N.pbr, C = (r, g, b) => new THREE.Color(r, g, b);
    const fosco = o => { if (L) return new THREE.MeshStandardMaterial(o); const { roughness, metalness, normalScale, normalMap, roughnessMap, metalnessMap, envMapIntensity, ...r } = o; return new THREE.MeshLambertMaterial(r); };
    const metal = (r, g, b) => new THREE.MeshStandardMaterial(L ? { color: C(r, g, b), map: t.mc, normalMap: t.mn, roughnessMap: t.mo, metalnessMap: t.mo, metalness: 1, roughness: 1, normalScale: new THREE.Vector2(.8, .8) } : { color: C(r, g, b), map: t.mc, metalness: .55, roughness: .5 });
    const S = this.fixos ||= (() => { const luz = (c, k) => new THREE.MeshBasicMaterial({ color: c.clone().multiplyScalar(k), toneMapped: false }), cristal = c => new THREE.MeshStandardMaterial({ color: c.clone().multiplyScalar(.35), emissive: c, emissiveIntensity: .62, roughness: .15, metalness: 0, envMapIntensity: .8, flatShading: true });   // luz forte demais vira branca na tela: melhor cor cheia, sem passar do ponto
      return { luz_azul: luz(C(.08, .5, 1), 1), luz_verm: luz(C(1, .13, .07), 1), luz_roxa: luz(C(.5, .12, 1), 1), luz_ouro: luz(C(1, .55, .1), 1), cristal_ciano: cristal(C(.05, .75, .9)), cristal_azul: cristal(TIME[0].luz), cristal_verm: cristal(TIME[1].luz), luz_verde: luz(C(.10, .95, .36), 1), cristal_verde: cristal(C(.08, .85, .30)), queda: new THREE.MeshStandardMaterial({ color: C(.75, .92, 1), roughness: .2, normalMap: this.U.onda.value.clone(), transparent: true, opacity: .72, side: THREE.DoubleSide }) }; })();
    this.M = this.conj[id] = { ...S, metal: metal(.62, .68, .76), metal_claro: metal(1.35, 1.4, 1.45), metal_escuro: metal(.24, .27, .32), metal_ouro: metal(1.5, 1.02, .42), tronco: fosco({ color: C(.16, .1, .06), roughness: .9 }), regia: fosco({ color: C(.12, .32, .07), roughness: .5 }), flor: fosco({ color: C(.9, .35, .6), roughness: .5 }),
      pedra: tintaRocha(fosco({ roughness: .9, envMapIntensity: .45 }), U, N.fino), pinheiro: tintaFolha(fosco({ vertexColors: true, roughness: .85, envMapIntensity: .35 }), U, 'pinheiro', N.fino), copa: tintaFolha(fosco({ vertexColors: true, roughness: .8, envMapIntensity: .35 }), U, 'copa', N.fino),
      chao: !N.fino ? tintaPronta(new THREE.MeshLambertMaterial({ map: assaChao(this.r, U, t.so, t.cl) }), U) : tintaChao(fosco({ map: t.so, normalMap: t.cn, normalScale: new THREE.Vector2(.7, .7), roughnessMap: t.co, metalnessMap: t.co, metalness: 1, roughness: 1, emissiveMap: t.cl, emissive: C(1, 1, 1), emissiveIntensity: 1, envMapIntensity: .42 }), U, N.fino), agua: agua(U, N.fino, SOL) };
    this.M.luz_time = this.M.luz_azul; this.M.cristal_time = this.M.cristal_azul; for (const [n, m] of this.folhas || []) this.M[n] = this._folha(m);
  }
  /** planta da floresta: guarda a textura dela, com vento e tom de cada pé */
  _folha(m) { const L = NIVEIS[this.nivel].pbr, o = { map: m.map, color: new THREE.Color(.30, .47, .14), side: THREE.DoubleSide, alphaTest: m.alphaTest || .4 }; return tintaFolha(L ? new THREE.MeshStandardMaterial({ ...o, roughness: .85, envMapIntensity: .4 }) : new THREE.MeshLambertMaterial(o), this.U, 'mato', NIVEIS[this.nivel].fino); }
  _poe(o, n) { o.material = this.M[n]; this.vestidas.push([o, n]); }
  /** altura do chão a cada metro, lida da própria malha */
  _relevo(chao) {
    const W = this.W = 129, H = this.H = 101, h = this.h = new Float32Array(W * H).fill(-9), v = new THREE.Vector3(); chao.updateMatrixWorld(true);
    chao.traverse(o => { if (!o.isMesh) return; const p = o.geometry.attributes.position, n = o.geometry.attributes.normal; for (let i = 0; i < p.count; i++) { if (n.getY(i) < .2) continue; v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); const x = Math.round(v.x) + 64, z = Math.round(v.z) + 50; if (x >= 0 && z >= 0 && x < W && z < H) h[z * W + x] = Math.max(h[z * W + x], v.y); } }); for (let i = 0; i < h.length; i++) if (h[i] < -5) h[i] = 0;
  }
  altura(x, z) { const W = this.W, a = lim(x + 64, 0, W - 1.01), b = lim(z + 50, 0, this.H - 1.01), i = a | 0, j = b | 0, u = a - i, v = b - j, h = this.h, k = j * W + i; return (h[k] * (1 - u) + h[k + 1] * u) * (1 - v) + (h[k + W] * (1 - u) + h[k + W + 1] * u) * v; }
  _veste(o, time) { const n = o.material.name; return n === 'luz_time' ? (time ? 'luz_verm' : 'luz_azul') : n === 'cristal_time' ? (time ? 'cristal_verm' : 'cristal_azul') : this.M[n] ? n : 'metal'; }
  _fixo(cena) {
    const L = [], tochas = [], fora = []; cena.traverse(o => { if (o.isMesh) L.push(o); }); let yAgua = -.2;
    for (const o of L) {
      const nome = o.parent && /^(Agua|Cachoeira|Chao)/.test(o.parent.name) ? o.parent.name : o.name, n = /^Cachoeira/.test(nome) ? 'queda' : this._veste(o, 0); o.updateMatrixWorld(true);
      if (/^Agua/.test(nome)) { o.geometry.computeBoundingBox(); yAgua = o.geometry.boundingBox.max.y + o.matrixWorld.elements[13]; fora.push(o); continue; }
      if (n === 'metal' && o.material.name === 'fogo') { const p = o.geometry.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); let q = tochas.find(q => Math.hypot(q.x / q.n - v.x, q.z / q.n - v.z) < 1.2); if (!q) tochas.push(q = { x: 0, z: 0, y: 99, n: 0, s: 1.15 }); q.x += v.x; q.z += v.z; q.n++; q.y = Math.min(q.y, v.y); } fora.push(o); continue; }
      if (n !== 'queda' && o.geometry.index?.count > 15000) { const m = n !== 'chao'; for (const q of this._fatia(o)) { this._poe(q, n); q.castShadow = m && !q.material.isMeshBasicMaterial; q.receiveShadow = !q.material.isMeshBasicMaterial; } fora.push(o); continue; }
      this._poe(o, n); o.castShadow = n !== 'queda' && n !== 'chao'; o.receiveShadow = !o.material.isMeshBasicMaterial; o.matrixAutoUpdate = false; if (n === 'queda') o.renderOrder = 2;
    }
    for (const o of fora) o.removeFromParent(); this.g.add(cena); if (tochas.length) this.g.add(fogo({ uT: this.U.uT, ruido: this.U.ruido }, tochas.map(q => ({ x: q.x / q.n, y: q.y, z: q.z / q.n, s: q.s })))); this._lago(yAgua);
  }
  /** corta uma malha grande em 15 pedaços (mesmos vértices, índices separados): a câmera só desenha os que aparecem */
  _fatia(o) {
    const g = o.geometry, p = g.attributes.position, I = g.index.array, M = o.matrixWorld, v = new THREE.Vector3(), F = new Map(), cel = new Uint8Array(p.count); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(M); cel[i] = lim(Math.floor((v.x + 66) / 26.4), 0, 4) + 5 * lim(Math.floor((v.z + 52) / 34.7), 0, 2); }
    for (let i = 0; i < I.length; i += 3) { const k = cel[I[i]]; let L = F.get(k); if (!L) F.set(k, L = []); L.push(I[i], I[i + 1], I[i + 2]); }
    return [...F.values()].map(L => { const q = new THREE.BufferGeometry(); for (const n in g.attributes) q.setAttribute(n, g.attributes[n]); q.setIndex(L.length && p.count > 65535 ? new THREE.BufferAttribute(new Uint32Array(L), 1) : new THREE.BufferAttribute(new Uint16Array(L), 1)); const b = new THREE.Box3(); for (const i of L) b.expandByPoint(v.fromBufferAttribute(p, i)); q.boundingBox = b; q.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); const m = new THREE.Mesh(q); m.matrixAutoUpdate = false; m.matrix.copy(M); this.g.add(m); return m; });
  }
  /** lâmina d'água só onde há lago: a beira de verdade quem desenha é a máscara, então a margem sai lisa */
  _lago(y) {
    const P = [], I = [], d = (x, z) => this.dl[lim(z, 0, 103) * 132 + lim(x, 0, 131)]; for (let z = 0; z < 104; z += 2) for (let x = 0; x < 132; x += 2) { let m = 9; for (let j = -1; j < 3; j++) for (let i = -1; i < 3; i++) m = Math.min(m, d(x + i, z + j)); if (m > .15) continue; const k = P.length / 3; P.push(x - 66, y, z - 52, x - 64, y, z - 52, x - 64, y, z - 50, x - 66, y, z - 50); I.push(k, k + 3, k + 2, k, k + 2, k + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setIndex(I); const o = new THREE.Mesh(g); this._poe(o, 'agua'); o.renderOrder = 1; o.matrixAutoUpdate = false; this.g.add(o);
  }
  _torres(cena) {
    this.pecas = cena; this.vestidas = this.vestidas.filter(([o]) => !o.userData.torre);
    this.torres = []; const V = new THREE.Vector3();
    const poe = (base, p, time, y) => { const g = new THREE.Group(); g.position.set(p.x, y, p.z); const partes = {}; for (const o of cena.children) { if (!o.name.startsWith(base)) continue; const c = o.clone(true); c.traverse(q => { if (q.isMesh) { q.userData.torre = true; this._poe(q, this._veste(q, time)); q.castShadow = q.receiveShadow = !q.material.isMeshBasicMaterial; } }); partes[o.name.slice(base.length + 1) || 'corpo'] = c; g.add(c); } this.g.add(g); return { g, partes, time, base, x: p.x, z: p.z, cai: 0, viva: true }; };
    for (const t of MAPA.torres) this.torres.push(poe('Torre', t, t.time, this.altura(t.x, t.z))); MAPA.nucleos.forEach((n, i) => this.torres.push(poe('Nucleo', n, i, this.altura(n.x, n.z))));
  }
  /** cruzes verdes que giram atrás das torres e as duas bases de cura guardadas pelo monstro */
  _curas() {
    const s = new THREE.Shape(), a = .17, b = .52; [[-a, b], [a, b], [a, a], [b, a], [b, -a], [a, -a], [a, -b], [-a, -b], [-a, -a], [-b, -a], [-b, a], [-a, a]].forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); const g = new THREE.ExtrudeGeometry(s, { depth: .16, bevelEnabled: true, bevelThickness: .05, bevelSize: .05, bevelSegments: 2, steps: 1 }).translate(0, 0, -.08);
    const mc = new THREE.MeshLambertMaterial({ color: 0x0bb548, emissive: 0x04a03a, emissiveIntensity: .5 }); this.cruz = new THREE.InstancedMesh(g, mc, MAPA.cruzes.length); this.cruz.frustumCulled = false; this.g.add(this.cruz); this.cruzK = MAPA.cruzes.map(() => 0);
    const pede = new THREE.LatheGeometry([[.78, -.06], [.70, .06], [.62, .10], [0, .10]].map(p => new THREE.Vector2(...p)), 20), base = new THREE.LatheGeometry([[3.4, -.15], [3.25, .10], [2.85, .14], [2.75, .21], [2.45, .21], [2.35, .17], [0, .17]].map(p => new THREE.Vector2(...p)), 40), anel = new THREE.RingGeometry(2.5, 2.68, 48).rotateX(-Math.PI / 2), fio = new THREE.RingGeometry(.60, .67, 24).rotateX(-Math.PI / 2), sinal = new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2), pil = new THREE.CylinderGeometry(.20, .30, .75, 8), cri = new THREE.OctahedronGeometry(.24).scale(1, 1.7, 1);
    const poe = (geo, m, x, y, z, k = 1, ry = 0) => { const o = new THREE.Mesh(geo); this._poe(o, m); o.position.set(x, y, z); o.scale.setScalar(k); o.rotation.y = ry; o.castShadow = m === 'metal_escuro' && geo === pil; o.receiveShadow = !o.material.isMeshBasicMaterial; o.updateMatrix(); o.matrixAutoUpdate = false; this.g.add(o); return o; };
    for (const c of MAPA.cruzes) { const y = this.altura(c.x, c.z); poe(pede, 'metal_escuro', c.x, y, c.z); poe(fio, 'luz_verde', c.x, y + .115, c.z); }
    for (const c of MAPA.fontes) for (let j = -6; j <= 6; j++) for (let i = -6; i <= 6; i++) { const x = Math.round(c.x) + i, z = Math.round(c.z) + j, k = (z + 50) * this.W + x + 64; if (Math.hypot(x - c.x, z - c.z) < 5.1 && k >= 0 && k < this.h.length) this.h[k] = .31; }
    for (const c of MAPA.santuarios) { const y = this.altura(c.x, c.z); poe(base, 'metal_escuro', c.x, y, c.z); poe(anel, 'luz_verde', c.x, y + .222, c.z); poe(sinal, 'luz_verde', c.x, y + .185, c.z, 2.3); for (let i = 0; i < 6; i++) { const w = i / 6 * Math.PI * 2 + .52, x = c.x + Math.cos(w) * 3.05, z = c.z + Math.sin(w) * 3.05; poe(pil, 'metal_escuro', x, y + .42, z); poe(cri, 'cristal_verde', x, y + 1.12, z); }
      for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) if (Math.hypot(i, j) < 3.1) this.h[(Math.round(c.z) + 50 + j) * this.W + Math.round(c.x) + 64 + i] = y + .19; }
  }
  /** cruzes da partida: gira, balança e some quando alguém pega (sem partida, todas aparecem) */
  curas(dt, L, t) { const m = this._m4 ||= new THREE.Matrix4(), q = this._q ||= new THREE.Quaternion(), p = this._p ||= new THREE.Vector3(), s = this._s ||= new THREE.Vector3(), Y = this._Y ||= new THREE.Vector3(0, 1, 0); MAPA.cruzes.forEach((c, i) => { const viva = !L || t >= L[i].em, k = this.cruzK[i] += ((viva ? 1 : 0) - this.cruzK[i]) * Math.min(1, dt * 9); this.cruz.setMatrixAt(i, m.compose(p.set(c.x, this.altura(c.x, c.z) + 1.05 + .12 * Math.sin(this.t * 2.2 + i), c.z), q.setFromAxisAngle(Y, this.t * 1.9 + i), s.setScalar(Math.max(.001, k * 1.12)))); }); this.cruz.instanceMatrix.needsUpdate = true; }
  _plantas(L, flora, plantas) {
    const vaga = i => !MAPA.cruzes.some(c => Math.hypot(i[0] - c.x, i[2] - c.z) < 1.4) && !MAPA.santuarios.some(c => Math.hypot(i[0] - c.x, i[2] - c.z) < 4.2);
    this.folhas = new Map(); const nomeDe = (m, obj) => { if (/^(Rocha|Seixo)/.test(obj)) return 'pedra'; if (/^(Pinheiro|Copa)/.test(obj) && this.M[m.name]) return m.name; const n = 'f_' + m.name; if (!this.folhas.has(n)) { this.folhas.set(n, m); this.M[n] = this._folha(m); } return n; };
    const NX = 4, NZ = 3, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3();
    for (const [nome, I] of Object.entries(L.instancias)) {
      const o = flora.getObjectByName(nome) || plantas.getObjectByName(nome); if (!o) continue; const malhas = []; o.updateMatrixWorld(true); o.traverse(c => { if (c.isMesh) malhas.push(c); }); const inv = o.matrixWorld.clone().setPosition(0, 0, 0), B = new Map(); for (const i of I) { if (!vaga(i)) continue; const k = lim(Math.floor((i[0] + 64) / 128 * NX), 0, NX - 1) + NX * lim(Math.floor((i[2] + 50) / 100 * NZ), 0, NZ - 1); (B.get(k) || B.set(k, []).get(k)).push(i); }
      for (const G of B.values()) for (const c of malhas) { const im = new THREE.InstancedMesh(c.geometry, undefined, G.length); G.forEach((i, k) => { m4.compose(p.set(i[0], i[1], i[2]), q.setFromEuler(e.set(0, i[3], 0)), s.setScalar(i[4])); im.setMatrixAt(k, m4.multiply(inv)); }); im.computeBoundingSphere(); this._poe(im, nomeDe(c.material, nome)); im.userData.n = G.length; if (/^Capim|Samambaia|Seixo|Flores/.test(nome)) this.mato.push(im); im.castShadow = !/Capim[012]|Flores|Seixo/.test(nome); im.receiveShadow = true; this.g.add(im); }
    }
  }
  caiu(time, x, z) { const t = this.torres.find(t => t.time === time && Math.hypot(t.x - x, t.z - z) < .6); if (t && t.viva) { t.viva = false; t.cai = .001; } return t; }
  /** devolve true quando a sombra parada precisa ser refeita */
  atualizar(dt) {
    this.t += dt; const t = this.t; this.U.uT.value = t; const q = this.M.queda.normalMap; q.offset.y = -t * .9; q.repeat.set(2, 1.4); let sombra = false;
    for (const k of this.torres) {
      const P = k.partes; if (k.viva) { if (P.cristal) { P.cristal.position.y = (P.cristal.userData.y ??= P.cristal.position.y) + .12 * Math.sin(t * 1.7 + k.x); P.cristal.rotation.y = t * .6; } if (P.anel) P.anel.rotation.y = -t * .5; if (P.anel1) { P.anel1.rotation.set(1.1 + .1 * Math.sin(t * .3), t * .35, 0); P.anel2.rotation.set(-.9, .5 - t * .28, .4); P.anel3.rotation.set(.25, t * .22, .3 * Math.sin(t * .4)); } }
      else if (k.cai < 1) { k.cai = Math.min(1, k.cai + dt / 1.6); const c = k.cai; k.g.rotation.z = .16 * c * (k.time ? -1 : 1); k.g.position.y = this.altura(k.x, k.z) - (k.base === 'Torre' ? 3.5 : 2.4) * c * c; for (const n in P) if (n !== 'corpo') { P[n].position.y -= dt * 4 * c; P[n].scale.setScalar(1 - c); } if (c >= 1) sombra = true; }
    } return sombra;
  }
}
