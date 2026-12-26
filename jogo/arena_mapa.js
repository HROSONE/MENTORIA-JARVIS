// ARENA HRYZ, cenário: junta o que saiu do Blender (videos/biblioteca3d/cenarios/arena_hryz) e veste com as pinturas.
// Nada aqui se mexe por conta própria além da água, dos cristais e do fogo: as sombras do sol são calculadas uma vez só (e de novo quando cai uma torre).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MAPA } from './arena_regras.js';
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
function ondas(n = 128) {
  const h = new Float32Array(n * n), L = [[1, 2, .9, .3], [3, -2, .55, 1.7], [-4, 3, .4, 4.1], [5, 5, .28, 2.2], [-7, 2, .22, .8], [6, -9, .16, 5.2], [11, 4, .1, 3.3]];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) for (const [a, b, k, f] of L) h[y * n + x] += k * Math.sin((a * x + b * y) / n * Math.PI * 2 + f);
  const d = new Uint8Array(n * n * 4), H = (x, y) => h[((y + n) % n) * n + (x + n) % n]; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const X = (H(x - 1, y) - H(x + 1, y)) * 2.2, Y = (H(x, y - 1) - H(x, y + 1)) * 2.2, l = Math.hypot(X, Y, 1), i = (y * n + x) * 4; d[i] = (X / l * .5 + .5) * 255; d[i + 1] = (Y / l * .5 + .5) * 255; d[i + 2] = (1 / l * .5 + .5) * 255; d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

export class MapaArena {
  constructor(renderer, { leve = false } = {}) { this.r = renderer; this.leve = leve; this.g = new THREE.Group(); this.t = 0; this.gira = []; }

  async carregar(aviso = () => {}) {
    const gl = new GLTFLoader(), tl = new THREE.TextureLoader(), lv = this.leve ? '_leve' : ''; let feito = 0; const conta = p => p.then(v => { aviso(++feito / 15); return v; });
    const tex = (n, srgb) => conta(tl.loadAsync(`${A}tex/${n}.webp`)).then(t => { t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = this.leve ? 2 : 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    const [mapa, pecas, flora, plantas, L, cc, cl, cn, co, mc, mn, mo, pc, pn] = await Promise.all([conta(gl.loadAsync(A + 'arena_mapa.glb')), conta(gl.loadAsync(A + 'arena_pecas.glb')), conta(gl.loadAsync(A + 'arena_flora.glb')), conta(gl.loadAsync(F + 'floresta_plantas.glb')), conta(fetch(A + 'arena_plantas.json').then(r => r.json())), tex('chao_cor' + lv, true), tex('chao_luz', true), tex('chao_normal'), tex('chao_orm'), tex('metal_cor', true), tex('metal_normal'), tex('metal_orm'), tex('pedra_cor', true), tex('pedra_normal')]);
    this._materiais({ cc, cl, cn, co, mc, mn, mo, pc, pn }); this._relevo(mapa.scene.getObjectByName('Chao')); this._fixo(mapa.scene); this._torres(pecas.scene); this._plantas(L, flora.scene, plantas.scene); aviso(1); return this;
  }
  _materiais(t) {
    const P = o => { const m = new THREE.MeshStandardMaterial(o); if (this.leve) { m.normalMap = null; m.roughnessMap = m.metalnessMap = null; if (o.metalnessMap) { m.metalness = .55; m.roughness = .5; } } return m; }, metal = (r, g, b) => P({ color: new THREE.Color(r, g, b), map: t.mc, normalMap: t.mn, roughnessMap: t.mo, metalnessMap: t.mo, metalness: 1, roughness: 1, normalScale: new THREE.Vector2(.8, .8) }), luz = (c, k) => new THREE.MeshBasicMaterial({ color: c.clone().multiplyScalar(k), toneMapped: false }), cristal = c => new THREE.MeshStandardMaterial({ color: c.clone().multiplyScalar(.35), emissive: c, emissiveIntensity: .62, roughness: .15, metalness: 0, envMapIntensity: .8, flatShading: true });   // luz forte demais vira branca na tela: melhor cor cheia, sem passar do ponto
    this.onda = ondas();
    this.M = {
      metal: metal(.62, .68, .76), metal_claro: metal(1.35, 1.4, 1.45), metal_escuro: metal(.24, .27, .32), metal_ouro: metal(1.5, 1.02, .42), luz_azul: luz(new THREE.Color(.08, .5, 1), 1), luz_verm: luz(new THREE.Color(1, .13, .07), 1), luz_roxa: luz(new THREE.Color(.5, .12, 1), 1), luz_ouro: luz(new THREE.Color(1, .55, .1), 1), cristal_ciano: cristal(new THREE.Color(.05, .75, .9)), cristal_azul: cristal(TIME[0].luz), cristal_verm: cristal(TIME[1].luz),
      pedra: P({ map: t.pc, normalMap: t.pn, roughness: .88 }), pinheiro: P({ vertexColors: true, color: new THREE.Color(.42, .5, .34), roughness: .85, envMapIntensity: .5 }), copa: P({ vertexColors: true, color: new THREE.Color(.42, .5, .36), roughness: .8, envMapIntensity: .5 }), tronco: P({ color: new THREE.Color(.16, .1, .06), roughness: .9 }), regia: P({ color: new THREE.Color(.1, .3, .08), roughness: .5 }), flor: P({ color: new THREE.Color(.9, .35, .6), roughness: .5 }), fogo: luz(new THREE.Color(1, .42, .08), 1),
      chao: P({ map: t.cc, normalMap: t.cn, roughnessMap: t.co, metalnessMap: t.co, metalness: 1, roughness: 1, emissiveMap: t.cl, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: 1.5 }),
      agua: new THREE.MeshStandardMaterial({ color: new THREE.Color(.03, .24, .29), roughness: .08, metalness: 0, normalMap: this.onda, normalScale: new THREE.Vector2(.35, .35), transparent: true, opacity: .74, envMapIntensity: 1.6 }),
      queda: new THREE.MeshStandardMaterial({ color: new THREE.Color(.75, .92, 1), roughness: .2, normalMap: this.onda.clone(), transparent: true, opacity: .72, side: THREE.DoubleSide }),
    };
    const pd = t.pc; this.M.chao.onBeforeCompile = sh => { sh.uniforms.grao = { value: pd }; sh.fragmentShader = 'uniform sampler2D grao;\n' + sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n vec3 _q = texture2D(grao, vMapUv * vec2(37., 29.)).rgb, _w = texture2D(grao, vMapUv.yx * vec2(9.3, 13.1)).rgb; diffuseColor.rgb *= clamp(.42 + 1.75 * dot(_q, vec3(.333)), .5, 1.6) * clamp(.72 + .85 * dot(_w, vec3(.333)), .7, 1.35);'); };   // grão fino: de perto o chão não embaça
    if (this.leve) { this.M.chao.metalness = 0; this.M.chao.roughness = .85; } this.M.luz_time = this.M.luz_azul; this.M.cristal_time = this.M.cristal_azul;
  }
  /** altura do chão a cada metro, lida da própria malha */
  _relevo(chao) {
    const W = this.W = 129, H = this.H = 101, h = this.h = new Float32Array(W * H).fill(-9), v = new THREE.Vector3(); chao.updateMatrixWorld(true);
    chao.traverse(o => { if (!o.isMesh) return; const p = o.geometry.attributes.position, n = o.geometry.attributes.normal; for (let i = 0; i < p.count; i++) { if (n.getY(i) < .2) continue; v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); const x = Math.round(v.x) + 64, z = Math.round(v.z) + 50; if (x >= 0 && z >= 0 && x < W && z < H) h[z * W + x] = Math.max(h[z * W + x], v.y); } }); for (let i = 0; i < h.length; i++) if (h[i] < -5) h[i] = 0;
  }
  altura(x, z) { const W = this.W, a = lim(x + 64, 0, W - 1.01), b = lim(z + 50, 0, this.H - 1.01), i = a | 0, j = b | 0, u = a - i, v = b - j, h = this.h, k = j * W + i; return (h[k] * (1 - u) + h[k + 1] * u) * (1 - v) + (h[k + W] * (1 - u) + h[k + W + 1] * u) * v; }
  _veste(o, time) { const n = o.material.name; return n === 'luz_time' ? (time ? this.M.luz_verm : this.M.luz_azul) : n === 'cristal_time' ? (time ? this.M.cristal_verm : this.M.cristal_azul) : this.M[n] || this.M.metal; }
  _fixo(cena) {
    const L = []; cena.traverse(o => { if (o.isMesh) L.push(o); });
    for (const o of L) {
      const nome = o.parent && /^(Agua|Cachoeira|Chao)/.test(o.parent.name) ? o.parent.name : o.name, m = o.material = /^Cachoeira/.test(nome) ? this.M.queda : this._veste(o, 0); o.updateMatrixWorld(true);
      if (/^Agua/.test(nome)) { const p = o.geometry.attributes.position, uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { uv[i * 2] = p.getX(i) / 7; uv[i * 2 + 1] = p.getZ(i) / 7; } o.geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); }
      o.castShadow = m !== this.M.agua && m !== this.M.queda && m !== this.M.chao; o.receiveShadow = !m.isMeshBasicMaterial; o.matrixAutoUpdate = false; if (m === this.M.agua) o.renderOrder = 1; if (m === this.M.queda) o.renderOrder = 2;
    } this.g.add(cena);
  }
  _torres(cena) {
    this.pecas = cena;
    this.torres = []; const V = new THREE.Vector3();
    const poe = (base, p, time, y) => { const g = new THREE.Group(); g.position.set(p.x, y, p.z); const partes = {}; for (const o of cena.children) { if (!o.name.startsWith(base)) continue; const c = o.clone(true); c.traverse(q => { if (q.isMesh) { q.material = this._veste(q, time); q.castShadow = q.receiveShadow = !q.material.isMeshBasicMaterial; } }); partes[o.name.slice(base.length + 1) || 'corpo'] = c; g.add(c); } this.g.add(g); return { g, partes, time, base, x: p.x, z: p.z, cai: 0, viva: true }; };
    for (const t of MAPA.torres) this.torres.push(poe('Torre', t, t.time, this.altura(t.x, t.z))); MAPA.nucleos.forEach((n, i) => this.torres.push(poe('Nucleo', n, i, this.altura(n.x, n.z))));
  }
  _plantas(L, flora, plantas) {
    const mapaM = new Map(), folha = m => { if (mapaM.has(m)) return mapaM.get(m); let n = this.M[m.name]; if (!n) { n = m; m.roughness = Math.max(.7, m.roughness); if (this.leve) m.normalMap = null; m.side = /Folhagem|Planta/.test(m.name) ? THREE.DoubleSide : m.side; if (/Folhagem|Planta/.test(m.name)) { m.color.setRGB(1.5, 1.95, 1.05); m.envMapIntensity = .6; } else m.color.multiplyScalar(1.15); } mapaM.set(m, n); return n; };
    const NX = 4, NZ = 3, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3();
    for (const [nome, I] of Object.entries(L.instancias)) {
      const o = flora.getObjectByName(nome) || plantas.getObjectByName(nome); if (!o) continue; if (this.leve && /^Capim[012]|Samambaia|Seixo/.test(nome)) I.splice(0, I.length, ...I.filter((_, i) => i % 3 === 0)); const malhas = []; o.updateMatrixWorld(true); o.traverse(c => { if (c.isMesh) malhas.push(c); }); const inv = o.matrixWorld.clone().setPosition(0, 0, 0), B = new Map(); for (const i of I) { const k = lim(Math.floor((i[0] + 64) / 128 * NX), 0, NX - 1) + NX * lim(Math.floor((i[2] + 50) / 100 * NZ), 0, NZ - 1); (B.get(k) || B.set(k, []).get(k)).push(i); }
      for (const G of B.values()) for (const c of malhas) { const im = new THREE.InstancedMesh(c.geometry, folha(c.material), G.length); G.forEach((i, k) => { m4.compose(p.set(i[0], i[1], i[2]), q.setFromEuler(e.set(0, i[3], 0)), s.setScalar(i[4])); im.setMatrixAt(k, m4.multiply(inv)); }); im.computeBoundingSphere(); im.castShadow = !/Capim[012]|Flores|Seixo/.test(nome); im.receiveShadow = true; this.g.add(im); }
    }
  }
  caiu(time, x, z) { const t = this.torres.find(t => t.time === time && Math.hypot(t.x - x, t.z - z) < .6); if (t && t.viva) { t.viva = false; t.cai = .001; } return t; }
  /** devolve true quando a sombra parada precisa ser refeita */
  atualizar(dt) {
    this.t += dt; const t = this.t; this.onda.offset.set(t * .018, t * .011); const q = this.M.queda.normalMap; q.offset.y = -t * .9; q.repeat.set(2, 1.4); let sombra = false; const f = 1 + .12 * Math.sin(t * 11) + .08 * Math.sin(t * 17.3); this.M.fogo.color.setRGB(1, .5 * f, .1 * f);
    for (const k of this.torres) {
      const P = k.partes; if (k.viva) { if (P.cristal) { P.cristal.position.y = (P.cristal.userData.y ??= P.cristal.position.y) + .12 * Math.sin(t * 1.7 + k.x); P.cristal.rotation.y = t * .6; } if (P.anel) P.anel.rotation.y = -t * .5; if (P.anel1) { P.anel1.rotation.set(1.1 + .1 * Math.sin(t * .3), t * .35, 0); P.anel2.rotation.set(-.9, .5 - t * .28, .4); P.anel3.rotation.set(.25, t * .22, .3 * Math.sin(t * .4)); } }
      else if (k.cai < 1) { k.cai = Math.min(1, k.cai + dt / 1.6); const c = k.cai; k.g.rotation.z = .16 * c * (k.time ? -1 : 1); k.g.position.y = this.altura(k.x, k.z) - (k.base === 'Torre' ? 3.5 : 2.4) * c * c; for (const n in P) if (n !== 'corpo') { P[n].position.y -= dt * 4 * c; P[n].scale.setScalar(1 - c); } if (c >= 1) sombra = true; }
    } return sombra;
  }
}
