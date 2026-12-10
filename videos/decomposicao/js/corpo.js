// O falecido no caixão: senhor de paletó (gerador realista), órgãos/esqueleto/dentes do BodyParts3D encaixados nos ossos,
// algodão nas narinas e ouvidos, olhos e boca fechados, mãos cruzadas com rosas brancas. A história s (0..1) controla o que some.
import * as THREE from 'three';
import { clamp, mulberry32 } from './util.js';
import { criarLucasReal, URL_REAL } from '../../lucas_poder/js/lucasreal.js';
import { encaixarAnatomia } from '../../biblioteca3d/anatomia/anatomia.js';
import { preparar, Poeira } from './efeitos.js';
import { rosa } from './flores.js';
import { CX } from './mundo.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const faixa = (s, a, b) => clamp((s - a) / (b - a));

// fases (progresso da história s): [início, fim] do sumiço de cada parte
export const FASES = {
  barriga: [0.10, 0.22],      // estômago, pâncreas, intestinos (autólise + bactérias do intestino)
  cabeca: [0.22, 0.32],       // cérebro e olhos (muita água, tecido mole)
  peito: [0.32, 0.45],        // fígado, rins, coração, pulmões
  pele: [0.45, 0.62],         // pele, músculos e o terno → esqueleto
  cartilagem: [0.62, 0.70],
  cabelo: [0.70, 0.78],
  ossos: [0.76, 0.90],
  dentes: [0.995, 1.2],       // nunca somem no vídeo
};
const RAIOX = [0.06, 0.12, 0.42, 0.47];   // sobe, fica, desce
const ORGAOS = { barriga: ['estomago', 'pancreas', 'intestino_delgado', 'intestino_grosso'], cabeca: ['cerebro', 'olho_d', 'olho_e'], peito: ['figado', 'rim_d', 'rim_e', 'coracao', 'pulmao_d', 'pulmao_e'] };

export async function criarCorpo(pai, caixao) {
  const ator = await criarLucasReal({ url: URL_REAL('falecido') });
  const raizCorpo = new THREE.Group(); raizCorpo.add(ator.grupo); pai.add(raizCorpo);
  const an = await encaixarAnatomia(ator);
  // deitado: cabeça para −x, rosto para cima, lado direito para a câmera (+z)
  ator.grupo.rotation.set(-Math.PI / 2, Math.PI / 2, 0, 'YXZ');
  ator.grupo.position.set(0.86, CX.T + 0.20, 0);
  caixao.add(raizCorpo); raizCorpo.updateMatrixWorld(true);
  // braços: mãos cruzadas sobre a barriga
  const sp = ator.pos('spine_01'), cima = V(0, 1, 0);
  const tmpW = new THREE.Vector3();
  for (const s of ['l', 'r']) {
    const sg = s === 'l' ? -1 : 1;                                  // esquerda do morto = −z (longe da câmera)
    const alvo = sp.clone().add(cima.clone().multiplyScalar(0.135)).add(V(s === 'l' ? -0.05 : 0.03, 0, sg * -0.03));
    ator.ik('upperarm_' + s, 'lowerarm_' + s, 'hand_' + s, alvo, V(0.3, -0.5, sg * 1));
  }
  // mãos deitadas sobre a barriga: dedos apontando para o outro lado do corpo e um pouco para os pés, palma para baixo
  ator.grupo.updateMatrixWorld(true);
  const _qa = new THREE.Quaternion(), _qp = new THREE.Quaternion();
  for (const s of ['l', 'r']) {
    const h = ator.ossos['hand_' + s], ponta = ator.ossos['middle_01_' + s]; if (!h || !ponta) continue;
    const sg = s === 'l' ? -1 : 1;
    const atual = ator.pos('middle_01_' + s).sub(ator.pos('hand_' + s)).normalize();
    const quer = V(0.35, -0.12, -sg).normalize();
    _qa.setFromUnitVectors(atual, quer);
    const wq = h.getWorldQuaternion(new THREE.Quaternion()); const nova = _qa.multiply(wq);
    h.parent.getWorldQuaternion(_qp); h.quaternion.copy(_qp.invert().multiply(nova)); h.updateMatrixWorld(true);
    for (const d of ['index', 'middle', 'ring', 'pinky']) for (const k of ['01', '02', '03']) { const o = ator.ossos[`${d}_${k}_${s}`]; if (o) o.rotateX(0.18); }
  }
  ator.grupo.updateMatrixWorld(true);
  // rosto: olhos e boca fechados, sem expressão
  ator.expressao({ 'eye-left-closure': 1, 'eye-right-closure': 1, 'mouth-open': 0, 'mouth-compression': 0.25, 'eyebrows-left-down': 0.1, 'eyebrows-right-down': 0.1 });

  // ---------------------------------------------------------------- materiais com dissolver/raio-X (cada malha com o seu)
  const ctl = [];                    // { u, papel, malha }
  const prep = (m, papel, op = {}) => {
    const mats = Array.isArray(m.material) ? m.material : [m.material];
    const novos = mats.map(mt => { const c = mt.clone(); const u = preparar(c, op); ctl.push({ u, papel, malha: m, mat: c }); return c; });
    m.material = Array.isArray(m.material) ? novos : novos[0];
  };
  const MH = {};
  for (const m of ator.malhas) { MH[m.name] = m; }
  for (const m of ator.malhas) {
    const n = m.name;
    if (n === 'dentes' || n === 'lingua') { m.visible = false; continue; }
    if (n === 'roupa') { m.material.color?.setRGB(0.55, 0.55, 0.58); prep(m, 'roupa', { transparente: true, escala: 14, cor: 0xff8a3c, velhoCor: 0x16120e }); m.renderOrder = 6; continue; }
    if (n === 'corpo') { prep(m, 'pele', { transparente: true, escala: 18, cor: 0xff7a35, velhoCor: 0x3a2a1c }); m.renderOrder = 5; continue; }
    if (n === 'cabelo') { prep(m, 'cabelo', { transparente: true, escala: 40, cor: 0xffc080, velhoCor: 0x2a2018 }); m.renderOrder = 7; continue; }
    if (n.startsWith('olho')) { prep(m, 'olhoMH', { transparente: true, escala: 60 }); continue; }
    prep(m, 'pelos', { transparente: true, escala: 50 }); m.renderOrder = 7;   // cílios, sobrancelhas
  }
  const cat = an.cat;
  for (const [fase, nomes] of Object.entries(ORGAOS)) for (const n of nomes) { const m = cat.orgao[n]; if (!m) { console.warn('sem órgão', n); continue; } prep(m, 'orgao:' + fase, { escala: 34, cor: 0xff6a2a }); m.renderOrder = 2; m.castShadow = false; }
  for (const m of cat.osso) { prep(m, 'osso', { escala: 26, cor: 0x8a6a48, velhoCor: 0x6b5332 }); m.renderOrder = 3; }
  for (const m of cat.cartilagem) { prep(m, 'cartilagem', { escala: 30 }); m.renderOrder = 3; }
  for (const m of cat.dente) { prep(m, 'dente', { escala: 40 }); m.renderOrder = 4; }

  // ---------------------------------------------------------------- algodão (narinas e ouvidos) preso à cabeça
  const cab = ator.ossos.head;
  const mAlg = new THREE.MeshStandardMaterial({ color: 0xf4f2ee, roughness: 1 });
  const uAlg = preparar(mAlg, { escala: 160, transparente: true });
  function chumaco(r) {
    const g = new THREE.IcosahedronGeometry(r, 2); const p = g.attributes.position, rr = mulberry32(Math.floor(r * 1e5));
    for (let i = 0; i < p.count; i++) { const k = 1 + (rr() - 0.5) * 0.5; p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k); } g.computeVertexNormals();
    return new THREE.Mesh(g, mAlg);
  }
  // posições no espaço da cabeça (calibradas com o personagem em pé: rosto para +z); ver ?alg=1 no teste
  const alg = [];
  const ponCab = (pW) => cab.worldToLocal(pW.clone());
  ator.grupo.updateMatrixWorld(true);
  // pontos em pé → mundo: aplica a mesma transformação do grupo
  const M = ator.grupo.matrixWorld;
  const P_ALG = window.__ALG || { narE: [0.011, 1.608, 0.118], narD: [-0.011, 1.608, 0.118], ouvE: [0.074, 1.625, 0.018], ouvD: [-0.074, 1.625, 0.018] };
  for (const [k, p] of Object.entries(P_ALG)) {
    const c = chumaco(k.startsWith('nar') ? 0.0075 : 0.010); const pw = V(...p).applyMatrix4(M);
    c.position.copy(ponCab(pw)); cab.add(c); alg.push(c);
  }

  // ---------------------------------------------------------------- rosas brancas nas mãos
  const flor = new THREE.Group();
  const mPet = new THREE.MeshStandardMaterial({ color: 0xf1ece2, roughness: 0.55, side: THREE.DoubleSide }), mCaule = new THREE.MeshStandardMaterial({ color: 0x2e4a24, roughness: 0.7 });
  const uFlor = [preparar(mPet, { escala: 30, velhoCor: 0x3a2a18 }), preparar(mCaule, { escala: 30, velhoCor: 0x2a2014 })];
  const mao = ator.pos('hand_r');
  for (let i = 0; i < 3; i++) {
    const r = rosa(mPet, 0.03); r.position.set(-0.22 - i * 0.03, 0.05 + i * 0.006, (i - 1) * 0.045); r.rotation.z = Math.PI / 2 - 0.35; flor.add(r);
    const caule = new THREE.Mesh(new THREE.CylinderGeometry(0.0035, 0.0035, 0.36, 5), mCaule); caule.rotation.z = Math.PI / 2 - 0.1; caule.position.set(-0.05 - i * 0.02, 0.035, (i - 1) * 0.03); flor.add(caule);
  }
  for (let i = 0; i < 5; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 4), mCaule); f.scale.set(1, 0.1, 0.4); f.position.set(-0.12 - i * 0.025, 0.04, (i % 2 ? 1 : -1) * 0.04); f.rotation.y = i; flor.add(f); }
  pai.add(flor); flor.position.copy(caixao.worldToLocal(mao.clone())).add(V(0.05, 0.035, 0.0)); caixao.add(flor);
  flor.traverse(o => { if (o.isMesh) { o.castShadow = true; } });

  // ---------------------------------------------------------------- poeiras (geradas na pose final)
  raizCorpo.updateMatrixWorld(true);
  const lista = papel => ctl.filter(c => c.papel === papel).map(c => c.malha);
  const brasa = 0xffa060;
  const poeiras = {
    barriga: new Poeira(caixao, ORGAOS.barriga.map(n => cat.orgao[n]).filter(Boolean), { n: 500, cor: brasa, tam: 0.010, sobe: 0.10, semente: 1 }),
    cabeca: new Poeira(caixao, ORGAOS.cabeca.map(n => cat.orgao[n]).filter(Boolean), { n: 300, cor: brasa, tam: 0.010, sobe: 0.10, semente: 2 }),
    peito: new Poeira(caixao, ORGAOS.peito.map(n => cat.orgao[n]).filter(Boolean), { n: 600, cor: brasa, tam: 0.010, sobe: 0.10, semente: 3 }),
    pele: new Poeira(caixao, [MH.corpo, MH.roupa].filter(Boolean), { n: 1400, cor: 0xffb27a, tam: 0.011, sobe: 0.14, semente: 4, vida: 0.3 }),
    ossos: new Poeira(caixao, cat.osso, { n: 1600, cor: 0xe8d6b0, tam: 0.009, sobe: 0.05, espalha: 0.08, semente: 5, aditivo: false, op: 0.7, vida: 0.4 }),
  };
  // as poeiras foram sorteadas em coordenadas do mundo; o caixão desce depois, então guardamos em coordenadas do caixão
  const inv = new THREE.Matrix4().copy(caixao.matrixWorld).invert();
  for (const p of Object.values(poeiras)) p.pts.forEach(g => g.p.applyMatrix4(inv));

  const repousoCab = ator.ossos.head.position.clone(), _vc = V(), _vw = V(), _vw2 = V();
  // ---------------------------------------------------------------- aplicar a história
  function atualizar(s, t = 0, escalaTela = 900) {
    const rx = clamp(Math.min(faixa(s, RAIOX[0], RAIOX[1]), 1 - faixa(s, RAIOX[2], RAIOX[3])));
    for (const c of ctl) {
      const u = c.u, p = c.papel; let d = 0, x = 0, velho = 0;
      if (p.startsWith('orgao:')) { const f = FASES[p.slice(6)]; d = faixa(s, ...f); velho = faixa(s, f[0] - 0.06, f[0]) * 0.6; }
      else if (p === 'pele') { d = faixa(s, ...FASES.pele); x = rx; velho = faixa(s, 0.05, 0.4) * 0.75; }
      else if (p === 'roupa') { d = Math.min(0.93, faixa(s, FASES.pele[0] + 0.03, FASES.pele[1] + 0.05)) + 0.07 * faixa(s, 0.85, 0.95); x = rx; velho = faixa(s, 0.2, 0.7) * 0.6; }
      else if (p === 'pelos') { d = faixa(s, FASES.pele[0], FASES.pele[0] + 0.08); x = rx; }
      else if (p === 'olhoMH') { d = faixa(s, ...FASES.cabeca); x = rx; }
      else if (p === 'cabelo') { d = faixa(s, ...FASES.cabelo); x = rx * 0.7; velho = faixa(s, 0.3, 0.7) * 0.5; }
      else if (p === 'cartilagem') { d = faixa(s, ...FASES.cartilagem); }
      else if (p === 'osso') { d = faixa(s, ...FASES.ossos); velho = faixa(s, 0.6, 0.9); x = rx * 0.55; }
      else if (p === 'dente') { velho = faixa(s, 0.7, 1.0) * 0.25; }
      u.uD.value = d; u.uX.value = x; u.uVelho.value = velho;
      const interno = p.startsWith('orgao:') || p === 'osso' || p === 'cartilagem' || p === 'dente';
      c.malha.visible = d < 0.999 && (!interno || rx > 0.01 || s >= FASES.pele[0]);
      c.mat.depthWrite = x < 0.05;
    }
    const cai = faixa(s, 0.86, 0.93), hb = ator.ossos.head; hb.position.copy(repousoCab); hb.updateMatrixWorld(true);
    if (cai > 0) { const pw = hb.getWorldPosition(_vw); pw.y -= 0.26 * cai * cai; hb.position.copy(hb.parent.worldToLocal(pw)); }
    uAlg.uD.value = faixa(s, FASES.pele[0], FASES.pele[0] + 0.1); uAlg.uX.value = rx * 0.5;
    alg.forEach(a => a.visible = uAlg.uD.value < 0.999);
    for (const u of uFlor) { u.uVelho.value = faixa(s, 0.02, 0.14); u.uD.value = faixa(s, 0.12, 0.30); }
    flor.visible = s < 0.30;
    for (const [k, p] of Object.entries(poeiras)) p.atualizar(faixa(s, ...(FASES[k] || FASES.pele)), t, escalaTela);
    return { raioX: rx };
  }
  atualizar(0);
  return { ator, an, atualizar, raizCorpo, flor, alg, poeiras, cabeca: () => ator.pos('head'), pos: n => ator.pos(n) };
}
