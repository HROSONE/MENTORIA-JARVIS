// Short "A bazuca do drywall" (sem narração, sem legenda). Protagonista: o gesseiro de macacão branco e boné azul.
// Gancho na fita brotando da cabeça da bazuca → revela a ferramenta inteira → enche pela bomba (raio X) → põe o rolo →
// junta 2 (empurra, sobe, corta) → canto com a roda vincadora → rolo de canto e espátula → sala pronta, mergulho em laço.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { criarMotor } from '../../core/motor.js';
import { clamp, lerp, inv, suave } from '../../core/util.js';
import { criarMao, segurar } from '../../biblioteca3d/objetos/mao_luva.js';
import { carregarMocap, aplicarMocap, vida } from '../../lucas_poder/js/mocap.js';
import { AZUL_LUVA } from '../../bateria_sal/js/cientista.js';
import { criarSala, criarBalde, criarFaixa, TETO, JUNTA1, JUNTA2, CANTO } from './sala.js';
import { criarBazuca, posarBazuca, eixoParaAltura, PONTA, ROLO } from './bazuca.js';
import { criarGesseiro } from './gesseiro.js';
import { PLANOS, TOTAL, plano, J1_INI, alturaJ1, bomba, J2_INI, J2_CORTE, J2_FIM, alturaJ2, gooser, corteK, alturaCanto } from './tempo.js';
export { PLANOS, TOTAL, plano };

export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 1.0, near: 0.004, far: 60, fov: 50 });
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const Q = new URLSearchParams(location.search);
const W = V(0, 0, 1);                                   // normal da parede do fundo
const NC = V(-1, 0, 1).normalize();                     // bissetriz do canto interno
const BALDE = V(0.3, 0, 1.3);

let sala, B, balde, ges, mocap, maoD, j1, j2, cA, cB, acab, rolete, espat, poeira;

// ------------------------------------------------------------------------------------------------ ferramentas de acabamento
function vestirMao(mao) {
  const luva = new THREE.MeshPhysicalMaterial({ color: AZUL_LUVA, roughness: 0.38, clearcoat: 0.3, clearcoatRoughness: 0.4, sheen: 0.4, sheenColor: new THREE.Color(0xb8d4ff) });
  const manga = new THREE.MeshStandardMaterial({ color: 0xf0f2f5, roughness: 0.9 });
  mao.grupo.traverse(o => { if (!o.isMesh) return; const ehManga = o.geometry.type === 'CylinderGeometry' && o.position.y < -0.1 || o.geometry.type === 'TorusGeometry'; o.material = ehManga ? manga : luva; o.castShadow = true; });
}
const MT = {
  aco: new THREE.MeshStandardMaterial({ color: 0xd9dee3, roughness: 0.18, metalness: 1 }),
  cabo: new THREE.MeshStandardMaterial({ color: 0x1f56b8, roughness: 0.45 }),
  preto: new THREE.MeshStandardMaterial({ color: 0x18191c, roughness: 0.6 }),
  latao: new THREE.MeshStandardMaterial({ color: 0xc89a3c, roughness: 0.3, metalness: 1 }),
  massa: new THREE.MeshStandardMaterial({ color: 0xe3e0d8, roughness: 0.75 }),
};
/** rolo de canto: dois cones de inox (perfil em V a 90°) num garfo com cabo azul; origem no vértice do V, cabo para −y */
function criarRolete() {
  const g = new THREE.Group();
  for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.032, 0.03, 32), MT.aco); c.rotation.z = s * Math.PI / 2; c.position.set(s * 0.015, -0.017, 0); g.add(c); }
  const eixo = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.075, 12), MT.aco); eixo.rotation.z = Math.PI / 2; eixo.position.y = -0.017; g.add(eixo);
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.06, 0.012), MT.aco); b.position.set(s * 0.036, -0.045, 0); g.add(b); }
  const ponte = new THREE.Mesh(new THREE.BoxGeometry(0.076, 0.008, 0.014), MT.aco); ponte.position.y = -0.075; g.add(ponte);
  const cabo = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 1.4, 24), MT.cabo); cabo.position.y = -0.08 - 0.7; g.add(cabo);
  const tp = new THREE.Mesh(new THREE.CylinderGeometry(0.017, 0.017, 0.2, 24), MT.preto); tp.position.y = -1.32; g.add(tp);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
/** espátula larga (25 cm): lâmina de inox com massa no fio, virola de latão e cabo; origem no meio do fio, cabo para −y */
function criarEspatula() {
  const g = new THREE.Group();
  const sh = new THREE.Shape(); sh.moveTo(-0.125, 0); sh.lineTo(0.125, 0); sh.lineTo(0.05, -0.11); sh.lineTo(-0.05, -0.11); sh.lineTo(-0.125, 0);
  const lam = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.0012, bevelEnabled: false }), MT.aco); g.add(lam);
  const massa = new THREE.Mesh(new THREE.BoxGeometry(0.235, 0.025, 0.008), MT.massa); massa.position.set(0, -0.016, 0.005); g.add(massa);
  const vir = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.02, 0.014), MT.latao); vir.position.set(0, -0.12, 0.0006); g.add(vir);
  const cabo = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.012, 0.13, 24), MT.cabo); cabo.scale.z = 0.6; cabo.position.y = -0.195; g.add(cabo);
  const tampa = new THREE.Mesh(new THREE.SphereGeometry(0.016, 16, 10), MT.preto); tampa.position.y = -0.262; g.add(tampa);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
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
  balde = criarBalde(); balde.grupo.position.copy(BALDE); balde.grupo.rotation.y = Math.PI; scene.add(balde.grupo);
  B = criarBazuca(); scene.add(B.grupo);
  j1 = criarFaixa(scene); j2 = criarFaixa(scene);
  cA = criarFaixa(scene, { larg: 0.026, largMassa: 0.042 }); cB = criarFaixa(scene, { n: V(-1, 0, 0), larg: 0.026, largMassa: 0.042 });
  acab = criarFaixa(scene, { fita: false, largMassa: 0.24 });
  ges = await criarGesseiro(); scene.add(ges.grupo);
  mocap = await carregarMocap('../biblioteca3d/mocap/cmu/02_06.json');
  maoD = criarMao('D'); vestirMao(maoD); scene.add(maoD.grupo);
  rolete = criarRolete(); scene.add(rolete); espat = criarEspatula(); scene.add(espat);
  poeira = criarPoeira(); scene.add(poeira);
}

// ------------------------------------------------------------------------------------------------ ajudantes
const loc = (x, y, z) => B.grupo.localToWorld(V(x, y, z));
function olhar(p, a, fov, roll = 0) { cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(a); if (roll) cam.rotateZ(roll); cam.fov = fov; cam.updateProjectionMatrix(); }
const pontoJ1 = h => V(JUNTA1, h, 0), pontoJ2 = h => V(JUNTA2, h, 0), pontoC = h => V(CANTO, h, 0);

/** faixas da parede de acordo com o tempo global (o que já foi feito até t) */
function faixas(t) {
  // junta 1
  const h1 = t < 7 ? alturaJ1(t) : 2.45;
  j1.set(pontoJ1(J1_INI), pontoJ1(h1));
  // junta 2
  if (t < 16.5) j2.set(pontoJ2(J2_INI), pontoJ2(J2_INI));
  else { const h2 = t < 28.5 ? alturaJ2(t) : J2_FIM; j2.set(pontoJ2(J2_INI - 0.04 * gooser(t)), pontoJ2(h2)); }
  // canto (de cima para baixo): uma metade em cada parede
  const hc = t < 28.5 ? 2.45 : t < 32.5 ? alturaCanto(t - 28.5) : 0.5;
  for (const [f, d] of [[cA, V(-0.013, 0, 0)], [cB, V(0, 0, 0.013)]]) f.set(pontoC(2.45).add(d), pontoC(hc).add(d));
  // espátula: faixa larga de massa por cima da junta 1, de cima para baixo
  const ue = t - 32.5;
  if (t < 35) acab.set(pontoJ1(1.95), pontoJ1(1.95));
  else if (t < 37.5) acab.set(pontoJ1(1.95), pontoJ1(alturaEsp(ue)));
  else acab.set(pontoJ1(2.45), pontoJ1(J1_INI));
}
const alturaEsp = ue => 1.92 - 0.45 * suave(clamp((ue - 2.55) / 1.9));
const alturaRolo = ua => 1.78 - 0.85 * suave(clamp(ua / 2.4));

/** fita dentro da ferramenta: do rolo até a roda (inteira) ou até um comprimento; `corte` some com o pedaço após a lâmina */
function fitaNaFerramenta(comp = Infinity) { B.tira.set(B.caminhoFita(0), comp); }

let passoFase = 0, ultimoZ = null;
/** gesseiro segurando a bazuca pelos punhos (mãos em y local 0,16 e 0,52), em pé, de frente para `frente`, um passo atrás do cabo */
function gesseiroNaBazuca(t, frente, opc = {}) {
  return corpoSegurando(t, frente, B.grupo.localToWorld(V(0, 0.16, 0)), B.grupo.localToWorld(V(0, 0.52, 0)), opc);
}
/** gesseiro em pé com a mão direita em `pR` e a esquerda em `pL` (mundo); `pL` null = braço esquerdo solto */
function corpoSegurando(t, frente, pR, pL, { atras = 0.3, lado = 0.1, recua = 0, olhar: alvoOlhar = null, passo = true, maoR = null, base: baseFixa = null, agacha = 0, desce = 0 } = {}) {
  ges.grupo.visible = true;
  const F = frente.clone().setY(0).normalize(), R = V(-F.z, 0, F.x);   // direita do gesseiro
  const base = baseFixa ? baseFixa.clone() : pR.clone().lerp(pL || pR, 0.35).setY(0).addScaledVector(F, -atras).addScaledVector(R, lado);
  const yaw = Math.atan2(F.x, F.z);
  aplicarMocap(ges, mocap, 0.12, { origem: [base.x, 0, base.z], yaw, tRef: 0.12 });
  vida(ges, t, { forca: 0.5, ofegante: 0.15 });
  if (passo) {                                                     // passinhos quando o corpo anda (fase pela distância)
    const z = base.x * F.x + base.z * F.z; if (ultimoZ !== null) passoFase += Math.abs(z - ultimoZ) / 0.32 * Math.PI; ultimoZ = z;
    const s = Math.sin(passoFase); ges.dobrar('thigh_l', -14 * s, 0, 0).dobrar('thigh_r', 14 * s, 0, 0).dobrar('calf_l', 18 * Math.max(0, s), 0, 0).dobrar('calf_r', 18 * Math.max(0, -s), 0, 0);
  }
  if (recua) ges.dobrar('spine_01', recua, 0, 0).dobrar('spine_02', recua * 0.7, 0, 0);
  if (agacha) { ges.grupo.position.y -= 0.18 * agacha; ges.dobrar('thigh_l', -45 * agacha, 0, 0).dobrar('thigh_r', -45 * agacha, 0, 0).dobrar('calf_l', 80 * agacha, 0, 0).dobrar('calf_r', 80 * agacha, 0, 0); }
  ges.grupo.updateMatrixWorld(true);
  const polo = V(0, -1, 0).addScaledVector(R, 0.7), poloL = V(0, -1, 0).addScaledVector(R, -0.7);
  ges.ik('upperarm_r', 'lowerarm_r', 'hand_r', (maoR || pR).clone().addScaledVector(R, 0.035).add(V(0, -0.03 - desce, 0)), polo);
  if (pL) ges.ik('upperarm_l', 'lowerarm_l', 'hand_l', pL.clone().addScaledVector(R, -0.035).add(V(0, -0.03, 0)), poloL);
  ges.dedos('r', maoR ? 0.45 : 0.85, { polegar: 0.6 }); ges.dedos('l', 0.85, { polegar: 0.6 });
  if (alvoOlhar) ges.olharPara(alvoOlhar, 0.85);
  ges.grupo.updateMatrixWorld(true);
}
/** bazuca na parede de normal `n` com a ponta em `p` */
function bazucaNaParede(p, n, lado, { afasta = 0 } = {}) {
  const dir = eixoParaAltura(p.y, n);
  posarBazuca(B, p.clone().addScaledVector(n, afasta), dir, lado);
}
function estadoBazuca({ vinc = 0, corte = 0, ctrl = 0, rolar = 0, pingo = true, raio = null } = {}) {
  B.vincadora(vinc); B.cortar(corte); B.controle(ctrl); B.rolar(rolar); B.pingo.visible = pingo;
  if (raio === null) B.raioX(false); else B.raioX(true, raio);
  B.rolo.position.x = 0;
}
function esconder() { maoD.grupo.visible = false; rolete.visible = false; espat.visible = false; ges.grupo.visible = true; }

// ------------------------------------------------------------------------------------------------ planos
function cenaJ1(t) {                                       // gancho e revela: junta 1 subindo
  const h = alturaJ1(t), p = pontoJ1(h);
  bazucaNaParede(p, W, V(1, 0, 0)); estadoBazuca({ rolar: h - 0.85 }); fitaNaFerramenta();
  gesseiroNaBazuca(t, V(0, 0, -1), { atras: 0.32, lado: 0.12, olhar: p });
  return p;
}
function cenaGancho(u, t) {
  const p = cenaJ1(t);
  const k = u / 3;
  olhar(p.clone().add(V(lerp(0.34, 0.3, k), lerp(0.13, 0.1, k), lerp(0.4, 0.36, k))), p.clone().add(V(0, -0.07, 0.06)), 46, 0.05);
}
function cenaRevela(u, t) {
  const p = cenaJ1(t), k = suave(clamp(u / 3.6));
  const ini = p.clone().add(V(0.3, 0.1, 0.36)), fim = V(1.05, 1.15, 3.05);
  const pc = ini.clone().lerp(fim, k), alvo = p.clone().add(V(0, -0.07, 0.06)).lerp(V(-0.1, 1.38, 0.3), k);
  pc.y += Math.sin(k * Math.PI) * 0.25;
  olhar(pc, alvo, lerp(46, 52, k), 0.05 * (1 - k));
}
function cenaEncher(u, t) {
  const { curso, nivel } = bomba(u);
  balde.bombear(curso);
  // bazuca deitada, válvula para baixo encaixada no bico do pescoço de ganso; o tubo vem na direção do gesseiro
  posarBazuca(B, V(0, 2, 0), V(0, 0, -1), V(1, 0, 0));
  balde.grupo.updateMatrixWorld(true);
  const bico = balde.grupo.localToWorld(balde.bico.clone()), valv = B.grupo.localToWorld(V(0, 1.27, -0.05));
  B.grupo.position.add(bico.sub(valv)); B.grupo.updateMatrixWorld(true);
  estadoBazuca({ pingo: false, raio: u > 1.6 ? nivel : null }); fitaNaFerramenta(0);
  // gesseiro: mão esquerda no tubo, mão direita na alavanca da bomba (curvado)
  const punho = balde.punho.getWorldPosition(V());
  gesseiroNaBazuca(t, V(0, 0, -1), { atras: 0.0, lado: 0.0, passo: false, recua: 26, olhar: punho.clone().lerp(bico, 0.5) });
  const F = V(0, 0, -1), R = V(1, 0, 0), base = V(BALDE.x + 0.3, 0, BALDE.z + 0.62);
  aplicarMocap(ges, mocap, 0.12, { origem: [base.x, 0, base.z], yaw: Math.PI, tRef: 0.12 }); vida(ges, t, { forca: 0.4, ofegante: 0.3 });
  ges.dobrar('spine_01', 22 + 3 * curso, 0, 0).dobrar('spine_02', 14, 0, 0).dobrar('thigh_l', -12, 0, 0).dobrar('thigh_r', -12, 0, 0).dobrar('calf_l', 22, 0, 0).dobrar('calf_r', 22, 0, 0);
  ges.grupo.updateMatrixWorld(true);
  ges.ik('upperarm_r', 'lowerarm_r', 'hand_r', punho.clone().add(V(0.02, 0.025, 0.03)), V(0.7, -1, 0.4));
  ges.ik('upperarm_l', 'lowerarm_l', 'hand_l', B.grupo.localToWorld(V(-0.03, 0.62, 0.02)), V(-0.7, -1, 0.3));
  ges.dedos('r', 0.85, { polegar: 0.6 }); ges.dedos('l', 0.85, { polegar: 0.6 }); ges.olharPara(bico, 0.7); ges.grupo.updateMatrixWorld(true);
  // câmera: plano médio de frente-esquerda → aproxima do tubo em raio X (o pistão recua conforme a massa entra)
  const k = suave(clamp((u - 1.2) / 3.2));
  const tubo = B.grupo.localToWorld(V(0, 0.75, 0));
  olhar(V(lerp(-0.85, -0.42, k), lerp(1.2, 0.86, k), lerp(2.55, 2.05, k)), V(lerp(0.15, tubo.x, k), lerp(0.75, tubo.y, k), lerp(1.65, tubo.z - 0.05, k)), lerp(52, 44, k));
  B.grupo.visible = true; void F; void R;
}
function cenaFita(u, t) {
  // bazuca na horizontal diante do peito; o rolo entra pelo eixo e a mão puxa a ponta da fita por cima da roda
  const ponta = V(0.12, 1.16, 1.02);
  posarBazuca(B, ponta, V(1, 0.08, 0), V(0, 0, 1));
  estadoBazuca({ pingo: false });
  const entra = suave(clamp((u - 0.2) / 1.3)), puxa = suave(clamp((u - 1.9) / 1.0));
  B.rolo.position.x = 0.11 * (1 - entra);
  if (u < 1.6) B.tira.set(B.caminhoFita(0), 0);
  else B.tira.set(B.caminhoFita(0.05 * puxa), 0.09 + 0.15 * clamp((u - 1.6) / 0.4) + 0.05 * puxa);
  const rolo = B.rolo.getWorldPosition(V()), fim = B.grupo.localToWorld(V(0, PONTA + 0.01, -0.05 * puxa));
  const mao = u < 1.6 ? rolo.clone().add(V(0, 0.01, 0.075)) : rolo.clone().add(V(0, 0.01, 0.075)).lerp(fim.add(V(0, 0.0, 0.05)), suave(clamp((u - 1.6) / 0.6)));
  corpoSegurando(t, V(0, 0, -1), mao, B.grupo.localToWorld(V(0, 0.95, 0)), { base: V(-0.22, 0, 1.47), passo: false, recua: 8, olhar: rolo, maoR: mao });
  const k = u / 3.5;
  olhar(ponta.clone().add(V(lerp(-0.02, -0.06, k), lerp(0.62, 0.56, k), lerp(-0.6, -0.55, k))), ponta.clone().add(V(-0.17, 0.2, 0.14)), 52, 0.03);
}
function cenaJ2(t, { afasta = 0 } = {}) {
  const h = alturaJ2(t), p = pontoJ2(h);
  bazucaNaParede(p, W, V(1, 0, 0), { afasta });
  const ug = t - 16.5;
  const ctrl = 0.06 * gooser(t) * (1 - clamp((ug - 1.0) / 0.4)) - 0.05 * Math.sin(Math.PI * clamp((ug - 9.45) / 0.9));
  estadoBazuca({ rolar: h - J2_INI, ctrl, corte: corteK(t), pingo: ug > 1.1 && afasta < 0.01 });
  // depois do corte, a fita da ferramenta termina na lâmina (o rabo fica colado na parede)
  fitaNaFerramenta(corteK(t) > 0.5 ? 0.16 : Infinity);
  gesseiroNaBazuca(t, V(0, 0, -1), { atras: 0.32, lado: 0.12, olhar: p });
  return p;
}
function cenaComeco(u, t) {
  const p = cenaJ2(t), k = suave(clamp((u - 1.0) / 2.4));
  const pc = V(lerp(-0.85, -0.55, k), lerp(0.32, 1.0, k), lerp(0.62, 1.4, k));
  olhar(pc, p.clone().add(V(0.02, lerp(0.03, 0.0, k), 0.05)).lerp(V(-1.05, 1.0, 0.45), 0.4 * k), lerp(46, 50, k));
}
function cenaDentro(u, t) {
  const p = cenaJ2(t), k = clamp(u / 5);
  const fica = Math.max(0, u - 3.4) * 0.12;                               // no fim a câmera fica e a cabeça vai embora para cima
  const c = p.clone().add(V(lerp(0.24, 0.2, k), -0.12 - fica, 0.17));
  olhar(c, p.clone().add(V(0.0, -0.04 - fica * 0.5, 0.03)), lerp(44, 48, k), 0.1);
}
function cenaCorte(u, t) {
  const sai = suave(clamp((u - 2.7) / 0.7));
  const p = cenaJ2(t, { afasta: 0.12 * sai });
  const k = suave(clamp(u / 3.5));
  const hp = Math.min(p.y, J2_FIM); olhar(V(lerp(-0.92, -0.88, k), hp - lerp(0.28, 0.32, k), lerp(0.36, 0.42, k)), V(-1.2, hp - 0.04, 0.02), 44, -0.05);
  void p;
}
function cenaCanto(u, t) {
  const h = alturaCanto(u), p = pontoC(h).add(V(-0.004, 0, 0.004));
  const dir = eixoParaAltura(h, NC); dir.y = Math.abs(dir.y) * 0.4 + 0.55; dir.normalize();       // ponta para o canto, tubo inclinado para cima
  posarBazuca(B, p, dir, V(1, 0, 1).normalize());
  estadoBazuca({ vinc: suave(clamp(u / 0.4)), rolar: 2.45 - h }); fitaNaFerramenta();
  gesseiroNaBazuca(t, NC.clone().negate(), { atras: 0.3, lado: 0.1, olhar: p });
  const k = suave(clamp(u / 4));
  olhar(p.clone().add(V(-0.42, lerp(-0.18, 0.05, k), 0.5)), p.clone().add(V(-0.02, 0.06, 0.02)), 47, 0.04);
}
function cenaAcabamento(u, t) {
  // a bazuca fica encostada fora de quadro; o gesseiro passa o rolo de canto (na vara) e depois a espátula na junta 1
  B.grupo.position.set(-2.0, 0, 2.8); B.grupo.rotation.set(0, 0, 0.15); B.grupo.updateMatrixWorld(true); B.pingo.visible = false; B.raioX(false);
  if (u < 2.5) {
    const h = alturaRolo(u), p = pontoC(h).add(V(-0.006, 0, 0.006));
    rolete.visible = true; espat.visible = false;
    const maos = pontoC(1.15).addScaledVector(NC, 0.62), eixoCabo = maos.clone().sub(p).normalize(), d = maos.distanceTo(p);
    rolete.quaternion.setFromUnitVectors(V(0, -1, 0), eixoCabo); rolete.position.copy(p); rolete.updateMatrixWorld(true);
    const aoLongo = x => p.clone().addScaledVector(eixoCabo, x);
    corpoSegurando(t, NC.clone().negate(), aoLongo(d + 0.05), aoLongo(d - 0.38), { atras: 0.3, lado: 0.12, passo: false, olhar: p });
    const k = u / 2.5;
    olhar(p.clone().add(V(lerp(-0.62, -0.58, k), lerp(-0.08, -0.14, k), 0.22)), p.clone().add(V(-0.05, -0.12, 0.05)), 46, 0.03);
  } else {
    // espátula larga puxando a massa sobre a junta 1, de cima para baixo
    const h = alturaEsp(u), p = pontoJ1(h);
    rolete.visible = false; espat.visible = true;
    espat.quaternion.setFromEuler(new THREE.Euler(-0.55, 0, 0)); espat.position.copy(p).add(V(0, 0, 0.004)); espat.updateMatrixWorld(true);
    const cabo = espat.localToWorld(V(0, -0.2, 0));
    const ag = clamp((1.25 - h) / 0.5);
    corpoSegurando(t, V(0, 0, -1), cabo, null, { base: V(0.05, 0, 0.4), passo: false, recua: 10 + 30 * ag, agacha: 0.85 * ag, olhar: p, desce: 0.05 });
    ges.dedos('r', 0.4, { polegar: 0.6 }); ges.grupo.updateMatrixWorld(true);
    const k = clamp((u - 2.5) / 2.5);
    olhar(V(-0.42, h + lerp(0.1, 0.06, k), 0.6), V(0.02, h - 0.1, 0), 46, 0.04);
  }
}
function cenaFecho(u, t) {
  // sala pronta: o gesseiro já encosta a bazuca na junta 1 de novo (mesma pose do quadro 0) e a câmera mergulha na cabeça
  const p = pontoJ1(0.85);
  bazucaNaParede(p, W, V(1, 0, 0)); estadoBazuca({}); fitaNaFerramenta();
  gesseiroNaBazuca(t, V(0, 0, -1), { atras: 0.32, lado: 0.12, olhar: p, passo: false });
  const k = suave(clamp(u / 3.3));
  const ini = V(-1.9, 2.15, 3.3), fim = p.clone().add(V(0.34, 0.13, 0.4));
  const ctl = V(0.95, 1.9, 1.5), pc = ini.clone().multiplyScalar((1 - k) * (1 - k)).addScaledVector(ctl, 2 * k * (1 - k)).addScaledVector(fim, k * k);   // curva por cima e pela direita: não cruza o tubo
  olhar(pc, V(-0.2, 1.2, 0).lerp(p.clone().add(V(0, -0.07, 0.06)), Math.pow(k, 0.7)), lerp(60, 46, k), 0.05 * k);
}

// ------------------------------------------------------------------------------------------------ quadro
export function atualizar(t) {
  const pl = plano(t), u = t - pl.t0;
  if (pl.id !== plano(t - 1 / 30).id) { ultimoZ = null; }
  esconder(); faixas(t);
  // poeira flutuando devagar
  const pa = poeira.geometry.attributes.position, b = poeira.userData.base;
  for (let i = 0; i < pa.count; i++) { pa.array[i * 3] = b[i * 3] + Math.sin(t * 0.3 + i) * 0.03; pa.array[i * 3 + 1] = b[i * 3 + 1] + Math.sin(t * 0.2 + i * 1.7) * 0.04; }
  pa.needsUpdate = true;
  switch (pl.id) {
    case 'gancho': cenaGancho(u, t); break;
    case 'revela': cenaRevela(u, t); break;
    case 'encher': cenaEncher(u, t); break;
    case 'fita': cenaFita(u, t); break;
    case 'comeco': cenaComeco(u, t); break;
    case 'dentro': cenaDentro(u, t); break;
    case 'corte': cenaCorte(u, t); break;
    case 'canto': cenaCanto(u, t); break;
    case 'acabamento': cenaAcabamento(u, t); break;
    case 'fecho': cenaFecho(u, t); break;
  }
  if (Q.has('largo')) olhar(V(1.6, 1.7, 3.6), V(-0.3, 1.0, 0.6), 60);
  if (Q.has('cab')) { const o = ges.olhosMundo(); olhar(o.clone().add(V(0.25, 0.05, 0.35)), o, 30); }
}
export function efeitos(t) {
  const pl = plano(t), u = t - pl.t0;
  let subs = { gancho: 5, revela: 6, encher: 4, fita: 4, comeco: 4, dentro: 5, corte: 4, canto: 5, acabamento: 4, fecho: 6 }[pl.id] || 4;
  let flash = 0;
  if (pl.id === 'fecho' && u > 3.1) flash = clamp((u - 3.1) / 0.35);
  if (Q.has('semflash')) flash = 0;
  return { subs, flash };
}
export async function construir() { await montar(); return { total: Q.has('teste') ? 5 : TOTAL }; }
void TETO; void J2_CORTE; void ROLO; void inv; void segurar;
