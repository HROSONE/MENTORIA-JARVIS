// Gesseiro do Short "A bazuca do drywall": o mesmo corpo realista do cientista (macacão branco descartável e luvas azuis),
// trocando a máscara química por capuz do macacão, boné azul, óculos de proteção escuros e máscara de poeira (PFF2).
import * as THREE from 'three';
import { criarCientista } from '../../bateria_sal/js/cientista.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const MAT = {
  capuz: new THREE.MeshStandardMaterial({ color: 0xf2f3f5, roughness: 0.9 }),
  bone: new THREE.MeshStandardMaterial({ color: 0x1f56b8, roughness: 0.7 }),
  oculos: new THREE.MeshPhysicalMaterial({ color: 0x1a2430, roughness: 0.05, metalness: 0.6, clearcoat: 1, transparent: true, opacity: 0.92, envMapIntensity: 2 }),
  armacao: new THREE.MeshStandardMaterial({ color: 0x23262b, roughness: 0.5 }),
  pff2: new THREE.MeshStandardMaterial({ color: 0xf7f7f2, roughness: 0.85 }),
  valvula: new THREE.MeshStandardMaterial({ color: 0xe8742a, roughness: 0.5 }),
  elastico: new THREE.MeshStandardMaterial({ color: 0x2b6fd6, roughness: 0.6 }),
};

function criarEquipamento() {
  const g = new THREE.Group();                                    // origem no centro dos olhos; frente = +z
  const capuz = new THREE.Mesh(new THREE.SphereGeometry(0.126, 48, 32), MAT.capuz); capuz.scale.set(1.04, 1.12, 1.1); capuz.position.set(0, 0.01, -0.05); g.add(capuz);
  // boné azul por cima do capuz (copa + aba)
  const copa = new THREE.Mesh(new THREE.SphereGeometry(0.134, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), MAT.bone); copa.scale.set(1.0, 0.78, 1.08); copa.position.set(0, 0.06, -0.045); g.add(copa);
  const aba = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.105, 0.008, 40, 1, false, -Math.PI / 2, Math.PI), MAT.bone); aba.scale.set(1.05, 1, 0.95); aba.position.set(0, 0.07, 0.05); aba.rotation.x = 0.1; g.add(aba);
  const botao = new THREE.Mesh(new THREE.SphereGeometry(0.01, 12, 8), MAT.bone); botao.position.set(0, 0.165, -0.045); g.add(botao);
  // óculos de proteção (lente curva escura e armação)
  const lente = new THREE.Mesh(new THREE.SphereGeometry(0.118, 48, 16, -Math.PI * 0.33, Math.PI * 0.66, Math.PI * 0.4, Math.PI * 0.16), MAT.oculos); lente.geometry.rotateY(Math.PI / 2); lente.position.set(0, 0.0, 0.0); g.add(lente);
  const arm = new THREE.Mesh(new THREE.TorusGeometry(0.117, 0.005, 8, 64, Math.PI * 0.7), MAT.armacao); arm.rotation.x = Math.PI / 2; arm.rotation.z = Math.PI * 0.15; arm.position.set(0, 0.022, -0.002); g.add(arm);
  const arm2 = arm.clone(); arm2.position.y = -0.024; g.add(arm2);
  // máscara PFF2 (concha branca) com válvula laranja e elásticos azuis
  const pff = new THREE.Mesh(new THREE.SphereGeometry(0.07, 32, 20, -Math.PI / 2, Math.PI, 0.2, Math.PI * 0.75), MAT.pff2); pff.geometry.rotateY(Math.PI / 2); pff.scale.set(1.0, 1.0, 0.75); pff.position.set(0, -0.075, 0.075); g.add(pff);
  const val = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.02, 0.012, 24), MAT.valvula); val.rotation.x = Math.PI / 2; val.position.set(0, -0.085, 0.13); g.add(val);
  for (const y of [-0.04, -0.11]) { const e = new THREE.Mesh(new THREE.TorusGeometry(0.122, 0.003, 6, 48, Math.PI * 1.1), MAT.elastico); e.rotation.x = Math.PI / 2; e.rotation.z = -Math.PI * 0.05 + Math.PI; e.position.set(0, y, -0.03); g.add(e); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}

export async function criarGesseiro() {
  const L = await criarCientista();
  const sup = L.mascara.parent; L.mascara.visible = false;
  // tira a capa larga do capuz químico (gola continua): no macacão de poeira o capuz é justo
  L.ossos.spine_03.traverse(o => { if (o.isMesh && o.geometry.type === 'CylinderGeometry' && o.geometry.parameters.radiusBottom > 0.15) o.visible = false; });
  const eq = criarEquipamento(); sup.add(eq); L.equipamento = eq;
  L.olhosMundo = () => { L.grupo.updateMatrixWorld(true); return eq.localToWorld(V(0, 0, 0.1)); };
  return L;
}
