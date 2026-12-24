// Ajudas das cenas 3D: números, sorteio com semente, modelos glTF clonados com pele recolorida, água com raios e partículas.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { renderer, scene, cam, lente } from '../../acaros_travesseiro/js/motor.js';
export { THREE, renderer, scene, cam, lente };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), C = x => new THREE.Color(x);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
export const suave = t => { t = clamp(t); return t * t * (3 - 2 * t); }, I = (a, b, t) => suave((t - a) / (b - a)), sai = t => 1 - Math.pow(1 - clamp(t), 3);
export const gauss = (x, s) => Math.exp(-(x * x) / (2 * s * s));
export const sorteio = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const h2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const ruido = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return lerp(lerp(h2(i, j), h2(i + 1, j), u), lerp(h2(i, j + 1), h2(i + 1, j + 1), u), v); };
export const fbm = (x, y, n = 4) => { let s = 0, a = 0.5; for (let k = 0; k < n; k++) { s += a * ruido(x, y); x = x * 2.03 + 11; y = y * 2.03 + 7; a *= 0.5; } return s; };
const gl = new GLTFLoader(), mods = new Map();
export async function modelo(n) { if (!mods.has(n)) mods.set(n, gl.loadAsync('modelos/' + n + '.glb')); const g = await mods.get(n), o = SkeletonUtils.clone(g.scene); o.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; } }); o.userData.clipes = g.animations; return o; }
/** pele: troca o material por um físico que tira a cor do mapa (sat 0..1) e pinta com `cor`; `molhado` deixa brilhar */
export function pele(o, { cor = 0x8a6a48, sat = 0, molhado = 0.5, ganho = 1.4, trans = 1, extra = {}, so = null } = {}) {
  o.traverse(m => { if (!m.isMesh || (so && !so(m))) return; const a = m.material, u = { cor: { value: C(cor) } }; const n = new THREE.MeshPhysicalMaterial({ map: a.map || null, normalMap: a.normalMap || null, roughness: 1 - molhado * 0.72, clearcoat: molhado * 0.7, clearcoatRoughness: 0.25, side: a.side, transparent: trans < 1, opacity: trans, vertexColors: a.vertexColors, ...extra });
    n.onBeforeCompile = s => { s.uniforms.corPele = u.cor; s.fragmentShader = 'uniform vec3 corPele;\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>\n { float l = dot(diffuseColor.rgb, vec3(0.35, 0.5, 0.15)); diffuseColor.rgb = mix(vec3(l), diffuseColor.rgb, ${sat.toFixed(3)}) * corPele * ${ganho.toFixed(3)}; }`); }; n.customProgramCacheKey = () => `pele${sat}_${ganho}_${trans < 1}`; n.userData.cor = u.cor.value; m.material = n; }); return o;
}
export function clipe(o, i = 0) { const m = new THREE.AnimationMixer(o), a = m.clipAction(o.userData.clipes[i]); a.play(); return t => { m.setTime(((t % a.getClip().duration) + a.getClip().duration) % a.getClip().duration); }; }
export async function ceuHDR(id, res = '4k') { const t = await new RGBELoader().loadAsync(`../biblioteca3d/polyhaven/hdri/${id}_${res}.hdr`); t.mapping = THREE.EquirectangularReflectionMapping; const pm = new THREE.PMREMGenerator(renderer), a = pm.fromEquirectangular(t).texture; return { fundo: t, ambiente: a }; }
export const tex = (u, rep = null, srgb = true) => new Promise(ok => new THREE.TextureLoader().load(u, t => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } ok(t); }));
export function canvasTex(w, h, f, srgb = true) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
/** luz de sol com sombra num quadrado de lado 2*r */
export function sol(cor, k, pos, r = 10, tam = 2048, pai = scene) { const l = new THREE.DirectionalLight(cor, k); l.position.copy(pos); l.castShadow = true; Object.assign(l.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 0.1, far: pos.length() * 3 + r * 2 }); l.shadow.mapSize.set(tam, tam); l.shadow.normalBias = r * 0.002; l.shadow.bias = -0.0004; pai.add(l, l.target); return l; }
/** água: fundo em degradê, raios de luz e partículas em suspensão. esc = tamanho da cena */
export function agua(pai, { topo = 0x3f7f7a, fundo = 0x0a1c1a, esc = 10, n = 500, raios = 7, cor = 0xcfe8d8, tamP = 0.004, semente = 5 } = {}) {
  const R = sorteio(semente), u = { a: { value: C(topo) }, b: { value: C(fundo) }, t: { value: 0 } };
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(esc * 40, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: u, vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform vec3 a, b; uniform float t; varying vec3 d; void main(){ float y = normalize(d).y * 0.5 + 0.5; float n = sin(d.x * 9.0 + t * 0.4) * sin(d.z * 7.0 - t * 0.3) * 0.04; gl_FragColor = vec4(mix(b, a, smoothstep(0.15, 0.95, y + n)), 1.0); }' })); pai.add(ceu);
  const g = new THREE.BufferGeometry(), p = new Float32Array(n * 3), b0 = []; for (let i = 0; i < n; i++) { b0.push([(R() - 0.5) * esc * 3, (R() - 0.5) * esc * 2, (R() - 0.5) * esc * 3, R() * 6.28, 0.4 + R()]); } g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const pt = canvasTex(64, 64, x => { const r = x.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.4, 'rgba(255,255,255,.5)'); r.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = r; x.fillRect(0, 0, 64, 64); });
  const P = new THREE.Points(g, new THREE.PointsMaterial({ map: pt, color: cor, size: esc * tamP * 4, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending })); P.frustumCulled = false; pai.add(P);
  const L = []; const rt = canvasTex(64, 256, (x, w, h) => { const im = x.createImageData(w, h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const a = Math.pow(Math.sin(Math.PI * i / w), 2) * Math.pow(1 - j / h, 1.3) * Math.min(1, j / 20), k = (j * w + i) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = 255; im.data[k + 3] = a * 255; } x.putImageData(im, 0, 0); });
  for (let i = 0; i < raios; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(esc * (0.25 + 0.5 * R()), esc * 3.4), new THREE.MeshBasicMaterial({ map: rt, color: cor, transparent: true, opacity: 0.08, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false })); m.position.set((R() - 0.5) * esc * 3, esc * 0.6, -esc * (0.4 + 1.2 * R())); m.rotation.z = 0.25 + 0.15 * R(); m.userData.f = R() * 6; pai.add(m); L.push(m); }
  return { ceu, P, t(t, c = cam) { u.t.value = t; ceu.position.copy(c.position); for (let i = 0; i < n; i++) { const q = b0[i]; p[i * 3] = q[0] + Math.sin(t * 0.3 * q[4] + q[3]) * esc * 0.05; p[i * 3 + 1] = ((q[1] + esc - t * esc * 0.012 * q[4]) % (esc * 2) + esc * 2) % (esc * 2) - esc; p[i * 3 + 2] = q[2] + Math.cos(t * 0.25 * q[4] + q[3]) * esc * 0.05; } g.attributes.position.needsUpdate = true; for (const m of L) m.material.opacity = 0.07 + 0.045 * Math.sin(t * 0.7 + m.userData.f); } };
}
/** câmera: posição, alvo, abertura do ângulo */
export function olhar(p, a, fov = 35, rol = 0) { cam.up.set(0, 1, 0); cam.position.copy(p); cam.lookAt(a); if (rol) cam.rotateZ(rol); cam.fov = fov; cam.far = Math.max(cam.far, 6000); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); }
/** loft de elipses achatadas ao longo de uma curva: raio(u) => [largura, altura]; exp = quadradice */
export function tuboForma(curva, seg, lados, raio, { exp = 1, cima = V(0, 1, 0) } = {}) {
  const g = new THREE.BufferGeometry(), p = [], uv = [], ix = []; for (let i = 0; i <= seg; i++) { const u = i / seg, c = curva.getPointAt(u), t = curva.getTangentAt(u), s = V().crossVectors(cima, t); if (s.lengthSq() < 1e-6) s.set(1, 0, 0); s.normalize(); const n = V().crossVectors(t, s).normalize(), [a, b] = raio(u); for (let j = 0; j <= lados; j++) { const w = j / lados * Math.PI * 2, x = Math.sign(Math.cos(w)) * Math.pow(Math.abs(Math.cos(w)), exp) * a, y = Math.sign(Math.sin(w)) * Math.pow(Math.abs(Math.sin(w)), exp) * b; p.push(c.x + s.x * x + n.x * y, c.y + s.y * x + n.y * y, c.z + s.z * x + n.z * y); uv.push(j / lados, u); if (i < seg && j < lados) { const k = i * (lados + 1) + j; ix.push(k, k + 1, k + lados + 1, k + 1, k + lados + 2, k + lados + 1); } } }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
