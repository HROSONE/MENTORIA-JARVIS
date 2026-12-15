// Fase do Bombeiro refeita: "Emergência em Hryz".
// Três chamados em sequência, em lugares sorteados da cidade:
//   1) caçamba de entulho pegando fogo (fogo comum: água);
//   2) cabine de transformador em curto (fogo elétrico: água piora; use o CO₂ ou desligue a energia no quadro e depois use água);
//   3) mercadinho em chamas com a Dona Cida presa lá dentro, em pânico: abra caminho, acalme-a conversando e leve-a até a ambulância.
// O fogo cresce e se espalha sozinho; cada local tem uma barra de dano e, se chegar a 100%, a operação falha e recomeça.
// A mangueira e o extintor gastam o tanque, que enche perto do caminhão de bombeiros.
// Nota de 1 a 3 estrelas no fim (ver ESTRELAS).
// Desempenho: chamas, fumaça, água e faíscas são 2 desenhos por quadro no total (partículas instanciadas), sem luzes novas na cena.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Personagem } from '../videos/biblioteca3d/personagens/elenco/elenco.js';
import { CerebroPlastico } from './cerebro.js';
import { TEMPO_OURO_BOMBEIRO, ESTRELAS_BOMBEIRO } from './campanha.js';
import { CFG_VITIMA, aplicarFalaVitima, querSeguir, respostaVitima, resumoVitima, instrucaoVitima, VITIMA } from './vitima.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const lerp = (a, b, k) => a + (b - a) * k;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

// lugares possíveis (centro da ocorrência e para onde a frente do mercadinho olha); verificados com fotos no jogo
export const LOCAIS_BOMBEIRO = [
  { id: 'praca', nome: 'Praça Central', x: 205, z: 160, ry: 0 },
  { id: 'avenida', nome: 'Avenida Comercial', x: 148, z: 210, ry: 0 },
  { id: 'estadio', nome: 'Estádio Hryz', x: 378, z: 98, ry: 0 },
  { id: 'jardim', nome: 'Jardim Hryz', x: 256, z: 302, ry: 0 },
  { id: 'parque', nome: 'Parque', x: 336, z: 172, ry: 0 },
];

export const TIPOS = {
  lixo:     { titulo: 'Caçamba pegando fogo', icone: '🗑️', max: 7, danoK: 0.42, cresce: 0.05 },
  eletrico: { titulo: 'Transformador em curto', icone: '⚡', max: 7, danoK: 0.45, cresce: 0.05 },
  loja:     { titulo: 'Mercadinho em chamas', icone: '🏪', max: 12, danoK: 0.26, cresce: 0.045 },
};
const ORDEM = ['lixo', 'eletrico', 'loja'];

export const FERRAMENTAS = {
  agua: { nome: 'Água', icone: '💧', alcance: 12, gasto: 7, apaga: 0.6, cone: 0.2 },
  co2:  { nome: 'CO₂', icone: '🧯', alcance: 6.5, gasto: 10, apaga: 0.55, cone: 0.32 },
};
export const TEMPO_OURO = TEMPO_OURO_BOMBEIRO;
export const ESTRELAS = ESTRELAS_BOMBEIRO;

function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ----------------------------------------------------------------------------------------------- texturas (canvas)
function texCanvas(w, h, desenhar) { const c = document.createElement('canvas'); c.width = w; c.height = h; desenhar(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function texChama() {
  return texCanvas(64, 128, (g, w, h) => {
    // gota: base larga e arredondada, ponta fina em cima; branco (a cor vem da partícula)
    const img = g.createImageData(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const u = (x + 0.5) / w * 2 - 1, v = 1 - (y + 0.5) / h;           // v: 0 embaixo, 1 em cima
      const larg = Math.pow(Math.max(0, 1 - v), 0.75) * (0.55 + 0.45 * Math.min(1, v * 4)) * 0.95;
      const d = larg > 0 ? Math.abs(u) / larg : 9;
      let a = clamp(1 - d, 0, 1); a = a * a * (3 - 2 * a) * clamp(v * 6, 0, 1) * (1 - Math.pow(v, 3));
      const i = (y * w + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = 255; img.data[i + 3] = a * 255;
    }
    g.putImageData(img, 0, 0);
  });
}
function texPuff() {
  return texCanvas(64, 64, (g, w) => {
    const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
    r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.45, 'rgba(255,255,255,0.55)'); r.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = r; g.fillRect(0, 0, w, w);
  });
}
function texPlaca(texto, fundo, cor, w = 512, h = 128, fonte = 64) {
  return texCanvas(w, h, (g) => {
    g.fillStyle = fundo; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);
    g.fillStyle = cor; g.font = `900 ${fonte}px system-ui, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    const linhas = texto.split('\n'); linhas.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (linhas.length - 1) / 2) * fonte * 1.05));
  });
}

// ----------------------------------------------------------------------------------------------- partículas instanciadas
// Cada lote é UM desenho: quadrados virados para a câmera, com posição, tamanho (largura e altura), cor, opacidade e giro por instância.
class Lote {
  constructor(n, mapa, aditivo, esticado = false) {
    const base = new THREE.PlaneGeometry(1, 1); base.translate(0, esticado ? 0.5 : 0, 0);      // chamas crescem a partir da base
    const geo = new THREE.InstancedBufferGeometry();
    geo.index = base.index; geo.setAttribute('position', base.attributes.position); geo.setAttribute('uv', base.attributes.uv);
    this.n = n; this.c = new Float32Array(n * 3); this.s = new Float32Array(n * 2); this.k = new Float32Array(n * 3); this.a = new Float32Array(n); this.r = new Float32Array(n);
    const atr = (arr, k) => { const b = new THREE.InstancedBufferAttribute(arr, k); b.setUsage(THREE.DynamicDrawUsage); return b; };
    geo.setAttribute('centro', atr(this.c, 3)); geo.setAttribute('esc', atr(this.s, 2)); geo.setAttribute('cor', atr(this.k, 3)); geo.setAttribute('alfa', atr(this.a, 1)); geo.setAttribute('gira', atr(this.r, 1));
    geo.instanceCount = n;
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: aditivo ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { mapa: { value: mapa } },
      vertexShader: `attribute vec3 centro; attribute vec2 esc; attribute vec3 cor; attribute float alfa, gira; varying vec2 vUv; varying vec3 vCor; varying float vA;
        void main(){ vUv = uv; vCor = cor; vA = alfa;
          if (alfa <= 0.002) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
          float c = cos(gira), s = sin(gira); vec2 q = mat2(c, -s, s, c) * (position.xy * esc);
          vec4 mv = modelViewMatrix * vec4(centro, 1.0); mv.xy += q; gl_Position = projectionMatrix * mv; }`,
      fragmentShader: `uniform sampler2D mapa; varying vec2 vUv; varying vec3 vCor; varying float vA;
        void main(){ vec4 m = texture2D(mapa, vUv); float a = m.a * vA; if (a < 0.004) discard; gl_FragColor = vec4(vCor * m.rgb, a); }`,
    });
    this.mesh = new THREE.Mesh(geo, mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = aditivo ? 3 : 2;
    this.geo = geo; this.usados = 0;
  }
  por(i, x, y, z, sx, sy, r, g, b, a, gira = 0) {
    if (i >= this.n) return;
    this.c[i * 3] = x; this.c[i * 3 + 1] = y; this.c[i * 3 + 2] = z; this.s[i * 2] = sx; this.s[i * 2 + 1] = sy;
    this.k[i * 3] = r; this.k[i * 3 + 1] = g; this.k[i * 3 + 2] = b; this.a[i] = a; this.r[i] = gira;
  }
  enviar(usados) { for (let i = usados; i < this.usados; i++) this.a[i] = 0; this.usados = usados; for (const nm of ['centro', 'esc', 'cor', 'alfa', 'gira']) this.geo.attributes[nm].needsUpdate = true; }
  descartar() { this.geo.dispose(); this.mesh.material.dispose(); this.mesh.parent?.remove(this.mesh); }
}

/** partículas soltas (fumaça, água, vapor, faíscas) desenhadas num Lote */
class Particulas {
  constructor(n) { this.P = []; for (let i = 0; i < n; i++) this.P.push({ vivo: false }); this.prox = 0; }
  emitir(o) { const p = this.P[this.prox]; this.prox = (this.prox + 1) % this.P.length; Object.assign(p, { vivo: true, idade: 0, g: 0, ar: 0, sobe: 0, s1: o.s0, a0: 1, gira: Math.random() * 6.28, vg: (Math.random() - 0.5) * 1.2 }, o); }
  atualizar(dt, lote, ini) {
    let k = ini;
    for (const p of this.P) {
      if (!p.vivo) continue;
      p.idade += dt; const t = p.idade / p.vida; if (t >= 1) { p.vivo = false; continue; }
      const ar = Math.exp(-dt * p.ar); p.vx *= ar; p.vz *= ar; p.vy = p.vy * ar - p.g * dt + p.sobe * dt;
      p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
      if (p.y < 0.05 && p.g > 0) { p.y = 0.05; p.vx *= 0.3; p.vz *= 0.3; p.vy = 0; if (p.aoChao) { p.aoChao(p); p.aoChao = null; } }
      const s = lerp(p.s0, p.s1, Math.sqrt(t));
      lote.por(k++, p.x, p.y, p.z, s, s, p.cor[0], p.cor[1], p.cor[2], p.a0 * Math.min(1, p.idade * 8) * (1 - t), p.gira + p.vg * p.idade);
      if (k >= lote.n) break;
    }
    return k;
  }
  limpar() { for (const p of this.P) p.vivo = false; }
}

// ----------------------------------------------------------------------------------------------- sons (gravações reais, ver jogo/sons/bombeiro)
class SomBombeiro {
  constructor(som) { this.som = som; this.buf = {}; this.laco = {}; this._prom = null; this._cd = {}; }
  carregar() {
    if (this._prom) return this._prom;
    const ctx = this.som?.ctx; if (!ctx) return Promise.resolve();
    const nomes = ['fogo_laco', 'agua_jato_laco', 'co2_laco', 'transformador_laco', 'vapor', 'faisca1', 'faisca2', 'estouro_eletrico', 'alarme'];
    this._prom = Promise.all(nomes.map(async n => {
      try { const r = await fetch(new URL(`./sons/bombeiro/${n}.ogg`, import.meta.url)); this.buf[n] = await ctx.decodeAudioData(await r.arrayBuffer()); } catch (e) { /* sem o som, o jogo segue */ }
    }));
    return this._prom;
  }
  /** laço contínuo com volume alvo (0 desliga com fade) */
  nivel(nome, vol) {
    const ctx = this.som?.ctx; if (!ctx || !this.buf[nome]) return;
    if (this.som.mudo) vol = 0;
    let l = this.laco[nome];
    if (!l && vol > 0.002) {
      const src = ctx.createBufferSource(); src.buffer = this.buf[nome]; src.loop = true;
      const g = ctx.createGain(); g.gain.value = 0; src.connect(g); g.connect(ctx.destination); src.start();
      l = this.laco[nome] = { src, g };
    }
    if (l) l.g.gain.setTargetAtTime(vol, ctx.currentTime, 0.12);
  }
  tocar(nome, vol = 0.6, cd = 0) {
    const ctx = this.som?.ctx; if (!ctx || !this.buf[nome] || this.som.mudo) return;
    const agora = ctx.currentTime; if (cd && (this._cd[nome] || -9) + cd > agora) return; this._cd[nome] = agora;
    const src = ctx.createBufferSource(); src.buffer = this.buf[nome]; src.playbackRate.value = 0.94 + Math.random() * 0.12;
    const g = ctx.createGain(); g.gain.value = vol; src.connect(g); g.connect(ctx.destination); src.start();
  }
  pararTudo() { for (const n in this.laco) { try { this.laco[n].src.stop(); } catch (_) {} } this.laco = {}; }
}

// ----------------------------------------------------------------------------------------------- a fase
export class FaseBombeiro {
  /**
   * ctx: { scene, base, som, toast, npcsIA, colisores, reindexar, onPontos, onConcluir({ estrelas, criterios, tempo }), aoFalhar(motivo) }
   */
  constructor(ctx) {
    this.ctx = ctx; this.scene = ctx.scene;
    this.grupo = new THREE.Group(); this.grupo.name = 'FaseBombeiro'; this.scene.add(this.grupo);
    this.tex = { chama: texChama(), puff: texPuff() };
    this.loteFogo = new Lote(150, this.tex.chama, true, true);           // chamas, brasas e faíscas (brilham: aditivo)
    this.loteFum = new Lote(170, this.tex.puff, false);                  // fumaça, água, vapor e CO₂
    this.grupo.add(this.loteFogo.mesh, this.loteFum.mesh);
    this.pFum = new Particulas(70); this.pAgua = new Particulas(90); this.pFaisca = new Particulas(40);
    this.sons = new SomBombeiro(ctx.som);
    this.marcador = { tipo: 'fogo', x: 0, z: 0, feito: false, g: null };    // ponto do GPS e do minimapa
    this.ativa = false; this._colisores = [];
    this.jato = false;
  }

  // ------------------------------------------------------------------------- início, reinício e limpeza
  iniciar(seed = Date.now()) {
    this._limparCena();
    this.ativa = true; this.estado = 'ativa'; this.t = 0; this.idx = -1; this.ferramenta = 'agua';
    this.tanque = { agua: 100, co2: 100 };
    this.stats = { danoMax: 0, aguaNoEletrico: false };
    this.R = rng(seed);
    const pool = LOCAIS_BOMBEIRO.slice();
    for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(this.R() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
    this.ocorrencias = ORDEM.map((tipo, i) => ({ tipo, local: pool[i], def: TIPOS[tipo], chamas: [], dano: 0, chegou: false, controlada: false, montada: false }));
    this._montarHud();
    document.body.classList.add('pers-bombeiro');
    this.sons.carregar();
    this._carregarVitima();
    this._proximoChamado();
  }

  reiniciar() { this.iniciar(Date.now()); }

  limpar() {
    this.ativa = false; this.estado = null;
    this._limparCena();
    this.hud?.remove(); this.hud = null;
    document.body.classList.remove('pers-bombeiro');
    this.sons.pararTudo();
  }

  _limparCena() {
    this.ctx.npcsIA?.removerNpcExterno?.('bombeiro_vitima');
    for (const o of this.ocorrencias || []) if (o.grupo) { this.grupo.remove(o.grupo); o.grupo.traverse(m => { if (m.isMesh) { m.geometry?.dispose(); if (m.material?.map && m.material.map !== this.tex.puff) m.material.map.dispose(); m.material?.dispose?.(); } }); }
    if (this._colisores.length) {
      const C = this.ctx.colisores; for (const b of this._colisores) { const i = C.indexOf(b); if (i >= 0) C.splice(i, 1); }
      this._colisores = []; this.ctx.reindexar?.();
    }
    if (this.vitima) { this.vitima.pers.obj.visible = false; this.vitima.estado = 'fora'; }
    if (this.ambulancia) this.ambulancia.visible = false;
    this.pFum.limpar(); this.pAgua.limpar(); this.pFaisca.limpar();
    this.loteFogo.enviar(0); this.loteFum.enviar(0);
    this.ocorrencias = [];
    for (const n of ['fogo_laco', 'agua_jato_laco', 'co2_laco', 'transformador_laco']) this.sons.nivel(n, 0);
  }

  get atual() { return this.ocorrencias?.[this.idx] || null; }

  _proximoChamado() {
    this.idx++;
    const o = this.atual; if (!o) return;
    this._montarOcorrencia(o);
    this.marcador.x = o.local.x; this.marcador.z = o.local.z;
    this.sons.tocar('alarme', 0.35);
    this.ctx.toast?.(`🚨 Chamado ${this.idx + 1}/3: ${o.def.icone} ${o.def.titulo} · ${o.local.nome}! Siga a rota no mapa.`);
  }

  // ------------------------------------------------------------------------- cenário de cada ocorrência
  _montarOcorrencia(o) {
    const g = new THREE.Group(); g.position.set(o.local.x, 0, o.local.z); g.rotation.y = o.local.ry; o.grupo = g; this.grupo.add(g);
    const mat = (cor, extra = {}) => new THREE.MeshLambertMaterial({ color: cor, ...extra });
    const caixa = (sx, sy, sz, m, x, y, z, colide = false) => {
      const b = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; g.add(b);
      if (colide) this._colidir(o, x, z, sx, sz);
      return b;
    };
    const L = (x, z) => this._mundo(o, x, z);
    const chama = (x, z, y = 0, i = 0.85, eletrica = false) => { const p = L(x, z); o.chamas.push({ x: p.x, z: p.z, y, i, eletrica, seed: Math.random() * 100, tEsp: 5 + Math.random() * 4, ultHit: -9 }); };
    // mancha queimada no chão
    const mancha = new THREE.Mesh(new THREE.CircleGeometry(1, 28), new THREE.MeshBasicMaterial({ color: 0x111111, transparent: true, opacity: 0, depthWrite: false }));
    mancha.rotation.x = -Math.PI / 2; mancha.position.y = 0.06; g.add(mancha); o.mancha = mancha;

    if (o.tipo === 'lixo') {
      const metal = mat(0xd97706);
      caixa(3.6, 1.3, 1.9, metal, 0, 0.75, 0, true);                                     // caçamba de entulho (amarela)
      caixa(3.8, 0.12, 2.0, mat(0x92400e), 0, 1.42, 0);
      for (const [x, z, s] of [[-2.6, 1.2, 0.6], [2.4, -1.1, 0.5], [-2.3, -1.4, 0.45]]) caixa(s, s * 0.7, s * 1.2, mat(0x57534e), x, s * 0.35, z);   // entulho
      const placa = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.4), new THREE.MeshBasicMaterial({ map: texPlaca('ENTULHO', '#111827', '#facc15', 256, 64, 40) })); placa.position.set(0, 0.8, 0.96); g.add(placa);
      chama(-1, 0, 1.45, 0.95); chama(0.6, 0.2, 1.45, 0.9); chama(1.4, -0.3, 1.45, 0.8); chama(-2.4, 1.2, 0, 0.6);
    } else if (o.tipo === 'eletrico') {
      o.energia = true;
      caixa(1.9, 1.7, 1.5, mat(0x166534), 0, 0.85, 0, true);                            // cabine de transformador (verde)
      caixa(2.1, 0.1, 1.7, mat(0x14532d), 0, 1.75, 0);
      const perigo = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.6), new THREE.MeshBasicMaterial({ map: texPlaca('⚡ PERIGO\nALTA TENSÃO', '#facc15', '#111827', 256, 128, 34) }));
      perigo.position.set(0, 1.05, 0.76); g.add(perigo);
      for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 5, 6), mat(0x1f2937)); c.position.set(s * 0.6, 3.2, -0.4); g.add(c); }
      // quadro de energia com a chave geral, a uns 6 m
      const q = L(5.5, 2.5); o.quadro = { x: q.x, z: q.z };
      caixa(0.12, 1.3, 0.12, mat(0x4b5563), 5.5, 0.65, 2.5);
      caixa(0.8, 0.9, 0.35, mat(0x9ca3af), 5.5, 1.5, 2.5);
      const ql = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.35), new THREE.MeshBasicMaterial({ map: texPlaca('CHAVE\nGERAL', '#dc2626', '#fff', 256, 128, 44) })); ql.position.set(5.5, 1.6, 2.69); g.add(ql);
      o.alavanca = caixa(0.08, 0.32, 0.08, mat(0x111827), 5.75, 1.45, 2.72);
      o.alavanca.rotation.z = 0.5;
      chama(-0.5, 0.8, 0, 0.9, true); chama(0.6, 0.8, 0, 0.85, true); chama(0, -0.85, 0, 0.8, true); chama(-2.2, -0.6, 0, 0.55);
    } else {
      // mercadinho: chão, três paredes, frente com porta larga, telhado, letreiro, prateleiras e balcão
      const W = 7, D = 6, H = 3.3, e = 0.25, porta = 2.6;
      caixa(W, 0.12, D, mat(0x9ca3af), 0, 0.06, 0);
      const parede = mat(0xf1e4c9);
      caixa(W, H, e, parede, 0, H / 2, -D / 2, true);
      caixa(e, H, D, parede, -W / 2, H / 2, 0, true);
      caixa(e, H, D, parede, W / 2, H / 2, 0, true);
      const lado = (W - porta) / 2;
      caixa(lado, H, e, parede, -(porta / 2 + lado / 2), H / 2, D / 2, true);
      caixa(lado, H, e, parede, porta / 2 + lado / 2, H / 2, D / 2, true);
      caixa(porta, 0.7, e, parede, 0, H - 0.35, D / 2);
      caixa(W + 0.6, 0.22, D + 0.6, mat(0x7c2d12), 0, H + 0.11, 0);
      const letreiro = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 0.9), new THREE.MeshBasicMaterial({ map: texPlaca('MERCADINHO DA CIDA', '#1d4ed8', '#fff', 512, 100, 50) }));
      letreiro.position.set(0, H + 0.62, D / 2 + 0.2); g.add(letreiro);
      caixa(W - 0.4, 0.45, 0.1, mat(0x111827), 0, H + 0.62, D / 2 + 0.12);
      for (const x of [-2.4, 2.4]) { const pr = caixa(0.6, 1.9, 3.4, mat(0x78716c), x, 0.95, -0.6); for (let k = 0; k < 4; k++) caixa(0.5, 0.25, 0.4, mat([0xef4444, 0x22c55e, 0xfacc15, 0x3b82f6][k]), x, 0.5 + k * 0.42, -1.6 + k * 0.6); pr.castShadow = true; }
      caixa(2.2, 1.0, 0.7, mat(0x92400e), 0.6, 0.5, -1.6);                               // balcão
      o.posVitima = L(-0.8, -2.0); o.ryVitima = o.local.ry;                              // atrás, perto do balcão, olhando para a porta
      o.saida = L(0, D / 2 + 1.5);
      o.seguro = L(0, D / 2 + 11);                                                        // ponto de encontro, ao lado da ambulância
      chama(-0.7, 3.4, 0, 0.95); chama(0.8, 3.3, 0, 0.9); chama(-2.3, 1.6, 0, 0.85); chama(2.2, 1.2, 0, 0.8); chama(0.4, -0.4, 0, 0.75); chama(-1.4, -0.9, 0, 0.7);
      this._prepararVitima(o);
    }
    o.montada = true;
  }

  _mundo(o, x, z) { const c = Math.cos(o.local.ry), s = Math.sin(o.local.ry); return { x: o.local.x + x * c + z * s, z: o.local.z - x * s + z * c }; }
  _colidir(o, x, z, sx, sz) {
    const p = this._mundo(o, x, z), giro = Math.abs(Math.sin(o.local.ry)) > 0.5, ax = (giro ? sz : sx) / 2, az = (giro ? sx : sz) / 2;
    const b = { minX: p.x - ax, maxX: p.x + ax, minZ: p.z - az, maxZ: p.z + az };
    this.ctx.colisores?.push(b); this._colisores.push(b); this.ctx.reindexar?.();
  }

  // ------------------------------------------------------------------------- Dona Cida e ambulância
  async _carregarVitima() {
    if (this._promVitima) return this._promVitima;
    this._promVitima = (async () => {
      const base = this.ctx.base;
      const pers = await Personagem.carregar(`${base}/personagens/elenco/npc/velha.glb`).catch(() => Personagem.carregar(`${base}/personagens/elenco/velha.glb`));
      pers.obj.rotation.order = 'YXZ'; pers.obj.visible = false; pers.obj.traverse(m => { if (m.isMesh) { m.castShadow = true; m.frustumCulled = false; } });
      this.scene.add(pers.obj);
      this.vitima = { pers, estado: 'fora', cerebro: null, giro: 0, fala: '', tFala: 0, acum: 0, viuBombeiro: false };
      try {
        const amb = (await new GLTFLoader().loadAsync(`${base}/veiculos/ambulance.glb`)).scene; amb.scale.setScalar(1.7); amb.visible = false;
        amb.traverse(m => { if (m.isMesh) m.castShadow = true; }); this.scene.add(amb); this.ambulancia = amb;
      } catch (e) { console.warn('ambulância', e); }
      const o = this.ocorrencias?.find(x => x.tipo === 'loja' && x.montada); if (o) this._prepararVitima(o);
    })();
    return this._promVitima;
  }

  _prepararVitima(o) {
    const v = this.vitima; if (!v) return;
    v.cerebro = new CerebroPlastico(null, CFG_VITIMA);
    v.estado = 'presa'; v.o = o; v.giro = 0; v.viuBombeiro = false; v.salvaT = 0;
    const p = v.pers.obj; p.position.set(o.posVitima.x, 0.12, o.posVitima.z); p.rotation.set(0, o.ryVitima, 0); p.visible = true;
    v.pers.tocar('Assustado'); v.pers.rosto({ expressao: 'medo', forca: 1 }); v.pers.piscarAuto(true);
    if (this.ambulancia) { const a = this._mundo(o, 4.2, 3 + 11); this.ambulancia.position.set(a.x, 0, a.z); this.ambulancia.rotation.y = o.local.ry + Math.PI / 2; this.ambulancia.visible = true; }
    // anel verde do ponto de encontro
    const anel = new THREE.Mesh(new THREE.RingGeometry(1.7, 2.1, 32), new THREE.MeshBasicMaterial({ color: 0x22c55e, side: THREE.DoubleSide, transparent: true, opacity: 0.85 }));
    anel.rotation.x = -Math.PI / 2; anel.position.set(0, 0.08, 3 + 11); o.grupo.add(anel); o.anelSeguro = anel;
    const ia = this.ctx.npcsIA;
    ia?.registrarNpcExterno?.({ id: 'bombeiro_vitima', nome: 'Dona Cida', cargo: 'Vítima presa no incêndio', voz: 'Leda', cor: '#f59e0b', pitch: 1.1, instrucao: () => instrucaoVitima() }, v.pers, {
      posicao: () => ({ x: p.position.x, z: p.position.z }),
      ativo: () => this.ativa && (v.estado === 'presa' || v.estado === 'segue' || v.estado === 'trava' || (v.estado === 'salva' && v.salvaT < 8)),
      aoFalaJogador: (txt) => this._aoFalaVitima(txt),
      aoFalaNpc: txt => this._falaVitima(txt),
      aoBoca: b => v.pers.rosto({ boca: b }),
      respostaPadrao: () => respostaVitima(v.cerebro, null, v.giro++, v.estado),
    });
  }

  _aoFalaVitima(txt) {
    const v = this.vitima; if (!v?.cerebro || !this.ativa) return null;
    const r = aplicarFalaVitima(v.cerebro, txt);
    if (r.palavras < 2) return null;
    if (r.sentidos.includes('gritou')) this.ctx.toast?.('😣 Gritar com ela só aumenta o pânico. Fale com calma.');
    return { resposta: respostaVitima(v.cerebro, r, v.giro++, v.estado), prefixo: resumoVitima(v.cerebro, this._extraVitima()) };
  }
  _extraVitima() {
    const v = this.vitima; const perto = this._chamaPerto(v.pers.obj.position.x, v.pers.obj.position.z, 2.6) ? 'fogo-perto' : 'fogo-longe';
    return `${perto} ${v.estado}`;
  }
  _falaVitima(txt) { const v = this.vitima; if (!v) return; v.fala = txt; v.tFala = Math.min(9, 3 + txt.length * 0.05); }

  /** atalho sem microfone nem teclado: frases calmas prontas (passam pelo mesmo caminho do chat) */
  _acalmarRapido() {
    const v = this.vitima; if (!v?.cerebro) return;
    const frases = ['Calma, eu sou bombeiro. Eu vou tirar a senhora daqui.', 'Respira devagar, eu estou aqui com a senhora.', 'Qual o seu nome? Fica abaixada e cobre o nariz com a blusa.', 'Vem comigo, segura na minha mão. Vamos juntos.'];
    const f = frases[(this._acalmouN = (this._acalmouN || 0) + 1) % frases.length];
    this._tAcalmar = this.t;
    const ia = this.ctx.npcsIA;
    if (ia?.enviarMensagem && ia.npcs?.has('bombeiro_vitima')) ia.enviarMensagem(f, 'bombeiro_vitima');
    else { aplicarFalaVitima(v.cerebro, f); this._falaVitima(respostaVitima(v.cerebro, null, v.giro++, v.estado)); }
    this.ctx.toast?.(`🗣️ Você: "${f}"`);
  }

  _atualizarVitima(dt, jog) {
    const v = this.vitima, o = this.atual;
    if (!v || v.estado === 'fora' || !v.cerebro) return;
    v.pers.atualizar(dt);
    if (v.tFala > 0) v.tFala -= dt;
    const p = v.pers.obj.position, cb = v.cerebro;
    const dJog = Math.hypot(jog.x - p.x, jog.z - p.z);
    if (v.estado === 'salva') { v.salvaT += dt; return; }
    // sentidos contínuos, 4 vezes por segundo
    v.acum += dt;
    if (v.acum >= 0.25) {
      const passo = v.acum; v.acum = 0;
      const ch = this._chamaPerto(p.x, p.z, 2.6);
      if (ch) cb.perceber('fogo_perto', passo * clamp(ch.i, 0.3, 1.2) * (v.estado === 'segue' ? 2.2 : 1));
      if (dJog > 10) cb.perceber('sozinha', passo);
      else if (!this._chamaPerto(p.x, p.z, 5) && dJog < 6) cb.perceber('sem_fogo', passo);
      if (!v.viuBombeiro && dJog < 4.5) { v.viuBombeiro = true; cb.perceber('chegou_perto', 1); this.ctx.toast?.('🗣️ Converse com a Dona Cida para acalmá-la (chat 💬, microfone K ou [E]). Ela só sai com você quando confiar.'); }
      cb.atualizar(passo);
    }
    const panico = cb.emo.panico;
    v.pers.rosto({ expressao: panico > 0.6 ? 'medo' : panico > 0.35 ? 'surpresa' : 'neutro', forca: clamp(panico + 0.2, 0.3, 1) });
    if (v.estado === 'presa' && querSeguir(cb) && dJog < 5.5) {
      v.estado = 'segue'; v.pers.tocar('Andar'); this._falaVitima(respostaVitima(cb, null, v.giro++, 'segue'));
      this.ctx.npcsIA?.dizerComoNpc?.('bombeiro_vitima', '[Você decidiu confiar no bombeiro: diga em uma frase curta que vai sair com ele agora.]', v.fala);
      this.ctx.toast?.('🤝 Ela confia em você! Leve a Dona Cida até a ambulância (anel verde). Mantenha o caminho sem fogo.');
      this.marcador.x = o.seguro.x; this.marcador.z = o.seguro.z;
    } else if (v.estado === 'segue' && panico > VITIMA.panicoTrava) {
      v.estado = 'trava'; v.pers.tocar('Assustado'); this._falaVitima(respostaVitima(cb, null, v.giro++, 'trava'));
      this.ctx.toast?.('😱 Ela travou de medo! Apague o fogo perto dela e acalme-a de novo.');
    } else if (v.estado === 'trava' && panico <= VITIMA.panicoParaSeguir + 0.08 && dJog < 6) {
      v.estado = 'segue'; v.pers.tocar('Andar');
    }
    if (v.estado === 'segue') {
      // anda até 1,8 m atrás do bombeiro, desviando das chamas
      const ax = jog.x - p.x, az = jog.z - p.z, d = Math.hypot(ax, az);
      if (d > 2.0) {
        let dx = ax / d, dz = az / d;
        for (const c of this.atual?.chamas || []) { const ox = p.x - c.x, oz = p.z - c.z, od = Math.hypot(ox, oz); if (od < 2.2 && od > 0.01) { dx += ox / od * (2.2 - od) * 0.8; dz += oz / od * (2.2 - od) * 0.8; } }
        const n = Math.hypot(dx, dz) || 1, vel = d > 6 ? 2.6 : 1.7;
        p.x += dx / n * vel * dt; p.z += dz / n * vel * dt;
        v.pers.obj.rotation.y = Math.atan2(dx, dz);
        if (v._anim !== (d > 6 ? 'Correr' : 'Andar')) { v._anim = d > 6 ? 'Correr' : 'Andar'; v.pers.tocar(v._anim); }
      } else if (v._anim !== 'Parado') { v._anim = 'Parado'; v.pers.tocar('Parado'); }
      if (o?.seguro && Math.hypot(p.x - o.seguro.x, p.z - o.seguro.z) < 2.4) this._vitimaSalva();
    }
  }

  _vitimaSalva() {
    const v = this.vitima; v.estado = 'salva'; v.salvaT = 0; v.pers.tocar('Parado'); v.pers.rosto({ expressao: 'sorriso', forca: 0.8 });
    this._falaVitima(respostaVitima(v.cerebro, null, v.giro++, 'salva'));
    this.ctx.npcsIA?.dizerComoNpc?.('bombeiro_vitima', '[Você está a salvo, do lado da ambulância. Agradeça ao bombeiro em uma frase, emocionada.]', v.fala);
    this.ctx.onPontos?.(400);
    this.ctx.toast?.('🚑 Dona Cida está a salvo com os paramédicos! +400 pts');
    const o = this.atual; this.marcador.x = o.local.x; this.marcador.z = o.local.z;
    this._verificarControle(o);
  }

  // ------------------------------------------------------------------------- jogador: ferramentas
  trocarFerramenta() {
    if (!this.ativa) return;
    this.ferramenta = this.ferramenta === 'agua' ? 'co2' : 'agua';
    const f = FERRAMENTAS[this.ferramenta];
    this.ctx.toast?.(`${f.icone} ${f.nome} na mão${this.ferramenta === 'co2' ? ' · ideal para fogo elétrico ⚡' : ' · ideal para fogo comum 🔥'}`);
  }

  interacao(jx, jz, noVeiculo) {
    if (!this.ativa || this.estado !== 'ativa' || noVeiculo) return null;
    const o = this.atual; if (!o) return null;
    if (o.tipo === 'eletrico' && o.energia && o.quadro && Math.hypot(jx - o.quadro.x, jz - o.quadro.z) < 2.6) {
      return { texto: '[E] 🔌 Desligar a energia na chave geral', fazer: () => this._desligarEnergia(o) };
    }
    const v = this.vitima;
    if (o.tipo === 'loja' && v && (v.estado === 'presa' || v.estado === 'trava') && Math.hypot(jx - v.pers.obj.position.x, jz - v.pers.obj.position.z) < 4.5 && this.t - (this._tAcalmar ?? -9) > 3.5) {
      return { texto: '[E] 🗣️ Falar com calma com a Dona Cida', fazer: () => this._acalmarRapido() };
    }
    return null;
  }

  _desligarEnergia(o) {
    o.energia = false; if (o.alavanca) o.alavanca.rotation.z = -0.5;
    for (const c of o.chamas) c.eletrica = false;
    this.sons.tocar('faisca2', 0.5); this.sons.nivel('transformador_laco', 0);
    this.ctx.toast?.('🔌 Energia cortada! Sem corrente, o fogo virou comum: agora a água pode ser usada.');
  }

  // ------------------------------------------------------------------------- laço
  /** ctx: { jogador: {x,z,y}, noVeiculo, camYaw, caminhao: {x,z} | null, dentroCaminhao } */
  atualizar(dt, c) {
    if (!this.ativa) return;
    this.t += dt;
    const o = this.atual, jog = c.jogador;
    // tanque: enche perto do caminhão (ou dentro dele)
    const pertoCam = c.dentroCaminhao || (c.caminhao && Math.hypot(jog.x - c.caminhao.x, jog.z - c.caminhao.z) < 7.5);
    if (pertoCam && (this.tanque.agua < 100 || this.tanque.co2 < 100)) {
      const antes = this.tanque.agua;
      this.tanque.agua = Math.min(100, this.tanque.agua + 45 * dt); this.tanque.co2 = Math.min(100, this.tanque.co2 + 45 * dt);
      if (antes < 100 && this.tanque.agua >= 100) this.ctx.toast?.('🚒 Tanques cheios: água e CO₂ a 100%.');
    }
    // jato
    const f = FERRAMENTAS[this.ferramenta];
    const querJato = this.estado === 'ativa' && this.jato && !c.noVeiculo;
    const temCarga = this.tanque[this.ferramenta] > 0;
    if (querJato && !temCarga && this.t - (this._avisoVazio ?? -9) > 4) { this._avisoVazio = this.t; this.ctx.toast?.(`${f.icone} ${f.nome} acabou! Volte ao caminhão 🚒 para encher o tanque.`); }
    const jorrando = querJato && temCarga;
    const fx = Math.sin(c.camYaw), fz = Math.cos(c.camYaw);
    const bx = jog.x + fx * 0.65, bz = jog.z + fz * 0.65, by = (jog.y || 0) + 1.15;
    if (jorrando) {
      this.tanque[this.ferramenta] = Math.max(0, this.tanque[this.ferramenta] - f.gasto * dt);
      c.virar?.(c.camYaw);
      this._emitirJato(dt, bx, by, bz, fx, fz);
    }
    // fogo
    let somaI = 0, maisPerto = 1e9, nEletrica = 0;
    if (o && o.montada) {
      const def = o.def;
      const dCentro = Math.hypot(jog.x - o.local.x, jog.z - o.local.z);
      if (!o.chegou && dCentro < 35) { o.chegou = true; this.ctx.toast?.(o.tipo === 'eletrico' ? '⚡ Fogo elétrico! Água conduz corrente: use o CO₂ (T) ou desligue a chave geral [E] antes de usar água.' : o.tipo === 'loja' ? '🏪 Tem uma pessoa lá dentro! Abra caminho pela porta e fale com ela.' : '🔥 Fogo comum: use água (💧). Mire na base das chamas.'); }
      for (let k = o.chamas.length - 1; k >= 0; k--) {
        const ch = o.chamas[k];
        // atingida pelo jato?
        let hit = 0;
        if (jorrando) {
          const dx = ch.x - bx, dz = ch.z - bz, d = Math.hypot(dx, dz);
          if (d < f.alcance + 0.8) { const ang = Math.acos(clamp((dx * fx + dz * fz) / (d || 1), -1, 1)); if (ang < f.cone + Math.atan2(0.9, Math.max(d, 0.5))) hit = 1 - 0.45 * d / f.alcance; }
        }
        if (hit > 0) {
          ch.ultHit = this.t;
          if (ch.eletrica && this.ferramenta === 'agua') {
            ch.i = Math.min(1.35, ch.i + 0.3 * dt); this.stats.aguaNoEletrico = true;
            this._faiscas(ch, 3); this.sons.tocar('estouro_eletrico', 0.5, 1.4);
            if (this.t - (this._avisoEl ?? -99) > 6) { this._avisoEl = this.t; this.ctx.toast?.('⚡ Água em fogo elétrico piora tudo! Use o CO₂ (T) ou desligue a chave geral.'); }
          } else {
            const forca = this.ferramenta === 'co2' && !ch.eletrica ? 0.35 : 1;
            ch.i -= f.apaga * forca * hit * dt;
            if (Math.random() < dt * 6) this.pFum.emitir({ x: ch.x, y: ch.y + 0.6, z: ch.z, vx: (Math.random() - 0.5), vy: 1.4, vz: (Math.random() - 0.5), vida: 1.6, s0: 0.8, s1: 2.6, cor: [0.95, 0.95, 0.97], a0: 0.55, sobe: 0.6, ar: 1 });
            this.sons.tocar('vapor', 0.35, 1.1);
            if (this.ferramenta === 'co2' && !ch.eletrica && this.t - (this._avisoCo2 ?? -99) > 10) { this._avisoCo2 = this.t; this.ctx.toast?.('🧯 O CO₂ é fraco em fogo comum. Para este, use água (T).'); }
          }
          if (ch.i <= 0) { this._chamaApagou(o, k); continue; }
        } else if (this.t - ch.ultHit > 0.6) {
          ch.i = Math.min(1.25, ch.i + def.cresce * dt);
        }
        // espalha
        if (ch.i > 0.8 && this.t - ch.ultHit > 1) {
          ch.tEsp -= dt;
          if (ch.tEsp <= 0) { ch.tEsp = 6 + Math.random() * 4; if (o.chamas.length < def.max) this._espalhar(o, ch); }
        }
        somaI += ch.i; if (ch.eletrica) nEletrica++;
        maisPerto = Math.min(maisPerto, Math.hypot(jog.x - ch.x, jog.z - ch.z));
        if (ch.eletrica && Math.random() < dt * 1.5) this._faiscas(ch, 2);
        if (Math.random() < dt * (0.9 + ch.i * 1.6)) this.pFum.emitir({ x: ch.x + (Math.random() - 0.5) * 0.4, y: ch.y + 1.4 * ch.i + 0.4, z: ch.z + (Math.random() - 0.5) * 0.4, vx: (Math.random() - 0.5) * 0.5, vy: 1.2, vz: (Math.random() - 0.5) * 0.5, vida: 3.6, s0: 0.9, s1: 3.8, cor: ch.eletrica ? [0.16, 0.16, 0.2] : [0.24, 0.23, 0.22], a0: 0.5, sobe: 0.35, ar: 0.6 });
      }
      // dano do local (antes de chegar, o fogo cresce mais devagar)
      if (this.estado === 'ativa' && !o.controlada) {
        o.dano = Math.min(100, o.dano + dt * def.danoK * somaI * (o.chegou ? 1 : 0.35));
        this.stats.danoMax = Math.max(this.stats.danoMax, o.dano);
        if (o.dano >= 100) this._falhar(`O fogo tomou conta: ${o.def.titulo.toLowerCase()} (${o.local.nome}).`);
      }
      if (o.mancha) { const r = 1.5 + o.dano * 0.05; o.mancha.scale.setScalar(r); o.mancha.material.opacity = Math.min(0.7, 0.15 + o.dano / 140); }
      if (o.tipo === 'eletrico') this.sons.nivel('transformador_laco', o.energia ? 0.22 * clamp(1 - Math.hypot(jog.x - o.local.x, jog.z - o.local.z) / 30, 0, 1) : 0);
      if (o.tipo === 'loja') this._atualizarVitima(dt, jog);
      if (!o.controlada && o.chamas.length === 0) this._verificarControle(o);
    }
    // sons do fogo e do jato
    const volFogo = somaI > 0 ? clamp(somaI / 5, 0.25, 1) * clamp(1 - (maisPerto - 2) / 35, 0, 1) * 0.55 : 0;
    this.sons.nivel('fogo_laco', volFogo);
    this.sons.nivel('agua_jato_laco', jorrando && this.ferramenta === 'agua' ? 0.42 : 0);
    this.sons.nivel('co2_laco', jorrando && this.ferramenta === 'co2' ? 0.38 : 0);
    this._desenhar(dt);
    this._hudAtualizar(c);
  }

  _emitirJato(dt, bx, by, bz, fx, fz) {
    const agua = this.ferramenta === 'agua';
    const n = Math.round(dt * (agua ? 70 : 45)) + (Math.random() < (dt * (agua ? 70 : 45)) % 1 ? 1 : 0);
    for (let i = 0; i < n; i++) {
      const esp = (Math.random() - 0.5) * (agua ? 0.12 : 0.35), cx = fx * Math.cos(esp) - fz * Math.sin(esp), cz = fz * Math.cos(esp) + fx * Math.sin(esp);
      if (agua) {
        const v = 15 + Math.random() * 2.5;
        this.pAgua.emitir({ x: bx, y: by, z: bz, vx: cx * v, vy: 2.6 + Math.random() * 1.2, vz: cz * v, vida: 1.1, s0: 0.16, s1: 0.5, cor: [0.72, 0.86, 1.0], a0: 0.85, g: 9.8, ar: 0.15,
          aoChao: p => { if (Math.random() < 0.3) this.pFum.emitir({ x: p.x, y: 0.15, z: p.z, vx: 0, vy: 0.6, vz: 0, vida: 0.5, s0: 0.3, s1: 0.9, cor: [0.85, 0.92, 1], a0: 0.5 }); } });
      } else {
        const v = 7 + Math.random() * 2;
        this.pAgua.emitir({ x: bx, y: by, z: bz, vx: cx * v, vy: 0.3 + Math.random() * 0.6, vz: cz * v, vida: 0.85, s0: 0.25, s1: 1.6, cor: [0.97, 0.98, 1.0], a0: 0.7, ar: 2.2 });
      }
    }
  }

  _faiscas(ch, n) {
    for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, v = 2 + Math.random() * 4; this.pFaisca.emitir({ x: ch.x, y: ch.y + 0.8 + Math.random() * 0.6, z: ch.z, vx: Math.cos(a) * v, vy: 2 + Math.random() * 3, vz: Math.sin(a) * v, vida: 0.45, s0: 0.12, s1: 0.04, cor: [0.7, 0.85, 1.0], a0: 1, g: 9.8, ar: 0.5 }); }
    if (Math.random() < 0.35) this.sons.tocar(Math.random() < 0.5 ? 'faisca1' : 'faisca2', 0.32, 0.25);
  }

  _espalhar(o, ch) {
    const a = this.R() * Math.PI * 2, d = 1.8 + this.R() * 1.8;
    let x = ch.x + Math.cos(a) * d, z = ch.z + Math.sin(a) * d;
    const rx = x - o.local.x, rz = z - o.local.z, r = Math.hypot(rx, rz), lim = o.tipo === 'loja' ? 5.5 : 5;
    if (r > lim) { x = o.local.x + rx / r * lim; z = o.local.z + rz / r * lim; }
    if (o.chamas.some(c => Math.hypot(c.x - x, c.z - z) < 1.2)) return;
    o.chamas.push({ x, z, y: 0, i: 0.35, eletrica: !!(ch.eletrica && o.energia), seed: Math.random() * 100, tEsp: 6 + Math.random() * 4, ultHit: -9 });
  }

  _chamaApagou(o, k) {
    const ch = o.chamas[k]; o.chamas.splice(k, 1);
    for (let i = 0; i < 6; i++) this.pFum.emitir({ x: ch.x, y: ch.y + 0.5, z: ch.z, vx: (Math.random() - 0.5) * 1.2, vy: 1.2 + Math.random(), vz: (Math.random() - 0.5) * 1.2, vida: 2, s0: 0.8, s1: 3, cor: [0.92, 0.92, 0.95], a0: 0.6, sobe: 0.4, ar: 0.8 });
    const v = this.vitima;
    if (v?.cerebro && o.tipo === 'loja' && v.estado !== 'salva' && Math.hypot(ch.x - v.pers.obj.position.x, ch.z - v.pers.obj.position.z) < 4) v.cerebro.perceber('apagou_fogo_perto', 1);
  }

  _chamaPerto(x, z, r) { let m = null, md = r; for (const c of this.atual?.chamas || []) { const d = Math.hypot(c.x - x, c.z - z); if (d < md) { md = d; m = c; } } return m; }

  _verificarControle(o) {
    if (o.controlada || o.chamas.length) return;
    if (o.tipo === 'loja' && this.vitima && this.vitima.estado !== 'salva') {
      if (!o._avisoVit) { o._avisoVit = true; this.ctx.toast?.('🔥 Fogo apagado! Agora tire a Dona Cida daí: leve-a até a ambulância (anel verde).'); }
      return;
    }
    o.controlada = true;
    this.ctx.onPontos?.(300);
    this.sons.nivel('transformador_laco', 0);
    if (this.idx < this.ocorrencias.length - 1) {
      this.ctx.toast?.(`✅ Incêndio controlado em ${o.local.nome}! +300 pts · Abasteça no caminhão: o próximo chamado chega em instantes.`);
      this._timerProx = setTimeout(() => { if (this.ativa && this.estado === 'ativa') this._proximoChamado(); }, 4500);
    } else this._vencer();
  }

  _falhar(motivo) {
    if (this.estado !== 'ativa') return;
    this.estado = 'falhou'; this.jato = false;
    this.ctx.aoFalhar?.(motivo);
    this.ctx.toast?.(`💥 ${motivo} A operação vai recomeçar.`);
    setTimeout(() => { if (this.ativa && this.estado === 'falhou') this.reiniciar(); }, 4000);
  }

  _vencer() {
    this.estado = 'vitoria'; this.jato = false;
    const crit = [true, this.stats.danoMax < 50, !this.stats.aguaNoEletrico && this.t < TEMPO_OURO];
    const estrelas = crit.filter(Boolean).length;
    this.ctx.onPontos?.(500);
    this.marcador.feito = true;
    this.ctx.onConcluir?.({ estrelas, criterios: ESTRELAS.map((texto, i) => ({ texto, ok: crit[i] })), tempo: this.t });
  }

  // ------------------------------------------------------------------------- desenho
  _desenhar(dt) {
    const L = this.loteFogo; let k = 0;
    for (const o of this.ocorrencias) for (const ch of o.chamas) {
      const fl = 0.88 + 0.12 * Math.sin(this.t * 13 + ch.seed) + 0.06 * Math.sin(this.t * 23 + ch.seed * 2);
      const h = (0.7 + 1.9 * ch.i) * fl, w = 0.55 + 0.9 * ch.i;
      if (ch.eletrica) {
        L.por(k++, ch.x, ch.y, ch.z, w * 1.05, h, 0.35, 0.55, 1.0, 0.85);
        L.por(k++, ch.x, ch.y, ch.z, w * 0.55, h * 0.7, 0.85, 0.92, 1.0, 0.95);
      } else {
        L.por(k++, ch.x, ch.y, ch.z, w * 1.15, h, 1.0, 0.42, 0.08, 0.9);
        L.por(k++, ch.x, ch.y, ch.z, w * 0.6, h * 0.66, 1.0, 0.86, 0.35, 0.95);
      }
      L.por(k++, ch.x, ch.y + 0.05, ch.z, w * 2.4, w * 1.1, ch.eletrica ? 0.25 : 0.9, ch.eletrica ? 0.35 : 0.3, ch.eletrica ? 0.8 : 0.05, 0.25 * ch.i);   // brilho no chão
      if (k > L.n - 3) break;
    }
    k = this.pFaisca.atualizar(dt, L, k);
    L.enviar(k);
    let m = this.pFum.atualizar(dt, this.loteFum, 0);
    m = this.pAgua.atualizar(dt, this.loteFum, m);
    this.loteFum.enviar(m);
  }

  // ------------------------------------------------------------------------- HUD
  _montarHud() {
    this.hud?.remove();
    const el = document.createElement('div'); el.id = 'hud-bombeiro';
    el.innerHTML = `<div class="hb-tit"></div><div class="hb-linha"><span>🔥 Dano</span><i class="hb-barra"><b class="hb-dano"></b></i><em class="hb-dano-n"></em></div>
      <div class="hb-linha hb-f" data-f="agua"><span>💧 Água</span><i class="hb-barra"><b class="hb-agua"></b></i><em class="hb-agua-n"></em></div>
      <div class="hb-linha hb-f" data-f="co2"><span>🧯 CO₂</span><i class="hb-barra"><b class="hb-co2"></b></i><em class="hb-co2-n"></em></div>
      <div class="hb-vit oculto"><div class="hb-linha"><span>😰 Pânico</span><i class="hb-barra"><b class="hb-pan"></b></i></div><div class="hb-linha"><span>🤝 Confiança</span><i class="hb-barra"><b class="hb-conf"></b></i></div><div class="hb-fala"></div></div>
      <div class="hb-dica"></div>`;
    document.body.appendChild(el); this.hud = el;
    if (!document.getElementById('css-hud-bombeiro')) {
      const st = document.createElement('style'); st.id = 'css-hud-bombeiro';
      st.textContent = `#hud-bombeiro{position:fixed;left:max(10px,env(safe-area-inset-left));bottom:calc(150px + env(safe-area-inset-bottom));z-index:24;width:236px;padding:9px 11px;border-radius:12px;background:rgba(8,20,38,.78);border:1px solid rgba(125,211,252,.35);color:#e0f2fe;font:12px/1.3 system-ui,sans-serif;pointer-events:none;backdrop-filter:blur(6px)}
      #hud-bombeiro .hb-tit{font-weight:800;font-size:12.5px;margin-bottom:6px;color:#fff}
      #hud-bombeiro .hb-linha{display:flex;align-items:center;gap:6px;margin:3px 0}
      #hud-bombeiro .hb-linha>span{width:78px;white-space:nowrap}
      #hud-bombeiro .hb-barra{flex:1;height:8px;border-radius:5px;background:rgba(255,255,255,.12);overflow:hidden;display:block}
      #hud-bombeiro .hb-barra b{display:block;height:100%;border-radius:5px;transition:width .15s}
      #hud-bombeiro .hb-dano{background:linear-gradient(90deg,#f59e0b,#dc2626)} #hud-bombeiro .hb-agua{background:#38bdf8} #hud-bombeiro .hb-co2{background:#e2e8f0}
      #hud-bombeiro .hb-pan{background:#a78bfa} #hud-bombeiro .hb-conf{background:#22c55e}
      #hud-bombeiro em{font-style:normal;width:32px;text-align:right;opacity:.85}
      #hud-bombeiro .hb-f{opacity:.55} #hud-bombeiro .hb-f.ativo{opacity:1;font-weight:700}
      #hud-bombeiro .hb-fala{margin-top:4px;font-style:italic;color:#fde68a;min-height:0}
      #hud-bombeiro .hb-dica{margin-top:5px;font-size:11px;opacity:.75}
      #hud-bombeiro .oculto{display:none}
      .bombeiro-btn{display:none!important;pointer-events:auto}
      body.pers-bombeiro .bombeiro-btn{display:inline-flex!important;background:rgba(14,116,144,.86);border-color:#7dd3fc}
      @media (max-width:760px){#hud-bombeiro{width:200px;font-size:11px;bottom:calc(210px + env(safe-area-inset-bottom))}}`;
      document.head.appendChild(st);
    }
  }

  _hudAtualizar(c) {
    const el = this.hud; if (!el) return;
    if ((this._hudT = (this._hudT || 0) + 1) % 6) return;      // 10 vezes por segundo basta
    const o = this.atual, q = s => el.querySelector(s);
    const mm = Math.floor(this.t / 60), ss = String(Math.floor(this.t % 60)).padStart(2, '0');
    q('.hb-tit').textContent = o ? `🚒 ${this.idx + 1}/3 · ${o.def.icone} ${o.def.titulo} · ${o.local.nome} · ⏱ ${mm}:${ss}` : '🚒 Emergência';
    const dano = o ? Math.round(o.dano) : 0;
    q('.hb-dano').style.width = `${dano}%`; q('.hb-dano-n').textContent = `${dano}%`;
    q('.hb-agua').style.width = `${this.tanque.agua}%`; q('.hb-agua-n').textContent = `${Math.round(this.tanque.agua)}%`;
    q('.hb-co2').style.width = `${this.tanque.co2}%`; q('.hb-co2-n').textContent = `${Math.round(this.tanque.co2)}%`;
    for (const f of el.querySelectorAll('.hb-f')) f.classList.toggle('ativo', f.dataset.f === this.ferramenta);
    const v = this.vitima, comVit = o?.tipo === 'loja' && v?.cerebro && v.estado !== 'fora';
    q('.hb-vit').classList.toggle('oculto', !comVit);
    if (comVit) {
      q('.hb-pan').style.width = `${Math.round(v.cerebro.emo.panico * 100)}%`; q('.hb-conf').style.width = `${Math.round(v.cerebro.emo.confianca * 100)}%`;
      q('.hb-fala').textContent = v.tFala > 0 && v.fala ? `Dona Cida: "${v.fala}"` : '';
    }
    q('.hb-dica').textContent = c.noVeiculo ? 'Saia do caminhão perto do fogo (E).' : `Segure F, o clique ou 💦 para o jato · T troca para ${this.ferramenta === 'agua' ? 'CO₂' : 'água'}`;
  }

  /** estado resumido (para testes) */
  info() {
    const o = this.atual, v = this.vitima;
    return {
      ativa: this.ativa, estado: this.estado, t: +this.t.toFixed(1), idx: this.idx, ferramenta: this.ferramenta, tanque: { ...this.tanque }, stats: { ...this.stats },
      ocorrencias: (this.ocorrencias || []).map(x => ({ tipo: x.tipo, local: x.local.id, x: x.local.x, z: x.local.z, chamas: x.chamas.length, soma: +x.chamas.reduce((s, c) => s + c.i, 0).toFixed(2), dano: +x.dano.toFixed(1), controlada: x.controlada, energia: x.energia })),
      vitima: v?.cerebro ? { estado: v.estado, panico: +v.cerebro.emo.panico.toFixed(2), confianca: +v.cerebro.emo.confianca.toFixed(2), x: +v.pers.obj.position.x.toFixed(1), z: +v.pers.obj.position.z.toFixed(1) } : null,
      alvo: { x: this.marcador.x, z: this.marcador.z },
    };
  }
}
