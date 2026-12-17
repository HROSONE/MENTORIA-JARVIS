// Short "Bateria de sal grosso" (sem narração, sem legenda). Protagonista: o cientista de máscara facial inteira.
// Praia (salina ao sol a pino) → laboratório azul (4 copos de água salgada em série acendem um LED) → a mesma água salgada com fonte
// ligada solta cloro (por isso a máscara) → fecho em laço na salina ao pôr do sol.
import * as THREE from 'three';
import { criarMotor } from '../../core/motor.js';
import { clamp, lerp, inv, suave, suave5 } from '../../core/util.js';
import { criarMao, segurar } from '../../biblioteca3d/objetos/mao_luva.js';
import { criarEstudio, AZUL } from '../../biblioteca3d/cenarios/estudio_azul/estudio.js';
import { carregarMocap, aplicarMocap, vida } from '../../lucas_poder/js/mocap.js';
import { criarSalina, criarPa, criarPote, criarCristais, UT, POR } from './salina.js';
import { criarCientista, AZUL_LUVA } from './cientista.js';
import { MESA, COPO, MAT, XC, criarBancada, criarFileira, criarFio, criarGas, criarBolhas, criarIons } from './lab.js';
import { PLANOS, TOTAL, plano, clipeMascara, inclinaPa, QUEDA0, QUEDA1 } from './tempo.js';
export { PLANOS, TOTAL, plano };

export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 0.92, near: 0.004, far: 1200, fov: 60 });
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const Q = new URLSearchParams(location.search);
const rnd = i => ((Math.sin(i * 127.1 + 311.7) * 43758.5453) % 1 + 1) % 1;
const sino = (a, b, x) => Math.sin(Math.PI * clamp(inv(a, b, x)));

let sal, cien, mocap, paMao, maoD, paSolta, pote, cristais, monteP, graos, envDia, envPor;
let beacon, fb, GSAL, GLAB, est, envLab, banc, fil, gas, bolhas, ions, poteLab, poteEsq, bandeja, sondas, fiosFonte;
const POTE = V(1.5, 0, 2.7);                 // onde o pote fica no chão (plano 2)
const CIEN_LAB = V(-0.1, 0, 0.62);           // onde ele fica na bancada (de frente para −z)

// ------------------------------------------------------------------------------------------------ montagem
function vestirMao(mao) {
  const luva = new THREE.MeshPhysicalMaterial({ color: AZUL_LUVA, roughness: 0.38, clearcoat: 0.3, clearcoatRoughness: 0.4, sheen: 0.4, sheenColor: new THREE.Color(0xb8d4ff) });
  const manga = new THREE.MeshStandardMaterial({ color: 0xf0f2f5, roughness: 0.9 });
  mao.grupo.traverse(o => { if (!o.isMesh) return; const ehManga = o.material.name === '' && (o.geometry.type === 'CylinderGeometry' && o.position.y < -0.1 || o.geometry.type === 'TorusGeometry'); o.material = ehManga ? manga : luva; o.castShadow = true; });
}
/** fio que muda de forma a cada quadro (pontas de prova do multímetro, fios da fonte) */
function fioVivo(pai, cor) {
  const mesh = new THREE.Mesh(new THREE.BufferGeometry(), MAT[cor]); mesh.castShadow = true; pai.add(mesh);
  const ponta = new THREE.Group(); pai.add(ponta);
  const cabo = new THREE.Mesh(new THREE.CylinderGeometry(0.0045, 0.004, 0.07, 14), MAT[cor]); cabo.position.y = 0.045; ponta.add(cabo);
  const agulha = new THREE.Mesh(new THREE.CylinderGeometry(0.0009, 0.0004, 0.02, 8), MAT.aco); agulha.position.y = 0.0; ponta.add(agulha);
  return {
    mesh, ponta,
    set(a, b, { altura = 0.08, comPonta = true } = {}) {
      const meio = a.clone().lerp(b, 0.5); meio.y = Math.min(a.y, b.y) - 0.015;
      const c = new THREE.CatmullRomCurve3([a, a.clone().add(V(0, 0.01, 0.02)), meio, b.clone().add(V(0, altura, 0)), b.clone().add(V(0, comPonta ? 0.08 : 0.02, 0))]);
      mesh.geometry.dispose(); mesh.geometry = new THREE.TubeGeometry(c, 60, 0.0014, 6, false);
      ponta.visible = comPonta; ponta.position.copy(b).add(V(0, 0.01, 0)); mesh.visible = true;
    },
    esconder() { mesh.visible = false; ponta.visible = false; },
  };
}
async function montar() {
  // --- praia
  GSAL = new THREE.Group(); scene.add(GSAL);
  sal = criarSalina(); GSAL.add(sal.grupo);
  envDia = sal.ambiente(renderer); sal.hora(1); envPor = sal.ambiente(renderer); sal.hora(0);
  cien = await criarCientista(); scene.add(cien.grupo);
  mocap = await carregarMocap('../biblioteca3d/mocap/cmu/02_06.json');
  monteP = sal.monteGrande;
  const pa = criarPa(); paMao = cien.prenderNaMao(pa.grupo, 'r', { pos: [0.018, -0.075, 0.0], rot: [Math.PI, -Math.PI / 2, 0], ordem: 'YXZ' }); paMao.userData.pa = pa;
  // o monte fica onde a pá entra no ponto mais baixo do gesto (clipe 1,0 s)
  poseCientista(1.0, 0); const ponta = pa.grupo.localToWorld(V(0, 0.076 + 0.17, 0));
  monteP.position.set(ponta.x - 0.05, 0, ponta.z + 0.55);
  const hm = Math.max(0.12, ponta.y + 0.05) / (1 - 0.55 / (1.6 * 0.62)); monteP.scale.set(0.62, hm / 1.15, 0.62);
  graos = criarCristais(5000); GSAL.add(graos.malha);
  { const c = monteP.position, R = 1.6 * 0.62; for (let i = 0; i < graos.N; i++) { const a = rnd(i * 3.1) * Math.PI * 2, r = Math.pow(rnd(i * 7.7), 0.75) * 1.35; const x = ponta.x + Math.cos(a) * r, z = ponta.z + Math.sin(a) * r * 1.1 + 0.15; const d = Math.hypot(x - c.x, z - c.z) / R; const h = d < 1 ? monteP.scale.y * 1.15 * (1 - d) * (1 - 0.18 * (1 - d) * (1 - d)) : 0; if (d >= 0.97) { graos.esconder(i); continue; } graos.tam[i] *= 0.6 + 0.8 * rnd(i * 5.3); graos.pos(i, x, h + 0.001, z, i * 0.37); } graos.fim(); }
  maoD = criarMao('D'); vestirMao(maoD); scene.add(maoD.grupo);
  paSolta = criarPa(); maoD.grupo.add(paSolta.grupo); paSolta.grupo.rotation.order = 'ZYX'; paSolta.grupo.rotation.set(0, Math.PI, -Math.PI / 2); paSolta.grupo.position.set(-0.005, 0.052, 0.02);
  maoD.pose({ d: [0.95, 1, 1, 1], p: { abre: -0.2, gira: 1.0, dobra: 0.75 } });
  pote = criarPote(); pote.grupo.position.copy(POTE); GSAL.add(pote.grupo);
  cristais = criarCristais(320); scene.add(cristais.malha);
  // pote cheio na mão esquerda (plano do drone)
  poteEsq = criarPote(); poteEsq.set(0.82); cien.prenderNaMao(poteEsq.grupo, 'l', { pos: [-0.045, -0.1, 0.02], rot: [0, 0, 0] });
  // bandeja com a pilha de 4 copos e o LED aceso (fecho ao pôr do sol), pousada na areia ao lado do monte
  bandeja = new THREE.Group(); GSAL.add(bandeja);
  const tabua = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.02, 0.16), MAT.madeira); tabua.position.set(-0.06, 0.01, 0.06); tabua.castShadow = tabua.receiveShadow = true; bandeja.add(tabua);
  fb = criarFileira(bandeja, { base: V(0, 0.02, 0.06), comLED: true });
  fb.copos.forEach(c => c.turvar(0.6)); fb.fios.forEach(f => f.set(1)); fb.fLed.forEach(f => f.set(1)); fb.led.acender(1);
  bandeja.position.set(0.62, 0, 0.32); bandeja.rotation.y = -0.45;
  // --- laboratório (estúdio azul): tudo o que o estúdio cria vai para GLAB
  GLAB = new THREE.Group(); scene.add(GLAB);
  const antes = new Set(scene.children);
  est = criarEstudio({ scene, renderer, centroX: 0, comprimento: 40, paredeZ: -2.6, nevoa: [4, 16] });
  envLab = scene.environment;
  scene.children.filter(c => !antes.has(c)).forEach(c => GLAB.add(c));
  banc = criarBancada(GLAB);
  fil = criarFileira(GLAB, { base: V(0, MESA, 0.06), comLED: true });
  poteLab = criarPote(); poteLab.set(0.8); GLAB.add(poteLab.grupo);
  sondas = [fioVivo(GLAB, 'preto'), fioVivo(GLAB, 'vermelho')];
  GLAB.updateMatrixWorld(true);
  const bf = banc.fonte.bornes();
  fiosFonte = [criarFio(GLAB, bf[0], banc.cE.contatoA(), { cor: 'vermelho', barriga: 0.0, altura: 0.12 }), criarFio(GLAB, bf[1], banc.cE.contatoB(), { cor: 'preto', barriga: 0.0, altura: 0.09 })];
  beacon = new THREE.PointLight(0xff2a2a, 0, 3.5, 1); beacon.position.set(1.15, MESA + 0.9, 0.75); GLAB.add(beacon);
  gas = criarGas(scene, 70); bolhas = criarBolhas(scene, 180); ions = criarIons(scene);
}

// ------------------------------------------------------------------------------------------------ ajudas
function olhar(p, a, fov, roll = 0) { cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(a); if (roll) cam.rotateZ(roll); cam.fov = fov; cam.updateProjectionMatrix(); }
const mm2fov = mm => 2 * Math.atan(18 / mm) * 180 / Math.PI;            // lente (mm, full frame em pé) → fov vertical

function lugar(nome, hora = 0) {
  GSAL.visible = nome === 'praia'; GLAB.visible = nome === 'lab';
  if (nome === 'praia') {
    sal.hora(hora); scene.environment = hora > 0.5 ? envPor : envDia; scene.environmentIntensity = 0.9; scene.background = null;
    scene.fog = new THREE.Fog(hora > 0.5 ? 0xe8a878 : 0xc4dcf0, 60, 700); renderer.toneMappingExposure = 0.92 + 0.15 * hora;
  } else {
    scene.environment = envLab; scene.environmentIntensity = 1.0; scene.background = new THREE.Color(AZUL); scene.fog = new THREE.Fog(AZUL, 4, 16); renderer.toneMappingExposure = 1.0;
  }
}
function esconderTudo() {
  cien.grupo.visible = false; maoD.grupo.visible = false; paMao.visible = false; poteEsq.grupo.visible = false; pote.grupo.visible = true;
  esconderCristais(); gas.esconder(); bolhas.esconder(); ions.mostrar(false); sondas.forEach(s => s.esconder()); poteLab.grupo.visible = false;
}
function poseCientista(tClip, t, { origem = [0, 0, 0], yaw = 0, tRef = 0.45, ofegante = 0.25 } = {}) {
  aplicarMocap(cien, mocap, tClip, { origem, yaw, tRef });
  vida(cien, t, { forca: 0.6, ofegante });
  cien.dedos('r', 0.85, { polegar: 0.6 }); cien.dedos('l', 0.25);
  cien.grupo.updateMatrixWorld(true);
}
/** cientista em pé na bancada (de frente para −z), com IK do braço direito até `maoD` (mundo) */
function cientistaNaBancada(t, { pos = CIEN_LAB, maoAlvo = null, maoEsq = null, ofegante = 0.2, recua = 0 } = {}) {
  cien.grupo.visible = true; paMao.visible = false; poteEsq.grupo.visible = false;
  poseCientista(0.12, t, { origem: [pos.x, 0, pos.z], yaw: Math.PI, tRef: 0.12, ofegante });
  if (recua) { cien.dobrar('spine_01', -9 * recua, 0, 0).dobrar('spine_02', -7 * recua, 0, 0).dobrar('neck_01', -8 * recua, 0, 0); }
  if (maoAlvo) cien.ik('upperarm_r', 'lowerarm_r', 'hand_r', maoAlvo, V(0.6, -1, 0.3));
  if (maoEsq) cien.ik('upperarm_l', 'lowerarm_l', 'hand_l', maoEsq, V(-0.6, -1, 0.3));
  cien.grupo.updateMatrixWorld(true);
}
function esconderCristais() { for (let i = 0; i < cristais.N; i++) cristais.esconder(i); cristais.fim(); }
/** cristais saindo de `boca` entre t0 e t1 e caindo; somem (dissolvem) ao chegar em y < topo dentro do raio de `centro` */
function chuva(u, boca, t0, t1, centro, raio, topo, { dissolve = false, v = V(-0.03, 0, 0), esp = 0.018 } = {}) {
  for (let i = 0; i < cristais.N; i++) {
    const te = lerp(t0, t1, Math.pow(i / cristais.N, 0.9)) + 0.03 * rnd(i), dt = u - te;
    if (dt < 0) { cristais.esconder(i); continue; }
    const v0 = V(v.x - 0.06 * rnd(i + 3), -0.02 + 0.04 * rnd(i + 7), v.z + (rnd(i + 11) - 0.5) * 0.05);
    let x = boca.x + v0.x * dt + (rnd(i + 5) - 0.5) * esp, y = boca.y + v0.y * dt - 4.9 * dt * dt, z = boca.z + v0.z * dt + (rnd(i + 9) - 0.5) * esp;
    const dentro = Math.hypot(x - centro.x, z - centro.z) < raio;
    if (y < topo && dentro) {
      if (!dissolve) { cristais.esconder(i); continue; }
      const tHit = Math.sqrt(Math.max(0, (boca.y - topo)) / 4.9), afunda = Math.max(0, dt - tHit), esc = Math.max(0, 1 - afunda / 1.1);
      if (esc <= 0) { cristais.esconder(i); continue; }
      cristais.pos(i, x, Math.max(centro.y + 0.006, topo - afunda * 0.035), z, i + afunda * 2, esc); continue;
    }
    if (y < centro.y) { cristais.pos(i, x, centro.y + 0.002, z, i); continue; }
    cristais.pos(i, x, y, z, dt * 9);
  }
  cristais.fim();
}
const mostrarEletrodos = n => fil.copos.forEach((c, i) => c.mostrarEletrodos(i < n));

// ================================================================================================ PRAIA
function cenaMascara(u, tGlobal, hora = 0) {                       // P1: máscara entre os montes de sal (gancho)
  lugar('praia', hora); esconderTudo(); bandeja.visible = false;
  cien.grupo.visible = true; paMao.visible = true; pote.grupo.visible = false;
  const tc = clipeMascara(u); poseCientista(tc, tGlobal);
  paMao.userData.pa.carga.visible = tc > 1.0;
  const vis = cien.visorMundo();
  const k = suave(inv(0, 2.5, u)), w = 0.5 * Math.sin(Math.PI * clamp(inv(0.4, 2.1, u)));
  const ponta = paMao.userData.pa.grupo.localToWorld(V(0, 0.2, 0));
  const foco = vis.clone().lerp(ponta, w);
  const off = V(lerp(0.36, 0.2, k), lerp(-0.6, -0.24, k) - 0.25 * w, lerp(1.0, 0.46, k) + 0.45 * w);
  const p = vis.clone().add(off); p.y = Math.max(p.y, 0.28);
  olhar(p, foco.add(V(0, lerp(-0.12, -0.02, k), 0)), lerp(mm2fov(22), mm2fov(30), k));
  sal.sombraEm(V(0, 0.8, 0.8));
}
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion();
function poseMaoPa(u) {
  const k = suave(inclinaPa(u)), trem = 0.004 * Math.sin(u * 23) * k;
  const ang = lerp(0.05, 0.95, k);
  const B = V(-Math.cos(ang), -Math.sin(ang), 0.12).normalize();
  const Z = V(0, -1, 0).applyAxisAngle(V(0, 0, 1), -ang).applyAxisAngle(B, -0.25 * k).normalize();
  const Y = Z.clone().cross(B).normalize(); Z.copy(B).cross(Y).normalize();
  _m.makeBasis(B, Y, Z); _q.setFromRotationMatrix(_m); maoD.grupo.quaternion.copy(_q);
  maoD.grupo.position.set(0, 0, 0); maoD.grupo.updateMatrixWorld(true);
  const pontaL = paSolta.grupo.localToWorld(V(0, 0.076 + 0.17, 0));
  maoD.grupo.position.copy(POTE).add(V(0.012 + 0.03 * (1 - k), pote.H + 0.075 + 0.02 * (1 - k) + trem, 0)).sub(pontaL); maoD.grupo.updateMatrixWorld(true);
  return paSolta.grupo.localToWorld(V(0, 0.076 + 0.17, 0));
}
function cenaPote(u) {                                              // P2: macro, cristais caindo da pá no pote
  lugar('praia'); esconderTudo(); bandeja.visible = false;
  maoD.grupo.visible = true; paSolta.grupo.visible = true;
  const ponta = poseMaoPa(u);
  const enchido = inv(QUEDA0 + 0.25, QUEDA1 + 0.3, u);
  pote.set(lerp(0.12, 0.82, suave(enchido)));
  paSolta.carga.scale.y = 0.17 * 0.38 * (1 - 0.85 * suave(inv(QUEDA0, QUEDA1, u)));
  paSolta.carga.visible = u < QUEDA1 + 0.1;
  const topo = POTE.y + 0.008 + lerp(0.12, 0.82, suave(enchido)) * (pote.H - 0.03) + 0.01;
  chuva(u, ponta, QUEDA0, QUEDA1, POTE, pote.R * 0.92, topo, { v: V(-0.03, 0, 0) });
  const k = suave5(inv(0, 2.5, u));
  olhar(V(POTE.x + lerp(0.06, 0.0, k), POTE.y + lerp(pote.H + 0.22, pote.H * 0.6, k), POTE.z + lerp(0.95, 0.82, k)),
    V(POTE.x + lerp(0.05, 0.0, k), POTE.y + lerp(pote.H + 0.08, pote.H * 0.52, k), POTE.z), mm2fov(100));
  sal.sombraEm(POTE.clone().add(V(0, 0.1, 0)));
}
function cenaDrone(u, t) {                                          // P3: drone sobe e recua: ele de pé na salina com o pote, mar atrás
  lugar('praia'); esconderTudo(); bandeja.visible = false; pote.grupo.visible = false;
  cien.grupo.visible = true; paMao.visible = true; paMao.userData.pa.carga.visible = false; poteEsq.grupo.visible = true;
  poseCientista(0.12, t, { tRef: 0.45 });
  const k = suave(inv(0, 2.7, u));
  const alvo = V(0.2, lerp(1.2, 0.6, k), lerp(0.2, -3, k));
  const p = V(lerp(0.7, 5.0, k), lerp(1.45, 11, k), lerp(1.7, 12, k));
  // chicote (whip pan) nos últimos 0,3 s: a câmera gira rápido para a direita
  const w = suave(inv(2.7, 3.0, u)); const dir = alvo.clone().sub(p).applyAxisAngle(V(0, 1, 0), -1.4 * w);
  olhar(p, p.clone().add(dir), lerp(mm2fov(35), mm2fov(28), k));
  sal.sombraEm(V(0, 0.8, 0));
}
function cenaFecho(u, t) {                                          // P12: salina ao pôr do sol; a pilha acesa na areia; volta ao quadro 0
  if (u >= 5.3) { cenaMascara(0, 0, 0); return; }
  lugar('praia', 1); esconderTudo(); bandeja.visible = true; pote.grupo.visible = false;
  cien.grupo.visible = true; paMao.visible = true; paMao.userData.pa.carga.visible = false;
  poseCientista(0.12, t, { tRef: 0.45, ofegante: 0.1 });
  const vis = cien.visorMundo(), led = fb.led.grupo.getWorldPosition(V()).add(V(0, 0.01, 0));
  const k = suave(inv(0.3, 4.6, u)), k2 = suave(inv(2.0, 3.7, u));
  const alvo = led.clone().add(V(-0.07, -0.01, 0)).lerp(vis, k2);
  const p = led.clone().add(V(0.14, 0.06, 0.4)).lerp(vis.clone().add(V(0.32, -0.24, 0.95)), k);
  olhar(p, alvo, mm2fov(lerp(40, 32, k)));
  sal.sombraEm(V(0, 0.6, 0.6));
}

// ================================================================================================ LABORATÓRIO
function inicioLab() { lugar('lab'); esconderTudo(); est.ajustarSol(V(0, MESA, 0), 1.6); beacon.intensity = 0; }
const giroflex = (t, on) => on ? 2.6 * Math.pow(0.5 + 0.5 * Math.cos(t * 2 * Math.PI * 1.6), 3) : 0;
function cenaCopos(u, t) {                                          // P4: por cima do ombro: o sal entra nos copos e dissolve
  inicioLab(); mostrarEletrodos(0); fil.fios.forEach(f => f.set(0)); fil.fLed.forEach(f => f.set(0)); fil.led.acender(0); banc.mult.set('0.00', 0);
  // pote na mão: passa sobre o copo 1 e depois o copo 2 (despeja nos dois; os outros já têm sal)
  const ida = suave(inv(0.2, 1.0, u)), troca = suave(inv(1.55, 2.0, u));
  const xCopo = lerp(XC[0], XC[1], troca), inclina = 1.75 * Math.max(sino(0.6, 1.6, u), sino(1.95, 2.9, u)) ;
  const boca0 = V(xCopo + 0.07, MESA + 0.2 + 0.06 * (1 - ida), 0.06);
  poteLab.grupo.visible = true; poteLab.set(lerp(0.8, 0.45, inv(0.6, 2.9, u)));
  poteLab.grupo.position.copy(boca0); poteLab.grupo.rotation.set(0, 0, inclina);
  poteLab.grupo.updateMatrixWorld(true);
  const boca = poteLab.grupo.localToWorld(V(-0.05, poteLab.H, 0));
  fil.copos.forEach((c, i) => c.turvar(i >= 2 ? 0.6 : i === 0 ? 0.6 * suave(inv(1.0, 2.4, u)) : 0.6 * suave(inv(2.3, 3.0, u))));
  const c0 = fil.copos[u < 1.8 ? 0 : 1].grupo.position;
  chuva(u < 1.8 ? u : u - 1.35, boca, 0.75, 1.5, c0, COPO.R * 0.93, c0.y + COPO.agua, { dissolve: true, v: V(0.01, 0, 0), esp: 0.01 });
  cientistaNaBancada(t, { maoAlvo: poteLab.grupo.localToWorld(V(0.06, 0.06, 0)) });
  // câmera atrás do ombro direito, travelling lateral; entra com o fim do chicote
  const k = suave(inv(0, 3, u)), w = 1 - suave(inv(0, 0.3, u));
  const p = V(lerp(0.55, 0.42, k), lerp(2.0, 1.9, k), lerp(1.08, 0.98, k)), alvo = V(lerp(-0.2, -0.3, k), MESA + 0.08, 0.04);
  const dir = alvo.clone().sub(p).applyAxisAngle(V(0, 1, 0), 1.2 * w);
  olhar(p, p.clone().add(dir), mm2fov(45));
}
function cenaCelula(u, t) {                                         // P5: cobre e prego entram no copo 1; pontas do multímetro; 0,80 V
  inicioLab(); fil.fios.forEach(f => f.set(0)); fil.fLed.forEach(f => f.set(0)); fil.led.acender(0);
  fil.copos.forEach(c => c.turvar(0.6)); mostrarEletrodos(1);
  const desce = suave(inv(0.1, 0.9, u)), c0 = fil.copos[0];
  c0.A.position.y = 0.07 + 0.06 * (1 - desce); c0.B.position.y = 0.06 * (1 - suave(inv(0.4, 1.2, u)));
  GLAB.updateMatrixWorld(true);
  // mão de luva empurra o cobre para dentro, depois sai
  maoD.grupo.visible = true; paSolta.grupo.visible = false;
  const pin = c0.contatoA().add(V(0, 0.01, 0)), sai = suave(inv(1.1, 1.6, u));
  segurar(maoD, pin.clone().add(V(0.02 * sai, 0.12 * sai, 0.06 * sai)), V(0, 0, 1), V(1, 0, 0), { d: [0.5, 0.75, 0.85, 0.9], p: { abre: 0.1, gira: 0.5, dobra: 0.4 } });
  // pontas de prova tocam o prego (preta) e o cobre (vermelha)
  const toca = suave(inv(1.4, 2.0, u)), [bP, bV] = banc.mult.bornes();
  sondas[0].set(bP, c0.contatoB().add(V(-0.01 * (1 - toca), 0.08 * (1 - toca), 0.03 * (1 - toca))));
  sondas[1].set(bV, c0.contatoA().add(V(0.01 * (1 - toca), 0.08 * (1 - toca), 0.03 * (1 - toca))));
  banc.mult.set(u > 2.05 ? '0.80' : '0.00', u > 2.05 ? 1 : 0);
  // câmera 85 mm: do copo para o visor do multímetro
  const k = suave(inv(1.6, 2.8, u)), tela = banc.mult.tela.localToWorld(V(0, -0.005, 0));
  const alvo = c0.grupo.position.clone().add(V(0, 0.08, 0)).lerp(tela, k);
  olhar(c0.grupo.position.clone().add(V(lerp(0.1, 0.13, k), lerp(0.11, 0.15, k), lerp(0.5, 0.44, k))), alvo, mm2fov(lerp(70, 85, k)));
}
const SERIE = [0.6, 2.0, 3.4];                                     // instantes (no plano 6) em que cada garra fecha
function leituraSerie(u) { let n = 1; SERIE.forEach(s => { if (u > s + 0.55) n++; }); return n; }
function cenaSerie(u, t) {                                          // P6: liga os copos em série; o visor sobe 1,60 → 2,40 → 3,20
  inicioLab(); fil.fLed.forEach(f => f.set(0)); fil.led.acender(0); fil.copos.forEach(c => { c.turvar(0.6); c.A.position.y = 0.07; c.B.position.y = 0; }); mostrarEletrodos(4);
  GLAB.updateMatrixWorld(true);
  let ativo = -1;
  fil.fios.forEach((f, i) => { const k = suave(inv(SERIE[i], SERIE[i] + 0.5, u)); if (k > 0 && k < 1) ativo = i; f.set(k, k < 1 ? f.ponto(k) : null); });
  const n = leituraSerie(u), [bP, bV] = banc.mult.bornes();
  sondas[0].set(bP, fil.copos[0].contatoB());
  sondas[1].set(bV, fil.copos[n - 1].contatoA());
  banc.mult.set((0.8 * n).toFixed(2), 1);
  // mão leva a garra ativa
  if (ativo >= 0) { const f = fil.fios[ativo], k = suave(inv(SERIE[ativo], SERIE[ativo] + 0.5, u)); maoD.grupo.visible = true; paSolta.grupo.visible = false;
    segurar(maoD, f.ponto(k).add(V(0, 0.03, 0)), V(0, 0, 1), V(0, -1, 0.3), { d: [0.4, 0.6, 0.8, 0.85], p: { abre: 0.1, gira: 0.6, dobra: 0.35 } }); }
  // câmera baixa ao longo da fileira, acompanhando a garra
  const xa = lerp(XC[0], XC[3], suave(inv(0, 4.6, u)));
  olhar(V(xa + 0.08, MESA + 0.24, 0.62), V(lerp(xa, -0.12, 0.35), MESA + 0.05, -0.04), mm2fov(32));
}
function cenaLED(u, t) {                                            // P7: a garra fecha no LED e ele acende
  inicioLab(); fil.copos.forEach(c => { c.turvar(0.6); c.A.position.y = 0.07; c.B.position.y = 0; }); mostrarEletrodos(4); fil.fios.forEach(f => f.set(1));
  GLAB.updateMatrixWorld(true);
  const kF = suave(inv(0.2, 1.0, u)); fil.fLed[1].set(1); fil.fLed[0].set(kF, kF < 1 ? fil.fLed[0].ponto(kF) : null);
  const luz = suave(inv(1.05, 1.4, u)); fil.led.acender(luz); banc.mult.set('3.20', 1);
  est.sol.intensity = 2.2 * (1 - 0.45 * luz);
  if (kF < 1) { maoD.grupo.visible = true; paSolta.grupo.visible = false; segurar(maoD, fil.fLed[0].ponto(kF).add(V(0, 0.03, 0)), V(0, 0, 1), V(0, -1, 0.3), { d: [0.4, 0.6, 0.8, 0.85], p: { abre: 0.1, gira: 0.6, dobra: 0.35 } }); }
  else { maoD.grupo.visible = true; const s = suave(inv(1.0, 1.8, u)); segurar(maoD, fil.led.anodo().add(V(0.015 + 0.03 * s, 0.035 + 0.05 * s, 0.01 + 0.06 * s)), V(0, 0, 1), V(0, -1, 0.3), { d: [0.4, 0.6, 0.8, 0.85], p: { abre: 0.3, gira: 0.6, dobra: 0.2 } }); }
  const ledP = fil.led.grupo.localToWorld(V(0, 0.011, 0)), k = suave(inv(0, 3, u));
  olhar(ledP.clone().add(V(lerp(0.1, 0.05, k), lerp(0.07, 0.03, k), lerp(0.32, 0.17, k))), ledP.clone().add(V(-0.01, -0.005, 0)), mm2fov(85));
}
function cenaDentro(u, t) {                                         // P8: câmera impossível dentro do copo 1 (ilustração)
  inicioLab(); fil.copos.forEach(c => { c.turvar(0.6); c.A.position.y = 0.07; c.B.position.y = 0; }); mostrarEletrodos(4); fil.fios.forEach(f => f.set(1)); fil.fLed.forEach(f => f.set(1)); fil.led.acender(1);
  banc.mult.set('3.20', 1); est.sol.intensity = 1.2; GLAB.updateMatrixWorld(true);
  const c0 = fil.copos[0], cen = c0.grupo.position.clone(), prego = c0.B.localToWorld(V(0, 0.0, 0)), cobre = c0.A.localToWorld(V(0, -0.06, 0));
  const saindo = suave(inv(4.0, 5.0, u));
  ions.mostrar(true); ions.set(t, { centro: cen, R: COPO.R, h: COPO.agua, prego, fio: fil.fLed[1], ativo: 1 });
  bolhas.set(t, [cobre.clone().add(V(0.002, 0.01, 0.001)), cobre.clone().add(V(-0.003, 0.02, 0.001)), cobre.clone().add(V(0.0, 0.035, -0.001))], { taxa: 0.5, topo: COPO.agua - 0.012, raio: 0.0009 });
  c0.agua.material.side = THREE.DoubleSide;
  const dentro = saindo < 0.5;
  scene.fog = dentro ? new THREE.Fog(0x2f86b0, 0.005, 0.09) : new THREE.Fog(AZUL, 4, 16); scene.background = new THREE.Color(dentro ? 0x2f86b0 : AZUL);
  const a = 0.5 + u * 0.35, r = lerp(0.022, 0.012, sino(0, 4, u));
  const pIn = V(cen.x + Math.cos(a) * r, cen.y + lerp(0.022, 0.04, inv(0, 4, u)), cen.z + Math.sin(a) * r);
  const pOut = V(cen.x + 0.05, MESA + 0.22, cen.z + 0.25);
  const p = pIn.clone().lerp(pOut, saindo), alvo = prego.clone().add(V(0, 0.03, 0)).lerp(fil.led.grupo.position.clone(), saindo * 0.6);
  olhar(p, alvo, lerp(mm2fov(18), mm2fov(35), saindo));
}
function cenaFonte(u, t) {                                          // P9: a fonte de bancada entra no circuito; ele gira o botão
  inicioLab(); fil.copos.forEach(c => { c.turvar(0.6); c.A.position.y = 0.07; c.B.position.y = 0; }); mostrarEletrodos(4); fil.fios.forEach(f => f.set(1)); fil.fLed.forEach(f => f.set(1)); fil.led.acender(1);
  banc.cE.turvar(0.6); fiosFonte.forEach(f => f.set(1)); banc.fonte.ligar(u > 2.0);
  const gira = suave(inv(1.0, 2.0, u)); banc.fonte.botao.rotation.z = -2.2 * gira;
  GLAB.updateMatrixWorld(true);
  const bot = banc.fonte.botao.localToWorld(V(0, 0, 0.02));
  // mão de luva entra pela direita, segura o botão, gira e sai
  const qb = banc.fonte.botao.getWorldQuaternion(new THREE.Quaternion()), chega = suave(inv(0.2, 0.95, u)), sai = suave(inv(2.2, 2.9, u)), afasta = (1 - chega) + sai;
  maoD.grupo.visible = true; paSolta.grupo.visible = false;
  segurar(maoD, bot.clone().add(V(0.09 * afasta, -0.03 * afasta, 0.012 + 0.12 * afasta)), V(1, 0, 0).applyQuaternion(qb), V(0, 0, -1).applyQuaternion(qb), { d: [0.55, 0.7, 0.8, 0.85], p: { abre: 0.0, gira: 0.7, dobra: 0.5 } });
  est.sol.intensity = 2.0; est.sol.color.setRGB(0.85, 0.92, 1.0);
  const k = suave(inv(0, 3, u));
  olhar(bot.clone().add(V(lerp(-0.3, -0.24, k), lerp(0.02, 0.06, k), lerp(0.3, 0.22, k))), bot.clone().add(V(-0.04, -0.015, 0)), mm2fov(35));
}
function cenaCloro(u, t) {                                          // P10: bolhas fortes, gás amarelo-esverdeado, detector apita (ângulo holandês)
  inicioLab(); mostrarEletrodos(4); banc.cE.turvar(0.6); fiosFonte.forEach(f => f.set(1)); banc.fonte.ligar(true); banc.fonte.botao.rotation.z = -2.2;
  GLAB.updateMatrixWorld(true);
  const cE = banc.cE, a = cE.A.localToWorld(V(0, -0.05, 0)), b = cE.B.localToWorld(V(0, -0.05, 0)), topoA = cE.grupo.position.y + COPO.agua;
  bolhas.set(t, [a, a.clone().add(V(0.002, 0.01, 0)), b, b.clone().add(V(-0.002, 0.012, 0)), a.clone().add(V(0, 0.02, 0.001)), b.clone().add(V(0, 0.025, 0))], { taxa: 0.95, topo: COPO.agua - 0.008, raio: 0.0013 });
  gas.atualizar(t - 30, V(a.x, topoA + 0.004, a.z), { dens: suave(inv(0.3, 1.6, u)), vento: V(0.004, 0, 0.012), alturaMax: 0.6 });
  const alarme = u > 1.4; banc.det.alarme(alarme ? 1 : 0, Math.floor(t * 4) % 2 === 0);
  // câmera: começa no copo (holandês) e sobe seguindo o gás até a placa
  beacon.intensity = giroflex(t, alarme);
  const k = suave(inv(1.8, 4.0, u)), placa = banc.capela.placa.localToWorld(V(0, -0.01, 0)), c = cE.grupo.position;
  const alvo = c.clone().add(V(-0.07, 0.06, 0)).lerp(placa, k);
  const p = c.clone().add(V(-0.1, 0.09, 0.42)).lerp(V(c.x - 0.02, MESA + 0.62, 1.15), k);
  olhar(p, alvo, mm2fov(lerp(45, 35, k)), lerp(0.2, 0.0, k));
}
function cenaVisor(u, t) {                                          // P11: o gás passa na frente do visor; ele recua, desliga; a capela suga
  inicioLab(); mostrarEletrodos(4); banc.cE.turvar(0.6); fiosFonte.forEach(f => f.set(1));
  const desl = u > 1.6; banc.fonte.ligar(!desl); banc.fonte.botao.rotation.z = -2.2;
  GLAB.updateMatrixWorld(true);
  const cx = banc.capela.grupo.position.x, recua = suave(inv(0.3, 1.0, u)) * (1 - 0.4 * suave(inv(2.5, 4.5, u)));
  cientistaNaBancada(t, { pos: V(cx, 0, 0.66), recua, ofegante: lerp(0.4, 1, recua) });
  const vis = cien.visorMundo(), suga = suave(inv(1.9, 3.6, u));
  const exaustor = banc.capela.grupo.localToWorld(banc.capela.exaustor.clone());
  gas.atualizar(t - 30, vis.clone().add(V(-0.08, -0.36, -0.2)), { dens: 1.3 - suga * 1.2, vento: V(0.025, 0.035, 0.03), suga, exaustor, alturaMax: 0.55 });
  banc.det.alarme(u < 3.5 ? 1 : 0, Math.floor(t * 4) % 2 === 0); beacon.intensity = giroflex(t, u < 3.5);
  const k = suave(inv(0, 5, u));
  const p = vis.clone().add(V(lerp(0.16, 0.12, k), lerp(-0.32, -0.26, k), lerp(-0.5, -0.36, k)));
  olhar(p, vis.clone().add(V(0, -0.03, 0)), mm2fov(35));
}

export function atualizar(t) {
  const pl = plano(t), u = t - pl.t0;
  UT.value = t;
  est && (est.sol.intensity = 2.2, est.sol.color.setRGB(1, 1, 1));
  switch (pl.id) {
    case 'mascara': cenaMascara(u, t); break;
    case 'pote': cenaPote(u); break;
    case 'drone': cenaDrone(u, t); break;
    case 'copos': cenaCopos(u, t); break;
    case 'celula': cenaCelula(u, t); break;
    case 'serie': cenaSerie(u, t); break;
    case 'led': cenaLED(u, t); break;
    case 'dentro': cenaDentro(u, t); break;
    case 'fonte': cenaFonte(u, t); break;
    case 'cloro': cenaCloro(u, t); break;
    case 'visor': cenaVisor(u, t); break;
    case 'fecho': cenaFecho(u, t); break;
  }
}
export function efeitos(t) {
  const pl = plano(t), u = t - pl.t0;
  let subs = { mascara: 7, pote: 4, drone: 5, copos: 4, celula: 3, serie: 3, led: 3, dentro: 4, fonte: 3, cloro: 4, visor: 4, fecho: 4 }[pl.id] || 3;
  if (pl.id === 'drone' && u > 2.6) subs = 9;
  if (pl.id === 'copos' && u < 0.35) subs = 9;
  let flash = 0;
  if (pl.id === 'fecho' && u > 5.3) flash = 1 - clamp((u - 5.3) / 0.4);
  if (pl.id === 'dentro') flash = Math.max(0, 0.6 * (1 - clamp(u / 0.35)));
  if (pl.id === 'cloro') flash = 0;
  return { subs, flash };
}
export async function construir() { await montar(); return { total: Q.has('teste') ? 5 : TOTAL }; }
