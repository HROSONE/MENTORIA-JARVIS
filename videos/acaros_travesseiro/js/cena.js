// Short "Tem bicho vivo dentro do teu travesseiro?": planos, câmera e luz. O dono narra por cima (sem legenda, sem música).
// Mundos: micro (mm: fronha, ácaros, pele, fezes, cabelo, aranha, mucosa), quarto, estúdio, lavanderia e varal (metros).
// Os tempos seguem a fala do dono no ritmo do canal (~2,8 palavras/s); a folha de tempos fica no roteiro.md.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { scene, cam, renderer, lente, passAO } from './motor.js';
import { clamp, lerp, inv, suave, mulberry32 } from './util.js';
import { criarBichos, ESPECIE_ACARO, ESPECIE_ARANHA } from './acaro.js';
import { criarTecido, criarFiapos, criarEscamas, criarBolinhas, criarCabelo, criarMucosa, chao, chaoMedio } from './micro.js';
import { construirQuarto, criarTravesseiro } from './quarto.js';
import { construirEstudio } from './estudio.js';
import { construirLavanderia, construirVaral, criarZiper } from './dicas.js';

export const PLANOS = [
  { id: 'gancho', t0: 0, t1: 5.0 },        // "Tem bicho vivo dentro do teu travesseiro? Sim. E não é um ou dois."
  { id: 'heroi', t0: 5.0, t1: 10.2 },      // "Ácaros da poeira doméstica, bichinhos microscópicos de 0,3 mm, invisíveis a olho nu,"
  { id: 'aranha', t0: 10.2, t1: 12.0 },    // "parentes das aranhas."
  { id: 'noite', t0: 12.0, t1: 17.5 },     // "Eles vivem no travesseiro e no colchão porque é lá que tem comida:"
  { id: 'pele', t0: 17.5, t1: 22.5 },      // "a pele morta que tu solta dormindo, cerca de 1,5 g por dia por pessoa."
  { id: 'higro', t0: 22.5, t1: 31.5 },     // "Quente e úmido, entre 20 e 26°C com umidade de 70 a 80%, é o paraíso deles, ou seja, o clima do Brasil."
  { id: 'grama', t0: 31.5, t1: 33.8 },     // "Travesseiro: 1.000 a 5.000 ácaros
  { id: 'enxame', t0: 33.8, t1: 35.5 },    //  por grama de poeira."
  { id: 'colchao', t0: 35.5, t1: 38.8 },   // "Colchão: pode passar de 10 milhões no total."
  { id: 'velho', t0: 38.8, t1: 41.4 },     // "Um travesseiro com 6 anos de uso
  { id: 'corte', t0: 41.4, t1: 45.5 },     //  pode ter até 10% do peso formado por ácaros mortos e detritos deles."
  { id: 'coco', t0: 45.5, t1: 51.0 },      // "O perigo não é o bicho, é o cocô dele. O ácaro não morde nem pica."
  { id: 'fezes', t0: 51.0, t1: 55.0 },     // "O problema são as fezes: cada um produz umas 20 por dia.
  { id: 'poeira', t0: 55.0, t1: 57.0 },    //  São elas que causam alergia."
  { id: 'nariz', t0: 57.0, t1: 65.0 },     // "Os ácaros respondem por 70 a 80% dos casos de rinite alérgica no Brasil, e são um dos maiores gatilhos de asma."
  { id: 'espirro', t0: 65.0, t1: 69.5 },   // "Espirro, nariz entupido, olho coçando de manhã: pode ser o travesseiro."
  { id: 'lavar', t0: 69.5, t1: 75.5 },     // "Lavar fronha e lençol toda semana, de preferência em água a 60°C, que mata os ácaros."
  { id: 'capa', t0: 75.5, t1: 79.0 },      // "Usar capa antiácaro no travesseiro e no colchão."
  { id: 'sol', t0: 79.0, t1: 82.5 },       // "Deixar o travesseiro no sol, que o sol mata ácaro."
  { id: 'trocar', t0: 82.5, t1: 85.0 },    // "Trocar o travesseiro a cada 2 anos."
  { id: 'umidade', t0: 85.0, t1: 89.0 },   // "Manter a umidade do quarto abaixo de 50% quando der."
  { id: 'fim', t0: 89.0, t1: 91.0 },       // (volta ao quadro 0)
];
export function plano(t) { return PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1]; }

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
/** trajeto em arco: começa em (x0, z0) com rumo r0 e curva k (rad/mm) */
export function arco(x0, z0, r0, k = 0) {
  return s => {
    const r = r0 + k * s;
    if (Math.abs(k) < 1e-6) return { x: x0 + Math.sin(r0) * s, z: z0 + Math.cos(r0) * s, rumo: r0 };
    return { x: x0 + (Math.cos(r0) - Math.cos(r)) / k, z: z0 + (Math.sin(r) - Math.sin(r0)) / k, rumo: r };
  };
}
const parado = (x, z, rumo) => () => ({ x, z, rumo });
function camera(p, a, fov = 35, near = 0.02, far = 60) {
  cam.position.copy(p); cam.lookAt(a); if (cam.fov !== fov || cam.near !== near || cam.far !== far) { cam.fov = fov; cam.near = near; cam.far = far; cam.updateProjectionMatrix(); }
}
const lp = (a, b, k) => a.clone().lerp(b, k);

const W = {};   // mundos
const FOG_MICRO = new THREE.Fog(0x16202b, 2.2, 7);
const FOG_ARANHA = new THREE.Fog(0x16202b, 50, 170);
const FOG_ENXAME = new THREE.Fog(0x2a2622, 2.5, 8);
const FOG_NARIZ = new THREE.Fog(0x2a0f12, 2.5, 9);
const FOG_VARAL = new THREE.Fog(0xcfe0f2, 12, 50);
let S = {};
let ENV = null;

export async function construir() {
  renderer.localClippingEnabled = true;
  const pm = new THREE.PMREMGenerator(renderer); ENV = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose();
  // ---------------- mundo micro (mm)
  const M = W.micro = new THREE.Group(); scene.add(M);
  const fronha = new THREE.Group(); M.add(fronha);
  const tec = criarTecido(); M.add(tec.grupo);
  fronha.add(criarFiapos(120));
  const cabelo = criarCabelo([[-3, 0.1, -0.15], [-1, 0.085, -0.35], [0.4, 0.09, -0.62], [3, 0.11, -0.9]]); fronha.add(cabelo);
  const ac = criarBichos(ESPECIE_ACARO, 60, { semente: 7 }); fronha.add(ac.grupo);
  const esc = criarEscamas(60); fronha.add(esc.grupo);
  const bol = criarBolinhas(400); fronha.add(bol.malha);
  const ar = criarBichos(ESPECIE_ARANHA, 1, { semente: 3 }); M.add(ar.grupo);
  ar.bichos[0].escala = 22; ar.bichos[0].chao = () => -0.025;
  const mucosa = criarMucosa(); mucosa.grupo.position.set(300, 0, 0); M.add(mucosa.grupo);
  const bolN = criarBolinhas(120, 31); M.add(bolN.malha);
  // luz do micro: chave quente de trás-esquerda (recorte), preenchimento frio, céu fraco
  const chave = new THREE.DirectionalLight(0xffe0bc, 3.2); chave.castShadow = true;
  chave.shadow.mapSize.set(2048, 2048); chave.shadow.bias = -0.0004; chave.shadow.normalBias = 0.004;
  const pre = new THREE.DirectionalLight(0xb8d4ff, 0.9);
  const hemi = new THREE.HemisphereLight(0xcfe2ff, 0x3a3026, 0.55);
  M.add(chave, chave.target, pre, pre.target, hemi);
  /** aponta a luz do micro para um centro, com o tamanho da sombra em mm */
  const luzMicro = (c, tam = 1.6, dir = [-1.5, 2.2, -2.0]) => {
    const k = tam / 1.6;
    chave.position.set(c.x + dir[0] * k, c.y + dir[1] * k, c.z + dir[2] * k); chave.target.position.copy(c);
    Object.assign(chave.shadow.camera, { left: -tam, right: tam, top: tam, bottom: -tam, near: 0.1 * k, far: 8 * k }); chave.shadow.camera.updateProjectionMatrix();
    chave.shadow.normalBias = 0.004 * k; pre.position.set(c.x + 2 * k, c.y + 1.2 * k, c.z + 2.5 * k); pre.target.position.copy(c);
  };

  // ---------------- quarto, estúdio, lavanderia, varal (metros)
  W.quarto = new THREE.Group(); scene.add(W.quarto);
  const quarto = await construirQuarto(W.quarto);
  const travVelho = criarTravesseiro({ velho: true, sem: 31 }); W.quarto.add(travVelho.grupo);
  const travNovo = criarTravesseiro({ etiqueta: true, sem: 5 }); W.quarto.add(travNovo.grupo);
  const travCapa = criarTravesseiro({ cor: 0xf6f6f2, sem: 18 }); travCapa.mat.normalScale.set(0.3, 0.3); W.quarto.add(travCapa.grupo);
  // zíper na borda da frente do travesseiro com capa (y = 0 é a costura; z = frente da superelipse)
  const bordaFrente = x => { const u = clamp(Math.abs(x) / 0.33, 0, 0.999); return [0.22 * Math.pow(1 - Math.pow(u, 2 / 0.45), 0.45 / 2) - 0.002, 0.0]; };
  const ziper = criarZiper(bordaFrente); travCapa.grupo.add(ziper.grupo);
  W.estudio = new THREE.Group(); scene.add(W.estudio);
  const est = construirEstudio(W.estudio);
  W.lav = new THREE.Group(); scene.add(W.lav);
  const lav = construirLavanderia(W.lav);
  W.varal = new THREE.Group(); scene.add(W.varal);
  const varal = construirVaral(W.varal);

  // ---------------- elenco micro: parâmetros fixos de cada ácaro (1..59)
  const R = mulberry32(3), pos = [], extra = [];
  for (let i = 1; i < ac.bichos.length; i++) {
    let x = 0, z = 0, ok = false, tent = 0;
    while (!ok && tent++ < 300) {
      const a = R() * 6.28, d = lerp(0.45, 2.3, Math.sqrt(R())); x = Math.cos(a) * d; z = Math.sin(a) * d - 0.5;
      ok = pos.every(([px, pz]) => (px - x) ** 2 + (pz - z) ** 2 > 0.4 * 0.4) && !(Math.abs(x) < 0.4 && z > -1.0);   // longe dos outros e fora do corredor do herói
    }
    pos.push([x, z]);
    extra.push({ x, z, rumo: R() * 6.28, curva: (R() - 0.5) * 0.9, vel: lerp(0.04, 0.12, R()), come: R() < 0.3 });
  }
  S = { M, fronha, tec, cabelo, ac, esc, bol, ar, mucosa, bolN, chave, luzMicro, quarto, travVelho, travNovo, travCapa, ziper, est, lav, varal, extra };
  return { total: PLANOS[PLANOS.length - 1].t1 };
}

export function efeitos(t) { return { subs: 1 }; }

// ------------------------------------------------------------------------------------------------ micro: arrumação dos bichos, pele e fezes
function colonia(t, { heroi = null, ativos = 60, centro = [0, 0], vel = 1 } = {}) {
  const { ac, extra } = S;
  ac.bichos.forEach((b, i) => {
    b.chao = chaoMedio; b.escala = 1; b.comer = 0; b.sente = 0;
    if (i === 0) { b.visivel = !!heroi; if (heroi) Object.assign(b, heroi); return; }
    const e = extra[i - 1]; b.visivel = i < ativos;
    b.trajeto = arco(e.x + centro[0], e.z + centro[1], e.rumo, e.curva);
    b.s = e.vel * t * vel; b.comer = e.come ? clamp(0.5 + 0.7 * Math.sin(t * 0.7 + i)) : 0;
    if (e.come) b.s = e.vel * (t * vel) * 0.3;
  });
}
function peleEspalhada(n = 60, sem = 5) {
  const R = mulberry32(sem), { esc } = S;
  for (let i = 0; i < 240; i++) {
    if (i >= n) { esc.setar(i, null); continue; }
    const x = (R() - 0.5) * 4.4, z = (R() - 0.5) * 4.4 - 0.5, g = R() * 6.28, tam = lerp(0.04, 0.15, R()), ia = (R() - 0.5) * 0.4, ib = (R() - 0.5) * 0.4;
    if (Math.abs(x) < 0.3 && z > -1.2 && z < 0.6) { esc.setar(i, null); continue; }
    esc.setar(i, V(x, chao(x, z) + 0.004, z), g, tam, [ia, ib]);
  }
}
function fezesEspalhadas(n = 300, sem = 9, raio = 2.2, cx = 0, cz = -0.5, livre = true) {
  const R = mulberry32(sem), { bol } = S;
  for (let i = 0; i < 399; i++) {
    if (i >= n) { bol.setar(i, null); continue; }
    const x = cx + (R() - 0.5) * 2 * raio, z = cz + (R() - 0.5) * 2 * raio, r = lerp(0.008, 0.018, R()), gi = R() * 6;
    if (livre && Math.abs(x) < 0.3 && z > -1.2 && z < 0.6) { bol.setar(i, null); continue; }
    bol.setar(i, V(x, chao(x, z) + r * 0.8, z), r, gi);
  }
}
function microBase(fog = FOG_MICRO, luz = V(0, 0, -0.5), tam = 1.6) {
  W.micro.visible = true; S.fronha.visible = true; S.tec.grupo.visible = true; S.ar.grupo.visible = false; S.mucosa.grupo.visible = false; S.bolN.malha.visible = false;
  scene.fog = fog; renderer.setClearColor(fog.color); scene.environment = null;
  passAO.updateGtaoMaterial({ radius: 0.03 });
  S.luzMicro(luz, tam);
  S.bol.setar(399, null);
}
/** posição de um ponto do corpo de um bicho (local em mm) no mundo */
function noCorpo(b, local, esp = ESPECIE_ACARO) {
  const p = b.trajeto(b.s), c = Math.cos(p.rumo), s = Math.sin(p.rumo);
  return V(p.x + c * local.x + s * local.z, chaoMedio(p.x, p.z) + esp.altura + local.y, p.z - s * local.x + c * local.z);
}

// ------------------------------------------------------------------------------------------------ planos do micro
const QUADRO0 = { cam: V(0.05, 0.13, 0.32), alvo: V(0, 0.07, -0.55) };
function gancho(tau) {                                                         // tau pode ser negativo no 'fim', que volta para cá
  microBase();
  const heroi = { trajeto: arco(0, -0.8, 0.0, 0.0), s: 0.11 * (tau + 2.2), sente: clamp(inv(0.6, 1.3, tau) - inv(2.6, 3.2, tau)) };
  colonia(tau + 20, { heroi });
  peleEspalhada(); fezesEspalhadas(); S.esc.pronto(); S.bol.pronto();
  S.tAc = tau + 20;
  const h = S.ac.bichos[0].trajeto(S.ac.bichos[0].s), alvoH = V(h.x, 0.075, h.z);
  // 0–2,5: rente ao tecido, o ácaro vem para a câmera; 2,5–5: a câmera sobe e recua e mostra a colônia
  const k = suave(inv(2.5, 4.9, tau));
  const p0 = V(QUADRO0.cam.x, QUADRO0.cam.y, QUADRO0.cam.z + 0.04 * clamp(tau / 2.5)), p1 = V(0.9, 1.75, 1.9);
  const a0 = lp(QUADRO0.alvo, alvoH, clamp(0.5 + tau * 0.2)), a1 = V(0, 0, -0.75);
  const p = lp(p0, p1, k), a = lp(a0, a1, k);
  camera(p, a, 30, 0.004, 60);
  lente({ foco: p.distanceTo(alvoH) * (1 - k) + p.distanceTo(a1) * k, abertura: lerp(0.09, 0.025, k), desfoque: 0.014, brilho: 0.25, limiar: 0.9, ao: 0.8 });
}
function heroi(tau) {
  microBase();
  const parar = 2.6, sH = 0.11 * Math.min(tau, parar);
  const heroi = { trajeto: arco(0, -0.55, 0.0, 0.25), s: sH, sente: clamp(inv(parar, parar + 0.5, tau)) };
  colonia(tau + 30, { heroi });
  peleEspalhada(); fezesEspalhadas(); S.esc.pronto(); S.bol.pronto();
  S.tAc = tau + 30;
  const h = S.ac.bichos[0].trajeto(S.ac.bichos[0].s), c = V(h.x, 0.07, h.z);
  const az = lerp(-1.25, 0.95, suave(tau / 5.2)), el = lerp(0.32, 0.5, tau / 5.2), d = lerp(0.95, 0.78, tau / 5.2);
  const p = V(c.x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, c.z + Math.cos(az) * Math.cos(el) * d);
  camera(p, c, 30, 0.004, 60);
  lente({ foco: p.distanceTo(c), abertura: 0.07, desfoque: 0.012, brilho: 0.25, limiar: 0.9, ao: 0.8 });
}
function aranha(tau) {
  const X0 = 60;
  microBase(FOG_ARANHA, V(X0, 0, 0), 30);
  S.fronha.visible = false; S.ar.grupo.visible = true; S.tAc = null;
  const b = S.ar.bichos[0]; b.trajeto = arco(X0, -6, 0.15, 0.02); b.s = 2.2 * (tau + 1.5); b.sente = 0;
  S.ar.atualizar(tau);
  const h = b.trajeto(b.s), c = V(h.x, 2.0, h.z);
  const p = V(c.x + 6 - tau * 1.2, 7.5, c.z + 22 - tau * 1.5);
  camera(p, c, 30, 0.2, 600);
  lente({ foco: p.distanceTo(c), abertura: 0.004, desfoque: 0.012, brilho: 0.25, limiar: 0.9, ao: 0.8 });
}
function pele(tau) {
  microBase(FOG_MICRO, V(0.3, 0, -0.4));
  const cm = { x: 0.15, z: -0.35 };
  colonia(tau + 40, { heroi: { trajeto: parado(cm.x - 0.3, cm.z + 0.05, Math.PI / 2 - 0.1), s: 0, comer: 1, sente: 0 } });
  S.ac.bichos[0].comer = 1;
  const b2 = S.ac.bichos[1]; b2.trajeto = parado(cm.x + 0.32, cm.z - 0.08, -Math.PI / 2 + 0.25); b2.s = 0; b2.comer = 1; b2.visivel = true;
  S.tAc = tau + 40;
  peleEspalhada(56);
  S.esc.setar(56, V(cm.x, chao(cm.x, cm.z) + 0.006, cm.z), 0.6, 0.15, [0.05, -0.04]);
  // escamas caindo devagar, balançando como folha
  const R = mulberry32(77);
  for (let k = 0; k < 14; k++) {
    const i = 57 + k, x = (R() - 0.5) * 1.6 + 0.2, z = (R() - 0.5) * 1.4 - 0.4, t0 = R() * 3.5 - 0.5, v = lerp(0.35, 0.6, R()), tam = lerp(0.05, 0.12, R()), f = R() * 6;
    const y0 = 2.4, yc = chao(x, z) + 0.006, y = Math.max(yc, y0 - v * (tau - t0) * 2.2);
    if (tau < t0) { S.esc.setar(i, null); continue; }
    const caindo = y > yc + 0.001, sw = caindo ? 0.15 * Math.sin((tau - t0) * 3 + f) : 0;
    S.esc.setar(i, V(x + sw, y, z + sw * 0.5), f + (caindo ? tau * 0.8 : 0), tam, caindo ? [0.5 * Math.sin(tau * 2.4 + f), 0.4 * Math.cos(tau * 2 + f)] : [0, 0]);
  }
  S.esc.pronto(); fezesEspalhadas(220, 4); S.bol.pronto();
  const c = V(0.15, 0.05, -0.38);
  const az = lerp(0.55, 0.2, tau / 5), d = lerp(1.65, 1.3, suave(tau / 5)), el = 0.55;
  const p = V(c.x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, c.z + Math.cos(az) * Math.cos(el) * d);
  camera(p, c, 30, 0.004, 60);
  lente({ foco: p.distanceTo(c), abertura: 0.05, desfoque: 0.012, brilho: 0.25, limiar: 0.9, ao: 0.8 });
}
function enxame(tau) {
  microBase(FOG_ENXAME, V(0, 0, -0.5), 2.2);
  colonia(tau * 2.5 + 60, { heroi: { trajeto: arco(-0.1, -0.9, 0.4, 0.3), s: 0.12 * tau, sente: 0 } });
  S.tAc = tau + 60;
  peleEspalhada(100, 8); fezesEspalhadas(380, 12, 2.3, 0, -0.5, false); S.esc.pronto(); S.bol.pronto();
  const c = V(0, 0, -0.5), p = V(0.35 - tau * 0.08, 3.1 - tau * 0.25, 1.35 - tau * 0.1);
  camera(p, c, 34, 0.004, 60);
  lente({ foco: p.distanceTo(c), abertura: 0.012, desfoque: 0.010, brilho: 0.25, limiar: 0.9, ao: 0.8 });
}
function coco(tau) {
  microBase(FOG_MICRO, V(0, 0, -0.3));
  const b = S.ac.bichos[0];
  const heroi = { trajeto: arco(-0.5, -0.35, Math.PI / 2, 0.0), s: 0.075 * tau, sente: 0 };
  colonia(tau + 70, { heroi, ativos: 30 });
  S.tAc = tau + 70;
  peleEspalhada(40, 3); fezesEspalhadas(140, 15);
  // bolinha nova: sai da traseira entre 1,6 e 2,2 s e fica no tecido onde caiu
  const tSai = 1.6, rFim = 0.016;
  if (tau > tSai) {
    const k = clamp((tau - tSai) / 0.6);
    if (k < 1) S.bol.setar(399, noCorpo(b, V(0, -0.035, -0.15 - 0.012 * k)), rFim * suave(k), 1.2);
    else {
      const pSol = noCorpo({ trajeto: heroi.trajeto, s: 0.075 * (tSai + 0.6) }, V(0, -0.035, -0.162));
      const yc = chao(pSol.x, pSol.z) + rFim * 0.8, kk = clamp((tau - tSai - 0.6) / 0.25);
      S.bol.setar(399, V(pSol.x, lerp(pSol.y, yc, kk * kk), pSol.z), rFim, 1.2);
    }
  }
  S.esc.pronto(); S.bol.pronto();
  const h = b.trajeto(b.s), c = V(h.x - 0.08, 0.06, h.z);
  const p = V(c.x - 0.25, 0.32, c.z + 0.95);
  camera(p, c, 30, 0.004, 60);
  lente({ foco: p.distanceTo(c), abertura: 0.07, desfoque: 0.012, brilho: 0.25, limiar: 0.9, ao: 0.8 });
}
function fezes(tau) {
  microBase(FOG_MICRO, V(0, 0, -0.5), 2.0);
  // lapso de tempo: os ácaros andam rápido e o chão vai se enchendo de bolinhas
  colonia(tau * 7 + 90, { heroi: { trajeto: arco(-0.2, -1.0, 0.2, 0.6), s: 0.6 * tau, sente: 0 }, ativos: 40 });
  S.tAc = tau * 7 + 90;
  peleEspalhada(40, 3);
  const n = Math.round(lerp(60, 399, suave(tau / 3.8)));
  fezesEspalhadas(n, 21, 1.6, 0, -0.5, false); S.esc.pronto(); S.bol.pronto();
  const c = V(0, 0, -0.5), az = 0.3 + tau * 0.08, d = 2.6, el = 0.95;
  const p = V(c.x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, c.z + Math.cos(az) * Math.cos(el) * d);
  camera(p, c, 32, 0.004, 60);
  lente({ foco: p.distanceTo(c), abertura: 0.02, desfoque: 0.010, brilho: 0.25, limiar: 0.9, ao: 0.8 });
}
function nariz(tau) {
  const C = V(300, 0, 0);
  W.micro.visible = true; S.fronha.visible = false; S.tec.grupo.visible = false; S.ar.grupo.visible = false; S.mucosa.grupo.visible = true; S.bolN.malha.visible = true;
  scene.fog = FOG_NARIZ; renderer.setClearColor(FOG_NARIZ.color); scene.environment = ENV;
  passAO.updateGtaoMaterial({ radius: 0.05 });
  S.luzMicro(C, 2.5, [-0.8, 2.2, -1.2]);
  const k = suave(inv(2.0, 7.0, tau)); S.mucosa.inchar(k);
  // bolinhas caindo e grudando na mucosa
  const R = mulberry32(5);
  for (let i = 0; i < 120; i++) {
    const x = (R() - 0.5) * 3, z = (R() - 0.5) * 3, t0 = R() * 5 - 1.5, v = lerp(0.5, 0.9, R()), r = lerp(0.009, 0.02, R()), f = R() * 6;
    if (tau < t0) { S.bolN.setar(i, null); continue; }
    const yc = S.mucosa.altura(x, z) + r * 0.6, y = Math.max(yc, 1.6 - v * (tau - t0)), caindo = y > yc + 0.001;
    S.bolN.setar(i, V(C.x + x + (caindo ? 0.05 * Math.sin(tau * 2 + f) : 0), y, C.z + z), r, f + (caindo ? tau : 0));
  }
  S.bolN.pronto();
  const c = V(C.x, 0.05, C.z), p = V(C.x - 0.2 + tau * 0.03, lerp(0.75, 0.45, suave(tau / 8)), C.z + lerp(1.8, 1.1, suave(tau / 8)));
  camera(p, c, 32, 0.004, 60);
  lente({ foco: p.distanceTo(c), abertura: 0.04, desfoque: 0.012, brilho: 0.3, limiar: 0.85, ao: 0.7 });
}

// ------------------------------------------------------------------------------------------------ quarto
function quartoBase(dia, t, { pessoa = true, edredom = true, trav = 'dele' } = {}) {
  const Q = S.quarto; W.quarto.visible = true; scene.fog = null; renderer.setClearColor(0x000000);
  scene.environment = null;
  passAO.updateGtaoMaterial({ radius: 0.25 });
  Q.luz(dia, t);
  Q.pessoa.grupo.visible = pessoa; Q.edredom.visible = edredom;
  Q.trav.grupo.visible = trav === 'dele';
  S.travVelho.grupo.visible = trav === 'velho'; S.travNovo.grupo.visible = trav === 'novo'; S.travCapa.grupo.visible = trav === 'capa';
  for (const tv of [S.travVelho, S.travNovo, S.travCapa]) { tv.grupo.position.copy(Q.trav.grupo.position); tv.grupo.rotation.copy(Q.trav.grupo.rotation); }
  return Q;
}
function noite(tau) {
  const Q = quartoBase(0, tau);
  Q.posePessoa({ vira: 0.35 + 0.03 * Math.sin(tau * 0.5) });
  Q.higro.setar(24.0, 78, 0.35);
  const k = suave(tau / 5.5);
  const p = lp(V(1.15, 1.45, 0.35), V(0.18, 0.9, -1.25), k), a = lp(V(-0.35, 0.6, -1.5), V(-0.3, 0.66, -1.78), k);
  camera(p, a, 38, 0.02, 40);
  lente({ foco: p.distanceTo(a), abertura: lerp(0.0, 0.012, k), desfoque: 0.008, brilho: 0.35, limiar: 0.8, ao: 0.8 });
}
function higro(tau) {
  const Q = quartoBase(0, tau);
  Q.posePessoa({ vira: 0.35 });
  const temp = 24.0 + (tau > 3 ? 0.1 : 0) - (tau > 6 ? 0.1 : 0), um = 78 + (tau > 4.5 ? 1 : 0) - (tau > 7.5 ? 1 : 0);
  Q.higro.setar(temp, um, 0.45);
  const hp = Q.higro.grupo.position, H = V(hp.x, hp.y + 0.05, hp.z);
  const cabeca = Q.pessoa.pos('head'), janela = V(-2.0, 1.45, -0.95);
  // 0–4: o mostrador; 4–6: o foco passa para quem dorme; 6–9: a câmera vira para a janela (noite quente lá fora)
  const k1 = suave(inv(3.8, 5.6, tau)), k2 = suave(inv(5.8, 8.6, tau));
  const p = lp(lp(V(hp.x - 0.12, hp.y + 0.12, hp.z + 0.33), V(hp.x + 0.12, hp.y + 0.2, hp.z + 0.42), k1), V(hp.x + 0.25, hp.y + 0.35, hp.z + 0.6), k2);
  const a = lp(lp(H, lp(H, cabeca, 0.55), k1), janela, k2);
  camera(p, a, 34, 0.02, 40);
  const foco = lerp(lerp(p.distanceTo(H), p.distanceTo(cabeca), k1), p.distanceTo(janela), k2);
  lente({ foco, abertura: 0.02, desfoque: 0.012, brilho: 0.35, limiar: 0.8, ao: 0.8 });
}
function criarPontos(pai, N, sem, tam, cor, forca) {
  const R = mulberry32(sem), base = [];
  for (let i = 0; i < N; i++) base.push([R(), R(), R(), R(), R(), R()]);
  const g = new THREE.BufferGeometry(), pos = new Float32Array(N * 3); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uOp: { value: 1 }, uAlt: { value: 1920 } },
    vertexShader: `uniform float uAlt; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); gl_PointSize = ${tam.toFixed(4)} * projectionMatrix[1][1] * uAlt * 0.5 / -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uOp; void main(){ float r = length(gl_PointCoord - 0.5); float a = smoothstep(0.5, 0.0, r); gl_FragColor = vec4(vec3(${cor.join(',')}) * a * ${forca.toFixed(3)} * uOp, 1.0); }` });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pai.add(pts);
  return { pts, base, pos, g, m };
}
function poeira(tau) {
  const Q = quartoBase(0, tau);
  Q.posePessoa({ vira: lerp(0.35, -0.25, suave(inv(0.2, 0.9, tau))) });
  Q.higro.setar(24.0, 78, 0.35);
  // nuvem de pó subindo do travesseiro no feixe de luar
  if (!S.nuvem) S.nuvem = criarPontos(W.quarto, 900, 12, 0.0035, [0.75, 0.85, 1.0], 0.55);
  const N = S.nuvem, c0 = Q.trav.grupo.position; N.pts.visible = true; N.m.uniforms.uAlt.value = renderer.domElement.height;
  N.base.forEach(([a, b, cc, d, e, f], i) => {
    const x = (a - 0.5) * 0.5, y = b * 0.05, z = (cc - 0.5) * 0.3, v = lerp(0.04, 0.16, d), fa = e * 6.28, t0 = f * 0.5, tt = Math.max(0, tau - 0.3 - t0);
    N.pos[i * 3] = c0.x + x * (1 + tt * 0.8) + Math.sin(tt * 1.5 + fa) * 0.02; N.pos[i * 3 + 1] = c0.y + 0.07 + y + v * tt; N.pos[i * 3 + 2] = c0.z + z * (1 + tt * 0.5) + Math.cos(tt + fa) * 0.02;
  });
  N.g.attributes.position.needsUpdate = true; N.m.uniforms.uOp.value = clamp((tau - 0.3) / 0.3);
  const c = V(-0.3, 0.75, -1.78), p = lp(V(0.55, 0.88, -1.1), V(0.45, 0.86, -1.2), tau / 2);
  camera(p, c, 34, 0.02, 40);
  lente({ foco: p.distanceTo(c), abertura: 0.015, desfoque: 0.008, brilho: 0.5, limiar: 0.7, ao: 0.8 });
}
function espirro(tau) {
  const Q = quartoBase(1, tau);
  const olhos = clamp(inv(0.3, 0.7, tau)), prep = clamp(inv(1.0, 2.0, tau)) * (tau < 2.2 ? 1 : 0), sp = Math.exp(-(((tau - 2.25) / 0.18) ** 2));
  const coca = clamp(inv(2.9, 3.4, tau));
  Q.posePessoa({ vira: lerp(0.35, 0.15, olhos), ergue: 0.25 * prep + 0.9 * sp, olhos: olhos * (1 - prep * 0.6) * (1 - sp), espirro: Math.max(prep * 0.8, sp), coca: coca * (1 + 0.08 * Math.sin(tau * 18)) });
  Q.higro.setar(24.0, 78, 0);
  // gotinhas do espirro contra a luz da janela
  if (!S.spray) S.spray = criarPontos(W.quarto, 400, 19, 0.0022, [1.0, 0.95, 0.85], 0.35);
  const P = S.spray, ts = tau - 2.2, cab = Q.pessoa.pos('head'), boca = cab.clone().add(V(0, 0.1, 0));
  P.pts.visible = ts > 0 && ts < 2.2; P.m.uniforms.uAlt.value = renderer.domElement.height;
  P.base.forEach(([a, b, v, t0], i) => {
    const aa = (a - 0.5) * 1.1, bb = (b - 0.5) * 0.8, vv = lerp(0.6, 2.4, v), tt = Math.max(0, ts - t0 * 0.15), d = vv * (1 - Math.exp(-tt * 2.2)) / 2.2;
    const dir = V(Math.sin(aa) * 0.6, 1, Math.sin(bb) * 0.6 + 0.1).normalize();
    P.pos[i * 3] = boca.x + dir.x * d; P.pos[i * 3 + 1] = boca.y + dir.y * d - 0.15 * tt * tt; P.pos[i * 3 + 2] = boca.z + dir.z * d;
  });
  P.g.attributes.position.needsUpdate = true; P.m.uniforms.uOp.value = clamp(1 - ts / 2.2);
  const a = cab.clone().add(V(-0.05, 0.07, 0.0)), p0 = V(cab.x + 0.55, cab.y + 0.17, cab.z + 0.42), p1 = V(cab.x + 0.42, cab.y + 0.15, cab.z + 0.32);
  const p = lp(p0, p1, suave(tau / 4.5));
  camera(p, a, 34, 0.02, 40);
  lente({ foco: p.distanceTo(a), abertura: 0.015, desfoque: 0.010, brilho: 0.45, limiar: 0.8, ao: 0.8 });
}
function capa(tau) {
  const Q = quartoBase(1, tau, { pessoa: false, edredom: false, trav: 'capa' });
  Q.higro.setar(24.0, 60, 0);
  S.ziper.fechar(lerp(-0.3, 0.3, suave(inv(0.3, 3.2, tau))));
  S.travCapa.grupo.updateMatrixWorld(true);
  const cur = S.ziper.cursor.getWorldPosition(V());
  const p = V(cur.x + 0.07, cur.y + 0.15, cur.z + 0.13);
  camera(p, cur, 32, 0.01, 40);
  lente({ foco: p.distanceTo(cur), abertura: 0.02, desfoque: 0.012, brilho: 0.35, limiar: 0.85, ao: 0.6 });
}
function trocar(tau) {
  const Q = quartoBase(1, tau, { pessoa: false, edredom: false, trav: tau < 1.3 ? 'velho' : 'novo' });
  Q.higro.setar(24.0, 60, 0);
  const base = Q.trav.grupo.position;
  if (tau < 1.3) { const k = suave(inv(0.25, 1.15, tau)); S.travVelho.grupo.position.set(base.x - k * 0.2, base.y + k * 0.9, base.z + k * 0.35); S.travVelho.grupo.rotation.z = k * 0.6; }
  else { const k = clamp(inv(1.45, 1.95, tau)), y = (1 - k * k) * 0.55 + (k >= 1 ? 0.015 * Math.sin((tau - 1.95) * 18) * Math.exp(-(tau - 1.95) * 5) : 0); S.travNovo.grupo.position.set(base.x, base.y + y, base.z); }
  const c = V(base.x + 0.05, base.y + 0.35, base.z + 0.05), p = lp(V(base.x + 1.25, base.y + 1.05, base.z + 2.1), V(base.x + 1.1, base.y + 0.95, base.z + 1.9), tau / 2.5);
  camera(p, c, 34, 0.02, 40);
  lente({ foco: p.distanceTo(c), abertura: 0.008, desfoque: 0.008, brilho: 0.35, limiar: 0.85, ao: 0.8 });
}
function umidade(tau) {
  const Q = quartoBase(1, tau, { pessoa: false, edredom: false, trav: 'novo' });
  const k = suave(inv(0.5, 3.2, tau));
  Q.higro.setar(lerp(24.0, 23.5, k), Math.round(lerp(78, 45, k)), 0);
  const hp = Q.higro.grupo.position, H = V(hp.x, hp.y + 0.05, hp.z);
  const p = lp(V(hp.x - 0.1, hp.y + 0.1, hp.z + 0.28), V(hp.x - 0.07, hp.y + 0.085, hp.z + 0.22), tau / 4);
  camera(p, H, 34, 0.01, 40);
  lente({ foco: p.distanceTo(H), abertura: 0.02, desfoque: 0.012, brilho: 0.35, limiar: 0.85, ao: 0.6 });
}

// ------------------------------------------------------------------------------------------------ estúdio
function estudioBase(qual) {
  W.estudio.visible = true; scene.fog = null; renderer.setClearColor(0xa9c6e2); scene.environment = ENV;
  passAO.updateGtaoMaterial({ radius: 0.12 });
  const E = S.est; E.bal.grupo.visible = qual === 'bal'; E.col.grupo.visible = qual === 'col'; E.tv.grupo.visible = qual === 'tv';
  return E;
}
function grama(tau) {
  S.est.luz(1); const E = estudioBase('bal');
  E.bal.setar(lerp(0.97, 1.0, clamp(tau / 0.8)));
  const c = V(0, 0.045, 0.03), k = suave(tau / 2.3);
  const p = lp(V(0.05, 0.34, 0.42), V(0.02, 0.14, 0.16), k);
  camera(p, lp(V(0, 0.03, -0.03), c, k), 32, 0.01, 30);
  lente({ foco: p.distanceTo(c), abertura: 0.01, desfoque: 0.010, brilho: 0.3, limiar: 0.9, ao: 0.6 });
}
function colchao(tau) {
  const E = estudioBase('col');
  const esc = suave(inv(0.3, 1.2, tau));
  E.col.pontos.uniforms.uK.value = lerp(0.0, 1.0, suave(inv(0.5, 3.0, tau)));
  E.luz(1 - 0.85 * esc); scene.environment = esc > 0.4 ? null : ENV; renderer.setClearColor(new THREE.Color(0xa9c6e2).multiplyScalar(1 - 0.85 * esc));
  E.col.pontos.uniforms.uAlt.value = renderer.domElement.height;
  const k = tau / 3.3, c = V(lerp(-0.3, 0.2, k), 0.15, -0.05);
  const p = V(c.x + 0.2, 0.32, 0.58);
  camera(p, c, 34, 0.02, 30);
  lente({ foco: p.distanceTo(c), abertura: 0.004, desfoque: 0.008, brilho: 0.4, limiar: 0.8, ao: 0.6 });
}
function velho(tau) {
  S.est.luz(1); const E = estudioBase('tv');
  E.tv.plano.constant = 5; E.tv.tampa.visible = false;                                        // inteiro
  const az = lerp(1.15, 1.45, suave(tau / 2.6)), c = V(0, 0.07, 0), d = 1.25;
  const p = V(Math.sin(az) * d, 0.75, Math.cos(az) * d);
  camera(p, c, 34, 0.02, 30);
  lente({ foco: p.distanceTo(c), abertura: 0.004, desfoque: 0.008, brilho: 0.3, limiar: 0.9, ao: 0.7 });
}
function corte(tau) {
  S.est.luz(1); const E = estudioBase('tv');
  E.tv.plano.constant = 0; E.tv.tampa.visible = true;                                         // cortado: a face do corte olha para +z
  const k = suave(tau / 4.1), c = lp(V(0.0, 0.07, 0), V(0.1, 0.08, 0), k);
  const p = lp(V(0.45, 0.45, 0.95), V(0.22, 0.2, 0.45), k);
  camera(p, c, 34, 0.02, 30);
  lente({ foco: p.distanceTo(c), abertura: 0.006, desfoque: 0.008, brilho: 0.3, limiar: 0.9, ao: 0.7 });
}

// ------------------------------------------------------------------------------------------------ dicas
function lavar(tau) {
  W.lav.visible = true; scene.fog = null; renderer.setClearColor(0xffffff); scene.environment = ENV;
  passAO.updateGtaoMaterial({ radius: 0.15 });
  S.lav.atualizar(tau);
  const { yD, fr, cx } = S.lav, painel = V(cx - 0.005, 0.775, fr), porta = V(cx, yD, fr - 0.05);
  const k = suave(inv(1.6, 3.6, tau));
  const p = lp(V(cx + 0.06, 0.86, fr + 0.62), V(cx + 0.25, yD + 0.15, fr + 1.25), k), a = lp(V(cx + 0.03, 0.775, fr), porta, k);
  camera(p, a, 34, 0.02, 30);
  lente({ foco: p.distanceTo(a), abertura: 0.012, desfoque: 0.010, brilho: 0.3, limiar: 0.9, ao: 0.6 });
}
function sol(tau) {
  W.varal.visible = true; scene.fog = FOG_VARAL; renderer.setClearColor(0xbcd8f2); scene.environment = ENV;
  passAO.updateGtaoMaterial({ radius: 0.2 });
  const c = V(0, 1.48, 0), az = lerp(0.5, 0.15, suave(tau / 3.5));
  const p = V(Math.sin(az) * 1.5, 0.78 + tau * 0.03, Math.cos(az) * 1.5);
  camera(p, c, 36, 0.05, 120);
  lente({ foco: p.distanceTo(c), abertura: 0.004, desfoque: 0.008, brilho: 0.4, limiar: 0.9, ao: 0.6 });
}

// ------------------------------------------------------------------------------------------------ despacho
const FUN = { gancho, heroi, aranha, noite, pele, higro, grama, enxame, colchao, velho, corte, coco, fezes, poeira, nariz, espirro, lavar, capa, sol, trocar, umidade };
export function atualizar(t) {
  const pl = plano(t), tau = t - pl.t0;
  renderer.toneMappingExposure = { lavar: 0.62, capa: 0.8, trocar: 0.85, umidade: 0.85, espirro: 0.9, velho: 0.8, corte: 0.85 }[pl.id] ?? 1.0;
  for (const k in W) W[k].visible = false;
  if (S.nuvem) S.nuvem.pts.visible = false; if (S.spray) S.spray.pts.visible = false;
  S.tAc = null;
  if (pl.id === 'fim') gancho(t - pl.t1);                                                      // volta ao quadro 0 (loop)
  else FUN[pl.id](tau);
  if (S.tAc !== null) S.ac.atualizar(S.tAc, { p: cam.position, d: 0.55 });                    // depois da câmera: some quem passa na frente da lente
}
