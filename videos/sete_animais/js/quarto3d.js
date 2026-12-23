// Quarto do morcego-vampiro em 3D: quarto realista (../../acaros_travesseiro/js/quarto.js), homem dormindo descalço, morcego procedural.
// Render: node render.js --pagina "quarto3d.html?w=1920&h=1080" --saida midia/qto. Os trechos (segs_qto.json) entram no editor como sequência 'qto'.
import * as THREE from 'three';
import { scene, cam, renderer, lente, desenharTela, capturar, passAO, brilho } from '../../acaros_travesseiro/js/motor.js';
import { construirQuarto, CAMA } from '../../acaros_travesseiro/js/quarto.js';
import { clamp, lerp, mulberry32 } from '../../acaros_travesseiro/js/util.js';
import { criarMorcego } from '../../biblioteca3d/animais/morcego/morcego.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), suave = x => { x = clamp(x); return x * x * (3 - 2 * x); }, inv = (a, b, x) => clamp((x - a) / (b - a)), lp = (a, b, k) => a.clone().lerp(b, k);
const SEG = await (await fetch('segs_qto.json')).json(); let ac = 0; const T0 = SEG.map(([n, d]) => { const o = { n, d, t0: ac }; ac += d; return o; }), TOTAL = ac;

const Q = await construirQuarto(scene, { pessoa: 'dorminhoco', fimEdredom: -0.34, folga: 0.05 }), P = Q.pessoa;
Q.g.traverse(o => { if (o.isMesh && o.material.transparent && Math.abs(o.material.opacity - 0.12) < 0.001) o.visible = false; });      // janela aberta (sem o vidro)
Q.feixe.visible = false; Q.higro.setar?.(24, 60, 0.3);
passAO.updateGtaoMaterial({ radius: 0.25 });
const cheia = new THREE.DirectionalLight(0x8fb2ff, 0.55); cheia.position.set(2.5, 2.5, 2.5); scene.add(cheia);           // preenchimento frio: noite legível
const contra = new THREE.SpotLight(0xbcd4ff, 0, 3, 0.7, 0.6, 1.5); scene.add(contra, contra.target);
const abajur = new THREE.PointLight(0xffb469, 0, 7, 1.6); abajur.position.set(1.25, 1.05, -1.75); abajur.castShadow = true; abajur.shadow.mapSize.set(1024, 1024); abajur.shadow.bias = -0.002; scene.add(abajur);
const halo = brilho('255,200,130', 0.9, 0); halo.position.copy(abajur.position); halo.visible = false; scene.add(halo);   // sprite aditivo vira retângulo preto na oclusão (GTAO): fica fora
const luaDisco = new THREE.Mesh(new THREE.CircleGeometry(0.24, 48), new THREE.MeshBasicMaterial({ color: 0xf3f0dc, fog: false })); luaDisco.position.set(-4.9, 2.30, -2.45); luaDisco.rotation.y = Math.PI / 2; scene.add(luaDisco);
const luaHalo = brilho('190,210,255', 2.4, 0.5); luaHalo.visible = false;
const M = criarMorcego(); scene.add(M.grupo);

function pose({ vira = 0.35, ergue = 0, olhos = 0, resp = 0 } = {}) {
  Q.posePessoa({ vira, ergue, olhos });
  P.dobrar('thigh_l', 0, 24, 7).dobrar('foot_l', 22, 14, 0).dobrar('thigh_r', 0, -10, -2).dobrar('foot_r', 24, -14, 0).dobrar('spine_02', -0.8 * resp, 0, 0);
  P.grupo.updateMatrixWorld(true);
}
// pés lisos: subdivide (tesselação de Phong) os triângulos dos pés, que eram facetados no macro
function subdividir(m, dentro, vezes = 2) {
  let g = m.geometry; const NA = ['position', 'normal', 'uv', 'skinIndex', 'skinWeight'];
  for (let it = 0; it < vezes; it++) {
    const A = {}, arr = {}; for (const n of NA) if (g.attributes[n]) { A[n] = g.attributes[n]; arr[n] = []; for (let i = 0; i < A[n].count; i++) for (let c = 0; c < A[n].itemSize; c++) arr[n].push(A[n].getComponent(i, c)); }
    let nv = A.position.count; const idx = g.index.array, out = [], meio = new Map(), v3 = (n, i) => V(arr[n][i * 3], arr[n][i * 3 + 1], arr[n][i * 3 + 2]);
    const mid = (a, b) => { const k = a < b ? a * 1e7 + b : b * 1e7 + a; if (meio.has(k)) return meio.get(k); const pa = v3('position', a), pb = v3('position', b), na = v3('normal', a), nb = v3('normal', b), pm = lp(pa, pb, 0.5), q = pm.clone();
      const da = pm.clone().sub(pa).dot(na), db = pm.clone().sub(pb).dot(nb); q.addScaledVector(na, -da * 0.40).addScaledVector(nb, -db * 0.40); arr.position.push(q.x, q.y, q.z); const nm = na.add(nb).normalize(); arr.normal.push(nm.x, nm.y, nm.z);
      if (arr.uv) for (const c of [0, 1]) arr.uv.push((arr.uv[a * 2 + c] + arr.uv[b * 2 + c]) / 2);
      const w = {}; for (const i of [a, b]) for (let c = 0; c < 4; c++) { const j = arr.skinIndex[i * 4 + c]; w[j] = (w[j] || 0) + arr.skinWeight[i * 4 + c] / 2; } const l = Object.entries(w).sort((x, y) => y[1] - x[1]).slice(0, 4), so = l.reduce((x, y) => x + y[1], 0) || 1; for (let c = 0; c < 4; c++) { arr.skinIndex.push(l[c] ? +l[c][0] : 0); arr.skinWeight.push(l[c] ? l[c][1] / so : 0); }
      meio.set(k, nv); return nv++; };
    for (let i = 0; i < idx.length; i += 3) { const [a, b, c] = [idx[i], idx[i + 1], idx[i + 2]]; if (!dentro(v3('position', a)) || !dentro(v3('position', b)) || !dentro(v3('position', c))) { out.push(a, b, c); continue; } const x = mid(a, b), y = mid(b, c), z = mid(c, a); out.push(a, x, z, x, b, y, z, y, c, x, y, z); }
    const h = new THREE.BufferGeometry(); for (const n in arr) h.setAttribute(n, n === 'skinIndex' ? new THREE.Uint16BufferAttribute(arr[n], 4) : new THREE.Float32BufferAttribute(arr[n], A[n].itemSize)); h.setIndex(out); g = h;
  }
  g.morphAttributes = {}; m.geometry = g; if (m.morphTargetInfluences) { m.morphTargetInfluences = undefined; m.morphTargetDictionary = undefined; }
}
// malha só dos pés (sem expressões do rosto), separada do corpo
{ const m = P.malhas.find(x => x.name === 'corpo'), pos = m.geometry.attributes.position, idx = m.geometry.index.array, pe = i => pos.getY(i) < 0.30, A = [], B = []; for (let i = 0; i < idx.length; i += 3) (pe(idx[i]) && pe(idx[i + 1]) && pe(idx[i + 2]) ? A : B).push(idx[i], idx[i + 1], idx[i + 2]);
  const gp = m.geometry.clone(); gp.morphAttributes = {}; gp.setIndex(A); const pes = new THREE.SkinnedMesh(gp, m.material); pes.name = 'pes'; pes.bind(m.skeleton, m.bindMatrix); pes.frustumCulled = false; pes.castShadow = pes.receiveShadow = true; m.parent.add(pes); pes.position.copy(m.position); pes.quaternion.copy(m.quaternion); pes.scale.copy(m.scale);
  m.geometry.setIndex(B); subdividir(pes, () => true, 2); P.malhas.push(pes); }
// ferida: raios de cima acham a pele do peito do pé esquerdo; o corte e o filete seguem a superfície
pose(); const pele = P.malhas.find(m => m.name === 'pes'); pele.updateMatrixWorld(true); pele.computeBoundingSphere?.(); pele.computeBoundingBox?.();
const FO = P.pos('foot_l'), BA = P.pos('ball_l'), eixo = BA.clone().sub(FO).normalize(), rc = new THREE.Raycaster();
const naPele = (p, d) => { rc.set(p.clone().addScaledVector(d, -0.25), d); const h = rc.intersectObject(pele, false)[0]; return h ? { p: h.point.clone(), n: h.face.normal.clone().transformDirection(pele.matrixWorld) } : null; };
const olhar = V(-0.62, -0.60, -0.50).normalize();                         // direção da câmera do macro (vem de cima, do pé da cama, pela direita)
const base = lp(FO, BA, 0.80), hc = naPele(base, olhar) || { p: base.clone(), n: olhar.clone().negate() }, CORTE = hc.p, NCORTE = olhar.clone().negate();
const sangue = new THREE.Group(); scene.add(sangue); const mS = new THREE.MeshPhysicalMaterial({ color: 0x8e0510, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.05 }), mSeco = new THREE.MeshPhysicalMaterial({ color: 0x4a0a0c, roughness: 0.55 });
const filete = []; { const R = mulberry32(5), lat = V(0, -1, 0).addScaledVector(olhar, olhar.y).normalize();
  const pts = [], fora = olhar.clone().negate(); for (let i = 0; i < 40; i++) { const k = i / 39, q = CORTE.clone().addScaledVector(lat, k * 0.058).add(V(0.0022 * Math.sin(k * 8), 0, 0.0016 * Math.sin(k * 5))), h = naPele(q, olhar); if (h) pts.push(h.p.addScaledVector(fora, 0.0004)); }
  const NP = 6, cv = new THREE.CatmullRomCurve3(pts), fatia = k => { const g = new THREE.TubeGeometry(cv, 90, 0.0013, 8), p = g.attributes.position; for (let i = 0; i <= 90; i++) { const u = i / 90, c = cv.getPointAt(u), l = (u > k ? 0 : 0.75 + 0.35 * Math.sin(u * 19) * Math.sin(u * 7 + 1) + 1.1 * Math.exp(-Math.pow((u - k) / 0.045, 2)) + 0.7 * Math.exp(-u * 22)); for (let j = 0; j <= 8; j++) { const n = i * 9 + j, v = V().fromBufferAttribute(p, n).sub(c).multiplyScalar(l).add(c); p.setXYZ(n, v.x, v.y, v.z); } } g.computeVertexNormals(); return g; };
  for (let i = 1; i <= 24; i++) { const g = new THREE.Mesh(fatia(i / 24), mS); g.userData.k = i / 24; g.visible = false; sangue.add(g); filete.push(g); } }
const talho = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), new THREE.MeshPhysicalMaterial({ color: 0x3c0207, roughness: 0.3, clearcoat: 0.8 })); talho.scale.set(0.0052, 0.0022, 0.0012); talho.position.copy(CORTE); talho.lookAt(CORTE.clone().sub(olhar)); talho.rotateZ(0.5); sangue.add(talho);

function camera(p, a, f = 38, rol = 0) { cam.position.copy(p); cam.fov = f; cam.up.set(Math.sin(rol), Math.cos(rol), 0); cam.lookAt(a); cam.updateProjectionMatrix(); }
/** põe a boca do morcego em `alvo`, com o corpo vindo da direção `de` */
const _m = new THREE.Matrix4();
function morder(alvo, de, up = V(0, 1, 0), folga = 0) { const f = alvo.clone().sub(de).normalize(); _m.lookAt(f, V(), up); M.grupo.quaternion.setFromRotationMatrix(_m); M.grupo.position.copy(alvo).sub(V(0, -0.0005, 0.0605 + folga).applyQuaternion(M.grupo.quaternion)); }
/** voa ao longo de uma curva; k 0..1 */
function voar(curva, k, t, { freq = 9, incl = 1 } = {}) { const p = curva.getPointAt(clamp(k)), g = curva.getTangentAt(clamp(k)), g2 = curva.getTangentAt(clamp(k + 0.02)); _m.lookAt(g, V(), V(0, 1, 0)); M.grupo.quaternion.setFromRotationMatrix(_m); const giro = clamp(g.clone().cross(g2).y * 10, -0.42, 0.42) * incl; M.grupo.rotateZ(giro); M.grupo.position.copy(p).add(V(0, 0.012 * Math.sin(t * freq * 6.28 + 1), 0)); M.posar({ bat: 0.15 + 0.72 * Math.sin(t * freq * 6.28), fecha: 0, boca: 0.2 }); }
const curva = pts => new THREE.CatmullRomCurve3(pts.map(p => V(...p)), false, 'centripetal');
const ENTRA = curva([[-4.2, 2.3, -0.75], [-2.9, 1.95, -0.70], [-2.0, 1.82, -0.66], [-1.2, 1.72, -0.50], [-0.4, 1.45, 0.05], [0.25, 1.12, 0.10], [0.18, 0.92, -0.10]]);
const VOLTAS = curva([[-1.5, 1.7, -0.7], [-0.6, 1.85, -1.4], [0.6, 1.75, -1.5], [1.1, 1.55, -0.7], [0.4, 1.6, 0.1], [-0.7, 1.75, -0.1], [-1.0, 1.62, -0.9], [-0.2, 1.45, -1.45], [0.8, 1.6, -1.2], [1.0, 1.9, -0.3]]);
const FUGA = curva([[0.5, 1.5, -0.9], [0.0, 1.75, -0.4], [-0.9, 1.85, -0.5], [-2.0, 1.80, -0.68], [-3.4, 2.1, -0.7], [-4.6, 2.6, -0.6]]);
const cabeca = () => P.pos('head').add(V(0, 0.05, 0));
const lamber = t => ({ boca: 0.65 + 0.2 * Math.sin(t * 30), lingua: 0.5 + 0.5 * Math.sin(t * 30) });

const CENA = {
  perceber(t, d) {            // rosto dormindo; a sombra do morcego passa
    const h = cabeca(), k = suave(t / d); camera(lp(V(0.35, 1.02, -1.15), V(0.22, 0.96, -1.28), k), h.clone().add(V(0.02, 0.0, 0.0)), 30);
    voar(curva([[-1.4, 1.30, -1.1], [-0.4, 1.12, -1.45], [0.8, 1.25, -1.9]]), t / d, t, { freq: 8 }); lente({ foco: cam.position.distanceTo(h), abertura: 0.02, desfoque: 0.010, brilho: 0.4, limiar: 0.8 });
  },
  dorme(t, d) {               // da janela com a lua para o homem dormindo; no fim um vulto cruza a lua
    const k = suave(t / d); camera(lp(V(1.55, 1.55, 1.25), V(0.95, 1.30, 0.55), k), lp(V(-1.1, 1.05, -0.9), V(-0.75, 0.95, -1.0), k), lerp(46, 42, k));
    M.grupo.visible = t > d * 0.55; voar(curva([[-4.3, 2.1, -1.2], [-4.4, 2.25, -2.2], [-4.4, 2.1, -3.4]]), inv(d * 0.55, d * 0.98, t), t, { freq: 8 }); M.grupo.scale.setScalar(1.5); lente({ foco: 2.2, abertura: 0.004, brilho: 0.45, limiar: 0.75 });
  },
  entra(t, d) {
    voar(ENTRA, lerp(0.10, 0.90, Math.pow(t / d, 0.85)), t); const m = M.grupo.position; M.grupo.scale.setScalar(1.25);
    camera(lp(V(0.75, 1.40, 0.75), V(1.0, 1.15, 0.75), suave(t / d)), lp(V(-0.9, 1.5, -0.5), m, 0.85), lerp(26, 34, suave(t / d)), 0.03 * Math.sin(t * 1.5)); lente({ foco: cam.position.distanceTo(m), abertura: 0.010, brilho: 0.4, limiar: 0.8 });
  },
  pousa(t, d) {               // pousa ao lado do pé e encosta
    const de = CORTE.clone().add(V(0.10, 0.035, 0.05)), k = suave(t / (d * 0.55)); morder(CORTE, de, V(0, 1, 0), lerp(0.22, 0.004, k)); M.grupo.position.y += 0.16 * (1 - k); M.posar({ bat: 0.8 * Math.sin(t * 60) * (1 - k) + 0.5, fecha: suave(inv(d * 0.35, d * 0.65, t)), boca: 0.2 });
    camera(CORTE.clone().add(V(0.42, 0.24, 0.42).multiplyScalar(lerp(1.1, 0.85, t / d))), CORTE.clone().add(V(0.05, 0.03, 0.0)), 30); lente({ foco: cam.position.distanceTo(CORTE), abertura: 0.02, desfoque: 0.012, brilho: 0.3 });
  },
  corte(t, d) { macro(t, d, 0.0, 1.0); },
  corte2(t, d) { macro(t, d, 1.0, 0.75); },
  ferida(t, d) {              // a feridinha minúscula no pé → foco corre para o rosto que segue dormindo
    M.grupo.visible = false; const k = suave(inv(d * 0.38, d * 0.80, t)), h = cabeca(); sangrar(1); camera(lp(CORTE.clone().add(lp(V(0.05, 0.10, 0.24), V(0.08, 0.13, 0.27), inv(0, d * 0.4, t))), V(0.22, 1.42, -0.95), k), lp(CORTE.clone(), h, k), lerp(22, 34, k));
    lente({ foco: lerp(cam.position.distanceTo(CORTE), cam.position.distanceTo(h), k), abertura: 0.03, desfoque: 0.014, brilho: 0.3 });
  },
  voa(t, d) {
    voar(VOLTAS, lerp(0.02, 0.98, t / d), t); M.grupo.scale.setScalar(1.35); const m = M.grupo.position, k = suave(t / d);
    camera(lp(V(1.6, 1.15, 1.45), V(1.1, 0.95, 1.25), k), lp(V(-0.2, 1.05, -1.1), m, 0.45), 48); lente({ foco: cam.position.distanceTo(m), abertura: 0.004, brilho: 0.4, limiar: 0.8 });
  },
  espanta(t, d) {             // acende o abajur, ele acorda e o morcego foge pela janela
    const l = suave(inv(0.10, 0.28, t)); abajur.intensity = 9 * l; halo.material.opacity = 0.8 * l; voar(FUGA, t / d, t, { freq: 11 }); M.grupo.scale.setScalar(1.35); pose({ vira: 0.5, ergue: 1.5 * suave(inv(0.2, 0.9, t)), olhos: suave(inv(0.15, 0.4, t)) });
    camera(lp(V(1.45, 1.35, 1.15), V(1.3, 1.30, 0.95), t / d), V(-0.75, 1.10, -1.05), 46); lente({ foco: 2.3, abertura: 0.003, brilho: 0.4, limiar: 0.9 });
  },
  manha(t, d) {               // de manhã: a marca no pé, e ele nem percebeu
    M.grupo.visible = false; Q.luz(1, t); cheia.intensity = 0.9; cheia.color.set(0xeaf2ff); Q.lua.color.set(0xfff2e0); Q.lua.intensity = 2.0; luaDisco.visible = false; sangrar(0.45, true); const h = cabeca(), k = suave(t / d);
    camera(CORTE.clone().add(lp(V(0.14, 0.12, 0.22), V(0.24, 0.26, 0.42), k)), lp(CORTE, h, 0.10 * k), 28); lente({ foco: cam.position.distanceTo(CORTE), abertura: 0.02, desfoque: 0.012, brilho: 0.35, limiar: 0.9 });
  },
  lambe(t, d) { macro(t, d, 1.0, 0.50, -0.05); },
};
function sangrar(k, seco = false) { sangue.visible = k > 0; const n = Math.max(1, Math.round(k * 24)); for (const g of filete) { g.visible = k > 0 && Math.round(g.userData.k * 24) === n; g.material = seco ? mSeco : mS; } }
function macro(t, d, sg, perto, lado = 0) {
  const de = CORTE.clone().add(V(0.10, 0.035, 0.05)); morder(CORTE, de, V(0, 1, 0), 0.004 + 0.002 * Math.sin(t * 15)); M.posar({ fecha: 1, bat: 0.4, ...(sg || t > d * 0.45 ? lamber(t) : { boca: suave(t / (d * 0.3)), lingua: 0 }), inclina: 0.10 + 0.05 * Math.sin(t * 15) });
  sangrar(sg ? 1 : inv(d * 0.35, d, t)); const k = suave(t / d);
  camera(CORTE.clone().add(V(-0.13 + lado, 0.115, 0.25).multiplyScalar(lerp(1.15, 0.92, k) * perto)), CORTE.clone().add(V(0.028, 0.012, 0.004)), 28); lente({ foco: cam.position.distanceTo(CORTE), abertura: 0.012, desfoque: 0.010, brilho: 0.25, limiar: 0.9 });
}
function desenhar(tg) {
  const s = T0.find(x => tg < x.t0 + x.d) || T0[T0.length - 1], t = clamp(tg - s.t0, 0, s.d - 1e-3);
  Q.luz(0, tg); Q.lua.intensity = 3.4; Q.ceu.intensity = 0.95; Q.foraMat.color.setScalar(1.3); cheia.intensity = 0.55; cheia.color.set(0x8fb2ff); abajur.intensity = 0; halo.material.opacity = 0; luaDisco.visible = true; M.grupo.visible = true; M.grupo.scale.setScalar(1); sangrar(0);
  pose({ vira: 0.35, resp: Math.sin(tg * 1.5) }); CENA[s.n](t, s.d);
  contra.intensity = M.grupo.visible ? 1.1 : 0.5; const c = M.grupo.visible ? M.grupo.position : CORTE; contra.position.copy(c).add(V(-0.5, 0.65, -0.55)); contra.target.position.copy(c);
  desenharTela();
}
window.__setTime = desenhar; window.__total = TOTAL; window.__planos = T0.map(s => ({ nome: s.n, t0: s.t0, t1: s.t0 + s.d }));
window.__frame = (t, opc = {}) => { const s = T0.find(x => t < x.t0 + x.d) || T0[T0.length - 1]; return capturar(tk => desenhar(clamp(tk, s.t0, s.t0 + s.d - 1e-3)), t, { subs: ['entra', 'voa', 'espanta'].includes(s.n) ? 3 : 1, obturador: 0.5, jpeg: opc.jpeg ?? 0.93 }); };
desenhar(+(new URLSearchParams(location.search).get('t') || 0)); window.__ready = true;

window.__quem = (x, y) => { rc.setFromCamera(new THREE.Vector2(x * 2 - 1, 1 - y * 2), cam); return rc.intersectObjects(scene.children, true).slice(0, 4).map(h => [h.object.name, h.object.material?.type, h.object.material?.color?.getHexString(), h.distance.toFixed(2), h.point.toArray().map(v => v.toFixed(2)).join()]); };
