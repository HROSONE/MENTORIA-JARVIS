// ARENA HRYZ, tudo que existe às dezenas: tropas, monstros da selva, barras de vida, tiros, faíscas e marcas no chão.
// Cada classe de robô é UM desenho só para a tela, não importa quantos haja: as juntas de todos vão numa textura de matrizes e a placa de vídeo dobra braços e pernas.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { TIME } from './arena_mapa.js';
const R = './videos/biblioteca3d/personagens/robos_arena/', CLASSES = { infantaria: 'inf', atirador: 'ati', canhao: 'can', tita: 'tit' }, MAXR = 64, PI = Math.PI, lim = (v, a, b) => Math.max(a, Math.min(b, v)), suave = t => { t = lim(t, 0, 1); return t * t * (3 - 2 * t); };
const giro = (de, para, k) => { let d = (para - de) % (2 * PI); if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; return de + d * Math.min(1, k); };

export class Tropas {
  constructor(cena, altura, { leve = false } = {}) { this.cena = cena; this.altura = altura; this.leve = leve; this.C = {}; this.est = new Map(); this.caindo = []; this._m = new THREE.Matrix4(); this._l = new THREE.Matrix4(); this._e = new THREE.Euler(0, 0, 0, 'YXZ'); }
  async carregar(metal) {
    const g = (await new GLTFLoader().loadAsync(`${R}robos_arena${this.leve ? '_leve' : ''}.glb`)).scene;
    for (const [classe, pre] of Object.entries(CLASSES)) {
      const N = []; g.traverse(o => { if (o.isMesh && o.name.startsWith(pre + '_')) N.push(o); }); const prof = o => { let k = 0; while (o.parent && o.parent !== g) { o = o.parent; k++; } return k; }; N.sort((a, b) => prof(a) - prof(b));
      const partes = N.map(o => ({ nome: o.name.slice(4), pai: N.indexOf(o.parent), p: o.position.clone(), m: new THREE.Matrix4() }));
      const geo = mergeGeometries(N.map((o, i) => { const q = o.geometry.clone(), n = q.attributes.position.count, c = q.attributes.color, cor = new Float32Array(n * 4); for (let k = 0; k < n; k++) { cor[k * 4] = c.getX(k); cor[k * 4 + 1] = c.getY(k); cor[k * 4 + 2] = c.getZ(k); cor[k * 4 + 3] = c.getW(k); } const s = new THREE.BufferGeometry(); s.setAttribute('position', q.attributes.position); s.setAttribute('normal', q.attributes.normal); s.setAttribute('uv', q.attributes.uv); s.setAttribute('pinta', new THREE.BufferAttribute(cor, 4)); s.setAttribute('parte', new THREE.BufferAttribute(new Float32Array(n).fill(i), 1)); s.setIndex(q.index); return s; }));
      const ig = new THREE.InstancedBufferGeometry(); ig.index = geo.index; for (const k in geo.attributes) ig.setAttribute(k, geo.attributes[k]); ig.instanceCount = 0;
      const larg = partes.length * 3 + 1, d = new Float32Array(larg * MAXR * 4), tx = new THREE.DataTexture(d, larg, MAXR, THREE.RGBAFormat, THREE.FloatType); tx.needsUpdate = true;
      const mat = new THREE.MeshStandardMaterial({ map: metal.map, metalness: .35, roughness: .4, envMapIntensity: 1.5 }); mat.onBeforeCompile = sh => {
        sh.uniforms.ossos = { value: tx }; sh.uniforms.tinta = { value: [TIME[0].tinta, TIME[1].tinta] }; sh.uniforms.luzT = { value: [new THREE.Color(.1, .62, 1), new THREE.Color(1, .42, .05)] };
        sh.vertexShader = `uniform highp sampler2D ossos; attribute vec4 pinta; attribute float parte; flat varying vec4 vP; flat varying vec3 vI;\n` + sh.vertexShader.replace('#include <beginnormal_vertex>', `int _c = int(parte + .5) * 3; vec4 _a = texelFetch(ossos, ivec2(_c, gl_InstanceID), 0), _b = texelFetch(ossos, ivec2(_c + 1, gl_InstanceID), 0), _d = texelFetch(ossos, ivec2(_c + 2, gl_InstanceID), 0); vI = texelFetch(ossos, ivec2(${larg - 1}, gl_InstanceID), 0).xyz; vP = pinta; vec3 objectNormal = vec3(dot(_a.xyz, normal), dot(_b.xyz, normal), dot(_d.xyz, normal));`).replace('#include <begin_vertex>', 'vec4 _p = vec4(position, 1.); vec3 transformed = vec3(dot(_a, _p), dot(_b, _p), dot(_d, _p));');
        sh.fragmentShader = `uniform vec3 tinta[2]; uniform vec3 luzT[2]; flat varying vec4 vP; flat varying vec3 vI;\n` + sh.fragmentShader.replace('#include <map_fragment>', `vec3 _t = vI.x > .5 ? tinta[1] : tinta[0], _l = vI.x > .5 ? luzT[1] : luzT[0]; vec3 _g = texture2D(map, vMapUv).rgb * 1.35 + .42; diffuseColor.rgb = vP.rgb * _g * 1.55; if (abs(vP.a - .5) < .1) diffuseColor.rgb *= _t * 1.25; if (vP.a > .7) diffuseColor.rgb *= .1;`).replace('#include <emissivemap_fragment>', 'if (vP.a > .9) totalEmissiveRadiance += _l * _l * (.85 + .22 * vI.y); else if (vP.a > .7) totalEmissiveRadiance += vP.rgb * 1.5; totalEmissiveRadiance += vI.z * vec3(.9);');
      };
      const me = new THREE.Mesh(ig, mat); me.frustumCulled = false; me.receiveShadow = true; this.cena.add(me); this.C[classe] = { partes, ig, tx, d, larg, n: 0, ix: Object.fromEntries(partes.map((p, i) => [p.nome, i])) };
    }
  }
  ataca(id, t) { const e = this.est.get(id); if (e) e.at = t; }
  dano(id, t) { const e = this.est.get(id); if (e) e.dor = t; }
  morre(u, t) { const e = this.est.get(u.id); if (e && !e.fim) { e.fim = t; this.caindo.push({ u, e }); } }
  /** V: robôs vivos; t: relógio da partida */
  desenhar(V, t, dt, vista) {
    for (const k in this.C) this.C[k].n = 0;
    for (const u of V) { let e = this.est.get(u.id); if (!e) { e = { fase: (u.id * 1.7) % 6, ry: Math.atan2(u.rx || (u.time ? -1 : 1), u.rz || 0), at: -9, dor: -9, x: u.x, z: u.z, nasce: t, mira: 0 }; this.est.set(u.id, e); } e.visto = t; this._um(u, e, t, dt, vista); }
    this.caindo = this.caindo.filter(({ u, e }) => { if (t - e.fim > 1.1) { this.est.delete(u.id); return false; } this._um(u, e, t, dt, vista); return true; });
    if (this.est.size > 160) for (const [k, e] of this.est) if (t - e.visto > 3) this.est.delete(k);
    for (const k in this.C) { const c = this.C[k]; c.ig.instanceCount = c.n; if (c.n) c.tx.needsUpdate = true; }
  }
  _um(u, e, t, dt, vista) {
    const c = this.C[u.classe]; const an = Math.hypot(u.x - e.x, u.z - e.z); e.x = u.x; e.z = u.z; e.fase += an * (u.classe === 'tita' ? 2.1 : 3.4); e.anda = (e.anda || 0) + ((an > .004 ? 1 : 0) - (e.anda || 0)) * Math.min(1, dt * 9); if (!c || c.n >= MAXR || (vista && !vista(u.x, u.z))) return;
    const alvo = u.alvo && u.vivo ? Math.atan2(u.alvo.x - u.x, u.alvo.z - u.z) : Math.atan2(u.rx || 0, u.rz || .001), frente = u.classe === 'canhao' ? (u.andando ? Math.atan2(u.rx || 0, u.rz || .001) : e.ry) : alvo; if (!e.fim) { e.ry = giro(e.ry, frente, dt * 8); e.mira = giro(e.mira, u.alvo ? alvo - e.ry : 0, dt * 7); }
    const q = {}, s = Math.sin(e.fase), co = Math.cos(e.fase), a = e.anda, A = t - e.at, tr = u.classe; let y = this.altura(u.x, u.z), inc = 0, esc = suave((t - e.nasce) / .35), baixa = 0;
    if (tr === 'canhao') { q.torre = [0, e.mira, 0]; if (A < .5) q.cano = [0, 0, 0, 0, 0, -.22 * (A < .06 ? A / .06 : 1 - suave((A - .06) / .44))]; y += .012 * Math.sin(t * 31 + u.id) * a; }
    else {
      const G = tr === 'tita' ? .42 : .55, amp = G * a; q.coxaD = [-s * amp, 0, 0]; q.coxaE = [s * amp, 0, 0]; q.canelaD = [amp * 1.15 * Math.max(0, -co) + .06, 0, 0]; q.canelaE = [amp * 1.15 * Math.max(0, co) + .06, 0, 0]; q.peD = [s * amp * .45, 0, 0]; q.peE = [-s * amp * .45, 0, 0]; baixa = .045 * a * (1 - Math.abs(s)); q.quadril = [.05 * a, .09 * s * a, 0]; q.tronco = [.05 * a + .012 * Math.sin(t * 2.1 + u.id), -.16 * s * a, 0]; q.bracoD = [s * .4 * a, 0, -.05]; q.bracoE = [-s * .4 * a, 0, .05]; q.maoD = [-.25 - .15 * a, 0, 0]; q.maoE = [-.25 - .15 * a, 0, 0];
      if (tr === 'infantaria') { q.maoE = [-.75, 0, 0]; q.bracoE[0] *= .35; if (A < .55) { const k = A < .14 ? -2.1 * suave(A / .14) : -2.1 + 2.9 * suave((A - .14) / .13); const v = A < .27 ? k : .8 * (1 - suave((A - .27) / .28)); q.bracoD = [v, 0, -.1]; q.maoD = [-.35, 0, 0]; q.tronco[1] = A < .14 ? -.45 * A / .14 : .5 * (1 - suave((A - .2) / .35)); } }
      if (tr === 'atirador') { q.bracoD = [.05, 0, 0]; q.bracoE = [.05, 0, 0]; q.maoD = [0, 0, 0]; q.maoE = [0, 0, 0]; if (A < .35) { const k = .13 * (A < .05 ? A / .05 : 1 - suave((A - .05) / .3)); q.maoD = [-k * 1.4, 0, 0, 0, 0, -k]; q.maoE = [-k, 0, 0, 0, 0, -k * .7]; q.tronco[0] -= k * .4; } }
      if (tr === 'tita' && A < .8) { const k = A < .2 ? -2.4 * suave(A / .2) : A < .34 ? -2.4 + 2.9 * suave((A - .2) / .14) : .5 * (1 - suave((A - .34) / .46)); q.bracoD = [k, 0, -.12]; q.bracoE = [k, 0, .12]; q.maoD = q.maoE = [-.5, 0, 0]; q.tronco[0] = A < .2 ? -.16 * A / .2 : .26 * (1 - suave((A - .3) / .5)); }
    }
    if (e.fim) { const k = suave((t - e.fim) / .4); inc = -1.35 * k; esc = 1; y -= 1.1 * suave((t - e.fim - .55) / .55); }
    const M = this._m, L = this._l, E = this._e, n = c.n++, o = n * c.larg * 4; const esca = Math.max(.01, esc) * (tr === 'canhao' ? 1.15 : tr === 'tita' ? 1.05 : 1.28);
    for (let i = 0; i < c.partes.length; i++) {
      const p = c.partes[i], r = q[p.nome], nv = p.nome === 'nv2' ? 2 : p.nome === 'nv3' ? 3 : 0; L.makeRotationFromEuler(r ? E.set(r[0], r[1], r[2]) : E.set(0, 0, 0)); L.setPosition(p.p.x + (r?.[3] || 0), p.p.y + (r?.[4] || 0), p.p.z + (r?.[5] || 0));
      if (p.pai < 0) { M.makeRotationFromEuler(E.set(inc, e.ry, 0)); M.scale(new THREE.Vector3(esca, esca, esca)); M.setPosition(u.x, y - baixa, u.z); p.m.multiplyMatrices(M, L); } else p.m.multiplyMatrices(c.partes[p.pai].m, L); if (nv && u.nivel < nv) L.copy(p.m).scale(ZERO); else L.copy(p.m);
      const m = L.elements, k = o + i * 12; c.d[k] = m[0]; c.d[k + 1] = m[4]; c.d[k + 2] = m[8]; c.d[k + 3] = m[12]; c.d[k + 4] = m[1]; c.d[k + 5] = m[5]; c.d[k + 6] = m[9]; c.d[k + 7] = m[13]; c.d[k + 8] = m[2]; c.d[k + 9] = m[6]; c.d[k + 10] = m[10]; c.d[k + 11] = m[14];
    }
    const k = o + (c.larg - 1) * 4; c.d[k] = u.time; c.d[k + 1] = u.nivel - 1; c.d[k + 2] = lim(1 - (t - e.dor) / .12, 0, 1) * .5;
  }
}
const ZERO = new THREE.Vector3(1e-5, 1e-5, 1e-5);

/** Bichos da selva PROVISÓRIOS (os do dono entram depois, no lugar destes): golens de pedra com um cristal por dentro */
export class Bichos {
  constructor(cena, altura, mats) { this.cena = cena; this.altura = altura; this.L = new Map(); this.mats = mats; this.geo = this._molde(); this.COR = { azul: 0x3aa0ff, golem: 0x9be04a, fogo: 0xff7a24, forca: 0xb45cff, ouro: 0xffc23a }; }
  _molde() {
    const P = (x, y, z, r, sx = 1, sy = 1, sz = 1, s = 1) => { const g = new THREE.IcosahedronGeometry(r, 1), p = g.attributes.position, m = new Map(); for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(v => v.toFixed(3)).join(); if (!m.has(k)) { s = (s * 16807) % 2147483647; m.set(k, .84 + .3 * (s / 2147483647)); } const f = m.get(k); p.setXYZ(i, p.getX(i) * f * sx + x, p.getY(i) * f * sy + y, p.getZ(i) * f * sz + z); } g.computeVertexNormals(); const uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + p.getZ(i)) * .5, p.getY(i) * .5); return g; };
    return { corpo: mergeGeometries([P(0, .95, 0, .62, 1.1, .95, .85, 3), P(0, 1.55, .22, .34, 1, .9, 1, 9), P(-.24, .3, .02, .24, 1, 1.2, 1.1, 5), P(.24, .3, .02, .24, 1, 1.2, 1.1, 6)]), braco: mergeGeometries([P(0, -.1, 0, .27, 1, 1, 1, 7), P(.06, -.55, .1, .25, .9, 1.2, .9, 8), P(.06, -.88, .2, .3, 1, .9, 1.1, 11)]), luz: mergeGeometries([new THREE.OctahedronGeometry(.17).scale(1, 1.4, .8).translate(0, 1.05, .52).toNonIndexed(), new THREE.OctahedronGeometry(.055).translate(-.12, 1.6, .53).toNonIndexed(), new THREE.OctahedronGeometry(.055).translate(.12, 1.6, .53).toNonIndexed(), new THREE.OctahedronGeometry(.16).scale(.7, 2, .7).rotateZ(.4).translate(-.32, 1.6, -.3).toNonIndexed(), new THREE.OctahedronGeometry(.16).scale(.7, 2.3, .7).rotateZ(-.3).translate(.26, 1.7, -.3).toNonIndexed()]) };
  }
  _cria(u) { const g = new THREE.Group(), pe = u.tipo === 'chefe' ? 2.1 : 1, luz = new THREE.MeshBasicMaterial({ color: new THREE.Color(this.COR[u.especie || u.poder]).multiplyScalar(1.6) }), q = new THREE.Group(); q.add(new THREE.Mesh(this.geo.corpo, this.mats.pedra), new THREE.Mesh(this.geo.luz, luz)); const b = [-1, 1].map(s => { const m = new THREE.Mesh(this.geo.braco, this.mats.pedra); m.position.set(.72 * s, 1.25, 0); m.scale.x = s; q.add(m); return m; }); g.add(q); g.scale.setScalar(pe); this.cena.add(g); return { g, q, b, at: -9, x: u.x, z: u.z, ry: Math.atan2(-u.x, -u.z), f: 0, id: u.id, pe }; }
  ataca(id, t) { for (const e of this.L.values()) if (e.id === id) e.at = t; }
  desenhar(V, t, dt, vista) {
    const viu = new Set(); for (const u of V) { let e = this.L.get(u.id); if (!e) this.L.set(u.id, e = this._cria(u)); viu.add(u.id); e.morto = 0; const d = Math.hypot(u.x - e.x, u.z - e.z); e.x = u.x; e.z = u.z; e.f += d * 3 / e.pe; if (d > .004) e.ry = giro(e.ry, Math.atan2(u.rx || 0, u.rz || .01), dt * 7); else if (u.alvo) e.ry = giro(e.ry, Math.atan2(u.alvo.x - u.x, u.alvo.z - u.z), dt * 7); e.g.visible = !vista || vista(u.x, u.z); const A = t - e.at, k = A < .18 ? -1.9 * A / .18 : A < .3 ? -1.9 + 2.5 * (A - .18) / .12 : A < .7 ? .6 * (1 - (A - .3) / .4) : 0; e.g.position.set(u.x, this.altura(u.x, u.z) + .05 * Math.abs(Math.sin(e.f)), u.z); e.g.rotation.set(0, e.ry, 0); e.q.rotation.set(k < 0 ? k * .06 : .1 * Math.sin(e.f * 1) * 0 + (k > 0 ? k * .25 : 0), .1 * Math.sin(e.f), .03 * Math.sin(t * 1.3 + u.id)); e.b[0].rotation.x = k + .35 * Math.sin(e.f) + .05 * Math.sin(t * 1.6); e.b[1].rotation.x = k - .35 * Math.sin(e.f) + .05 * Math.sin(t * 1.6 + 1); }
    for (const [id, e] of this.L) if (!viu.has(id)) { e.morto += dt; e.g.position.y -= dt * 2.2 * e.pe; e.g.rotation.x = -e.morto * 1.2; if (e.morto > .9) { this.cena.remove(e.g); this.L.delete(id); } }
  }
  limpar() { for (const e of this.L.values()) this.cena.remove(e.g); this.L.clear(); }
}

const quad = () => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = 0; return g; };
class Lote { // desenhos simples em lote: atributos por instância escritos direto
  constructor(cena, max, campos, mat, ordem) { this.max = max; this.g = quad(); this.a = {}; for (const [n, t] of Object.entries(campos)) { this.a[n] = new THREE.InstancedBufferAttribute(new Float32Array(max * t), t); this.a[n].setUsage(THREE.DynamicDrawUsage); this.g.setAttribute(n, this.a[n]); } this.m = new THREE.Mesh(this.g, mat); this.m.frustumCulled = false; this.m.renderOrder = ordem; cena.add(this.m); this.n = 0; }
  zera() { this.n = 0; } fecha() { this.g.instanceCount = this.n; for (const k in this.a) this.a[k].needsUpdate = true; }
}
/** barras de vida viradas para a câmera */
export class Barras extends Lote {
  constructor(cena) { super(cena, 140, { pos: 4, dado: 4, cor: 3 }, new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, uniforms: { tela: { value: new THREE.Vector2(1, 1) } }, vertexShader: 'attribute vec4 pos; attribute vec4 dado; attribute vec3 cor; uniform vec2 tela; varying vec2 u; varying vec4 d; varying vec3 c; varying vec2 px; void main(){ vec4 p = projectionMatrix * viewMatrix * vec4(pos.xyz, 1.); u = position.xy * .5 + .5; d = dado; c = cor; px = vec2(pos.w, dado.w); p.xy += position.xy * px / tela * p.w; gl_Position = p; }', fragmentShader: 'varying vec2 u; varying vec4 d; varying vec3 c; varying vec2 px; void main(){ vec2 q = u * px; vec2 b = min(q, px - q); if (min(b.x, b.y) < 1.3) { gl_FragColor = vec4(.01, .02, .04, .92); return; } float x = u.x * max(1., d.x + d.y); vec3 k = x < d.x ? mix(c, vec3(1.), .28 * step(.55, u.y)) : x < d.x + d.y ? vec3(.92, .95, 1.) : vec3(.05, .07, .1); if (d.z > 1.5 && fract(u.x * d.z) < 1.4 * d.z / px.x) k *= .35; gl_FragColor = vec4(k, .96); }' }), 30); }
  poe(x, y, z, larg, alt, vida, escudo, seg, cor) { if (this.n >= this.max) return; const i = this.n++; this.a.pos.setXYZW(i, x, y, z, larg); this.a.dado.setXYZW(i, vida, escudo, seg, alt); this.a.cor.setXYZ(i, cor[0], cor[1], cor[2]); }
}
/** marcas no chão: 0 sombra, 1 onda que abre, 2 anel do herói, 3 área de aviso, 4 clarão */
export class Marcas extends Lote {
  constructor(cena, altura) { super(cena, 200, { pos: 4, dado: 4, cor: 4 }, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, vertexShader: 'attribute vec4 pos; attribute vec4 dado; attribute vec4 cor; varying vec2 u; varying vec4 d; varying vec4 c; void main(){ u = position.xy; d = dado; c = cor; float s = sin(dado.z), k = cos(dado.z); vec2 q = position.xy * vec2(1., dado.w); vec3 p = pos.xyz + vec3(q.x * k + q.y * s, 0., -q.x * s + q.y * k) * pos.w; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }', fragmentShader: 'varying vec2 u; varying vec4 d; varying vec4 c; void main(){ float r = length(u); if (r > 1.) discard; vec3 k = c.rgb; float a = 0., m = 0.; if (d.x < .5) { a = c.a * smoothstep(1., .25, r); gl_FragColor = vec4(0., 0., 0., a); return; } if (d.x < 1.5) { float q = d.y; m = smoothstep(.72, .97, r) * smoothstep(1., .97, r) + .22 * r * r; m *= (1. - q) * c.a; } else if (d.x < 2.5) { m = smoothstep(.78, .86, r) * smoothstep(1., .93, r) + .16 * smoothstep(.2, 1., r); float an = atan(u.x, u.y); m += .9 * smoothstep(.62, .7, r) * smoothstep(.8, .74, r) * step(abs(an), .5) * d.y; m *= c.a; a = m * .5; } else if (d.x < 3.5) { m = (.18 + .8 * smoothstep(.93, .97, r) + .22 * step(r, d.y)) * c.a; a = m * .4; } else { m = pow(1. - r, 1.6) * c.a * (1. - d.y); } gl_FragColor = vec4(k * m, a); }' }), 3); this.altura = altura; this.vivas = []; }
  poe(tipo, x, z, raio, cor, forca = 1, k = 0, giro = 0, alonga = 1, y = .06) { if (this.n >= this.max) return; const i = this.n++; this.a.pos.setXYZW(i, x, this.altura(x, z) + y, z, raio); this.a.dado.setXYZW(i, tipo, k, giro, alonga); this.a.cor.setXYZW(i, cor.r, cor.g, cor.b, forca); }
  nasce(tipo, x, z, raio, cor, dur = .5, forca = 1.4, atraso = 0) { this.vivas.push({ tipo, x, z, raio, cor, dur, forca, t: -atraso }); }
  andam(dt) { this.vivas = this.vivas.filter(e => { e.t += dt; if (e.t < 0) return true; const k = e.t / e.dur; if (k >= 1) return false; const r = e.tipo === 1 ? e.raio * (.25 + .75 * (1 - (1 - k) ** 2.4)) : e.raio; this.poe(e.tipo, e.x, e.z, r, e.cor, e.forca, k, 0, 1, .1); return true; }); }
}
/** faíscas e tiros: pontinhos de luz virados para a câmera (esticados na direção em que voam) */
export class Faiscas extends Lote {
  constructor(cena) { super(cena, 420, { pos: 4, vel: 4, cor: 4 }, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec4 pos; attribute vec4 vel; attribute vec4 cor; varying vec2 u; varying vec4 c; void main(){ u = position.xy; c = cor; vec4 p = viewMatrix * vec4(pos.xyz, 1.); vec2 v = (viewMatrix * vec4(vel.xyz, 0.)).xy; float L = length(v); vec2 a = L > .01 ? v / L : vec2(1., 0.), b = vec2(-a.y, a.x); p.xy += (a * position.x * (1. + L * vel.w) + b * position.y) * pos.w; gl_Position = projectionMatrix * p; }', fragmentShader: 'varying vec2 u; varying vec4 c; void main(){ float r = length(u); if (r > 1.) discard; float k = pow(1. - r, 1.7); gl_FragColor = vec4(mix(c.rgb, vec3(1.), .75 * smoothstep(.55, 1., k)) * k * c.a, 1.); }' }), 20); this.v = []; }
  solta(x, y, z, cor, n, { forca = 4, tam = .12, dur = .45, sobe = 2.5, g = 9 } = {}) { for (let i = 0; i < n && this.v.length < 330; i++) { const a = Math.random() * 6.283, f = forca * (.35 + Math.random() * .65); this.v.push({ x, y, z, vx: Math.cos(a) * f, vz: Math.sin(a) * f, vy: sobe * (.3 + Math.random()), g, cor, tam: tam * (.6 + Math.random() * .8), dur: dur * (.6 + Math.random() * .7), t: 0 }); } }
  um(x, y, z, vx, vy, vz, cor, tam, forca = 1, estica = .06) { if (this.n >= this.max) return; const i = this.n++; this.a.pos.setXYZW(i, x, y, z, tam); this.a.vel.setXYZW(i, vx, vy, vz, estica); this.a.cor.setXYZW(i, cor.r, cor.g, cor.b, forca); }
  andam(dt) { this.v = this.v.filter(p => { p.t += dt; if (p.t >= p.dur) return false; p.vy -= p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; const k = 1 - p.t / p.dur; this.um(p.x, p.y, p.z, p.vx, p.vy, p.vz, p.cor, p.tam * (.4 + .6 * k), 1.5 * k); return true; }); }
}
