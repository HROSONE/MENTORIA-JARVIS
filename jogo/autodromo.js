// AUTÓDROMO HRYZ: mapa de corrida com pistas malucas. Tem cena e câmera próprias (a cidade fica parada enquanto se corre).
// Regras e física em pista_fisica.js, desenho das pistas em pistas.js, cenário em pista_cenario.js.
// Carro: videos/biblioteca3d/veiculos/prototipo_hryz (Blender por script).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { PISTAS, construirPista } from './pistas.js';
import { Prova, chao, VMAX } from './pista_fisica.js';
import { montarCenario, quadro, tela } from './pista_cenario.js';

const BASE = './videos/biblioteca3d/veiculos/prototipo_hryz/', CHAVE = 'hryz_pista_v1';
export const EQUIPES = [{ id: 'hryz', nome: 'Azul HRYZ', cor: '#12a0f5' }, { id: 'rubi', nome: 'Rubi', cor: '#e6202e' }, { id: 'verde', nome: 'Verde', cor: '#17b45a' }, { id: 'laranja', nome: 'Laranja', cor: '#ff7a14' }];
const tempoTxt = s => s == null ? '--' : `${Math.floor(s / 60)}:${(s % 60).toFixed(2).padStart(5, '0')}`;
const lim = (v, a, b) => Math.max(a, Math.min(b, v)), $ = id => document.getElementById(id);

const CSS = `
#pista-ui{position:fixed;inset:0;z-index:60;font-family:system-ui,sans-serif;color:#fff;pointer-events:none;user-select:none;-webkit-user-select:none}
#pista-ui.oculto,#pista-ui .oculto{display:none!important}
body.na-pista>:not(#pista-ui):not(canvas):not(#app):not(script):not(style):not(#cp-modal):not(#aviso-girar){visibility:hidden!important;pointer-events:none!important}
.pi-pos{position:absolute;left:max(18px,env(safe-area-inset-left));top:max(12px,env(safe-area-inset-top));text-shadow:0 2px 8px rgba(0,0,0,.6);line-height:1}
.pi-pos b{font-size:64px;font-weight:900;font-style:italic}.pi-pos b[data-p="1"]{color:#ffd11a}.pi-pos span{font-size:24px;font-weight:800;opacity:.9}
.pi-pos div{margin-top:8px;font-size:17px;font-weight:800}
.pi-tempo{position:absolute;top:max(14px,env(safe-area-inset-top));left:50%;transform:translateX(-50%);text-align:center;font-size:26px;font-weight:900;font-variant-numeric:tabular-nums;text-shadow:0 2px 8px rgba(0,0,0,.6)}
.pi-tempo small{display:block;font-size:14px;font-weight:700;opacity:.92}
#pi-mapa{position:absolute;right:max(16px,env(safe-area-inset-right));top:max(66px,calc(env(safe-area-inset-top) + 60px));width:150px;height:150px;filter:drop-shadow(0 2px 6px rgba(0,0,0,.5))}
.pi-bot{position:absolute;right:max(14px,env(safe-area-inset-right));top:max(12px,env(safe-area-inset-top));display:flex;gap:8px;pointer-events:auto}
.pi-bot button{height:44px;min-width:46px;padding:0 13px;border-radius:12px;border:1px solid rgba(255,255,255,.35);background:rgba(4,24,42,.78);color:#fff;font:800 14px system-ui,sans-serif;cursor:pointer}
.pi-vel{position:absolute;right:max(24px,env(safe-area-inset-right));bottom:max(18px,env(safe-area-inset-bottom));text-align:right;text-shadow:0 2px 8px rgba(0,0,0,.6)}
.pi-vel b{font-size:62px;font-weight:900;font-style:italic;line-height:.9;font-variant-numeric:tabular-nums}.pi-vel span{font-size:16px;font-weight:800;margin-left:6px}
.pi-turbo{width:230px;height:16px;margin-top:8px;border-radius:9px;background:rgba(2,16,32,.62);overflow:hidden;border:2px solid rgba(255,255,255,.75)}
.pi-turbo i{display:block;height:100%;width:100%;transform-origin:left;background:linear-gradient(90deg,#22d3ee,#facc15)}
.pi-grande{position:absolute;left:50%;top:32%;transform:translate(-50%,-50%);font-size:clamp(46px,11vw,118px);font-weight:900;font-style:italic;text-shadow:0 6px 0 rgba(2,16,32,.55),0 0 34px rgba(2,16,32,.5);white-space:nowrap}
.pi-grande.pula{animation:piPula .5s cubic-bezier(.2,1.5,.4,1)}@keyframes piPula{from{transform:translate(-50%,-50%) scale(1.9);opacity:0}}
.pi-aviso{position:absolute;left:50%;top:21%;transform:translateX(-50%);padding:8px 18px;border-radius:12px;background:rgba(4,24,42,.82);font-size:18px;font-weight:900;white-space:nowrap;transition:opacity .25s}
.pi-dica{position:absolute;left:50%;top:78px;transform:translateX(-50%);padding:8px 16px;border-radius:12px;background:rgba(4,24,42,.72);font-size:14px;font-weight:700;white-space:nowrap}
.pi-fundo{position:absolute;inset:0;pointer-events:auto;display:grid;place-items:center;padding:max(12px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) max(12px,env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));background:rgba(3,20,36,.42);overflow:auto}
.pi-caixa{width:min(940px,100%);background:#eef8ff;color:#0b2233;border-radius:22px;padding:20px 22px;box-shadow:0 24px 70px rgba(2,16,32,.5)}
.pi-caixa h2{margin:0 0 14px;font-size:26px;font-weight:900}.pi-topo{display:flex;align-items:center;gap:12px;margin-bottom:12px}.pi-topo h2{margin:0;flex:1}
.pi-lista{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.pi-card{display:flex;flex-direction:column;gap:4px;text-align:left;padding:0 0 12px;border-radius:16px;border:3px solid transparent;background:#fff;color:#0b2233;overflow:hidden;cursor:pointer;font-family:inherit}
.pi-card.ativo{border-color:#0284c7;background:#e1f3ff}.pi-card svg{width:100%;height:auto;aspect-ratio:1.9;display:block}
.pi-card b{padding:6px 12px 0;font-size:17px;font-weight:900}.pi-card p{margin:0;padding:0 12px;font-size:13.5px;line-height:1.35;color:#36566b}.pi-card small{padding:2px 12px 0;font-size:13px;font-weight:700;color:#075985}
.pi-linha{display:flex;align-items:center;gap:10px;margin-top:14px;flex-wrap:wrap}.pi-linha>span{font-weight:800;font-size:15px}
.pi-cor{width:44px;height:44px;border-radius:50%;border:4px solid #fff;box-shadow:0 0 0 2px #b6d6ea;cursor:pointer;padding:0}.pi-cor.ativo{box-shadow:0 0 0 4px #0b2233}
.pi-btn{border:0;border-radius:14px;padding:15px 24px;font:900 17px system-ui,sans-serif;background:#d5eaf8;color:#075985;cursor:pointer}.pi-btn.pri{margin-left:auto;background:#ffcf1f;color:#1f1600;box-shadow:0 5px 0 #a16207;font-size:20px;padding:15px 38px}
.pi-btn.pri:active{transform:translateY(4px);box-shadow:0 1px 0 #a16207}
.pi-res{text-align:center;width:min(480px,100%)}.pi-res h2{font-size:34px;margin:0}.pi-res .est{font-size:56px;line-height:1;color:#c9d9e4}.pi-res .est.on{color:#f5b800}.pi-res table{width:100%;margin:12px 0;border-collapse:collapse;font-size:15px}.pi-res td{padding:7px 10px;text-align:left}.pi-res td:last-child{text-align:right;font-variant-numeric:tabular-nums}.pi-res tr.eu{background:#cfeaff;font-weight:900}.pi-res .pi-linha{justify-content:center}.pi-res .pi-btn.pri{margin-left:0}
.pi-tq{position:absolute;pointer-events:auto;touch-action:none;display:grid;place-items:center;border-radius:50%;background:rgba(4,24,42,.55);border:2px solid rgba(255,255,255,.55);font-weight:900;font-size:13px}.pi-tq.on{background:rgba(14,165,233,.85)}
.pi-tq svg{width:44px;height:44px}
#pi-esq{left:max(16px,env(safe-area-inset-left));bottom:22px;width:104px;height:104px}#pi-dir{left:calc(max(16px,env(safe-area-inset-left)) + 122px);bottom:22px;width:104px;height:104px}
#pi-tur{right:max(18px,env(safe-area-inset-right));bottom:20px;width:104px;height:104px;background:rgba(202,138,4,.8);font-size:16px}#pi-dri{right:calc(max(18px,env(safe-area-inset-right)) + 116px);bottom:16px;width:84px;height:84px}#pi-fre{right:calc(max(18px,env(safe-area-inset-right)) + 70px);bottom:122px;width:68px;height:68px}
#pista-ui.toque .pi-dica{top:58px;font-size:13px}#pista-ui.toque .pi-vel{right:auto;left:50%;transform:translateX(-50%);text-align:center;bottom:10px}#pista-ui.toque .pi-vel b{font-size:40px}#pista-ui.toque .pi-turbo{width:170px;height:12px;margin-top:3px}
@media (max-height:540px){.pi-pos b{font-size:44px}.pi-pos span{font-size:18px}.pi-pos div{font-size:14px;margin-top:3px}.pi-tempo{font-size:20px}#pi-mapa{width:92px;height:92px;top:62px}.pi-caixa{padding:12px 16px;border-radius:18px}.pi-topo{margin-bottom:8px}.pi-caixa h2{font-size:20px}.pi-card svg{aspect-ratio:2.9}.pi-card p{display:none}.pi-card b{font-size:15px;padding-top:4px}.pi-card{padding-bottom:7px}.pi-linha{margin-top:10px}.pi-btn{padding:11px 18px;font-size:15px}.pi-btn.pri{padding:11px 30px;font-size:18px}.pi-cor{width:36px;height:36px}.pi-res .est{font-size:38px}.pi-res table{margin:4px 0;font-size:13px}.pi-res td{padding:3px 10px}.pi-aviso{font-size:15px}}
@media (max-width:640px) and (orientation:portrait){.pi-lista{grid-template-columns:1fr}.pi-card{display:grid;grid-template-columns:120px 1fr;padding:0;align-items:center}.pi-card svg{grid-row:1/4}.pi-card p{display:none}#pi-mapa{width:96px;height:96px}#pi-esq,#pi-dir{width:82px;height:82px}#pi-dir{left:104px}#pi-tur{width:84px;height:84px}#pi-dri{width:68px;height:68px;right:110px}#pi-fre{right:20px;bottom:116px}#pista-ui.toque .pi-vel{bottom:120px}}
`;

/** ronco do motor, vento, pneus e efeitos, tudo sintetizado e baixo */
class SomPista {
  constructor(ctx) {
    this.c = ctx; const g = this.g = ctx.createGain(); g.gain.value = 0; g.connect(ctx.destination);
    this.f = ctx.createBiquadFilter(); this.f.type = 'lowpass'; this.f.frequency.value = 900; this.f.Q.value = .7; this.gm = ctx.createGain(); this.gm.gain.value = .085; this.f.connect(this.gm); this.gm.connect(g);
    this.os = [[1, 'sawtooth', .5], [.5, 'square', .32], [1.503, 'sawtooth', .18]].map(([m, t, v]) => { const o = ctx.createOscillator(), k = ctx.createGain(); o.type = t; k.gain.value = v; o.connect(k); k.connect(this.f); o.start(); return { o, m }; });
    const n = ctx.sampleRate * 2, b = this.b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    const ru = (tipo, f, q) => { const s = ctx.createBufferSource(); s.buffer = b; s.loop = true; const fi = ctx.createBiquadFilter(); fi.type = tipo; fi.frequency.value = f; fi.Q.value = q; const k = ctx.createGain(); k.gain.value = 0; s.connect(fi); fi.connect(k); k.connect(g); s.start(); return { f: fi, k }; };
    this.vento = ru('bandpass', 700, .4); this.pneu = ru('bandpass', 1900, 2.2); this.turbo = ru('bandpass', 420, .8);
  }
  motor(v, gas, ar, drift, turbo) {
    const t = this.c.currentTime, M = [0, 17, 30, 44, 58, 72, 100]; let m = 0; while (m < 5 && v > M[m + 1]) m++; const q = (v - M[m]) / (M[m + 1] - M[m]), rpm = (m ? .52 : .2) + q * (m ? .48 : .8) + (ar ? .15 : 0);
    for (const { o, m: k } of this.os) o.frequency.setTargetAtTime((58 + rpm * 190) * k, t, .035); this.f.frequency.setTargetAtTime(500 + rpm * 1500 + (gas ? 900 : 0), t, .06); this.gm.gain.setTargetAtTime(gas ? .085 : .05, t, .08);
    this.vento.k.gain.setTargetAtTime(Math.min(.09, (v / 90) ** 2 * .09), t, .1); this.pneu.k.gain.setTargetAtTime(drift ? .07 : 0, t, .05); this.turbo.k.gain.setTargetAtTime(turbo ? .16 : 0, t, .08);
  }
  ligar(on) { this.g.gain.setTargetAtTime(on ? .8 : 0, this.c.currentTime, .12); }
  nota(f, dur = .15, v = .1, tipo = 'triangle', f2 = f) { const t = this.c.currentTime, o = this.c.createOscillator(), k = this.c.createGain(); o.type = tipo; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f2, t + dur); k.gain.setValueAtTime(v, t); k.gain.exponentialRampToValueAtTime(.0008, t + dur); o.connect(k); k.connect(this.g); o.start(); o.stop(t + dur + .02); }
  baque(v = .2, f = 220) { const t = this.c.currentTime, s = this.c.createBufferSource(), fi = this.c.createBiquadFilter(), k = this.c.createGain(); s.buffer = this.b; fi.type = 'lowpass'; fi.frequency.value = f; k.gain.setValueAtTime(v, t); k.gain.exponentialRampToValueAtTime(.001, t + .3); s.connect(fi); fi.connect(k); k.connect(this.g); s.start(t, Math.random()); s.stop(t + .32); }
}

export class Autodromo {
  /** g: { renderer, armazem, ctxAudio(), mudo(), leve(), toque(), campanha, aoSair(), aoEstrela(i) } */
  constructor(g) {
    this.g = g; this.ativa = false; this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, .12, 6000); this.estado = 'menu'; this.camModo = 0; this.teclas = new Set(); this.tq = {}; this.t = 0; this.carros = [];
    try { this.rec = JSON.parse(g.armazem?.getItem(CHAVE)) || {}; } catch (_) { this.rec = {}; } this.rec.pistas ||= {}; this.equipe = this.rec.equipe || 'hryz'; this.pistaId = this.rec.ultima || 'praia';
    this._ui(); this.qc = new THREE.Quaternion(); this.m4 = new THREE.Matrix4(); this.q4 = new THREE.Quaternion(); this.v = new THREE.Vector3(); this.f = {}; this.fc = {};
    addEventListener('keydown', e => this._tecla(e, true), true); addEventListener('keyup', e => this._tecla(e, false), true); addEventListener('resize', () => { this.camera.aspect = innerWidth / innerHeight; this.camera.updateProjectionMatrix(); });
    addEventListener('blur', () => { this.teclas.clear(); if (this.ativa && (this.estado === 'corre' || this.estado === 'conta')) this.pausar(true); });
  }
  _salvar() { this.rec.equipe = this.equipe; this.rec.ultima = this.pistaId; try { this.g.armazem?.setItem(CHAVE, JSON.stringify(this.rec)); } catch (_) { /* só nesta partida */ } }

  // ------------------------------------------------------------------ interface
  _ui() {
    const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    const seta = d => `<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg>`;
    const u = this.ui = document.createElement('div'); u.id = 'pista-ui'; u.className = 'oculto';
    u.innerHTML = `<div id="pi-hud"><div class="pi-pos"><b id="pi-p">1</b><span>/4</span><div id="pi-volta"></div></div><div class="pi-tempo"><span id="pi-tempo">0:00.00</span><small id="pi-rec"></small></div><canvas id="pi-mapa" width="300" height="300"></canvas>
      <div class="pi-vel"><b id="pi-v">0</b><span>km/h</span><div class="pi-turbo"><i id="pi-tb"></i></div></div><div class="pi-grande" id="pi-grande"></div><div class="pi-aviso" id="pi-aviso" style="opacity:0"></div><div class="pi-dica" id="pi-dica"></div>
      <div class="pi-bot"><button id="pi-cam">Câmera</button><button id="pi-pausa">Pausar</button></div>
      <div id="pi-toque"><div class="pi-tq" id="pi-esq" data-k="esq">${seta('M15 5l-7 7 7 7')}</div><div class="pi-tq" id="pi-dir" data-k="dir">${seta('M9 5l7 7-7 7')}</div><div class="pi-tq" id="pi-dri" data-k="drift">DRIFT</div><div class="pi-tq" id="pi-fre" data-k="freio">FREIO</div><div class="pi-tq" id="pi-tur" data-k="turbo">TURBO</div></div></div><div id="pi-tela" class="pi-fundo oculto"></div>`;
    document.body.appendChild(u);
    for (const b of u.querySelectorAll('.pi-tq')) { const on = v => e => { e.preventDefault(); this.tq[b.dataset.k] = v; b.classList.toggle('on', v); if (v) try { b.setPointerCapture(e.pointerId); } catch (_) { /* sem captura */ } }; b.addEventListener('pointerdown', on(true)); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, on(false)); b.addEventListener('contextmenu', e => e.preventDefault()); }
    $('pi-cam').onclick = () => this._camera(); $('pi-pausa').onclick = () => this.pausar(true);
  }
  _camera() { this.camModo = (this.camModo + 1) % 3; this.aviso(['Câmera atrás', 'Câmera longe', 'Câmera do capô'][this.camModo]); }
  _tecla(e, on) {
    if (!this.ativa || $('cp-modal')?.classList.contains('oculto') === false) return; e.stopImmediatePropagation(); if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'Tab'].includes(e.code)) e.preventDefault();
    if (!on) { this.teclas.delete(e.code); return; } if (e.repeat) return; this.teclas.add(e.code);
    if (e.code === 'KeyC') this._camera(); else if (e.code === 'Escape' || e.code === 'KeyP') { if (this.estado === 'corre' || this.estado === 'conta') this.pausar(true); else if (this.pausada) this.pausar(false); else if (this.estado === 'menu') this.sair(); }
    else if (e.code === 'Enter') this.ui.querySelector('#pi-tela:not(.oculto) .pri')?.click(); else if (this.estado === 'menu' && /Arrow(Left|Right)/.test(e.code)) { const i = PISTAS.findIndex(p => p.id === this.pistaId); this.escolher(PISTAS[(i + (e.code === 'ArrowRight' ? 1 : 2)) % 3].id); }
  }
  aviso(txt, s = 1.6) { const a = $('pi-aviso'); a.textContent = txt; a.style.opacity = 1; this.tAviso = s; }
  grande(txt, s = .8) { const e = $('pi-grande'); e.textContent = txt; e.classList.remove('pula'); void e.offsetWidth; e.classList.add('pula'); this.tGrande = s; }
  _tela(html, cls = '') { const t = $('pi-tela'); t.classList.toggle('oculto', !html); t.innerHTML = html ? `<div class="pi-caixa ${cls}">${html}</div>` : ''; $('pi-hud').classList.toggle('oculto', this.estado === 'menu'); return t; }
  _traco(def) { const pt = construirPista(def); let a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (const p of pt.P) { a = Math.min(a, -p[0]); b = Math.max(b, -p[0]); c = Math.min(c, -p[2]); d = Math.max(d, -p[2]); } const deita = d - c > b - a, W = 190, H = 100, w = deita ? d - c : b - a, h = deita ? b - a : d - c, k = Math.min((W - 30) / w, (H - 26) / h); const f = p => { const x = -p[0] - (a + b) / 2, y = -p[2] - (c + d) / 2; return deita ? [W / 2 + y * k, H / 2 - x * k] : [W / 2 + x * k, H / 2 + y * k]; }; const C = { praia: ['#7fd4f7', '#0b5a86'], canion: ['#f3b27a', '#7a2f12'], orbita: ['#5b45c9', '#ffffff'] }[def.tema]; const pts = pt.P.filter((_, i) => i % 5 === 0).map(p => f(p).map(v => v.toFixed(1)).join(' ')).join('L'), l = f(pt.P[0]); return `<svg viewBox="0 0 ${W} ${H}" style="background:${C[0]}"><rect width="${W}" height="${H}" fill="${C[0]}"/><path d="M${pts}Z" fill="none" stroke="${C[1]}" stroke-width="5" stroke-linejoin="round"/><circle cx="${l[0]}" cy="${l[1]}" r="5" fill="#ffcf1f" stroke="#0b2233" stroke-width="1.5"/></svg>`; }
  menu() {
    this.estado = 'menu'; this.pausada = false; this.som?.ligar(false); this.tracos ||= Object.fromEntries(PISTAS.map(d => [d.id, this._traco(d)]));
    const t = this._tela(`<div class="pi-topo"><h2>Autódromo HRYZ</h2><button class="pi-btn" id="pi-sair">Voltar aos mapas</button></div><div class="pi-lista">${PISTAS.map(d => { const r = this.rec.pistas[d.id] || {}; return `<button class="pi-card${d.id === this.pistaId ? ' ativo' : ''}" data-id="${d.id}">${this.tracos[d.id]}<b>${d.nome}</b><p>${d.desc}</p><small>${d.dific}, ${d.voltas} voltas${r.tempo ? `. Recorde ${tempoTxt(r.tempo)}` : ''}${r.vit ? ' ★' : ''}</small></button>`; }).join('')}</div>
      <div class="pi-linha"><span>Pintura</span>${EQUIPES.map(e => `<button class="pi-cor${e.id === this.equipe ? ' ativo' : ''}" data-cor="${e.id}" aria-label="${e.nome}" title="${e.nome}" style="background:${e.cor}"></button>`).join('')}<button class="pi-btn pri" id="pi-correr">CORRER</button></div>`);
    for (const b of t.querySelectorAll('.pi-card')) b.onclick = () => this.escolher(b.dataset.id);
    for (const b of t.querySelectorAll('.pi-cor')) b.onclick = () => { this.equipe = b.dataset.cor; this._salvar(); for (const x of t.querySelectorAll('.pi-cor')) x.classList.toggle('ativo', x === b); this._pintarCarros(); };
    $('pi-sair').onclick = () => this.sair(); $('pi-correr').onclick = () => this.largar();
  }
  async escolher(id) { if (id === this.pistaId && this.prova) return; this.pistaId = id; this._salvar(); for (const b of this.ui.querySelectorAll('.pi-card')) b.classList.toggle('ativo', b.dataset.id === id); await new Promise(r => setTimeout(r, 30)); if (this.pistaId === id) this._montar(); }
  pausar(sim) {
    if (sim === !!this.pausada) return; this.pausada = sim; this.som?.ligar(!sim); if (!sim) { this._tela(''); return; }
    this._tela(`<h2>Pausado</h2><div class="pi-linha"><button class="pi-btn pri" id="pi-cont">Continuar</button><button class="pi-btn" id="pi-denovo">Recomeçar</button><button class="pi-btn" id="pi-outra">Outra pista</button><button class="pi-btn" id="pi-sair">Sair</button></div>`, 'pi-res');
    $('pi-cont').onclick = () => this.pausar(false); $('pi-denovo').onclick = () => this.largar(); $('pi-outra').onclick = () => { this._montar(); this.menu(); }; $('pi-sair').onclick = () => this.sair();
  }

  // ------------------------------------------------------------------ entrar e sair
  async entrar() {
    this.ativa = true; document.body.classList.add('na-pista'); this.ui.classList.remove('oculto'); this.ui.classList.toggle('toque', this.g.toque()); $('pi-toque').classList.toggle('oculto', !this.g.toque()); this.camera.aspect = innerWidth / innerHeight; this.camera.updateProjectionMatrix();
    this.expAntes = this.g.renderer.toneMappingExposure; this.g.renderer.toneMappingExposure = 1; const ctx = this.g.ctxAudio?.(); if (ctx && !this.som) try { this.som = new SomPista(ctx); } catch (_) { /* sem som */ }
    this.estado = 'menu'; this._tela('<h2>Preparando a pista…</h2>', 'pi-res'); await this._carregar(); if (!this.ativa) return; this._montar(); this.menu();
  }
  sair() { this.ativa = false; this.pausada = false; this.som?.ligar(false); document.body.classList.remove('na-pista'); this.ui.classList.add('oculto'); this.g.renderer.toneMappingExposure = this.expAntes ?? 1.06; if (this.cen) { this.scene.remove(this.cen.grupo); this.cen.descartar(); this.cen = null; } this.prova = null; this.g.aoSair?.(); }
  async _carregar() {
    if (this.carros.length) return; const gl = new GLTFLoader(), tx = new THREE.TextureLoader();
    const [cheio, leve, ...pin] = await Promise.all([gl.loadAsync(BASE + 'prototipo_hryz.glb'), gl.loadAsync(BASE + 'prototipo_hryz_leve.glb'), ...EQUIPES.map(e => tx.loadAsync(`${BASE}pintura_${e.id}.webp`))]);
    this.pin = {}; EQUIPES.forEach((e, i) => { const t = pin[i]; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; this.pin[e.id] = t; });
    this.matPecas = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .25 }); this.matLuz = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide });
    const sombra = tela(128, 256, (c, w, h) => { const gr = c.createRadialGradient(0, 0, 10, 0, 0, 62); gr.addColorStop(0, 'rgba(0,0,0,.72)'); gr.addColorStop(.62, 'rgba(0,0,0,.5)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); c.translate(w / 2, h / 2); c.scale(1, 2); c.fillStyle = gr; c.fillRect(-64, -64, 128, 128); }, { repete: false });
    this.carros = [0, 1, 2, 3].map(k => {
      const base = (k ? leve : cheio).scene.clone(true), obj = new THREE.Group(), corpo = new THREE.Group(), rodas = [], mat = new THREE.MeshStandardMaterial({ roughness: .3, metalness: .05, envMapIntensity: 1.5 }); corpo.add(base); obj.add(corpo);
      base.traverse(o => { if (/^roda/.test(o.name) && o.name.length === 6) { rodas.push({ o, frente: o.name[4] === 'D', inv: o.name[5] === 'D' }); } if (o.isMesh) { const n = o.material?.name || ''; o.material = n.startsWith('pintura') ? mat : n.startsWith('luz') ? this.matLuz : this.matPecas; o.frustumCulled = false; } });
      const fogo = [1, -1].map(sg => { const m = new THREE.Mesh(new THREE.ConeGeometry(.13, 1.5, 10, 1, true).rotateX(-Math.PI / 2).translate(0, 0, -.75), new THREE.MeshBasicMaterial({ color: 0x5fd8ff, transparent: true, opacity: .85, blending: THREE.AdditiveBlending, depthWrite: false })); m.position.set(sg * .16, .45, -2.5); m.visible = false; corpo.add(m); return m; });
      const som = new THREE.Mesh(new THREE.PlaneGeometry(2.9, 6).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: sombra, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); som.matrixAutoUpdate = false; this.scene.add(obj, som); return { obj, corpo, rodas, fogo, som, mat, giro: 0, rol: 0, arf: 0, yaw: 0 };
    });
    // faíscas e fumaça: um único conjunto de pontos
    const n = 160, ge = new THREE.BufferGeometry(); this.fa = { n, i: 0, p: new Float32Array(n * 3).fill(-9999), c: new Float32Array(n * 3), v: new Float32Array(n * 3), k: new Float32Array(n), c0: new Float32Array(n * 3) }; ge.setAttribute('position', new THREE.BufferAttribute(this.fa.p, 3)); ge.setAttribute('color', new THREE.BufferAttribute(this.fa.c, 3)); this.fa.m = new THREE.Points(ge, new THREE.PointsMaterial({ size: .3, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, map: tela(32, 32, c => { const g2 = c.createRadialGradient(16, 16, 1, 16, 16, 15); g2.addColorStop(0, '#fff'); g2.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g2; c.fillRect(0, 0, 32, 32); }, { repete: false }) })); this.fa.m.frustumCulled = false; this.scene.add(this.fa.m);
  }
  faisca(p, qtd, cor, vel = 4) { const f = this.fa, c = new THREE.Color(cor); for (let k = 0; k < qtd; k++) { const i = f.i = (f.i + 1) % f.n; f.p.set([p.x + (Math.random() - .5) * .4, p.y + .1, p.z + (Math.random() - .5) * .4], i * 3); f.v.set([(Math.random() - .5) * vel, Math.random() * vel, (Math.random() - .5) * vel], i * 3); f.c0.set([c.r, c.g, c.b], i * 3); f.k[i] = 1; } }
  _pintarCarros() { const outras = EQUIPES.filter(e => e.id !== this.equipe); this.carros.forEach((c, k) => { const e = k ? outras[k - 1] : EQUIPES.find(x => x.id === this.equipe); c.equipe = e; c.mat.map = c.mat.emissiveMap = this.pin[e.id]; c.mat.emissive.setHex(0x4a4a4a); c.mat.needsUpdate = true; }); }
  _montar() {
    if (this.cen) { this.scene.remove(this.cen.grupo); this.cen.descartar(); }
    const def = PISTAS.find(p => p.id === this.pistaId) || PISTAS[0]; this.pt = construirPista(def); this.cen = montarCenario(this.pt, this.g.renderer, { leve: this.g.leve() }); this.scene.add(this.cen.grupo);
    const [c, a, b] = this.cen.tema.neblina; this.scene.fog = new THREE.Fog(c, a, b); this.scene.environment = this.cen.env; this._pintarCarros(); this._novaProva(); this.cen.criarRaios(this.prova.raios); this.cen.criarObst(this.prova.obst);
    this._fundoMapa(); $('pi-rec').textContent = ''; this.snap = true;
  }
  _novaProva() { this.prova = new Prova(this.pt, { ajuda: this.g.toque() ? .74 : .62, ev: (t, ...a) => this._evento(t, ...a) }); this.anda = this.prova; }
  largar() {
    this.pausada = false; this.estado = 'conta'; this._tela(''); this._novaProva(); this._religar(); this.conta = 3.6; this.ultConta = 4; this.gasT = 0; this.snap = true; this.som?.ligar(!this.g.mudo()); this.tFimTela = 0;
    $('pi-dica').textContent = this.g.toque() ? 'O carro acelera sozinho. Segure DRIFT na curva para encher o turbo.' : 'Setas ou WASD: dirigir. Espaço: drift. Shift: turbo. C: câmera.'; $('pi-dica').classList.remove('oculto'); this.tDica = 9;
  }
  /** a prova nova tem listas novas de raios e obstáculos: liga nas malhas que já existem */
  _religar() { const p = this.prova; this.cen.trocarListas(p.raios, p.obst); }

  // ------------------------------------------------------------------ acontecimentos
  _evento(tipo, c, x, y) {
    const eu = c === this.prova?.eu, S = this.som; const car = this.carros[c.id];
    if (tipo === 'obstaculo' || (tipo === 'muro' && x > 3)) this.faisca(car.obj.position, tipo === 'muro' ? 8 : 20, 0xffb84a, 7);
    if (!eu || this.estado === 'menu') return;
    if (tipo === 'turbo') { S?.nota(320, .5, .1, 'sawtooth', 980); this.tremor = .25; } else if (tipo === 'miniturbo') { S?.nota(420, .35, .08, 'sawtooth', 1100); this.aviso('Mini turbo!', .8); }
    else if (tipo === 'raio') S?.nota(880, .12, .07, 'triangle', 1320); else if (tipo === 'muro' && x > 3) { S?.baque(Math.min(.3, x * .02), 500); this.tremor = Math.min(.7, x * .04); } else if (tipo === 'toque') { S?.baque(.16, 380); this.tremor = .25; }
    else if (tipo === 'obstaculo') { S?.baque(.4, 260); this.tremor = 1; this.aviso(x.tipo === 'bola' ? 'A bola pegou você!' : 'Bateu no bloco!'); } else if (tipo === 'caiu') { this.aviso('Caiu! Voltando para a pista…'); S?.nota(420, .8, .1, 'sine', 90); }
    else if (tipo === 'pousou') { S?.baque(.25, 170); this.tremor = Math.min(.6, y * .35); if (y > .9) this.aviso(`Salto de ${y.toFixed(1).replace('.', ',')} s! Turbo carregado`); } else if (tipo === 'volta' && x <= this.pt.def.voltas) { this.aviso(x === this.pt.def.voltas ? 'Última volta!' : `Volta ${x}`); S?.nota(660, .16, .1); setTimeout(() => S?.nota(990, .25, .1), 130); }
    else if (tipo === 'chegou') { this.estado = 'fim'; this.tFimTela = 2.4; this.grande(c.pos === 1 ? 'VITÓRIA!' : `${c.pos}º LUGAR`, 2.4); for (const [i, f] of (c.pos === 1 ? [523, 659, 784, 1047] : [523, 440]).entries()) setTimeout(() => S?.nota(f, .35, .12), i * 150); }
  }
  _resultado() {
    const p = this.prova, eu = p.eu, def = this.pt.def, r = this.rec.pistas[def.id] ||= {}, novo = r.tempo == null || eu.tFim < r.tempo, venceu = eu.pos === 1; if (novo) r.tempo = eu.tFim; if (eu.voltaMelhor && (r.volta == null || eu.voltaMelhor < r.volta)) r.volta = eu.voltaMelhor;
    if (venceu && !r.vit) { r.vit = true; } if (venceu) this.g.aoEstrela?.(PISTAS.indexOf(def)); this._salvar(); const i = PISTAS.indexOf(def), prox = venceu && PISTAS[i + 1];
    const nomes = c => c === eu ? 'Você' : this.carros[c.id].equipe.nome;
    this._tela(`<h2>${venceu ? 'Vitória!' : `${eu.pos}º lugar`}</h2><div class="est${venceu ? ' on' : ''}">★</div><div>${venceu ? 'Estrela da pista conquistada' : 'Chegue em 1º para ganhar a estrela'}</div><table>${p.ordem.map(c => `<tr class="${c === eu ? 'eu' : ''}"><td>${c.pos}º</td><td>${nomes(c)}</td><td>${c.tFim != null ? tempoTxt(c.tFim) : 'na pista'}</td></tr>`).join('')}</table><div>Melhor volta ${tempoTxt(eu.voltaMelhor)}${novo ? '. <b>Novo recorde!</b>' : `. Recorde ${tempoTxt(r.tempo)}`}</div>
      <div class="pi-linha"><button class="pi-btn${prox ? '' : ' pri'}" id="pi-denovo">Correr de novo</button>${prox ? '<button class="pi-btn pri" id="pi-prox">Próxima pista</button>' : ''}<button class="pi-btn" id="pi-outra">Pistas</button><button class="pi-btn" id="pi-sair">Sair</button></div>`, 'pi-res');
    $('pi-denovo').onclick = () => this.largar(); $('pi-outra').onclick = () => { this._novaProva(); this._religar(); this.snap = true; this.menu(); }; $('pi-sair').onclick = () => this.sair(); if (prox) $('pi-prox').onclick = () => { this.pistaId = prox.id; this._salvar(); this._montar(); this.largar(); };
  }

  // ------------------------------------------------------------------ quadro a quadro
  comandos() {
    const k = this.teclas, q = this.tq, tem = (...c) => c.some(x => k.has(x)), toque = this.g.toque();
    return { gas: tem('KeyW', 'ArrowUp') || (toque && !q.freio), freio: tem('KeyS', 'ArrowDown') || !!q.freio, dir: (tem('KeyD', 'ArrowRight') || q.dir ? 1 : 0) - (tem('KeyA', 'ArrowLeft') || q.esq ? 1 : 0), drift: tem('Space') || !!q.drift, turbo: tem('ShiftLeft', 'ShiftRight') || !!q.turbo };
  }
  atualizar(dt) {
    if (!this.cen || !this.prova) return; if (this.pausada) return; dt = Math.min(dt, .05); this.t += dt; const p = this.prova, eu = p.eu, e = this.comandos();
    if (this.estado === 'conta') {
      this.gasT = e.gas ? this.gasT + dt : 0; this.conta -= dt; const n = Math.ceil(this.conta); if (n !== this.ultConta && n <= 3) { this.ultConta = n; if (n > 0) { this.grande(String(n), .9); this.som?.nota(440, .18, .12, 'square'); } }
      if (this.conta <= 0) { p.largou = true; this.estado = 'corre'; this.grande('JÁ!', .8); this.som?.nota(880, .5, .12, 'square'); if (!this.g.toque() && this.gasT > .05 && this.gasT < .75) { eu.pad = 1.2; this.aviso('Largada perfeita!'); } }
    }
    const passos = Math.max(1, Math.round(dt / (1 / 60))); for (let k = 0; k < passos; k++) p.passo(dt / passos, e);
    if (this.estado === 'fim' && (this.tFimTela -= dt) <= 0 && this.tFimTela > -9) { this.tFimTela = -10; this._resultado(); }
    for (const [i, c] of p.carros.entries()) this._carro(c, this.carros[i], dt, c === eu && this.estado !== 'fim' ? e : { gas: true, dir: 0 });
    this._faiscas(dt); this._cam(eu, dt); this.cen.atualizar(this.t, this.camera); this.som?.motor(eu.v, e.gas, eu.ar, eu.drift > 0, eu.usandoTurbo || eu.pad > 0); if (this.som && this.estado !== 'menu') this.som.ligar(!this.g.mudo()); this._hud(eu, dt);
  }
  _carro(c, m, dt, e) {
    const f = quadro(this.pt, c.tot, c.d, 0, this.f), solo = chao(this.pt, c.tot, c.d), h = solo.cola || c.y == null ? 0 : Math.max(-20, c.y - solo.y); m.h = h; const some = c.fora > 0; m.obj.visible = !some || Math.floor(this.t * 12) % 2 === 0; m.som.visible = !some && !solo.vazio && h < 14;
    m.som.matrix.makeBasis(f.L, f.U, f.T).setPosition(this.v.copy(f.p).addScaledVector(f.U, .04)); m.som.material.opacity = lim(1 - h / 14, .15, 1);
    m.obj.position.copy(f.p); m.obj.position.y += h; m.obj.quaternion.setFromRotationMatrix(this.m4.makeBasis(f.L, f.U, f.T)); const q = 1 - Math.exp(-dt * 9), drift = c.drift > 0 ? c.dirS * .34 : 0;
    m.yaw += (c.a + drift - m.yaw) * q; m.rol += (-c.dirS * .055 * Math.min(1, c.v / 40) - m.rol) * q; m.arf += ((c.ar ? lim(-c.vy * .012, -.22, .2) : c.usandoTurbo || c.pad > 0 ? -.035 : e.freio ? .035 : 0) - m.arf) * q; m.corpo.rotation.set(m.arf, m.yaw + (c.girando > 0 ? c.girando / .9 * 6.283 : 0), m.rol, 'YXZ');
    m.giro += c.v * dt / .355; for (const r of m.rodas) { const est = r.frente ? c.dirS * .32 : 0; r.o.rotation.set(r.inv ? -m.giro : m.giro, est + (r.inv ? Math.PI : 0), 0, 'YXZ'); }
    const on = c.usandoTurbo || c.pad > 0; for (const g of m.fogo) { g.visible = on; if (on) { g.scale.set(1, 1, .8 + Math.random() * .7); g.material.color.setHex(c.pad > 0 ? 0xffc04a : 0x5fd8ff); } }
    if (c.drift > 0 && !c.ar) { const cor = c.drift > .75 ? 0xffa22e : 0x58d6ff; for (const sg of [1, -1]) this.faisca(this.v.copy(m.obj.position).addScaledVector(f.T, -1.7).addScaledVector(f.L, sg * .85), 1, cor, 2.5); }
  }
  _faiscas(dt) { const f = this.fa; for (let i = 0; i < f.n; i++) { if (f.k[i] <= 0) continue; f.k[i] -= dt * 2.2; const k = Math.max(0, f.k[i]); f.v[i * 3 + 1] -= 9 * dt; for (let j = 0; j < 3; j++) { f.p[i * 3 + j] += f.v[i * 3 + j] * dt; f.c[i * 3 + j] = f.c0[i * 3 + j] * k; } if (k <= 0) f.p[i * 3 + 1] = -9999; } f.m.geometry.attributes.position.needsUpdate = f.m.geometry.attributes.color.needsUpdate = true; }
  _cam(eu, dt) {
    const C = this.camera, m = this.carros[0]; this.tremor = Math.max(0, (this.tremor || 0) - dt * 2.4);
    if (this.estado === 'menu') { const f = quadro(this.pt, eu.tot, eu.d, 0, this.fc), a = this.t * .22 + 2.6; C.up.set(0, 1, 0); C.position.copy(m.obj.position).addScaledVector(f.T, Math.cos(a) * 7.4).addScaledVector(f.L, Math.sin(a) * 7.4); C.position.y += 2.1; C.lookAt(this.v.copy(m.obj.position).addScaledVector(f.U, 2.1)); this._fov(48); this.snap = true; return; }
    const f = quadro(this.pt, eu.tot + (this.camModo === 2 ? 0 : 3), eu.d, 0, this.fc); this.q4.setFromRotationMatrix(this.m4.makeBasis(f.L, f.U, f.T)); const cola = chao(this.pt, eu.tot).cola; if (this.snap) this.qc.copy(this.q4); else this.qc.slerp(this.q4, 1 - Math.exp(-dt * (cola ? 13 : 7.5)));
    const U = new THREE.Vector3(0, 1, 0).applyQuaternion(this.qc), T = new THREE.Vector3(0, 0, 1).applyQuaternion(this.qc), L = new THREE.Vector3(1, 0, 0).applyQuaternion(this.qc), fim = this.estado === 'fim', [tr, al] = [[6.1, 2.25], [9.4, 3.7], [-.75, 1.02]][this.camModo];
    const k = this.camK = this.snap ? 0 : (this.camK || 0) + (((eu.usandoTurbo || eu.pad > 0) ? 1 : 0) - (this.camK || 0)) * Math.min(1, dt * 4); this.gf = (this.gf || 0) + ((fim ? 1 : 0) - (this.gf || 0)) * Math.min(1, dt * 1.6); const ang = this.gf * 2.4;
    C.position.copy(m.obj.position).addScaledVector(T, -Math.cos(ang) * (tr + k * 1.1)).addScaledVector(L, Math.sin(ang) * (Math.abs(tr) + 1) + (this.camModo === 2 ? 0 : -eu.dirS * .35)).addScaledVector(U, al); if (this.tremor > .01) C.position.addScaledVector(U, (Math.random() - .5) * this.tremor * .3).addScaledVector(L, (Math.random() - .5) * this.tremor * .3);
    C.up.copy(U); C.lookAt(this.v.copy(m.obj.position).addScaledVector(T, fim ? 0 : 9).addScaledVector(U, this.camModo === 2 ? .8 : 1.15)); this._fov(58 + Math.min(1, eu.v / VMAX) * 12 + k * 13); this.snap = false;
  }
  _fov(v) { this.fovA = this.snap ? v : (this.fovA ?? v) + (v - (this.fovA ?? v)) * .1; if (Math.abs(this.camera.fov - this.fovA) > .05) { this.camera.fov = this.fovA; this.camera.updateProjectionMatrix(); } }
  _fundoMapa() { const c = this.mapaBase = document.createElement('canvas'); c.width = c.height = 300; const x = c.getContext('2d'), P = this.pt.P; let a = 1e9, b = -1e9, e = 1e9, d = -1e9; for (const p of P) { a = Math.min(a, -p[0]); b = Math.max(b, -p[0]); e = Math.min(e, -p[2]); d = Math.max(d, -p[2]); } const k = 264 / Math.max(b - a, d - e); this.pm = p => [150 + (-p[0] - (a + b) / 2) * k, 150 + (-p[2] - (e + d) / 2) * k]; for (const [w, cor] of [[15, 'rgba(3,20,36,.75)'], [8, '#ffffff']]) { x.lineWidth = w; x.strokeStyle = cor; x.lineJoin = 'round'; x.beginPath(); P.forEach((p, i) => { const q = this.pm(p); i ? x.lineTo(...q) : x.moveTo(...q); }); x.closePath(); x.stroke(); } const l = this.pm(P[0]); x.fillStyle = '#ffcf1f'; x.fillRect(l[0] - 9, l[1] - 3, 18, 6); }
  _hud(eu, dt) {
    if (this.tAviso > 0 && (this.tAviso -= dt) <= 0) $('pi-aviso').style.opacity = 0; if (this.tGrande > 0 && (this.tGrande -= dt) <= 0) $('pi-grande').textContent = ''; if (this.tDica > 0 && (this.tDica -= dt) <= 0) $('pi-dica').classList.add('oculto'); if (this.estado === 'menu') return;
    if ((this.tHud = (this.tHud || 0) + dt) < .066) return; this.tHud = 0; const p = this.prova, poe = (id, v) => { const e = $(id); if (e.textContent !== v) e.textContent = v; }; poe('pi-p', String(eu.pos)); $('pi-p').dataset.p = eu.pos; poe('pi-volta', `Volta ${p.volta(eu)}/${p.def.voltas}`); poe('pi-tempo', tempoTxt(eu.tFim ?? p.tempo)); const r = this.rec.pistas[p.def.id]; poe('pi-rec', r?.tempo ? `Recorde ${tempoTxt(r.tempo)}` : ''); poe('pi-v', String(Math.round(eu.v * 3.6))); $('pi-tb').style.transform = `scaleX(${eu.turbo.toFixed(3)})`;
    const x = $('pi-mapa').getContext('2d'); x.clearRect(0, 0, 300, 300); x.drawImage(this.mapaBase, 0, 0); for (const c of [...p.carros].reverse()) { const q = this.pm(quadro(this.pt, c.tot, 0, 0, this.f).p.toArray()); x.beginPath(); x.arc(q[0], q[1], c === eu ? 12 : 9, 0, 7); x.fillStyle = this.carros[c.id].equipe.cor; x.fill(); x.lineWidth = 4; x.strokeStyle = c === eu ? '#ffcf1f' : '#06263a'; x.stroke(); }
  }
}
