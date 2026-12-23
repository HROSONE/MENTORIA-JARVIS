// Cidade viva: a hora passa sozinha (manhã, fim de tarde dourado, noite) e, no passeio livre, aparecem acontecimentos:
// trilha de moedas, entrega relâmpago e caixa surpresa de paraquedas. Tudo com poucos desenhos e sem luz nova.
import * as THREE from 'three';

export const DURACAO_DIA = 16 * 60;                 // um dia inteiro no jogo = 16 minutos
/** força do dourado (0..1): cresce até o pôr do sol e no amanhecer */
export function dourado(h) { const p = (c, l) => Math.max(0, 1 - Math.abs(h - c) / l); return Math.max(p(18, 1.9), p(6.4, 1.3)); }
export const noiteEm = h => h >= 19.2 || h < 5.8;

const NM = 14;
export class VidaUrbana {
  /** ctx: { scene, som, toast, pontos(n), ruas: Set 'gx,gz', tile } */
  constructor(ctx) {
    this.c = ctx; this.hora = 9.5; this.auto = true; this.prox = 35; this.ev = null; this.t = 0; this.ultimo = '';
    this.g = new THREE.Group(); this.g.name = 'eventos'; ctx.scene.add(this.g);
    this.moedas = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.62, 0.62, 0.13, 18).rotateX(Math.PI / 2), new THREE.MeshLambertMaterial({ color: 0xfacc15, emissive: 0xb45309, emissiveIntensity: 0.55 }), NM); this.moedas.frustumCulled = false; this.moedas.visible = false;
    const cx = document.createElement('canvas'); cx.width = cx.height = 128; const q = cx.getContext('2d'); q.fillStyle = '#c98d4f'; q.fillRect(0, 0, 128, 128); q.fillStyle = '#38bdf8'; q.fillRect(0, 50, 128, 28); q.fillStyle = '#06263a'; q.font = '900 26px system-ui'; q.textAlign = 'center'; q.fillText('HRYZ', 64, 73); const tx = new THREE.CanvasTexture(cx); tx.colorSpace = THREE.SRGBColorSpace;
    this.caixa = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.1, 1.1), new THREE.MeshLambertMaterial({ map: tx })); this.caixa.castShadow = true;
    this.para = new THREE.Mesh(new THREE.SphereGeometry(2.1, 14, 7, 0, Math.PI * 2, 0, Math.PI * 0.42), new THREE.MeshLambertMaterial({ color: 0x7dd3fc, side: THREE.DoubleSide })); this.para.position.y = 2.2; this.caixa.add(this.para);
    this.feixe = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 26, 18, 1, true), new THREE.MeshBasicMaterial({ color: 0xfacc15, transparent: true, opacity: 0.2, side: THREE.DoubleSide, depthWrite: false })); this.caixa.visible = this.feixe.visible = false;
    this.g.add(this.moedas, this.caixa, this.feixe); this._m = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(); this._p = new THREE.Vector3(); this._s = new THREE.Vector3();
    this.hud = document.createElement('div'); this.hud.id = 'hud-evento'; this.hud.className = 'oculto'; this.hud.innerHTML = '<b></b><span></span>'; document.body.appendChild(this.hud); this.elN = this.hud.querySelector('b'); this.elT = this.hud.querySelector('span');
  }
  passarHora(dt) { if (this.auto) this.hora = (this.hora + dt * 24 / DURACAO_DIA) % 24; }

  /** sorteia um ponto de rua entre dmin e dmax metros */
  _rua(x, z, dmin, dmax) { const T = this.c.tile, l = []; for (const k of this.c.ruas) { const [a, b] = k.split(',').map(Number), d = Math.hypot(a * T - x, b * T - z); if (d >= dmin && d <= dmax) l.push([a, b]); } if (!l.length) return null; const [a, b] = l[Math.floor(Math.random() * l.length)]; return { gx: a, gz: b, x: a * T, z: b * T }; }
  _trilha(j) {                                                                      // moedas em linha reta por ruas vizinhas
    const T = this.c.tile, r = this.c.ruas; for (let k = 0; k < 30; k++) { const o = this._rua(j.x, j.z, 14, 45); if (!o) return null; for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]].sort(() => Math.random() - 0.5)) { let n = 0; while (n < 6 && r.has((o.gx + dx * n) + ',' + (o.gz + dz * n))) n++; if (n >= 5) return Array.from({ length: NM }, (_, i) => ({ x: o.x + dx * T * (n - 1) * i / (NM - 1), z: o.z + dz * T * (n - 1) * i / (NM - 1), ok: false })); } } return null;
  }
  comecar(tipo, j) {
    this.encerrar();
    if (tipo === 'moedas') { const l = this._trilha(j); if (!l) return false; this.ev = { tipo, l, tempo: 40, n: 0, alvo: l[0] }; this.moedas.visible = true; this.c.toast?.('🪙 Trilha de moedas! Pegue todas antes do tempo.'); }
    else if (tipo === 'entrega') { const a = this._rua(j.x, j.z, 18, 60); if (!a) return false; const b = this._rua(a.x, a.z, 90, 220); if (!b) return false; this.ev = { tipo, a, b, fase: 0, tempo: 60, alvo: a }; this.caixa.visible = this.feixe.visible = true; this.para.visible = false; this.caixa.position.set(a.x, 0.7, a.z); this.c.toast?.('📦 Entrega relâmpago! Pegue o pacote.'); }
    else { const a = this._rua(j.x, j.z, 40, 110); if (!a) return false; this.ev = { tipo: 'caixa', a, y: 55, tempo: 60, alvo: a }; this.caixa.visible = this.feixe.visible = this.para.visible = true; this.caixa.position.set(a.x, 55, a.z); this.c.toast?.('🪂 Caixa surpresa caindo na cidade! Chegue até ela.'); }
    this.c.som?.tocarBeep?.(740, 0.12, 0.05); this.hud.classList.remove('oculto'); document.body.classList.add('com-evento'); this.ultimo = tipo; return true;
  }
  encerrar(msg) { if (msg) this.c.toast?.(msg); this.ev = null; this.moedas.visible = this.caixa.visible = this.feixe.visible = false; this.hud.classList.add('oculto'); document.body.classList.remove('com-evento'); this.prox = 55 + Math.random() * 45; }
  _premio(n, msg) { this.c.pontos?.(n); this.c.som?.tocarChimeFamilia?.(); this.encerrar(`${msg} +${n} pontos`); }

  /** j: { x, z, livre, noVeiculo } — livre = passeio sem missão nem cena */
  atualizar(dt, j) {
    this.t += dt; if (!j.livre) { if (this.ev) this.encerrar(); return; }
    if (!this.ev) { this.prox -= dt; if (this.prox <= 0) { const l = ['moedas', 'entrega', 'caixa'].filter(x => x !== this.ultimo); if (!this.comecar(l[Math.floor(Math.random() * l.length)], j)) this.prox = 20; } return; }
    const e = this.ev, r = j.noVeiculo ? 3.4 : 2; e.tempo -= dt; if (e.tempo <= 0) return this.encerrar('⏱️ O tempo acabou. Outro acontecimento aparece daqui a pouco.');
    if (e.tipo === 'moedas') {
      e.l.forEach((m, i) => { if (!m.ok && Math.hypot(m.x - j.x, m.z - j.z) < r) { m.ok = true; e.n++; this.c.pontos?.(10); this.c.som?.tocarBeep?.(620 + e.n * 45, 0.07, 0.05); } this._q.setFromEuler(this._e.set(0, this.t * 3 + i * 0.4, 0)); this._m.compose(this._p.set(m.x, 1.05, m.z), this._q, this._s.setScalar(m.ok ? 0 : 1)); this.moedas.setMatrixAt(i, this._m); }); this.moedas.instanceMatrix.needsUpdate = true;
      e.alvo = e.l.find(m => !m.ok) || e.alvo; this._hud('Moedas', `${e.n}/${NM}`, e.tempo); if (e.n >= NM) this._premio(100, '🪙 Trilha completa!');
    } else if (e.tipo === 'entrega') {
      this.caixa.rotation.y += dt; const d = Math.hypot(e.alvo.x - j.x, e.alvo.z - j.z); this.feixe.position.set(e.alvo.x, 13, e.alvo.z);
      if (e.fase === 0 && d < r + 1) { e.fase = 1; e.alvo = e.b; e.tempo = 22 + Math.hypot(e.b.x - j.x, e.b.z - j.z) / (j.noVeiculo ? 7 : 4.4); this.caixa.visible = false; this.c.som?.tocarBeep?.(880, 0.14, 0.06); this.c.toast?.('📦 Pacote na mão! Leve até o feixe dourado.'); }
      else if (e.fase === 1 && d < r + 1.6) return this._premio(200 + Math.round(e.tempo) * 5, '📦 Entrega feita!');
      this._hud(e.fase ? 'Entregar' : 'Pegar o pacote', `${Math.round(d)} m`, e.tempo);
    } else {
      e.y = Math.max(0.7, e.y - dt * 4.2); this.caixa.position.y = e.y; this.caixa.rotation.y += dt * 0.5; this.para.visible = e.y > 0.8; this.feixe.position.set(e.a.x, 13, e.a.z); const d = Math.hypot(e.a.x - j.x, e.a.z - j.z); if (d < r + 1 && e.y < 3) return this._premio(150 + Math.floor(Math.random() * 6) * 50, '🎁 Caixa surpresa aberta!'); this._hud('Caixa surpresa', `${Math.round(d)} m`, e.tempo);
    }
  }
  _hud(n, x, t) { const k = `${x} · ${Math.ceil(t)} s`; if (this._k === n + k) return; this._k = n + k; this.elN.textContent = n; this.elT.textContent = k; }
}
