// ARENA HRYZ, saraivada de punhos: o antebraço e a mão fechada do PRÓPRIO herói (mesma malha, mesma textura), copiados várias vezes na frente dele.
// O molde é assado uma vez: põe o herói no auge do soco, separa os triângulos do braço e guarda a pose. Depois é só repetir (2 desenhos por herói, um por mão).
import * as THREE from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
const OSSO = { r: /^(lowerarm|hand|index|middle|ring|pinky|thumb)\w*_r$|^(Antebraco|Mao)D$/, l: /^(lowerarm|hand|index|middle|ring|pinky|thumb)\w*_l$|^(Antebraco|Mao)E$/ }, MAX = 18, VIDA = .27;
/** malha do punho em pé de guerra: ponta em z = 0, antebraço para trás (z negativo), já no tamanho do herói na arena */
function assa(molde, lado, clipe, escala) {
  const raiz = clone(molde.cena); raiz.scale.multiplyScalar(escala); const mx = new THREE.AnimationMixer(raiz), c = molde.clipes[clipe]; mx.clipAction(c).play();
  let mao = null, cot = null, om = null; raiz.traverse(o => { if (o.isBone) { if (o.name === 'hand_' + lado || o.name === (lado === 'r' ? 'MaoD' : 'MaoE')) mao = o; if (o.name === 'lowerarm_' + lado || o.name === (lado === 'r' ? 'AntebracoD' : 'AntebracoE')) cot = o; if (o.name === 'upperarm_' + lado || o.name === (lado === 'r' ? 'BracoD' : 'BracoE')) om = o; } }); if (!mao || !cot) return null;
  const A = new THREE.Vector3(), B = new THREE.Vector3(); let tm = 0, md = -1; for (let i = 0; i <= 40; i++) { mx.setTime(c.duration * i / 40.01); raiz.updateMatrixWorld(true); const d = om.getWorldPosition(A).distanceTo(mao.getWorldPosition(B)); if (d > md) { md = d; tm = c.duration * i / 40.01; } }
  mx.setTime(tm); raiz.updateMatrixWorld(true); mao.getWorldPosition(A); cot.getWorldPosition(B); { // punho reto: a mão continua a linha do antebraço, sem quebrar para baixo
    let dedo = null; mao.traverse(o => { if (o.isBone && /^middle_01/.test(o.name)) dedo = o; }); if (dedo) { const d = dedo.getWorldPosition(new THREE.Vector3()).sub(A).normalize(), f = A.clone().sub(B).normalize(), g = new THREE.Quaternion().setFromUnitVectors(d, f), pm = mao.parent.getWorldQuaternion(new THREE.Quaternion()), w = mao.getWorldQuaternion(new THREE.Quaternion()); mao.quaternion.copy(pm.invert().multiply(g).multiply(w)); raiz.updateMatrixWorld(true); }
  } const F = A.clone().sub(B).normalize(), q = new THREE.Quaternion().setFromUnitVectors(F, new THREE.Vector3(0, 0, 1)); let P = [], N = [], U = [], mat = null; const p = new THREE.Vector3(), n = new THREE.Vector3(), e = new THREE.Vector3();
  raiz.traverse(o => {
    if (!o.isSkinnedMesh) return; o.skeleton.update(); const g = o.geometry, I = g.index, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, ok = o.skeleton.bones.map(b => OSSO[lado].test(b.name)), dentro = v => { let s = 0; for (let k = 0; k < 4; k++) if (ok[si.getComponent(v, k)]) s += sw.getComponent(v, k); return s > .5; };
    const uv = g.attributes.uv, nr = g.attributes.normal, T = I ? I.count : g.attributes.position.count; for (let i = 0; i < T; i += 3) { const V = [0, 1, 2].map(k => I ? I.getX(i + k) : i + k); if (!V.every(dentro)) continue; mat = o.material; for (const v of V) { p.fromBufferAttribute(g.attributes.position, v); n.fromBufferAttribute(nr, v); e.copy(p).addScaledVector(n, .01); o.applyBoneTransform(v, p); o.applyBoneTransform(v, e); p.applyMatrix4(o.matrixWorld); e.applyMatrix4(o.matrixWorld); n.copy(e).sub(p).normalize().applyQuaternion(q); p.sub(A).applyQuaternion(q); P.push(p.x, p.y, p.z); N.push(n.x, n.y, n.z); U.push(uv.getX(v), uv.getY(v)); } }
  });
  if (!P.length) return null; let zf = -9, zt = 9; for (let i = 2; i < P.length; i += 3) { zf = Math.max(zf, P[i]); zt = Math.min(zt, P[i]); } const C = []; for (let i = 2; i < P.length; i += 3) { P[i] -= zf; const k = Math.min(1, Math.max(0, (P[i] - (zt - zf)) / ((zf - zt) * .55))); C.push(1, 1, 1, k * k * (3 - 2 * k)); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); const m = mat.clone(); m.vertexColors = true; m.transparent = true; m.depthWrite = true; mx.stopAllAction(); return { g, m };   // o fim do antebraço some aos poucos
}
export class Punhos {
  constructor(cena, molde, escala = 1.42) { this.cena = cena; this.L = [['r', 'Punch_Cross'], ['l', 'Punch_Jab']].map(([l, c]) => assa(molde, l, c, escala)).filter(Boolean).map(({ g, m }) => { const im = new THREE.InstancedMesh(g, m, MAX); im.count = 0; im.frustumCulled = false; im.renderOrder = 3; cena.add(im); return { im, v: [] }; }); this.o = new THREE.Object3D(); this.k = 0; }
  /** solta um par de socos: de onde (x, y, z), para onde olha (rx, rz) e até onde chega */
  soca(h, y, alcance) {
    for (let par = 0; par < 2; par++) this.L.forEach((M, i) => { const lado = i ? 1 : -1, a = this.k++ * 2.39996, r = .25 + .75 * Math.sqrt((this.k * .618) % 1); if (M.v.length >= MAX) M.v.shift(); M.v.push({ h, t: -par * .05, dx: lado * .3 + Math.cos(a) * r * .8, dy: Math.sin(a) * r * .6, fim: alcance * (.72 + .28 * ((this.k * .37) % 1)), gira: (Math.random() - .5) * .5, tam: 1.4 + Math.random() * .4, y }); });
  }
  /** um punho só, grande (4º golpe do Kael) */
  um(h, y, alcance, tam) { const M = this.L[0]; if (M.v.length >= MAX) M.v.shift(); M.v.push({ h, t: 0, dx: 0, dy: 0, fim: alcance, gira: 0, tam, y }); }
  desenhar(dt, altura) {
    const o = this.o; for (const M of this.L) { M.v = M.v.filter(s => (s.t += dt) < VIDA && s.h.vivo); M.im.count = M.v.length; M.v.forEach((s, i) => { const k = Math.max(0, s.t) / VIDA, vai = k < .45 ? 1 - (1 - k / .45) ** 3 : 1 - ((k - .45) / .55) ** 2 * .45, h = s.h, ry = Math.atan2(h.rx, h.rz), z = .55 + (s.fim - .55) * vai, ab = 1 - .45 * vai, dx = s.dx * (1.1 - .45 * vai), e = s.t < 0 ? 0 : s.tam * (k < .12 ? .5 + k / .24 : k > .7 ? 1 - (k - .7) * 1.6 : 1); o.position.set(h.x + h.rx * z + h.rz * dx, altura(h.x, h.z) + (h.alto || 0) + s.y + s.dy, h.z + h.rz * z - h.rx * dx); o.rotation.set(-s.dy * .16 * ab, ry + dx * .10, s.gira, 'YXZ'); o.scale.setScalar(e); o.updateMatrix(); M.im.setMatrixAt(i, o.matrix); }); M.im.instanceMatrix.needsUpdate = true; }
  }
  some() { for (const M of this.L) { M.v = []; M.im.count = 0; } }
  solta() { for (const M of this.L) { this.cena.remove(M.im); M.im.geometry.dispose(); M.im.material.dispose(); } }
}
