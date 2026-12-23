// FASE DO OPERADOR: Construtor da HRYZ TOWER, em 4 etapas no canteiro de obras:
//   1. cavar a fundação (pá carregadeira)   2. levar a terra para o bota-fora   3. compactar o acesso (rolo vibrando)
//   4. empilhar os andares com o guindaste (um botão: soltar na hora certa)
// A torre pronta fica na cidade (salva no aparelho). O botão único da caçamba (F / 🚜) serve em qualquer máquina, dentro e fora da fase.
import * as THREE from 'three';

export const FUND = { x: 184, z: -14, lx: 14, lz: 10 }, BOTA = { x: 205, z: -9, r: 7 }, ACESSO = { x0: 172, z0: 1, nx: 5, nz: 5, c: 2.4 };
export const META_TERRA = 8, ANDARES = 8;
export const CRITERIOS_OBRA = ['Erguer a HRYZ TOWER', 'Precisão de 80% ou mais nos andares', 'Terminar em menos de 6 minutos'];
const CHAVE = 'hryz_torre_v1', MOD = { x: 9, y: 3.1, z: 7 };

/** poses de um botão: cada toque passa para a próxima (valores dos eixos da máquina) */
export const POSES = {
  carregadeira: [['Cavar', [-0.12, 0]], ['Levantar', [0.35, 0.7]], ['Despejar', [0.95, -0.85]]],
  retroescavadeira: [['Cavar', [-0.08, 0.05]], ['Levantar', [0.4, 0.6]], ['Despejar', [0.8, -0.85]]],
  escavadeira: [['Cavar', [-0.3, 0.15, 0.35]], ['Levantar', [0.25, 0.7, 1.5]], ['Despejar', [0.15, 0.35, -0.2]]],
  basculante: [['Descer caçamba', [0]], ['Despejar', [0.85]]],
  rolo: [['Desligar vibração', [0]], ['Vibrar', [1]]],
};
/** encaixe de um andar: o que sobra em cima do de baixo. Devolve { x, larg, precisao } ou null se caiu fora */
export function encaixar(baseX, baseL, x) {
  const e = Math.max(baseX - baseL / 2, x - baseL / 2), d = Math.min(baseX + baseL / 2, x + baseL / 2), l = d - e; if (l < 1.2) return null;
  const erro = Math.abs(x - baseX); if (erro < 0.22) return { x: baseX, larg: baseL, precisao: 1 };              // encaixe perfeito não corta nada
  return { x: (e + d) / 2, larg: l, precisao: l / baseL };
}

export class ControleMaquina {
  constructor(ctx) { this.c = ctx; this.alvos = null; this.i = {}; }
  proxima(v) { const p = POSES[v?.id]; if (!p) return null; return p[((this.i[v.id] ?? (p.length === 2 ? 0 : -1)) + 1) % p.length][0]; }
  acionar(v) { const p = POSES[v?.id]; if (!p) return false; const k = this.i[v.id] = ((this.i[v.id] ?? (p.length === 2 ? 0 : -1)) + 1) % p.length; this.alvos = { v, val: p[k][1], nome: p[k][0] }; this.c.som?.tocarBeep?.(300 + k * 90, 0.08, 0.04); return true; }
  /** leva os eixos até a pose, cada um na sua velocidade; mexer à mão num eixo cancela */
  atualizar(dt, v, manual) {
    const a = this.alvos; if (!a) return; if (manual || a.v !== v) { this.alvos = null; return; }
    let falta = false; a.val.forEach((alvo, i) => { const e = v.api.ferr.eixos[i], d = alvo - e.v; if (Math.abs(d) < 0.01) return; falta = true; const passo = e.vel * 1.5 * dt; v.api.ferr.definir(i, Math.abs(d) <= passo ? alvo : e.v + Math.sign(d) * passo); }); if (!falta) this.alvos = null;
  }
}

export class FaseObra {
  /** ctx: { scene, som, toast, onPontos, onConcluir, armazem, irPara(pos), veiculo(id), colisores, reindexar, tremer, efeito, aoEtapa(i) } */
  constructor(ctx) {
    this.c = ctx; this.ativa = false; this.g = new THREE.Group(); this.g.name = 'obra'; ctx.scene.add(this.g); this.marcador = { tipo: 'obra', x: FUND.x, z: FUND.z, feito: false, g: null };
    const tx = (cor, txt) => { const c = document.createElement('canvas'); c.width = 512; c.height = 512; const q = c.getContext('2d'); q.fillStyle = cor + '33'; q.fillRect(0, 0, 512, 512); q.strokeStyle = cor; q.lineWidth = 22; q.setLineDash([60, 34]); q.strokeRect(14, 14, 484, 484); q.fillStyle = '#ffffff'; q.font = '900 62px system-ui'; q.textAlign = 'center'; txt.split('\n').forEach((l, i, a) => q.fillText(l, 256, 256 + (i - (a.length - 1) / 2) * 72 + 20)); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
    const zona = (cor, txt, lx, lz, x, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(lx, lz).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tx(cor, txt), transparent: true, depthWrite: false, depthTest: true, polygonOffset: true, polygonOffsetFactor: -4 })); m.position.set(x, 0.12, z); m.visible = false; this.g.add(m); return m; };
    this.zFund = zona('#facc15', 'CAVAR\nAQUI', FUND.lx, FUND.lz, FUND.x, FUND.z); this.zBota = zona('#38bdf8', 'TERRA\nAQUI', BOTA.r * 2, BOTA.r * 2, BOTA.x, BOTA.z);
    const n = ACESSO.nx * ACESSO.nz; this.cel = new THREE.InstancedMesh(new THREE.PlaneGeometry(ACESSO.c - 0.12, ACESSO.c - 0.12).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, depthWrite: false }), n); this.cel.frustumCulled = false; this.cel.visible = false; this.g.add(this.cel);
    this.torre = new THREE.Group(); this.torre.position.set(FUND.x, 0, FUND.z); this.g.add(this.torre); this._materiais(); this._montarHud();
    // torre já construída numa partida anterior
    try { const s = JSON.parse(ctx.armazem?.getItem(CHAVE) || 'null'); if (Array.isArray(s) && s.length) { this._laje(); s.forEach((a, i) => this._andar(i, a[0], a[1])); this._topo(s[s.length - 1][0]); this._colisor(true); } } catch (_) { /* sem torre salva */ }
  }
  _materiais() {
    const c = document.createElement('canvas'); c.width = 256; c.height = 128; const q = c.getContext('2d'); q.fillStyle = '#dbe7f0'; q.fillRect(0, 0, 256, 128);
    for (let i = 0; i < 4; i++) { const g = q.createLinearGradient(0, 24, 0, 100); g.addColorStop(0, '#7cc4ee'); g.addColorStop(1, '#1b5f93'); q.fillStyle = g; q.fillRect(i * 64 + 6, 22, 52, 82); q.fillStyle = 'rgba(255,255,255,.35)'; q.fillRect(i * 64 + 10, 26, 10, 74); } q.fillStyle = '#38bdf8'; q.fillRect(0, 118, 256, 10);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; this.matFach = new THREE.MeshLambertMaterial({ map: t }); this.matConc = new THREE.MeshLambertMaterial({ color: 0xb9bfc4 }); this.matAco = new THREE.MeshLambertMaterial({ color: 0xf59e0b });
  }
  _mod(larg) { return new THREE.Mesh(new THREE.BoxGeometry(larg, MOD.y, MOD.z), [this.matFach, this.matFach, this.matConc, this.matConc, this.matFach, this.matFach]); }
  _laje() { const l = new THREE.Mesh(new THREE.BoxGeometry(FUND.lx - 1, 0.7, FUND.lz - 1), this.matConc); l.position.y = 0.1; l.receiveShadow = true; this.torre.add(l); return l; }
  _andar(i, x, larg) { const m = this._mod(larg); m.position.set(x, 0.45 + MOD.y * (i + 0.5), 0); m.castShadow = true; this.torre.add(m); return m; }
  _topo(x) {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 200; const q = c.getContext('2d'); q.fillStyle = '#062033'; q.fillRect(0, 0, 1024, 200); q.fillStyle = '#7dd3fc'; q.font = '900 128px system-ui'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText('HRYZ TOWER', 512, 106);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const y = 0.45 + MOD.y * ANDARES; for (const s of [1, -1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(8.4, 1.65), new THREE.MeshBasicMaterial({ map: t })); p.position.set(x, y + 1.0, s * 1.2); if (s < 0) p.rotation.y = Math.PI; this.torre.add(p); }
    const a = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.12, 6, 8), this.matAco); a.position.set(x, y + 4, 0); this.torre.add(a);
  }
  _colisor(on) { const k = this.c.colisores; if (!k) return; if (this.col) { const i = k.indexOf(this.col); if (i >= 0) k.splice(i, 1); this.col = null; } if (on) { this.col = { minX: FUND.x - 5.2, maxX: FUND.x + 5.2, minZ: FUND.z - 4, maxZ: FUND.z + 4 }; k.push(this.col); } this.c.reindexar?.(); }

  iniciar() {
    this.ativa = true; this.etapa = 0; this.t = 0; this.cavado = 0; this.levado = 0; this.feitas = new Set(); this.precisaPosicionar = true; this.torre.clear(); this._colisor(false); this.andares = []; this.fim = false; this.guin = null;
    this.zFund.visible = this.zBota.visible = true; this.cel.visible = false; this.marcador.feito = false; this.marcador.x = FUND.x; this.marcador.z = FUND.z; this.hud.classList.remove('oculto'); this._hud();
  }
  limpar() { this.ativa = false; this.zFund.visible = this.zBota.visible = this.cel.visible = false; if (this.guin) { this.g.remove(this.guin.g); this.guin = null; } this.hud.classList.add('oculto'); if (this.etapa === 3 && !this.fim) this.torre.clear(); document.body.classList.remove('em-guindaste'); }
  get controla() { return this.ativa && this.etapa === 3 && !!this.guin; }

  /** o jogo avisa quando uma caçamba tira ou solta terra */
  aoCavar(x, z, vol) { if (this.ativa && this.etapa === 0 && Math.abs(x - FUND.x) < FUND.lx / 2 + 1 && Math.abs(z - FUND.z) < FUND.lz / 2 + 1) { this.cavado = Math.min(META_TERRA, this.cavado + vol); this._checarTerra(); } }
  aoDespejar(x, z, vol) { if (this.ativa && this.etapa === 0 && Math.hypot(x - BOTA.x, z - BOTA.z) < BOTA.r + 1.5) { this.levado = Math.min(META_TERRA, this.levado + vol); this._checarTerra(); } }
  _checarTerra() { this._sujoHud = true; if (this.cavado >= META_TERRA * 0.98 && this.levado >= META_TERRA * 0.98) this._etapa(1); }
  _etapa(n) {
    this.etapa = n; this.c.som?.tocarChimeFamilia?.(); this.c.onPontos?.(200); this.c.aoEtapa?.(n === 3 ? 2 : n);
    if (n === 1) { this.zFund.visible = this.zBota.visible = false; this._laje(); this.cel.visible = true; this._pintarCel(); this.marcador.x = 208; this.marcador.z = 4; this.c.toast?.('Fundação concretada! Pegue o rolo e passe nas placas laranja.'); }
    if (n === 3) { this.cel.visible = false; this._guindaste(); this.c.toast?.('Guindaste pronto! Solte cada andar bem em cima do outro.'); }
    this._hud();
  }
  _pintarCel() { const m = new THREE.Matrix4(), c = new THREE.Color(); for (let i = 0; i < ACESSO.nx * ACESSO.nz; i++) { m.makeTranslation(ACESSO.x0 + (i % ACESSO.nx + 0.5) * ACESSO.c, 0.13, ACESSO.z0 + (Math.floor(i / ACESSO.nx) + 0.5) * ACESSO.c); this.cel.setMatrixAt(i, m); this.cel.setColorAt(i, c.set(this.feitas.has(i) ? 0x22c55e : 0xf97316)); } this.cel.instanceMatrix.needsUpdate = true; this.cel.instanceColor.needsUpdate = true; }

  _guindaste() {
    const g = new THREE.Group(); g.position.set(FUND.x, 0, FUND.z); const torre = new THREE.Mesh(new THREE.BoxGeometry(0.9, 40, 0.9), this.matAco); torre.position.set(-11, 20, -7); const lanca = new THREE.Mesh(new THREE.BoxGeometry(34, 0.8, 0.8), this.matAco); lanca.position.set(2, 39, -0); const lig = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 8), this.matAco); lig.position.set(-11, 39, -3.5);
    const cabo = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 6).translate(0, -0.5, 0), new THREE.MeshBasicMaterial({ color: 0x1f2937 })); const guia = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 1), new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.6, side: THREE.DoubleSide, depthWrite: false }));
    g.add(torre, lanca, lig, cabo, guia); this.g.add(g); this.guin = { g, cabo, guia, mod: null, cai: null, fase: 0, cortes: [] }; this.base = { x: 0, larg: MOD.x }; this.precisoes = []; this.falhas = 0; this.combo = 0; this._novoModulo(); this.btn.classList.remove('oculto'); document.body.classList.add('em-guindaste');
  }
  _novoModulo() { const u = this.guin, m = this._mod(this.base.larg); m.castShadow = true; u.g.add(m); u.mod = m; u.fase = Math.random() < 0.5 ? 0 : Math.PI; u.tm = 0; }
  soltar() {
    const u = this.guin; if (!this.controla || !u.mod || u.cai || u.tm < 0.35) return; u.cai = { m: u.mod, vy: 0, alvo: 0.45 + MOD.y * (this.andares.length + 0.5) }; u.mod = null; this.c.som?.tocarBeep?.(240, 0.08, 0.05);
  }
  _pousou(m) {
    const u = this.guin, n = this.andares.length, prim = n === 0, r = prim ? { x: m.position.x, larg: this.base.larg, precisao: 1 - Math.min(1, Math.abs(m.position.x) / 6) } : encaixar(this.base.x, this.base.larg, m.position.x); u.g.remove(m); m.geometry.dispose(); this.c.tremer?.(0.25); this.c.som?.tocarSoco?.(1);
    if (!r) { this.falhas++; this.combo = 0; this.precisoes.push(0); this.c.toast?.('Caiu fora! O guindaste traz outro.'); u.cortes.push({ m: this._solto(m.position.x, m.position.y, this.base.larg), vy: 0, vx: Math.sign(m.position.x - this.base.x) * 3 }); this._novoModulo(); this._hud(); return; }
    if (!prim && r.larg < this.base.larg) { const l = this.base.larg - r.larg, lado = Math.sign(m.position.x - this.base.x); u.cortes.push({ m: this._solto(r.x + lado * (r.larg / 2 + l / 2), m.position.y, l), vy: 0, vx: lado * 2 }); this.combo = 0; }
    else if (r.precisao >= 0.99) { this.combo++; this.c.onPontos?.(40 * this.combo); this.c.som?.tocarBeep?.(660 + 110 * Math.min(6, this.combo), 0.16, 0.07); this.c.toast?.(this.combo > 1 ? `Perfeito x${this.combo}!` : 'Encaixe perfeito!'); if (this.combo >= 2) r.larg = Math.min(MOD.x, r.larg + 0.7); }
    this.base = { x: r.x, larg: r.larg }; this.precisoes.push(r.precisao); this.andares.push([+r.x.toFixed(2), +r.larg.toFixed(2)]); this._andar(n, r.x, r.larg);
    if (this.andares.length >= ANDARES) this._terminar(); else this._novoModulo(); this._hud();
  }
  _solto(x, y, l) { const m = this._mod(Math.max(0.2, l)); m.position.set(x, y, 0); this.guin.g.add(m); return m; }
  get precisao() { return this.precisoes?.length ? this.precisoes.reduce((s, p) => s + p, 0) / this.precisoes.length : 1; }
  _terminar() { this._topo(this.base.x); this._colisor(true); this.fim = true; this.tFim = 0; this.btn.classList.add('oculto'); this._dica('HRYZ TOWER pronta!'); this.tempoFinal = this.t; this.marcador.feito = true; try { this.c.armazem?.setItem(CHAVE, JSON.stringify(this.andares)); } catch (_) { /* fica só nesta partida */ } this.c.som?.tocarChimeFamilia?.(); this.c.toast?.('🏙️ A HRYZ TOWER agora faz parte da cidade!'); this.c.aoEtapa?.(3); }

  /** câmera do guindaste (null = câmera normal) */
  camCena() {
    if (!this.controla) return null; const n = this.andares.length + (this.fim ? 0 : 1), y = 0.45 + n * MOD.y; this._cy = this._cy === undefined ? y : this._cy + (y - this._cy) * 0.06; const c = this._cy, a = this.fim ? this.tFim * 0.35 : 0, d = this.fim ? 34 : 27;
    return { p: new THREE.Vector3(FUND.x + Math.sin(a) * d, c + (this.fim ? 3 : 5.5), FUND.z + Math.cos(a) * d), a: new THREE.Vector3(FUND.x, c - (this.fim ? 6 : 0.5), FUND.z), fov: 48 };
  }
  interacao(jx, jz, noVeiculo) {
    if (!this.ativa) return null; if (this.etapa === 2 && !noVeiculo && Math.hypot(jx - (FUND.x - 11), jz - (FUND.z + 9)) < 6) return { texto: '[E] 🏗️ Operar o guindaste', fazer: () => this._etapa(3) }; return null;
  }
  atualizar(dt, j) {
    if (!this.ativa) return; this.t += dt;
    if (this.precisaPosicionar) { this.precisaPosicionar = false; this.c.irPara({ x: 188, z: 6, ry: 2.6 }); return; }
    const v = j.veiculo;
    if (this.etapa === 0) { const cheio = (v?.api?.cacambas?.[0]?.carga || 0) > 0.8, falta = this.cavado < META_TERRA; const p = !v ? this.c.veiculo('carregadeira') : (cheio || !falta ? BOTA : FUND); if (p) { this.marcador.x = p.x; this.marcador.z = p.z; } this._dica(!v ? 'Entre na pá carregadeira amarela' : cheio || !falta ? 'Leve a terra até a área azul e despeje' : 'Aperte CAVAR e ande para a frente na área amarela'); }
    else if (this.etapa === 1) {
      const rolo = v?.id === 'rolo'; const r = this.c.veiculo('rolo'); if (!rolo && r) { this.marcador.x = r.x; this.marcador.z = r.z; } else { this.marcador.x = ACESSO.x0 + 6; this.marcador.z = ACESSO.z0 + 6; }
      const vib = rolo && v.api.ferr.valor('vibracao') > 0.5; this._dica(!rolo ? 'Entre no rolo compactador' : vib ? 'Passe o rolo em todas as placas laranja' : 'Aperte VIBRAR para compactar');
      if (vib) { const fx = v.x + Math.sin(v.ry) * 1.6, fz = v.z + Math.cos(v.ry) * 1.6; let novo = false; for (const l of [-0.9, 0, 0.9]) { const px = fx + Math.cos(v.ry) * l, pz = fz - Math.sin(v.ry) * l, i = Math.floor((px - ACESSO.x0) / ACESSO.c), k = Math.floor((pz - ACESSO.z0) / ACESSO.c); if (i >= 0 && k >= 0 && i < ACESSO.nx && k < ACESSO.nz && !this.feitas.has(k * ACESSO.nx + i)) { this.feitas.add(k * ACESSO.nx + i); novo = true; } }
        if (novo) { this._pintarCel(); this._sujoHud = true; this.c.som?.tocarBeep?.(500 + this.feitas.size * 14, 0.05, 0.04); if (this.feitas.size >= ACESSO.nx * ACESSO.nz * 0.8) { this._etapa(2); this.cel.visible = false; this.marcador.x = FUND.x - 11; this.marcador.z = FUND.z + 9; this.c.toast?.('Acesso pronto! Desça do rolo e vá até o guindaste.'); } } }
    } else if (this.etapa === 2) this._dica(v ? 'Saia da máquina e vá até o guindaste' : 'Vá até a base do guindaste');
    else if (this.guin) this._atualizarGuindaste(dt);
    if (this._sujoHud || this.etapa === 3) { this._sujoHud = false; this._hud(); }
  }
  _atualizarGuindaste(dt) {
    const u = this.guin, n = this.andares.length, yT = 0.45 + MOD.y * (n + 0.5);
    if (this.fim) { this.tFim += dt; u.guia.visible = u.cabo.visible = false; if (this.tFim > 5.5) { const p = this.precisao; this.limpar(); this.c.onConcluir?.({ criterios: [true, p >= 0.8, this.tempoFinal <= 360], tempo: this.tempoFinal }); return; } }
    if (u.mod) { u.tm += dt; const w = 1.15 + n * 0.13, x = Math.sin(u.fase + u.tm * w) * 7.5; u.mod.position.set(x, yT + 4.6, 0); u.mod.rotation.z = Math.cos(u.fase + u.tm * w) * 0.05; u.cabo.position.set(x, 39, 0); u.cabo.scale.y = Math.max(0.1, 39 - (yT + 4.6 + MOD.y / 2)); u.guia.visible = true; u.guia.position.set(x, yT + 1.2, MOD.z / 2 + 0.05); u.guia.scale.y = 4; this._dica(`Andar ${n + 1} de ${ANDARES}: aperte SOLTAR quando estiver alinhado`); }
    if (u.cai) { u.guia.visible = false; u.cai.vy -= 22 * dt; const m = u.cai.m; m.rotation.z *= 0.9; m.position.y += u.cai.vy * dt; if (m.position.y <= u.cai.alvo) { m.position.y = u.cai.alvo; u.cai = null; this._pousou(m); } }
    for (const c of u.cortes) { c.vy -= 16 * dt; c.m.position.y += c.vy * dt; c.m.position.x += c.vx * dt; c.m.rotation.z -= c.vx * dt * 0.4; } u.cortes = u.cortes.filter(c => { if (c.m.position.y > -4) return true; u.g.remove(c.m); c.m.geometry.dispose(); return false; });
  }
  _montarHud() {
    const h = this.hud = document.createElement('div'); h.id = 'hud-obra'; h.className = 'oculto'; h.innerHTML = '<div class="ob-dica"></div><div class="ob-barras"><label>Cavar<i><u></u></i></label><label>Levar<i><u></u></i></label></div>'; document.body.appendChild(h); this.elDica = h.querySelector('.ob-dica'); this.elB = [...h.querySelectorAll('label')];
    const b = this.btn = document.createElement('button'); b.id = 'btn-soltar'; b.type = 'button'; b.textContent = 'SOLTAR'; b.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); this.soltar(); }); document.body.appendChild(b);
  }
  _dica(t) { if (this._d !== t) { this._d = t; this.elDica.textContent = t; } }
  _hud() {
    const b = (i, nome, k) => { const e = this.elB[i]; e.style.display = nome ? '' : 'none'; if (nome) { e.firstChild.textContent = nome; e.querySelector('u').style.width = `${Math.round(k * 100)}%`; } };
    if (this.etapa === 0) { b(0, 'Cavar', this.cavado / META_TERRA); b(1, 'Levar', this.levado / META_TERRA); } else if (this.etapa === 1) { b(0, 'Compactar', this.feitas.size / (ACESSO.nx * ACESSO.nz * 0.8)); b(1); } else if (this.etapa === 3) { b(0, 'Andares', this.andares.length / ANDARES); b(1, 'Precisão', this.precisao); } else { b(0); b(1); }
  }
}
