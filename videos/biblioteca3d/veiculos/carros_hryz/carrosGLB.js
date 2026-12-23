// CARROS HRYZ DO BLENDER no Three.js: esportivo, formula, formula_pista, suv e jipe (.glb desta pasta, feitos por gerar.sh).
// Devolve a mesma API do kit de veículos (rodar, esterco, farois, freio, re, seta) e mais ocupado(bool): mostra o piloto nos Fórmulas.
// Nós do GLB: pintura, pecas, vidro, cromo, farol, freio, re, setaE, setaD, neon, piloto, rodaDE/DD (dianteiras) e rodaTE/TD.
import * as THREE from 'three';
import * as K from '../kit/kit.js';

export const MEDIDAS = {
  esportivo: { L: 4.55, W: 1.96, H: 1.24 }, formula: { L: 5.5, W: 2.0, H: 1.0 }, formula_pista: { L: 5.0, W: 1.7, H: 1.02 },
  suv: { L: 5.05, W: 2.0, H: 1.87 }, jipe: { L: 4.55, W: 2.0, H: 2.29 },
};
const LUZ = { farol: 'farol', freio: 'freio', re: 're', setaE: 'setaE', setaD: 'setaD' };

/** os GLB são guardados em 8/16 bits; o jogo junta malhas mexendo nos vértices, então tudo volta para decimais */
const LE = ['getX', 'getY', 'getZ', 'getW'].map(n => function (i) { return this[n](i); });          // lê já convertido (r160 não tem getComponent nos intercalados)
function abrirBits(geo) {
  for (const [n, a] of Object.entries(geo.attributes)) {
    if (a.array instanceof Float32Array && !a.isInterleavedBufferAttribute) continue;
    const f = new Float32Array(a.count * a.itemSize);
    for (let i = 0; i < a.count; i++) for (let k = 0; k < a.itemSize; k++) f[i * a.itemSize + k] = LE[k].call(a, i);
    geo.setAttribute(n, new THREE.BufferAttribute(f, a.itemSize));
  }
}
export function preparar(cena) { const feitas = new Set(); cena.traverse(m => { if (m.isMesh && !feitas.has(m.geometry)) { feitas.add(m.geometry); abrirBits(m.geometry); } }); return cena; }

export function criar(cena, nome) {
  const G = new THREE.Group(); G.name = `carro-${nome}`; const raiz = cena.clone(true); G.add(raiz); G.updateMatrixWorld(true);
  const luzes = { farol: [], freio: [], re: [], setaE: [], setaD: [], posicao: [] }, piloto = raiz.getObjectByName('piloto'), clones = new Map();
  raiz.traverse(m => {
    if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; const k = LUZ[m.material.name];
    if (!k && m.material.name !== 'neon') return;
    if (!clones.has(m.material)) {                                                 // cada carro com as suas lâmpadas
      const mt = m.material.clone(); mt.userData.dinamico = true; clones.set(m.material, mt);
      if (k) { mt.emissiveIntensity = 0; luzes[k].push(mt); if (k === 'farol' || k === 'freio') luzes.posicao.push(mt); } else mt.emissiveIntensity = 0.9;
    }
    m.material = clones.get(m.material); m.castShadow = false;
  });
  // rodas: pivô (esterça) > giro (roda no eixo X); as da direita já vêm viradas meia-volta
  const rodas = []; let R = 0.35;
  for (const n of ['rodaDE', 'rodaDD', 'rodaTE', 'rodaTD']) {
    const r = raiz.getObjectByName(n), pivo = new THREE.Group(), giro = new THREE.Group(), p = r.getWorldPosition(new THREE.Vector3()); R = p.y;
    pivo.position.copy(p); G.add(pivo); pivo.add(giro); G.updateMatrixWorld(true); giro.attach(r); rodas.push({ pivo, giro, d: n[4] === 'D', x: p.x, z: p.z });
  }
  if (piloto) { const g = new THREE.Group(); g.name = 'piloto-grupo'; G.add(g); g.attach(piloto); g.visible = false; }
  const sc = K.sombraChao(MEDIDAS[nome].L, MEDIDAS[nome].W * 0.95); sc.name = 'sombraChao'; G.add(sc);
  return K.api(G, { ...MEDIDAS[nome], R, luzes, rodas, extra: { ocupado(v) { const g = G.getObjectByName('piloto-grupo'); if (g) g.visible = v; } } });
}
