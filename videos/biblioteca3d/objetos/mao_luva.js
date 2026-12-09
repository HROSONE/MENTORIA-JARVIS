// Mão de luva escura com dedos articulados e manga (copiada da "Chave quebrada" para a biblioteca).
// Local: pulso na origem, dedos para +y, palma virada para +z; polegar em +x na mão direita (−x na esquerda).
// pose({ d: curvatura 0..1 de [indicador, médio, anelar, mínimo], p: { abre, gira, dobra } do polegar, d2: ângulos das 3 juntas por dedo })
// pinca(): { ponto, eixo (indicador→polegar), indic, pol } em coordenadas locais.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const MAT_MAO = {
  luva: new THREE.MeshPhysicalMaterial({ color: 0x1b1f2a, roughness: 0.42, metalness: 0, clearcoat: 0.6, clearcoatRoughness: 0.35, sheen: 0.3, sheenColor: new THREE.Color(0x5a6a8a) }),
  manga: new THREE.MeshStandardMaterial({ color: 0x23344f, roughness: 0.95 }),
  punho: new THREE.MeshStandardMaterial({ color: 0x182437, roughness: 0.9 }),
};
export function criarMao(lado = 'D') {
  const MAT = MAT_MAO, s = lado === 'D' ? 1 : -1;
  const g = new THREE.Group(); g.name = 'mao' + lado;
  const palma = new THREE.Mesh(new RoundedBoxGeometry(0.082, 0.09, 0.03, 4, 0.012), MAT.luva); palma.position.set(0, 0.047, 0); g.add(palma);
  const dorso = new THREE.Mesh(new THREE.SphereGeometry(0.043, 24, 16), MAT.luva); dorso.scale.set(0.95, 1.05, 0.42); dorso.position.set(0, 0.045, -0.002); g.add(dorso);
  const punho = new THREE.Mesh(new THREE.CylinderGeometry(0.033, 0.03, 0.07, 32), MAT.luva); punho.position.set(0, -0.025, 0); punho.scale.z = 0.72; g.add(punho);
  const manga = new THREE.Mesh(new THREE.CylinderGeometry(0.047, 0.05, 0.36, 32), MAT.manga); manga.position.set(0, -0.25, 0); manga.scale.z = 0.85; g.add(manga);
  const barra = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.008, 12, 32), MAT.punho); barra.rotation.x = Math.PI / 2; barra.scale.y = 0.85; barra.position.y = -0.072; g.add(barra);
  const dedos = [];
  const DED = [[0.028, [0.042, 0.026, 0.021], 0.0092], [0.009, [0.047, 0.029, 0.022], 0.0095], [-0.01, [0.044, 0.027, 0.021], 0.0091], [-0.028, [0.035, 0.021, 0.018], 0.0083]];
  const falange = (len, r) => { const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 14), MAT.luva); m.position.y = len / 2; return m; };
  DED.forEach(([x, ls, r], i) => {
    let pai = g; const juntas = [];
    ls.forEach((len, k) => { const j = new THREE.Group(); j.position.set(k ? 0 : s * x, k ? ls[k - 1] : 0.09, 0); pai.add(j); j.add(falange(len, r * (1 - k * 0.07))); juntas.push(j); pai = j; });
    const ponta = new THREE.Object3D(); ponta.position.y = ls[2] + r * 0.6; pai.add(ponta);
    dedos.push({ juntas, ponta, abre: (i - 1.5) * 0.06 * s });
  });
  const pol = new THREE.Group(); pol.position.set(s * 0.036, 0.018, 0.008); g.add(pol);
  const pj = []; let pp = pol; const PL = [0.036, 0.03, 0.025];
  PL.forEach((len, k) => { const j = new THREE.Group(); j.position.y = k ? PL[k - 1] : 0; pp.add(j); j.add(falange(len, 0.0112 - k * 0.0008)); pj.push(j); pp = j; });
  const pPonta = new THREE.Object3D(); pPonta.position.y = PL[2] + 0.007; pp.add(pPonta);
  function pose({ d = [0.1, 0.1, 0.1, 0.1], p = { abre: 0.3, gira: 0.2, dobra: 0.1 }, d2 = null } = {}) {
    dedos.forEach((dd, i) => {
      const c = d[i]; const [a, b, cc] = d2 && d2[i] ? d2[i] : [c * 1.45, c * 1.7, c * 1.25];
      dd.juntas[0].rotation.set(a, 0, dd.abre * (1 - c)); dd.juntas[1].rotation.x = b; dd.juntas[2].rotation.x = cc;
    });
    pol.rotation.set(p.gira, 0, -s * (0.55 + p.abre)); pj[0].rotation.set(0, 0, 0); pj[0].rotation.x = p.dobra * 0.5; pj[1].rotation.x = p.dobra * 0.9; pj[2].rotation.x = p.dobra * 0.8;
    g.updateMatrixWorld(true);
  }
  pose();
  function pinca() {
    g.updateMatrixWorld(true); const inv = g.matrixWorld.clone().invert();
    const a = dedos[0].ponta.getWorldPosition(V()).applyMatrix4(inv), b = pPonta.getWorldPosition(V()).applyMatrix4(inv);
    return { ponto: a.clone().lerp(b, 0.5), eixo: b.clone().sub(a).normalize(), indic: a, pol: b };
  }
  return { grupo: g, pose, pinca, dedos, polegar: pPonta };
}

/** coloca a mão com o ponto de pinça em `pontoW`, o eixo indicador→polegar em `eixoW` e a palma virada o mais perto possível de `palmaW` */
const _base = (x, y) => { const X = x.clone().normalize(), Y = y.clone().addScaledVector(X, -y.dot(X)).normalize(); return new THREE.Matrix4().makeBasis(X, Y, X.clone().cross(Y)); };
export function segurar(mao, pontoW, eixoW, palmaW, pose, poseRef = pose) {
  // poseRef: pose que define a orientação do braço (assim a mão pode abrir/fechar os dedos sem o braço girar)
  mao.grupo.visible = true; mao.grupo.position.set(0, 0, 0); mao.grupo.quaternion.identity(); mao.pose(poseRef);
  const pr = mao.pinca();
  const q = new THREE.Quaternion().setFromRotationMatrix(_base(eixoW, palmaW).multiply(_base(pr.eixo, V(0, 0, 1)).invert()));
  let pc = pr; if (poseRef !== pose) { mao.pose(pose); pc = mao.pinca(); }
  mao.grupo.quaternion.copy(q); mao.grupo.position.copy(pontoW).sub(pc.ponto.clone().applyQuaternion(q)); mao.grupo.updateMatrixWorld(true);
}
export const PINCA_FINA = { d: [0, 0.8, 0.85, 0.9], d2: [[0.5, 1.3, 0.91], null, null, null], p: { abre: -0.6, gira: 0.3, dobra: 0.15 } };
export const PINCA_FIRME = { d: [0, 0.8, 0.85, 0.9], d2: [[0.6, 1.1, 0.77], null, null, null], p: { abre: -0.6, gira: 0.6, dobra: 0 } };
export const PINCA_ABERTA = { d: [0, 0.5, 0.55, 0.6], d2: [[0.3, 0.6, 0.4], null, null, null], p: { abre: -0.15, gira: 0.3, dobra: 0 } };
