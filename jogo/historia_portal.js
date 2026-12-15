// HISTÓRIA DO PORTAL (Hryz City · Astronauta): Marte → buraco de minhoca → lado escuro da Lua → amizade → volta a Marte.
//  1. Marte terraformado (ou ?portal no endereço): um portão antigo aparece na areia, com uma arma de portais num cristal.
//  2. [E] no pedestal: cena "o portão acorda" e a arma vai para a mão do astronauta.
//  3. [F] (ou 🌀) dispara: abre um BURACO DE MINHOCA que suga o astronauta; a arma cai na areia de Marte.
//  4. Lado escuro da Lua: sem Sol e sem Terra no céu. O monstro (videos/biblioteca3d/personagens/monstro_lunar) está solto
//     e faminto. Não dá para lutar: é correr. A fome tira a força dele sozinha até ele cair.
//  5. [E] perto dele: o astronauta tira uma banana da mochila. Ele come, vira amigo e entrega a arma de portais que
//     guardou desde que também foi puxado por um portal.
//  6. [F] abre um portal ESTÁVEL: os dois voltam juntos para Marte e o monstro passa a seguir o jogador.
// Cada passo tem uma cena curta (câmera, tarjas pretas, legenda, botão Pular). O jogo chama:
//   interacao(x, z, emVeiculo) · disparar() · pularCine() · atualizar(dt) → câmera da cena ou null · aposJogador(dt)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { CerebroMonstro } from './cerebro_monstro.js';
import { painelLigado, desenharPainel } from './painel_cerebro.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const angDif = (a, b) => { let d = b - a; while (d > Math.PI) d -= Math.PI * 2; while (d < -Math.PI) d += Math.PI * 2; return d; };

const PORTAO_MARTE = { x: 70, z: 55 };          // em relação à origem do solo marciano (longe do Biodomo e do rover)
const CHEGADA_LUA = { x: -300, z: 280 };         // em relação à origem lunar: lado oposto à base do foguete
const FOME_S = 2.3;                              // energia que o monstro perde por segundo (100 → 0 em ~45 s)

// ------------------------------------------------------------------ texturas e materiais simples
function texRedemoinho(estavel) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const r = g.createRadialGradient(128, 128, 4, 128, 128, 128);
  if (estavel) { r.addColorStop(0, 'rgba(255,190,120,1)'); r.addColorStop(0.45, 'rgba(230,120,70,1)'); r.addColorStop(0.8, 'rgba(90,200,255,1)'); r.addColorStop(1, 'rgba(90,200,255,0)'); }
  else { r.addColorStop(0, 'rgba(0,0,0,1)'); r.addColorStop(0.35, 'rgba(20,0,40,1)'); r.addColorStop(0.7, 'rgba(150,40,255,1)'); r.addColorStop(0.92, 'rgba(255,120,255,0.8)'); r.addColorStop(1, 'rgba(255,120,255,0)'); }
  g.fillStyle = r; g.fillRect(0, 0, 256, 256);
  g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 9; i++) {                                                  // braços da espiral
    g.strokeStyle = estavel ? 'rgba(200,240,255,0.25)' : 'rgba(220,150,255,0.35)'; g.lineWidth = 5;
    g.beginPath();
    for (let k = 0; k <= 40; k++) { const u = k / 40, a = i / 9 * Math.PI * 2 + u * 5.5, rr = 12 + u * 112; const x = 128 + Math.cos(a) * rr, y = 128 + Math.sin(a) * rr; k ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function texBrilho(cor) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, cor); r.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

/** redemoinho de portal (disco em pé + anel + brilho); `estavel` = azul calmo mostrando Marte, senão buraco de minhoca roxo */
function criarPortal(estavel) {
  const g = new THREE.Group();
  const disco = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshBasicMaterial({ map: texRedemoinho(estavel), transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false }));
  const disco2 = disco.clone(); disco2.material = disco.material.clone(); disco2.material.opacity = 0.6; disco2.scale.setScalar(0.8); disco2.position.z = 0.02;
  const anel = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 8, 64), new THREE.MeshBasicMaterial({ color: estavel ? 0x7fe3ff : 0xd27bff, fog: false }));
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: texBrilho(estavel ? 'rgba(120,220,255,0.9)' : 'rgba(190,90,255,0.9)'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
  halo.scale.setScalar(3.6);
  const luz = new THREE.PointLight(estavel ? 0x7fd8ff : 0xb060ff, 0, 22, 1.6);
  g.add(disco, disco2, anel, halo, luz);
  g.visible = false;
  return {
    g, k: 0,
    /** k = 0 fechado … 1 aberto; raio em metros */
    definir(k, raio, t) {
      this.k = k; g.visible = k > 0.01;
      const s = raio * suave(k) * (1 + 0.03 * Math.sin(t * 9));
      disco.scale.setScalar(s); disco2.scale.setScalar(s * 0.8); anel.scale.setScalar(s * 1.02); halo.scale.setScalar(s * 3.4);
      disco.rotation.z = -t * (estavel ? 0.8 : 3.2); disco2.rotation.z = t * (estavel ? 1.3 : 4.5);
      luz.intensity = 40 * k;
    },
  };
}

/** a banana (procedural): casca curva, ponta e cabinho */
function criarBanana() {
  const pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10, a = -0.7 + u * 1.4; pts.push(V(Math.sin(a) * 0.11, 0, -Math.cos(a) * 0.11 + 0.11)); }
  const curva = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curva, 16, 0.022, 8, false);
  const pos = geo.attributes.position, tmp = V();
  for (let i = 0; i < pos.count; i++) {                                         // afina nas pontas
    tmp.fromBufferAttribute(pos, i); const u = Math.floor(i / 9) / 16, f = 0.35 + 0.65 * Math.sin(Math.PI * clamp(u, 0, 1));
    const c = curva.getPoint(clamp(u, 0, 1)); tmp.sub(c).multiplyScalar(f).add(c); pos.setXYZ(i, tmp.x, tmp.y, tmp.z);
  }
  geo.computeVertexNormals();
  const g = new THREE.Group();
  g.add(new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xf2cf3a, roughness: 0.55 })));
  const cab = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.008, 0.04, 6), new THREE.MeshStandardMaterial({ color: 0x5a4a1e, roughness: 0.8 }));
  cab.position.copy(pts[0]).add(V(-0.012, 0, -0.01)); cab.rotation.z = 0.9; g.add(cab);
  g.visible = false;
  return g;
}

// ------------------------------------------------------------------ som sintetizado (usa o AudioContext do jogo)
function criarSons(som) {
  const ok = () => som?.ctx && !som.mudo;
  function ruido(ctx, dur) { const b = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * dur), ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const s = ctx.createBufferSource(); s.buffer = b; return s; }
  function env(ctx, g, t0, ataque, dur, pico) { g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(pico, t0 + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur); }
  // vozes gravadas do monstro (gorila + alienígena, geradas por jogo/sons/monstro/gerar_sons_monstro.py): baixadas uma vez e guardadas
  const VOZES = ['grunhido_feliz', 'carinho', 'fome', 'rosnado', 'rugido', 'susto'], buf = {};
  let pedido = null;
  function carregarVozes() {
    if (pedido || !som?.ctx) return pedido; const c = som.ctx;
    pedido = Promise.all(VOZES.map(n => fetch(new URL(`./sons/monstro/monstro_${n}.ogg`, import.meta.url)).then(r => r.arrayBuffer()).then(a => c.decodeAudioData(a)).then(b => { buf[n] = b; }).catch(() => {})));
    return pedido;
  }
  // ambiente do lado escuro da Lua ("vazio cósmico"), em laço, entra e sai com fade
  let amb = null, ambBuf = null, ambPedido = null;
  function ambiente(ligar) {
    if (!som?.ctx) return; const c = som.ctx;
    if (ligar && !ambBuf && !ambPedido) ambPedido = fetch(new URL('./sons/monstro/ambiente_lado_escuro.ogg', import.meta.url)).then(r => r.arrayBuffer()).then(a => c.decodeAudioData(a)).then(b => { ambBuf = b; }).catch(() => {});
    const alvo = ligar && !som.mudo ? 0.55 : 0;
    if (alvo > 0 && !amb && ambBuf) {
      const g = c.createGain(), s = c.createBufferSource(); g.gain.value = 0.0001; s.buffer = ambBuf; s.loop = true;
      s.connect(g); g.connect(c.destination); s.start(); amb = { g, s, alvo: 0 };
    }
    if (amb && amb.alvo !== alvo) {
      amb.alvo = alvo; const t = c.currentTime; amb.g.gain.cancelScheduledValues(t); amb.g.gain.setValueAtTime(Math.max(0.0001, amb.g.gain.value), t);
      amb.g.gain.linearRampToValueAtTime(Math.max(0.0001, alvo), t + (alvo ? 3 : 1.5));
      if (!alvo) { const a0 = amb; setTimeout(() => { if (a0.alvo === 0) { try { a0.s.stop(); } catch (_) {} if (amb === a0) amb = null; } }, 1700); }
    }
  }
  return {
    carregarVozes, ambiente, ambienteAlvo: () => amb?.alvo ?? 0,
    /** toca uma voz gravada; devolve false se ainda não carregou (aí quem chamou usa o som sintetizado) */
    voz(nome, vol = 1, dist = 0) {
      if (!ok()) return true; carregarVozes();
      const b = buf[nome]; if (!b) return false;
      const c = som.ctx, g = c.createGain(), s = c.createBufferSource();
      g.gain.value = 0.9 * vol * Math.max(0, 1 - dist / 45); s.buffer = b; s.playbackRate.value = 0.96 + Math.random() * 0.08;   // nunca duas vezes iguais
      s.connect(g); g.connect(c.destination); s.start(); return true;
    },
    rugido(forca = 1) {
      if (!ok()) return; const c = som.ctx, t = c.currentTime;
      const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(95, t); o.frequency.exponentialRampToValueAtTime(48, t + 1.5);
      const n = ruido(c, 1.7), f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 520;
      const g = c.createGain(); env(c, g, t, 0.12, 1.7, 0.35 * forca);
      o.connect(f); n.connect(f); f.connect(g); g.connect(c.destination); o.start(t); n.start(t); o.stop(t + 1.75); n.stop(t + 1.75);
    },
    portal(estavel) {
      if (!ok()) return; const c = som.ctx, t = c.currentTime;
      const o = c.createOscillator(); o.type = estavel ? 'sine' : 'triangle';
      o.frequency.setValueAtTime(estavel ? 220 : 520, t); o.frequency.exponentialRampToValueAtTime(estavel ? 660 : 60, t + 2.2);
      const n = ruido(c, 2.4), f = c.createBiquadFilter(); f.type = 'bandpass'; f.frequency.setValueAtTime(estavel ? 1800 : 300, t); f.frequency.exponentialRampToValueAtTime(estavel ? 600 : 2400, t + 2.2);
      const g = c.createGain(); env(c, g, t, 0.25, 2.4, estavel ? 0.10 : 0.22);
      o.connect(g); n.connect(f); f.connect(g); g.connect(c.destination); o.start(t); n.start(t); o.stop(t + 2.5); n.stop(t + 2.5);
    },
    tiro() {
      if (!ok()) return; const c = som.ctx, t = c.currentTime;
      const o = c.createOscillator(); o.type = 'square'; o.frequency.setValueAtTime(1400, t); o.frequency.exponentialRampToValueAtTime(180, t + 0.28);
      const g = c.createGain(); env(c, g, t, 0.01, 0.3, 0.08); o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + 0.32);
    },
    baque(forca = 1) {
      if (!ok()) return; const c = som.ctx, t = c.currentTime;
      const o = c.createOscillator(); o.frequency.setValueAtTime(90, t); o.frequency.exponentialRampToValueAtTime(35, t + 0.35);
      const g = c.createGain(); env(c, g, t, 0.01, 0.4, 0.4 * forca); o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + 0.42);
    },
    mastigar() {
      if (!ok()) return; const c = som.ctx;
      for (let i = 0; i < 4; i++) {
        const t = c.currentTime + i * 0.28, n = ruido(c, 0.12), f = c.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 900 + i * 120;
        const g = c.createGain(); env(c, g, t, 0.01, 0.12, 0.12); n.connect(f); f.connect(g); g.connect(c.destination); n.start(t); n.stop(t + 0.13);
      }
    },
    brilho() { som?.tocarBeep?.(880, 0.2, 0.06); setTimeout(() => som?.tocarBeep?.(1320, 0.25, 0.05), 120); },
  };
}

// ------------------------------------------------------------------ tela de cena (tarjas, legenda, pular) e HUD da fome
function criarTela() {
  if (!document.getElementById('hp-estilo')) {
    const st = document.createElement('style'); st.id = 'hp-estilo';
    st.textContent = `
      #hp-cine { position: fixed; inset: 0; z-index: 60; pointer-events: none; }
      #hp-cine.oculto, #hp-fome.oculto, #hp-btn-portal.oculto { display: none; }
      #hp-cine .hp-tarja { position: absolute; left: 0; right: 0; height: 11vh; background: #000; transition: transform .45s ease; }
      #hp-cine .hp-cima { top: 0; } #hp-cine .hp-baixo { bottom: 0; display: flex; align-items: center; justify-content: center; }
      #hp-legenda { margin: 0 16px; color: #f4f1ea; font: 600 clamp(15px, 2.4vw, 24px)/1.3 system-ui, sans-serif; text-align: center; text-shadow: 0 2px 6px #000; opacity: 0; transition: opacity .3s; }
      #hp-legenda.visivel { opacity: 1; }
      #hp-titulo { position: absolute; top: calc(11vh + 14px); left: 18px; color: #b9a7ff; font: 700 13px/1 system-ui, sans-serif; letter-spacing: .18em; text-transform: uppercase; text-shadow: 0 1px 4px #000; }
      #hp-pular { position: absolute; right: 16px; bottom: calc(11vh + 12px); pointer-events: auto; background: rgba(0,0,0,.55); color: #fff; border: 1px solid rgba(255,255,255,.35); border-radius: 18px; padding: 8px 16px; font: 600 14px system-ui, sans-serif; }
      #hp-flash { position: absolute; inset: 0; background: #fff; opacity: 0; }
      #hp-fome { position: fixed; top: max(12px, env(safe-area-inset-top)); left: 50%; transform: translateX(-50%); z-index: 40; width: min(320px, 70vw); padding: 8px 12px; border-radius: 12px; background: rgba(5,8,18,.72); color: #e8f3d8; font: 600 13px system-ui, sans-serif; text-align: center; pointer-events: none; }
      #hp-fome i { display: block; height: 8px; margin-top: 6px; border-radius: 4px; background: linear-gradient(90deg, #6fbf3a, #c3e86a); transform-origin: left; }
      #hp-btn-portal { position: fixed; right: 18px; bottom: 210px; z-index: 45; width: 68px; height: 68px; border-radius: 50%; border: 2px solid #9ee7ff; background: radial-gradient(circle, #43217a, #0b0b24); color: #fff; font-size: 30px; box-shadow: 0 0 18px #7b5cff; }
      body.em-cine #hp-btn-portal, body.em-cine #hp-fome, body.em-cine #hud-marte-terra { display: none !important; }
    `;
    document.head.appendChild(st);
  }
  const el = document.createElement('div'); el.id = 'hp-cine'; el.className = 'oculto';
  el.innerHTML = '<div id="hp-flash"></div><div class="hp-tarja hp-cima"></div><div class="hp-tarja hp-baixo"><p id="hp-legenda"></p></div><div id="hp-titulo"></div><button id="hp-pular" type="button">Pular ▸</button>';
  document.body.appendChild(el);
  const fome = document.createElement('div'); fome.id = 'hp-fome'; fome.className = 'oculto'; fome.innerHTML = '<span>🦍 Fome do monstro: corra até ele cansar!</span><i></i>';
  document.body.appendChild(fome);
  const btn = document.createElement('button'); btn.id = 'hp-btn-portal'; btn.type = 'button'; btn.className = 'oculto'; btn.title = 'Disparar portal (F)'; btn.textContent = '🌀';
  document.body.appendChild(btn);
  return { el, flash: el.querySelector('#hp-flash'), legenda: el.querySelector('#hp-legenda'), titulo: el.querySelector('#hp-titulo'), pular: el.querySelector('#hp-pular'), fome, barra: fome.querySelector('i'), btn };
}

// ====================================================================================================
export class HistoriaPortal {
  /**
   * g: { scene, camera, base, toast, som, jogador, vida, pers() → Object3D do personagem, tocarAcao(nome, {loop}),
   *      travar(v), definirCam(yaw, pitch), alturaChao(x, z), colidir(x, z, r), supMarte, lua, origemMarte, origemLua,
   *      irLadoEscuro(x, z, ry) (async), voltarMarte(x, z, ry) (async), guardarArmas() }
   */
  constructor(g) {
    this.g = g;
    this.raiz = new THREE.Group(); this.raiz.name = 'HistoriaPortal'; g.scene.add(this.raiz);
    this.fase = 'bloqueada';          // bloqueada | portao | com_arma | fuga | caido | amigo | fim
    this.forcado = /[?&]portal\b/.test(location.search);
    this.t = 0; this.cine = null; this.controlaPose = false;
    this.sons = criarSons(g.som);
    this.tela = criarTela();
    this.tela.pular.addEventListener('click', () => this.pularCine());
    this.tela.btn.addEventListener('click', e => { e.preventDefault(); this.disparar(); });
    this.carregado = false; this._carga = null;
    this.energia = 100; this.tAtaque = 0; this.empurrao = null; this.armaDaMao = null;
    this.armaNaAreia = false;
    // cérebro plástico do monstro: guarda o que ele sente pelo astronauta e muda o comportamento dele
    let arm = null; try { arm = globalThis.localStorage; } catch { arm = null; }
    this.cerebro = new CerebroMonstro(arm);
    if (/[?&]cerebrozero\b/.test(location.search)) this.cerebro.apagar(); else this.cerebro.carregar();
    this._cbAcum = 0; this._cbSalvar = 0; this._monGesto = 0; this._tCarinho = 0; this._longe = false; this._avisoFome = 0;
    this._montarCenario();
  }

  // ---------------------------------------------------------------- cenário fixo: portão antigo em Marte, portais, banana
  _montarCenario() {
    const { origemMarte } = this.g;
    this.grpMarte = new THREE.Group(); this.raiz.add(this.grpMarte);
    this.portao = new THREE.Group(); this.grpMarte.add(this.portao);
    const pedra = new THREE.MeshStandardMaterial({ color: 0x5b4636, roughness: 0.92 });
    this.matRunas = new THREE.MeshStandardMaterial({ color: 0x1a1030, emissive: 0x8f6bff, emissiveIntensity: 0.05, roughness: 0.6 });
    const arco = new THREE.Mesh(new THREE.TorusGeometry(2.7, 0.36, 10, 40), pedra); arco.position.y = 3.0; this.portao.add(arco);
    const runas = new THREE.Mesh(new THREE.TorusGeometry(2.7, 0.13, 6, 40), this.matRunas); runas.position.set(0, 3.0, 0.3); this.portao.add(runas);
    for (const sx of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.7, 1.2), pedra); b.position.set(sx * 2.4, 0.2, 0); b.rotation.z = sx * 0.12; this.portao.add(b); }
    for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; const p = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.5, 0.2), pedra); p.position.set(Math.cos(a) * 2.7, 3.0 + Math.sin(a) * 2.7, 0); p.rotation.z = a; this.portao.add(p); }
    // pedestal com a arma dentro de um cristal
    this.pedestal = new THREE.Group(); this.grpMarte.add(this.pedestal);
    const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.55, 1.0, 8), pedra); ped.position.y = 0.5; this.pedestal.add(ped);
    this.cristal = new THREE.Mesh(new THREE.IcosahedronGeometry(0.42, 0), new THREE.MeshStandardMaterial({ color: 0x9fe8ff, emissive: 0x2a7aa0, emissiveIntensity: 0.6, transparent: true, opacity: 0.45, roughness: 0.1 }));
    this.cristal.position.y = 1.55; this.pedestal.add(this.cristal);
    this.luzPed = new THREE.PointLight(0x7fd8ff, 6, 9, 1.8); this.luzPed.position.y = 1.7; this.pedestal.add(this.luzPed);
    // farol para achar o portão de longe
    this.farol = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 140, 12, 1, true), new THREE.MeshBasicMaterial({ color: 0x9f7bff, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide }));
    this.farol.position.y = 70; this.pedestal.add(this.farol);
    // posições no mundo (o chão de Marte só existe depois de carregar: ver _assentarMarte)
    this.pPortao = V(origemMarte.x + PORTAO_MARTE.x, 0, origemMarte.z + PORTAO_MARTE.z);
    const n = V(-PORTAO_MARTE.x, 0, -PORTAO_MARTE.z).normalize();               // o portão olha para o pouso
    this.nPortao = n;
    this.portao.position.copy(this.pPortao); this.portao.rotation.y = Math.atan2(n.x, n.z);
    this.pPedestal = this.pPortao.clone().addScaledVector(n, 2.6);
    this.pedestal.position.copy(this.pPedestal);
    this.grpMarte.visible = false;

    this.buraco = criarPortal(false); this.raiz.add(this.buraco.g);
    this.estavel = criarPortal(true); this.raiz.add(this.estavel.g);
    this.rasgo = criarPortal(false); this.raiz.add(this.rasgo.g);                   // por onde o astronauta chega na Lua
    this.banana = criarBanana(); this.raiz.add(this.banana);
    this.bola = new THREE.Sprite(new THREE.SpriteMaterial({ map: texBrilho('rgba(180,120,255,1)'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    this.bola.scale.setScalar(0.7); this.bola.visible = false; this.raiz.add(this.bola);
    // poeira puxada pelo buraco de minhoca / levantada pela queda
    const n2 = 90, geo = new THREE.BufferGeometry(); this._pPos = new Float32Array(n2 * 3); this._pVid = new Float32Array(n2);
    geo.setAttribute('position', new THREE.BufferAttribute(this._pPos, 3));
    this.particulas = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xd9a77a, size: 0.12, transparent: true, opacity: 0.8, depthWrite: false }));
    this.particulas.frustumCulled = false; this.particulas.visible = false; this.raiz.add(this.particulas);
    this._pDados = Array.from({ length: n2 }, () => ({ p: V(), v: V(), vida: 0 }));
    // farol de cabeça do astronauta no lado escuro
    this.lanterna = new THREE.SpotLight(0xdfe8ff, 0, 38, 0.52, 0.45, 1.4); this.lanterna.add(this.lanterna.target); this.lanterna.target.position.set(0, -0.15, 1);
    this.luzAmbJog = new THREE.PointLight(0x6d7fb0, 0, 10, 1.5);
    this.luzMon = new THREE.PointLight(0x8fa8ff, 0, 14, 1.4);                     // luar fraco no monstro: dá para ver a silhueta no escuro
    this.raiz.add(this.lanterna, this.luzAmbJog, this.luzMon);
  }

  _assentarMarte() {
    const sm = this.g.supMarte; if (!sm?.carregado) return;
    this.portao.position.y = sm.altura(this.pPortao.x, this.pPortao.z) - 0.25;
    this.pPedestal.y = sm.altura(this.pPedestal.x, this.pPedestal.z); this.pedestal.position.y = this.pPedestal.y - 0.05;
  }

  // ---------------------------------------------------------------- modelos (a arma e o monstro) só quando precisar
  carregar() {
    if (this._carga) return this._carga;
    const gl = new GLTFLoader(), base = this.g.base;
    this._carga = (async () => {
      const arma = await gl.loadAsync(`${base}/objetos/armas/pistola_portal.glb`);
      const prepArma = o => { o.traverse(m => { if (m.isMesh) { m.castShadow = false; m.frustumCulled = false; } }); return o; };
      this.arma = prepArma(arma.scene); this.arma.visible = false; this.raiz.add(this.arma);              // a que fica com o astronauta
      this.armaPed = prepArma(arma.scene.clone(true)); this.armaPed.visible = true; this.armaPed.position.y = 1.55; this.armaPed.scale.setScalar(1.3); this.pedestal.add(this.armaPed);
      this.armaCaida = prepArma(arma.scene.clone(true)); this.armaCaida.visible = false; this.raiz.add(this.armaCaida);
      this.armaMonstro = prepArma(arma.scene.clone(true)); this.armaMonstro.scale.setScalar(1.7); this.armaMonstro.visible = false; this.raiz.add(this.armaMonstro);
      this.brilhoCaida = new THREE.PointLight(0x7fd8ff, 0, 6, 1.6); this.raiz.add(this.brilhoCaida);
      const m = await gl.loadAsync(`${base}/personagens/monstro_lunar/monstro_lunar.glb`);
      const mon = m.scene; mon.name = 'Monstro';
      mon.traverse(o => {
        if (o.isBone) { const nm = o.name.replace(/[.]/g, ''); if (nm === 'MaoL') this.ossoMaoMon = o; if (nm === 'MaoR') this.ossoMaoMonD = o; if (nm === 'Cabeca') this.ossoCabMon = o; }
        if (!o.isMesh) return;
        o.frustumCulled = false; o.castShadow = false; o.receiveShadow = false;
        const mt = o.material;
        if (mt?.name === 'Pelo' || /pelo/i.test(o.name)) { mt.transparent = false; mt.alphaTest = 0.5; mt.depthWrite = true; mt.side = THREE.DoubleSide; }
      });
      this.monstro = mon; mon.visible = false; this.raiz.add(mon);
      // sombra de contato (o monstro não projeta sombra, para poupar o celular)
      const c = document.createElement('canvas'); c.width = c.height = 64; const g2 = c.getContext('2d'); const r = g2.createRadialGradient(32, 32, 2, 32, 32, 30); r.addColorStop(0, 'rgba(0,0,0,0.55)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g2.fillStyle = r; g2.fillRect(0, 0, 64, 64);
      this.sombraMon = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 2.6), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
      this.sombraMon.rotation.x = -Math.PI / 2; this.sombraMon.visible = false; this.raiz.add(this.sombraMon);
      this.mixer = new THREE.AnimationMixer(mon); this.clips = {};
      for (const a of m.animations) this.clips[a.name] = this.mixer.clipAction(a);
      this.mon = { x: 0, z: 0, ry: 0, acao: '', vel: 0 };
      this.sons.carregarVozes();
      this.carregado = true;
    })().catch(e => { console.warn('história do portal: falha ao carregar', e); this._carga = null; throw e; });
    return this._carga;
  }

  _monAcao(nome, { loop = true, fade = 0.25, vel = 1 } = {}) {
    const a = this.clips?.[nome]; if (!a || this.mon.acao === nome) { if (a) a.timeScale = vel; return; }
    const ant = this.clips[this.mon.acao];
    a.reset(); a.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, Infinity); a.clampWhenFinished = !loop; a.timeScale = vel; a.play();
    if (ant) ant.crossFadeTo(a, fade, false);
    this.mon.acao = nome;
  }
  _monPos() { return V(this.mon.x, this.g.alturaChao(this.mon.x, this.mon.z) ?? 0, this.mon.z); }
  _monFrente() { return V(Math.sin(this.mon.ry), 0, Math.cos(this.mon.ry)); }
  _monCabeca() { if (this.ossoCabMon) return this.ossoCabMon.getWorldPosition(V()); return this._monPos().add(V(0, 2.3, 0)).addScaledVector(this._monFrente(), 0.6); }

  // ---------------------------------------------------------------- jogador
  get j() { return this.g.jogador; }
  _jPos() { return V(this.j.x, this.j.y, this.j.z); }
  _jFrente() { return V(Math.sin(this.j.ry), 0, Math.cos(this.j.ry)); }
  _maoJog() {
    const p = this.g.pers(); if (!p) return this._jPos().add(V(0, 1.0, 0));
    const o = p.getObjectByName('MaoD') || p.getObjectByName('hand_r');
    if (!o) return this._jPos().add(V(0, 1.0, 0)).addScaledVector(this._jFrente(), 0.35);
    p.updateWorldMatrix(true, true); return o.getWorldPosition(V());
  }
  _mochila() { return this._jPos().add(V(0, 1.25, 0)).addScaledVector(this._jFrente(), -0.32); }
  _colocarJog(x, z, ry) {
    const j = this.j; j.x = x; j.z = z; j.ry = ry; j.y = this.g.alturaChao(x, z) ?? j.y; j.vy = 0; j.noChao = true; j.yPico = j.y;
    const p = this.g.pers(); if (p) { p.position.set(j.x, j.y, j.z); p.rotation.set(0, ry, 0); }
  }

  get temArma() { return (this.fase === 'com_arma' || this.fase === 'amigo' || this.fase === 'fim') && (!!this.g.supMarte?.ativa || !!this.g.lua?.ativa); }
  get cineAtiva() { return !!this.cine; }

  // ---------------------------------------------------------------- interações [E]
  interacao(x, z, emVeiculo) {
    if (this.cine || emVeiculo) return null;
    const sm = this.g.supMarte;
    if (this.fase === 'portao' && sm?.ativa && Math.hypot(x - this.pPedestal.x, z - this.pPedestal.z) < 3.2) {
      return { texto: '[E] 🌀 Tocar o cristal do portão antigo', fazer: () => this._cenaArma() };
    }
    if (this.fase === 'caido' && this.g.lua?.ativa && this.monstro && Math.hypot(x - this.mon.x, z - this.mon.z) < 4.6) {
      return { texto: '[E] 🍌 Dar uma banana da mochila', fazer: () => this._cenaBanana() };
    }
    if (this.fase === 'fim' && sm?.ativa && this.monstro?.visible && !this.armaNaAreia && this._monGesto <= 0 && Math.hypot(x - this.mon.x, z - this.mon.z) < 4.2) {
      if (this.cerebro.emo.fome > 0.45) return { texto: '[E] 🍌 Dar uma banana ao seu amigo', fazer: () => this._gestoMon('banana') };
      if (this.t > this._tCarinho) return { texto: '[E] 🤚 Fazer carinho no seu amigo', fazer: () => this._gestoMon('carinho') };
    }
    if (this.fase === 'fim' && sm?.ativa && this.armaNaAreia && Math.hypot(x - this.armaCaida.position.x, z - this.armaCaida.position.z) < 2.4) {
      return { texto: '[E] 🔫 Pegar a arma de portais que caiu', fazer: () => { this.armaNaAreia = false; this.armaCaida.visible = false; this.brilhoCaida.intensity = 0; this.sons.brilho(); this.g.toast('🌀 Você recuperou a primeira arma de portais. Agora tem as duas!'); } };
    }
    return null;
  }

  /** [F] ou 🌀 */
  disparar() {
    if (this.cine || !this.temArma || this.g.jogador.veiculo) return false;
    if (this.fase === 'com_arma') { if (!this.g.supMarte?.ativa) { this.g.toast('🌀 A arma de portais só reage perto do portão antigo, em Marte.'); return false; } this._cenaBuraco(); return true; }
    if (this.fase === 'amigo') { if (!this.g.lua?.ativa) return false; this._cenaRetorno(); return true; }
    if (this.fase === 'fim') { this.g.toast('🌀 A arma está sem carga. O portal estável gastou toda a energia dela.'); return false; }
    return false;
  }

  // ---------------------------------------------------------------- motor das cenas
  /** planos: [{ dur, titulo?, legenda?, cam(u) → {p, a, fov}, inicio?(), quadro?(u, dt), espera?: async fn }] */
  _cena(nome, planos, aoFim) {
    this.cine = { nome, planos, i: -1, t: 0, aoFim, esperando: false };
    this.controlaPose = true;
    this.g.travar(true);
    this.tela.el.classList.remove('oculto'); document.body.classList.add('em-cine');
    document.getElementById('tela-dano')?.classList.remove('visivel');
    this.tela.titulo.textContent = nome;
    this._proxPlano();
  }
  _proxPlano() {
    const c = this.cine; c.i++; c.t = 0;
    if (c.i >= c.planos.length) { this._fimCena(); return; }
    const pl = c.planos[c.i];
    this.tela.legenda.textContent = pl.legenda || ''; this.tela.legenda.classList.toggle('visivel', !!pl.legenda);
    pl.inicio?.();
    if (pl.espera) {
      c.esperando = true; this.tela.flash.style.background = pl.cor || '#000'; this.tela.flash.style.opacity = '1';
      Promise.resolve(pl.espera()).catch(e => console.warn(e)).finally(() => { c.esperando = false; if (this.cine === c) this._proxPlano(); });
    }
  }
  _fimCena() {
    const c = this.cine; if (!c) return;
    this.cine = null; this.controlaPose = false;
    this.tela.el.classList.add('oculto'); this.tela.flash.style.opacity = '0'; document.body.classList.remove('em-cine');
    const p = this.g.pers(); if (p) p.rotation.x = p.rotation.z = 0;
    this.g.travar(false);
    c.aoFim?.();
  }
  /** pula para o fim: executa o que falta de cada plano (inclusive as trocas de mundo) sem animar */
  pularCine() {
    const c = this.cine; if (!c || c.pulando) return;
    c.pulando = true;
    (async () => {
      if (c.esperando) await new Promise(r => { const ch = () => (c.esperando ? setTimeout(ch, 50) : r()); ch(); });
      for (let k = c.i + 1; k < c.planos.length; k++) {
        const pl = c.planos[k]; c.i = k; pl.inicio?.(); pl.quadro?.(1, 0);
        if (pl.espera) { try { await pl.espera(); } catch (e) { console.warn(e); } }
      }
      if (c.planos[c.i] && !c.planos[c.i].espera) c.planos[c.i].quadro?.(1, 0);
      c.i = c.planos.length; this._fimCena();
    })();
  }

  // ---------------------------------------------------------------- CENA 1: o portão acorda e a arma vem para a mão
  _cenaArma() {
    const n = this.nPortao, lado = V(-n.z, 0, n.x), P = this.pPedestal.clone();
    const jx = P.x + n.x * 1.5, jz = P.z + n.z * 1.5; const ry = Math.atan2(-n.x, -n.z);
    this.g.guardarArmas(); this._colocarJog(jx, jz, ry); this.g.tocarAcao('ParadoPro');
    const centro = this.portao.position.clone().add(V(0, 3.0, 0));
    const armaIni = this.pedestal.position.clone().add(V(0, 1.55, 0));
    this._cena('O portão antigo', [
      { dur: 3.0, legenda: 'Um portão antigo… e ele acordou.',
        inicio: () => this.sons.portal(true),
        cam: u => ({ p: P.clone().addScaledVector(n, 9 - u * 1.5).addScaledVector(lado, 4).setY(P.y + 1.0 + u * 0.6), a: centro, fov: 50 }),
        quadro: u => { this.matRunas.emissiveIntensity = 0.05 + 2.4 * suave(u); this.luzPed.intensity = 6 + 10 * u; } },
      { dur: 2.8, legenda: 'Dentro do cristal: uma arma que abre portais.',
        cam: u => ({ p: armaIni.clone().addScaledVector(lado, 1.25).addScaledVector(n, 0.85).add(V(0, 0.22, 0)), a: armaIni.clone().lerp(this._maoJog(), suave((u - 0.62) / 0.38) * 0.7), fov: 40 }),
        quadro: u => {
          const k = suave((u - 0.28) / 0.22); this.cristal.scale.setScalar(1 - k); this.cristal.visible = k < 0.99;
          if (u > 0.3 && !this._estourou) { this._estourou = true; this.sons.brilho(); this._emitirPoeira(armaIni, 26, 2.2, 0x9fe8ff); }
          const m = suave((u - 0.62) / 0.38);
          if (this.armaPed) { this.armaPed.position.copy(V(0, 1.55, 0).lerp(this.pedestal.worldToLocal(this._maoJog()), m)); this.armaPed.rotation.y = (1 - m) * (0.6 + u * 2.5); }
        } },
      { dur: 2.2, legenda: 'Aperte F (ou 🌀) para disparar.',
        inicio: () => { if (this.armaPed) this.armaPed.visible = false; this.fase = 'com_arma'; },
        cam: u => { const f = this._jFrente(), s = V(-f.z, 0, f.x); return { p: this._jPos().addScaledVector(f, -2.4).addScaledVector(s, -0.9).add(V(0, 1.75, 0)), a: this._jPos().addScaledVector(f, 4).add(V(0, 1.3 + u * 0.4, 0)), fov: 46 }; } },
    ], () => {
      this.fase = 'com_arma'; this.cristal.visible = false; if (this.armaPed) this.armaPed.visible = false;
      this.g.toast('🌀 Arma de portais! Aperte F (ou o botão 🌀) para disparar um portal.');
    });
  }

  // ---------------------------------------------------------------- CENA 2: buraco de minhoca, a arma cai, o astronauta é sugado
  _cenaBuraco() {
    const f = this._jFrente(), s = V(-f.z, 0, f.x), J0 = this._jPos(), ry0 = this.j.ry;
    const W = J0.clone().addScaledVector(f, 9); W.y = (this.g.alturaChao(W.x, W.z) ?? J0.y) + 2.4;
    this.buraco.g.position.copy(W); this.buraco.g.rotation.set(0, Math.atan2(f.x, f.z), 0);
    const boca = this._maoJog();
    const queda = J0.clone().addScaledVector(f, 1.2).addScaledVector(s, 0.5); queda.y = this.g.alturaChao(queda.x, queda.z) ?? J0.y;
    this.sons.tiro(); this.carregar().catch(() => {});
    let tt = 0, soltou = false;
    const posArmaSolta = V();
    this._cena('Buraco de minhoca', [
      { dur: 1.7, legenda: 'Não era um portal comum…',
        inicio: () => { this.bola.visible = true; },
        cam: u => ({ p: J0.clone().addScaledVector(s, 7.5).addScaledVector(f, 2.5).add(V(0, 1.6, 0)), a: J0.clone().lerp(W, 0.55).add(V(0, 1.2, 0)), fov: 52 }),
        quadro: (u, dt) => {
          tt += dt; this.bola.position.copy(boca).lerp(W, clamp(u / 0.25, 0, 1)); this.bola.visible = u < 0.28;
          if (u >= 0.25 && !this._abriuBuraco) { this._abriuBuraco = true; this.sons.portal(false); }
          this.buraco.definir(suave((u - 0.25) / 0.6), 2.4, tt); this._sugarPoeira(W, dt, 6);
        } },
      { dur: 2.1, legenda: 'A força puxa tudo… a arma escapa da mão!',
        cam: u => ({ p: J0.clone().addScaledVector(f, -3.6).addScaledVector(s, -1.6).add(V(0, 1.4, 0)), a: J0.clone().lerp(W, 0.4).add(V(0, 1.4, 0)), fov: 50 }),
        quadro: (u, dt) => {
          tt += dt; this.buraco.definir(1, 2.6, tt); this._sugarPoeira(W, dt, 10);
          const d = suave(u) * 0.35, j = J0.clone().lerp(W, d); this.j.x = j.x; this.j.z = j.z; this.j.ry = ry0;
          const p = this.g.pers(); if (p) { p.rotation.x = -0.35 * suave(u); }
          this.g.tocarAcao('CorrerSprint');
          if (u > 0.55 && !soltou) { soltou = true; this.sons.baque(0.5); }
          if (soltou) { this.armaNaAreia = true; const k = clamp((u - 0.55) / 0.4, 0, 1); posArmaSolta.copy(this._maoJog()).lerp(queda, suave(k)); posArmaSolta.y += Math.sin(k * Math.PI) * 0.6; if (this.armaCaida) { this.armaCaida.visible = true; this.armaCaida.position.copy(posArmaSolta); this.armaCaida.rotation.set(k * 4, ry0 + k * 3, k * 1.5); } }
        } },
      { dur: 1.8, legenda: '…e o buraco de minhoca o engoliu.',
        inicio: () => { if (this.armaCaida) { this.armaCaida.position.copy(queda).add(V(0, 0.06, 0)); this.armaCaida.rotation.set(0, ry0 + 1.2, Math.PI / 2); } this.brilhoCaida.position.copy(queda).add(V(0, 0.4, 0)); this.brilhoCaida.intensity = 4; this.fase = 'sugado'; },
        cam: u => ({ p: queda.clone().addScaledVector(f, -1.3).addScaledVector(s, -1.0).add(V(0, 0.35, 0)), a: W.clone().lerp(queda, 0.15), fov: 46 }),
        quadro: (u, dt) => {
          tt += dt; this.buraco.definir(1 - suave((u - 0.85) / 0.15) * 0.2, 2.7, tt); this._sugarPoeira(W, dt, 10);
          const k = suave(u), j = J0.clone().lerp(W, 0.35 + 0.65 * k); this.j.x = j.x; this.j.z = j.z; this.j.y = lerp(J0.y, W.y - 0.7, suave(k * 1.3));
          const p = this.g.pers(); if (p) { p.position.set(this.j.x, this.j.y, this.j.z); p.rotation.x = -0.35 - k * 1.6; p.rotation.z = k * 5; p.scale.setScalar(1 - 0.85 * suave((u - 0.6) / 0.4)); }
          this.tela.flash.style.background = '#fff'; this.tela.flash.style.opacity = String(suave((u - 0.75) / 0.25));
        } },
      { dur: 0.1, cor: '#fff', espera: async () => {
          const p = this.g.pers(); if (p) { p.scale.setScalar(1); p.rotation.set(0, 0, 0); }
          this.buraco.definir(0, 1, 0); this.particulas.visible = false;
          await this.carregar();
          const o = this.g.origemLua; const x = o.x + CHEGADA_LUA.x, z = o.z + CHEGADA_LUA.z;
          await this.g.irLadoEscuro(x, z, 0.6);
          this.raiz.visible = true; this.grpMarte.visible = false;
          this._prepararLadoEscuro(x, z);
        } },
    ], null);
    // a cena 3 continua direto (sem devolver o controle)
    this.cine.aoFim = () => this._cenaChegada();
  }

  // ---------------------------------------------------------------- lado escuro: luz, monstro e a cena 3
  _prepararLadoEscuro(x, z) {
    this.chegada = V(x, this.g.alturaChao(x, z) ?? 0, z);
    const d = V(1, 0, 0.6).normalize();
    this.mon.x = x + d.x * 26; this.mon.z = z + d.z * 26; this.mon.ry = Math.atan2(-d.x, -d.z);
    this.monstro.visible = true; this.sombraMon.visible = true; this.armaMonstro.visible = true; this.mon.acao = '';
    this._monAcao('Parado', { fade: 0 });
    this.energia = 100; this.tAtaque = 0; this.empurrao = null;
    this._colocarJog(x, z, Math.atan2(d.x, d.z));
    this.g.definirCam(this.j.ry, 0.2);
    // a Terra nunca aparece no céu do lado oculto da Lua
    this.g.lua.raiz.traverse(o => { if (o.isMesh && o.geometry?.parameters?.radius >= 84 && o.geometry.parameters.radius <= 90) { o.userData.hpVis ??= o.visible; o.visible = false; } });
  }
  _restaurarTerra() { this.g.lua?.raiz?.traverse(o => { if (o.userData.hpVis !== undefined) { o.visible = o.userData.hpVis; delete o.userData.hpVis; } }); }

  _cenaChegada() {
    const A = this.chegada.clone(), dMon = V(this.mon.x - A.x, 0, this.mon.z - A.z).normalize(), lado = V(-dMon.z, 0, dMon.x);
    const rasgoP = A.clone().addScaledVector(dMon, -4).add(V(0, 1.6, 0));
    this.rasgo.g.position.copy(rasgoP); this.rasgo.g.rotation.set(0, Math.atan2(dMon.x, dMon.z), 0);
    let tt = 0;
    this._cena('Lado escuro da Lua', [
      { dur: 2.6, legenda: 'O lado escuro da Lua. Sem Sol. Sem a Terra no céu.',
        inicio: () => { this.tela.flash.style.opacity = '0'; this.sons.portal(false); },
        cam: u => ({ p: A.clone().addScaledVector(lado, 7.5).addScaledVector(dMon, -1.5).add(V(0, 1.6, 0)), a: A.clone().addScaledVector(dMon, -1.5).add(V(0, 1.0, 0)), fov: 50 }),
        quadro: (u, dt) => {
          tt += dt; this.rasgo.definir(u < 0.7 ? suave(u / 0.15) : 1 - suave((u - 0.7) / 0.3), 1.3, tt);
          const k = clamp((u - 0.12) / 0.45, 0, 1), voo = rasgoP.clone().lerp(A, k);
          this.j.x = voo.x; this.j.z = voo.z; this.j.y = voo.y + Math.sin(k * Math.PI) * 0.8 - (k >= 1 ? 0 : 0);
          if (k >= 1) this.j.y = A.y;
          const p = this.g.pers(); if (p) { p.position.set(this.j.x, this.j.y, this.j.z); p.rotation.x = k < 1 ? -1.2 * (1 - k) : 0; }
          if (k >= 1 && !this._pousou) { this._pousou = true; this.sons.baque(0.8); this._emitirPoeira(A, 30, 1.6, 0x8f8a84); this.g.tocarAcao('AcrobaciaRolar', { loop: false }); }
          if (u > 0.85) this.g.tocarAcao('ParadoPro');
        } },
      { dur: 2.3, legenda: 'Tem alguém aqui…',
        inicio: () => this.g.tocarAcao('ParadoPro'),
        cam: u => ({ p: A.clone().addScaledVector(dMon, -2.6).addScaledVector(lado, -0.8).add(V(0, 1.8, 0)), a: this._monPos().add(V(0, 1.8 + u * 0.4, 0)), fov: 44 - u * 10 }) },
      { dur: 2.8, legenda: 'Faminto. Preso aqui há muito tempo, desde que um portal também o puxou.',
        inicio: () => { this._monAcao('Rugir', { loop: false, fade: 0.2 }); setTimeout(() => this._voz('rugido', 1), 350); },
        cam: u => { const M = this._monPos(), fM = this._monFrente(); return { p: M.clone().addScaledVector(fM, 4.4 - u * 0.8).add(V(0, 1.1, 0)), a: this._monCabeca(), fov: 40 }; } },
    ], () => {
      this.fase = 'fuga'; this._pousou = false;
      this.tela.fome.classList.remove('oculto');
      this.g.toast('🏃 CORRA! Não dá para lutar com ele. Fuja até a fome deixá-lo sem forças.');
    });
  }

  // ---------------------------------------------------------------- CENA 4: sem forças, ele cai
  _cenaCaiu() {
    this.tela.fome.classList.add('oculto'); this.atacando = 0; this.empurrao = null;
    const lado = () => { const f = this._monFrente(); return V(-f.z, 0, f.x); };
    this._cena('Sem forças', [
      { dur: 2.4, legenda: 'Sem comer há tanto tempo, ele não aguenta mais.',
        inicio: () => { this._monAcao('Cansado', { fade: 0.4 }); this.g.tocarAcao('ParadoPro'); this._voz('fome', 0.9); },
        cam: u => { const M = this._monPos(); return { p: M.clone().addScaledVector(lado(), 3.6).addScaledVector(this._monFrente(), 3.2).add(V(0, 1.5, 0)), a: M.clone().add(V(0, 1.5, 0)), fov: 46 }; } },
      { dur: 2.4, legenda: 'Caiu de cansaço.',
        inicio: () => { this._monAcao('Cair', { loop: false, fade: 0.2 }); setTimeout(() => { this.sons.baque(1); this._emitirPoeira(this._monPos(), 34, 2.4, 0x8f8a84); }, 900); },
        cam: u => { const M = this._monPos(), f = this._monFrente(); const p = M.clone().addScaledVector(f, 4.4).addScaledVector(lado(), 2.2); p.y = (this.g.alturaChao(p.x, p.z) ?? M.y) + 1.1; return { p, a: M.clone().addScaledVector(f, 1.2).add(V(0, 0.7, 0)), fov: 46 }; },
        quadro: u => { if (u > 0.95) this._monAcao('Deitado', { fade: 0.3 }); } },
    ], () => {
      this.fase = 'caido'; this._monAcao('Deitado', { fade: 0.2 });
      this.g.toast('🍌 Ele caiu de fome. Chegue perto e dê uma banana da mochila [E].');
    });
  }

  // ---------------------------------------------------------------- CENA 5: a banana, a amizade e a arma do monstro
  _cenaBanana() {
    const M = this._monPos(), f = this._monFrente(), lado = V(-f.z, 0, f.x);
    const ponto = M.clone().addScaledVector(f, 2.6);
    this._colocarJog(ponto.x, ponto.z, Math.atan2(-f.x, -f.z)); this.g.tocarAcao('ParadoPro');
    const boca = () => { const c = this._monCabeca(); return c.addScaledVector(this._monFrente(), 0.32).add(V(0, -0.12, 0)); };
    this._cena('Uma banana', [
      { dur: 2.3, legenda: 'Uma banana da mochila…',
        inicio: () => { this.banana.visible = true; this.banana.scale.setScalar(1); },
        cam: u => { const jf = this._jFrente(), js = V(-jf.z, 0, jf.x); return { p: this._jPos().addScaledVector(jf, -1.9).addScaledVector(js, 1.1).add(V(0, 1.7, 0)), a: this._jPos().add(V(0, 1.15, 0)).addScaledVector(jf, 0.6), fov: 42 }; },
        quadro: u => { const k = suave(u / 0.8); this.banana.position.copy(this._mochila().lerp(this._maoJog(), k)); this.banana.rotation.set(0, this.j.ry + u * 2, 0.6); } },
      { dur: 2.8, legenda: 'Nham.',
        inicio: () => { this._monAcao('Comer', { fade: 0.5 }); this.cerebro.perceber('deu_banana', 1); },
        cam: u => ({ p: M.clone().addScaledVector(lado, 4.6).addScaledVector(f, 2.2).add(V(0, 1.5, 0)), a: M.clone().addScaledVector(f, 1.4).add(V(0, 1.5, 0)), fov: 44 }),
        quadro: u => {
          const mao = this.ossoMaoMonD ? this.ossoMaoMonD.getWorldPosition(V()) : boca();
          const k1 = suave(u / 0.3); const pos = this._maoJog().lerp(mao, k1);
          if (u > 0.3) pos.copy(mao);
          this.banana.position.copy(pos); this.banana.scale.setScalar(1.6 * (1 - suave((u - 0.55) / 0.35)) + (u < 0.3 ? -0.6 * (1 - k1) : 0));
          if (u > 0.5 && !this._mastigou) { this._mastigou = true; this.sons.mastigar(); }
        } },
      { dur: 2.8, legenda: 'Agora ele é seu amigo.',
        inicio: () => { this.banana.visible = false; this._monAcao('Feliz', { fade: 0.3 }); setTimeout(() => this._voz('grunhido_feliz', 0.9), 300); },
        cam: u => ({ p: M.clone().addScaledVector(f, 5.6 - u * 0.6).addScaledVector(lado, -1.2).add(V(0, 1.0, 0)), a: M.clone().add(V(0, 1.9, 0)), fov: 46 }) },
      { dur: 2.6, legenda: 'Ele guardou a arma de portais esse tempo todo.',
        inicio: () => { this._monAcao('Parado', { fade: 0.4 }); },
        cam: u => ({ p: this._jPos().clone().lerp(M, 0.5).addScaledVector(lado, 3.4).add(V(0, 1.6, 0)), a: this._jPos().clone().lerp(M, 0.45).add(V(0, 1.2, 0)), fov: 44 }),
        quadro: u => {
          const k = suave((u - 0.15) / 0.7);
          this._armaNoMonstro = k <= 0;
          if (k > 0 && this.armaMonstro) { const de = this.ossoMaoMon ? this.ossoMaoMon.getWorldPosition(V()) : M.clone().add(V(0, 1, 0)); this.armaMonstro.position.copy(de.lerp(this._maoJog(), k)); this.armaMonstro.scale.setScalar(lerp(1.7, 1, k)); }
          if (u > 0.92) { this.armaMonstro.visible = false; this.fase = 'amigo'; }
        } },
    ], () => {
      this._mastigou = false; this.banana.visible = false; if (this.armaMonstro) this.armaMonstro.visible = false; this._armaNoMonstro = false;
      this.fase = 'amigo'; this._monAcao('Parado');
      this.g.toast('🌀 Ele é seu amigo! Aperte F (ou 🌀) para abrir um portal estável de volta a Marte.');
    });
    this._armaNoMonstro = true;
  }

  // ---------------------------------------------------------------- CENA 6: portal estável e a volta para Marte
  _cenaRetorno() {
    const f = this._jFrente(), s = V(-f.z, 0, f.x), J0 = this._jPos();
    const P = J0.clone().addScaledVector(f, 7); P.y = (this.g.alturaChao(P.x, P.z) ?? J0.y) + 2.1;
    this.estavel.g.position.copy(P); this.estavel.g.rotation.set(0, Math.atan2(f.x, f.z), 0);
    // o monstro fica ao lado do jogador, os dois de frente para o portal
    const M0 = J0.clone().addScaledVector(s, 2.2).addScaledVector(f, -0.6); this.mon.x = M0.x; this.mon.z = M0.z; this.mon.ry = this.j.ry;
    const boca = this._maoJog(); let tt = 0;
    // saída em Marte: perto de onde a primeira arma caiu
    const om = this.g.origemMarte;
    const ref = this.armaNaAreia ? this.armaCaida.position.clone() : V(om.x + PORTAO_MARTE.x, 0, om.z + PORTAO_MARTE.z);
    const Q = ref.clone().add(V(5, 0, -4));
    const dirQ = V(ref.x - Q.x, 0, ref.z - Q.z).normalize();
    this._cena('Portal estável', [
      { dur: 2.2, legenda: 'Dessa vez, um portal estável.',
        inicio: () => { this.sons.tiro(); this.bola.visible = true; this.g.tocarAcao('ParadoPro'); },
        cam: u => ({ p: J0.clone().addScaledVector(f, -4.2).addScaledVector(s, 1.0).add(V(0, 2.0, 0)), a: P, fov: 50 }),
        quadro: (u, dt) => {
          tt += dt; this.bola.position.copy(boca).lerp(P, clamp(u / 0.22, 0, 1)); this.bola.visible = u < 0.24;
          if (u > 0.22 && !this._abriuEst) { this._abriuEst = true; this.sons.portal(true); }
          this.estavel.definir(suave((u - 0.22) / 0.5), 2.0, tt); this._monAcao('Parado');
        } },
      { dur: 2.8, legenda: 'De volta pra casa. Juntos.',
        cam: u => ({ p: J0.clone().addScaledVector(f, -6.5).addScaledVector(s, 3).add(V(0, 2.4, 0)), a: P.clone().add(V(0, -0.6, 0)), fov: 46 }),
        quadro: (u, dt) => {
          tt += dt; this.estavel.definir(1, 2.0, tt);
          const k = suave(u), alvoJ = P.clone().addScaledVector(s, -0.4), alvoM = P.clone().addScaledVector(s, 0.6);
          const j = J0.clone().lerp(alvoJ, k), m = M0.clone().lerp(alvoM, k);
          this.j.x = j.x; this.j.z = j.z; this.mon.x = m.x; this.mon.z = m.z;
          this.g.tocarAcao('AndarPro'); this._monAcao('Andar');
          const p = this.g.pers(); const sc = 1 - suave((u - 0.78) / 0.22); if (p) p.scale.setScalar(Math.max(0.01, sc)); if (this.monstro) this.monstro.scale.setScalar(Math.max(0.01, sc));
          this.tela.flash.style.background = '#bfefff'; this.tela.flash.style.opacity = String(suave((u - 0.8) / 0.2));
        } },
      { dur: 0.1, cor: '#bfefff', espera: async () => {
          this.estavel.definir(0, 1, 0); this._restaurarTerra();
          const p = this.g.pers(); if (p) p.scale.setScalar(1); if (this.monstro) this.monstro.scale.setScalar(1);
          await this.g.voltarMarte(Q.x, Q.z, Math.atan2(dirQ.x, dirQ.z));
          this.raiz.visible = true; this._assentarMarte(); this.grpMarte.visible = true;
          Q.y = this.g.alturaChao(Q.x, Q.z) ?? 0;
          this.estavel.g.position.copy(Q).addScaledVector(dirQ, -1.5).add(V(0, 2.1, 0)); this.estavel.g.rotation.set(0, Math.atan2(dirQ.x, dirQ.z), 0);
          const sq = V(-dirQ.z, 0, dirQ.x);
          this._colocarJog(Q.x - sq.x * 0.6, Q.z - sq.z * 0.6, Math.atan2(dirQ.x, dirQ.z));
          this.mon.x = Q.x + sq.x * 1.6; this.mon.z = Q.z + sq.z * 1.6; this.mon.ry = this.j.ry;
          this.g.definirCam(this.j.ry, 0.22);
        } },
      { dur: 3.2, legenda: 'Marte. E agora você tem um amigo do lado escuro da Lua.',
        inicio: () => { this.tela.flash.style.opacity = '0'; this._monAcao('Feliz', { fade: 0.3 }); this.g.tocarAcao('ParadoPro'); setTimeout(() => this._voz('grunhido_feliz', 0.9), 500); },
        cam: u => { const c = Q.clone().add(V(0, 1.4, 0)); return { p: c.clone().addScaledVector(dirQ, 7.5 - u * 1.2).add(V(Math.sin(u) * 1.5, 0.6 + u * 0.8, 0)), a: c, fov: 48 }; },
        quadro: (u, dt) => { tt += dt; this.estavel.definir(1 - suave((u - 0.4) / 0.4), 2.0, tt); } },
    ], () => {
      this.fase = 'fim'; this._abriuEst = false; this.estavel.definir(0, 1, 0);
      try { this.aoFim?.(); } catch (_) {}
      this._monAcao('Parado');
      this.g.toast(this.armaNaAreia ? '🦍 Seu amigo agora te segue em Marte. A arma que caiu está ali na areia: [E] para pegar.' : '🦍 Seu amigo agora te segue em Marte!');
    });
  }

  // ---------------------------------------------------------------- partículas (poeira e brilho)
  _emitirPoeira(p, n, vel, cor) {
    this.particulas.visible = true; this.particulas.material.color.setHex(cor ?? 0xd9a77a);
    let k = 0;
    for (const d of this._pDados) { if (d.vida > 0) continue; d.p.copy(p).add(V((Math.random() - 0.5) * 0.6, 0.1 + Math.random() * 0.4, (Math.random() - 0.5) * 0.6)); d.v.set((Math.random() - 0.5) * vel * 2, Math.random() * vel * 0.8, (Math.random() - 0.5) * vel * 2); d.vida = 0.8 + Math.random() * 0.8; d.sug = null; if (++k >= n) break; }
  }
  _sugarPoeira(W, dt, taxa) {
    this.particulas.visible = true; this.particulas.material.color.setHex(0xd9a77a);
    let n = Math.ceil(taxa * dt * 6);
    for (const d of this._pDados) { if (n <= 0) break; if (d.vida > 0) continue; const a = Math.random() * Math.PI * 2, r = 4 + Math.random() * 6; d.p.set(W.x + Math.cos(a) * r, W.y - 2.2 + Math.random() * 0.5, W.z + Math.sin(a) * r); d.v.set(0, 0, 0); d.vida = 1.6; d.sug = W; n--; }
  }
  _atualizarParticulas(dt) {
    if (!this.particulas.visible) return;
    let vivas = 0;
    this._pDados.forEach((d, i) => {
      if (d.vida > 0) {
        d.vida -= dt;
        if (d.sug) { const to = d.sug.clone().sub(d.p); const L = to.length(); d.v.addScaledVector(to.normalize(), dt * 30 / Math.max(0.6, L)); d.v.multiplyScalar(1 - dt * 0.6); if (L < 0.6) d.vida = 0; }
        else { d.v.y -= dt * 2.4; d.v.multiplyScalar(1 - dt * 1.4); }
        d.p.addScaledVector(d.v, dt); vivas++;
      }
      this._pPos[i * 3] = d.vida > 0 ? d.p.x : 0; this._pPos[i * 3 + 1] = d.vida > 0 ? d.p.y : -1e4; this._pPos[i * 3 + 2] = d.vida > 0 ? d.p.z : 0;
    });
    this.particulas.geometry.attributes.position.needsUpdate = true;
    if (!vivas && !this.cine) this.particulas.visible = false;
  }

  // ---------------------------------------------------------------- IA do monstro
  _moverMon(alvoX, alvoZ, vel, dt, parar = 0) {
    const dx = alvoX - this.mon.x, dz = alvoZ - this.mon.z, d = Math.hypot(dx, dz);
    const rumo = Math.atan2(dx, dz); this.mon.ry += angDif(this.mon.ry, rumo) * Math.min(1, dt * 5);
    if (d > parar) {
      const passo = Math.min(d - parar, vel * dt);
      const c = this.g.colidir(this.mon.x + Math.sin(this.mon.ry) * passo, this.mon.z + Math.cos(this.mon.ry) * passo, 0.9);
      this.mon.x = c.x; this.mon.z = c.z;
    }
    return d;
  }
  _iaFuga(dt) {
    const j = this.j;
    this.tela.fome.classList.remove('oculto');
    const correndo = this.mon.acao === 'Correr';
    this.energia = Math.max(0, this.energia - dt * (FOME_S + (correndo ? 0.6 : 0)));
    this.tela.barra.style.transform = `scaleX(${(this.energia / 100).toFixed(3)})`;
    if (this.energia <= 0) { this._cenaCaiu(); return; }
    const k = this.energia / 100;
    this.tAtaque = Math.max(0, this.tAtaque - dt);
    const d = Math.hypot(j.x - this.mon.x, j.z - this.mon.z);
    if (this.atacando > 0) {                                                     // golpe em andamento
      this.atacando -= dt;
      this._moverMon(j.x, j.z, 1.2, dt, 1.6);
      if (!this._acertou && this.atacando < 0.65) {
        this._acertou = true;
        if (d < 3.1) {
          const dano = Math.min(16, Math.max(0, this.g.vida.hp - 12));                // nunca desmaia aqui: dá para fugir de novo
          if (dano > 0) this.g.vida.dano(dano, 'monstro');
          this.cerebro.perceber('acertou_golpe', 1);
          this.sons.baque(1);
          const dir = V(j.x - this.mon.x, 0, j.z - this.mon.z).normalize();
          this.empurrao = { dir, t: 0.32 }; j.vy = 3.2; j.noChao = false; j.yPico = j.y;
          this.g.toast('💥 Ele te acertou! Corra (Shift / 🏃)!');
        }
      }
      if (this.atacando <= 0) this._monAcao('Correr', { fade: 0.2 });
      return;
    }
    if (d > 6) this.cerebro.perceber('fugiu_dele', dt);
    if (d < 2.5 && this.tAtaque <= 0) { this.atacando = 1.2; this._acertou = false; this.tAtaque = 2.6 * (1.25 - 0.5 * this.cerebro.emo.raiva); this._monAcao('Atacar', { loop: false, fade: 0.12 }); return; }   // bravo, bate mais seguido
    const vel = lerp(2.4, 6.1, k) * (d < 7 ? 1.12 : 1);
    this._moverMon(j.x, j.z, vel, dt, 1.8);
    this._monAcao(k < 0.3 ? 'Cansado' : (vel > 3.6 ? 'Correr' : 'Andar'), { fade: 0.3, vel: k < 0.3 ? 1 : lerp(0.8, 1.1, k) });
    if (k >= 0.3 && Math.random() < dt * 0.06) this._voz(this.cerebro.emo.raiva > 0.6 ? 'rugido' : 'rosnado', 0.8);
  }
  _iaSeguir(dt) {
    const j = this.j, f = this._jFrente(), cb = this.cerebro;
    if (this._monGesto > 0) {                                                       // comendo, batendo no peito, rugindo: fica parado
      this._monGesto -= dt; this.mon.ry += angDif(this.mon.ry, Math.atan2(j.x - this.mon.x, j.z - this.mon.z)) * Math.min(1, dt * 3);
      if (this._monGesto <= 0) this._monAcao('Parado', { fade: 0.4 });
      return;
    }
    // o cérebro decide a que distância ele anda (perto quando gosta ou tem medo, longe quando está bravo ou magoado)
    const dist = cb.distanciaSeguir(), esc = dist / 3.6;
    const alvoX = j.x - f.x * 3.2 * esc + f.z * 1.6 * esc, alvoZ = j.z - f.z * 3.2 * esc - f.x * 1.6 * esc;
    const d = Math.hypot(alvoX - this.mon.x, alvoZ - this.mon.z), dj0 = Math.hypot(j.x - this.mon.x, j.z - this.mon.z);
    // ficou sozinho (jogador foi longe) e o reencontro
    if (dj0 > 25) { cb.perceber('abandonou', dt); this._longe = true; }
    else if (this._longe && dj0 < 7) { this._longe = false; cb.perceber('reencontro', 1); this._gestoMon('feliz'); return; }
    else if (dj0 < 6) cb.perceber('ficou_junto', dt);
    if (d > 60) { this.mon.x = alvoX; this.mon.z = alvoZ; }                   // ficou muito para trás (jetpack, rover): reaparece
    const fv = cb.fatorVelocidade();
    if (d > 1.2) { const vel = (d > 9 ? 7.5 : (d > 4 ? 4.4 : 2.2)) * fv; this._moverMon(alvoX, alvoZ, vel, dt, 0.5); this._monAcao(cb.emo.fome > 0.8 ? 'Cansado' : (vel > 5 ? 'Correr' : 'Andar'), { fade: 0.3 }); }
    else {
      this.mon.ry += angDif(this.mon.ry, j.ry) * Math.min(1, dt * 2);
      this._monAcao(cb.emo.fome > 0.8 ? 'Cansado' : 'Parado', { fade: 0.4 });
      // parado: o humor aparece no corpo
      if (cb.emo.alegria > 0.72 && Math.random() < dt * 0.08) this._gestoMon('feliz');
      else if ((cb.emo.raiva > 0.7 || cb.magoa > 0.6) && Math.random() < dt * 0.05) this._gestoMon('rugir');
    }
    if (cb.emo.fome > 0.7 && this.t > this._avisoFome) { this._avisoFome = this.t + 60; this._voz('fome', 0.8); this.g.toast('🍌 Seu amigo está com fome. Chegue perto dele e aperte [E].'); }
    const dj = Math.hypot(this.mon.x - j.x, this.mon.z - j.z);                     // não atravessa o jogador
    if (dj < 1.7 && dj > 1e-3) { const k = (1.7 - dj) / dj; const c = this.g.colidir(this.mon.x + (this.mon.x - j.x) * k, this.mon.z + (this.mon.z - j.z) * k, 0.9); this.mon.x = c.x; this.mon.z = c.z; }
  }
  /** um gesto do amigo: comer banana, receber carinho, comemorar ou rugir de mau humor */
  _gestoMon(tipo) {
    const cb = this.cerebro;
    if (tipo === 'banana') {
      cb.perceber('deu_banana', 1); this._monAcao('Comer', { fade: 0.4 }); this._monGesto = 2.8; this.sons.mastigar(); setTimeout(() => this._voz('grunhido_feliz', 0.7), 1300);
      this.g.toast('🍌 Nham! Seu amigo comeu a banana.');
    } else if (tipo === 'carinho') {
      cb.perceber('carinho', 1); this._tCarinho = this.t + 4; this._monAcao('Feliz', { fade: 0.3 }); this._monGesto = 2.4; this._voz('carinho', 0.9);
      this.g.toast(cb.magoa > 0.4 ? '🤚 Ele ainda está meio desconfiado, mas gostou.' : '🤚 Ele adorou o carinho!');
    } else if (tipo === 'feliz') {
      this._monAcao('Feliz', { fade: 0.3 }); this._monGesto = 2.4; setTimeout(() => this._voz('grunhido_feliz', 0.8), 250);
    } else if (tipo === 'rugir') {
      this._monAcao('Rugir', { loop: false, fade: 0.2 }); this._monGesto = 2.0; this._voz(this._tTiro > this.t ? 'susto' : 'rosnado', 0.85);
    }
  }
  /** voz do monstro (gravada), mais baixa de longe; se ainda não carregou, cai no rugido sintetizado */
  _voz(nome, vol = 1) {
    const d = this.monstro ? Math.hypot(this.j.x - this.mon.x, this.j.z - this.mon.z) : 0;
    if (!this.sons.voz(nome, vol, this.cine ? 0 : d) && (nome === 'rugido' || nome === 'rosnado')) this.sons.rugido(vol * 0.6);
  }
  /** tiro (qualquer arma) perto do amigo ou do jogador: ele se assusta e guarda isso */
  aoTiro(ponto) {
    if (!this.monstro?.visible || !['amigo', 'fim'].includes(this.fase) || this.cine) return;
    const j = this.j, perto = Math.hypot(j.x - this.mon.x, j.z - this.mon.z) < 20 || (ponto && Math.hypot(ponto.x - this.mon.x, ponto.z - this.mon.z) < 15);
    if (!perto || this.t < (this._tTiro || 0)) return;
    this._tTiro = this.t + 1.5;
    this.cerebro.perceber('tiro_perto', 1); this._gestoMon('rugir');
    this.g.toast('😨 Tiro perto! Seu amigo se assustou e vai demorar a confiar de novo.');
  }
  /** o cérebro passa o tempo (4× por segundo), salva de vez em quando e mostra o painel com ?cerebro */
  _pensar(dt) {
    const ativo = this.monstro?.visible && ['fuga', 'caido', 'amigo', 'fim'].includes(this.fase);
    if (!ativo) { if (this._painel) { this._painel = false; desenharPainel('painel-cerebro-monstro', '', null); } return; }
    this._cbAcum += dt; if (this._cbAcum < 0.25) return;
    const passo = this._cbAcum; this._cbAcum = 0;
    this.cerebro.atualizar(passo);
    if (['amigo', 'fim'].includes(this.fase) && (this._cbSalvar += passo) > 20) { this._cbSalvar = 0; this.cerebro.salvar(); }
    this._painel = painelLigado();
    if (this._painel) desenharPainel('painel-cerebro-monstro', '🦍 Cérebro do Musgão', this.cerebro, ` · segue a ${this.cerebro.distanciaSeguir().toFixed(1)} m`, 'right:10px;top:84px');
  }

  // ---------------------------------------------------------------- por quadro
  /** devolve a câmera da cena ({p, a, fov}) ou null */
  atualizar(dt) {
    this.t += dt;
    const sm = this.g.supMarte, lua = this.g.lua;
    this.raiz.visible = true;                                                      // (as trocas de ambiente escondem tudo o que está na cena)
    // desbloqueio: Marte terraformado (ou ?portal)
    if (this.fase === 'bloqueada' && sm?.ativa && sm.estado === 'explorando' && (sm.celebrado100 || this.forcado)) {
      this.fase = 'portao'; this.carregar().catch(() => {});
      this.g.toast('🌀 Sinal estranho perto do pouso! Siga o farol roxo até um portão antigo.');
    }
    // saiu no meio da história (Sala de Fases, outra fase): a arma volta para a areia de Marte
    if (['fuga', 'caido', 'amigo'].includes(this.fase) && !this.cine && !lua?.ativa) this._abortar();
    if (this.fase === 'fim' && !this.cine && this.monstro) this.monstro.visible = this.sombraMon.visible = !!sm?.ativa && sm.estado === 'explorando';   // o amigo vive em Marte

    const emMarte = !!sm?.ativa && sm.carregado;
    if (emMarte && !this._assentado) { this._assentado = true; this._assentarMarte(); }
    this.grpMarte.visible = emMarte && this.fase !== 'bloqueada';
    this.pedestal.visible = this.fase === 'portao' || (this.cine?.nome === 'O portão antigo');
    this.farol.visible = this.fase === 'portao' && !this.cine;
    if (this.fase !== 'bloqueada') { this.matRunas.emissiveIntensity = this.fase === 'portao' && !this.cine ? 0.25 + 0.2 * Math.sin(this.t * 2) : Math.max(this.matRunas.emissiveIntensity, this.cine ? this.matRunas.emissiveIntensity : 1.2); }
    if (this.cristal.visible) { this.cristal.rotation.y += dt * 0.8; this.cristal.position.y = 1.55 + Math.sin(this.t * 1.7) * 0.05; if (this.armaPed && this.fase === 'portao') { this.armaPed.position.y = this.cristal.position.y; this.armaPed.rotation.y += dt * 0.8; } }
    if (this.armaCaida) { this.armaCaida.visible = !!this.armaNaAreia && (emMarte || this.cine?.nome === 'Buraco de minhoca'); this.brilhoCaida.intensity = this.armaCaida.visible ? 3 + Math.sin(this.t * 3) : 0; this.brilhoCaida.visible = this.armaCaida.visible; }

    // lado escuro: farol de cabeça e um pouco de luz em volta
    const escuro = !!lua?.ativa && ['sugado', 'fuga', 'caido', 'amigo'].includes(this.fase) || (lua?.ativa && this.cine && this.cine.nome !== 'O portão antigo');
    this.lanterna.intensity = escuro ? 60 : 0; this.luzAmbJog.intensity = escuro ? 3.5 : 0;
    this.lanterna.visible = this.luzAmbJog.visible = escuro;
    this.sons.ambiente(escuro);                                                   // som do vazio cósmico só no lado escuro                       // luz invisível não entra na conta das luzes (shader mais leve na cidade)
    this.luzMon.visible = escuro && !!this.monstro?.visible; this.luzMon.intensity = this.cine ? 45 : 22;
    if (this.luzMon.visible) this.luzMon.position.set(this.mon.x, (this.g.alturaChao(this.mon.x, this.mon.z) ?? 0) + 4.2, this.mon.z);
    if (escuro) {
      const f = this._jFrente(); this.lanterna.position.copy(this._jPos()).add(V(0, 1.75, 0)).addScaledVector(f, 0.2);
      this.lanterna.rotation.set(0, Math.atan2(f.x, f.z), 0); this.lanterna.updateMatrixWorld(true);
      this.luzAmbJog.position.copy(this._jPos()).add(V(0, 2.5, 0));
    }

    // monstro
    if (this.carregado && this.monstro.visible) {
      if (!this.cine) {
        if (this.fase === 'fuga') this._iaFuga(dt);
        else if (this.fase === 'amigo' || this.fase === 'fim') this._iaSeguir(dt);
      }
      this.mixer.update(dt);
      const y = this.g.alturaChao(this.mon.x, this.mon.z) ?? 0;
      this.monstro.position.set(this.mon.x, y, this.mon.z); this.monstro.rotation.y = this.mon.ry;
      this.sombraMon.position.set(this.mon.x, y + 0.04, this.mon.z);
      this.monstro.updateMatrixWorld(true);
      if (this.armaMonstro?.visible && (this._armaNoMonstro || ['fuga', 'caido'].includes(this.fase) || this.cine?.nome === 'Lado escuro da Lua' || this.cine?.nome === 'Sem forças')) {
        const m = this.ossoMaoMon ? this.ossoMaoMon.getWorldPosition(V()) : this._monPos().add(V(0.8, 0.5, 0));
        this.armaMonstro.position.copy(m); this.armaMonstro.rotation.set(0.3, this.mon.ry, 0);
      }
    }
    this._pensar(dt);
    this._atualizarParticulas(dt);
    this.tela.btn.classList.toggle('oculto', !this.temArma || !!this.cine || this.fase === 'fim');

    // cena
    const c = this.cine;
    if (!c) return null;
    document.body.classList.add('em-cine');                                        // (a troca de ambiente pode tirar a classe)
    if (c.esperando || c.pulando) { const pl = c.planos[Math.max(0, c.i - 1)]; return pl?.cam ? pl.cam(1) : null; }
    const pl = c.planos[c.i]; if (!pl) return null;
    c.t += dt; const u = clamp(c.t / pl.dur, 0, 1);
    pl.quadro?.(u, dt);
    const cam = pl.cam ? pl.cam(u) : null;
    if (c.t >= pl.dur && this.cine === c) this._proxPlano();
    return cam;
  }

  /** depois que o jogo posicionou o personagem: arma na mão, empurrão do golpe, poses das cenas */
  aposJogador(dt) {
    const j = this.j, p = this.g.pers();
    if (this.empurrao) {
      const e = this.empurrao, passo = Math.min(e.t, dt) / 0.32 * 4.2; e.t -= dt;
      const c = this.g.colidir(j.x + e.dir.x * passo, j.z + e.dir.z * passo, 0.42); j.x = c.x; j.z = c.z;
      if (e.t <= 0) this.empurrao = null;
      if (p) p.position.set(j.x, j.y, j.z);
    }
    if (this.cine && p) p.position.set(j.x, j.y, j.z);
    // a arma de portais na mão do astronauta
    const naMao = this.arma && (this.temArma || (this.cine?.nome === 'Buraco de minhoca' && this.fase === 'com_arma' && !this._soltou())) && !j.veiculo && p?.visible !== false;
    if (this.arma) {
      this.arma.visible = !!naMao && !(this.cine?.nome === 'Uma banana' && this.fase !== 'amigo') && !(this.cine?.nome === 'O portão antigo' && this.fase !== 'com_arma');
      if (this.arma.visible) { this.arma.position.copy(this._maoJog()); this.arma.rotation.set(0, j.ry, 0); }
    }
  }
  _soltou() { return !!this.armaNaAreia; }
  /** abertura/sala: esconde o HUD da história e, se a pessoa saiu do lado escuro no meio, desfaz a fuga */
  foraDoJogo() {
    this.sons.ambiente(false);
    this.tela.btn.classList.add('oculto');
    if (['fuga', 'caido', 'amigo'].includes(this.fase) && !this.cine && !this.g.lua?.ativa) this._abortar();
    else if (this.fase === 'fuga') this.tela.fome.classList.add('oculto');
  }

  _abortar() {
    this.cerebro.salvar(); desenharPainel('painel-cerebro-monstro', '', null); this._painel = false;
    this.tela.fome.classList.add('oculto'); this._restaurarTerra();
    if (this.monstro) { this.monstro.visible = false; this.sombraMon.visible = false; }
    if (this.armaMonstro) this.armaMonstro.visible = false;
    this.banana.visible = false; this.empurrao = null;
    // a primeira arma continua na areia de Marte: pega de novo no portão
    this.fase = 'portao'; this.cristal.visible = true; this.cristal.scale.setScalar(1);
    if (this.armaPed) { this.armaPed.visible = true; this.armaPed.position.set(0, 1.55, 0); }
    this.armaNaAreia = false;
    this._estourou = this._abriuBuraco = false;
  }

  info() {
    return {
      fase: this.fase, cine: this.cine ? `${this.cine.nome}#${this.cine.i}` : null, carregado: this.carregado,
      energia: Math.round(this.energia), ambiente: this.sons.ambienteAlvo(), monstro: this.monstro?.visible ? { x: +this.mon.x.toFixed(1), z: +this.mon.z.toFixed(1), acao: this.mon.acao, dist: +Math.hypot(this.j.x - this.mon.x, this.j.z - this.mon.z).toFixed(1) } : null,
      cerebro: { ...Object.fromEntries(Object.entries(this.cerebro.emo).map(([k, v]) => [k, Math.round(v * 100)])), magoa: Math.round(this.cerebro.magoa * 100), intencao: this.cerebro.intencao(), dist: +this.cerebro.distanciaSeguir().toFixed(1) },
      pedestal: { x: +this.pPedestal.x.toFixed(1), z: +this.pPedestal.z.toFixed(1) }, armaNaAreia: !!this.armaNaAreia, temArma: this.temArma,
    };
  }
  /** testes: libera o portão sem terraformar */
  desbloquear() { this.forcado = true; }
  /** testes: zera a fome na hora */
  esgotar() { this.energia = 0.01; }
}
