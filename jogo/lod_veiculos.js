// VERSÃO DE LONGE DOS VEÍCULOS: cada carro vira 1 desenho (2 à noite, com os faróis) de poucos milhares de triângulos quando está distante.
// A malha simples nasce do próprio modelo: os vértices que caem no mesmo cubinho viram um só. É feita depois que o jogo abre, um veículo por vez.
import * as THREE from 'three';
import { pintar } from './luz_pintada/luz_pintada.js';

const _c = new THREE.Color(), _b = new THREE.Color(), _v = new THREE.Vector3(), _n = new THREE.Vector3(), _m = new THREE.Matrix4(), _inv = new THREE.Matrix4(), _nm = new THREE.Matrix3();

/** junta as malhas de obj (no espaço de obj) numa só, com a cor do material em cada vértice. filtro(m) escolhe as malhas */
export function simplificar(obj, celula, filtro) {
  obj.updateMatrixWorld(true); _inv.copy(obj.matrixWorld).invert();
  const mapa = new Map(), pos = [], nor = [], cor = [], n = [], idx = []; let antes = 0;
  obj.traverse(m => {
    if (!m.isMesh || !m.geometry?.attributes.position || !filtro(m)) return;
    const mat = m.userData.matPbr || (Array.isArray(m.material) ? m.material[0] : m.material), g = m.geometry, P = g.attributes.position, N = g.attributes.normal, C = mat.vertexColors ? g.attributes.color : null;
    _m.multiplyMatrices(_inv, m.matrixWorld); _nm.getNormalMatrix(_m); _b.copy(mat.color || _b.set(0xffffff)); const de = new Int32Array(P.count);
    for (let i = 0; i < P.count; i++) {
      _v.fromBufferAttribute(P, i).applyMatrix4(_m); if (N) _n.fromBufferAttribute(N, i).applyMatrix3(_nm).normalize(); else _n.set(0, 1, 0);
      _c.copy(_b); if (C) { _c.r *= C.getX(i); _c.g *= C.getY(i); _c.b *= C.getZ(i); }
      const k = `${Math.round(_v.x / celula)},${Math.round(_v.y / celula)},${Math.round(_v.z / celula)},${Math.round(_c.r * 6)}${Math.round(_c.g * 6)}${Math.round(_c.b * 6)},${Math.round(_n.x)}${Math.round(_n.y)}${Math.round(_n.z)}`;
      let q = mapa.get(k); if (q === undefined) { q = n.length; mapa.set(k, q); n.push(0); pos.push(0, 0, 0); nor.push(0, 0, 0); cor.push(0, 0, 0); }
      n[q]++; pos[q * 3] += _v.x; pos[q * 3 + 1] += _v.y; pos[q * 3 + 2] += _v.z; nor[q * 3] += _n.x; nor[q * 3 + 1] += _n.y; nor[q * 3 + 2] += _n.z; cor[q * 3] += _c.r; cor[q * 3 + 1] += _c.g; cor[q * 3 + 2] += _c.b; de[i] = q;
    }
    const I = g.index, T = I ? I.count : P.count; antes += T / 3;
    for (let i = 0; i + 2 < T; i += 3) { const a = de[I ? I.getX(i) : i], b = de[I ? I.getX(i + 1) : i + 1], c = de[I ? I.getX(i + 2) : i + 2]; if (a !== b && b !== c && a !== c) idx.push(a, b, c); }
  });
  if (!idx.length) return null;
  for (let q = 0; q < n.length; q++) for (let k = 0; k < 3; k++) { pos[q * 3 + k] /= n[q]; cor[q * 3 + k] /= n[q]; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); geo.normalizeNormals(); geo.setAttribute('color', new THREE.Float32BufferAttribute(cor, 3)); geo.setIndex(idx); geo.computeBoundingSphere();
  return { geo, antes, depois: idx.length / 3 };
}

const MAT = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), MAT_LUZ = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide });
pintar(MAT);
const DIST = { leve: 19, medio: 27, alto: 38, ultra: 46 };

export class LodVeiculos {
  constructor(scene, veiculos) { this.scene = scene; this.veiculos = veiculos; this.fila = null; this.total = { antes: 0, depois: 0, ms: 0 }; }
  /** começa a montar as versões de longe, uma por vez, nas folgas do navegador */
  iniciar() {
    if (this.fila) return; this.fila = this.veiculos.filter(v => !v.apenasMarte);
    const passo = () => { const v = this.fila.shift(); if (!v) return; try { this._montar(v); } catch (e) { console.warn('versão de longe do veículo', v.id, e); } (window.requestIdleCallback || (f => setTimeout(f, 60)))(passo, { timeout: 900 }); };
    setTimeout(passo, 600);
  }
  /** monta todas de uma vez (testes) */
  montarTudo() { this.fila ??= []; for (const v of this.veiculos) if (!v.longe && !v.apenasMarte) this._montar(v); return this.total; }
  _montar(v) {
    if (v.longe || v.queimado) return; const t0 = performance.now(), dono = v.obj, farois = new Set(v.api?.lampadasFarol || []);
    const visivel = m => { for (let o = m; o && o !== dono; o = o.parent) if (!o.visible) return false; return true; };
    const solida = m => !(m.material.transparent && (m.material.opacity ?? 1) < 0.55) && m.name !== 'sombraChao' && !m.isInstancedMesh && visivel(m);
    const cel = v.moto ? 0.06 : (v.raio > 2.7 ? 0.15 : 0.105), corpo = simplificar(dono, cel, m => solida(m)); if (!corpo) return;
    const luz = farois.size ? simplificar(dono, 0.08, m => farois.has(m.material)) : null, G = new THREE.Group(); G.name = `longe-${v.id}`; G.matrixAutoUpdate = false; G.visible = false;
    const a = new THREE.Mesh(corpo.geo, MAT); a.receiveShadow = false; G.add(a); if (luz) { const cs = luz.geo.attributes.color; for (let i = 0; i < cs.count; i++) cs.setXYZ(i, 1, 0.96, 0.85); const b = new THREE.Mesh(luz.geo, MAT_LUZ); b.name = 'farois'; b.visible = false; b.scale.setScalar(1.004); G.add(b); }
    this.scene.add(G); v.longe = G; this.total.antes += corpo.antes; this.total.depois += corpo.depois; this.total.ms += performance.now() - t0;
  }
  esconder() { for (const v of this.veiculos) if (v.longe) v.longe.visible = false; }
  /** chamar logo depois de decidir v.obj.visible. zoom < 1 quando a luneta aproxima */
  escolher(v, usando, camX, camZ, qualidade, noite, zoom = 1) {
    MAT.color.setScalar(qualidade === 'leve' ? 1 : 0.7);                           // no modo com reflexo o carro de perto é mais escuro
    const L = v.longe; if (!L) return; const era = L.visible; L.visible = false;
    if (!v.obj.visible || usando || v.queimado || v.voando || v.sirene) return;
    const d = Math.hypot(v.x - camX, v.z - camZ) * zoom, lim = (DIST[qualidade] || 27) + (v.raio > 2.7 ? 6 : 0);
    if (d < (era ? lim * 0.92 : lim)) return;
    v.obj.visible = false; v.obj.updateMatrix(); L.matrix.copy(v.obj.matrix); L.matrixWorldNeedsUpdate = true; L.visible = true; const f = L.getObjectByName('farois'); if (f) f.visible = noite || v.farois;
  }
}
