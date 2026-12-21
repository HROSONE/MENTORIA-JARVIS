// Encaixa a anatomia do BodyParts3D (anatomia.glb: órgãos, 208 ossos, 28 dentes, cartilagens) DENTRO de um personagem realista do canal
// (esqueleto "game_engine" do MakeHuman). Cada segmento (coxa, perna, pé, braço, antebraço, mão, tronco/cabeça) recebe uma transformação
// rígida + escala que leva as articulações da anatomia às articulações do personagem; depois cada osso é preso ao osso do personagem,
// então posar o personagem (deitar, mexer braço) leva junto o esqueleto e os órgãos.
// Crédito obrigatório: BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 Japan.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export const URL_ANATOMIA = new URL('./anatomia.glb', import.meta.url).href;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

// segmento de cada peça (nome do GLB sem o prefixo); lado: left -> _l, right -> _r (o personagem olha para +z, esquerda = +x)
function segmento(n) {
  const lado = /\bleft\b|_left_|^left_|_of_left_/.test(n) ? 'l' : /\bright\b|_right_|^right_|_of_right_/.test(n) ? 'r' : null;
  if (/femur|patella/.test(n)) return ['coxa', lado];
  if (/tibia|fibula/.test(n)) return ['perna', lado];
  if (/talus|calcaneus|navicular_bone_of|cuboid|cuneiform_bone|metatarsal|toe|sesamoid_bone_of_.*foot/.test(n)) return ['pe', lado];
  if (/humerus/.test(n)) return ['braco', lado];
  if (/radius|ulna/.test(n)) return ['antebraco', lado];
  if (/scaphoid|lunate|triquetral|pisiform|trapezium|trapezoid|capitate|hamate|metacarpal|finger|thumb|sesamoid_bone_of_.*hand/.test(n)) return ['mao', lado];
  return ['tronco', null];
}
// osso do personagem ao qual a peça do tronco fica presa
function ossoDoTronco(n) {
  if (/frontal|parietal|occipital|temporal|sphenoid|ethmoid|vomer|nasal|lacrimal|palatine|zygomatic|maxilla|mandible|concha|hyoid|tooth|cerebro|olho|cuneiform_cartilage/.test(n)) return 'head';
  if (/cervical|atlas|axis/.test(n)) return 'neck_01';
  if (/hip_bone|sacrum|coccyx|lumbar|intestino|bexiga|pubic/.test(n)) return 'pelvis';
  if (/estomago|pancreas|figado|rim_|twelfth|eleventh|tenth_thoracic|ninth_thoracic/.test(n)) return 'spine_01';
  return 'spine_03';
}

function extremos(meshes, eixo, quantil = 0.04) {     // centros das pontas de um conjunto de malhas ao longo de um eixo (mundo)
  const pts = [];
  for (const m of meshes) { const p = m.geometry.attributes.position, mw = m.matrixWorld;
    for (let i = 0; i < p.count; i += 3) pts.push(V().fromBufferAttribute(p, i).applyMatrix4(mw)); }
  const proj = pts.map(p => p.dot(eixo)); const mn = Math.min(...proj), mx = Math.max(...proj), d = (mx - mn) * quantil;
  const media = f => { const s = V(); let n = 0; pts.forEach((p, i) => { if (f(proj[i])) { s.add(p); n++; } }); return s.multiplyScalar(1 / Math.max(1, n)); };
  return { min: media(v => v < mn + d), max: media(v => v > mx - d) };
}
const centro = meshes => { const b = new THREE.Box3(); meshes.forEach(m => b.expandByObject(m)); return b.getCenter(V()); };
function referencial(e1, sec) { const a = e1.clone().normalize(), b = sec.clone().sub(a.clone().multiplyScalar(sec.dot(a))).normalize(), c = V().crossVectors(a, b); return new THREE.Matrix4().makeBasis(a, b, c); }
// matriz que leva (A0, A1, secA) da anatomia para (B0, B1, secB) do personagem, com escala uniforme pelo comprimento
function similaridade(A0, A1, secA, B0, B1, secB, escala = null) {
  const s = escala ?? B0.distanceTo(B1) / A0.distanceTo(A1);
  const R = referencial(B1.clone().sub(B0), secB).multiply(referencial(A1.clone().sub(A0), secA).transpose());
  return new THREE.Matrix4().makeTranslation(B0.x, B0.y, B0.z).multiply(R).multiply(new THREE.Matrix4().makeScale(s, s, s)).multiply(new THREE.Matrix4().makeTranslation(-A0.x, -A0.y, -A0.z));
}

/**
 * @param ator  personagem de criarLucasReal (precisa de ossos e reset()); deve estar em repouso, sem transformações no grupo
 * @returns { pecas: Map(nome->malha), cat: {orgao:{}, osso:[], dente:[], cartilagem:[]}, raiz }
 */
export async function encaixarAnatomia(ator, { url = URL_ANATOMIA } = {}) {
  const gltf = await new GLTFLoader().loadAsync(url);
  const raiz = gltf.scene; raiz.rotation.y = Math.PI; raiz.updateMatrixWorld(true);     // a anatomia olha para -z: vira para +z
  ator.reset(); ator.grupo.updateMatrixWorld(true);
  const O = ator.ossos, P = nome => O[nome].getWorldPosition(V());
  const pecas = new Map(), cat = { orgao: {}, osso: [], dente: [], cartilagem: [] }, grupos = {};
  raiz.traverse(o => { if (!o.isMesh) return; const [c, n] = o.name.split('__'); pecas.set(n, o);
    if (c === 'orgao') cat.orgao[n] = o; else cat[c]?.push(o);
    const [sg, lado] = segmento(n); const k = lado ? `${sg}_${lado}` : sg; (grupos[k] = grupos[k] || []).push(o); });
  const g = k => grupos[k] || [], Y = V(0, 1, 0), Z = V(0, 0, 1);
  const transf = {};
  // tronco e cabeça: centro dos quadris (topo dos fêmures) -> atlas, em pé; frente = +z
  const quadrilA = extremos(g('coxa_l'), Y).max.add(extremos(g('coxa_r'), Y).max).multiplyScalar(0.5);
  const atlas = centro([pecas.get('atlas')]);
  const quadrilB = P('thigh_l').add(P('thigh_r')).multiplyScalar(0.5);
  transf.tronco = similaridade(quadrilA, atlas, Z, quadrilB, P('head'), Z);
  for (const s of ['l', 'r']) {
    const fem = extremos(g('coxa_' + s), Y), tib = extremos(g('perna_' + s), Y);
    transf['coxa_' + s] = similaridade(fem.max, fem.min, Z, P('thigh_' + s), P('calf_' + s), Z);
    transf['perna_' + s] = similaridade(tib.max, tib.min, Z, P('calf_' + s), P('foot_' + s), Z);
    const peA0 = centro(g('pe_' + s).filter(m => /talus/.test(m.name))), peA1 = centro(g('pe_' + s).filter(m => /metatarsal/.test(m.name)));
    transf['pe_' + s] = similaridade(peA0, peA1, Y, P('foot_' + s), P('foot_' + s).lerp(P('ball_' + s), 0.62), Y);      // centro do metatarso fica no MEIO do pé, não na ponta
    const hum = extremos(g('braco_' + s), Y), rad = extremos(g('antebraco_' + s), Y);
    const sec = P('thumb_01_' + s).sub(P('pinky_01_' + s));
    transf['braco_' + s] = similaridade(hum.max, hum.min, Z, P('upperarm_' + s), P('lowerarm_' + s), Z);
    transf['antebraco_' + s] = similaridade(rad.max, rad.min, Z, P('lowerarm_' + s), P('hand_' + s), Z);
    const mc = n => centro(g('mao_' + s).filter(m => m.name.includes(n)));
    const carpo = centro(g('mao_' + s).filter(m => /capitate|lunate|scaphoid|hamate/.test(m.name)));
    transf['mao_' + s] = similaridade(carpo, mc('third_metacarpal'), mc('first_metacarpal').sub(mc('fifth_metacarpal')), P('hand_' + s), P('hand_' + s).lerp(P('middle_01_' + s), 0.60), sec);      // centro do metacarpo fica no MEIO da palma (com a ponta, a mão saía do dobro)
  }
  const ossoDe = { coxa: 'thigh', perna: 'calf', pe: 'foot', braco: 'upperarm', antebraco: 'lowerarm', mao: 'hand' };
  for (const [k, lista] of Object.entries(grupos)) {
    const M = transf[k] || transf.tronco;
    for (const m of lista) {
      m.updateMatrixWorld(true);
      m.matrix.copy(M.clone().multiply(m.matrixWorld)); m.matrix.decompose(m.position, m.quaternion, m.scale);
      m.parent.remove(m); ator.grupo.add(m); m.updateMatrixWorld(true);
      const [sg, lado] = k.split('_'); const alvo = lado ? `${ossoDe[sg]}_${lado}` : ossoDoTronco(m.name.split('__')[1]);
      O[alvo].attach(m);
      m.userData.osso = alvo; m.castShadow = true; m.receiveShadow = true;
    }
  }
  return { pecas, cat, grupos };
}
