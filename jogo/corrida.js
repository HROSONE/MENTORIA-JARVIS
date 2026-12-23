// FASE DO CIBER-HERÓI: Grande Prêmio Supersônico na Rodovia (fases.js cria e chama; ver FaseBombeiro para o mesmo padrão).
// Três provas seguidas contra 3 corredores de energia: Arrancada, Slalom (barreiras) e Supersônica (faixas turbo).
// A rodovia tem 940 m, pouco para 2.000 km/h: no fim da reta há um portal de dobra que devolve o corredor ao começo sem corte
// (jogador e câmera recuam os mesmos 940 m no mesmo quadro). O melhor tempo de cada prova vira um "fantasma" que corre junto.
// Durante a prova o herói acelera sozinho para a frente: o jogador só escolhe a faixa (A/D ou joystick), pula (Espaço) e freia (S).
import * as THREE from 'three';

export const PISTA = { x0: -1, x1: 25, z0: -235, z1: 705, y: 13 };       // pista suspensa sobre a rodovia (passa por cima dos postes, de 9,2 m)
export const COMPRIMENTO = PISTA.z1 - PISTA.z0;
export const PROVAS = [
  { id: 'arrancada', nome: 'Arrancada', voltas: 5, vmax: 555, dica: 'Aperte pular no VERDE: largada perfeita!', rival: 1.07 },
  { id: 'slalom', nome: 'Slalom de Energia', voltas: 3, vmax: 92, dica: 'Desvie das barreiras vermelhas e pule as amarelas', barreiras: true, rival: 0.955 },
  { id: 'supersonica', nome: 'Supersônica', voltas: 9, vmax: 640, dica: 'Pise nas faixas turbo e quebre a barreira do som', turbo: true, rival: 1.09 },
];
export const CRITERIOS_CORRIDA = ['Terminar as 3 provas', 'Vencer pelo menos 2 provas', 'Vencer as 3 provas'];
const CHAVE = 'hryz_corrida_v1';
const CORES = [0xf43f5e, 0xfacc15, 0x4ade80], NOMES = ['Rubra', 'Volt', 'Jade'];
const LAT_VEL = 17, RAIO_PE = 0.7;

/** gerador determinístico: as barreiras saem sempre iguais, então dá para aprender a pista */
function rng(sem) { return () => ((sem = (sem * 16807) % 2147483647) / 2147483647); }

/** barreiras do slalom: { s, tipo: 'muro'|'baixa', x0, x1 } em metros desde a largada (testado no Node) */
export function gerarBarreiras(voltas, semente = 77) {
  const r = rng(semente), out = []; let faixa = 1;
  for (let s = 170; s < voltas * COMPRIMENTO - 60; s += 78 + r() * 22) {
    if (r() < 0.24) { out.push({ s, tipo: 'baixa', x0: PISTA.x0, x1: PISTA.x1 }); continue; }
    // muro cobre tudo menos uma abertura de 8 m, sempre a no máximo ~1 faixa da anterior (dá tempo de chegar)
    faixa = Math.max(0, Math.min(3, faixa + (r() < 0.5 ? -1 : 1)));
    const c = PISTA.x0 + 4 + faixa * 6;
    out.push({ s, tipo: 'muro', x0: PISTA.x0, x1: c - 4 }, { s, tipo: 'muro', x0: c + 4, x1: PISTA.x1 });
  }
  return out.filter(b => b.x1 - b.x0 > 0.5);
}
/** velocidade seguinte de um corredor (m/s): a mesma curva do Ciber-Herói */
export function acelerar(v, dt, vmax) {
  const a = v < 55.5 ? 56 : 40 + 26 * Math.min(1, v / 555);
  return Math.min(vmax, v + a * dt);
}
/** posição do fantasma no tempo t (amostras a cada 0,1 s) */
export function posFantasma(am, t) {
  if (!am?.length) return null;
  const k = t * 10, i = Math.floor(k); if (i >= am.length - 1) return am[am.length - 1];
  return am[i] + (am[i + 1] - am[i]) * (k - i);
}
export const tempoCurto = s => `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, '0')}`;

export class FaseCorrida {
  /** ctx: { scene, som, toast, onPontos, onConcluir(r), criarCorredor(cor) → Promise<{obj, tocar, atualizar}>, tremer(k), armazem } */
  constructor(ctx) {
    this.c = ctx; this.ativa = false; this.grupo = new THREE.Group(); this.grupo.name = 'corrida'; ctx.scene.add(this.grupo);
    this.grupo.position.y = PISTA.y; this.estado = 'fora'; this.rivais = []; this.itens = []; this.t = 0;
    this._montarHud(); this._construir();
  }

  // ------------------------------------------------------------------------------------------------ cenário da prova
  _construir() {
    const add = o => { this.grupo.add(o); return o; };
    const bas = (cor, op = 1, extra = {}) => new THREE.MeshBasicMaterial({ color: cor, transparent: op < 1, opacity: op, fog: false, ...extra });
    // desenha uma textura em canvas que se repete
    const tela = (w, h, pinta, rep = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; pinta(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
    const hex = (q, x, y, r) => { q.beginPath(); for (let k = 0; k < 6; k++) q.lineTo(x + r * Math.cos(k * Math.PI / 3), y + r * Math.sin(k * Math.PI / 3)); q.closePath(); };
    // a pista: placas hexagonais de vidro escuro com linhas de energia acesas entre as raias (1 plano com textura repetida)
    const tp = tela(1024, 1024, (q, w, h) => {
      const g = q.createLinearGradient(0, 0, w, 0); g.addColorStop(0, '#0a3a66'); g.addColorStop(.5, '#071d38'); g.addColorStop(1, '#0a3a66'); q.fillStyle = g; q.fillRect(0, 0, w, h);
      const r = w / 24, dx = r * 1.5, dy = h / Math.round(h / (r * Math.sqrt(3))); let n = 7;
      for (let c = -1; c * dx < w + r; c++) for (let l = -1; l * dy < h + dy; l++) { n = (n * 73 + 41) % 997; const y = l * dy + (c & 1 ? dy / 2 : 0); hex(q, c * dx, y, r * .93); q.fillStyle = `rgba(${40 + n % 40},${130 + n % 70},220,${.05 + (n % 9) / 60})`; q.fill(); q.strokeStyle = 'rgba(125,211,252,.16)'; q.lineWidth = 2; q.stroke(); }
      for (const [x, forte] of [[0, 1], [w / 4, 0], [w / 2, 0], [w * .75, 0], [w, 1]]) { const lg = q.createLinearGradient(x - 34, 0, x + 34, 0); lg.addColorStop(0, 'rgba(56,189,248,0)'); lg.addColorStop(.5, 'rgba(56,189,248,.75)'); lg.addColorStop(1, 'rgba(56,189,248,0)'); q.fillStyle = lg; const hh = forte ? h : h * .55; q.fillRect(x - 34, 0, 68, hh); q.fillStyle = '#e6f8ff'; q.fillRect(x - 4, 0, 8, hh); }
    });
    const L = COMPRIMENTO + 500; tp.repeat.set(1, L / 30);
    const chao = add(new THREE.Mesh(new THREE.PlaneGeometry(30, L).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tp, fog: true }))); chao.position.set(12, -0.02, (PISTA.z0 + PISTA.z1) / 2);
    const saia = new THREE.MeshBasicMaterial({ color: 0x0ea5e9 });
    for (const px of [-3.2, 27.2]) { const b = add(new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.7, L), saia)); b.position.set(px, 0.1, chao.position.z); }
    // setas de energia que correm no chão e paredes de luz dos lados: a textura desliza com a velocidade de quem corre
    const ts = this.texSetas = tela(256, 256, (q, w, h) => { for (let k = 0; k < 2; k++) { const y = k * 128; const g = q.createLinearGradient(0, y, 0, y + 110); g.addColorStop(0, 'rgba(56,189,248,0)'); g.addColorStop(1, `rgba(${k ? '125,240,255' : '56,150,255'},.75)`); q.fillStyle = g; q.beginPath(); q.moveTo(w / 2, y); q.lineTo(w, y + 60); q.lineTo(w, y + 96); q.lineTo(w / 2, y + 36); q.lineTo(0, y + 96); q.lineTo(0, y + 60); q.fill(); } }); ts.repeat.set(4, L / 12);
    const luzOpc = { depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide };
    const setas = add(new THREE.Mesh(new THREE.PlaneGeometry(26, L).rotateX(-Math.PI / 2), bas(0xffffff, .2, { map: ts, ...luzOpc }))); setas.position.set(12, 0.03, chao.position.z);
    const tl = this.texParede = tela(512, 256, (q, w, h) => { const r = 32, dx = w / Math.round(w / (r * 1.5)); for (let c = 0; c <= w / dx; c++) for (let l = -1; l < 6; l++) { const y = l * r * 1.732 + (c & 1 ? r * .866 : 0); hex(q, c * dx, y, r * .94); q.strokeStyle = `rgba(125,225,255,${Math.max(0, y / h) * .9})`; q.lineWidth = 3; q.stroke(); q.fillStyle = `rgba(56,170,255,${Math.max(0, y / h) * .28})`; q.fill(); } q.fillStyle = 'rgba(190,240,255,.95)'; q.fillRect(0, h - 8, w, 8); }); tl.repeat.set(L / 11, 1);
    for (const px of [-3.2, 27.2]) { const m = add(new THREE.Mesh(new THREE.PlaneGeometry(L, 5.5).rotateY(Math.PI / 2), bas(0xffffff, .55, { map: tl, ...luzOpc }))); m.position.set(px, 3.2, chao.position.z); }
    // arcos de luz por cima da pista, a cada 94 m (1 desenho instanciado)
    const NA = Math.floor(COMPRIMENTO / 94) - 1, arcos = add(new THREE.InstancedMesh(new THREE.TorusGeometry(15.2, .26, 6, 40, Math.PI), bas(0xffffff), NA)), ma = new THREE.Matrix4(), ca = new THREE.Color(); arcos.frustumCulled = false;
    for (let i = 0; i < NA; i++) { ma.makeTranslation(12, 0, PISTA.z0 + 94 * (i + 1)); arcos.setMatrixAt(i, ma); arcos.setColorAt(i, ca.setHSL(.55 + .3 * (i / NA), 1, .66)); }
    // portais de dobra (largada/chegada e fim da reta): redemoinho que gira
    const redemoinho = tela(512, 512, (q, w) => { q.translate(w / 2, w / 2); for (let b = 0; b < 7; b++) { q.rotate(Math.PI * 2 / 7); for (let k = 0; k < 60; k++) { const a = k / 60 * 3.4, r = k / 60 * w * .5; q.fillStyle = `rgba(${90 + k * 2},${190 + k},255,${.5 * (1 - k / 70)})`; q.beginPath(); q.arc(Math.cos(a) * r, Math.sin(a) * r, 5 + k * .55, 0, 7); q.fill(); } } const g = q.createRadialGradient(0, 0, 0, 0, 0, w * .2); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(160,225,255,0)'); q.fillStyle = g; q.fillRect(-w / 2, -w / 2, w, w); }, false);
    this.portais = [];
    for (const [z, cor] of [[PISTA.z0, 0x38bdf8], [PISTA.z1, 0x38bdf8]]) {
      const g = new THREE.Group(); g.position.set(12, 0, z);
      const aro = new THREE.Mesh(new THREE.TorusGeometry(15.5, 0.5, 10, 48, Math.PI), bas(cor)); g.add(aro);
      const disco = new THREE.Mesh(new THREE.CircleGeometry(15.2, 40, 0, Math.PI), bas(0xffffff, 0.6, { map: redemoinho, ...luzOpc })); disco.geometry = new THREE.CircleGeometry(15.2, 56); g.add(disco);
      add(g); this.portais.push({ g, disco });
    }
    // pórtico de largada com a marca
    const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 128; const x = cv.getContext('2d');
    x.fillStyle = '#062033'; x.fillRect(0, 0, 1024, 128); x.fillStyle = '#38bdf8'; x.fillRect(0, 0, 1024, 8); x.fillRect(0, 120, 1024, 8);
    x.fillStyle = '#e0f2fe'; x.font = '900 66px system-ui, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('GP SUPERSÔNICO HRYZ', 512, 66);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const faixa = add(new THREE.Mesh(new THREE.PlaneGeometry(27, 3.4), new THREE.MeshBasicMaterial({ map: tex, fog: false }))); faixa.position.set(12, 9.2, PISTA.z0 + 34); faixa.rotation.y = Math.PI;
    for (const px of [-1.6, 25.6]) { const p = add(new THREE.Mesh(new THREE.BoxGeometry(0.6, 11, 0.6), bas(0x0ea5e9))); p.position.set(px, 5.5, PISTA.z0 + 34); }
    // guias luminosas dos dois lados: dão a sensação de velocidade (1 desenho instanciado)
    const N = Math.floor(COMPRIMENTO / 12), m4 = new THREE.Matrix4();
    this.guias = add(new THREE.InstancedMesh(new THREE.BoxGeometry(0.22, 1.1, 2.6), bas(0x7dd3fc), N * 2));
    for (let i = 0; i < N; i++) for (const l of [0, 1]) { m4.makeTranslation(l ? 27.2 : -3.2, 1.0, PISTA.z0 + i * 12); this.guias.setMatrixAt(i * 2 + l, m4); }
    this.guias.frustumCulled = false;
    const holo = (cor, claro) => tela(256, 128, (q, w, h) => { q.fillStyle = cor + '70'; q.fillRect(0, 0, w, h); q.fillStyle = cor + 'cc'; for (let k = -1; k < 5; k++) { q.beginPath(); q.moveTo(k * 64, h); q.lineTo(k * 64 + 32, h); q.lineTo(k * 64 + 82, 0); q.lineTo(k * 64 + 50, 0); q.fill(); } q.strokeStyle = claro; q.lineWidth = 10; q.strokeRect(5, 5, w - 10, h - 10); });
    // barreiras e faixas turbo: um conjunto de cada, remontado a cada volta
    this.muros = add(new THREE.InstancedMesh(new THREE.BoxGeometry(1, 3.4, 0.6), bas(0xffffff, 0.9, { depthWrite: false, map: holo('#ff2f5b', '#ffd0da') }), 40));
    this.baixas = add(new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.95, 0.6), bas(0xffffff, 0.95, { map: holo('#facc15', '#fff7cc') }), 12));
    this.turbos = add(new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), bas(0x22d3ee, 0.5, { depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }), 8));
    for (const m of [this.muros, this.baixas, this.turbos]) { m.frustumCulled = false; m.count = 0; }
    // rastros dos rivais e do fantasma
    this.geoRastro = new THREE.PlaneGeometry(0.75, 1).translate(0, 0.5, 0).rotateX(-Math.PI / 2);
    this.meuRastro = add(new THREE.Mesh(this.geoRastro, bas(0x38bdf8, 0.6, { depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }))); this.meuRastro.frustumCulled = false;
    this.grupo.visible = false;
  }

  async _carregarRivais() {
    if (this._promRivais) return this._promRivais;
    return (this._promRivais = (async () => {
      const cria = async (cor, op) => {
        let inst = null; try { inst = await this.c.criarCorredor(cor, op); } catch (e) { console.warn('rival', e); }
        const g = new THREE.Group(); if (inst) g.add(inst.obj);
        const r = new THREE.Mesh(this.geoRastro, new THREE.MeshBasicMaterial({ color: cor, transparent: true, opacity: op ?? 0.55, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false }));
        r.position.y = 0.9; g.add(r); g.visible = false; this.grupo.add(g);
        return { inst, g, rastro: r, s: 0, v: 0 };
      };
      const [a, b, c, f] = await Promise.all([...CORES.map(k => cria(k)), cria(0x7dd3fc, 0.3)]);
      this.rivais = [a, b, c]; this.rivais.forEach((r, i) => { r.nome = NOMES[i]; r.x = [3, 8, 21][i]; });
      this.fantasma = f; f.x = 14.5;
    })());
  }

  // ------------------------------------------------------------------------------------------------ andamento
  iniciar() {
    this.ativa = true; this.grupo.visible = true; this.resultados = []; this.t = 0; this._carregarRivais();
    try { this.salvo = JSON.parse(this.c.armazem?.getItem(CHAVE) || '{}'); } catch (_) { this.salvo = {}; }
    this._prepararProva(0);
  }
  limpar() {
    if (this.ativa && this.jog && this.jog.y > 5) { this.jog.y = 0.2; this.jog.yPico = 0.2; this.jog.vy = 0; this.jog.velCiber = 0; }
    this.ativa = false; this.estado = 'fora'; this.grupo.visible = false; this.hud.classList.add('oculto'); document.body.classList.remove('em-corrida');
  }
  get controla() { return this.ativa && ['intro', 'contagem', 'correndo', 'chegada'].includes(this.estado); }
  get altura() { return PISTA.y; }
  get corre() { return this.ativa && this.estado === 'correndo'; }

  _prepararProva(i) {
    const p = PROVAS[i]; this.i = i; this.prova = p; this.estado = 'intro'; this.te = 0; this.tp = 0; this.s = 0; this.volta = 0; this.am = []; this.bateu = 0; this.turboT = 0; this.largada = null; this._pos = 0;
    this.barreiras = p.barreiras ? gerarBarreiras(p.voltas) : [];
    this.faixasTurbo = p.turbo ? this._gerarTurbos(p.voltas) : [];
    this._montarVolta(0);
    this.precisaPosicionar = true;
    this.hud.classList.remove('oculto'); document.body.classList.add('em-corrida');
    this.elNome.textContent = `Prova ${i + 1} de 3 · ${p.nome}`; this.elDica.textContent = p.dica; this.elPos.textContent = '–'; this.elVolta.textContent = `Volta 1/${p.voltas}`; this.elTempo.textContent = '0:00.0';
    const rec = this.salvo[p.id]; this.elRec.textContent = rec ? `Recorde ${tempoCurto(rec.t)}` : 'Sem recorde ainda';
  }
  _gerarTurbos(voltas) {
    const r = rng(41), out = [];
    for (let s = 220; s < voltas * COMPRIMENTO - 200; s += 380 + r() * 160) out.push({ s, x: [3, 7, 11, 21.5][Math.floor(r() * 4)], L: 130, usado: false });
    return out;
  }
  _montarVolta(v) {
    const a = v * COMPRIMENTO, b = a + COMPRIMENTO, m4 = new THREE.Matrix4(), e = new THREE.Matrix4(); let nm = 0, nb = 0, nt = 0;
    for (const o of this.barreiras) {
      // desenha também o começo da volta seguinte para trás do portal? não precisa: nenhuma barreira fica a menos de 60 m dele
      if (o.s < a || o.s >= b) continue;
      e.makeScale(o.x1 - o.x0, 1, 1); m4.makeTranslation((o.x0 + o.x1) / 2, o.tipo === 'muro' ? 1.75 : 0.55, PISTA.z0 + o.s - a).multiply(e);
      if (o.tipo === 'muro' && nm < 40) this.muros.setMatrixAt(nm++, m4); else if (o.tipo === 'baixa' && nb < 12) this.baixas.setMatrixAt(nb++, m4);
    }
    for (const o of this.faixasTurbo) {
      if (o.s < a || o.s >= b || nt >= 8) continue;
      e.makeScale(6, 1, o.L); m4.makeTranslation(o.x, 0.12, PISTA.z0 + o.s - a + o.L / 2).multiply(e); this.turbos.setMatrixAt(nt++, m4);
    }
    this.muros.count = nm; this.baixas.count = nb; this.turbos.count = nt;
    this.muros.instanceMatrix.needsUpdate = this.baixas.instanceMatrix.needsUpdate = this.turbos.instanceMatrix.needsUpdate = true;
  }

  /** câmera da apresentação de cada prova (null = câmera normal) */
  camCena() {
    if (!this.ativa || this.estado !== 'intro') return null;
    const u = Math.min(1, this.te / 2.6), k = u * u * (3 - 2 * u);
    return { p: new THREE.Vector3(20 - 5 * k, PISTA.y + 1.3 + 0.5 * k, PISTA.z0 + 20 - 2 * k), a: new THREE.Vector3(9 + 3 * k, PISTA.y + 1.0, PISTA.z0 + 5), fov: 46 };
  }

  /**
   * um quadro. jog: objeto jogador do jogo. entrada: { lado (-1..1, + = direita na tela), freio, pulo }.
   * Devolve { teleZ } quando o corredor passa pelo portal (o jogo desloca a câmera junto).
   */
  atualizar(dt, jog, entrada) {
    if (!this.ativa) return null;
    this.t += dt; this.te += dt; this.jog = jog; const p = this.prova; let r = null;
    for (const q of this.portais) { q.disco.material.opacity = 0.5 + 0.14 * Math.sin(this.t * 5); q.disco.rotation.z -= dt * 1.1; }
    this.texSetas.offset.y -= dt * 1.4;
    if (this.precisaPosicionar) {
      this.precisaPosicionar = false; jog.x = 16; jog.z = PISTA.z0 + 6; jog.y = PISTA.y; jog.vy = 0; jog.noChao = true; jog.ry = 0; jog.velCiber = 0; jog.machQuebrado = false; jog.rolando = 0;
      this.s = 6; for (const q of this.rivais) { q.s = 6; q.v = 0; } if (this.fantasma) this.fantasma.s = 6;
      r = { posicionou: true };
    }
    if (this.estado === 'intro') { if (this.te > 2.6) { this.estado = 'contagem'; this.te = 0; this.num = 4; r = { posicionou: true }; } }
    else if (this.estado === 'contagem') {
      const n = 3 - Math.floor(this.te / 0.8);
      if (n !== this.num) {
        this.num = n; if (n > 0) { this._grande(String(n)); this.c.som?.tocarBeep?.(440, 0.12, 0.07); }
        else { this.estado = 'correndo'; this.te = 0; this.tp = 0; this._grande('JÁ!', true); this.c.som?.tocarBeep?.(880, 0.3, 0.09); jog.velCiber = 18; }
      }
      if (entrada.pulo && this.te < 2.3 && this.largada === null) { this.largada = 'queimou'; this.c.toast?.('Largada queimada! Espere o verde.'); }
    } else if (this.estado === 'correndo') r = this._correr(dt, jog, entrada) || r;
    else if (this.estado === 'chegada') {
      jog.velCiber = Math.max(0, jog.velCiber - 300 * dt);
      if (this.te > 3.4) { if (this.i < 2) this._prepararProva(this.i + 1); else this._fim(); }
    }
    this._moverRivais(dt, jog);
    const e = this.meuRastro; e.position.set(jog.x, jog.y - PISTA.y + 0.35, jog.z - 1.3); e.scale.set(0.8, 1, Math.min(30, 0.4 + jog.velCiber * 0.09)); e.visible = jog.velCiber > 12;
    e.material.color.setHex(this.turboT > 0 ? 0xfacc15 : (jog.velCiber > 343 ? 0xe0f2fe : 0x38bdf8));
    return r;
  }

  _correr(dt, jog, ent) {
    const p = this.prova; let r = null; this.tp += dt; this.bateu = Math.max(0, this.bateu - dt); this.turboT = Math.max(0, this.turboT - dt);
    if (this.largada === null && this.tp < 0.32 && ent.pulo) { this.largada = 'perfeita'; jog.velCiber = Math.max(jog.velCiber, 62); this.turboT = 0.6; this._grande('LARGADA PERFEITA!', true); this.c.onPontos?.(50); }
    const vmax = (p.vmax) * (this.turboT > 0 ? 1.15 : 1);
    if (ent.freio) jog.velCiber = Math.max(20, jog.velCiber - 170 * dt);
    else jog.velCiber = acelerar(Math.max(10, jog.velCiber), dt * (this.turboT > 0 ? 2.3 : 1), vmax);
    const antes = this.s; jog.x = Math.max(PISTA.x0, Math.min(PISTA.x1, jog.x - ent.lado * LAT_VEL * dt)); jog.ry = 0;
    this.s += jog.velCiber * dt;
    for (const b of this.barreiras) {
      if (b.s <= antes || b.s > this.s || b.batida) continue;
      const dentro = jog.x > b.x0 - RAIO_PE && jog.x < b.x1 + RAIO_PE;
      if (dentro && (b.tipo === 'muro' || jog.y < PISTA.y + 0.9)) { b.batida = true; jog.velCiber *= 0.35; this.bateu = 0.8; this.c.tremer?.(0.4); this.c.som?.tocarSoco?.(2); this.c.toast?.(b.tipo === 'muro' ? 'Bateu na barreira! Procure a abertura.' : 'Pule as barreiras amarelas!'); }
    }
    for (const f of this.faixasTurbo) {
      if (f.usado || this.s < f.s || antes > f.s + f.L || Math.abs(jog.x - f.x) > 3.3) continue;
      f.usado = true; this.turboT = 0.9; this.c.som?.tocarBeep?.(1200, 0.18, 0.06); this.c.onPontos?.(10);
    }
    while (this.am.length < this.tp * 10) this.am.push(Math.round(this.s));
    const v = Math.floor(this.s / COMPRIMENTO);
    if (v !== this.volta) {
      this.volta = v; r = { teleZ: -COMPRIMENTO };
      if (v < p.voltas) { this._montarVolta(v); this.c.som?.tocarBeep?.(620, 0.12, 0.05); }
      this.flash = 1;
    }
    jog.z = PISTA.z0 + this.s - this.volta * COMPRIMENTO;
    // colocação (o fantasma não conta)
    const pos = 1 + this.rivais.filter(q => q.s > this.s).length;
    if (pos !== this._pos) { this._pos = pos; this.elPos.textContent = `${pos}º`; this.elPos.dataset.pos = pos; }
    this._hudCorrida();
    if (this.s >= p.voltas * COMPRIMENTO) this._chegar(pos);
    return r;
  }

  _chegar(pos) {
    const p = this.prova, rec = this.salvo[p.id], novo = !rec || this.tp < rec.t;
    this.estado = 'chegada'; this.te = 0; this.resultados.push({ id: p.id, pos, tempo: this.tp });
    if (novo) { this.salvo[p.id] = { t: +this.tp.toFixed(2), am: this.am.slice(0, 1200) }; try { this.c.armazem?.setItem(CHAVE, JSON.stringify(this.salvo)); } catch (_) { /* sem espaço: fica sem fantasma */ } }
    this._grande(pos === 1 ? 'VITÓRIA!' : `${pos}º LUGAR`, pos === 1);
    this.elDica.textContent = `${tempoCurto(this.tp)}${novo ? ' · novo recorde!' : ` · recorde ${tempoCurto(rec.t)}`}`;
    this.c.onPontos?.([0, 200, 120, 60, 30][pos] || 30); this.c.som?.tocarChimeFamilia?.(); this.c.aoProva?.(this.resultados.length);
  }
  _fim() {
    const v = this.resultados.filter(r => r.pos === 1).length, tempo = this.resultados.reduce((s, r) => s + r.tempo, 0);
    this.limpar(); this.c.onConcluir?.({ criterios: [true, v >= 2, v >= 3], tempo });
  }

  _moverRivais(dt, jog) {
    const p = this.prova, correndo = this.estado === 'correndo' || this.estado === 'chegada';
    const base = this.volta * COMPRIMENTO;
    this.rivais.forEach((q, i) => {
      q.g.visible = true;
      if (correndo) {
        const hab = [1.015, 0.985, 0.94][i] * p.rival, dif = q.s - this.s;
        // elástico leve: quem dispara na frente segura um pouco, quem fica muito para trás aperta
        const el = dif > 110 ? 0.92 : (dif < -70 ? 1.09 : 1);
        q.v = Math.min(p.vmax * hab * el, acelerar(q.v, dt * hab * el, p.vmax));
        if (p.barreiras) q.v = Math.min(q.v, p.vmax * hab * el * (0.93 + 0.07 * Math.sin(this.tp * 0.7 + i * 2)));
        q.s += q.v * dt;
      }
      this._porCorredor(q, dt, base, this._abertura(q.s) ?? [3, 8, 21][i]);
    });
    const f = this.fantasma, rec = this.salvo?.[p.id];
    if (f) { const s = rec && correndo ? posFantasma(rec.am, this.tp) : null; f.g.visible = s !== null; if (s !== null) { f.v = Math.max(5, (s - f.s) / Math.max(dt, 1e-3)); f.s = s; this._porCorredor(f, dt, base, 14.5); } }
  }
  /** os rivais passam pelas aberturas: vão para o centro da próxima abertura */
  _abertura(s) {
    const m = this.barreiras.find(b => b.tipo === 'muro' && b.s > s - 2 && b.s < s + 75); if (!m) return null;
    return m.x0 === PISTA.x0 ? m.x1 + 4 : m.x0 - 4;
  }
  _porCorredor(q, dt, base, ax) {
    q.x += (Math.max(PISTA.x0, Math.min(PISTA.x1, ax)) - q.x) * Math.min(1, dt * 4);
    const d = q.s - base; q.g.position.set(q.x, 0, PISTA.z0 + d);
    q.g.visible = q.g.visible && d > -120 && d < COMPRIMENTO + 40;
    q.rastro.scale.set(1, 1, Math.min(26, 0.5 + q.v * 0.09)); q.rastro.visible = q.v > 12;
    if (q.inst && q.g.visible) { const parado = q.v < 1; if (q._parado !== parado) { q._parado = parado; q.inst.tocar(parado ? 'Parado' : 'Correr'); } q.inst.atualizar(dt * (parado ? 1 : 1 + Math.min(1.6, q.v / 160))); }
  }

  // ------------------------------------------------------------------------------------------------ painel
  _montarHud() {
    const h = this.hud = document.createElement('div'); h.id = 'hud-corrida'; h.className = 'oculto';
    h.innerHTML = `<div class="co-topo"><b class="co-pos">–</b><div class="co-meio"><span class="co-nome"></span><span class="co-sub"><i class="co-volta"></i><i class="co-tempo"></i><i class="co-rec"></i></span></div></div>
      <div class="co-trilho"><u class="co-eu"></u>${CORES.map(c => `<u class="co-r" style="background:#${c.toString(16).padStart(6, '0')}"></u>`).join('')}</div><div class="co-dica"></div><div class="co-grande"></div>`;
    document.body.appendChild(h); const q = s => h.querySelector(s);
    this.elPos = q('.co-pos'); this.elNome = q('.co-nome'); this.elVolta = q('.co-volta'); this.elTempo = q('.co-tempo'); this.elRec = q('.co-rec'); this.elDica = q('.co-dica'); this.elGrande = q('.co-grande'); this.elEu = q('.co-eu'); this.elR = [...h.querySelectorAll('.co-r')];
    this._ultHud = 0;
  }
  _grande(txt, bom = false) { const e = this.elGrande; e.textContent = txt; e.className = `co-grande ${bom ? 'bom' : ''}`; void e.offsetWidth; e.classList.add('anima'); }
  _hudCorrida() {
    if (this.tp - this._ultHud < 0.08 && this.tp > this._ultHud) return; this._ultHud = this.tp;
    const L = this.prova.voltas * COMPRIMENTO; this.elTempo.textContent = tempoCurto(this.tp); this.elVolta.textContent = `Volta ${Math.min(this.prova.voltas, this.volta + 1)}/${this.prova.voltas}`;
    this.elEu.style.left = `${Math.min(100, this.s / L * 100)}%`; this.rivais.forEach((r, i) => { this.elR[i].style.left = `${Math.min(100, r.s / L * 100)}%`; });
  }
}
