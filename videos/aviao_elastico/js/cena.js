// Short "Avião de cordão torcido" (sem narração, sem legenda; só a marca na asa e no chão).
// Estúdio azul-claro neutro com grade (pedido do dono). Um aviãozinho de balsa e espuma; o cordão amarelo já vem torcido (supermola).
// Mão ergue o cordão (ele quica como mola), encaixa no gancho da hélice e no da cauda; três voos com cordões cada vez mais torcidos
// (o voo é uma simulação pré-calculada, função só do tempo). O último quadro é igual ao primeiro (loop). Sem tremor de câmera.
import * as THREE from 'three';
import { criarMotor } from '../../core/motor.js';
import { clamp, lerp, inv, suave } from '../../core/util.js';
import { criarEstudio, textoNoChao } from '../../biblioteca3d/cenarios/estudio_azul/estudio.js';
import { criarAviao, criarCordao, GANCHO_FRENTE, GANCHO_CAUDA } from '../../biblioteca3d/brinquedos/aviao_elastico/aviao.js';
import { estadoEm } from '../../biblioteca3d/brinquedos/aviao_elastico/voo.js';
import { criarMao, segurar, PINCA_FINA, PINCA_FIRME, PINCA_ABERTA } from '../../biblioteca3d/objetos/mao_luva.js';

export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 1.0, near: 0.01, far: 120, fov: 30 });
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

import { PRE, PLANOS, TOTAL, plano, S_GANCHO, CORDOES, VOOS } from './voos.js';
export { PLANOS, TOTAL, plano, CORDOES, VOOS };

// trajetória estendida (inclui a mão que acelera antes da soltura) e suavizada (para as câmeras seguirem sem tremer)
const TRAJ = VOOS.map((v, k) => {
  const c = CORDOES[k], dt = v.dt, pre = [];
  const a = c.v0 / 0.3, x0 = -0.5 * c.v0 * 0.3;
  for (let s = -PRE; s < 0; s += dt) { const u = s + 0.3; pre.push({ x: u > 0 ? x0 + 0.5 * a * u * u : x0, y: c.y0, z: 0 }); }
  const arr = pre.concat(v.amostras.map(m => ({ x: m.x, y: m.y, z: m.z })));
  const suav = tau => { const f = arr.map(p => ({ ...p })), al = dt / (tau + dt);
    for (let i = 1; i < f.length; i++) for (const e of 'xyz') f[i][e] = f[i - 1][e] + al * (arr[i][e] - f[i - 1][e]);
    const g = f.map(p => ({ ...p })); for (let i = f.length - 2; i >= 0; i--) for (const e of 'xyz') g[i][e] = g[i + 1][e] + al * (f[i][e] - g[i + 1][e]); return g; };
  return { dt, n0: pre.length, bruto: arr, lento: suav(0.30), medio: suav(0.10) };
});
const noTraj = (k, tipo, s) => { const T = TRAJ[k], a = T[tipo], f = clamp((s + PRE) / T.dt, 0, a.length - 1.001), i = Math.floor(f), u = f - i; return V(lerp(a[i].x, a[i + 1].x, u), lerp(a[i].y, a[i + 1].y, u), lerp(a[i].z, a[i + 1].z, u)); };
export const distanciaFinal = k => VOOS[k].distancia;

// ------------------------------------------------------------------------------------------------ montagem
let est, aviao, cordao, maoD, maoE;
function montar() {
  est = criarEstudio({ scene, renderer, centroX: 20, comprimento: 150, paredeZ: -8 });
  est.faixas(30, 5, -1.55);
  const fim = Math.round(VOOS[2].distancia);                       // carimbo da marca no fim da pista, lido de trás de quem voa
  scene.add(textoNoChao('HRYZ ANIMATION', { x: fim + 3.6, z: 0, alt: 0.55, larg: 4.4, eixo: 'z' }));
  aviao = criarAviao(); scene.add(aviao.grupo);
  cordao = criarCordao(); scene.add(cordao.grupo);
  maoD = criarMao('D'); maoE = criarMao('E'); scene.add(maoD.grupo, maoE.grupo);
  [maoD, maoE].forEach(m => m.grupo.traverse(o => { if (o.isMesh) o.castShadow = true; }));
}

// ------------------------------------------------------------------------------------------------ peças
const _q = new THREE.Quaternion();
function poseAviaoVoo(k, s) {                                       // s em segundos desde a soltura; s<0 = na mão
  const c = CORDOES[k], v = VOOS[k];
  if (s >= 0) {
    const e = estadoEm(v, s), roll = (0.05 + 0.06 * Math.sin(s * 5.1)) * (e.chao ? 0 : 1);
    aviao.grupo.position.set(e.x, e.y, e.z); aviao.grupo.rotation.set(roll, -e.psi, e.th, 'YZX');
    aviao.helicePose(e.ang, e.rps); return e;
  }
  const p = noTraj(k, 'bruto', s);
  aviao.grupo.position.copy(p); aviao.grupo.rotation.set(0, 0, v.alfaTrim + 0.03, 'YZX'); aviao.helicePose(0.4, 0);
  return { n: c.voltas, rps: 0, ang: 0.4, chao: false };
}
function cordaoNoAviao(k, e) {                                       // cordão esticado entre o gancho da hélice e o da cauda
  const c = CORDOES[k]; aviao.grupo.updateMatrixWorld(true);
  const A = GANCHO_FRENTE.clone().applyMatrix4(aviao.grupo.matrixWorld), B = GANCHO_CAUDA.clone().applyMatrix4(aviao.grupo.matrixWorld);
  const frac = clamp(e.n / c.voltas), pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push(A.clone().lerp(B, u).add(V(0, -0.003 * 4 * u * (1 - u), 0))); }
  cordao.atualizar(pts, { rh: c.rh * (0.55 + 0.45 * frac), passo: c.passo, fase: e.ang * 0.04, nos: [{ s: 0.3, amp: c.nos * frac }, { s: 0.62, amp: c.nos * 0.8 * frac }, { s: 0.85, amp: c.nos * 0.6 * frac }] });
}
function sol(centro, meia) { est.ajustarSol(centro, meia); }

// ------------------------------------------------------------------------------------------------ câmeras
const posReal = (k, s) => s < 0 ? noTraj(k, 'bruto', s) : (e => V(e.x, e.y, e.z))(estadoEm(VOOS[k], s));
function camLado(k, s) {                                             // câmera lateral que acompanha o voo (de cima, olhando um pouco para baixo: aparece o chão e a sombra)
  const p = noTraj(k, 'medio', s), P = posReal(k, s), D = [lerp(1.1, 1.3, suave(inv(0.0, 1.2, s))), lerp(1.2, 1.45, suave(inv(0.0, 1.6, s))), lerp(1.2, 1.5, suave(inv(0.0, 1.8, s)))][k];
  cam.fov = lerp(27, 30, suave(inv(0, 1.5, s))); cam.updateProjectionMatrix();
  cam.position.set(p.x, Math.max(0.65, p.y + 0.5), p.z + D);
  cam.lookAt(P.x + 0.02 * D, P.y - 0.14, P.z);
  return P;
}
function camSegue(s) {                                               // câmera baixa atrás e ao lado do avião do voo 3 (gancho e fecho)
  const p = noTraj(2, 'lento', s), P = posReal(2, clamp(s, 0, 99));
  const e = estadoEm(VOOS[2], clamp(s, 0, 99)), f = V(Math.cos(e.psi), 0, Math.sin(e.psi));
  cam.fov = 30; cam.updateProjectionMatrix();
  cam.position.set(p.x - 1.05 * f.x - 0.42 * f.z, Math.max(0.3, p.y * 0.8 + 0.30), p.z - 1.05 * f.z + 0.42 * f.x);
  cam.lookAt(P.x + 0.02 * f.x, P.y - 0.02, P.z + 0.02 * f.z);
}

// ------------------------------------------------------------------------------------------------ cenas
function esconderTudo() { maoD.grupo.visible = maoE.grupo.visible = false; est.macro(false); }

// mão que larga o avião no lançamento (mão direita por baixo, polegar do lado da câmera)
function maoLanca(k, s) {
  const v = VOOS[k];
  if (s > 0.55) return;
  const base = s < 0 ? noTraj(k, 'bruto', s) : estadoPos(k, s);
  const abre = suave(inv(0, 0.14, s)), solta = suave(inv(0.05, 0.55, s));
  const pt = base.clone().add(V(-0.045 + solta * 0.10, -0.012 - solta * 0.07, 0));
  segurar(maoD, pt, V(0, 0, 1), V(0.2, 1, 0), lerpPose(PINCA_FIRME, PINCA_ABERTA, abre), PINCA_ABERTA);
}
const estadoPos = (k, s) => { const e = estadoEm(VOOS[k], s); return V(e.x, e.y, e.z); };
function lerpPose(a, b, t) {
  const L = (x, y) => x + (y - x) * t;
  return { d: a.d.map((v, i) => L(v, b.d[i])), d2: a.d2.map((q, i) => q && b.d2[i] ? q.map((v, j) => L(v, b.d2[i][j])) : null), p: { abre: L(a.p.abre, b.p.abre), gira: L(a.p.gira, b.p.gira), dobra: L(a.p.dobra, b.p.dobra) } };
}

function cenaVoo(k, s) {
  esconderTudo();
  const e = poseAviaoVoo(k, s); cordaoNoAviao(k, e);
  const p = camLado(k, s); maoLanca(k, s);
  sol(p, 1.5);
}
function cenaGancho(s) {
  esconderTudo();
  const e = poseAviaoVoo(2, s); cordaoNoAviao(2, e); camSegue(s); sol(noTraj(2, 'medio', s), 1.5);
}

// ------------------------------------------------------------------------------------------------ cordão na mão (plano de perto)
const MARCOS = { cordaoPend: 0.34 };
function espinhaPendurada(A, comp, bal, ang) {                       // cordão pendurado pela ponta A, balançando
  const pts = [];
  for (let i = 0; i <= 14; i++) { const u = i / 14; pts.push(V(A.x + bal.x * Math.pow(u, 1.25) * Math.sin(ang - 3.2 * u), A.y - comp * u, A.z + bal.z * Math.pow(u, 1.25) * Math.sin(ang - 3.2 * u + 1.3))); }
  return pts;
}
function cenaCordao(u) {                                             // u: 0..4.4 s
  esconderTudo(); est.macro(true);
  aviao.grupo.visible = false;
  const sobe = suave(inv(0, 1.0, u)), A = V(0.02 + 0.0 * u, lerp(0.92, 1.30, sobe), 0.02);
  const dec = Math.exp(-Math.max(0, u - 0.9) * 0.55), mola = 0.034 * Math.exp(-Math.max(0, u - 0.9) * 1.1) * Math.sin(Math.max(0, u - 0.9) * 15);
  const comp = MARCOS.cordaoPend + mola + 0.02 * (1 - sobe);
  const bal = V(0.07 * dec, 0, 0.03 * dec);
  const pts = espinhaPendurada(A, comp, bal, u * 5.2);
  cordao.atualizar(pts, { rh: 0.0125 * (1 - 0.1 * Math.max(0, mola * 20)), passo: 0.0145, fase: u * 1.4, nos: [{ s: 0.22, amp: 0.7 }, { s: 0.52, amp: 0.9 }, { s: 0.8, amp: 0.6 }] });
  const pinc = A.clone().add(V(0, -0.012, 0));
  segurar(maoD, pinc, V(0, 0, 1), V(1, 0, 0), PINCA_FINA); aviaoVisivel(false);
  // câmera: começa aberta na mão e entra devagar nas voltas
  const dist = lerp(1.15, 0.8, suave(inv(0.6, 4.4, u))); cam.fov = 30; cam.updateProjectionMatrix();
  cam.position.set(0.0 + 0.05 * Math.sin(u * 0.4), lerp(1.17, 1.06, suave(inv(0, 4.4, u))), dist); cam.lookAt(0.0, lerp(1.13, 1.08, suave(inv(0, 4.4, u))), 0);
  sol(V(0, 1.1, 0), 0.5);
}
// ------------------------------------------------------------------------------------------------ encaixe do cordão (avião na vertical, de nariz para cima)
const C3 = V(0, 1.12, 0), LH = 0.34;                                  // centro do avião na mão esquerda; comprimento do cordão pendurado
const _Qbase = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)));
const _Qr = new THREE.Quaternion(), _X = V(1, 0, 0);
function aviaoVertical(rolo, pos = C3) {                              // rolo 0: face de cima (HRYZ) para a câmera; π: barriga para a câmera
  aviao.grupo.position.copy(pos); aviao.grupo.quaternion.copy(_Qbase).multiply(_Qr.setFromAxisAngle(_X, rolo)); aviao.helicePose(1.0, 0); aviao.grupo.updateMatrixWorld(true);
}
const mundo = (v) => v.clone().applyMatrix4(aviao.grupo.matrixWorld);
function maoPlano(rolo) {                                             // mão esquerda segura o palito de baixo para cima
  const pt = mundo(V(-0.085, 0, 0)), eixo = V(0, 1, 0).applyQuaternion(aviao.grupo.quaternion).transformDirection(new THREE.Matrix4());
  segurar(maoE, pt, V(0, 0, -1).applyAxisAngle(V(0, 1, 0), 0), V(1, 0, 0), PINCA_FIRME);
}
function cenaEncaixe(u) {                                             // u: 0..5 s
  esconderTudo(); est.macro(true); aviaoVisivel(true);
  const rolo = lerp(2.4, 0.35, suave(inv(3.9, 4.8, u)));
  aviaoVertical(rolo); maoPlano(rolo);
  const A = mundo(GANCHO_FRENTE), Bh = mundo(GANCHO_CAUDA);
  const pend = (P, t0, amp) => { const tt = Math.max(0, u - t0), dec = Math.exp(-tt * 1.3); return { b: V(0.05 * dec * Math.sin(tt * 7.0 + 0.5) * amp, 0, 0.025 * dec * Math.cos(tt * 6.0) * amp) }; };
  let pts, mao = null, poseM = PINCA_FINA, rhV = 0.0125, nos = [{ s: 0.25, amp: 0.7 }, { s: 0.55, amp: 0.9 }, { s: 0.82, amp: 0.6 }], fase = u * 1.2;
  const sw = pend(null, 1.55, 1);
  // 1) mão traz a argola da frente até o gancho da hélice, o cordão balança pendurado
  if (u < 1.55) {
    const k = suave(inv(0.15, 1.4, u)), h = A.clone().add(V(0.0, 0.015, 0.012));
    const P = V(lerp(-0.30, h.x, k), lerp(0.74, h.y, k), lerp(0.05, h.z, k)).add(V(0, 0.035 * Math.sin(u * 4), 0));
    const dec = Math.exp(-u * 0.5); pts = espinhaPendurada(P, LH, V(0.05 * dec, 0, 0.03 * dec), u * 6);
    mao = P.clone().add(V(0, -0.006, 0)); poseM = PINCA_FINA;
  } else {
    // 2) argola presa no gancho; a mão desce pelo cordão até a outra ponta, puxa e encaixa na cauda
    const t2 = u - 1.55, dec = Math.exp(-t2 * 1.4);
    const Bfree = A.clone().add(V(0.05 * dec * Math.sin(t2 * 7), -LH, 0.03 * dec * Math.cos(t2 * 6)));
    const out = Bh.clone().add(V(-0.10, -0.085, 0.05));
    let B = Bfree;
    if (u >= 2.45 && u < 2.95) B = Bfree.clone().lerp(out, suave(inv(2.45, 2.95, u)));
    else if (u >= 2.95 && u < 3.5) B = out.clone().lerp(Bh, suave(inv(2.95, 3.5, u)));
    else if (u >= 3.5) B = Bh.clone();
    const d = A.distanceTo(B), folga = Math.max(0, LH - d), hooked = suave(inv(3.45, 3.75, u));
    pts = []; const lado = V(0.5, 0, 1).normalize();
    for (let i = 0; i <= 14; i++) { const w = i / 14, sag = Math.sqrt(folga * (LH + d) * 0.5) * 0.55 * (1 - hooked) * 4 * w * (1 - w); pts.push(A.clone().lerp(B, w).addScaledVector(lado, sag)); }
    rhV = lerp(0.0125, CORDOES[0].rh * 1.6, clamp(1 - folga / 0.075 * (1 - hooked) + 0.0));
    rhV = lerp(CORDOES[0].rh * 1.6, 0.0125, clamp(folga / 0.075)) * (1 - 0.0);
    if (u < 2.45) mao = V().lerpVectors(A.clone().add(V(0.0, 0.02, 0.012)), B, suave(inv(1.7, 2.45, u))).add(V(0, 0.0, 0.012));
    else if (u < 3.85) mao = B.clone().add(V(0, 0.0, 0.012));
    else mao = B.clone().add(V(-0.05 - 0.4 * suave(inv(3.85, 4.5, u)), -0.18 * suave(inv(3.85, 4.5, u)), 0.04));
    poseM = u > 3.55 ? lerpPose(PINCA_FINA, PINCA_ABERTA, suave(inv(3.55, 3.85, u))) : PINCA_FINA;
    if (u > 4.6) mao = null;
  }
  cordao.atualizar(pts, { rh: rhV, passo: 0.0145, fase, nos });
  if (mao) segurar(maoD, mao, V(0, 0, 1), V(1, 0, 0), poseM, PINCA_FINA); else maoD.grupo.visible = false;
  const d = lerp(1.25, 1.02, suave(inv(0, 5, u)));
  cam.fov = 28; cam.updateProjectionMatrix(); cam.position.set(lerp(-0.04, 0.05, suave(inv(0, 5, u))), 1.06, d); cam.lookAt(0, lerp(1.04, 1.07, suave(inv(0, 5, u))), 0);
  sol(V(0, 1.05, 0), 0.55);
}
function cenaInsercao(k, u, dur) {                                    // 1 s: cordão mais torcido, de perto
  esconderTudo(); est.macro(true); aviaoVisivel(true);
  const c = CORDOES[k]; aviaoVertical(1.9); maoPlano(1.9);
  const A = mundo(GANCHO_FRENTE), B = mundo(GANCHO_CAUDA), pts = []; for (let i = 0; i <= 12; i++) pts.push(A.clone().lerp(B, i / 12));
  cordao.atualizar(pts, { rh: c.rh * 1.8, passo: c.passo * 1.15, fase: u * 2.0 + k, nos: [{ s: 0.25, amp: c.nos * 1.2 }, { s: 0.55, amp: c.nos * 1.4 }, { s: 0.8, amp: c.nos }], raioMult: 1 });
  cam.fov = 26; cam.updateProjectionMatrix(); cam.position.set(lerp(-0.07, 0.06, u / dur), 1.0, lerp(0.62, 0.5, u / dur)); cam.lookAt(0, 1.0, 0);
  sol(V(0, 1.0, 0), 0.5);
}

function aviaoVisivel(b) { aviao.grupo.visible = b; }

export function atualizar(t) {
  const pl = plano(t);
  aviaoVisivel(true); cordao.grupo.visible = true;
  switch (pl.id) {
    case 'gancho': cenaGancho(S_GANCHO + t); break;
    case 'cordao': cenaCordao(t - pl.t0); break;
    case 'encaixe': cenaEncaixe(t - pl.t0); break;
    case 'ins2': cenaInsercao(1, t - pl.t0, 1.0); break;
    case 'ins3': cenaInsercao(2, t - pl.t0, 1.0); break;
    case 'voo1': cenaVoo(0, -PRE + (t - pl.t0)); break;
    case 'voo2': cenaVoo(1, -PRE + (t - pl.t0)); break;
    case 'voo3': cenaVoo(2, -PRE + (t - pl.t0)); break;
    case 'perto': cenaGancho(S_GANCHO - 2.6 + (t - pl.t0)); break;
    default: cenaVoo(0, 0);
  }
}
export function efeitos(t) { const pl = plano(t); return { flash: 0, subs: ['voo1', 'voo2', 'voo3', 'gancho', 'perto'].includes(pl.id) ? 5 : 2 }; }
export async function construir() { montar(); return { total: TOTAL }; }
export const pecas = () => ({ aviao, cordao, maoD, maoE, est });   // para testes de pose
