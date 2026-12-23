// FASE DO KAEL: a caçada ao Rei da Selva (chefe em 3 etapas). fases.js cria e chama; jogo.js entrega o T. rex (trexState).
// Leitura da luta: todo golpe avisa antes (faixa vermelha no chão, círculo ou pose) e desviar da investida deixa o T. rex
// cansado, com o ponto fraco aberto (dano quase 7x maior). Etapa 2 traz o pisão (pular a onda) e a etapa 3, pedras caindo.
import * as THREE from 'three';

export const HP_CHEFE = 3600;
export const CRITERIOS_CHEFE = ['Vencer o Rei da Selva', 'Levar no máximo 4 golpes', 'Vencer em menos de 3 minutos'];
const ARENA_R = 36, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const lim = (v, a, b) => Math.max(a, Math.min(b, v));

/** etapa (0, 1, 2) pela vida que resta */
export const etapaDe = hp => (hp > HP_CHEFE * 0.68 ? 0 : hp > HP_CHEFE * 0.34 ? 1 : 2);

export class ChefeTrex {
  /** ctx: { scene, som, toast, onPontos, onConcluir(r), trex() → trexState, garantirTrex(), selva, irPara(pos), ferir(n, motivo), empurrar(x, z, vy), efeito(tipo, p, v, vida, tam), tremer(k) } */
  constructor(ctx) {
    this.c = ctx; this.ativa = false; this.g = new THREE.Group(); this.g.name = 'chefeTrex'; this.g.visible = false; ctx.scene.add(this.g);
    const bas = (cor, op, extra = {}) => new THREE.MeshBasicMaterial({ color: cor, transparent: true, opacity: op, depthWrite: false, side: THREE.DoubleSide, fog: false, ...extra });
    // faixa da investida (setas), anel do pisão, círculos das pedras e o ponto fraco
    const c = document.createElement('canvas'); c.width = 256; c.height = 64; const q = c.getContext('2d');
    q.fillStyle = 'rgba(255,60,60,.38)'; q.fillRect(0, 0, 256, 64); q.fillStyle = 'rgba(255,235,220,.9)'; for (let i = 0; i < 4; i++) { q.beginPath(); q.moveTo(i * 64 + 14, 10); q.lineTo(i * 64 + 40, 32); q.lineTo(i * 64 + 14, 54); q.lineTo(i * 64 + 24, 32); q.fill(); }
    const tx = new THREE.CanvasTexture(c); tx.wrapS = THREE.RepeatWrapping; tx.colorSpace = THREE.SRGBColorSpace; this.texFaixa = tx;
    this.faixa = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2).translate(0.5, 0, 0), bas(0xffffff, 0.95, { map: tx }));
    this.onda = new THREE.Mesh(new THREE.RingGeometry(0.93, 1, 56).rotateX(-Math.PI / 2), bas(0xffa94d, 0.9));
    this.ondaAlta = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.9, 56, 1, true), bas(0xffd8a8, 0.45));
    this.g.add(this.faixa, this.onda, this.ondaAlta);
    const N = 7; this.pedras = Array.from({ length: N }, () => ({ t: 0, x: 0, z: 0, viva: false }));
    this.sombras = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 24).rotateX(-Math.PI / 2), bas(0xff3b3b, 0.5), N);
    this.rochas = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1.15, 0), new THREE.MeshLambertMaterial({ color: 0x8b7a66, flatShading: true }), N);
    this.sombras.frustumCulled = this.rochas.frustumCulled = false; this.g.add(this.sombras, this.rochas);
    const a = document.createElement('canvas'); a.width = a.height = 128; const k = a.getContext('2d');
    k.strokeStyle = '#fde047'; k.lineWidth = 11; k.beginPath(); k.arc(64, 64, 44, 0, 7); k.stroke(); k.lineWidth = 7; for (let i = 0; i < 4; i++) { k.beginPath(); k.moveTo(64 + Math.cos(i * 1.5708) * 26, 64 + Math.sin(i * 1.5708) * 26); k.lineTo(64 + Math.cos(i * 1.5708) * 60, 64 + Math.sin(i * 1.5708) * 60); k.stroke(); } k.fillStyle = '#fff7c2'; k.beginPath(); k.arc(64, 64, 11, 0, 7); k.fill();
    this.alvo = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(a), transparent: true, depthTest: false, depthWrite: false, fog: false })); this.alvo.renderOrder = 20; this.g.add(this.alvo);
    this.marcador = { tipo: 'chefe', x: ctx.selva.cx, z: ctx.selva.cz, feito: false, g: null };
    this._m = new THREE.Matrix4(); this._montarHud(); this._esconder();
  }
  _esconder() { this.faixa.visible = this.onda.visible = this.ondaAlta.visible = this.alvo.visible = false; this.pedras.forEach(p => { p.viva = false; }); this._desenharPedras(); }

  iniciar() {
    this.ativa = true; this.g.visible = true; this.hp = HP_CHEFE; this.etapa = 0; this.estado = 'espera'; this.te = 0; this.t = 0; this.tempo = 0; this.golpes = 0; this.venceu = false; this.ultimo = ''; this.precisaPosicionar = true; this.cegueira = 0; this.marcador.feito = false;
    this._esconder(); this.c.garantirTrex();
    const tr = this.c.trex(); tr.estado = 'patrulha'; tr.hp = 500; tr.x = this.c.selva.cx + 10; tr.z = this.c.selva.cz - 4; tr.rumo = Math.PI; tr.vel = 0;
  }
  limpar() { this.ativa = false; this.g.visible = false; this._esconder(); this.hud.classList.add('oculto'); const tr = this.c.trex(); if (tr.estado !== 'morto') { tr.estado = 'patrulha'; tr.hp = 500; } }
  get lutando() { return this.ativa && !['espera', 'fim', 'morto'].includes(this.estado); }
  /** onde renascer se o Kael desmaiar na luta: na entrada da clareira, com o chefe no começo da etapa */
  renascer() {
    this.hp = [HP_CHEFE, HP_CHEFE * 0.68, HP_CHEFE * 0.34][this.etapa]; this._trocar('rugindo'); this._esconder(); this._hud();
    return this.entrada();
  }
  entrada() { const s = this.c.selva; return { x: s.cx - 30, z: s.cz - 2, ry: Math.PI / 2 }; }

  /** dano nos golpes do jogador; no cansaço vale o triplo */
  dano(n) {
    if (!this.ativa || this.estado === 'morto' || this.estado === 'fim') return;
    if (this.estado === 'espera') this._comecar();
    const fraco = this.estado === 'cansado', d = fraco ? n * 3 : n * 0.45;
    this.hp = Math.max(0, this.hp - d); this.flash = 0.15; this._hud();
    if (fraco && this.t - (this._somF || 0) > 0.25) { this._somF = this.t; this.c.som?.tocarBeep?.(980, 0.07, 0.05); }
    if (this.hp <= 0) return this._morrer();
    const e = etapaDe(this.hp);
    if (e !== this.etapa) {
      this.etapa = e; this._esconder(); this._trocar('rugindo'); this.c.som?.tocarRugidoTrex?.(1); this.c.tremer?.(0.6);
      this.c.toast?.(e === 1 ? '🦖 Etapa 2: ele vai pisar forte! Pule a onda.' : '🦖 Etapa final: fúria! Fuja das sombras das pedras.');
      this.c.onPontos?.(150);
    }
  }
  _comecar() { this._trocar('rugindo'); this.hud.classList.remove('oculto'); this._hud(); this.c.som?.tocarRugidoTrex?.(1); this.c.tremer?.(0.5); this.c.toast?.('🦖 O Rei da Selva! Desvie da investida e ataque quando ele cansar.'); this.c.aoEtapa?.('selva'); }
  _trocar(e) { this.estado = e; this.te = 0; }
  _morrer() {
    this._trocar('morto'); this._esconder(); this._hud(); const tr = this.c.trex(); tr.estado = 'morto'; tr.tMorto = 0; tr.hp = 0; this.marcador.feito = true;
    this.c.som?.tocarRugidoTrex?.(0.8); this.c.tremer?.(0.8); this.c.aoEtapa?.('trex'); this.c.onPontos?.(600);
  }

  /** um quadro. j: { x, y, z, noVeiculo, vivo }. Escreve em trexState (x, z, rumo) e posa o bicho. */
  atualizar(dt, t, j) {
    const tr = this.c.trex(), s = this.c.selva; this.t += dt; this.te += dt; this.flash = Math.max(0, (this.flash || 0) - dt);
    if (this.precisaPosicionar) { this.precisaPosicionar = false; this.c.irPara(this.entrada()); return; }
    const dx = j.x - tr.x, dz = j.z - tr.z, dist = Math.hypot(dx, dz) || 1e-3, rumoJ = Math.atan2(dz, dx), furia = this.etapa === 2 ? 1.25 : this.etapa === 1 ? 1.1 : 1;
    let vel = 0, girar = 0, rugido = 0, mordida = 0, parado = 1, abaixa = 0, inclina = 0, olhar = true;
    if (this.lutando) this.tempo += dt;
    const longe = Math.hypot(j.x - s.cx, j.z - s.cz) > 75;
    switch (this.estado) {
      case 'espera':
        olhar = false; tr.patrulhaAng = (tr.patrulhaAng || 0) + dt * 0.1; vel = 0;
        if (dist < 26 && tr.carregado) this._comecar();
        break;
      case 'rugindo':
        rugido = Math.sin(Math.PI * lim(this.te / 1.5, 0, 1)); girar = 2.2; if (this.te > 1.5) this._trocar('persegue');
        break;
      case 'persegue': {
        parado = 0; vel = 7.2 * furia; girar = 2.3;
        const espera = [2.2, 1.7, 1.2][this.etapa];
        if (longe) { vel = 0; parado = 1; }
        else if (dist < 6.4) this._trocar('preMordida');
        else if (this.te > espera) {
          const op = ['investida']; if (this.etapa >= 1 && dist < 24) op.push('pisao', 'pisao'); if (this.etapa === 2) op.push('pedras');
          let a = op[Math.floor(Math.random() * op.length)]; if (a === this.ultimo && op.length > 1) a = op[(op.indexOf(a) + 1) % op.length] === a ? 'investida' : op[(op.indexOf(a) + 1) % op.length];
          this.ultimo = a; this._trocar(a === 'investida' ? 'miraInvestida' : a === 'pisao' ? 'prePisao' : 'prePedras');
          if (a === 'pedras') this.c.som?.tocarRugidoTrex?.(0.9);
        }
        break;
      }
      case 'miraInvestida': {                                                        // 1,0 s de aviso: a faixa acompanha e trava nos últimos 0,35 s
        const dur = 1.05 / furia; abaixa = 0.5 * lim(this.te / dur, 0, 1); rugido = 0.5; if (this.te < dur - 0.38) girar = 3.4;
        this.comp = 30; this.faixa.visible = true; this.faixa.position.set(tr.x, 0.14, tr.z); this.faixa.rotation.y = -tr.rumo; this.faixa.scale.set(this.comp, 1, 5.2); this.texFaixa.repeat.x = 2; this.texFaixa.offset.x -= dt * 2.4; this.faixa.material.opacity = 0.55 + 0.4 * Math.sin(this.t * 22);
        if (this.te > dur) { this.faixa.visible = false; this.acertou = false; this.corrido = 0; this._trocar('investida'); this.c.som?.tocarRugidoTrex?.(0.8); }
        break;
      }
      case 'investida': {
        parado = 0; vel = 19 * furia; inclina = 0.1; mordida = 0.5; this.corrido += vel * dt; tr.vel = vel;
        if (Math.random() < dt * 30) this.c.efeito?.('poeira', V(tr.x, 0.3, tr.z), V((Math.random() - 0.5) * 3, 1.4, (Math.random() - 0.5) * 3), 0.9, 1.2);
        if (!this.acertou && dist < 4.6) { this.acertou = true; this._golpe(26, 'investida do T. rex', dx / dist, dz / dist, 9); }
        const borda = Math.hypot(tr.x - s.cx, tr.z - s.cz) > ARENA_R - 1.5 && (tr.x - s.cx) * Math.cos(tr.rumo) + (tr.z - s.cz) * Math.sin(tr.rumo) > 0;
        if (this.corrido > this.comp || borda) { this.c.tremer?.(borda ? 0.6 : 0.25); if (this.acertou) this._trocar('rugindo'); else { this._trocar('cansado'); this.c.toast?.('🎯 Ele cansou! Ataque o ponto fraco!'); } }
        break;
      }
      case 'cansado': {
        const dur = [4.2, 3.7, 3.3][this.etapa]; abaixa = 0.75 * lim(this.te * 3, 0, 1); mordida = 0.25 + 0.2 * Math.sin(this.t * 5); olhar = false;
        this.alvo.visible = !!tr.inst; const os = tr.inst?.ossos; if (os) { (os.cabeca || os.peito).getWorldPosition(this.alvo.position); const k = 2.0 + 0.35 * Math.sin(this.t * 9); this.alvo.scale.set(k, k, 1); this.alvo.material.rotation = this.t * 1.5; }
        if (this.te > dur) { this.alvo.visible = false; this._trocar('rugindo'); }
        break;
      }
      case 'preMordida': girar = 2.6; mordida = lim(this.te / 0.5, 0, 1); rugido = 0.2; if (this.te > 0.55 / furia) { if (dist < 7.2) this._golpe(18, 'mordida do T. rex', dx / dist, dz / dist, 7); this._trocar('posMordida'); } break;
      case 'posMordida': mordida = lim(1 - this.te / 0.35, 0, 1); if (this.te > 0.9 / furia) this._trocar('persegue'); break;
      case 'prePisao': abaixa = -0.45 * Math.sin(Math.PI * lim(this.te / 0.85, 0, 1)); inclina = -0.22 * Math.sin(Math.PI * lim(this.te / 0.85, 0, 1)); rugido = 0.4; girar = 1; if (this.te > 0.85 / furia) { this.raio = 2; this.ondaHit = false; this.nOndas = this.etapa === 2 ? 2 : 1; this._bate(tr); this._trocar('pisao'); } break;
      case 'pisao': {
        const ant = this.raio; this.raio += 15 * dt; const op = lim(1.4 - this.raio / 26, 0, 1);
        this.onda.visible = this.ondaAlta.visible = true; this.onda.position.set(tr.x, 0.16, tr.z); this.onda.scale.set(this.raio, 1, this.raio); this.ondaAlta.position.set(tr.x, 0.45, tr.z); this.ondaAlta.scale.set(this.raio, 1, this.raio); this.onda.material.opacity = 0.9 * op; this.ondaAlta.material.opacity = 0.42 * op;
        if (!this.ondaHit && dist > ant - 0.5 && dist < this.raio + 0.5) { this.ondaHit = true; if ((j.y || 0) < 1.0) this._golpe(16, 'pisão do T. rex', dx / dist, dz / dist, 5); else { this.c.onPontos?.(20); this.c.som?.tocarBeep?.(760, 0.08, 0.05); } }
        if (this.raio > 27) { if (--this.nOndas > 0) { this.raio = 2; this.ondaHit = false; this._bate(tr); } else { this.onda.visible = this.ondaAlta.visible = false; this._trocar('persegue'); } }
        break;
      }
      case 'prePedras':
        rugido = Math.sin(Math.PI * lim(this.te / 1.3, 0, 1)); girar = 1;
        if (!this.pedras.some(p => p.viva)) this.pedras.forEach((p, i) => { const a = Math.random() * 6.28, r = i < 2 ? 1.5 * i : 3 + Math.random() * 11; p.x = j.x + Math.cos(a) * r; p.z = j.z + Math.sin(a) * r; p.t = -i * 0.13; p.viva = true; });
        if (this.te > 1.4) this._trocar('persegue');
        break;
      case 'morto': parado = 1; if (this.te > 3.2) { this._trocar('fim'); this.hud.classList.add('oculto'); this.venceu = true; this.c.onConcluir?.({ criterios: [true, this.golpes <= 4, this.tempo <= 180], tempo: this.tempo }); } break;
      default:
    }
    this._moverPedras(dt, j);
    if (this.estado === 'morto' || this.estado === 'fim') return 'morto';
    // movimento: gira para o jogador, anda para a frente e não sai da clareira nem entra na lagoa
    if (girar) { const d = Math.atan2(Math.sin(rumoJ - tr.rumo), Math.cos(rumoJ - tr.rumo)); tr.rumo += lim(d, -girar * dt, girar * dt); }
    tr.vel += (vel - tr.vel) * Math.min(1, dt * (this.estado === 'investida' ? 20 : 5));
    let nx = tr.x + Math.cos(tr.rumo) * tr.vel * dt, nz = tr.z + Math.sin(tr.rumo) * tr.vel * dt; const dc = Math.hypot(nx - s.cx, nz - s.cz); if (dc > ARENA_R) { nx = s.cx + (nx - s.cx) / dc * ARENA_R; nz = s.cz + (nz - s.cz) / dc * ARENA_R; }
    const dl = Math.hypot(nx - s.lagoX, nz - s.lagoZ), rl = s.lagoR + 2.5; if (dl < rl && dl > 0.01) { nx = s.lagoX + (nx - s.lagoX) / dl * rl; nz = s.lagoZ + (nz - s.lagoZ) / dl * rl; }
    tr.dist += Math.hypot(nx - tr.x, nz - tr.z); tr.x = nx; tr.z = nz;
    this.marcador.x = tr.x; this.marcador.z = tr.z;
    if (!tr.inst) return null;
    tr.inst.grupo.visible = true; tr.inst.grupo.position.set(tr.x, 0.05, tr.z); tr.inst.grupo.rotation.set(0, -tr.rumo, 0);
    tr.inst.posar({ dist: tr.dist, vel: tr.vel, olhar: olhar ? V(j.x, (j.y || 0) + 1.2, j.z) : null, rugido, mordida, parado, abaixa, inclina, t, bocaK: 0.72 });
    if (this.lutando) this.elAviso.textContent = { miraInvestida: 'SAIA DA FAIXA!', investida: 'SAIA DA FAIXA!', prePisao: 'PREPARE O PULO!', pisao: 'PULE A ONDA!', prePedras: 'OLHE AS SOMBRAS!', cansado: 'ATAQUE AGORA!', preMordida: 'AFASTE-SE!' }[this.estado] || '';
    this.hud.classList.toggle('fraco', this.estado === 'cansado');
    return 'ok';
  }
  _bate(tr) { this.c.tremer?.(0.7); this.c.som?.tocarSoco?.(3); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.28; this.c.efeito?.('poeira', V(tr.x + Math.cos(a) * 2, 0.3, tr.z + Math.sin(a) * 2), V(Math.cos(a) * 4, 1.2, Math.sin(a) * 4), 0.8, 0.9); } }
  _golpe(n, motivo, ux, uz, forca) { if (this.t < (this.imune || 0)) return; this.imune = this.t + 0.9; this.golpes++; this.c.ferir(n, motivo); this.c.empurrar(ux * forca, uz * forca, 4); this.c.tremer?.(0.5); this._hud(); }
  _moverPedras(dt, j) {
    let algo = false;
    for (const p of this.pedras) {
      if (!p.viva) continue; algo = true; const antes = p.t; p.t += dt;
      if (antes < 1.25 && p.t >= 1.25) { this.c.tremer?.(0.22); for (let i = 0; i < 4; i++) this.c.efeito?.('poeira', V(p.x, 0.3, p.z), V((Math.random() - 0.5) * 5, 2, (Math.random() - 0.5) * 5), 0.7, 0.8); const d = Math.hypot(j.x - p.x, j.z - p.z); if (d < 2.4) this._golpe(14, 'pedra', (j.x - p.x) / (d || 1), (j.z - p.z) / (d || 1), 3); }
      if (p.t > 2.2) p.viva = false;
    }
    if (algo || this._tinhaPedra) this._desenharPedras(); this._tinhaPedra = algo;
  }
  _desenharPedras() {
    this.pedras.forEach((p, i) => {
      const u = lim(p.t / 1.25, 0, 1), on = p.viva && p.t > 0;
      this._m.makeScale(on && p.t < 1.3 ? 2.2 * (0.35 + 0.65 * u) : 0, 1, on && p.t < 1.3 ? 2.2 * (0.35 + 0.65 * u) : 0).setPosition(p.x, 0.13 + i * 0.004, p.z); this.sombras.setMatrixAt(i, this._m);
      const y = on ? 26 * (1 - u * u) + 0.5 - Math.max(0, p.t - 1.7) * 3 : -9; this._m.makeRotationX(p.t * 4).setPosition(p.x, y, p.z); this.rochas.setMatrixAt(i, this._m);
    });
    this.sombras.instanceMatrix.needsUpdate = this.rochas.instanceMatrix.needsUpdate = true;
  }
  _montarHud() {
    const h = this.hud = document.createElement('div'); h.id = 'hud-chefe'; h.className = 'oculto';
    h.innerHTML = '<div class="ch-nome">REI DA SELVA<span></span></div><div class="ch-barra"><i></i><b></b><u style="left:34%"></u><u style="left:68%"></u></div><div class="ch-aviso"></div>';
    document.body.appendChild(h); this.elBarra = h.querySelector('i'); this.elAtraso = h.querySelector('b'); this.elSub = h.querySelector('span'); this.elAviso = h.querySelector('.ch-aviso');
  }
  _hud() { const k = (this.hp / HP_CHEFE * 100).toFixed(1) + '%'; this.elBarra.style.width = k; this.elAtraso.style.width = k; this.elSub.textContent = `Etapa ${this.etapa + 1} de 3`; }
}
