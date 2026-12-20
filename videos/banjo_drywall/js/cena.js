// Short "O banjo do drywall" (sem narração, sem legenda). Protagonista: o gesseiro de macacão branco e luvas azuis.
// Gancho na fita com massa saindo da ponta do banjo e a espátula assentando → revela o gesseiro na junta deitada →
// o banjo no ar, montado peça por peça (costas, aro, eixo, bocal, lâminas, parafuso, rolo), a fita pela fenda, a massa em corte,
// a fita saindo com massa e o parafuso engrossando a camada, tampa, trava, alça, marca → desce na tábua → sacode → cola a ponta →
// puxa e desliza a espátula (raio X: o rolo gira e a fita passa pela massa) → corta na lâmina serrilhada → tira o excesso →
// sala pronta e mergulho de volta ao quadro 0.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { criarMotor } from '../../core/motor.js';
import { clamp, lerp, suave } from '../../core/util.js';
import { carregarMocap, aplicarMocap, vida } from '../../lucas_poder/js/mocap.js';
import { criarSala, criarBalde, criarCavalete, criarFaixa, ALTURA_TABUA, JUNTA_Y } from './sala.js';
import { criarBanjo, posarBanjo, criarFita, H } from './banjo.js';
import { criarGesseiro } from '../../bazuca_drywall/js/gesseiro.js';
import { PLANOS, TOTAL, plano, sv, SEG1, SEG2, passada, pGancho, pSeg2, CORTE, limpaX, MONT } from './tempo.js';
export { PLANOS, TOTAL, plano };

export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 1.0, near: 0.004, far: 60, fov: 50 });
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const Q = new URLSearchParams(location.search);
const JY = JUNTA_Y;
const CAV = V(0.0, 0, 1.75);                                   // cavalete (centro da tábua no chão)
const BALDE = V(-0.56, ALTURA_TABUA, 1.75);
const NARIZ_TABUA = V(-0.2, ALTURA_TABUA + H + 0.0016, 1.75);  // banjo deitado na tábua, ponta para −x, borda de cima para o gesseiro
const DIR_PAREDE = V(-0.97, 0, -0.242).normalize();             // ponta para −x, inclinada 14° para a parede
const NARIZ_Z = 0.018;

let sala, B, balde, cav, ges, mocap, faca, vao, f1, f2, ex1, ex2, poeira;

// ------------------------------------------------------------------------------------------------ espátula de 15 cm
const MT = {
  aco: new THREE.MeshStandardMaterial({ color: 0xeef1f4, roughness: 0.3, metalness: 0.55, side: THREE.DoubleSide }),
  cabo: new THREE.MeshStandardMaterial({ color: 0x1f56b8, roughness: 0.45 }),
  preto: new THREE.MeshStandardMaterial({ color: 0x18191c, roughness: 0.6 }),
  latao: new THREE.MeshStandardMaterial({ color: 0xc89a3c, roughness: 0.3, metalness: 1 }),
  massa: new THREE.MeshStandardMaterial({ color: 0xcfcabe, roughness: 0.75 }),
};
/** origem no meio do fio, fio ao longo de x local, cabo para −y, lâmina no plano xy */
function criarFaca() {
  const g = new THREE.Group();
  const sh = new THREE.Shape(); sh.moveTo(-0.075, 0); sh.lineTo(0.075, 0); sh.lineTo(0.03, -0.085); sh.lineTo(-0.03, -0.085); sh.lineTo(-0.075, 0);
  const lam = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.0012, bevelEnabled: false }), MT.aco); lam.position.z = -0.0006; g.add(lam);
  const bolo = new THREE.Mesh(new THREE.CapsuleGeometry(0.008, 0.12, 4, 12), MT.massa); bolo.rotation.z = Math.PI / 2; bolo.position.set(0, -0.012, 0.007); bolo.scale.set(1, 1, 0.6); g.add(bolo);
  const vir = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.018, 0.013), MT.latao); vir.position.set(0, -0.094, 0); g.add(vir);
  const cabo = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.011, 0.12, 24), MT.cabo); cabo.scale.z = 0.6; cabo.position.y = -0.16; g.add(cabo);
  const tampa = new THREE.Mesh(new THREE.SphereGeometry(0.015, 16, 10), MT.preto); tampa.position.y = -0.222; g.add(tampa);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  g.userData.bolo = bolo;
  return g;
}
/** poeira de gesso flutuando no facho de sol */
function criarPoeira(n = 700) {
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) pos.set([lerp(-2.3, 1.1, Math.random()), lerp(0.2, 2.5, Math.random()), lerp(0.1, 3.4, Math.random())], i * 3);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xfff1d8, size: 0.006, transparent: true, opacity: 0.55, depthWrite: false }));
  p.userData.base = pos.slice(); return p;
}

// ------------------------------------------------------------------------------------------------ montagem
async function montar() {
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
  scene.background = new THREE.Color(0x2b2622);
  sala = criarSala(); scene.add(sala.grupo);
  cav = criarCavalete(); cav.grupo.position.copy(CAV); scene.add(cav.grupo);
  balde = criarBalde(); balde.grupo.position.copy(BALDE); balde.grupo.rotation.y = 0.4; scene.add(balde.grupo);
  B = criarBanjo(); scene.add(B.grupo);
  // junta: excesso de massa (largo, por baixo) e a faixa (massa + fita) de cada trecho
  ex1 = criarFaixa(scene, { fita: false, largMassa: 0.118 }); ex2 = criarFaixa(scene, { fita: false, largMassa: 0.118 });
  f1 = criarFaixa(scene, { largMassa: 0.072 }); f2 = criarFaixa(scene, { largMassa: 0.072 });
  vao = criarFita(scene, { n: 30 });
  ges = await criarGesseiro(); scene.add(ges.grupo);
  mocap = await carregarMocap('../biblioteca3d/mocap/cmu/02_06.json');
  faca = criarFaca(); scene.add(faca);
  poeira = criarPoeira(); scene.add(poeira);
}

// ------------------------------------------------------------------------------------------------ ajudantes
function olhar(p, a, fov, roll = 0) { cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(a); if (roll) cam.rotateZ(roll); cam.fov = fov; cam.updateProjectionMatrix(); }
const naJunta = (x, z = 0) => V(x, JY, z);

/** faixas da parede no tempo t: até onde a fita está assentada em cada trecho e o excesso de massa ainda não tirado */
function estadoJunta(t) {
  let a1, a2;                                              // fim da fita assentada (x) — null = nada
  if (t < 6.5) a1 = passada(pGancho(t), SEG1.x0, SEG1.x1).faca; else a1 = SEG1.x1;
  if (t < 24.4) a2 = null;
  else if (t < 26) a2 = SEG2.x0 + 0.035 * sv((t - 24.4) / 0.4);
  else if (t < 34.2) a2 = passada(pSeg2(t), SEG2.x0, SEG2.x1).faca;
  else if (t < CORTE.rabo) a2 = passada(8.2, SEG2.x0, SEG2.x1).faca;
  else a2 = lerp(passada(8.2, SEG2.x0, SEG2.x1).faca, SEG2.x1 - 0.02, sv((t - CORTE.rabo) / 0.85));
  return { a1, a2 };
}
function faixas(t, forcar = null) {
  const { a1, a2 } = forcar || estadoJunta(t);
  const lim = t >= 37.5 && !forcar ? limpaX(t) : -9;     // até onde a espátula já tirou o excesso
  f1.set(naJunta(SEG1.x0), naJunta(a1));
  ex1.set(naJunta(Math.max(SEG1.x0, Math.min(a1, lim)), -0.0004), naJunta(a1, -0.0004));
  if (a2 === null) { f2.set(naJunta(SEG2.x0), naJunta(SEG2.x0)); ex2.set(naJunta(SEG2.x0), naJunta(SEG2.x0)); }
  else { f2.set(naJunta(SEG2.x0), naJunta(a2)); ex2.set(naJunta(Math.max(SEG2.x0, Math.min(a2, lim)), -0.0004), naJunta(a2, -0.0004)); }
}

/** banjo encostado na junta com a ponta em x (inclinado 14° para a parede, tampa para cima) */
function banjoNaJunta(x, { afasta = 0, torce = 0, ergue = 0 } = {}) {
  const dir = DIR_PAREDE.clone().applyAxisAngle(V(0, 1, 0), -torce * 0.45);   // torcer = a ponta vira para fora da parede
  dir.y += ergue; dir.normalize();
  posarBanjo(B, V(x, JY + ergue * 0.05, NARIZ_Z + afasta), dir, V(0, 1, 0).applyAxisAngle(V(1, 0, 0), torce * 0.2));
}
/** fita no ar entre a espátula (xk, colada) e a ponta do banjo */
function fitaNoVao(xk, { ateBanjo = true, solta = null } = {}) {
  B.fitaFora.papel.visible = false; if (B.fitaFora.camada) B.fitaFora.camada.visible = false;
  const fim = ateBanjo ? B.grupo.localToWorld(V(0, 0, 0)) : solta;
  if (!fim || fim.x - xk < 0.004) { vao.set([V(0, -9, 0), V(0.001, -9, 0)], V(0, 1, 0), V(0, 0, -1)); return; }
  const a = naJunta(xk, 0.0026), m1 = naJunta(lerp(xk, fim.x, 0.45), 0.0032), m2 = naJunta(lerp(xk, fim.x, 0.8), lerp(0.003, fim.z, 0.45)).setY(lerp(JY, fim.y, 0.5));
  vao.set([a, m1, m2, fim], V(0, 1, 0), V(0, 0, -1));
}
function escondeVao() { vao.set([V(0, -9, 0), V(0.001, -9, 0)], V(0, 1, 0), V(0, 0, -1)); }

/** espátula com o fio em `p` na parede: fio na vertical; `cabo` = para onde o cabo aponta (sai da parede) */
function facaNaParede(p, cabo = V(-0.82, 0, 0.57)) {
  const X = V(0, 1, 0), Y = cabo.clone().normalize().negate(), Z = X.clone().cross(Y).normalize();
  faca.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); faca.position.copy(p); faca.visible = true; faca.updateMatrixWorld(true);
}
const caboFaca = () => faca.localToWorld(V(0, -0.165, 0));

let passoFase = 0, ultimo = null;
/** gesseiro em pé com a mão direita em `pR` e a esquerda em `pL` (mundo; null = braço solto) */
function corpo(t, frente, pR, pL, { atras = 0.42, lado = 0.12, recua = 0, olhar: alvoOlhar = null, passo = true, base: baseFixa = null, agacha = 0, abreR = 0.85, abreL = 0.85 } = {}) {
  ges.grupo.visible = true;
  const F = frente.clone().setY(0).normalize(), R = V(-F.z, 0, F.x);
  const ref = pL ? pR.clone().lerp(pL, 0.45) : pR.clone();
  const base = baseFixa ? baseFixa.clone() : ref.setY(0).addScaledVector(F, -atras).addScaledVector(R, lado);
  aplicarMocap(ges, mocap, 0.12, { origem: [base.x, 0, base.z], yaw: Math.atan2(F.x, F.z), tRef: 0.12 });
  vida(ges, t, { forca: 0.5, ofegante: 0.15 });
  if (passo) {                                       // passinhos pela distância andada (para o lado também)
    if (ultimo) passoFase += base.distanceTo(ultimo) / 0.3 * Math.PI; ultimo = base.clone();
    const s = Math.sin(passoFase); ges.dobrar('thigh_l', -12 * s, 0, 6 * Math.abs(s)).dobrar('thigh_r', 12 * s, 0, -6 * Math.abs(s)).dobrar('calf_l', 16 * Math.max(0, s), 0, 0).dobrar('calf_r', 16 * Math.max(0, -s), 0, 0);
  }
  if (recua) ges.dobrar('spine_01', recua, 0, 0).dobrar('spine_02', recua * 0.7, 0, 0);
  if (agacha) { ges.grupo.position.y -= 0.18 * agacha; ges.dobrar('thigh_l', -45 * agacha, 0, 0).dobrar('thigh_r', -45 * agacha, 0, 0).dobrar('calf_l', 80 * agacha, 0, 0).dobrar('calf_r', 80 * agacha, 0, 0); }
  ges.grupo.updateMatrixWorld(true);
  const polo = V(0, -1, 0).addScaledVector(R, 0.7), poloL = V(0, -1, 0).addScaledVector(R, -0.7);
  ges.ik('upperarm_r', 'lowerarm_r', 'hand_r', pR.clone().add(V(0, -0.025, 0)), polo);
  if (pL) ges.ik('upperarm_l', 'lowerarm_l', 'hand_l', pL.clone().add(V(0, -0.025, 0)), poloL);
  ges.dedos('r', abreR, { polegar: 0.6 }); ges.dedos('l', abreL, { polegar: 0.6 });
  if (alvoOlhar) ges.olharPara(alvoOlhar, 0.85);
  ges.grupo.updateMatrixWorld(true);
}
/** banjo pendurado pela alça na mão `mao`, com a ponta para `dirX` */
function banjoNaMao(mao, dirX, tampaZ = V(0, 1, 0)) {
  posarBanjo(B, V(0, 0, 0), dirX, tampaZ);
  const off = mao.clone().sub(B.pegaMundo()); B.grupo.position.add(off); B.grupo.updateMatrixWorld(true);
}
function banjoNaTabua() { posarBanjo(B, NARIZ_TABUA, V(-1, 0, 0), V(0, 1, 0)); }

/** cena da parede: passada no tempo p sobre o trecho; corpo junto; devolve as posições */
function cenaParede(t, p, seg, { olho = null } = {}) {
  const s = passada(p, seg.x0, seg.x1);
  banjoNaJunta(s.ponta);
  B.abrir(0); B.raioX(false); B.fitaLocal(0); fitaNoVao(s.faca);
  facaNaParede(naJunta(s.faca, 0.0035));
  corpo(t, V(0, 0, -1), B.pegaMundo(), caboFaca(), { olhar: olho || naJunta(lerp(s.faca, s.ponta, 0.5)) });
  return s;
}
function desenrolado(t) {                               // fita total que já saiu do rolo (m)
  if (t < 6.5) return passada(pGancho(t), SEG1.x0, SEG1.x1).ponta - SEG1.x0;
  if (t < 26) return 0.15;
  return passada(pSeg2(t), SEG2.x0, SEG2.x1).ponta - SEG2.x0;
}
function nivelMassa(t) {
  if (t < 6.5) return 0.45 - 0.02 * t;
  if (t < 26) return 0.96;
  return 0.96 - 0.035 * clamp(t - 26, 0, 11);
}

// ------------------------------------------------------------------------------------------------ planos
function cenaGancho(u, t) {
  const s = cenaParede(t, pGancho(t), SEG1);
  const alvo = naJunta(lerp(s.faca, s.ponta, 0.82), 0.03);
  const k = u / 3;
  olhar(alvo.clone().add(V(lerp(0.0, 0.01, k), lerp(-0.13, -0.11, k), lerp(0.27, 0.24, k))), alvo, 52, -0.6);
}
function cenaRevela(u, t) {
  const s = cenaParede(t, pGancho(t), SEG1), k = suave(clamp(u / 3.3));
  const alvo0 = naJunta(lerp(s.faca, s.ponta, 0.82), 0.03);
  const ini = alvo0.clone().add(V(0.01, -0.11, 0.24)), fim = V(-0.55, 1.55, 2.75);
  const ctl = V(-2.0, 0.85, 0.85), pc = ini.clone().multiplyScalar((1 - k) * (1 - k)).addScaledVector(ctl, 2 * k * (1 - k)).addScaledVector(fim, k * k);
  olhar(pc, alvo0.clone().lerp(V(-1.75, 1.15, 0.3), k), 52, -0.6 * (1 - k));
}
// montagem: o banjo no ar sobre a lona azul, tampa virada para a câmera (de cima e da frente), ponta para o alto do quadro
const MONT_TZ = V(0, 0.72, 0.69).normalize(), MONT_E2 = V(0, 0.69, -0.72).normalize();
const MONT_A = Math.PI + 0.9;                                    // ponta para baixo-esquerda: a marca lê subindo para a direita
const MONT_DIR = V(1, 0, 0).multiplyScalar(Math.cos(MONT_A)).addScaledVector(MONT_E2, Math.sin(MONT_A)).normalize();
const MONT_PONTA = V(-0.12, 0.98, 1.68);
let compDentro = 0;
function cenaMontagem(u, t) {
  const M = MONT;
  ges.grupo.visible = false; faca.visible = false; escondeVao(); B.raioX(false);
  // pose: no ar sobre a tábua, perfil (lado da tampa) para a câmera, ponta para cima-direita; no fim desce e deita na tábua
  posarBanjo(B, MONT_PONTA.clone().add(V(0, 0.006 * Math.sin(u * 1.3), 0)), MONT_DIR, MONT_TZ);
  const lw = l => B.grupo.localToWorld(l);
  const centro = lw(V(-0.2, 0.02, 0)), nariz = lw(V(-0.035, 0.0, 0)), cam_ = (x, y, z) => lw(V(x, y, z));
  const d = sv((u - M.desce[0]) / (M.desce[1] - M.desce[0]));
  if (d > 0) {
    const q1 = B.grupo.quaternion.clone(), p1 = B.grupo.position.clone();
    banjoNaTabua(); const q2 = B.grupo.quaternion.clone(), p2 = B.grupo.position.clone();
    B.grupo.quaternion.slerpQuaternions(q1, q2, d); B.grupo.position.lerpVectors(p1, p2, d); B.grupo.position.y += Math.sin(d * Math.PI) * 0.04; B.grupo.updateMatrixWorld(true);
  }
  // peças
  for (let i = 0; i < 8; i++) B.peca(i, (u - M.peca(i)) / 0.6);
  B.peca(8, (u - M.tampa[0]) / (M.tampa[1] - M.tampa[0]));
  B.abrir(0.95 * (1 - sv((u - M.tampa[1]) / (M.tampa[2] - M.tampa[1]))));
  B.peca(9, (u - M.trava) / 0.45); B.peca(10, (u - M.alca) / 0.45); B.peca(11, (u - M.placa) / 0.45);
  // fita: passa pela fenda (cresce do rolo até a ponta), depois é puxada (corre) e sai com massa nas costas
  if (!compDentro) compDentro = new THREE.CatmullRomCurve3(B.caminhoDentro(0), false, 'centripetal').getLength();
  const kf = sv((u - M.fita[0]) / (M.fita[1] - M.fita[0]));
  const puxa = 0.15 * sv((u - M.puxa[0]) / (M.puxa[1] - M.puxa[0])), kp = sv((u - M.parafuso[0]) / (M.parafuso[1] - M.parafuso[0]));
  const alem = puxa + 0.05 * kp, corre = alem;
  B.peca(7, Math.min(1, (u - M.peca(7)) / 0.6));
  B.desenrolar(compDentro * kf + corre);
  if (kf < 1) B.fitaLocal(0, 1, { comp: Math.max(0.0001, compDentro * kf) });
  else B.fitaLocal(alem, lerp(0.35, 1, kp), { corre });
  if (u < M.fita[0]) B.fita.papel.visible = false;
  // massa: enche o compartimento; fica meio transparente enquanto a fita atravessa (para ver por dentro)
  B.nivel(0.96 * sv((u - M.massa[0]) / (M.massa[1] - M.massa[0]))); if (u < M.massa[0]) B.massa.visible = false;
  const corte = u > M.fita[0] && u < M.tampa[0] + 0.2; B.massaVer(1); B.massaCorte(corte); B.borda(corte);
  B.regular(2 * kp);
  // câmera: quadros-chave (posição, alvo, fov), passando de um para o outro suave
  // posições da câmera no frame do banjo (z = para fora da tampa)
  const K = [
    [0.0, cam_(-0.42, 0.1, 1.55), centro, 40],
    [2.0, cam_(-0.25, 0.05, 1.5), centro, 38],
    [2.8, cam_(0.02, 0.06, 0.42), nariz, 36],
    [4.9, cam_(0.07, 0.03, 0.4), nariz, 36],
    [5.7, cam_(-0.12, 0.04, 0.98), centro, 38],
    [7.4, cam_(-0.16, 0.03, 0.92), centro, 38],
    [8.1, cam_(-0.2, 0.03, 0.88), lw(V(-0.18, -0.01, 0)), 38],
    [9.3, cam_(-0.16, 0.02, 0.82), lw(V(-0.15, -0.015, 0)), 38],
    [10.0, cam_(-0.02, -0.03, 0.36), lw(V(-0.03, -0.015, 0)), 38],
    [10.7, cam_(0.0, -0.04, 0.33), lw(V(-0.02, -0.02, 0)), 38],
    [11.3, cam_(0.05, 0.08, 1.4), centro, 38],
    [13.1, cam_(0.12, 0.08, 1.35), centro, 38],
    [14.0, V(0.5, 1.42, 2.75), V(-0.02, 0.86, 1.75), 44],
  ];
  if (Q.has('mk')) { const c = Q.get('mk').split(',').map(Number); olhar(cam_(c[0], c[1], c[2]), lw(V(c[3], c[4], 0)), c[5] || 40); return; }
  let j = 0; while (j < K.length - 2 && u > K[j + 1][0]) j++;
  const [ta, pa, aa, fa] = K[j], [tb, pb, ab, fb] = K[j + 1], k = sv((u - ta) / (tb - ta));
  olhar(pa.clone().lerp(pb, k), aa.clone().lerp(ab, k), lerp(fa, fb, k));
}
function cenaSacode(u, t) {
  // ergue o banjo pela alça e sacode a frente para o chão duas vezes (a massa corre para a ponta)
  escondeVao(); faca.visible = false; B.abrir(0); B.raioX(false); B.regular(2);
  const sobe = sv(u / 0.5);
  const tab = (() => { banjoNaTabua(); return B.pegaMundo(); })();
  const mao = tab.clone().lerp(V(-0.12, 1.08, 2.0), sobe);
  let a = 0;
  for (const [t0, d] of [[0.65, 0.5], [1.2, 0.5]]) { const q = (u - t0) / d; if (q > 0 && q < 1) a = Math.sin(q * Math.PI) * (q < 0.35 ? 1 : 1); }
  const giro = -1.05 * a * sobe;                           // ponta para baixo
  const dir = V(-1, 0, 0).applyAxisAngle(V(0, 0, 1), giro), tz = V(0, 1, 0).applyAxisAngle(V(0, 0, 1), giro);
  banjoNaMao(mao.clone().add(V(0, -0.06 * a, 0)), dir, tz);
  B.fitaLocal(0.15, 1);
  corpo(t, V(0, 0, -1), B.pegaMundo(), null, { base: V(-0.18, 0, 2.28), passo: false, recua: lerp(26, 6, sobe) + 6 * a, olhar: B.grupo.localToWorld(V(-0.2, 0, 0)), abreR: 0.85 });
  B.nivel(nivelMassa(t)); B.desenrolar(desenrolado(t));
  olhar(V(0.62, 1.16, 1.18), V(-0.12, 1.0, 2.02), 48);
}
function cenaInicio(u, t) {
  // encosta a ponta da fita (15 cm para fora) no começo do trecho 2 e segura com a espátula
  const x0 = SEG2.x0, chega = sv(u / 1.7);
  B.abrir(0); B.raioX(false);
  const pontaFinal = x0 + 0.15;
  banjoNaJunta(lerp(pontaFinal + 0.12, pontaFinal, chega), { afasta: lerp(0.16, 0, chega) });
  const pressiona = sv((u - 1.75) / 0.6);
  if (pressiona <= 0) { B.fitaLocal(0.15, 1); escondeVao(); }
  else { B.fitaLocal(0); fitaNoVao(x0); }
  // espátula entra pela esquerda e assenta a ponta
  const pk = naJunta(x0 + 0.015, 0.0035);
  facaNaParede(pk.clone().add(V(-0.08 * (1 - pressiona), 0, 0.08 * (1 - pressiona))));
  faca.visible = u > 1.2;
  const mL = u > 1.2 ? caboFaca() : naJunta(x0 - 0.2, 0.35).setY(1.0);
  corpo(t, V(0, 0, -1), B.pegaMundo(), mL, { olhar: naJunta(x0 + 0.05) });
  B.nivel(nivelMassa(t)); B.desenrolar(desenrolado(t));
  const k = suave(clamp(u / 3.5));
  olhar(V(x0 + lerp(0.0, 0.03, k), lerp(0.97, 0.99, k), lerp(0.36, 0.33, k)), V(x0 + 0.09, 1.2, 0.02), 54, -0.5);
}
function cenaPuxa(u, t) {
  const s = cenaParede(t, pSeg2(t), SEG2);
  B.nivel(nivelMassa(t)); B.desenrolar(desenrolado(t));
  // câmera baixa, de lado, acompanhando a espátula (a junta corre na diagonal do quadro)
  const k = u / 4, xc = lerp(s.faca, s.ponta, 0.5);
  olhar(V(xc - lerp(0.16, 0.12, k), lerp(0.98, 1.0, k), 0.36), V(xc - 0.01, 1.2, 0.02), 56, -0.5);
}
function cenaDentro(u, t) {
  const s = cenaParede(t, pSeg2(t), SEG2);
  B.raioX(true); B.nivel(nivelMassa(t)); B.desenrolar(desenrolado(t));
  B.fitaLocal(0, 1, { corre: desenrolado(t) }); B.massaCorte(true); B.borda(true);   // raio X: tampa e massa transparentes, a fita corre por dentro
  // por cima da tampa, do lado da parede (a mão na alça fica na borda do quadro): o rolo girando e a fita saindo pela ponta
  // de cima, olhando reto para a tampa transparente (o mesmo corte da montagem), banjo de pé no quadro
  const c = B.grupo.localToWorld(V(-0.2, -0.01, 0)), k = clamp(u / 4.2);
  olhar(c.clone().add(V(0, lerp(0.66, 0.6, k), 0.025)), c, 46, Math.PI / 2);
  void s;
}
function cenaCorte(u, t) {
  const xk = passada(8.2, SEG2.x0, SEG2.x1).faca, xn = SEG2.x1;
  const torce = sv((t - CORTE.torce) / 0.3), afasta = sv((t - CORTE.afasta) / 0.5);
  banjoNaJunta(xn, { torce, afasta: 0.22 * afasta, ergue: 0.25 * afasta });
  B.abrir(0); B.raioX(false); B.nivel(nivelMassa(t)); B.desenrolar(desenrolado(t));
  const cortou = t >= CORTE.torce + 0.12;
  const rabo = sv((t - CORTE.rabo) / 0.85), xFaca = lerp(xk, xn - 0.02, rabo);
  if (!cortou) { B.fitaLocal(0); fitaNoVao(xk); }
  else { B.fitaLocal(0.008, 1); fitaNoVao(xFaca, { ateBanjo: false, solta: naJunta(xn, 0.004 + 0.01 * (1 - rabo)) }); }
  facaNaParede(naJunta(xFaca, 0.0035), V(lerp(-0.45, 0.45, rabo), 0.65, 0.6).normalize());
  corpo(t, V(0, 0, -1), B.pegaMundo(), caboFaca(), { olhar: naJunta(xn - 0.1), passo: false });
  const k = u / 3;
  olhar(V(xn - lerp(0.17, 0.14, k), lerp(0.99, 1.01, k), lerp(0.37, 0.34, k)), V(xn + 0.04, 1.21, 0.02), 56, -0.45);
}
function cenaLimpa(u, t) {
  // troca de mão: espátula na direita correndo a junta, banjo pendurado na esquerda
  const xw = limpaX(t);
  escondeVao(); B.abrir(0); B.raioX(false); B.nivel(nivelMassa(t)); B.desenrolar(desenrolado(t)); B.fitaLocal(0.008, 1);
  facaNaParede(naJunta(xw, 0.0035), V(0.75, -0.25, 0.6).normalize());
  const carga = clamp((xw + 2.3) / 3.45);
  faca.userData.bolo.visible = false; void carga;
  const ombroL = V(xw - 0.34, 0.88, 0.5);
  banjoNaMao(ombroL, V(-0.2, -1, 0.1).normalize(), V(0, 0, 1));
  corpo(t, V(0, 0, -1), caboFaca(), B.pegaMundo(), { atras: 0.44, lado: -0.08, olhar: naJunta(xw + 0.06), abreR: 0.8 });
  const k = clamp((t - 37.2) / 4.3);
  olhar(V(xw - lerp(0.3, 0.26, k), 1.0, 0.22), V(xw + 0.08, 1.2, 0.0), 54, -0.35);
}
function cenaFecho(u, t) {
  // sala pronta; o gesseiro volta ao começo da junta (mesma pose do quadro 0) e a câmera mergulha na ponta do banjo
  const s = cenaParede(t, pGancho(0), SEG1, {});
  B.nivel(0.45); B.desenrolar(0.2);
  const k = suave(clamp(u / 3.25));
  const alvo = naJunta(lerp(s.faca, s.ponta, 0.82), 0.03);
  // curva cúbica: do alto da sala desce pela direita, passa por baixo do banjo (rente à parede) e chega ao enquadramento do quadro 0
  const fim = alvo.clone().add(V(0.0, -0.13, 0.27)), ini = V(0.85, 1.95, 3.2), c1 = V(0.2, 1.1, 1.5), c2 = V(-1.25, 0.82, 0.2);
  const j = 1 - k, pc = ini.clone().multiplyScalar(j * j * j).addScaledVector(c1, 3 * j * j * k).addScaledVector(c2, 3 * j * k * k).addScaledVector(fim, k * k * k);
  olhar(pc, V(-0.5, 1.2, 0).lerp(alvo, Math.pow(k, 0.7)), lerp(60, 52, k), -0.6 * k);
}

// ------------------------------------------------------------------------------------------------ quadro
export function atualizar(t) {
  const pl = plano(t), u = t - pl.t0;
  if (pl.id !== plano(t - 1 / 30).id) ultimo = null;
  faca.visible = false; faca.userData.bolo.visible = true; faca.userData.bolo.scale.set(1, 1, 0.6);
  B.regular(2); B.montarTudo(); B.massaVer(1); B.massaCorte(false); B.borda(false); ges.grupo.visible = true;
  // fecho: no último instante (sob o clarão) a parede volta ao estado do quadro 0, para o laço emendar
  if (pl.id === 'fecho' && u > 3.2) faixas(t, estadoJunta(0)); else faixas(t);
  const pa = poeira.geometry.attributes.position, b = poeira.userData.base;
  for (let i = 0; i < pa.count; i++) { pa.array[i * 3] = b[i * 3] + Math.sin(t * 0.3 + i) * 0.03; pa.array[i * 3 + 1] = b[i * 3 + 1] + Math.sin(t * 0.2 + i * 1.7) * 0.04; }
  pa.needsUpdate = true;
  switch (pl.id) {
    case 'gancho': cenaGancho(u, t); break;
    case 'revela': cenaRevela(u, t); break;
    case 'montagem': cenaMontagem(u, t); break;
    case 'sacode': cenaSacode(u, t); break;
    case 'inicio': cenaInicio(u, t); break;
    case 'puxa': cenaPuxa(u, t); break;
    case 'dentro': cenaDentro(u, t); break;
    case 'corte': cenaCorte(u, t); break;
    case 'limpa': cenaLimpa(u, t); break;
    case 'fecho': cenaFecho(u, t); break;
  }
  if (pl.id === 'gancho' || pl.id === 'revela' || pl.id === 'fecho') { B.nivel(nivelMassa(Math.min(t, 6))); B.desenrolar(desenrolado(Math.min(t, 6.4))); }
  if (Q.has('largo')) olhar(V(1.0, 1.8, 3.4), V(-0.6, 1.0, 0.8), 62);
  if (Q.has('cam')) { const c = Q.get('cam').split(',').map(Number); olhar(V(c[0], c[1], c[2]), V(c[3], c[4], c[5]), c[6] || 50); }
  if (Q.has('cab')) { const o = ges.olhosMundo(); olhar(o.clone().add(V(0.25, 0.05, 0.35)), o, 30); }
}
export function efeitos(t) {
  const pl = plano(t), u = t - pl.t0;
  const subs = { gancho: 5, revela: 6, montagem: 4, sacode: 7, inicio: 4, puxa: 5, dentro: 5, corte: 5, limpa: 5, fecho: 6 }[pl.id] || 4;
  let flash = 0;
  if (pl.id === 'fecho' && u > 3.0) flash = clamp((u - 3.0) / 0.35);
  if (Q.has('semflash')) flash = 0;
  return { subs, flash };
}
export async function construir() { await montar(); return { total: Q.has('teste') ? 5 : TOTAL }; }
