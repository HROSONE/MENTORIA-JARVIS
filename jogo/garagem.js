// Garagem: o que os pontos e as estrelas da campanha liberam. Nada é gasto: chegou na meta, liberou.
//   Neon (pontos): luz embaixo de qualquer veículo.   Rastro (estrelas): faixa de energia atrás do personagem ou do carro em velocidade.
import * as THREE from 'three';

export const NEONS = [
  { id: 'nenhum', nome: 'Sem neon', cor: null, pontos: 0 }, { id: 'azul', nome: 'Azul HRYZ', cor: 0x38bdf8, pontos: 500 }, { id: 'verde', nome: 'Verde', cor: 0x4ade80, pontos: 1500 },
  { id: 'rosa', nome: 'Rosa', cor: 0xf472b6, pontos: 3000 }, { id: 'ouro', nome: 'Ouro', cor: 0xfacc15, pontos: 6000 }, { id: 'arco', nome: 'Arco-íris', cor: 'arco', pontos: 12000 },
];
export const RASTROS = [
  { id: 'nenhum', nome: 'Sem rastro', cor: null, estrelas: 0 }, { id: 'azul', nome: 'Raio azul', cor: 0x38bdf8, estrelas: 2 }, { id: 'fogo', nome: 'Fogo', cor: 0xfb923c, estrelas: 5 },
  { id: 'verde', nome: 'Plasma', cor: 0x4ade80, estrelas: 9 }, { id: 'arco', nome: 'Arco-íris', cor: 'arco', estrelas: 14 },
];
const CHAVE = 'hryz_garagem_v1', N = 22;
export const liberado = (o, pontos, estrelas) => (o.pontos !== undefined ? pontos >= o.pontos : estrelas >= o.estrelas);

export class Garagem {
  /** ctx: { scene, armazem, pontos(), estrelas(), toast } */
  constructor(ctx) {
    this.c = ctx; this.sel = { neon: 'nenhum', rastro: 'nenhum' }; try { Object.assign(this.sel, JSON.parse(ctx.armazem?.getItem(CHAVE) || '{}')); } catch (_) { /* padrão */ }
    const c = document.createElement('canvas'); c.width = c.height = 64; const q = c.getContext('2d'), g = q.createRadialGradient(32, 32, 6, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(0.55, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); q.fillStyle = g; q.fillRect(0, 0, 64, 64);
    this.neon = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -3 })); this.neon.visible = false;
    // rastro: uma fita vertical de N pontos (um desenho só)
    this.p = Array.from({ length: N }, () => new THREE.Vector3()); this.cheio = 0; const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 6), 3)); const cor = new Float32Array(N * 8); for (let i = 0; i < N; i++) for (const k of [0, 1]) cor.set([1, 1, 1, Math.pow(1 - i / (N - 1), 1.6) * (k ? 0.75 : 0.3)], (i * 2 + k) * 4); geo.setAttribute('color', new THREE.BufferAttribute(cor, 4)); const ind = []; for (let i = 0; i < N - 1; i++) { const a = i * 2; ind.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } geo.setIndex(ind);
    this.fita = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false })); this.fita.frustumCulled = false; this.fita.visible = false; ctx.scene.add(this.neon, this.fita); this._cor = new THREE.Color();
    this.visto = null;
  }
  escolher(tipo, id) { const l = tipo === 'neon' ? NEONS : RASTROS, o = l.find(x => x.id === id); if (!o || !liberado(o, this.c.pontos(), this.c.estrelas())) return false; this.sel[tipo] = id; try { this.c.armazem?.setItem(CHAVE, JSON.stringify(this.sel)); } catch (_) { /* fica só nesta partida */ } return true; }
  _corDe(lista, id, t) { const o = lista.find(x => x.id === id); if (!o?.cor) return null; return o.cor === 'arco' ? this._cor.setHSL((t * 0.25) % 1, 0.95, 0.6) : this._cor.setHex(o.cor); }
  /** avisa quando a pontuação libera algo novo */
  conferir() {
    const p = this.c.pontos(), e = this.c.estrelas(), n = [...NEONS, ...RASTROS].filter(o => liberado(o, p, e)).length;
    if (this.visto !== null && n > this.visto) this.c.toast?.('🔓 Novidade liberada! Veja em Menu > Garagem.'); this.visto = n;
  }
  /** j: { x, y, z, vel, veiculo, ativo } */
  atualizar(dt, t, j) {
    const v = j.veiculo, cn = j.ativo && v ? this._corDe(NEONS, this.sel.neon, t) : null; this.neon.visible = !!cn;
    if (cn) { this.neon.material.color.copy(cn); const r = (v.raio || 1.6); this.neon.position.set(v.x, (v.y || 0) + 0.07, v.z); this.neon.rotation.y = v.ry; this.neon.scale.set(r * 2.3, 1, r * 3.6); }
    const cr = j.ativo && j.vel > 5 ? this._corDe(RASTROS, this.sel.rastro, t) : null; if (!cr) { this.fita.visible = false; this.cheio = 0; return; }
    if (!this.cheio) for (const p of this.p) p.set(j.x, j.y, j.z);
    this.cheio = 1; this.tr = (this.tr || 0) + dt; if (this.tr > 0.028) { this.tr = 0; const u = this.p.pop(); this.p.unshift(u); } this.p[0].set(j.x, j.y, j.z);
    const a = this.fita.geometry.attributes.position, h = v ? 0.55 : 1.25, b = v ? 0.25 : 0.2; this.p.forEach((p, i) => { a.setXYZ(i * 2, p.x, p.y + b, p.z); a.setXYZ(i * 2 + 1, p.x, p.y + b + h, p.z); }); a.needsUpdate = true; this.fita.material.color.copy(cr); this.fita.visible = true;
  }
  html() {
    const p = this.c.pontos(), e = this.c.estrelas(); const it = (tipo, o) => { const ok = liberado(o, p, e), css = o.cor === 'arco' ? 'conic-gradient(#f87171,#facc15,#4ade80,#38bdf8,#c084fc,#f87171)' : o.cor ? '#' + o.cor.toString(16).padStart(6, '0') : 'rgba(255,255,255,.12)'; return `<button type="button" class="ga-item${this.sel[tipo] === o.id ? ' ativo' : ''}" data-tipo="${tipo}" data-id="${o.id}"${ok ? '' : ' disabled'}><i style="background:${css}"></i><b>${o.nome}</b><small>${ok ? (this.sel[tipo] === o.id ? 'Em uso' : 'Liberado') : o.pontos !== undefined ? `${o.pontos.toLocaleString('pt-BR')} pontos` : `${o.estrelas} estrelas`}</small></button>`; };
    return `<p class="ga-saldo"><b>${p.toLocaleString('pt-BR')}</b> pontos e <b>${e}</b> estrelas. Nada é gasto: chegou na meta, liberou.</p><h4>Neon do veículo</h4><div class="ga-grade">${NEONS.map(o => it('neon', o)).join('')}</div><h4>Rastro de energia</h4><div class="ga-grade">${RASTROS.map(o => it('rastro', o)).join('')}</div>`;
  }
}
