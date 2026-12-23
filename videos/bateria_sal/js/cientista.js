// Cientista do "Bateria de sal grosso": corpo realista (MakeHuman, biblioteca3d/personagens/realistas/cientista.glb) + no Three.js:
// capuz branco de proteção, máscara facial inteira (visor espelhado escuro, vedação de borracha, dois filtros redondos e válvula) e
// luvas de nitrilo azuis (pintadas na própria pele das mãos pelos pesos dos ossos da mão e dos dedos). O rosto nunca aparece.
import * as THREE from 'three';
import { criarLucasReal, URL_REAL } from '../../lucas_poder/js/lucasreal.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const AZUL_LUVA = 0x3f7fe6;

const MAT = {
  borracha: new THREE.MeshStandardMaterial({ color: 0x15171b, roughness: 0.55, metalness: 0 }),
  borrachaClara: new THREE.MeshStandardMaterial({ color: 0x2a2e35, roughness: 0.5 }),
  visor: new THREE.MeshPhysicalMaterial({ color: 0x18232e, roughness: 0.03, metalness: 0.9, clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 2.6 }),
  filtro: new THREE.MeshStandardMaterial({ color: 0x9aa1a8, roughness: 0.45, metalness: 0.35 }),
  faixa: new THREE.MeshStandardMaterial({ color: 0xf2c218, roughness: 0.5 }),
  capuz: new THREE.MeshStandardMaterial({ color: 0xf5f6f8, roughness: 0.88 }),
  grade: new THREE.MeshStandardMaterial({ color: 0x3a3f47, roughness: 0.4, metalness: 0.6 }),
};

/** pinta a pele de azul-nitrilo onde o peso dos ossos da mão/dedos domina (atributo por vértice 'luva') */
function vestirLuvas(L) {
  const nomesMao = n => /^(hand|thumb|index|middle|ring|pinky)_/.test(n);
  for (const m of L.malhas) {
    if (m.material.name !== 'pele' || !m.isSkinnedMesh) continue;
    const ossos = m.skeleton.bones, ehMao = ossos.map(b => nomesMao(b.name) ? 1 : 0), ehAnte = ossos.map(b => /^lowerarm_/.test(b.name) ? 1 : 0);
    const si = m.geometry.attributes.skinIndex, sw = m.geometry.attributes.skinWeight, n = si.count, luva = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      let w = 0, wa = 0;
      for (let k = 0; k < 4; k++) { const b = si.getComponent(i, k), p = sw.getComponent(i, k); w += ehMao[b] * p; wa += ehAnte[b] * p; }
      luva[i] = Math.min(1, w * 1.6 + (w > 0.05 ? wa * 0.8 : 0));
    }
    m.geometry.setAttribute('luva', new THREE.BufferAttribute(luva, 1));
    const mat = m.material;
    mat.onBeforeCompile = sh => {
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float luva; varying float vLuva;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLuva = luva;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vLuva;')
        .replace('#include <color_fragment>', `#include <color_fragment>\nfloat kL = smoothstep(0.35, 0.6, vLuva); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(${new THREE.Color(AZUL_LUVA).toArray().map(x => x.toFixed(3)).join(',')}), kL);`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.36, kL);');
    };
    mat.customProgramCacheKey = () => 'luvaNitrilo';
    mat.needsUpdate = true;
  }
}

/** máscara facial inteira + capuz, montados num grupo que segue o osso da cabeça (frente = +z, cima = +y, origem no centro dos olhos) */
function criarMascara() {
  const g = new THREE.Group(); g.name = 'mascara';
  // capuz: casca branca em volta da cabeça e caindo sobre os ombros
  const capuz = new THREE.Mesh(new THREE.SphereGeometry(0.128, 48, 32), MAT.capuz); capuz.scale.set(1.0, 1.12, 1.05); capuz.position.set(0, 0.035, -0.035); g.add(capuz);
  // vedação de borracha (moldura em volta do rosto)
  const ved = new THREE.Mesh(new THREE.SphereGeometry(0.118, 48, 32, -Math.PI * 0.42, Math.PI * 0.84, Math.PI * 0.2, Math.PI * 0.62), MAT.borracha);
  ved.rotation.y = Math.PI / 2; ved.rotation.order = 'YXZ'; ved.scale.set(1.0, 1.1, 0.98); ved.position.set(0, -0.025, 0.012);
  ved.rotation.y = 0; ved.geometry.rotateY(Math.PI / 2); g.add(ved);
  // visor: casca curva grande, espelhada e escura (reflete o céu e o mar)
  const vis = new THREE.Mesh(new THREE.SphereGeometry(0.124, 64, 32, -Math.PI * 0.34, Math.PI * 0.68, Math.PI * 0.24, Math.PI * 0.4), MAT.visor);
  vis.geometry.rotateY(Math.PI / 2); vis.scale.set(1.0, 1.12, 1.0); vis.position.set(0, 0.0, 0.026); g.add(vis);
  // aro do visor
  const aro = new THREE.Mesh(new THREE.TorusGeometry(0.098, 0.007, 10, 72), MAT.borrachaClara); aro.scale.set(0.96, 0.86, 1); aro.position.set(0, 0.006, 0.112); aro.rotation.x = -0.12; g.add(aro);
  // focinho (parte de baixo) com válvula de exalação
  const foc = new THREE.Mesh(new THREE.SphereGeometry(0.06, 32, 20), MAT.borracha); foc.scale.set(1.15, 0.8, 0.9); foc.position.set(0, -0.085, 0.1); g.add(foc);
  const val = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.03, 0.03, 24), MAT.borrachaClara); val.rotation.x = Math.PI / 2 - 0.4; val.position.set(0, -0.1, 0.148); g.add(val);
  for (let i = -2; i <= 2; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.003, 0.004), MAT.grade); b.position.set(0, -0.1 + i * 0.0055, 0.163); b.rotation.x = -0.4; g.add(b); }
  // dois filtros redondos nas bochechas (corpo cinza, faixa amarela, tampa com furos)
  for (const s of [-1, 1]) {
    const f = new THREE.Group(); f.position.set(s * 0.083, -0.088, 0.085); f.rotation.set(0.35, s * 0.85, 0); g.add(f);
    const enc = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.026, 0.02, 24), MAT.borracha); enc.rotation.x = Math.PI / 2; f.add(enc);
    const corpo = new THREE.Mesh(new THREE.CylinderGeometry(0.046, 0.046, 0.038, 40), MAT.filtro); corpo.rotation.x = Math.PI / 2; corpo.position.z = 0.028; f.add(corpo);
    const fx = new THREE.Mesh(new THREE.CylinderGeometry(0.0465, 0.0465, 0.01, 40), MAT.faixa); fx.rotation.x = Math.PI / 2; fx.position.z = 0.035; f.add(fx);
    const tampa = new THREE.Mesh(new THREE.CylinderGeometry(0.044, 0.046, 0.006, 40), MAT.grade); tampa.rotation.x = Math.PI / 2; tampa.position.z = 0.049; f.add(tampa);
    for (let k = 0; k < 7; k++) { const a = k / 7 * Math.PI * 2, r = k ? 0.022 : 0; const fu = new THREE.Mesh(new THREE.CircleGeometry(0.0045, 12), MAT.borracha); fu.position.set(Math.cos(a) * r, Math.sin(a) * r, 0.0525); f.add(fu); }
  }
  // tiras da cabeça por cima do capuz
  for (const [y, rx] of [[0.06, -0.5], [-0.04, 0.25]]) { const t = new THREE.Mesh(new THREE.TorusGeometry(0.133, 0.006, 8, 64, Math.PI * 1.1), MAT.borracha); t.rotation.set(rx, Math.PI / 2, 0); t.rotation.order = 'YXZ'; t.position.set(0, y, -0.03); t.geometry.rotateZ(Math.PI * 0.95); g.add(t); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}

export async function criarCientista() {
  const L = await criarLucasReal({ url: URL_REAL('cientista') });
  for (const m of L.malhas) if (['cabelo', 'cilios', 'sobrancelha', 'olho'].includes(m.material.name)) m.visible = false;
  vestirLuvas(L);
  // centro dos olhos em repouso, no espaço do osso da cabeça
  L.reset(); L.grupo.updateMatrixWorld(true);
  const cab = L.ossos.head, olhoW = V(0, 0, 0), box = new THREE.Box3();
  for (const m of L.malhas) if (m.material.name === 'olho') { box.makeEmpty(); box.expandByObject(m, true); olhoW.copy(box.getCenter(V())); }
  if (olhoW.lengthSq() === 0) olhoW.copy(cab.getWorldPosition(V())).add(V(0, 0.09, 0.07));
  const mask = criarMascara();
  const suporte = new THREE.Group(); cab.add(suporte);
  const cabWQ = cab.getWorldQuaternion(new THREE.Quaternion()), cabWS = cab.getWorldScale(V());
  suporte.quaternion.copy(cabWQ).invert(); suporte.scale.set(1 / cabWS.x, 1 / cabWS.y, 1 / cabWS.z);
  suporte.position.copy(cab.worldToLocal(olhoW.clone()));
  suporte.add(mask); mask.position.set(0, 0, -0.035);
  L.mascara = mask; L.olhoRepouso = olhoW.clone();
  // gola do capuz: cobre o pescoço (presa ao osso do pescoço) e se abre sobre os ombros (presa ao alto do peito)
  const prenderOsso = (nome, obj, p) => { const b = L.ossos[nome], q = b.getWorldQuaternion(new THREE.Quaternion()), sc = b.getWorldScale(V()); const sup = new THREE.Group(); b.add(sup); sup.quaternion.copy(q).invert(); sup.scale.set(1 / sc.x, 1 / sc.y, 1 / sc.z); sup.position.copy(b.worldToLocal(p.clone())); sup.add(obj); return sup; };
  const pesc = L.ossos.neck_01.getWorldPosition(V()), peito = L.ossos.spine_03.getWorldPosition(V());
  const gola = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.078, 0.13, 32, 1, true), MAT.capuz); gola.material.side = THREE.DoubleSide; gola.castShadow = true;
  prenderOsso('neck_01', gola, pesc.clone().add(V(0, 0.045, -0.005)));
  const capa = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.2, 0.14, 40, 1, true), MAT.capuz); capa.castShadow = true;
  prenderOsso('spine_03', capa, V(peito.x, pesc.y - 0.035, peito.z + 0.005));
  /** ponto do visor no mundo (para a câmera mirar) */
  L.visorMundo = () => { L.grupo.updateMatrixWorld(true); return mask.localToWorld(V(0, 0.005, 0.13)); };
  /** prende um objeto à mão direita/esquerda: origem do objeto na palma; `ajuste` = {pos:[x,y,z] (osso), rot:[x,y,z] rad} */
  L.prenderNaMao = (obj, lado = 'r', { pos = [0, 0.09, 0.03], rot = [0, 0, 0], ordem = 'XYZ' } = {}) => {
    const h = L.ossos['hand_' + lado], hq = h.getWorldQuaternion(new THREE.Quaternion()), hs = h.getWorldScale(V());
    const sup = new THREE.Group(); h.add(sup); sup.quaternion.copy(hq).invert(); sup.scale.set(1 / hs.x, 1 / hs.y, 1 / hs.z);
    const piv = new THREE.Group(); sup.add(piv); piv.position.set(...pos); piv.rotation.order = ordem; piv.rotation.set(...rot); piv.add(obj); return piv;
  };
  return L;
}
