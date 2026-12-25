// Um plano só de 10 s: o Henrizinho (GLB com esqueleto) anda pela avenida vazia ao pôr do sol. Tudo em Three.js: ?w=1280&h=720&t=segundo
import { THREE, renderer, scene, cam, V, clamp, lerp, ceuHDR, olhar } from '../../cinco_casos/js/util3d.js';
import { criarPos, marca, comecar, TEMPOS } from './motor.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ator, ATORES } from '../../cinco_casos/js/gente.js';
import { fluir } from '../../biblioteca3d/animacoes/fluido.js';
import { grade, ligar, solDaRua } from './luz.js';
const Q = new URLSearchParams(location.search), POS = criarPos(renderer, scene, cam), lente = POS.lente, DUR = 10, DIR = V(-.055, .36, -.93), e5 = u => { u = clamp(u); return u * u * u * (u * (6 * u - 15) + 10); };
const [ceu, glb, D] = await Promise.all([ceuHDR('belfast_sunset_puresky', '2k'), new GLTFLoader().loadAsync('avenida.glb'), ator('davi', ['ParadoPro', 'AndarPro'], { nFios: +(Q.get('fios') || 14000), corCabelo: 0x4a2a18, compFio: .04, pente: 'curto' }), grade('luz.bin')]);
scene.background = ceu.fundo; scene.environment = ceu.ambiente; scene.fog = new THREE.FogExp2(0xe0a878, .0032);
const cidade = new Set(); glb.scene.updateMatrixWorld(true); glb.scene.traverse(o => { if (!o.isMesh) return; const m = o.material; o.castShadow = false; o.receiveShadow = true; o.matrixAutoUpdate = false; if (!/vidro|Optics/i.test(m.name) || !m.transparent) cidade.add(o); if (m.transparent && m.map && /flor|folha|petala|mato/i.test(m.name)) { m.transparent = false; m.alphaTest = .42; m.depthWrite = true; } m.side = THREE.DoubleSide; m.envMapIntensity = /vidro|lataria|Optics/i.test(m.name) ? .45 : .12; for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8; if (/asphalt|calcada|concrete|plaster|brick/i.test(m.name)) { m.normalScale?.multiplyScalar(.45); m.roughness = Math.max(m.roughness, .95); } }); scene.add(glb.scene);
D.grupo.traverse(o => { if (o.isMesh) { o.castShadow = !/cilios|sobrancelha|dentes|lingua/.test(o.material.name); o.receiveShadow = true; } }); scene.add(D.grupo);
D.grupo.traverse(o => { const m = o.material; if (!m) return; if (m.name === 'cabelo' || o === D.fios) { m.envMapIntensity = .05; m.sheen = 0; m.roughness = .52; if (m.name === 'cabelo') m.color.setRGB(1.5, 1.05, .8); } else if (m.name === 'olho') { m.envMapIntensity = .25; m.color.setRGB(.60, .57, .55); } else { m.envMapIntensity = .12; if (m.name === 'roupa') { const f = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { f.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('0.00022 * k * (sin(vRep.x * 5200.0 + vRep.z * 3600.0) * 0.5 + sin(vRep.y * 5200.0) * 0.5) +', '').replace('0.0016 * np', '0.0003 * np').replace('0.0007 * np', '0.0 * np'); }; const k = m.customProgramCacheKey(); m.customProgramCacheKey = () => k + 'liso'; } } });
scene.traverse(o => { if (o.material) [].concat(o.material).forEach(ligar); });
const S = solDaRua(0xffc083, 4.6, DIR, [17, 78, -90, 34], cidade);
// ele anda em linha reta, pelo meio da rua, na direção do sol
const A = V(-.7, 0, 46), B = V(.5, 0, 32.4), pos = t => V().lerpVectors(A, B, clamp(t / DUR));
const PIS = [1.35, 4.1, 6.9, 7.15, 9.2], pisca = t => Math.max(0, ...PIS.map(p => 1 - Math.abs(t - p) / .11));
let quadro = t => { D.andar(t, V().lerpVectors(A, B, -.2), V().lerpVectors(A, B, 1.2), -2, 12);
  const olha = e5((t - 1.0) / 1.1) - e5((t - 3.2) / 1.2); D.girar('head', [0, 1, 0], .50 * olha); D.girar('neck_01', [0, 1, 0], .22 * olha); D.girar('head', [1, 0, 0], -.10 * olha);
  const c = clamp(pisca(t)); D.expressao({ 'eye-left-closure': c, 'eye-right-closure': c, 'eyebrows-left-inner-up': .35 + .35 * olha, 'eyebrows-right-inner-up': .35 + .35 * olha, 'mouth-open': -.14 });
  const o = D.grupo.position.clone(), u = e5((t - 2.2) / 6.4), a = lerp(.42, 3.0, u), r = 1.45 + .9 * Math.sin(Math.PI * u) + 3.6 * u * u, cp = V(o.x + r * Math.sin(a), 1.30 - .28 * Math.sin(Math.PI * Math.min(1, u * 1.5)) + 1.75 * u ** 3, o.z - r * Math.cos(a)), al = V(o.x * (1 - u), 1.27 - .40 * Math.sin(Math.PI * u) - .30 * u ** 3, o.z - .8 * Math.sin(Math.PI * u) - 3.2 * u ** 4);
  olhar(cp, al, lerp(36, 47, u)); cam.far = 700; cam.near = .1; cam.updateProjectionMatrix(); const f = cp.distanceTo(V(o.x, 1.3, o.z)); lente({ foco: f, abertura: lerp(.012, 0, e5(u * 1.5)), brilho: .12, ao: .85, expo: 1.2 }); };
quadro = fluir(ATORES, quadro, DUR);
let ultimo = -9; async function pintar(t) { if (Math.abs(t - ultimo - 1 / 30) > .002 && Q.get('junta') !== '0') { POS.corte(); for (let k = 0; k < 8; k++) await umQuadro(t); } ultimo = t; await umQuadro(t); }
async function umQuadro(t) { comecar(renderer); await quadro(t); scene.updateMatrixWorld(true); marca('pose'); S.quadro(D.grupo, D.grupo.position.clone().setY(.75)); marca('sombra'); POS.ator(D.grupo.position); POS.desenhar(); if (Q.get('crono')) console.log('TEMPOS', t, TEMPOS.join(' | ')); }
window.__quadro = quadro; window.__total = DUR; window.__setTime = t => pintar(+t); window.__frame = async (t, o = {}) => { await pintar(t); return renderer.domElement.toDataURL('image/jpeg', o.jpeg ?? .94); }; window.__ab = { renderer, scene, cam, D, cidade, POS, S, THREE, marca, comecar, TEMPOS }; await pintar(+(Q.get('t') || 0)); window.__ready = true;
