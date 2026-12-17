// Short "Bateria de sal grosso" (sem narração, sem legenda). Protagonista: o cientista de máscara facial inteira.
// Praia: salina à beira-mar ao sol a pino; ele pega sal grosso com uma pá de mão e enche o pote "SAL GROSSO · HRYZ ANIMATION".
// (Este arquivo cobre os planos da praia; o laboratório entra depois da aprovação do teste.)
import * as THREE from 'three';
import { criarMotor } from '../../core/motor.js';
import { clamp, lerp, inv, suave, suave5 } from '../../core/util.js';
import { criarMao } from '../../biblioteca3d/objetos/mao_luva.js';
import { carregarMocap, aplicarMocap, vida } from '../../lucas_poder/js/mocap.js';
import { criarSalina, criarPa, criarPote, criarCristais, UT, SOL } from './salina.js';
import { criarCientista, AZUL_LUVA } from './cientista.js';
import { PLANOS, TOTAL, plano, clipeMascara, inclinaPa, QUEDA0, QUEDA1 } from './tempo.js';
export { PLANOS, TOTAL, plano };

export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 0.92, near: 0.01, far: 1200, fov: 60 });
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const Q = new URLSearchParams(location.search);

let sal, cien, mocap, paMao, maoD, paSolta, pote, cristais, monteP, graos;
const POTE = V(1.5, 0, 2.7);                 // onde o pote fica no chão (plano 2)

// ------------------------------------------------------------------------------------------------ montagem
function vestirMao(mao) {
  const luva = new THREE.MeshPhysicalMaterial({ color: AZUL_LUVA, roughness: 0.38, clearcoat: 0.3, clearcoatRoughness: 0.4, sheen: 0.4, sheenColor: new THREE.Color(0xb8d4ff) });
  const manga = new THREE.MeshStandardMaterial({ color: 0xf0f2f5, roughness: 0.9 });
  mao.grupo.traverse(o => { if (!o.isMesh) return; const ehManga = o.material.name === '' && (o.geometry.type === 'CylinderGeometry' && o.position.y < -0.1 || o.geometry.type === 'TorusGeometry'); o.material = ehManga ? manga : luva; o.castShadow = true; });
}
async function montar() {
  sal = criarSalina(); scene.add(sal.grupo);
  scene.environment = sal.ambiente(renderer); scene.environmentIntensity = 0.9;
  scene.fog = new THREE.Fog(0xc4dcf0, 60, 700);
  // monte baixo onde ele pega o sal (em frente a ele)
  monteP = sal.monteGrande; monteP.position.set(-0.17, 0, 1.3); monteP.scale.set(0.62, 0.4, 0.62);
  // cientista
  cien = await criarCientista(); scene.add(cien.grupo);
  mocap = await carregarMocap('../biblioteca3d/mocap/cmu/02_06.json');
  const pa = criarPa(); paMao = cien.prenderNaMao(pa.grupo, 'r', { pos: [0.018, -0.075, 0.0], rot: [Math.PI, -Math.PI / 2, 0], ordem: 'YXZ' }); paMao.userData.pa = pa;
  // o monte fica onde a pá entra no ponto mais baixo do gesto (clipe 1,0 s)
  poseCientista(1.0, 0); const ponta = pa.grupo.localToWorld(V(0, 0.076 + 0.17, 0));
  monteP.position.set(ponta.x - 0.05, 0, ponta.z + 0.55);
 const hm = Math.max(0.12, ponta.y + 0.05) / (1 - 0.55 / (1.6 * 0.62)); monteP.scale.set(0.62, hm / 1.15, 0.62);
  graos = criarCristais(5000); scene.add(graos.malha);
  { const c = monteP.position, R = 1.6 * 0.62; for (let i = 0; i < graos.N; i++) { const a = rnd(i * 3.1) * Math.PI * 2, r = Math.pow(rnd(i * 7.7), 0.75) * 1.35; const x = ponta.x + Math.cos(a) * r, z = ponta.z + Math.sin(a) * r * 1.1 + 0.15; const d = Math.hypot(x - c.x, z - c.z) / R; const h = d < 1 ? monteP.scale.y * 1.15 * (1 - d) * (1 - 0.18 * (1 - d) * (1 - d)) : 0; if (d >= 0.97) { graos.esconder(i); continue; } graos.tam[i] *= 0.6 + 0.8 * rnd(i * 5.3); graos.pos(i, x, h + 0.001, z, i * 0.37); } graos.fim(); }
  // plano 2: mão de luva separada (controle fino) + pá + pote + cristais
  maoD = criarMao('D'); vestirMao(maoD); scene.add(maoD.grupo);
  paSolta = criarPa(); maoD.grupo.add(paSolta.grupo); paSolta.grupo.rotation.order = 'ZYX'; paSolta.grupo.rotation.set(0, Math.PI, -Math.PI / 2); paSolta.grupo.position.set(-0.005, 0.052, 0.02);
  maoD.pose({ d: [0.95, 1, 1, 1], p: { abre: -0.2, gira: 1.0, dobra: 0.75 } });
  pote = criarPote(); pote.grupo.position.copy(POTE); scene.add(pote.grupo);
  cristais = criarCristais(320); scene.add(cristais.malha);
}

// ------------------------------------------------------------------------------------------------ ajudas
function olhar(p, a, fov) { cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(a); cam.fov = fov; cam.updateProjectionMatrix(); }
const mm2fov = mm => 2 * Math.atan(18 / mm) * 180 / Math.PI;            // lente (mm, full frame em pé) → fov vertical
const rnd = i => ((Math.sin(i * 127.1 + 311.7) * 43758.5453) % 1 + 1) % 1;

function poseCientista(tClip, t) {
  aplicarMocap(cien, mocap, tClip, { origem: [0, 0, 0], yaw: 0, tRef: 0.45 });
  vida(cien, t, { forca: 0.6, ofegante: 0.25 });
  cien.dedos('r', 0.85, { polegar: 0.6 }); cien.dedos('l', 0.25);
  cien.grupo.updateMatrixWorld(true);
}

// ------------------------------------------------------------------------------------------------ P1: máscara entre os montes de sal (gancho)
function cenaMascara(u, tGlobal) {
  cien.grupo.visible = true; maoD.grupo.visible = false; pote.grupo.visible = false; paMao.visible = true;
  const tc = clipeMascara(u); poseCientista(tc, tGlobal);
  paMao.userData.pa.carga.visible = tc > 1.0;                                    // a pá sai do monte com sal
  const vis = cien.visorMundo();
  // câmera baixa à frente dele (contra-plongée), presa ao visor e aproximando (push-in); no fundo do gesto enquadra também a pá no sal
  const k = suave(inv(0, 2.5, u)), w = 0.5 * Math.sin(Math.PI * clamp(inv(0.4, 2.1, u)));
  const ponta = paMao.userData.pa.grupo.localToWorld(V(0, 0.2, 0));
  const foco = vis.clone().lerp(ponta, w);
  const off = V(lerp(0.36, 0.2, k), lerp(-0.6, -0.24, k) - 0.25 * w, lerp(1.0, 0.46, k) + 0.45 * w);
  const p = vis.clone().add(off);
  p.y = Math.max(p.y, 0.28);
  const alvo = foco.add(V(0, lerp(-0.12, -0.02, k), 0));
  olhar(p, alvo, lerp(mm2fov(22), mm2fov(30), k));
  sal.sombraEm(V(0, 0.8, 0.8));
  esconderCristais();
}

// ------------------------------------------------------------------------------------------------ P2: macro, cristais caindo da pá no pote
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion();
function poseMaoPa(u) {
  // mão acima e atrás do pote (+x), pá apontando para o pote (−x), palma para baixo; inclina a ponta para baixo ao despejar
  const k = suave(inclinaPa(u)), trem = 0.004 * Math.sin(u * 23) * k;
  const ang = lerp(0.05, 0.95, k);                                                // inclinação da pá
  const B = V(-Math.cos(ang), -Math.sin(ang), 0.12).normalize();                // direção da lâmina (x local da mão)
  const Z = V(0, -1, 0).applyAxisAngle(V(0, 0, 1), -ang).applyAxisAngle(B, -0.25 * k).normalize(); // palma
  const Y = Z.clone().cross(B).normalize(); Z.copy(B).cross(Y).normalize();
  _m.makeBasis(B, Y, Z); _q.setFromRotationMatrix(_m); maoD.grupo.quaternion.copy(_q);
  maoD.grupo.position.set(0, 0, 0); maoD.grupo.updateMatrixWorld(true);
  const pontaL = paSolta.grupo.localToWorld(V(0, 0.076 + 0.17, 0));            // ponta com a mão na origem
  const alvoP = POTE.clone().add(V(0.012 + 0.03 * (1 - k), pote.H + 0.075 + 0.02 * (1 - k) + trem, 0));
  maoD.grupo.position.copy(alvoP).sub(pontaL); maoD.grupo.updateMatrixWorld(true);
  return paSolta.grupo.localToWorld(V(0, 0.076 + 0.17, 0));                    // ponta da concha (no mundo)
}
function esconderCristais() { for (let i = 0; i < cristais.N; i++) cristais.esconder(i); cristais.fim(); }
function cenaPote(u) {
  cien.grupo.visible = false; maoD.grupo.visible = true; pote.grupo.visible = true;
  const ponta = poseMaoPa(u);
  // nível do sal no pote sobe enquanto cai
  const enchido = inv(QUEDA0 + 0.25, QUEDA1 + 0.3, u);
  pote.set(lerp(0.12, 0.82, suave(enchido)));
  paSolta.carga.scale.y = 0.17 * 0.38 * (1 - 0.85 * suave(inv(QUEDA0, QUEDA1, u)));
  paSolta.carga.visible = u < QUEDA1 + 0.1;
  // cristais: cada um sai da ponta num instante, cai com gravidade, some quando entra no sal do pote
  const topo = POTE.y + 0.008 + lerp(0.12, 0.82, suave(enchido)) * (pote.H - 0.03) + 0.01;
  for (let i = 0; i < cristais.N; i++) {
    const te = lerp(QUEDA0, QUEDA1, Math.pow(i / cristais.N, 0.9)) + 0.03 * rnd(i), dt = u - te;
    if (dt < 0) { cristais.esconder(i); continue; }
    const v0 = V(-0.03 - 0.06 * rnd(i + 3), -0.02 + 0.04 * rnd(i + 7), (rnd(i + 11) - 0.5) * 0.05);
    const x = ponta.x + v0.x * dt + (rnd(i + 5) - 0.5) * 0.018, y = ponta.y + v0.y * dt - 4.9 * dt * dt, z = ponta.z + v0.z * dt + (rnd(i + 9) - 0.5) * 0.018;
    const dentro = Math.hypot(x - POTE.x, z - POTE.z) < pote.R * 0.92;
    if (y < topo && dentro) { cristais.esconder(i); continue; }
    if (y < POTE.y + 0.002) { cristais.pos(i, x, POTE.y + 0.002, z, i); continue; }   // os que erram ficam no chão
    cristais.pos(i, x, y, z, dt * 9);
  }
  cristais.fim();
  // câmera: grua descendo junto com os cristais (da ponta da pá até o rótulo), 100 mm, contraluz
  const k = suave5(inv(0, 2.5, u));
  const alvo = V(POTE.x + lerp(0.05, 0.0, k), POTE.y + lerp(pote.H + 0.08, pote.H * 0.52, k), POTE.z);
  const p = V(POTE.x + lerp(0.06, 0.0, k), POTE.y + lerp(pote.H + 0.22, pote.H * 0.6, k), POTE.z + lerp(0.95, 0.82, k));
  olhar(p, alvo, mm2fov(100));
  sal.sombraEm(POTE.clone().add(V(0, 0.1, 0)));
}

export function atualizar(t) {
  const pl = plano(t), u = t - pl.t0;
  UT.value = t;
  switch (pl.id) {
    case 'mascara': cenaMascara(u, t); break;
    case 'pote': cenaPote(u); break;
    default: cenaPote(Math.min(u, 2.49)); break;                                 // laboratório: entra depois da aprovação do teste
  }
}
export function efeitos(t) {
  const pl = plano(t);
  return { subs: pl.id === 'pote' ? 4 : 7, flash: 0 };
}
export async function construir() { await montar(); return { total: Q.has('teste') ? 5 : TOTAL }; }
