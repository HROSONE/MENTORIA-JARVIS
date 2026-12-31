// HRYZ CITY — Jogo 3D de mundo aberto na Cidade Oficial do canal (Three.js r160)
// Controles: WASD/Setas, Shift (correr), Espaço (pular / freio de mão), E (entrar/sair do carro),
// L (sirene/giroflex), F (faróis), N (dia/noite), R (chuva), V (câmera), C (personagem), M (som), H (ajuda).
// Armas (a pé): 1 pistola, 2 metralhadora, 3 ou G guardar, clique esquerdo atira (segure para rajada na metralhadora), X recarregar.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { TILE, CALCADA, ESCALA_VEICULO } from '../videos/biblioteca3d/cidade/kit.js';
import { Personagem } from '../videos/biblioteca3d/personagens/elenco/elenco.js';
import { Corredor } from '../videos/biblioteca3d/personagens/corredor/corredor.js';
import { instalarAnimacoesUniversal } from '../videos/biblioteca3d/animacoes/universal.js';
import { criarViatura, criarAmbiente } from '../videos/biblioteca3d/veiculos/policia/viatura.js';
import { criarAmbulancia } from '../videos/biblioteca3d/veiculos/ambulancia/ambulancia.js';
import * as Hatch from '../videos/biblioteca3d/veiculos/hatch/hatch.js';
import * as Taxi from '../videos/biblioteca3d/veiculos/taxi/taxi.js';
import * as Picape from '../videos/biblioteca3d/veiculos/picape/picape.js';
import * as Onibus from '../videos/biblioteca3d/veiculos/onibus/onibus.js';
import * as Bombeiros from '../videos/biblioteca3d/veiculos/bombeiros/bombeiros.js';
import * as Escavadeira from '../videos/biblioteca3d/veiculos/escavadeira/escavadeira.js';
import * as Retro from '../videos/biblioteca3d/veiculos/retroescavadeira/retroescavadeira.js';
import * as Carregadeira from '../videos/biblioteca3d/veiculos/carregadeira/carregadeira.js';
import * as Rolo from '../videos/biblioteca3d/veiculos/rolo/rolo.js';
import * as Basculante from '../videos/biblioteca3d/veiculos/basculante/basculante.js';
import { construirCanteiro, monteDeTerra } from './canteiro.js';
import { ControleMaquina, POSES } from './obra.js';
import { Musica } from './musica.js';
import { Garagem } from './garagem.js';
import { LodVeiculos } from './lod_veiculos.js';
import { iniciarTexturas } from './texturas.js';
import { LuzPintada, pintarObjeto, definirCeu } from './luz_pintada/luz_pintada.js';
import { VidaUrbana, dourado, noiteEm } from './vida_urbana.js';
import { MenuJogo } from './menu.js';
import { TerrenoCavavel } from './terreno.js';
import { Efeitos, VidaJogador, danoVeiculo } from './dano.js';
import { mesclarEstaticos } from './otimizar.js';
import { construirCidade, PONTOS_TELEPORTE, SELVA_INFO } from './cidade.js';
import { criarFaseLua, G_LUA } from './lua.js';
import { criarTrex } from './trex.js';
import { Armas } from './armas.js';
import { Abertura } from './abertura.js';
import { SalaPalco } from './sala_palco.js';
import { Sala } from './sala.js';
import { Missao, TORRE, CENA } from './missao.js';
import { BalaCam } from './balacam.js';
import { Loja } from './loja.js';
import { Condominio } from './condominio.js';
import { PoderesKael } from './poderes.js';
import { PilotoMoto } from './pilotar.js';
import * as CarrosGLB from '../videos/biblioteca3d/veiculos/carros_hryz/carrosGLB.js';
import * as MotoGLB from '../videos/biblioteca3d/veiculos/moto/motoGLB.js';
import * as MotoProc from '../videos/biblioteca3d/veiculos/moto/moto.js';
import { carregarCao, RACAS_CAES } from '../videos/biblioteca3d/animais/caes/cao.js';
import { VidaCachorro } from './caes.js';
import { GerenciadorFases, FASES_PERSONAGEM, obterFaseDef } from './fases.js';
import { MissaoMarte } from './marte.js';
import { SuperficieMarte, G_MARTE } from './superficie_marte.js';
import { ConfigIA, MotorAudioEspacial, testarConexaoGeminiLive } from './ia_live.js';
import { GerenciadorInteriores } from './interiores.js';
import { GerenciadorNpcsIA } from './npcs_ia.js';
import { SistemaVisibilidade } from './visibilidade.js';
import { HistoriaPortal } from './historia_portal.js';
import { ArmazemCampanha, TelaCampanha, faseCampanha, criteriosPorTempo } from './campanha.js';
import { ORIGEM_MARTE_SOLO } from './superficie_marte.js';
import { ORIGEM as ORIGEM_LUA } from './lua.js';
import { Cinema, refletir } from './cidade_cinema.js';

const BASE_BIB = './videos/biblioteca3d';
const clamp01 = x => Math.min(1, Math.max(0, x));

const PERSONAGENS_DEF = [
  { id: 'ciber_heroi', nome: 'Ciber-Herói',   tipo: 'realista', url: `${BASE_BIB}/personagens/ciber_heroi/ciber_heroi_jogo.glb`, velMult: 1.38, puloVy: 8.2, clipPulo: 'PuloNinja' },
  { id: 'caramelo',    nome: 'Caramelo',      tipo: 'cao',      velMult: RACAS_CAES.caramelo.velMult, puloVy: RACAS_CAES.caramelo.puloVy },
  { id: 'pastor',      nome: 'Pastor Alemão', tipo: 'cao',      velMult: RACAS_CAES.pastor.velMult,   puloVy: RACAS_CAES.pastor.puloVy },
  { id: 'dalmata',     nome: 'Dálmata',       tipo: 'cao',      velMult: RACAS_CAES.dalmata.velMult,  puloVy: RACAS_CAES.dalmata.puloVy },
  { id: 'pug',         nome: 'Pug',           tipo: 'cao',      velMult: RACAS_CAES.pug.velMult,      puloVy: RACAS_CAES.pug.puloVy },
  { id: 'policial',    nome: 'Policial',      tipo: 'elenco',   url: `${BASE_BIB}/personagens/elenco/policial.glb` },
  { id: 'kael',        nome: 'Kael',          tipo: 'elenco',   url: `${BASE_BIB}/personagens/elenco/kael.glb`, anime: true },
  { id: 'jovem_a',     nome: 'Jovem A',       tipo: 'elenco',   url: `${BASE_BIB}/personagens/elenco/jovem_a.glb` },
  { id: 'bombeiro',    nome: 'Bombeiro',      tipo: 'elenco',   url: `${BASE_BIB}/personagens/elenco/bombeiro.glb` },
  { id: 'astronauta',  nome: 'Astronauta',    tipo: 'elenco',   url: `${BASE_BIB}/personagens/elenco/astronauta_viseira.glb` },
  { id: 'guerreiro_marte', nome: 'Soldado HRYZ', tipo: 'realista', url: `${BASE_BIB}/personagens/hryz_trooper/hryz_trooper_jogo.glb`, armaFrente: 0.2, velMult: 1.22, puloVy: 6.8, ocultoNaSala: true },
  { id: 'operador',    nome: 'Operador',      tipo: 'elenco',   url: `${BASE_BIB}/personagens/elenco/operador.glb` },
  { id: 'corredor',    nome: 'Corredor',      tipo: 'corredor', url: `${BASE_BIB}/personagens/corredor/corredor-colorido.glb` },
  { id: 'silhueta',    nome: 'Silhueta Hryz', tipo: 'silhueta', url: `${BASE_BIB}/personagens/corredor/corredor.glb` },
];


// ====================================================================================================
// Áudio procedural leve (WebAudio): motor, sirene P71, porta, checkpoint e rugido do T. rex
// ====================================================================================================
class SomJogo {
  constructor() {
    this.ctx = null;
    this.mudo = false;
    this.motorOsc = null;
    this.motorGain = null;
    this.sireneOsc = null;
    this.sireneGain = null;
  }
  desbloquear() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    // Motor contínuo suave
    const filt = this.ctx.createBiquadFilter();
    filt.type = 'lowpass'; filt.frequency.value = 260;
    this.motorGain = this.ctx.createGain(); this.motorGain.gain.value = 0;
    this.motorOsc = this.ctx.createOscillator(); this.motorOsc.type = 'sawtooth'; this.motorOsc.frequency.value = 55;
    this.motorOsc.connect(filt); filt.connect(this.motorGain); this.motorGain.connect(this.ctx.destination);
    this.motorOsc.start();

    // Sirene policial (wail)
    const sFilt = this.ctx.createBiquadFilter();
    sFilt.type = 'bandpass'; sFilt.frequency.value = 950; sFilt.Q.value = 1.6;
    this.sireneGain = this.ctx.createGain(); this.sireneGain.gain.value = 0;
    this.sireneOsc = this.ctx.createOscillator(); this.sireneOsc.type = 'triangle'; this.sireneOsc.frequency.value = 700;
    this.sireneOsc.connect(sFilt); sFilt.connect(this.sireneGain); this.sireneGain.connect(this.ctx.destination);
    this.sireneOsc.start();
    this._carregarLatidos();
  }
  atualizar(t, { dirigindo, velAbs, sireneAtiva }) {
    if (!this.ctx) return;
    const now = this.ctx.currentTime;
    if (this.mudo) {
      this.motorGain.gain.setTargetAtTime(0, now, 0.06);
      this.sireneGain.gain.setTargetAtTime(0, now, 0.06);
      return;
    }
    const gMotor = dirigindo ? (0.028 + Math.min(velAbs / 45, 1) * 0.045) : 0;
    this.motorGain.gain.setTargetAtTime(gMotor, now, 0.08);
    this.motorOsc.frequency.setTargetAtTime(48 + Math.min(velAbs, 60) * 3.1, now, 0.07);

    const gSir = sireneAtiva ? 0.042 : 0;
    this.sireneGain.gain.setTargetAtTime(gSir, now, 0.06);
    if (sireneAtiva) {
      const wail = 650 + 430 * (0.5 + 0.5 * Math.sin(t * 4.4));
      this.sireneOsc.frequency.setTargetAtTime(wail, now, 0.03);
    }
  }
  tocarBeep(freq = 660, dur = 0.14, ganho = 0.08) {
    if (!this.ctx || this.mudo) return;
    const now = this.ctx.currentTime;
    const o = this.ctx.createOscillator(), g = this.ctx.createGain();
    o.type = 'sine'; o.frequency.setValueAtTime(freq, now);
    o.frequency.exponentialRampToValueAtTime(freq * 1.35, now + dur);
    g.gain.setValueAtTime(ganho, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + dur);
    o.connect(g); g.connect(this.ctx.destination);
    o.start(now); o.stop(now + dur + 0.02);
  }
  tocarPorta() {
    if (!this.ctx || this.mudo) return;
    const now = this.ctx.currentTime;
    const o = this.ctx.createOscillator(), g = this.ctx.createGain();
    o.type = 'triangle'; o.frequency.setValueAtTime(140, now);
    o.frequency.exponentialRampToValueAtTime(42, now + 0.11);
    g.gain.setValueAtTime(0.14, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
    o.connect(g); g.connect(this.ctx.destination);
    o.start(now); o.stop(now + 0.13);
  }
  tocarRugidoTrex(intensidade = 1) {
    if (!this.ctx || this.mudo) return;
    const now = this.ctx.currentTime;
    const dur = 1.35;
    const vol = Math.max(0.02, Math.min(1, intensidade)) * 0.22;

    // Camada grave gutural (sawtooth modulado)
    const o1 = this.ctx.createOscillator();
    const o2 = this.ctx.createOscillator();
    const filt = this.ctx.createBiquadFilter();
    const g = this.ctx.createGain();
    o1.type = 'sawtooth';
    o2.type = 'triangle';
    o1.frequency.setValueAtTime(142, now);
    o1.frequency.exponentialRampToValueAtTime(86, now + 0.35);
    o1.frequency.exponentialRampToValueAtTime(48, now + dur);
    o2.frequency.setValueAtTime(71, now);
    o2.frequency.exponentialRampToValueAtTime(34, now + dur);

    filt.type = 'lowpass';
    filt.frequency.setValueAtTime(480, now);
    filt.frequency.exponentialRampToValueAtTime(160, now + dur);
    filt.Q.value = 3.2;

    g.gain.setValueAtTime(0.001, now);
    g.gain.linearRampToValueAtTime(vol, now + 0.12);
    g.gain.exponentialRampToValueAtTime(0.001, now + dur);

    o1.connect(filt); o2.connect(filt); filt.connect(g); g.connect(this.ctx.destination);
    o1.start(now); o2.start(now);
    o1.stop(now + dur + 0.04); o2.stop(now + dur + 0.04);
  }
  tocarSoco(combo = 0) {
    if (!this.ctx || this.mudo) return;
    const now = this.ctx.currentTime;
    const o = this.ctx.createOscillator(), g = this.ctx.createGain();
    o.type = 'triangle';
    const f0 = combo === 2 ? 195 : (combo === 1 ? 165 : 145);
    o.frequency.setValueAtTime(f0, now);
    o.frequency.exponentialRampToValueAtTime(46, now + 0.11);
    g.gain.setValueAtTime(0.16, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
    o.connect(g); g.connect(this.ctx.destination);
    o.start(now); o.stop(now + 0.13);
  }
  tocarRolar() {
    if (!this.ctx || this.mudo) return;
    const now = this.ctx.currentTime;
    const o = this.ctx.createOscillator(), g = this.ctx.createGain();
    o.type = 'sine';
    o.frequency.setValueAtTime(120, now);
    o.frequency.exponentialRampToValueAtTime(52, now + 0.18);
    g.gain.setValueAtTime(0.11, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.20);
    o.connect(g); g.connect(this.ctx.destination);
    o.start(now); o.stop(now + 0.21);
  }
  _carregarLatidos() {
    if (this._latidosProm || !this.ctx) return;
    this._latidos = {};
    const arq = {
      grande:  ['./jogo/sons/latido_grande.mp3', './jogo/sons/latido_grande2.mp3'],
      medio:   ['./jogo/sons/latido_medio.mp3',  './jogo/sons/latido_medio2.mp3'],
      pequeno: ['./jogo/sons/latido_pequeno.mp3'],
      filhote: ['./jogo/sons/latido_filhote.mp3'],
    };
    this._latidosProm = Promise.all(Object.entries(arq).map(async ([k, urls]) => {
      const bufs = [];
      for (const u of urls) {
        try {
          const r = await fetch(u);
          if (!r.ok) continue;
          const ab = await r.arrayBuffer();
          bufs.push(await this.ctx.decodeAudioData(ab));
        } catch (_) {}
      }
      if (bufs.length) this._latidos[k] = bufs;
    }));
  }
  tocarLatido(freqOuPorte = 400, vol = 1) {
    if (!this.ctx || this.mudo) return;
    this._carregarLatidos();
    let porte = 'medio';
    if (typeof freqOuPorte === 'string') porte = freqOuPorte;
    else if (freqOuPorte < 310) porte = 'grande';
    else if (freqOuPorte < 480) porte = 'medio';
    else if (freqOuPorte < 660) porte = 'pequeno';
    else porte = 'filhote';

    const lista = this._latidos?.[porte];
    if (lista && lista.length) {
      const buf = lista[Math.floor(Math.random() * lista.length)];
      const src = this.ctx.createBufferSource();
      src.buffer = buf;
      src.playbackRate.value = 0.95 + Math.random() * 0.10;
      const g = this.ctx.createGain();
      g.gain.value = Math.max(0.05, Math.min(1.2, vol)) * 0.65;
      src.connect(g); g.connect(this.ctx.destination);
      src.start();
      return;
    }

    // Fallback sintético caso o MP3 ainda esteja decodificando no 1º milissegundo
    const freq = typeof freqOuPorte === 'number' ? freqOuPorte : ({ grande: 255, medio: 390, pequeno: 540, filhote: 760 }[porte] || 400);
    const now = this.ctx.currentTime;
    const o1 = this.ctx.createOscillator(), o2 = this.ctx.createOscillator();
    const filt = this.ctx.createBiquadFilter(), g = this.ctx.createGain();
    o1.type = 'sawtooth'; o2.type = 'triangle';
    o1.frequency.setValueAtTime(freq * 1.18, now);
    o1.frequency.exponentialRampToValueAtTime(freq * 0.62, now + 0.16);
    o2.frequency.setValueAtTime(freq * 0.58, now);
    o2.frequency.exponentialRampToValueAtTime(freq * 0.34, now + 0.16);
    filt.type = 'bandpass'; filt.frequency.setValueAtTime(freq * 1.9, now); filt.Q.value = 1.8;
    const amp = Math.max(0.02, Math.min(1, vol)) * 0.18;
    g.gain.setValueAtTime(0.001, now);
    g.gain.linearRampToValueAtTime(amp, now + 0.022);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.17);
    o1.connect(filt); o2.connect(filt); filt.connect(g); g.connect(this.ctx.destination);
    o1.start(now); o2.start(now); o1.stop(now + 0.19); o2.stop(now + 0.19);
  }
  tocarXixi(dur = 1.65) {
    if (!this.ctx || this.mudo) return;
    const now = this.ctx.currentTime;
    const len = Math.floor(this.ctx.sampleRate * dur);
    const buf = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) {
      const u = i / len;
      const env = Math.min(1, u / 0.12) * Math.min(1, (1 - u) / 0.18);
      d[i] = (Math.random() * 2 - 1) * env * (0.85 + 0.15 * Math.sin(u * 48));
    }
    const src = this.ctx.createBufferSource(); src.buffer = buf;
    const bp = this.ctx.createBiquadFilter(); bp.type = 'bandpass';
    bp.frequency.setValueAtTime(2400, now);
    bp.frequency.linearRampToValueAtTime(1750, now + dur);
    bp.Q.value = 1.5;
    const g = this.ctx.createGain(); g.gain.setValueAtTime(0.11, now);
    src.connect(bp); bp.connect(g); g.connect(this.ctx.destination);
    src.start(now);
  }
  tocarChimeFamilia() {
    if (!this.ctx || this.mudo) return;
    const notas = [523.25, 659.25, 783.99, 1046.5];
    notas.forEach((f, i) => setTimeout(() => this.tocarBeep(f, 0.18, 0.07), i * 95));
  }
  tocarBoomSonico() {
    if (!this.ctx || this.mudo) return;
    const now = this.ctx.currentTime;
    // Sub-grave de impacto + onda de pressão
    const o = this.ctx.createOscillator(), g = this.ctx.createGain();
    o.type = 'sawtooth';
    o.frequency.setValueAtTime(165, now);
    o.frequency.exponentialRampToValueAtTime(28, now + 0.55);
    const lp = this.ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 380;
    g.gain.setValueAtTime(0.001, now);
    g.gain.linearRampToValueAtTime(0.28, now + 0.02);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.62);
    o.connect(lp); lp.connect(g); g.connect(this.ctx.destination);
    o.start(now); o.stop(now + 0.65);
    // Estouro de ar
    const len = Math.floor(this.ctx.sampleRate * 0.45);
    const buf = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 2.2);
    const src = this.ctx.createBufferSource(); src.buffer = buf;
    const g2 = this.ctx.createGain(); g2.gain.setValueAtTime(0.24, now);
    src.connect(g2); g2.connect(this.ctx.destination);
    src.start(now);
  }
  tocarFarejo() {
    if (!this.ctx || this.mudo) return;
    const now = this.ctx.currentTime;
    for (const off of [0, 0.13]) {
      const len = Math.floor(this.ctx.sampleRate * 0.08);
      const buf = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
      const d = buf.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.sin((i / len) * Math.PI);
      const src = this.ctx.createBufferSource(); src.buffer = buf;
      const filt = this.ctx.createBiquadFilter(); filt.type = 'bandpass'; filt.frequency.value = 1650; filt.Q.value = 2.4;
      const g = this.ctx.createGain(); g.gain.setValueAtTime(0.09, now + off);
      src.connect(filt); filt.connect(g); g.connect(this.ctx.destination);
      src.start(now + off);
    }
  }
}

const CLIPES_JOGADOR = [
  'ParadoPro', 'AndarPro', 'Trotar', 'CorrerSprint',
  'AgacharParado', 'AgacharAndar', 'PularAr', 'PuloNinja', 'AcrobaciaRolar',
  'SocoJab', 'SocoDireto', 'SocoGancho',
];
const COMBO_SOCOS = ['SocoJab', 'SocoDireto', 'SocoGancho'];

const QUALIDADES = {
  leve: {
    id: 'leve', rotulo: 'Leve',
    pixelRatio: 0.75, anisotropy: 1,
    pbr: false, mostrarDecor: false, fillLight: false,
    viaturaCompleta: false, personagemCompleto: true,
    sombras: false, sombraRes: 0, sombraRaio: 32,
    sombraPrincipal: false, sombraDetalhe: false,
    viewDist: 85, camFar: 140, fogNear: 42, fogFar: 120,
    npcsMax: 2, npcDist: 38, multidao: 14, multidaoRaio: 28, multidaoTipos: 4, trafegoMax: 6,
    rainN: 160, minimapInterval: 0.2,
  },
  medio: {
    id: 'medio', rotulo: 'Médio',
    pixelRatio: 1.0, anisotropy: 4,
    pbr: true, mostrarDecor: true, fillLight: true,
    viaturaCompleta: true, personagemCompleto: true,
    sombras: true, sombraRes: 1024, sombraRaio: 32,
    sombraPrincipal: true, sombraDetalhe: false,
    viewDist: 96, camFar: 155, fogNear: 52, fogFar: 130,
    npcsMax: 3, npcDist: 50, multidao: 28, multidaoRaio: 34, multidaoTipos: 6, trafegoMax: 10,
    rainN: 360, minimapInterval: 0.1,
  },
  alto: {
    id: 'alto', rotulo: 'Alto',
    pixelRatio: 1.35, anisotropy: 8,
    pbr: true, mostrarDecor: true, fillLight: true,
    viaturaCompleta: true, personagemCompleto: true,
    sombras: true, sombraRes: 2048, sombraRaio: 42,
    sombraPrincipal: true, sombraDetalhe: true,
    viewDist: 225, camFar: 310, fogNear: 135, fogFar: 295,
    npcsMax: 5, npcDist: 70, multidao: 50, multidaoRaio: 42, multidaoTipos: 8, trafegoMax: 14,
    rainN: 700, minimapInterval: 0.06,
  },
};
QUALIDADES.ultra = { ...QUALIDADES.alto, id: 'ultra', rotulo: 'Ultra', pixelRatio: 2, viewDist: 260, camFar: 360, fogNear: 150, fogFar: 340, rainN: 900 };   // o Alto com mais nitidez, espelho melhor e sombra de contato
const ORDEM_QUAL = ['leve', 'medio', 'alto', 'ultra'], ALTO = q => q.id === 'alto' || q.id === 'ultra';

// Sombra de contato radial leve (evita que personagem/objetos pareçam flutuando mesmo com shadowMap desligado!)
let _texSombraBlob = null;
function obterTexSombraBlob() {
  if (_texSombraBlob) return _texSombraBlob;
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 4, 32, 32, 30);
  gr.addColorStop(0, 'rgba(0,0,0,0.48)');
  gr.addColorStop(0.55, 'rgba(0,0,0,0.22)');
  gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  _texSombraBlob = new THREE.CanvasTexture(c);
  return _texSombraBlob;
}

// Céu leve com gradiente atmosférico, dispersão solar, nuvens volumétricas e serra distante (1 draw call, < 0,1 ms!)
function criarPanoramaCeu() {
  const W = 2048, H = 512, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  let sem = 7; const rnd = () => ((sem = (sem * 16807) % 2147483647) / 2147483647);
  const yEl = el => H - (el + 0.05) / 0.65 * H;                                      // elevação → linha do canvas
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  // serras: perfis por deslocamento do ponto médio (contínuos na emenda do azimute)
  const serra = (canal, base, amp, rug, sementeExtra) => {
    const N = 256, h = new Float32Array(N + 1); h[0] = h[N] = 0.5; let passo = N, k = amp;
    while (passo > 1) { for (let i = passo / 2; i < N; i += passo) h[i] = (h[i - passo / 2] + h[i + passo / 2]) / 2 + (rnd() - 0.5) * k; passo /= 2; k *= rug; }
    g.globalCompositeOperation = 'lighter'; g.fillStyle = canal; g.beginPath(); g.moveTo(0, H);
    for (let i = 0; i <= N; i++) g.lineTo(i / N * W, yEl(base + Math.max(0, h[i]) * sementeExtra));
    g.lineTo(W, H); g.closePath(); g.fill();
  };
  serra('rgb(0,255,0)', -0.004, 0.9, 0.55, 0.075);                                   // serra distante (alta e azulada)
  serra('rgb(0,0,255)', -0.010, 0.8, 0.6, 0.034);                                    // morros mais perto
  // nuvens: cúmulos (grupos de bolhas macias) concentrados perto do horizonte, poucas no alto
  g.globalCompositeOperation = 'lighter';
  for (let n = 0; n < 70; n++) {
    const cx = rnd() * W, el = 0.03 + Math.pow(rnd(), 1.8) * 0.42, cy = yEl(el), larg = (60 + rnd() * 170) * (1 - el * 0.8), alt = larg * (0.28 + rnd() * 0.18);
    for (let b = 0; b < 14; b++) {
      const bx = cx + (rnd() - 0.5) * larg, by = cy - rnd() * alt + alt * 0.2, r = alt * (0.35 + rnd() * 0.5);
      for (const dx of [0, -W, W]) { const gr = g.createRadialGradient(bx + dx, by, 0, bx + dx, by, r); gr.addColorStop(0, 'rgba(70,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.beginPath(); g.arc(bx + dx, by, r, 0, Math.PI * 2); g.fill(); }
    }
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
  return t;
}

function criarCeuLeve() {
  const panorama = criarPanoramaCeu();
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    uniforms: {
      uTopo: { value: new THREE.Color(0x1b5ec2) },
      uHor:  { value: new THREE.Color(0xc5dff4) },
      uChao: { value: new THREE.Color(0x4b6855) },
      uSolDir: { value: new THREE.Vector3(-0.55, 0.56, 0.45).normalize() },
      uSolCor: { value: new THREE.Color(0xfff1cc) },
      uSolForca: { value: 1.0 },
      tPan: { value: panorama },
      uNuvem: { value: new THREE.Color(0xfffdf8) }, uNuvemSombra: { value: new THREE.Color(0x9cb3cc) }, uNuvemK: { value: 0.92 },
      uSerra: { value: new THREE.Color(0x7c9ec2) }, uMorro: { value: new THREE.Color(0x5d7e6b) },
    },
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `
      varying vec3 vD;
      uniform vec3 uTopo, uHor, uChao, uSolDir, uSolCor, uNuvem, uNuvemSombra, uSerra, uMorro;
      uniform float uSolForca, uNuvemK;
      uniform sampler2D tPan;
      void main() {
        vec3 d = normalize(vD);
        float h = d.y;
        vec3 c = h >= 0.0
          ? mix(uHor, uTopo, pow(clamp(h, 0.0, 1.0), 0.54))
          : mix(uHor, uChao, clamp(-h * 4.0, 0.0, 1.0));
        // Brilho atmosférico suave no horizonte (scattering quente perto do sol)
        if (h > -0.02 && uSolForca > 0.01) {
          float s = max(dot(d, uSolDir), 0.0);
          float hGlow = exp(-max(h, 0.0) * 5.2) * pow(s, 3.0) * 0.24;
          c += uSolCor * (hGlow + pow(s, 22.0) * 0.28 + pow(s, 420.0) * 2.1) * uSolForca;
        }
        float v = (h + 0.05) / 0.65;
        if (v > 0.0 && v < 1.0) {
          vec4 p = texture2D(tPan, vec2(atan(d.z, d.x) / 6.2831853 + 0.5, v));
          c = mix(c, mix(uHor, uSerra, 0.72), p.g);
          c = mix(c, mix(uHor, uMorro, 0.58), p.b);
          float n = smoothstep(0.05, 0.75, p.r) * uNuvemK;
          float rimSol = pow(max(dot(d, uSolDir), 0.0), 4.0) * 0.16 * uSolForca;
          vec3 corNuvem = mix(uNuvemSombra, uNuvem + uSolCor * rimSol, smoothstep(0.18, 0.88, p.r));
          c = mix(c, corNuvem, n);
        }
        gl_FragColor = vec4(c, 1.0);
      }
    `,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = -10;
  return {
    mesh,
    definir({ noite, chuva }) {
      if (noite) {
        mat.uniforms.uTopo.value.setHex(0x050a1a);
        mat.uniforms.uHor.value.setHex(0x16264a);
        mat.uniforms.uChao.value.setHex(0x070c18);
        mat.uniforms.uSolDir.value.set(0.45, 0.52, -0.55).normalize();
        mat.uniforms.uSolCor.value.setHex(0xcbdcff);
        mat.uniforms.uSolForca.value = 0.58;
        mat.uniforms.uNuvem.value.setHex(0x2d3c63); mat.uniforms.uNuvemSombra.value.setHex(0x131b32); mat.uniforms.uNuvemK.value = 0.55;
        mat.uniforms.uSerra.value.setHex(0x0f1830); mat.uniforms.uMorro.value.setHex(0x0a1020);
      } else if (chuva) {
        mat.uniforms.uTopo.value.setHex(0x4a5e72);
        mat.uniforms.uHor.value.setHex(0x8da1b4);
        mat.uniforms.uChao.value.setHex(0x475764);
        mat.uniforms.uSolForca.value = 0.08;
        mat.uniforms.uNuvem.value.setHex(0x98a6b5); mat.uniforms.uNuvemSombra.value.setHex(0x5a6876); mat.uniforms.uNuvemK.value = 1.0;
        mat.uniforms.uSerra.value.setHex(0x788b9c); mat.uniforms.uMorro.value.setHex(0x5c6d72);
      } else {
        mat.uniforms.uTopo.value.setHex(0x1b5ec2);
        mat.uniforms.uHor.value.setHex(0xc5dff4);
        mat.uniforms.uChao.value.setHex(0x4b6855);
        mat.uniforms.uSolDir.value.set(-0.55, 0.56, 0.45).normalize();
        mat.uniforms.uSolCor.value.setHex(0xfff1cc);
        mat.uniforms.uSolForca.value = 1.0;
        mat.uniforms.uNuvem.value.setHex(0xfffdf8); mat.uniforms.uNuvemSombra.value.setHex(0x9cb3cc); mat.uniforms.uNuvemK.value = 0.92;
        mat.uniforms.uSerra.value.setHex(0x7c9ec2); mat.uniforms.uMorro.value.setHex(0x5d7e6b);
      }
    },
    /** luz dourada do começo e do fim do dia (0..1) por cima do céu de dia */
    dourar(k) {
      const u = mat.uniforms, c = new THREE.Color(), M = (n, a, b) => u[n].value.setHex(a).lerp(c.setHex(b), k);
      M('uTopo', 0x1b5ec2, 0x3a62b8); M('uHor', 0xc5dff4, 0xf7cba4); M('uSolCor', 0xfff1cc, 0xffb066); M('uNuvem', 0xfffdf8, 0xffd6b0); M('uNuvemSombra', 0x9cb3cc, 0xb98a9c); M('uSerra', 0x7c9ec2, 0x9a7d9c); M('uMorro', 0x5d7e6b, 0x6d6a62);
      u.uSolForca.value = 1 + 0.45 * k; u.uSolDir.value.set(-0.55, 0.56 - 0.4 * k, 0.45).normalize();
    },
  };
}

// Pool leve de fumaça de pneu para drift (16 partículas recicladas, zero alocação por frame)
function criarFumacaDrift(scene) {
  const N = 16;
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 2, 32, 32, 30);
  gr.addColorStop(0, 'rgba(235,240,248,0.65)');
  gr.addColorStop(0.5, 'rgba(210,220,232,0.30)');
  gr.addColorStop(1, 'rgba(200,210,225,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(c);

  const pool = [];
  for (let i = 0; i < N; i++) {
    const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, opacity: 0, depthWrite: false });
    const sp = new THREE.Sprite(mat);
    sp.visible = false;
    scene.add(sp);
    pool.push({ sp, mat, vida: 0, maxVida: 0.6, vx: 0, vy: 0, vz: 0 });
  }
  let idx = 0, cooldown = 0;
  return {
    emitir(x, z, ry, dt) {
      cooldown -= dt;
      if (cooldown > 0) return;
      cooldown = 0.045;
      for (const lado of [-0.72, 0.72]) {
        const p = pool[idx++ % N];
        const rx = x - Math.sin(ry) * 1.45 + Math.cos(ry) * lado;
        const rz = z - Math.cos(ry) * 1.45 - Math.sin(ry) * lado;
        p.sp.position.set(rx, 0.28, rz);
        p.sp.scale.setScalar(0.65);
        p.sp.visible = true;
        p.vida = 0.52;
        p.maxVida = 0.52;
        p.vx = (Math.random() - 0.5) * 0.8;
        p.vy = 0.9 + Math.random() * 0.5;
        p.vz = (Math.random() - 0.5) * 0.8;
      }
    },
    atualizar(dt) {
      for (let i = 0; i < N; i++) {
        const p = pool[i];
        if (p.vida <= 0) continue;
        p.vida -= dt;
        if (p.vida <= 0) { p.sp.visible = false; continue; }
        const u = 1 - p.vida / p.maxVida;
        p.sp.position.x += p.vx * dt;
        p.sp.position.y += p.vy * dt;
        p.sp.position.z += p.vz * dt;
        p.sp.scale.setScalar(0.65 + u * 1.85);
        p.mat.opacity = (1 - u) * 0.55;
      }
    },
  };
}

// Pool ultra-leve de faíscas/rastro azul-safira para super-corrida e pulo ninja do Ciber-Herói (14 sprites reciclados, zero GC!)
function criarRastroCiber(scene) {
  const N = 32;
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 2, 32, 32, 30);
  gr.addColorStop(0, 'rgba(220,250,255,0.98)');
  gr.addColorStop(0.35, 'rgba(56,189,248,0.78)');
  gr.addColorStop(1, 'rgba(12,72,220,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(c);

  const pool = [];
  for (let i = 0; i < N; i++) {
    const mat = new THREE.SpriteMaterial({ map: tex, color: 0x38bdf8, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });
    const sp = new THREE.Sprite(mat);
    sp.visible = false;
    scene.add(sp);
    pool.push({ sp, mat, vida: 0, maxVida: 0.30, tamBase: 0.45, vx: 0, vy: 0, vz: 0 });
  }
  let idx = 0, cooldown = 0;
  return {
    emitir(x, y, z, ry, dt, forte = false, velKmh = 0) {
      const kVel = Math.min(1, velKmh / 2000);
      cooldown -= dt;
      if (cooldown > 0) return;
      cooldown = forte || kVel > 0.2 ? Math.max(0.008, 0.022 - kVel * 0.014) : 0.036;
      const qtd = kVel > 0.5 ? 2 : 1;
      for (let q = 0; q < qtd; q++) {
        const p = pool[idx++ % N];
        const offL = (Math.random() - 0.5) * (0.44 + kVel * 0.48);
        p.sp.position.set(
          x - Math.sin(ry) * (0.25 + q * 0.45) + Math.cos(ry) * offL,
          y + 0.32 + Math.random() * 1.05,
          z - Math.cos(ry) * (0.25 + q * 0.45) - Math.sin(ry) * offL
        );
        p.tamBase = (forte ? 0.54 : 0.40) + kVel * 0.65;
        p.sp.scale.setScalar(p.tamBase);
        // Acima de Mach 1 mistura flashes vermelho-relâmpago + branco-ciano!
        const cor = velKmh >= 1235
          ? (Math.random() < 0.38 ? 0xf43f5e : (Math.random() < 0.5 ? 0xe0f2fe : 0x38bdf8))
          : (velKmh >= 450 && Math.random() < 0.25 ? 0xfb7185 : 0x38bdf8);
        p.mat.color.setHex(cor);
        p.sp.visible = true;
        p.vida = p.maxVida = 0.24 + kVel * 0.16;
        const emp = 1.6 + kVel * 9.0;
        p.vx = -Math.sin(ry) * emp + (Math.random() - 0.5) * 0.9;
        p.vy = 0.35 + Math.random() * 0.7;
        p.vz = -Math.cos(ry) * emp + (Math.random() - 0.5) * 0.9;
      }
    },
    boomSonico(x, y, z) {
      for (let i = 0; i < 14; i++) {
        const a = (i / 14) * Math.PI * 2;
        const p = pool[idx++ % N];
        p.sp.position.set(x + Math.cos(a) * 0.5, y + 0.95, z + Math.sin(a) * 0.5);
        p.tamBase = 1.15;
        p.sp.scale.setScalar(p.tamBase);
        p.mat.color.setHex(i % 2 ? 0xe0f2fe : 0xf43f5e);
        p.sp.visible = true;
        p.vida = p.maxVida = 0.42;
        p.vx = Math.cos(a) * 14;
        p.vy = (Math.random() - 0.3) * 3.5;
        p.vz = Math.sin(a) * 14;
      }
    },
    atualizar(dt) {
      for (let i = 0; i < N; i++) {
        const p = pool[i];
        if (p.vida <= 0) continue;
        p.vida -= dt;
        if (p.vida <= 0) { p.sp.visible = false; continue; }
        const u = 1 - p.vida / p.maxVida;
        p.sp.position.x += p.vx * dt;
        p.sp.position.y += p.vy * dt;
        p.sp.position.z += p.vz * dt;
        p.sp.scale.setScalar((1 - u * 0.45) * p.tamBase);
        p.mat.opacity = (1 - u) * 0.88;
      }
    },
  };
}

// Personagem policial estilizado e arredondado (~520 triângulos, zero skinning de GPU, com sombra no chão!)
function criarPersonagemLeve() {
  const g = new THREE.Group();
  g.name = 'PolicialLeve';

  const mCamisa = new THREE.MeshLambertMaterial({ color: 0x1f3d73 });
  const mColete = new THREE.MeshLambertMaterial({ color: 0x132038 });
  const mCalca  = new THREE.MeshLambertMaterial({ color: 0x101a2e });
  const mPele   = new THREE.MeshLambertMaterial({ color: 0xe8bc9e });
  const mCabelo = new THREE.MeshLambertMaterial({ color: 0x261d18 });
  const mPreto  = new THREE.MeshLambertMaterial({ color: 0x14171e });
  const mOuro   = new THREE.MeshPhongMaterial({ color: 0xfacc15, shininess: 90, specular: 0xfff0a0 });
  const mOculos = new THREE.MeshPhongMaterial({ color: 0x0b0f18, shininess: 120, specular: 0x6688aa });

  // Sombra de contato macia nos pés (nunca parece flutuando!)
  const sombra = new THREE.Mesh(
    new THREE.PlaneGeometry(1.15, 1.15),
    new THREE.MeshBasicMaterial({ map: obterTexSombraBlob(), transparent: true, depthWrite: false })
  );
  sombra.rotation.x = -Math.PI / 2;
  sombra.position.y = 0.025;
  g.add(sombra);

  const corpo = new THREE.Group();
  g.add(corpo);

  // Tronco com ombros arredondados + colete tático + gravata + cinto + distintivo
  const tronco = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.17, 0.56, 10), mCamisa);
  tronco.scale.set(1.18, 1, 0.72);
  tronco.position.y = 1.08;
  corpo.add(tronco);

  const colete = new THREE.Mesh(new THREE.CylinderGeometry(0.225, 0.19, 0.42, 10), mColete);
  colete.scale.set(1.16, 1, 0.78);
  colete.position.y = 1.07;
  corpo.add(colete);

  const cinto = new THREE.Mesh(new THREE.CylinderGeometry(0.195, 0.195, 0.075, 10), mPreto);
  cinto.scale.set(1.15, 1, 0.78);
  cinto.position.y = 0.81;
  corpo.add(cinto);

  const fivela = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.06, 0.03), mOuro);
  fivela.position.set(0, 0.81, 0.155);
  corpo.add(fivela);

  const distintivo = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.038, 0.015, 6), mOuro);
  distintivo.rotation.x = Math.PI / 2;
  distintivo.position.set(0.11, 1.19, 0.165);
  corpo.add(distintivo);

  const pescoco = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.075, 0.11, 8), mPele);
  pescoco.position.y = 1.40;
  corpo.add(pescoco);

  // Cabeça arredondada, cabelo, óculos escuros e quepe policial detalhado
  const cabeca = new THREE.Mesh(new THREE.SphereGeometry(0.145, 12, 10), mPele);
  cabeca.scale.set(0.95, 1.08, 0.98);
  cabeca.position.y = 1.56;
  corpo.add(cabeca);

  const cabelo = new THREE.Mesh(new THREE.SphereGeometry(0.148, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.55), mCabelo);
  cabelo.position.set(0, 1.57, -0.015);
  corpo.add(cabelo);

  const oculos = new THREE.Mesh(new THREE.BoxGeometry(0.21, 0.055, 0.04), mOculos);
  oculos.position.set(0, 1.57, 0.13);
  corpo.add(oculos);

  const quepeBase = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.148, 0.09, 12), mCamisa);
  quepeBase.position.set(0, 1.70, -0.005);
  corpo.add(quepeBase);
  const quepeFaixa = new THREE.Mesh(new THREE.CylinderGeometry(0.153, 0.152, 0.035, 12), mPreto);
  quepeFaixa.position.set(0, 1.66, -0.005);
  corpo.add(quepeFaixa);
  const quepeAba = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.018, 10, 1, false, -Math.PI * 0.42, Math.PI * 0.84), mPreto);
  quepeAba.position.set(0, 1.645, 0.065);
  quepeAba.rotation.x = 0.14;
  corpo.add(quepeAba);
  const quepeEmblema = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.015, 6), mOuro);
  quepeEmblema.rotation.x = Math.PI / 2;
  quepeEmblema.position.set(0, 1.70, 0.155);
  corpo.add(quepeEmblema);

  // Pernas articuladas com botas
  function fazerPerna(sx) {
    const pivo = new THREE.Group();
    pivo.position.set(sx * 0.115, 0.78, 0);
    const coxa = new THREE.Mesh(new THREE.CylinderGeometry(0.082, 0.068, 0.66, 8), mCalca);
    coxa.position.y = -0.33;
    const bota = new THREE.Mesh(new THREE.BoxGeometry(0.125, 0.13, 0.22), mPreto);
    bota.position.set(0, -0.71, 0.035);
    pivo.add(coxa, bota);
    return pivo;
  }
  const pernaE = fazerPerna(-1);
  const pernaD = fazerPerna(1);
  corpo.add(pernaE, pernaD);

  // Braços articulados com ombro arredondado + manga + mão
  function fazerBraco(sx) {
    const pivo = new THREE.Group();
    pivo.position.set(sx * 0.285, 1.31, 0);
    const ombro = new THREE.Mesh(new THREE.SphereGeometry(0.072, 8, 6), mCamisa);
    const manga = new THREE.Mesh(new THREE.CylinderGeometry(0.062, 0.052, 0.46, 8), mCamisa);
    manga.position.y = -0.24;
    const mao = new THREE.Mesh(new THREE.SphereGeometry(0.052, 8, 6), mPele);
    mao.position.y = -0.50;
    pivo.add(ombro, manga, mao);
    return pivo;
  }
  const bracoE = fazerBraco(-1);
  const bracoD = fazerBraco(1);
  corpo.add(bracoE, bracoD);

  let acao = 'Parado';
  let fase = 0;
  return {
    obj: g,
    tocar(nome) { acao = nome; },
    atualizar(dt) {
      if (acao === 'Correr' || acao === 'Andar') {
        const vel = acao === 'Correr' ? 12.5 : 7.8;
        const amp = acao === 'Correr' ? 0.78 : 0.46;
        fase += dt * vel;
        const s = Math.sin(fase) * amp;
        pernaE.rotation.x = s;
        pernaD.rotation.x = -s;
        bracoE.rotation.x = -s * 0.85;
        bracoD.rotation.x = s * 0.85;
        corpo.position.y = Math.abs(Math.cos(fase)) * (acao === 'Correr' ? 0.065 : 0.03);
        corpo.rotation.x = acao === 'Correr' ? 0.12 : 0.04;
      } else if (acao === 'Pular') {
        pernaE.rotation.x = 0.35;
        pernaD.rotation.x = -0.35;
        bracoE.rotation.x = -0.85;
        bracoD.rotation.x = -0.85;
        corpo.position.y = 0;
        corpo.rotation.x = 0;
      } else {
        pernaE.rotation.x *= 0.8;
        pernaD.rotation.x *= 0.8;
        bracoE.rotation.x *= 0.8;
        bracoD.rotation.x *= 0.8;
        corpo.position.y = 0;
        corpo.rotation.x *= 0.8;
      }
    },
  };
}

// Converte materiais PBR de um GLB Kenney para Lambert leve (mantendo a textura)
function converterParaLambert(root) {
  root.traverse(m => {
    if (!m.isMesh || !m.material || Array.isArray(m.material)) return;
    const mat = m.material;
    if (mat.isMeshStandardMaterial) {
      m.userData.matPbr = mat;
      m.userData.matLeve = new THREE.MeshLambertMaterial({
        color: mat.color ? mat.color.clone() : 0xffffff,
        map: mat.map || null,
        transparent: mat.transparent,
        opacity: mat.opacity,
      });
    }
  });
}

// Viatura Ford Crown Victoria P71 otimizada para tempo real:
// Mantém a carroceria, pintura "POLICE · HRYZ CITY 117", pushbar, giroflex e rodas que giram/esterçam,
// mas corta ~85.000 triângulos e ~80 draw calls (troca as 4 rodas de 18k tris por rodas leves, oculta interior invisível e troca clearcoat por Phong brilhoso).
// Sombra só nas peças grandes: parafusos, lâmpadas, emblemas e grades pequenas não mudam a sombra, mas cada uma custava uma
// chamada de desenho a mais no passe de sombra. Raio da peça (no mundo) abaixo de 0,3 m não projeta sombra.
function projetaSombra(m) {
  if (m.userData.sombraOk === undefined) {
    if (m.name === 'sombraChao' || m.parent?.name === 'sombraChao') return (m.userData.sombraOk = false);
    const g = m.geometry; if (!g.boundingSphere) g.computeBoundingSphere();
    const e = new THREE.Vector3(); m.updateWorldMatrix(true, false); m.matrixWorld.decompose(new THREE.Vector3(), new THREE.Quaternion(), e);
    m.userData.sombraOk = (g.boundingSphere?.radius || 0) * Math.max(e.x, e.y, e.z) >= 0.3;
  }
  return m.userData.sombraOk;
}

function criarViaturaP71Otimizada(modoCompleto = false) {
  const p71 = criarViatura({
    livery: 'preto-branco',
    numero: '117',
    cidade: 'HRYZ CITY',
    placa: 'HRYZ 911',
    pushbar: true,
    sujeira: 0.25,
  });

  // 1. Remove o interior completamente (30 malhas / ~14k triângulos invisíveis atrás do vidro fumê)
  const interior = p71.grupo.getObjectByName('interior');
  if (interior?.parent) interior.parent.remove(interior);

  // 2. Funde as 4 rodas em 1 geometria por roda com vertexColors (12 -> 4 draw calls)
  const colorirGeo = (srcGeo, hexOrColor, matrix = null) => {
    const g = srcGeo.index ? srcGeo.toNonIndexed() : srcGeo.clone();
    if (matrix) g.applyMatrix4(matrix);
    for (const k of Object.keys(g.attributes)) {
      if (k !== 'position' && k !== 'normal') g.deleteAttribute(k);
    }
    if (!g.attributes.normal) g.computeVertexNormals();
    g.morphAttributes = {};
    const cnt = g.attributes.position.count;
    const c = hexOrColor?.isColor ? hexOrColor : new THREE.Color(hexOrColor ?? 0xffffff);
    const arr = new Float32Array(cnt * 3);
    for (let i = 0; i < cnt; i++) {
      arr[i * 3] = c.r;
      arr[i * 3 + 1] = c.g;
      arr[i * 3 + 2] = c.b;
    }
    g.setAttribute('color', new THREE.BufferAttribute(arr, 3));
    return g;
  };
  const geoPneu = new THREE.CylinderGeometry(0.355, 0.355, 0.235, 16);
  geoPneu.rotateZ(Math.PI / 2);
  const geoAro = new THREE.CylinderGeometry(0.215, 0.215, 0.245, 14);
  geoAro.rotateZ(Math.PI / 2);
  const geoCalota = new THREE.CylinderGeometry(0.085, 0.095, 0.258, 12);
  geoCalota.rotateZ(Math.PI / 2);
  const gpCol = colorirGeo(geoPneu, 0x16181c);
  const gaCol = colorirGeo(geoAro, 0x14171c);
  const gcCol = colorirGeo(geoCalota, 0xd5dce4);
  geoPneu.dispose(); geoAro.dispose(); geoCalota.dispose();
  const geoRodaUnica = mergeGeometries([gpCol, gaCol, gcCol], false);
  gpCol.dispose(); gaCol.dispose(); gcCol.dispose();
  const matRoda = new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 65, specular: 0x55606e, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });

  for (const r of p71.rodas) {
    while (r.pivo.children.length) r.pivo.remove(r.pivo.children[0]);
    const giroNovo = new THREE.Group();
    giroNovo.add(new THREE.Mesh(geoRodaUnica, matRoda));
    r.pivo.add(giroNovo);
    r.giro = giroNovo;
    r.pivo.traverse(o => { o.userData.dinamico = true; });
  }
  if (p71.barra?.grupo) {
    p71.barra.grupo.traverse(o => {
      if (o.isSprite) { o.userData.dinamico = true; return; }
      if (o.isMesh && o.material && (o.material.transparent || o.material.isMeshBasicMaterial || (o.material.emissive && o.material.emissive.getHex() !== 0))) {
        o.userData.dinamico = true;
      }
    });
  }

  // 3. Remove todas as luzes dinâmicas da P71, achata malhas opacas estáticas e funde não-texturizadas em Fosco/Metal.
  const matPintura = p71.pintura?.material;
  const luzesRemover = [];
  p71.grupo.traverse(m => { if (m.isLight) luzesRemover.push(m); });
  luzesRemover.forEach(l => l.parent?.remove(l));

  p71.grupo.updateMatrixWorld(true);
  const p71Static = new THREE.Group();
  p71Static.name = 'p71Static';
  p71.grupo.add(p71Static);
  p71Static.updateMatrixWorld(true);
  const estaticos = [];
  p71.grupo.traverse(m => {
    if (!m.isMesh || m.isInstancedMesh || m.isSkinnedMesh || m.children.length !== 0) return;
    if (m.userData.dinamico || m.name === 'sombraChao') return;
    const mat = m.material;
    if (!mat || Array.isArray(mat) || mat === matPintura) return;
    if (mat.transparent || mat.isMeshBasicMaterial) return;
    if (mat.emissive && mat.emissive.getHex() !== 0) return;
    estaticos.push(m);
  });
  for (const m of estaticos) p71Static.attach(m);

  const geosFosco = [];
  const geosMetal = [];
  for (const m of [...p71Static.children]) {
    if (!m.isMesh || !m.visible || !m.material || Array.isArray(m.material)) continue;
    const mat = m.material;
    if (mat.map) continue;
    m.updateMatrix();
    if (m.matrix.determinant() <= 0) continue;
    const gCol = colorirGeo(m.geometry, mat.color || 0xffffff, m.matrix);
    p71Static.remove(m);
    if ((mat.metalness ?? 0) > 0.45) geosMetal.push(gCol);
    else geosFosco.push(gCol);
  }
  if (geosFosco.length) {
    const gF = mergeGeometries(geosFosco, false);
    geosFosco.forEach(g => g.dispose());
    if (gF) {
      const meshF = new THREE.Mesh(gF, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.65, metalness: 0.08 }));
      meshF.name = 'p71Fosco';
      meshF.receiveShadow = true;
      p71Static.add(meshF);
    }
  }
  if (geosMetal.length) {
    const gM = mergeGeometries(geosMetal, false);
    geosMetal.forEach(g => g.dispose());
    if (gM) {
      const meshM = new THREE.Mesh(gM, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.22, metalness: 0.85 }));
      meshM.name = 'p71Metal';
      meshM.receiveShadow = true;
      p71Static.add(meshM);
    }
  }
  mesclarEstaticos(p71Static);

  p71.grupo.traverse(m => {
    if (!m.isMesh || !m.material || Array.isArray(m.material)) return;
    const mat = m.material;
    if (mat === matPintura) return;
    if (mat.isMeshStandardMaterial || mat.isMeshPhysicalMaterial) {
      m.userData.matPbr = mat;
      m.userData.matLeve = new THREE.MeshPhongMaterial({
        color: mat.color ? mat.color.clone() : 0xffffff,
        vertexColors: !!mat.vertexColors,
        map: mat.map || null,
        emissive: mat.emissive ? mat.emissive.clone() : 0x000000,
        emissiveIntensity: mat.emissiveIntensity ?? 1,
        transparent: mat.transparent,
        opacity: mat.opacity,
        depthWrite: mat.depthWrite,
        side: mat.side,
        shininess: mat.clearcoat ? 95 : Math.round((1 - (mat.roughness ?? 0.5)) * 80),
        specular: new THREE.Color(mat.clearcoat ? 0x6b7c90 : 0x333c48),
      });
    }
  });

  // 4. Farol leve com gradiente suave no chão + ocultação automática de glows com opacidade zerada
  const fc = document.createElement('canvas'); fc.width = 64; fc.height = 128;
  const fg = fc.getContext('2d');
  const gr = fg.createLinearGradient(0, 128, 0, 0);
  gr.addColorStop(0, 'rgba(255,244,205,0.75)');
  gr.addColorStop(0.55, 'rgba(255,240,190,0.28)');
  gr.addColorStop(1, 'rgba(255,240,190,0)');
  fg.fillStyle = gr;
  fg.beginPath(); fg.moveTo(22, 128); fg.lineTo(42, 128); fg.lineTo(64, 0); fg.lineTo(0, 0); fg.closePath(); fg.fill();
  const fTex = new THREE.CanvasTexture(fc);
  fTex.colorSpace = THREE.SRGBColorSpace;
  const fachoMat = new THREE.MeshBasicMaterial({ map: fTex, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });
  const facho = new THREE.Mesh(new THREE.PlaneGeometry(5.8, 15), fachoMat);
  facho.rotation.x = -Math.PI / 2;
  facho.position.set(0, 0.04, 9.5);
  p71.grupo.add(facho);

  const glowsDinamicos = [];
  p71.grupo.traverse(m => {
    if ((m.isMesh || m.isSprite) && m !== facho && m.name !== 'sombraChao' && m.material && !Array.isArray(m.material)) {
      if (m.material.transparent && (m.material.isMeshBasicMaterial || m.material.isSpriteMaterial)) {
        glowsDinamicos.push(m);
      }
    }
  });

  let faroisLigados = false;
  const sincronizarGlows = () => {
    for (let i = 0; i < glowsDinamicos.length; i++) {
      const m = glowsDinamicos[i];
      m.visible = (m.material.opacity ?? 1) > 0.01;
    }
    facho.visible = faroisLigados;
  };
  const faroisOrig = p71.farois.bind(p71);
  const freioOrig = p71.freio?.bind(p71);
  const reOrig = p71.re?.bind(p71);
  const setaOrig = p71.seta?.bind(p71);
  const luzesOrig = p71.luzes.bind(p71);

  p71.definirModo = (pbrAtivo, sombraAtiva) => {
    if (matPintura) {
      matPintura.clearcoat = pbrAtivo ? 1.0 : 0.0;
      matPintura.roughness = pbrAtivo ? 0.30 : 0.42;
    }
    p71.grupo.traverse(m => {
      if (!m.isMesh) return;
      if (m.userData.matPbr && m.userData.matLeve) {
        m.material = pbrAtivo ? m.userData.matPbr : m.userData.matLeve;
      }
      m.castShadow = sombraAtiva && (m.material === matPintura);
    });
    p71.farois(faroisLigados);
    sincronizarGlows();
  };

  p71.farois = on => {
    faroisLigados = !!on;
    faroisOrig(faroisLigados);
    fachoMat.opacity = faroisLigados ? 0.55 : 0;
    sincronizarGlows();
  };
  if (freioOrig) p71.freio = on => { freioOrig(on); sincronizarGlows(); };
  if (reOrig) p71.re = on => { reOrig(on); sincronizarGlows(); };
  if (setaOrig) p71.seta = (lado, on) => { setaOrig(lado, on); sincronizarGlows(); };
  p71.luzes = (t, modo) => { luzesOrig(t, modo); sincronizarGlows(); };

  p71.definirModo(modoCompleto, modoCompleto);
  p71.farois(false);
  p71.freio?.(false);
  p71.re?.(false);
  p71.luzes(0, 'off');
  sincronizarGlows();
  return p71;
}

// ====================================================================================================
// Inicialização principal do jogo
// ====================================================================================================
export async function iniciarJogo() {
  const $ = id => document.getElementById(id);
  const elTelaCarga = $('tela-carga');
  const elBarra = $('barra-carga');
  const elTextoCarga = $('texto-carga');
  const elPrompt = $('prompt-acao');
  let _ultPromptTxt = null;
  function setPrompt(txt) {
    const t = txt || '';
    if (_ultPromptTxt === t) return;
    _ultPromptTxt = t;
    if (t) {
      elPrompt.textContent = document.body.classList.contains('modo-touch') ? t.replace(/^\[E\]\s*/, '') : t;
      elPrompt.classList.remove('oculto');
      document.body.classList.add('prompt-visivel');
    } else {
      elPrompt.classList.add('oculto');
      document.body.classList.remove('prompt-visivel');
    }
  }
  const elVel = $('velocimetro');
  const elVelNum = $('vel-num');
  const elMarcha = $('vel-marcha');
  const elVeiculoNome = $('vel-nome');
  const elModoPe = $('hud-pe');
  const elPersNome = $('pers-nome');
  const elToast = $('toast');
  const elScore = $('hud-score');
  const elMaxVel = $('hud-maxvel');
  const elFps = $('hud-fps');
  const elSpeedLines = $('speed-lines');
  const elHudVelCiber = $('hud-velocista');
  const elVcNum = $('vc-num');
  const elVcBarra = $('vc-barra');
  const elVcTag = $('vc-tag');
  const elAlvoNome = $('hud-alvo');
  const elMinimap = $('minimap');
  const mmCtx = elMinimap.getContext('2d');

  const som = new SomJogo();
  const motorAudioIA = new MotorAudioEspacial();
  const desbloquearSom = () => { som.desbloquear(); motorAudioIA.desbloquear(); };
  addEventListener('pointerdown', desbloquearSom, { passive: true });
  addEventListener('keydown', desbloquearSom, { passive: true });

  let toastTimer = null;
  let pausado = false, limiteQps = 60, economia = false, ultimoQuadro = 0, douradoAgora = 0, supMarte = null, _modoInteriorAtivo = false; const corTmp = new THREE.Color();
  function mostrarToast(msg) {
    elToast.textContent = msg;
    elToast.classList.add('visivel');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => elToast.classList.remove('visivel'), 2600);
  }

  // ---- Renderer, Qualidade e Cena (padrão = Leve para rodar liso em qualquer PC ou celular!)
  const Q = new URLSearchParams(location.search);
  pausado = Q.has('pausa');
  let ehNoite = Q.has('noite');
  let ehChuva = Q.has('chuva');
  if (Q.has('touch') || matchMedia('(pointer: coarse)').matches) document.body.classList.add('modo-touch');

  const ehDispositivoLeve = Q.has('touch')
    || (matchMedia?.('(pointer: coarse)').matches ?? false)
    || Math.min(innerWidth, innerHeight) <= 820
    || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4);
  const qParam = (Q.get('qualidade') || Q.get('qual') || '').toLowerCase();
  let qSalva = '';
  try { qSalva = localStorage.getItem('hryz_qualidade_v3') || ''; } catch (_) {}
  let qualAtual = QUALIDADES[qParam] || QUALIDADES[qSalva] || (ehDispositivoLeve ? QUALIDADES.leve : QUALIDADES.medio);

  const renderer = new THREE.WebGLRenderer({
    antialias: qualAtual.id !== 'leve' && devicePixelRatio < 2,
    powerPreference: 'default',
  });
  renderer.setPixelRatio(Math.min(devicePixelRatio, qualAtual.pixelRatio));
  let prAtual = renderer.getPixelRatio(), snapSombra = true;                  // resolução dinâmica e sombra (ver o laço)
  renderer.setSize(innerWidth, innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = qualAtual.pbr ? THREE.ACESFilmicToneMapping : THREE.NoToneMapping;
  renderer.toneMappingExposure = ehNoite ? 1.15 : 1.06;
  document.body.prepend(renderer.domElement);
  const luzPintada = new LuzPintada(renderer, iniciarTexturas(renderer));                // sombra e claridade da cidade já prontas (jogo/luz_pintada)

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(56, innerWidth / innerHeight, 0.4, qualAtual.camFar);

  // Céu gradiente leve com sol/lua (1 draw call)
  const ceu = criarCeuLeve(), ceuSimples = ceu.mesh; ceu.mesh = new THREE.Group(); ceu.mesh.name = 'Ceu'; ceu.mesh.add(ceuSimples);
  scene.add(ceu.mesh);
  // Visual de cinema da cidade (Médio, Alto e Ultra): jogo/cidade_cinema.js
  let cinema = null, cineOk = false; const emCinema = () => cineOk && qualAtual.pbr;
  async function ligarCinema(q) {
    if (!q.pbr || Q.has('semcinema')) { cineOk = false; ceuSimples.visible = true; if (cinema) cinema.mesh.visible = false; return; }
    try { cinema ??= new Cinema(renderer); if (cinema.mesh.parent !== ceu.mesh) ceu.mesh.add(cinema.mesh); await cinema.preparar(q.id); if (qualAtual !== q) return; cineOk = true; await cinema.clima(ehNoite ? 'noite' : ehChuva ? 'chuva' : 'dia', 0); }
    catch (e) { console.warn('cinema', e); cineOk = false; }
    ceuSimples.visible = !cineOk; if (cinema) cinema.mesh.visible = cineOk;
  }
  /** céu, névoa e reflexos do momento */
  function climaCinema(k = 0) { const c = cinema; c.clima(ehNoite ? 'noite' : ehChuva ? 'chuva' : 'dia', k).then(r => { if (!r || !emCinema() || lua.ativa || supMarte?.ativa || _modoInteriorAtivo) return; scene.environment = r.env; if (scene.fog?.isFog) c.nevoa(scene.fog.color, renderer.toneMappingExposure); if (scene.background?.isColor) scene.background.copy(scene.fog.color); }); }

  // Fumaça leve de drift
  const fumacaDrift = criarFumacaDrift(scene);
  const rastroCiber = criarRastroCiber(scene);

  const hemi = new THREE.HemisphereLight(0xdcecff, 0x7b725e, 1.15);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffebd0, 2.8);
  sun.castShadow = qualAtual.sombras;
  const initSombraRes = qualAtual.sombraRes || 1024;
  sun.shadow.mapSize.set(initSombraRes, initSombraRes);
  sun.shadow.bias = -0.00045;
  sun.shadow.normalBias = 0.045;
  const SR = qualAtual.sombraRaio;
  Object.assign(sun.shadow.camera, { left: -SR, right: SR, top: SR, bottom: -SR, near: 1, far: 250 });
  scene.add(sun, sun.target);

  // Luz de preenchimento fria (rim/fill do céu oposta ao sol): dá volume 3D nas faces sombreadas sem pesar (sem shadowMap!)
  const fillSun = new THREE.DirectionalLight(0x8ec5fc, qualAtual.fillLight ? 0.55 : 0);
  fillSun.position.set(85, 52, -75);
  scene.add(fillSun);

  let envDia = null;
  let envNoite = null;
  const CEU_DIA = { sol: [-0.55, 0.72, 0.45], zenite: [0.18, 0.46, 0.90], horizonte: [0.78, 0.90, 0.98], chao: [0.28, 0.35, 0.26] }, CEU_NOITE = { sol: [0.45, 0.55, -0.55], zenite: [0.03, 0.06, 0.14], horizonte: [0.08, 0.13, 0.24], chao: [0.04, 0.05, 0.08] };
  function obterAmbiente(noite) {
    if (noite) {
      if (!envNoite) {
        envNoite = criarAmbiente(renderer, {
          ...CEU_NOITE,
          paineis: [
            { pos: [12, 8, 6], w: 12, h: 2, cor: [1.0, 0.86, 0.55], k: 2.2 },
            { pos: [-12, 8, -6], w: 12, h: 2, cor: [0.4, 0.65, 1.0], k: 1.8 },
          ],
        });
      }
      return envNoite;
    }
    if (!envDia) {
      envDia = criarAmbiente(renderer, {
        ...CEU_DIA,
      });
    }
    return envDia;
  }

  function atualizarProgresso(frac, texto) {
    elBarra.style.width = `${Math.round(Math.min(1, frac) * 100)}%`;
    elTextoCarga.textContent = texto;
  }

  // ---- Construir Cidade Hryz (chunks de 64 m + Frustum Culling + PBR/Bump em Médio/Alto)
  atualizarProgresso(0.05, 'Carregando Cidade Hryz…');
  const cidade = await construirCidade({
    scene,
    noiteInicial: ehNoite,
    qualidadeInicial: qualAtual,
    onProgresso: (f, txt) => atualizarProgresso(0.05 + f * 0.72, txt),
  });

  await ligarCinema(qualAtual); if (cineOk) cidade.usarCinema(cinema);
  function aplicarClima() {
    if (lua.ativa) return;                                                          // na Lua não há clima (ver ambienteLua)
    const fundo = ehNoite ? 0x0e1833 : (ehChuva ? 0x7c92a6 : 0xc5dff4);             // névoa sincronizada com o horizonte do céu
    scene.background = new THREE.Color(fundo);
    ceu.definir({ noite: ehNoite, chuva: ehChuva });
    const fNear = ehChuva ? Math.min(qualAtual.fogNear, 65) : qualAtual.fogNear;
    const fFar = ehChuva ? Math.min(qualAtual.fogFar, 220) : qualAtual.fogFar;
    scene.fog = new THREE.Fog(fundo, fNear, fFar);
    scene.environment = qualAtual.pbr ? obterAmbiente(ehNoite) : null; definirCeu(qualAtual.pbr ? (ehNoite ? CEU_NOITE : CEU_DIA) : null);
    renderer.toneMapping = qualAtual.id !== 'leve' ? THREE.ACESFilmicToneMapping : THREE.NoToneMapping;
    renderer.toneMappingExposure = ehNoite ? 1.42 : (ehChuva ? 0.98 : (qualAtual.pbr ? 1.06 : 1.16));

    hemi.color.setHex(ehNoite ? 0x7d8fc4 : (ehChuva ? 0x9fb2c4 : 0xdcecff));
    hemi.groundColor.setHex(ehNoite ? 0x3a3a48 : (ehChuva ? 0x6b7680 : 0x7c705a));
    hemi.intensity = ehNoite ? 2.1 : (ehChuva ? 1.12 : (qualAtual.pbr ? 0.98 : 2.5));
    sun.color.setHex(ehNoite ? 0x9db4ea : 0xffe8c6);
    sun.intensity = ehNoite ? 1.15 : (ehChuva ? 1.25 : (qualAtual.pbr ? 3.25 : 2.5));
    fillSun.color.setHex(ehNoite ? 0x3b5998 : (ehChuva ? 0x8ea3b8 : 0x93c5fd));
    fillSun.intensity = qualAtual.fillLight ? (ehNoite ? 0.32 : (ehChuva ? 0.35 : 0.58)) : 0;

    if (emCinema()) {                                                               // a curva de filme do Three já clareia 1,67 vez; a do acabamento não
      const k = ehNoite || ehChuva ? 0 : douradoAgora; if (k) { sun.color.lerp(corTmp.setHex(0xffa25c), k); hemi.color.lerp(corTmp.setHex(0xcfc4e0), k); } hemi.intensity *= ehNoite ? .62 : ehChuva ? .75 : .62 - .30 * k; fillSun.intensity *= .5; sun.intensity = ehNoite ? 1.0 : ehChuva ? .55 : 3.6 + .6 * k; renderer.toneMappingExposure = cinema.acab ? (ehNoite ? 2.1 : ehChuva ? 1.75 : 1.5 - .10 * k) : (ehNoite ? 1.35 : ehChuva ? .98 : .98 - .06 * k); climaCinema(k);
    }
    cidade.alternarNoite(ehNoite);
    cidade.alternarChuva(ehChuva);
    if (!Q.has('semluz')) luzPintada.definir(ehNoite).then(() => { snapSombra = true; });

    for (const v of veiculos) {
      if (v.api?.farois) v.api.farois(v.farois || ehNoite);
    }
    $('btn-noite').classList.toggle('ativo', ehNoite);
    $('btn-chuva').classList.toggle('ativo', ehChuva);
  }

  // ---- Partículas de chuva 3D ao redor do jogador
  const RAIN_N = 900;
  const rainGeo = new THREE.BufferGeometry();
  const rainPos = new Float32Array(RAIN_N * 6);
  const rainSeeds = [];
  for (let i = 0; i < RAIN_N; i++) {
    rainSeeds.push({
      dx: (Math.random() - 0.5) * 65,
      y: Math.random() * 28,
      dz: (Math.random() - 0.5) * 65,
      vel: 22 + Math.random() * 10,
    });
  }
  rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
  rainGeo.setDrawRange(0, qualAtual.rainN * 2);
  const rainLines = new THREE.LineSegments(
    rainGeo,
    new THREE.LineBasicMaterial({ color: 0xcbe4ff, transparent: true, opacity: 0.42 })
  );
  rainLines.frustumCulled = false;
  rainLines.visible = ehChuva;
  scene.add(rainLines);

  // ---- Veículos dirigíveis (Viatura Ford Crown Victoria P71 Game-Ready em todos os modos!)
  atualizarProgresso(0.80, 'Montando Viatura Crown Victoria P71…');
  const veiculos = [];
  const montes = [];                                                                // montes de terra despejados pelo basculante
  const glbLoader = new GLTFLoader();

  const p71 = criarViaturaP71Otimizada(qualAtual.pbr);
  p71.grupo.position.set(146, 0, 166.2);
  p71.grupo.rotation.y = Math.PI / 2;
  scene.add(p71.grupo);

  const veiculoPolicia = {
    id: 'p71',
    nome: 'Viatura Crown Victoria P71',
    obj: p71.grupo,
    api: p71,
    x: 146, z: 166.2, ry: Math.PI / 2,
    vel: 0, steer: 0, dist: 0,
    acel: 22, velMax: 48, velRe: 14, freio: 34, raio: 2.35,
    sirene: false, farois: false, ehPolicia: true, temSirene: true,
    camDist: 7.4, camAlt: 2.7, capoY: 1.42, capoZ: 0.55,
  };
  veiculos.push(veiculoPolicia);

  function sincronizarViaturaPolicia(pbrAtivo, sombraAtiva) {
    p71.definirModo(pbrAtivo, sombraAtiva);
  }

  // 3. Frota própria do canal (biblioteca3d/veiculos: kit procedural em metros reais, com luzes, setas, freio, ré e rodas que giram)
  //    Os SpotLights/PointLights de cada carro são removidos no jogo (cada luz a mais encarece o shader de toda a cena);
  //    faróis, lanternas e giroflex continuam acendendo pelos materiais emissivos.
  atualizarProgresso(0.90, 'Estacionando a frota do canal…');
  let cenaMoto = null;                                                             // moto do Blender (GLB) — a do Three.js é feita em código
  try { cenaMoto = await MotoGLB.carregar(`${BASE_BIB}/veiculos/moto/moto.glb`); } catch (e) { console.warn('moto.glb não carregou', e); }
  // cinco carros do canal feitos no Blender (videos/biblioteca3d/veiculos/carros_hryz)
  const cenasCarro = {};
  await Promise.all(['esportivo', 'formula', 'formula_pista', 'suv', 'jipe'].map(async n => {
    try { cenasCarro[n] = CarrosGLB.preparar((await glbLoader.loadAsync(`${BASE_BIB}/veiculos/carros_hryz/${n}.glb`)).scene); } catch (e) { console.warn('carro não carregou', n, e); }
  }));
  const frotaCanal = [
    { id: 'sedan-sports', nome: 'Esportivo Hryz', criar: () => CarrosGLB.criar(cenasCarro.esportivo, 'esportivo'), x: 196, z: 166.2, ry: Math.PI / 2, acel: 27, velMax: 55, velRe: 13, raio: 2.0, camDist: 6.6, camAlt: 2.2, capoY: 1.10, capoZ: 0.95, focoAlt: 0.75 },
    { id: 'race', nome: 'Fórmula Hryz', criar: () => CarrosGLB.criar(cenasCarro.formula, 'formula'), x: 290, z: 238.2, ry: -Math.PI / 2, acel: 34, velMax: 68, velRe: 13, raio: 2.1, camDist: 7.0, camAlt: 2.2, capoY: 1.16, capoZ: -0.42, focoAlt: 0.6 },   // (fora do cerco da missão na rotatória)
    { id: 'race-future', nome: 'Fórmula Pista', criar: () => CarrosGLB.criar(cenasCarro.formula_pista, 'formula_pista'), x: 132, z: 567, ry: Math.PI / 2, acel: 36, velMax: 72, velRe: 13, raio: 2.0, camDist: 6.8, camAlt: 2.2, capoY: 1.16, capoZ: -0.35, focoAlt: 0.6 },
    { id: 'suv-luxury', nome: 'SUV de Luxo', criar: () => CarrosGLB.criar(cenasCarro.suv, 'suv'), x: 256, z: 313.8, ry: -Math.PI / 2, acel: 20, velMax: 44, velRe: 13, raio: 2.2, camDist: 7.4, camAlt: 2.8, capoY: 1.56, capoZ: 0.4, focoAlt: 1.05 },
    { id: 'suv', nome: 'Jipe da Selva', criar: () => CarrosGLB.criar(cenasCarro.jipe, 'jipe'), x: 454, z: 266.5, ry: Math.PI / 2 - 0.14, acel: 22, velMax: 46, velRe: 13, raio: 2.1, camDist: 7.4, camAlt: 3.0, capoY: 1.60, capoZ: 0.35, focoAlt: 1.1 },
    { id: 'hatch', nome: 'Hatch Hryz',        criar: () => Hatch.criar(),     x: 172, z: 166.2, ry: Math.PI / 2,  acel: 21, velMax: 44, raio: 2.0, camDist: 6.6, camAlt: 2.4, capoY: 1.30, capoZ: 0.3 },
    { id: 'taxi', nome: 'Táxi da Praça',     criar: () => Taxi.criar(),      x: 218, z: 169.8, ry: -Math.PI / 2, acel: 20, velMax: 42, raio: 2.2, camDist: 7.0, camAlt: 2.5, capoY: 1.32, capoZ: 0.4 },
    { id: 'picape', nome: 'Picape Cabine Dupla', criar: () => Picape.criar(),  x: 240, z: 169.8, ry: -Math.PI / 2, acel: 19, velMax: 42, raio: 2.6, camDist: 8.0, camAlt: 2.9, capoY: 1.75, capoZ: 0.6 },
    { id: 'onibus', nome: 'Ônibus Escolar',    criar: () => Onibus.criar(),    x: 292, z: 166.2, ry: Math.PI / 2,  acel: 11, velMax: 28, raio: 3.4, camDist: 13.5, camAlt: 4.6, capoY: 2.35, capoZ: 4.3 },
    { id: 'bombeiros', nome: 'Caminhão de Bombeiros', criar: () => Bombeiros.criar(), x: 128, z: 98, ry: Math.PI / 2, acel: 14, velMax: 34, raio: 3.1, camDist: 12.0, camAlt: 4.3, capoY: 2.40, capoZ: 3.3, sirene: true },
    // motos esportivas vermelhas (a mesma moto: modelo do Blender e versão procedural em Three.js), paradas no descanso
    { id: 'moto', nome: 'Moto HRYZ 600 RS',        criar: () => MotoGLB.criar(cenaMoto), x: 181, z: 166.1, ry: Math.PI / 2, acel: 24, velMax: 58, raio: 1.0, camDist: 4.6, camAlt: 1.8, capoY: 1.32, capoZ: -0.05, moto: true },
    { id: 'moto_threejs', nome: 'Moto HRYZ (Three.js)', criar: () => MotoProc.criar(), x: 181, z: 164.3, ry: Math.PI / 2, acel: 24, velMax: 58, raio: 1.0, camDist: 4.6, camAlt: 1.8, capoY: 1.32, capoZ: -0.05, moto: true },
    { id: 'ambulancia', nome: 'Ambulância',        criar: () => criarAmbulancia(), x: 148, z: 98,    ry: Math.PI / 2,  acel: 17, velMax: 40, raio: 2.8, camDist: 9.5, camAlt: 3.6, capoY: 2.05, capoZ: 2.0, sirene: true },
    // máquinas de obra (canteiro ao norte): lentas, com ferramentas nos eixos 1–8
    { id: 'escavadeira', nome: 'Escavadeira',     criar: () => Escavadeira.criar(),  x: 158, z: -16, ry: 0.35, acel: 5, velMax: 7, velRe: 5, raio: 3.3, camDist: 13, camAlt: 5.2, capoY: 3.3, capoZ: 0.6, maquina: true },
    { id: 'retroescavadeira', nome: 'Retroescavadeira', criar: () => Retro.criar(), x: 176, z: -6, ry: 0, acel: 8, velMax: 11, velRe: 7, raio: 2.9, camDist: 10, camAlt: 4.0, capoY: 2.75, capoZ: -0.6, maquina: true },
    { id: 'carregadeira', nome: 'Pá Carregadeira', criar: () => Carregadeira.criar(), x: 196, z: -8, ry: -0.3, acel: 8, velMax: 11, velRe: 7, raio: 3.4, camDist: 11, camAlt: 4.4, capoY: 3.05, capoZ: -0.6, maquina: true },
    { id: 'rolo', nome: 'Rolo Compactador',      criar: () => Rolo.criar(),         x: 208, z: 4,   ry: Math.PI, acel: 5, velMax: 6, velRe: 5, raio: 2.6, camDist: 9, camAlt: 3.8, capoY: 2.85, capoZ: -0.8, maquina: true },
    { id: 'basculante', nome: 'Caminhão Basculante', criar: () => Basculante.criar(), x: 148, z: 3, ry: Math.PI / 2, acel: 13, velMax: 24, velRe: 9, raio: 3.6, camDist: 12, camAlt: 4.6, capoY: 2.75, capoZ: 3.3, maquina: true },
  ];
  const _boxVeh = new THREE.Box3(), _szVeh = new THREE.Vector3();
  const _physToStd = new Map();
  for (const f of frotaCanal) {
    try {
      const api = f.criar(), o = api.grupo;
      o.traverse(m => {
        if (!m.isMesh || !m.material || Array.isArray(m.material)) return;
        const mat = m.material;
        if (mat.isMeshPhysicalMaterial && !Object.hasOwn(mat, 'onBeforeCompile')) {
          let std = _physToStd.get(mat.uuid);
          if (!std) {
            std = new THREE.MeshStandardMaterial({
              color: mat.color ? mat.color.clone() : 0xffffff,
              map: mat.map || null,
              emissive: mat.emissive ? mat.emissive.clone() : 0x000000,
              emissiveIntensity: mat.emissiveIntensity ?? 1,
              roughness: mat.roughness ?? 0.5,
              metalness: mat.metalness ?? 0,
              transparent: !!mat.transparent,
              opacity: mat.opacity ?? 1,
              side: mat.side ?? THREE.FrontSide,
              depthWrite: mat.depthWrite !== false,
              vertexColors: !!mat.vertexColors,
            });
            _physToStd.set(mat.uuid, std);
          }
          m.material = std;
        }
      });
      const mes = mesclarEstaticos(o); console.debug?.(`${f.nome}: ${mes.antes} → ${mes.depois} malhas paradas`);
      const luzesRemover = [];
      const candSombra = [];
      o.updateMatrixWorld(true);
      o.traverse(m => {
        if (m.isLight) { luzesRemover.push(m); return; }
        if (!m.isMesh) return;
        m.userData._sombraVeh = false;
        m.castShadow = false;
        m.receiveShadow = true;
        const mat = m.material;
        if (mat && !Array.isArray(mat)) {
          if (mat.isMeshBasicMaterial && mat.transparent && (mat.opacity ?? 1) <= 0.01) {
            m.visible = false;
          }
          const ehOpaca = !mat.transparent && !mat.isMeshBasicMaterial && !(mat.emissive && mat.emissive.getHex() !== 0);
          if (ehOpaca && projetaSombra(m)) {
            _boxVeh.setFromObject(m);
            const diag = _boxVeh.isEmpty() ? 0 : _boxVeh.getSize(_szVeh).length();
            if (diag >= 1.1) candSombra.push({ m, diag });
          }
          // versão leve (Lambert) só para o que não acende: lâmpadas, faróis e giroflex mantêm o material emissivo do modelo
          if (mat.isMeshStandardMaterial && !(mat.emissive && mat.emissive.getHex() !== 0)) {
            m.userData.matPbr = mat;
            m.userData.matLeve = new THREE.MeshLambertMaterial({ color: mat.color.clone(), vertexColors: !!mat.vertexColors, map: mat.map || null, transparent: mat.transparent, opacity: mat.opacity, side: mat.side, depthWrite: mat.depthWrite, polygonOffset: mat.polygonOffset, polygonOffsetFactor: mat.polygonOffsetFactor, polygonOffsetUnits: mat.polygonOffsetUnits });
            if (!qualAtual.pbr) m.material = m.userData.matLeve;
          }
        }
      });
      candSombra.sort((a, b) => b.diag - a.diag);
      for (let si = 0; si < Math.min(2, candSombra.length); si++) {
        const cm = candSombra[si].m;
        cm.userData._sombraVeh = true;
        cm.castShadow = !!qualAtual.sombraPrincipal;
      }
      luzesRemover.forEach(l => l.parent.remove(l));
      if (api.luzes) api.luzes(0, 'off');
      o.position.set(f.x, 0, f.z);
      o.rotation.y = f.ry;
      scene.add(o);
      veiculos.push({
        id: f.id, nome: f.nome, obj: o, api,
        x: f.x, z: f.z, ry: f.ry,
        vel: 0, steer: 0, dist: 0,
        acel: f.acel, velMax: f.velMax, velRe: f.velRe ?? 12, freio: 30, raio: f.raio,
        sirene: false, farois: false, ehPolicia: false, temSirene: !!f.sirene, maquina: !!f.maquina, moto: !!f.moto, incl: 0,
        camDist: f.camDist, camAlt: f.camAlt, capoY: f.capoY, capoZ: f.capoZ, focoAlt: f.focoAlt, detalhado: true,
      });
    } catch (e) { console.warn('veículo do canal não montou', f.nome, e); }
  }

  const lodVeic = new LodVeiculos(scene, veiculos);                               // de longe, cada veículo vira 1 ou 2 desenhos

  // canteiro de obras (terreno cercado ao norte, com o operador)
  let canteiro = null;
  try { canteiro = await construirCanteiro({ scene, colisores: cidade.colisores, base: BASE_BIB }); } catch (e) { console.warn('canteiro', e); }
  cidade.reindexarColisores();
  let terreno = null;
  if (canteiro) {                                                                  // o chão de dentro do tapume vira terreno cavável
    canteiro.chao.visible = false;
    terreno = new TerrenoCavavel(canteiro.grupo, { x0: 140.5, x1: 219.5, z0: -29.5, z1: 14.5 }, canteiro.materialTerra);
  }
  // ---- Fase da Lua: plataforma de lançamento com o foguete HRYZ-1 na cidade; a Lua fica longe (lua.ORIGEM), na mesma cena
  const PAD = { x: 590, z: 520, ry: -Math.PI / 2 };
  const lua = criarFaseLua({ scene, base: BASE_BIB, padX: PAD.x, padZ: PAD.z, padRy: PAD.ry });
  let marte = null;
  const alturaChao = (x, z) => supMarte?.ativa
    ? supMarte.altura(x, z)
    : (lua.ativa ? (marte?.alturaPadMarte(x, z) ?? lua.altura(x, z)) : (lua.alturaPad(x, z) ?? terreno?.altura(x, z) ?? null));
  const efeitos = new Efeitos(scene);
  for (const v of veiculos) if (!v.apenasMarte && !v.maquina && alturaChao(v.x, v.z) == null) assentar(v);   // os parados também ficam em cima da calçada
  let entulho = 0;                                                                 // terra despejada fora do canteiro (vira monte a cada 3 m³)
  function despejarTerra(x, z, m3, r = 1.2) {
    if (terreno?.dentro(x, z)) { terreno.depositar(x, z, m3, r); return; }
    entulho += m3; if (entulho >= 3) { entulho = 0; montes.push(monteDeTerra(scene, x, z)); if (montes.length > 14) scene.remove(montes.shift()); }
  }

  // ---- Personagem Jogável (ultra-leve no modo Leve; elenco GLB completo em Médio/Alto ou ao trocar com C)
  atualizarProgresso(0.94, 'Preparando personagem jogável…');
  const cachePers = new Map();
  let persIdx = 0;
  let persAtual = null;
  let persAcao = 'Parado';
  let usandoPersLeve = false;

  const persLeveInst = criarPersonagemLeve();
  persLeveInst.obj.visible = false;
  scene.add(persLeveInst.obj);

  const jogador = {
    x: 147.2, y: CALCADA, z: 163.8,
    vy: 0, ry: -0.45,
    noChao: true,
    veiculo: null,
    agachado: false,
    rolando: 0,
    golpeando: 0,
    comboIdx: 0,
    comboReset: 0,
    sprintTravado: false,
    velCiber: 0,
    machQuebrado: false,
    focoAlt: 1.45,
  };

  function ativarPersonagemLeve() {
    if (persAtual) persAtual.inst.obj.visible = false;
    if (poderes) { poderes.ativo = false; ativarPoderes(); }
    usandoPersLeve = true;
    persAtual = { inst: persLeveInst, def: { id: 'policial-leve', nome: 'Policial (Leve)' } };
    persAtual.inst.obj.position.set(jogador.x, jogador.y, jogador.z);
    persAtual.inst.obj.rotation.y = jogador.ry;
    persAtual.inst.obj.visible = !jogador.veiculo;
    persAcao = '';
    tocarAcao('Parado');
    elPersNome.textContent = 'Policial';
  }

  // Kael: material de desenho (2 tons) e contorno preto (casca invertida), sem contorno nos olhos, boca e sobrancelhas
  const GRAD_ANIME = (() => { const t = new THREE.DataTexture(new Uint8Array([150, 150, 150, 255, 255, 255, 255, 255]), 2, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
  function visualAnime(inst) {
    const COM = /^M_(pele|gi|calca|cabelo|bota|faixa|camiseta)$/, ESP = { M_pele: 0.0018 };   // contorno só nas peças grandes (silhueta); o resto não precisa
    const alvos = [];
    inst.obj.traverse(m => {
      if (!m.isMesh) return;
      const old = m.material, nm = new THREE.MeshToonMaterial({ color: old.color, map: old.map, gradientMap: GRAD_ANIME, transparent: old.transparent, opacity: old.opacity, side: old.side });
      nm.name = old.name; m.material = nm; if (m.isSkinnedMesh && COM.test(old.name || '')) alvos.push(m);
    });
    const mats = {};
    for (const m of alvos) {
      const e = ESP[m.material.name] ?? 0.0045;
      const mat = mats[e] || (mats[e] = (() => { const mt = new THREE.MeshBasicMaterial({ color: 0x0b0d16, side: THREE.BackSide }); mt.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <skinning_vertex>', '#include <skinning_vertex>\n transformed += normalize(objectNormal) * ' + e.toFixed(4) + ';'); }; mt.customProgramCacheKey = () => 'contorno' + e; return mt; })());
      const c = new THREE.SkinnedMesh(m.geometry, mat); c.bind(m.skeleton, m.bindMatrix); c.name = 'Contorno'; c.frustumCulled = false; c.castShadow = false;
      m.parent.add(c); c.position.copy(m.position); c.quaternion.copy(m.quaternion); c.scale.copy(m.scale);
    }
  }

  let poderes = null, ativarPoderes = () => {};
  let vidaCao = null, ativarVidaCao = () => {};
  const ehCao = () => persAtual?.def?.tipo === 'cao';
  let pedidoPers = 0;
  async function carregarPersonagem(idx) {
    usandoPersLeve = false; const pedido = ++pedidoPers;
    const def = PERSONAGENS_DEF[idx % PERSONAGENS_DEF.length];
    if (!cachePers.has(def.id)) {
      let inst;
      if (def.tipo === 'cao') {
        inst = await carregarCao(def.id);
        const sombraContato = new THREE.Mesh(
          new THREE.PlaneGeometry(0.95, 0.95),
          new THREE.MeshBasicMaterial({ map: obterTexSombraBlob(), transparent: true, depthWrite: false })
        );
        sombraContato.rotation.x = -Math.PI / 2;
        sombraContato.position.y = 0.015;
        inst.obj.add(sombraContato);
      } else if (def.tipo === 'realista') {
        const gltf = await new GLTFLoader().loadAsync(def.url);
        const sombraContato = new THREE.Mesh(
          new THREE.PlaneGeometry(0.92, 0.92),
          new THREE.MeshBasicMaterial({ map: obterTexSombraBlob(), transparent: true, depthWrite: false })
        );
        sombraContato.rotation.x = -Math.PI / 2;
        sombraContato.position.y = 0.015;
        gltf.scene.add(sombraContato);
        const envHeroi = obterAmbiente(ehNoite);
        gltf.scene.traverse(m => {
          if (m.isMesh && m.geometry?.type !== 'PlaneGeometry') {
            m.frustumCulled = false;
            const mats = Array.isArray(m.material) ? m.material : [m.material];
            for (const mat of mats) {
              if (!mat || !mat.isMeshStandardMaterial) continue;
              mat.envMap = envHeroi;
              mat.envMapIntensity = 0.92;
              mat.needsUpdate = true;
            }
          }
        });
        inst = { obj: gltf.scene, gltf, clipes: gltf.animations || [] };
      } else if (def.tipo === 'elenco') {
        inst = await Personagem.carregar(def.url);
        inst.piscarAuto(true);
        if (def.anime) visualAnime(inst);
      } else {
        inst = await Corredor.carregar(def.url);
        if (def.tipo === 'silhueta') inst.silhueta();
      }
      if (def.tipo !== 'cao') {
        try {
          await instalarAnimacoesUniversal(inst, { preCarregar: CLIPES_JOGADOR });
        } catch (e) {
          console.warn('Animações universais fallback:', e);
        }
      }
      inst.obj.traverse(m => { if (m.isMesh && m.geometry?.type !== 'PlaneGeometry') { m.castShadow = qualAtual.sombras; m.receiveShadow = false; } });
      pintarObjeto(inst.obj); inst.obj.visible = false;
      scene.add(inst.obj);
      cachePers.set(def.id, { inst, def });
    }
    if (pedido !== pedidoPers) return;                                               // tocou em outro personagem enquanto este baixava
    if (persAtual) persAtual.inst.obj.visible = false;
    persIdx = idx % PERSONAGENS_DEF.length;
    persAtual = cachePers.get(def.id);
    if (poderes) ativarPoderes();
    if (vidaCao) ativarVidaCao();
    persAtual.inst.obj.position.set(jogador.x, jogador.y, jogador.z);
    persAtual.inst.obj.rotation.y = jogador.ry;
    persAtual.inst.obj.visible = !jogador.veiculo;
    persAcao = '';
    tocarAcao(jogador.agachado ? 'AgacharParado' : 'ParadoPro');
    elPersNome.textContent = def.nome;
  }

  function tocarAcao(nome, fade = 0.16, { loop = true, velocidade = 1, forcar = false } = {}) {
    if (!persAtual || (!forcar && persAcao === nome)) return;
    try {
      const naoRepete = !loop || nome === 'Pular' || nome === 'PularAr' || nome === 'PuloNinja' || nome === 'AcrobaciaRolar' || nome.startsWith('Soco');
      persAtual.inst.tocar(nome, { fade, velocidade, loop: !naoRepete });
      persAcao = nome;
    } catch (_) {
      const fallback = nome.includes('Correr') || nome === 'Trotar' ? 'Correr' : (nome.includes('Andar') ? 'Andar' : 'Parado');
      if (nome !== fallback) tocarAcao(fallback, fade);
    }
  }

  if (qualAtual.personagemCompleto) await carregarPersonagem(0);
  else ativarPersonagemLeve();

  // ---- Armas (pistola, metralhadora, sniper e fuzil de plasma marciano feitas no Blender)
  atualizarProgresso(0.97, 'Carregando armas…');
  const armas = new Armas({
    scene, camera, som,
    alvos: () => [
      ...(supMarte?.ativa ? [supMarte.raiz] : [cidade.mundo]),
      ...veiculos.map(v => v.obj),
      ...(trexState.inst && trexState.estado !== 'morto' ? [trexState.inst.grupo] : []),
    ],
    chao: () => jogador.y,
    possui: Q.has('armas') ? ['pistola', 'metralhadora', 'sniper', 'fuzil_plasma'] : [],
  });                       // as armas ficam espalhadas pelo mapa (ou equipadas no pouso em Marte)
  try { await armas.carregar(BASE_BIB); } catch (e) { console.warn('armas não carregaram', e); }
  window.__armas = armas;                                                            // (para testes automáticos)
  const elMira = $('mira'), elArma = $('hud-arma'), elCarga = $('hud-carga'), elCargaBarra = elCarga.querySelector('i');
  const elPataCentral = $('touch-atirar'), elPataIcone = $('pata-icone'), elPataRotulo = $('pata-rotulo'), elAgacharRotulo = $('agachar-rotulo');
  const elBtnRecarregar = $('touch-recarregar'), elBtnMirar = $('touch-mirar');
  function atualizarHudArma() {
    const cao = ehCao();
    const inf = cao ? null : armas.info, armado = !!inf && !jogador.veiculo;
    elMira.classList.toggle('oculto', !armado || camModo === 2); elArma.classList.toggle('oculto', !inf);
    if (inf) elArma.textContent = `${{ pistola: '🔫', metralhadora: '🔫🔫', sniper: '🎯', fuzil_plasma: '⚡' }[inf.id] || '🔫'} ${inf.nome} · ${inf.recarregando ? 'recarregando…' : `${inf.municao}/${inf.pente}`} · reserva ${inf.reserva}`;
    if (elPataCentral) elPataCentral.classList.toggle('armado', armado);
    const bomb = !cao && !armado && document.body.classList.contains('pers-bombeiro');
    if (elPataIcone) elPataIcone.textContent = cao ? '🐾' : (armado ? '🔥' : (bomb ? '💦' : '👊'));
    if (elPataRotulo) elPataRotulo.textContent = cao ? 'Latir' : (armado ? 'Atirar' : (bomb ? 'Jato' : 'Soco'));
    if (elAgacharRotulo) elAgacharRotulo.textContent = cao ? 'Sentar' : 'Agachar';
    if (elBtnRecarregar) elBtnRecarregar.classList.toggle('oculto', !armado);
    if (elBtnMirar) elBtnMirar.classList.toggle('oculto', !armado);
  }
  const NOMES_ARMA = { pistola: 'pistola', metralhadora: 'metralhadora', sniper: 'sniper', fuzil_plasma: 'Fuzil de Plasma' };
  function trocarArma(id) {
    if (ehCao()) { if (id) mostrarToast('🐾 Cães usam o faro (F) e o latido (clique/🐾)!'); return; }
    if (jogador.veiculo) { mostrarToast('Saia do veículo para usar armas'); return; }
    if (id && !armas.possui.has(id)) { mostrarToast(`Você ainda não tem a ${NOMES_ARMA[id]}: procure o ícone dela no minimapa.`); return; }
    if (mira.ativa) sairMira(true);
    armas.equipar(armas.atual === id ? null : id);
    // o personagem ultra-leve (modo Leve) não tem esqueleto: para segurar a arma, troca pelo elenco completo
    if (armas.ativa && usandoPersLeve) carregarPersonagem(persIdx).then(() => mostrarToast(`${armas.info?.nome ?? 'Arma'} na mão · clique para atirar · X recarrega`));
    mostrarToast(armas.ativa ? `${armas.info.nome} na mão · clique para atirar · X recarrega` : 'Punhos livres · botão central para Soco');
    atualizarHudArma();
  }

  // ---- Plataformas (terraço da torre, interior da loja): o jogador anda num retângulo, numa altura própria
  function moverNaPlataforma(x, z, r) {
    const p = jogador.plataforma;
    let nx = Math.max(p.minX + r, Math.min(p.maxX - r, x)), nz = Math.max(p.minZ + r, Math.min(p.maxZ - r, z)), bateu = nx !== x || nz !== z;
    for (const b of p.obst || []) {
      const cx = Math.max(b.minX, Math.min(nx, b.maxX)), cz = Math.max(b.minZ, Math.min(nz, b.maxZ)), dx = nx - cx, dz = nz - cz, d2 = dx * dx + dz * dz;
      if (d2 < r * r) { bateu = true; if (d2 > 1e-6) { const d = Math.sqrt(d2); nx = cx + dx / d * r; nz = cz + dz / d * r; } else nz = b.maxZ + r; }
    }
    return { x: nx, z: nz, bateu };
  }
  function irPara(pos, plataforma, y) {
    jogador.plataforma = plataforma || null;
    jogador.x = pos.x; jogador.z = pos.z; jogador.y = y ?? (plataforma ? plataforma.y : CALCADA); jogador.vy = 0; jogador.noChao = true;
    if (pos.ry !== undefined) { jogador.ry = pos.ry; camYaw = pos.ry; }
    persAtual.inst.obj.position.set(jogador.x, jogador.y, jogador.z); persAtual.inst.obj.rotation.y = jogador.ry;
    snapCam = true; minimapTimer = 99;
  }
  let camFolga = 1;                                                                  // 1 = câmera na distância normal; menor = parede atrás
  const elPreto = $('tela-preta');
  function comFade(f) { elPreto.classList.add('visivel'); setTimeout(() => { f(); setTimeout(() => elPreto.classList.remove('visivel'), 120); }, 320); }

  // ---- Luneta da sniper
  const mira = { ativa: false, fixa: false, yaw: 0, pitch: -0.2, fov: 14 };
  const elLuneta = $('luneta');
  function entrarMira(fixa) {
    if (armas.atual !== 'sniper' || jogador.veiculo || balacam.ativa || modo !== 'jogo') {
      if (fixa && armas.possui.has('sniper') && !jogador.veiculo) { trocarArma('sniper'); } else return;
    }
    mira.ativa = true; mira.fixa = !!fixa; mira.yaw = jogador.plataforma === TORRE.terraco ? camYaw : camYaw; mira.pitch = jogador.plataforma === TORRE.terraco ? -0.45 : -0.04; mira.fov = jogador.plataforma === TORRE.terraco ? 7 : 14;
    armas.luneta = true; persAtual.inst.obj.visible = false; elLuneta.classList.remove('oculto'); document.body.classList.add('na-luneta');
  }
  function sairMira() {
    if (!mira.ativa) return;
    mira.ativa = false; armas.luneta = false; persAtual.inst.obj.visible = !jogador.veiculo;
    camera.fov = 56; camera.near = 0.4; camera.updateProjectionMatrix(); camYaw = mira.yaw; snapCam = true;
    elLuneta.classList.add('oculto'); document.body.classList.remove('na-luneta', 'respiracao');
  }

  // ---- Vida do jogador: desmaiou → acorda no hospital
  let travado = false;
  let interiores = null, npcsIA = null;
  const vida = new VidaJogador({ aoMorrer: motivo => {
    sairMira(); armas.gatilho(false); armas.equipar(null);
    if (jogador.veiculo) sairSemAnimar();
    travado = true; persAtual.inst.obj.visible = true; persAtual.inst.obj.rotation.x = -1.4;
    mostrarToast(`Você desmaiou${motivo ? ' (' + motivo + ')' : ''}…`);
    setTimeout(() => comFade(() => {
      persAtual.inst.obj.rotation.x = 0; travado = false; vida.reviver();
      if (loja.dentro) { loja.dentro = false; loja.grupo.visible = false; }
      interiores?.sairForcado(); npcsIA?.aoMudarLocal('cidade');
      if (fases.chefe?.lutando) { irPara(fases.chefe.renascer(), null); mostrarToast('De volta à clareira! O Rei da Selva recomeça esta etapa.'); return; }
      irPara({ x: 150, z: 100.6, ry: Math.PI }, null);
      mostrarToast('Você acordou no Hospital Hryz. Cuidado lá fora!');
    }), 2600);
  } });
  // dano por tiro: veículos (lataria) e o T. rex
  const DANO_TIRO = { pistola: 7, metralhadora: 5, sniper: 70, fuzil_plasma: 18 };
  function danoPorTiro(obj, ponto, id) {
    if (!obj) return;
    let o = obj; while (o && o.parent) { const v = veiculos.find(x => x.obj === o); if (v) { v.dano?.(DANO_TIRO[id] || 5, ponto); return; } if (trexState.inst && o === trexState.inst.grupo) { danoTrex(DANO_TIRO[id] || 5); return; } o = o.parent; }
  }
  function danoTrex(n) {
    if (fases.chefe?.ativa) { fases.chefe.dano(n); return; }
    const tr = trexState; if (tr.estado === 'morto') return;
    tr.hp -= n;
    if (tr.hp <= 0) { tr.estado = 'morto'; tr.tMorto = 0; som.tocarRugidoTrex(0.6); mostrarToast('🦖 O T. rex caiu! Ele volta daqui a pouco…'); return; }
    if (tr.estado === 'patrulha') { tr.estado = 'rugindo'; tr.timerEstado = 1.0; }
    if (tr.rugidoCooldown <= 0) { som.tocarRugidoTrex(0.9); tr.rugidoCooldown = 2.5; }
  }

  // ---- Missão do refém, câmera da bala e loja de munição
  atualizarProgresso(0.975, 'Preparando a missão…');
  const hudRot = $('hud-alvo-rot');
  const ganchos = {
    jogador: () => jogador, noTerraco: () => jogador.plataforma === TORRE.terraco, noVeiculo: () => !!jogador.veiculo,
    sireneLigada: () => !!jogador.veiculo?.sirene, toast: m => mostrarToast(m), noite: () => ehNoite,
    irTerraco: () => comFade(() => { irPara(TORRE.chegada, TORRE.terraco); mostrarToast('Terraço da torre, 38 m de altura. Sniper (3) e botão direito (ou Z) para a luneta.'); }),
    descerTerraco: () => comFade(() => { sairMira(); irPara({ x: TORRE.porta.x, z: TORRE.porta.z + 1.6, ry: 0 }, null); }),
    atingirJogador: () => { sairMira(); vida.dano(45, 'tiro da polícia'); travado = true; persAtual.inst.obj.rotation.x = -1.35; },
    // recomeçar a missão: o jogador volta longe da cena (perto da delegacia), a pé ou com o mesmo veículo e a sirene desligada
    reviver: () => {
      persAtual.inst.obj.rotation.x = 0; travado = false; sairMira(); armas.gatilho(false);
      if (loja.dentro) { loja.dentro = false; loja.grupo.visible = false; }
      interiores?.sairForcado(); npcsIA?.aoMudarLocal('cidade');
      const v = jogador.veiculo;
      if (v) {
        v.sirene = false; $('btn-sirene').classList.remove('ativo');
        colocarVeiculo(v, 200, 169.8, -Math.PI / 2); jogador.plataforma = null; jogador.x = v.x; jogador.z = v.z; jogador.ry = v.ry; camYaw = v.ry; snapCam = true; minimapTimer = 99;
      } else irPara({ x: 146, z: 163.8, ry: Math.PI / 2 }, null);
      mostrarToast('Missão reiniciada · você voltou para longe da rotatória');
    },
    hud: (rot, txt) => { hudRot.textContent = rot; elAlvoNome.textContent = txt; },
    aoConcluir: r => registrarConclusao({ id: 'policial', ...r }),
  };
  const missao = new Missao({ scene, camera, armas, som, base: BASE_BIB, jogo: ganchos });
  const balacam = new BalaCam({
    scene, camera, renderer, armas, som,
    alvosEspeciais: () => missao.alvosBala(),
    aoImpacto: res => { missao.aoImpacto(res); if (_deSniper && res.ponto) _tiroNaGente(_deSniper, res.ponto, 2); if (res.objeto) danoPorTiro(res.objeto, res.ponto, 'sniper'); },
    aoFim: () => { snapCam = true; if (missao.estado !== 'ativa') sairMira(); },
  });
  const loja = new Loja({ scene, camera, armas, base: BASE_BIB, jogo: {
    jogador: () => jogador, noVeiculo: () => !!jogador.veiculo, toast: m => mostrarToast(m),
    pers: () => (usandoPersLeve ? null : persAtual.inst),
    garantirCompleto: async () => { if (usandoPersLeve) await carregarPersonagem(persIdx); },
    entrar: (pos, plat) => comFade(() => { sairMira(); irPara(pos, plat); sincronizarModoInterior(true); }),
    sair: pos => comFade(() => { irPara(pos, null); sincronizarModoInterior(false); }),
    travar: v => { travado = v; if (v) { armas.gatilho(false); setPrompt(''); } snapCam = true; },
    posicionar: pos => irPara(pos, jogador.plataforma),
  } });

  // ---- Interiores Exploráveis (Delegacia Central, Escola, Hospital) + NPCs Gemini 4 Live
  interiores = new GerenciadorInteriores({
    scene,
    jogo: {
      jogador: () => jogador,
      noVeiculo: () => !!jogador.veiculo,
      toast: m => mostrarToast(m),
      garantirCompleto: async () => { if (usandoPersLeve) await carregarPersonagem(persIdx); },
      entrar: (pos, plat, id) => comFade(() => {
        sairMira();
        irPara(pos, plat);
        sincronizarModoInterior(true);
        npcsIA.aoMudarLocal(id);
        mostrarToast(
          id === 'delegacia'
            ? '👮 Delegacia Central · aproxime-se até 10 m para ouvir o debate e decidir planos'
            : id === 'escola'
              ? '🏫 Escola Hryz · converse com Prof. Henrique (Reforço) e escreva na folha da Prova de Física'
              : '🏥 Hospital Hryz · converse com Dr. Gabriel, examine a maca [E] ou faça check-up ❤️'
        );
      }),
      sair: pos => comFade(() => {
        irPara(pos, null);
        sincronizarModoInterior(false);
        npcsIA.aoMudarLocal('cidade');
      }),
      aoMudarLocal: local => npcsIA.aoMudarLocal(local),
      abrirQuadroCasos: () => npcsIA.abrirPainelCasos(),
      abrirProvaFisica: () => npcsIA?.escolaFisica?.abrirFolhaProva(),
      iniciarReforcoFisica: () => npcsIA?.escolaFisica?.iniciarReforco(),
      abrirMateriaEscola: matId => npcsIA?.escolaMaterias?.abrirDesafio(matId),
      abrirPlantaoHospital: () => npcsIA?.hospitalPlantao?.abrirPainel(),
      iniciarConsultaHospital: () => npcsIA?.hospitalPlantao?.iniciarConsulta(),
    },
  });
  npcsIA = new GerenciadorNpcsIA({
    scene,
    base: BASE_BIB,
    interiores,
    motorAudio: motorAudioIA,
    toast: m => mostrarToast(m),
    abrirConfig: () => abrirConfigIA(),
    curarJogador: () => vida.curar(100),
    darPontos: pts => { score += pts; elScore.textContent = `${score} pts`; salvarProgresso(); },
  });
  try {
    await interiores.carregar();
    interiores.atualizarQuadroCrimes(npcsIA.casos, npcsIA.casoAtivoId);
    interiores.atualizarLousaEscola(npcsIA.escolaFisica.obterTemaAtual(), npcsIA.escolaFisica.estadoSalvo, npcsIA.escolaMaterias.statusLousa());
    interiores.atualizarMonitorHospital(npcsIA.hospitalPlantao.obterCasoAtivo(), npcsIA.hospitalPlantao.estadoSalvo);
  } catch (e) { console.warn('interiores não carregaram', e); }
  missao.npcsIA = npcsIA;                                                           // a missão do refém põe o bandido e os policiais para conversar
  npcsIA.carregar().catch(e => console.warn('npcsIA não carregaram', e));

  // ---- Multidão: o que assusta os pedestres e o que eles enxergam (jogo/multidao.js)
  const assustar = (x, z, raio, forca = 1) => { if (jogador.y < 40) cidade.multidao?.povo.perigo(x, z, raio, forca); };
  const _carrosMov = [], _carrosPar = [], _mundoGente = { jogador: null, carros: _carrosMov, obstaculos: _carrosPar, monstro: null }, _jogGente = { x: 0, z: 0, vel: 0 };
  let _jx = 0, _jz = 0, _jt = 0;
  if (cidade.multidao) cidade.multidao.mundo = () => {
    _carrosMov.length = _carrosPar.length = 0;
    for (const v of veiculos) { if (v.voando || v.obj.position.y > 3 || Math.hypot(v.x - jogador.x, v.z - jogador.z) > 110) continue; const s = v.vel || 0, r = v.raio || 2; if (Math.abs(s) > 1) _carrosMov.push({ x: v.x, z: v.z, vx: Math.sin(v.ry) * s, vz: Math.cos(v.ry) * s, r }); _carrosPar.push({ x: v.x, z: v.z, r: r * 0.62 }); }
    const ag = performance.now() / 1000, dj = Math.max(0.008, ag - _jt); _jogGente.vel += (Math.min(12, Math.hypot(jogador.x - _jx, jogador.z - _jz) / dj) - _jogGente.vel) * 0.3; _jx = _jogGente.x = jogador.x; _jz = _jogGente.z = jogador.z; _jt = ag;
    _mundoGente.jogador = !jogador.veiculo && jogador.y < 2.5 ? _jogGente : null;
    _mundoGente.monstro = trexState.inst && trexState.estado !== 'morto' && trexState.inst.grupo.visible ? trexState.inst.grupo.position : null;
    return _mundoGente;
  };
  const _tiroNaGente = (de, ponto, golpes) => { const g = cidade.multidao?.povo, n = g?.noSegmento(de, ponto, 0.32, Math.hypot(de.x - jogador.x, de.z - jogador.z)); if (n) g.atingir(n, golpes, jogador.x, jogador.z); };
  const _explosao = efeitos.explosao.bind(efeitos); efeitos.explosao = p => { _explosao(p); assustar(p.x, p.z, 48, 2); };
  let _deSniper = null;
  armas.aoDisparoSniper = d => { _deSniper = d.origem.clone(); assustar(jogador.x, jogador.z, 55); balacam.disparar(d); };
  armas.aoAtirar = (ponto, id, obj) => { assustar(jogador.x, jogador.z, 42); _tiroNaGente(camera.position, ponto, 1); missao.aoTiroComum(ponto, id); try { historia.aoTiro(ponto); } catch (_) {} danoPorTiro(obj, ponto, id); };

  // ---- Poderes do Kael (rajada vermelha de uma mão, super força, super pulo)
  let tremor = 0;
  const ehKael = () => !usandoPersLeve && persAtual?.def?.id === 'kael';
  poderes = new PoderesKael({ scene, camera, efeitos, som, jogo: {
    jogador: () => jogador, inst: () => persAtual?.inst, veiculos: () => veiculos, cidade,
    alvosExtra: () => (trexState.inst && trexState.estado !== 'morto' ? [trexState.inst.grupo] : []),
    danoTrex: n => danoTrex(n), toast: m => mostrarToast(m), tremer: k => { tremor = Math.max(tremor, k); },
    virar: ry => { jogador.ry = ry; persAtual.inst.obj.rotation.y = ry; }, camYaw: () => camYaw,
    perigo: (x, z, raio, forca) => assustar(x, z, raio, forca), colisao: (x, z, r, y) => resolverColisoes(x, z, r, y), chao: (x, z) => chaoComTelhado(x, z, 1e9),
  } });
  ativarPoderes = () => {
    poderes.ativo = ehKael();
    document.body.classList.toggle('pers-kael', poderes.ativo);
    if (poderes.ativo) mostrarToast('Kael: F rajada ✋ · T levanta/arremessa carro 💪 · segure Espaço para o super pulo');
  };
  ativarPoderes();
  $('touch-rajada').onclick = () => poderes.rajada();
  $('touch-forca').onclick = () => poderes.forca();

  vidaCao = new VidaCachorro({
    scene, som, efeitos, mostrarToast,
    darPontos: pts => { score += pts; elScore.textContent = `${score} pts`; salvarProgresso(); },
    resolverColisoes, alturaChao, baloesEl: $('baloes'),
  });
  ativarVidaCao = () => {
    const on = ehCao();
    if (on && armas.ativa) armas.equipar(null);
    vidaCao.definirAtivo(on, persAtual?.def?.nome || '');
    atualizarHudArma();
  };
  ativarVidaCao();
  $('touch-faro').onclick = () => { som.desbloquear(); vidaCao.alternarFaro(); };
  $('touch-xixi').onclick = () => { som.desbloquear(); vidaCao.fazerXixiLivre(jogador, persAtual?.inst); };

  // ---- Campanha: estrelas e recordes de cada fase (jogo/campanha.js)
  const campanha = new ArmazemCampanha((() => { try { return localStorage; } catch (_) { return null; } })());
  let telaCampanha = null;        // criada junto com a sala (precisa das miniaturas)
  let jatoMouse = false, jatoToque = false;
  /** uma fase terminou: grava as estrelas e mostra o resultado. r: { id, tempo?, criterios?: [{ok}] | [bool] } */
  function registrarConclusao(r) {
    const fc = faseCampanha(r.id); if (!fc || fc.livre) return;
    const crit = r.criterios ? r.criterios.map(c => (typeof c === 'object' ? !!c.ok : !!c)) : criteriosPorTempo(fc, r.tempo || 0);
    const res = campanha.registrar(fc.id, crit, r.tempo ?? null);
    const persId = persAtual?.def?.id;
    telaCampanha?.resultado({ id: fc.id, estrelas: res.estrelas, criterios: fc.criterios.map((texto, i) => ({ texto, ok: crit[i] })), tempo: r.tempo ?? null, novoRecorde: res.novoRecorde, melhorTempo: res.melhorTempo }, {
      deNovo: () => { if (persId === 'policial') { missao.desativar(); missao.iniciar(false); } else { fases.iniciar(persId); atualizarHudArma(); } },
    });
  }
  /** etapas da campanha longa do astronauta: cada uma vale uma estrela */
  function marcarEtapaAstronauta(i) {
    if (campanha.marcar('astronauta', i)) mostrarToast(`⭐ Campanha: ${faseCampanha('astronauta').criterios[i]}!`);
  }

  const fases = new GerenciadorFases({
    scene,
    lua,
    som,
    toast: mostrarToast,
    onConcluir: r => registrarConclusao(r),
    onPontos: pts => {
      score += pts;
      elScore.textContent = `${score} pts`;
      salvarProgresso();
    },
  });
  /** corredor de energia da corrida (rivais e fantasma): silhueta pintada de uma cor só, com brilho próprio */
  let promCorredorEnergia = null;
  async function criarCorredorEnergia(cor, opacidade = 1) {
    promCorredorEnergia = promCorredorEnergia || Corredor.carregar(`${BASE_BIB}/personagens/corredor/corredor.glb`);
    const inst = (await promCorredorEnergia).clonar();
    const mat = new THREE.MeshLambertMaterial({ color: cor, emissive: cor, emissiveIntensity: 0.45, transparent: opacidade < 1, opacity: opacidade, depthWrite: opacidade >= 1 });
    inst.obj.traverse(m => { if (m.isMesh) { m.material = mat; m.castShadow = false; m.frustumCulled = false; } });
    return inst;
  }
  fases.configurarFases({
    criarCorredor: criarCorredorEnergia, tremer: k => { tremor = Math.max(tremor, k); },
    armazem: (() => { try { return localStorage; } catch (_) { return null; } })(),
    aPe: () => sairSemAnimar(), irPara: pos => { sairSemAnimar(); irPara(pos, null); },
    trex: () => trexState, garantirTrex: () => garantirTrex(false), selva: SELVA_INFO,
    ferir: (n, motivo) => { const v = jogador.veiculo; if (v) { v.dano?.(n * 1.4, new THREE.Vector3(v.x, 1.2, v.z)); vida.dano(n * 0.4, motivo); } else vida.dano(n, motivo); },
    empurrar: (dx, dz, vy) => { if (jogador.veiculo) { jogador.veiculo.vel *= 0.4; return; } const r = resolverColisoes(jogador.x + dx, jogador.z + dz, 0.45); jogador.x = r.x; jogador.z = r.z; jogador.vy = vy; jogador.noChao = false; jogador.yPico = jogador.y; },
    efeito: (tipo, p, v, vidaE, tam) => efeitos.emitir(tipo, p, v, vidaE, tam, 1.4),
    veiculo: id => veiculos.find(v => v.id === id), colisores: cidade.colisores, reindexar: () => cidade.reindexarColisores(),
    marcarEstrela: i => { if (campanha.marcar('explorador', i)) mostrarToast(`⭐ Estrela ${i + 1} da campanha!`); },
  });
  fases.prepararObra();
  const ctrlMaquina = new ControleMaquina({ som });
  fases.configurarBombeiro({ base: BASE_BIB, npcsIA: () => npcsIA, colisores: cidade.colisores, reindexar: () => cidade.reindexarColisores() });

  supMarte = new SuperficieMarte({
    scene,
    camera,
    base: BASE_BIB,
    toast: mostrarToast,
    somMudo: () => som.mudo,
    onPontos: pts => {
      score += pts;
      elScore.textContent = `${score} pts`;
      salvarProgresso();
    },
    aoRegistrarRover: rv => {
      rv.vaga = { x: rv.x, z: rv.z, ry: rv.ry };
      danoVeiculo(rv, efeitos, { aoExplodir: () => {} });
      rv.aoVoltar = () => {
        if (jogador.veiculo === rv) return false;
        colocarVeiculo(rv, rv.vaga.x, rv.vaga.z, rv.vaga.ry);
        return true;
      };
      if (!veiculos.some(v => v.id === rv.id)) veiculos.push(rv);
    },
    definirVisibilidadeJogador: vis => {
      if (persAtual?.inst?.obj && !jogador.veiculo) persAtual.inst.obj.visible = vis;
    },
    aoPrepararGuerreiro: async () => {
      const ig = PERSONAGENS_DEF.findIndex(d => d.id === 'guerreiro_marte');
      if (ig >= 0 && persAtual?.def?.id !== 'guerreiro_marte') {
        await carregarPersonagem(ig);
        const emPouso = supMarte.ativa && ['descida', 'cutscene_traje'].includes(supMarte.estado);
        if (persAtual?.inst?.obj) persAtual.inst.obj.visible = !emPouso;
      }
    },
    aoPousarNoSolo: async ({ x, y, z, ry }) => {
      jogador.veiculo = null;
      const ig = PERSONAGENS_DEF.findIndex(d => d.id === 'guerreiro_marte');
      if (ig >= 0 && persAtual?.def?.id !== 'guerreiro_marte') {
        await carregarPersonagem(ig);
      }
      jogador.x = x; jogador.y = y; jogador.z = z;
      jogador.vy = 0; jogador.noChao = true; jogador.yPico = y;
      jogador.ry = ry; camYaw = ry; camPitch = 0.22;
      if (persAtual?.inst?.obj) {
        persAtual.inst.obj.position.set(x, y, z);
        persAtual.inst.obj.rotation.y = ry;
        persAtual.inst.obj.visible = true;
      }
      armas.pegar('fuzil_plasma');
      if (armas.estado.fuzil_plasma) armas.estado.fuzil_plasma.municao = 40;
      armas.reserva.fuzil_plasma = Math.max(armas.reserva.fuzil_plasma || 0, 200);
      armas.equipar('fuzil_plasma');
      atualizarHudArma();
      travado = false; snapCam = true;
      atualizarHudModo();
    },
    aoSairParaSala: () => entrarSala(),
  });

  marte = new MissaoMarte({
    scene,
    camera,
    lua,
    base: BASE_BIB,
    toast: mostrarToast,
    aoSairParaSala: () => entrarSala(),
    aoEntrarExosferaMarte: () => irParaMarteExosfera(),
    definirVisibilidadeJogador: vis => {
      if (persAtual?.inst?.obj && !jogador.veiculo) persAtual.inst.obj.visible = vis;
    },
  });

  // ---- Condomínio Vista HRYZ: portaria, elevador, apartamento 52 e o síndico que acompanha a polícia (condominio.js)
  const condominio = new Condominio({ scene, camera, jogador, som, toast: mostrarToast, irPara, comFade, noVeiculo: () => !!jogador.veiculo, ehPolicia: () => persAtual?.def?.id === 'policial' });
  /** cômodo de verdade em que o jogador está: casa, portaria ou andar do condomínio (ou null) */
  const comodoEm = (x, z, y) => { if (jogador.veiculo || lua.ativa || supMarte.ativa || y > 4) return null; const c = condominio.zona; if (x > c.minX && x < c.maxX && z > c.minZ - 0.2 && z < c.maxZ + 0.2) return c; return cidade.moradias.zona(x, z); };
  const _colCam = [];
  /** câmera sem atravessar parede: devolve quanto (0..1) dá para se afastar do foco até a posição desejada */
  function folgaCamera(fx, fy, fz, x, y, z) {
    const pl = jogador.plataforma, cs = pl ? (pl.obst || []) : cidade.consultarColisores((fx + x) / 2, (fz + z) / 2, 12, _colCam); const dx = x - fx, dy = y - fy, dz = z - fz; let k = 1;
    const tetos = pl ? [] : cidade.moradias.varandas(fx, fz);                      // telhadinhos: só a câmera bate neles
    for (const b of tetos.length ? [...cs, ...tetos] : cs) {
      if ((b.maxY ?? 99) < fy - 0.2) continue; const m = 0.18; let a = 0, e = 1;                                     // segmento contra a caixa (com folga)
      for (const [o, d, lo, hi] of [[fx, dx, b.minX - m, b.maxX + m], [fz, dz, b.minZ - m, b.maxZ + m], [fy, dy, b.minY ?? -9, (b.maxY ?? 99) + 0.1]]) { if (Math.abs(d) < 1e-6) { if (o < lo || o > hi) { a = 2; break; } continue; } let t0 = (lo - o) / d, t1 = (hi - o) / d; if (t0 > t1) { const t = t0; t0 = t1; t1 = t; } a = Math.max(a, t0); e = Math.min(e, t1); }
      if (a < e && a > 0.001 && a < k) k = a; }
    return Math.max(0.12, k);
  }

  // ---- História do portal: arma de portais em Marte → buraco de minhoca → lado escuro da Lua → monstro → volta (historia_portal.js)
  const historia = new HistoriaPortal({
    scene, camera, base: BASE_BIB, toast: mostrarToast, som, jogador, vida, supMarte, lua,
    origemMarte: ORIGEM_MARTE_SOLO, origemLua: ORIGEM_LUA,
    pers: () => persAtual?.inst?.obj,
    tocarAcao: (nome, o = {}) => tocarAcao(nome, 0.2, o),
    travar: v => { travado = v; if (v) { sairMira(); armas.gatilho(false); setPrompt(''); } snapCam = true; },
    definirCam: (yaw, pitch) => { camYaw = yaw; camPitch = pitch; snapCam = true; },
    alturaChao: (x, z) => alturaChao(x, z),
    colidir: (x, z, r) => (supMarte.ativa ? supMarte.colidir(x, z, r) : lua.colidir(x, z, r)),
    guardarArmas: () => { armas.equipar(null); atualizarHudArma(); },
    irLadoEscuro: (x, z, ry) => irLadoEscuro(x, z, ry),
    voltarMarte: (x, z, ry) => voltarMarteDoPortal(x, z, ry),
  });
  historia.aoFim = () => marcarEtapaAstronauta(2);                   // campanha: voltou do lado escuro com o Musgão
  supMarte.aoTerraformado = () => marcarEtapaAstronauta(1);          // campanha: Marte 100% terraformado
  let _marcouPouso = false;
  /** buraco de minhoca: Marte → lado escuro da Lua (mesmo terreno lunar, longe da base, sem Sol e com névoa preta) */
  async function irLadoEscuro(x, z, ry) {
    await lua.carregar();
    if (jogador.veiculo) sairSemAnimar();
    ambienteLua(true);
    if (persAtual?.def?.id !== 'astronauta') { const i = PERSONAGENS_DEF.findIndex(d => d.id === 'astronauta'); if (i >= 0) await carregarPersonagem(i); }
    armas.equipar(null); atualizarHudArma();
    scene.background = new THREE.Color(0x020308); scene.fog = new THREE.FogExp2(0x020308, 0.022);
    hemi.color.setHex(0x26304a); hemi.groundColor.setHex(0x0b0c10); hemi.intensity = 0.42;
    sun.color.setHex(0x9fb2e0); sun.intensity = 0.16; fillSun.intensity = 0;
    renderer.toneMappingExposure = 1.05;
    jogador.x = x; jogador.z = z; jogador.ry = ry; jogador.y = alturaChao(x, z) ?? 0; jogador.vy = 0; jogador.noChao = true; jogador.yPico = jogador.y;
    camYaw = ry; camPitch = 0.2; snapCam = true;
    if (persAtual?.inst?.obj) { persAtual.inst.obj.visible = true; persAtual.inst.obj.position.set(jogador.x, jogador.y, jogador.z); }
    atualizarHudModo();
  }
  /** portal estável: lado escuro da Lua → solo de Marte (já explorado) */
  async function voltarMarteDoPortal(x, z, ry) {
    await supMarte.carregar();
    ambienteMarteSolo(true);                                                        // (sai da Lua, volta a luz e o céu de Marte)
    supMarte.ativa = true; supMarte.raiz.visible = true; supMarte.estado = 'explorando';
    document.body.classList.add('modo-superficie-marte'); document.body.classList.remove('em-descida-marte', 'modo-lua');
    supMarte.elHudDescida?.classList.add('oculto'); supMarte.elHudTerra?.classList.remove('oculto');
    if (supMarte.roverInfo) supMarte.roverInfo.obj.visible = true;
    if (persAtual?.def?.id !== 'astronauta') { const i = PERSONAGENS_DEF.findIndex(d => d.id === 'astronauta'); if (i >= 0) await carregarPersonagem(i); }
    jogador.veiculo = null; jogador.x = x; jogador.z = z; jogador.ry = ry; jogador.y = supMarte.altura(x, z); jogador.vy = 0; jogador.noChao = true; jogador.yPico = jogador.y;
    camYaw = ry; camPitch = 0.22; snapCam = true;
    if (persAtual?.inst?.obj) { persAtual.inst.obj.visible = true; persAtual.inst.obj.position.set(jogador.x, jogador.y, jogador.z); }
    atualizarHudModo();
  }

  armas.aoSemMunicao = id => mostrarToast(id === 'sniper' ? 'Sniper sem balas! Compre na Loja de Munição ($ no minimapa).' : 'Sem munição de reserva: compre na Loja ($ no minimapa).');
  const missaoEmCurso = () => ['ativa', 'percebeu', 'falha', 'vitoria'].includes(missao.estado);
  function interacaoAtual() {
    if (modo !== 'jogo' || travado || balacam.ativa || marte.ativa || supMarte.estado === 'descida' || supMarte.estado === 'cutscene_traje') return null;
    if (ehCao()) { const ic = vidaCao.interacao(jogador, persAtual?.inst); if (ic) return ic; }
    const jx = jogador.veiculo ? jogador.veiculo.x : jogador.x;
    const jz = jogador.veiculo ? jogador.veiculo.z : jogador.z;
    const iHist = historia.interacao(jx, jz, !!jogador.veiculo);
    if (iHist) return iHist;
    if (supMarte.ativa) {
      const iSup = supMarte.obterInteracao(jx, jz, !!jogador.veiculo);
      if (iSup) return iSup;
      return null;
    }
    const iMarte = marte.interacaoLua(jx, jz);
    if (iMarte) {
      if (!fases.prontoParaMarteLua()) {
        return {
          texto: `[E] 🔒 Nave Marte (falta: ${fases.faltaNaLua()})`,
          fazer: () => mostrarToast('🔒 Termine a missão lunar antes de partir para Marte: colete os 4 cristais 💎, ative os 2 sensores 📡 e finque a bandeira 🚩.'),
        };
      }
      return {
        texto: iMarte.texto,
        fazer: () => { fases._progresso?.('marte', 1); iMarte.fazer(); },
      };
    }
    const iFase = fases.obterInteracao(jx, jz, !!jogador.veiculo);
    if (iFase) return iFase;
    return interiores.interacao() || condominio.interacao() || loja.interacao() || missao.interacao() || interacaoFoguete();
  }
  function interacaoFoguete() {
    if (jogador.veiculo || lua.cineAtiva || !lua.perto(jogador.x, jogador.z, lua.ativa)) return null;
    if (!lua.ativa && !lua.fogTerra()) return null;
    if (lua.ativa) return { texto: '[E] 🚀 Voltar para a Sala de Fases', fazer: () => entrarSala() };
    if (persAtual?.def?.id !== 'astronauta') {
      return { texto: '[E] 🌙 Missão na Lua (exclusiva do Astronauta · P)', fazer: () => mostrarToast('👩‍🚀 A Missão na Lua é exclusiva do Astronauta! Volte à Sala de Fases (P) para jogar na Lua.') };
    }
    if (!fases.prontoParaDecolarTerra()) {
      return {
        texto: '[E] ⚠️ Preparar Foguete (2 células 🔋 + Terminal 🖥️)',
        fazer: () => mostrarToast('⚠️ Complete a missão rápida na Terra antes de decolar: pegue as 2 células criogênicas (🔋) e ative o Terminal (🖥️) ao lado!'),
      };
    }
    return {
      texto: '[E] 🚀 Embarcar no Foguete HRYZ-1 rumo à Lua',
      fazer: () => { fases._progresso?.('embarcar_lua', 1); viajar('lua'); },
    };
  }
  // ambiente da Lua: céu preto, sem névoa, sol branco e rasante, só a luz que volta do chão (regolito)
  let camFarTerra = null;
  const escondidosNaLua = [];
  const escondidosEmMarte = [];

  function ambienteMarteSolo(on) {
    if (on && lua.ativa) ambienteLua(false);
    rainLines.visible = !on && !lua.ativa && ehChuva;
    if (!on) supMarte.encerrar();
    if (on) {
      fases.limpar();
      const manter = new Set([
        supMarte.raiz, supMarte.roverInfo?.obj, supMarte.jatosJetpack,
        ...Object.values(armas.modelos).map(m => m.raiz), armas.clarao,
        sun, sun.target, hemi, fillSun, persAtual?.inst?.obj, camera,
      ]);
      for (const o of scene.children) {
        if (o.visible && !manter.has(o) && !o.isLight) {
          o.visible = false;
          escondidosEmMarte.push(o);
        }
      }
      camFarTerra = camFarTerra || camera.far;
      camera.far = 22000;
      camera.near = 0.35;
      camera.updateProjectionMatrix();
      ceu.mesh.visible = false;
      scene.background = new THREE.Color(0xc88d67);
      scene.fog = supMarte.fogMarte;
      scene.environment = null;
      hemi.color.setHex(0xd68c62); hemi.groundColor.setHex(0x6b351e); hemi.intensity = 0.88;
      sun.color.setHex(0xffdfbe); sun.intensity = qualAtual.pbr ? 3.1 : 2.5;
      fillSun.color.setHex(0xf4b183); fillSun.intensity = 0.65; fillSun.position.set(85, 62, 120);
      renderer.toneMappingExposure = 1.08;
      sun.shadow.bias = -0.0012; sun.shadow.normalBias = 0.11;
      for (const el of [elMinimap.parentElement, $('hud-alvo-box')]) if (el) el.style.display = 'none';
    } else {
      for (const o of escondidosEmMarte) o.visible = true;
      escondidosEmMarte.length = 0;
      if (persAtual?.def?.id === 'guerreiro_marte') {
        const ia = PERSONAGENS_DEF.findIndex(d => d.id === 'astronauta');
        if (ia >= 0) carregarPersonagem(ia);
        armas.equipar(null);
        atualizarHudArma();
      }
      fillSun.position.set(85, 52, -75);
      if (camFarTerra) { camera.far = camFarTerra; camera.near = 0.4; camera.updateProjectionMatrix(); }
      sun.shadow.bias = -0.00045; sun.shadow.normalBias = 0.045;
      ceu.mesh.visible = true;
      for (const el of [elMinimap.parentElement, $('hud-alvo-box')]) if (el) el.style.display = '';
      aplicarClima();
    }
    snapCam = true;
  }

  async function irParaMarteExosfera() {
    mostrarToast('🪐 Carregando Exosfera, Montanhas NASA e Superfície de Marte…');
    sairSemAnimar();
    if (mira.ativa) sairMira();
    marte.encerrar();
    if (persAtual?.def?.id !== 'astronauta') {
      const i = PERSONAGENS_DEF.findIndex(d => d.id === 'astronauta');
      if (i >= 0) await carregarPersonagem(i);
    }
    await supMarte.carregar(txt => mostrarToast(`🪐 ${txt}`));
    ambienteMarteSolo(true);
    await supMarte.iniciarEntradaExosfera();
  }

  function ambienteLua(on) {
    if (on && supMarte?.ativa) ambienteMarteSolo(false);
    lua.ativa = on;
    document.body.classList.toggle('modo-lua', on);
    rainLines.visible = !on && ehChuva;
    if (!on) marte.encerrar();
    if (on) {
      const manter = new Set([lua.raiz, fases.grupo, marte.raiz, sun, sun.target, hemi, fillSun, persAtual.inst.obj, camera]);
      for (const o of scene.children) if (o.visible && !manter.has(o) && !o.isLight && !o.isPoints) { o.visible = false; escondidosNaLua.push(o); }
    } else { for (const o of escondidosNaLua) o.visible = true; escondidosNaLua.length = 0; }
    if (on) {
      camFarTerra = camera.far; camera.far = 9000; camera.updateProjectionMatrix();
      ceu.mesh.visible = false; scene.background = new THREE.Color(0x000000); scene.fog = null; scene.environment = null;
      hemi.color.setHex(0x1a1d24); hemi.groundColor.setHex(0x6d6a66); hemi.intensity = 0.55;
      sun.color.setHex(0xfffaf2); sun.intensity = qualAtual.pbr ? 3.2 : 2.5;
      fillSun.intensity = 0;
      renderer.toneMappingExposure = 1.12; sun.shadow.bias = -0.0015; sun.shadow.normalBias = 0.12;
      for (const el of [elMinimap.parentElement, $('hud-alvo-box')]) if (el) el.style.display = 'none';
    } else {
      if (camFarTerra) { camera.far = camFarTerra; camera.updateProjectionMatrix(); }
      sun.shadow.bias = -0.00045; sun.shadow.normalBias = 0.045;
      ceu.mesh.visible = true; for (const el of [elMinimap.parentElement, $('hud-alvo-box')]) if (el) el.style.display = ''; aplicarClima();
    }
    snapCam = true;
  }
  /** atalho direto para a Lua (testes / replay) */
  async function irParaLua() {
    mostrarToast('🌙 Preparando a Fase Lunar e a Nave Marte…');
    await fecharMarteParaLua();
    await lua.carregar();
    await marte.carregar();
    if (persAtual.def.id !== 'astronauta') { const i = PERSONAGENS_DEF.findIndex(d => d.id === 'astronauta'); if (i >= 0) await carregarPersonagem(i); }
    ambienteLua(true);
    const p = lua.peEscada(true);
    jogador.veiculo = null;
    // Posiciona o astronauta fora da sombra das pernas do HRYZ-1, olhando direto p/ a Nave Marte na Plataforma Lunar,
    // com a câmera ATRÁS dos ombros (camYaw === jogador.ry)!
    jogador.x = p.x + 2.6;
    jogador.z = p.z + 1.8;
    jogador.ry = 1.15;
    camYaw = 1.15;
    camPitch = 0.24;
    jogador.y = alturaChao(jogador.x, jogador.z);
    jogador.vy = 0; jogador.noChao = true; jogador.yPico = jogador.y;
    persAtual.inst.obj.visible = true; snapCam = true; atualizarHudModo();
    lua.fogLua()?.escotilha(1);
    fases.iniciar('astronauta');
    mostrarToast('🌙 Fase Lunar! Colete os cristais 💎, ative os sensores 📡 e finque a bandeira 🚩 para liberar a Nave Marte.');
  }
  /** fecha tudo de Marte (missão espacial, descida, vídeo do traje) e garante o astronauta visível */
  async function fecharMarteParaLua() {
    if (marte.ativa || marte.estado !== 'inativa') marte.encerrar();
    if (supMarte.ativa) ambienteMarteSolo(false);
    try { supMarte.elVideoPouso?.pause(); } catch {}
    supMarte.elCinePouso?.classList.add('oculto');
    document.body.classList.remove('modo-superficie-marte', 'em-descida-marte', 'modo-marte');
    if (persAtual?.def?.id !== 'astronauta') { const i = PERSONAGENS_DEF.findIndex(d => d.id === 'astronauta'); if (i >= 0) await carregarPersonagem(i); }
  }
  async function viajar(destino) {
    if (lua.cineAtiva) return;
    await fecharMarteParaLua();
    if (destino === 'lua' && persAtual?.def?.id !== 'astronauta') {
      mostrarToast('👩‍🚀 A Missão na Lua é exclusiva do Astronauta! Volte à Sala de Fases (P).');
      return;
    }
    if (destino === 'lua') {
      mostrarToast('🌙 Preparando a Lua e a Nave Espacial Marte…');
      await lua.carregar();
      await marte.carregar();
    }
    if (mira.ativa) sairMira();
    travado = true; persAtual.inst.obj.visible = false;
    lua.embarcar(destino, d => {
      ambienteLua(d === 'lua');
      const p = lua.peEscada(d === 'lua');
      jogador.x = d === 'lua' ? p.x + 2.6 : p.x;
      jogador.z = d === 'lua' ? p.z + 1.8 : p.z;
      jogador.y = alturaChao(jogador.x, jogador.z) ?? CALCADA;
      jogador.vy = 0; jogador.noChao = true;
    }, d => {
      const p = lua.peEscada(d === 'lua');
      if (d === 'lua') {
        jogador.x = p.x + 2.6; jogador.z = p.z + 1.8;
        jogador.ry = 1.15; camYaw = 1.15; camPitch = 0.24;
      } else {
        jogador.x = p.x; jogador.z = p.z;
        jogador.ry = p.ang; camYaw = p.ang;
      }
      jogador.y = alturaChao(jogador.x, jogador.z) ?? CALCADA; jogador.yPico = jogador.y;
      persAtual.inst.obj.visible = true; travado = false; snapCam = true;
      if (d === 'lua') fases.iniciar('astronauta');
      mostrarToast(d === 'lua' ? '🌙 Você pousou na Lua! Colete os cristais 💎, ative os sensores 📡 e finque a bandeira 🚩 para liberar a Nave Marte.' : '🏙️ De volta a Hryz City');
    });
  }

  // progresso salvo no aparelho: os pontos voltam na próxima vez que o jogo abrir
  const CHAVE_PROG = 'hryz_progresso_v1';
  function salvarProgresso() { try { localStorage.setItem(CHAVE_PROG, JSON.stringify({ score })); } catch (_) {} }
  let score = 0;
  try { const pg = JSON.parse(localStorage.getItem('hryz_progresso_v1') || 'null'); if (pg && Number.isFinite(pg.score)) { score = Math.max(0, pg.score | 0); } } catch (_) {}
  elScore.textContent = `${score} pts`;
  let maxVelKmh = 0;

  // ---- Trânsito da rodovia e pedestres x jogador: os carros freiam para quem está na faixa, batem de verdade e atropelam
  const _obs = [];
  function obstaculosTransito() {
    _obs.length = 0;
    const v = jogador.veiculo;
    if (v) _obs.push({ x: v.x, z: v.z, r: v.raio * 0.6 });
    else if (jogador.y < 2.5) _obs.push({ x: jogador.x, z: jogador.z, r: 0.4 });
    for (const o of veiculos) if (o !== v && !o.voando && o.obj.visible && Math.abs(o.x - cidade.mapaInfo.RX) < 20) _obs.push({ x: o.x, z: o.z, r: o.raio * 0.6 });
    return _obs;
  }
  let buzinaT = 0;
  function interagirTransito(dt) {
    const v = jogador.veiculo, R_TRAF = 2.0;
    buzinaT -= dt;
    for (const c of cidade.trafego || []) {
      if (!c.o.visible) continue;
      const cx = c.x, cz = c.o.position.z;
      if (c.buzina && buzinaT <= 0 && Math.hypot(cx - (v ? v.x : jogador.x), cz - (v ? v.z : jogador.z)) < 22) { som.tocarBeep?.(392, 0.22, 0.05); setTimeout(() => som.tocarBeep?.(392, 0.3, 0.05), 260); buzinaT = 2.5; }
      if (v) {
        const dx = v.x - cx, dz = v.z - cz, d = Math.hypot(dx, dz), min = v.raio * 0.62 + R_TRAF * 0.8;
        if (d >= min || d < 1e-3) continue;
        const nx = dx / d, nz = dz / d;
        v.x = cx + nx * min; v.z = cz + nz * min; v.obj.position.x = v.x; v.obj.position.z = v.z;
        // velocidade relativa ao longo da normal (o carro do trânsito anda em z)
        const rel = Math.sin(v.ry) * v.vel * nx + (Math.cos(v.ry) * v.vel - c.sent * c.va) * nz;
        const imp = Math.max(0, -rel);
        c.tBatida = Math.max(0, (c.tBatida || 0) - dt);
        if (imp > 4 && c.tBatida <= 0) {                                         // batida de verdade (uma por encontro, não a cada quadro encostado)
          v.dano?.(imp * 1.6); if (imp > 9) vida.dano((imp - 9) * 1.4, 'batida'); som.tocarBeep?.(90, 0.12, 0.25); tremor = Math.max(tremor, Math.min(0.5, imp * 0.03));
          v.vel *= -0.3; c.tBatida = 0.8; c.parado = 6;
        } else { if (rel < 0) v.vel *= 0.5; c.parado = Math.max(c.parado, 1.5); }    // encostado: empurra sem bater de novo
        c.va = 0;
      } else if (jogador.y < 2.5) {
        const dx = jogador.x - cx, dz = jogador.z - cz, d = Math.hypot(dx, dz), min = R_TRAF * 0.75 + 0.35;
        if (d >= min || d < 1e-3) continue;
        jogador.x = cx + dx / d * min; jogador.z = cz + dz / d * min;
        if (c.va > 5) { vida.dano(Math.min(60, c.va * 2.2), 'atropelado'); jogador.vy = 5; jogador.noChao = false; jogador.yPico = jogador.y; c.parado = 4; }
      }
    }
    // atropelar pedestres: acima de ~18 km/h o pedestre cai (volta depois de 30 s, como na rajada)
    if (v && Math.abs(v.vel) > 5 && cidade.npcs) {
      for (const n of cidade.npcs) {
        if (n.morto || !n.p.obj.visible) continue;
        const p = n.p.obj.position, d = Math.hypot(p.x - v.x, p.z - v.z);
        if (d < v.raio * 0.72 + 0.35) { cidade.atingirNpc(n, 2); v.vel *= 0.9; som.tocarBeep?.(140, 0.1, 0.2); }
      }
    }
  }

  // ponto livre mais próximo (nada de nascer dentro de um carro, poste ou parede): espiral de 0,8 m em 0,8 m até 12 m
  function lugarLivre(x, z, r) {
    const livre = (px, pz) => {
      const c = resolverColisoes(px, pz, r); if (Math.hypot(c.x - px, c.z - pz) > 1e-3) return false;
      return !veiculos.some(o => !o.voando && o.obj.visible && Math.hypot(o.x - px, o.z - pz) < o.raio * 0.78 + r + 0.1);
    };
    if (livre(x, z)) return [x, z];
    for (let raio = 0.8; raio <= 12; raio += 0.8)
      for (let k = 0, n = Math.ceil(raio * 8); k < n; k++) { const a = k / n * Math.PI * 2, px = x + Math.cos(a) * raio, pz = z + Math.sin(a) * raio; if (livre(px, pz)) return [px, pz]; }
    return [x, z];
  }

  // ---- Colisão círculo vs AABB com deslizamento suave
  function resolverColisoes(x, z, raio, y = -1e9) {
    if (supMarte?.ativa) return supMarte.colidir(x, z, raio);
    if (lua.ativa) {
      const c = lua.colidir(x, z, raio);
      const m = marte.colidirLua(c.x, c.z, raio);
      return { x: m.x, z: m.z, bateu: false };
    }
    ({ x, z } = lua.colidirPad(x, z, raio));
    let nx = Math.max(-90, Math.min(640, x));
    let nz = Math.max(-220, Math.min(680, z));
    let bateu = false;
    const candidatos = cidade.consultarColisores(nx, nz, raio + 1.5);
    for (let i = 0; i < candidatos.length; i++) {
      const b = candidatos[i];
      if (b.maxY !== undefined && b.maxY <= y + 0.3) continue;                    // por cima do telhado (super pulo): não bate
      const cx = Math.max(b.minX, Math.min(nx, b.maxX));
      const cz = Math.max(b.minZ, Math.min(nz, b.maxZ));
      const dx = nx - cx, dz = nz - cz;
      const d2 = dx * dx + dz * dz;
      if (d2 < raio * raio) {
        bateu = true;
        if (d2 > 1e-6) {
          const d = Math.sqrt(d2);
          nx = cx + (dx / d) * raio;
          nz = cz + (dz / d) * raio;
        } else {
          const dL = nx - b.minX, dR = b.maxX - nx, dT = nz - b.minZ, dB = b.maxZ - nz;
          const m = Math.min(dL, dR, dT, dB);
          if (m === dL) nx = b.minX - raio;
          else if (m === dR) nx = b.maxX + raio;
          else if (m === dT) nz = b.minZ - raio;
          else nz = b.maxZ + raio;
        }
      }
    }
    return { x: nx, z: nz, bateu };
  }

  // ---- Forma real do veículo: uma fila de círculos da largura do carro, do para-choque da frente ao de trás.
  // (Antes era um círculo só, do tamanho do comprimento: de lado o carro batia a 1 m da parede.)
  const _fmM = new THREE.Matrix4(), _fmL = new THREE.Matrix4(), _fmB = new THREE.Box3(), _fmT = new THREE.Box3();
  function formaVeic(v) {
    if (v.contorno) return v.contorno;
    v.obj.updateWorldMatrix(true, true); _fmM.copy(v.obj.matrixWorld).invert(); _fmT.makeEmpty();
    v.obj.traverse(m => {
      if (!m.isMesh || !m.geometry?.attributes?.position || /sombra|farol|feixe|luz|brilho/i.test(m.name)) return;
      const mt = [].concat(m.material)[0]; if (mt?.transparent && mt.depthWrite === false) return;
      if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
      _fmT.union(_fmB.copy(m.geometry.boundingBox).applyMatrix4(_fmL.multiplyMatrices(_fmM, m.matrixWorld)));
    });
    const vazio = _fmT.isEmpty(), larg = vazio ? 1 : Math.max(-_fmT.min.x, _fmT.max.x) * 0.95, comp = vazio ? v.raio : (_fmT.max.z - _fmT.min.z) / 2 * 0.98, meio = vazio || v.maquina ? 0 : (_fmT.max.z + _fmT.min.z) / 2;
    const L = v.moto ? 0.38 : THREE.MathUtils.clamp(larg, 0.7, 1.75), C = Math.max(L, v.maquina ? Math.min(comp, v.raio) : THREE.MathUtils.clamp(comp, v.raio * 0.7, v.raio * 1.8));
    const n = Math.max(1, Math.ceil((C - L) * 2 / L) + 1), pts = []; for (let i = 0; i < n; i++) pts.push(meio + (n > 1 ? -(C - L) + (C - L) * 2 * i / (n - 1) : 0));
    return (v.contorno = { L, C, meio, pts });
  }
  /** anda (dx, dz) sem atravessar parede; devolve a posição, se encostou e para que lado a parede empurra (nx, nz) */
  /** assenta o veículo no chão da cidade: lê a altura embaixo de cada roda (rua, calçada) e inclina o carro. dt = 0 assenta na hora */
  function assentar(v, dt = 0) {
    if (!v.apoios) { const rd = (v.api?.rodas || []).map(r => [r.pivo?.position.x ?? r.x ?? 0, r.pivo?.position.z ?? r.z ?? 0]), c = v.raio * .65; v.apoios = rd.length >= 4 ? rd : v.moto ? [[0, .69], [0, -.685]] : [[.75, c], [-.75, c], [.75, -c], [-.75, -c]]; }
    const cs = Math.cos(v.ry), sn = Math.sin(v.ry), S = { f: [0, 0, 0], t: [0, 0, 0], e: [0, 0, 0], d: [0, 0, 0] }, zs = v.apoios.map(a => a[1]), zm = (Math.min(...zs) + Math.max(...zs)) / 2;
    for (const [x, z] of v.apoios) { const h = cidade.alturaPiso(v.x + x * cs + z * sn, v.z - x * sn + z * cs); for (const k of [z > zm ? 'f' : 't', x > 0 ? 'e' : 'd']) { S[k][0] += h; S[k][1]++; S[k][2] += k === 'f' || k === 't' ? z : x; } }
    const m = (k, i = 0) => S[k][1] ? S[k][i] / S[k][1] : 0, hf = m('f'), ht = m('t'), dz = m('f', 2) - m('t', 2), dx = m('e', 2) - m('d', 2);
    const incX = dz > .3 ? Math.atan((hf - ht) / dz) : 0, incZ = dx > .3 ? Math.atan((m('e') - m('d')) / dx) : 0, y = hf - Math.tan(incX) * m('f', 2), k = dt ? 1 - Math.exp(-dt * 18) : 1;
    v.pisoY = (v.pisoY || 0) + (y - (v.pisoY || 0)) * k; v.pisoX = (v.pisoX || 0) + (-incX - (v.pisoX || 0)) * k; v.pisoZ = (v.pisoZ || 0) + (incZ - (v.pisoZ || 0)) * k;
    if (!dt) { v.obj.position.y = v.pisoY; v.obj.rotation.set(v.pisoX, v.ry, v.pisoZ, 'YXZ'); }
  }
  function moverVeiculo(v, dx, dz) {
    if (lua.ativa || supMarte?.ativa) { const c = resolverColisoes(v.x + dx, v.z + dz, v.raio); return { ...c, nx: 0, nz: 0 }; }
    const f = formaVeic(v), sn = Math.sin(v.ry), cs = Math.cos(v.ry), passos = Math.max(1, Math.ceil(Math.hypot(dx, dz) / (f.L * 0.7)));
    let x = v.x, z = v.z, ex = 0, ez = 0, bateu = false;
    for (let p = 0; p < passos; p++) {
      x += dx / passos; z += dz / passos; let tocou = false;
      for (let k = 0; k < 3; k++) {
        let mexeu = false;
        for (const o of f.pts) { const px = x + sn * o, pz = z + cs * o, r = resolverColisoes(px, pz, f.L), ax = r.x - px, az = r.z - pz; if (Math.abs(ax) + Math.abs(az) > 1e-4) { x += ax; z += az; ex += ax; ez += az; mexeu = true; } }
        if (!mexeu) break; tocou = true;
      }
      if (tocou) { bateu = true; break; }
    }
    const d = Math.hypot(ex, ez) || 1; return { x, z, bateu, nx: ex / d, nz: ez / d };
  }
  /** encosto entre dois veículos pela forma real: { nx, nz, sob } empurrando a para longe de b, ou null */
  function encostoVeic(a, b) {
    const A = formaVeic(a), B = formaVeic(b), R = A.L + B.L; if (Math.hypot(a.x - b.x, a.z - b.z) > A.C + B.C + 1.5) return null;
    const as = Math.sin(a.ry), ac = Math.cos(a.ry), bs = Math.sin(b.ry), bc = Math.cos(b.ry); let m = null;
    for (const i of A.pts) for (const j of B.pts) { const x = a.x + as * i - b.x - bs * j, z = a.z + ac * i - b.z - bc * j, d = Math.hypot(x, z); if (d < R && d > 1e-3 && (!m || R - d > m.sob)) m = { nx: x / d, nz: z / d, sob: R - d }; }
    return m;
  }

  // chão com telhados: o topo mais alto dos prédios sob (x, z) que esteja abaixo de `y` (o Kael pousa e anda nos telhados)
  function telhado(x, z, y) {
    let h = -1e9;
    const candidatos = cidade.consultarColisores(x, z, 2.0);
    for (let i = 0; i < candidatos.length; i++) {
      const b = candidatos[i];
      if (b.maxY !== undefined && b.maxY > 2.5 && b.maxY <= y + 0.3 && x > b.minX && x < b.maxX && z > b.minZ && z < b.maxZ && b.maxY > h) h = b.maxY;
    }
    return h;
  }
  function chaoComTelhado(x, z, y) { return Math.max(alturaChao(x, z) ?? CALCADA, telhado(x, z, y)); }

  // ---- Entradas (Teclado + Mouse + Multi-Touch Mobile)
  const teclas = new Set();
  const touch = { mx: 0, mz: 0, acel: false, freio: false, esq: false, dir: false, drift: false, correr: false, pular: false };

  let camModo = 0; // 0 = 3ª pessoa, 1 = 1ª pessoa (a pé: olhos do personagem; veículo: do motorista/capô), 2 = aérea
  let camPitchFP = 0;                                  // 1ª pessoa: ângulo do olhar (+ = para cima)
  let camRoll = 0;                                     // inclinação da câmera (curva do carro, passada)
  let bobFase = 0, bobAmp = 0;                         // balanço da cabeça a pé (1ª pessoa)
  let flashDobra = 0;                                          // clarão ao atravessar o portal da corrida
  const camOff = new THREE.Vector3(); let camOffOk = false;   // 3ª pessoa dirigindo: posição da câmera relativa ao veículo
  let fpOculto = null;                                 // { obj, osso }: o que foi escondido para o olho não ficar dentro da cabeça
  let camYaw = -0.35;
  let camPitch = 0.22;
  let camDist = 5.6;
  let snapCam = true;
  let arrastando = false;
  let camPointerId = null;
  let ultimoX = 0, ultimoY = 0;
  let tempoSemMouse = 10;

  function acharVeiculoPerto() {
    if (jogador.plataforma) return null;
    let melhor = null, bestD = 5.8;
    for (const v of veiculos) {
      if (v.queimado || v.voando) continue;
      if (!!v.apenasMarte !== !!supMarte?.ativa) continue;
      const chaoV = alturaChao(v.x, v.z) ?? 0;
      if (!supMarte?.ativa && !lua.ativa && jogador.y > 2.5) continue;
      if ((supMarte?.ativa || lua.ativa) && Math.abs(jogador.y - chaoV) > 3.4) continue;
      const d = Math.hypot(v.x - jogador.x, v.z - jogador.z);
      if (d < bestD) { bestD = d; melhor = v; }
    }
    return melhor;
  }

  function sincronizarBotoesPata() {
    $('touch-agachar')?.classList.toggle('ativo', !!jogador.agachado);
    $('touch-correr')?.classList.toggle('travado', !!jogador.sprintTravado);
  }

  function entrarOuSairVeiculo() {
    if (lua.cineAtiva || marte.ativa || (supMarte.ativa && ['descida', 'cutscene_traje'].includes(supMarte.estado))) return;   // em cena: o E/Entrar não pega carro da cidade
    som.desbloquear();
    jogador.agachado = false; jogador.rolando = 0; jogador.golpeando = 0; jogador.sprintTravado = false;
    sincronizarBotoesPata();
    if (jogador.veiculo) {
      const v = jogador.veiculo;
      const saida = lua.ativa || supMarte?.ativa ? v.raio + 1.15 : formaVeic(v).L + 1.0;         // desce ao lado da porta
      const lx = Math.cos(v.ry) * saida;
      const lz = -Math.sin(v.ry) * saida;
      const res = resolverColisoes(v.x + lx, v.z + lz, 0.45);
      jogador.x = res.x; jogador.z = res.z; jogador.y = alturaChao(res.x, res.z) ?? CALCADA; jogador.vy = 0; jogador.noChao = true;
      jogador.ry = v.ry;
      jogador.veiculo = null;
      if (v.api?.freio) v.api.freio(false);
      if (v.api?.re) v.api.re(false);
      if (v.moto) { v.vel = 0; estacionarMoto(v); persAtual.inst.obj.quaternion.identity(); persAtual.inst.obj.rotation.set(0, v.ry, 0); }
      persAtual.inst.obj.visible = true;
      persAtual.inst.obj.position.set(jogador.x, jogador.y, jogador.z);
      tocarAcao('ParadoPro');
      som.tocarPorta();
      mostrarToast(`Saiu de: ${v.nome}`);
    } else {
      const perto = acharVeiculoPerto();
      if (!perto) return;
      jogador.veiculo = perto;
      persAtual.inst.obj.visible = !!perto.moto;
      if (perto.moto) { perto.api?.descanso?.(false); perto.incl = 0; armas.ativa && trocarArma(null); }
      camYaw = perto.ry;
      som.tocarPorta();
      if (perto.api?.ferr) {
        const ex = perto.api.ferr.eixos;
        mostrarToast(`${perto.nome} · ` + (ex[0].id === 'vibracao' ? '1: liga/desliga a vibração' : ex.map((e, i) => `${2 * i + 1}/${2 * i + 2} ${e.nome}`).join(' · ')));
        touch.ferrEixo = 0; atualizarBotaoEixo();
      } else mostrarToast(perto.moto ? `Pilotando: ${perto.nome} · Shift + W: grau · B: babalu · Espaço + W parado: queima pneu` : `Dirigindo: ${perto.nome}${perto.temSirene ? ' (L = Sirene)' : ''}`);
    }
    touch.acel = touch.freio = touch.esq = touch.dir = touch.drift = touch.pular = false;
    atualizarHudModo();
  }

  function atualizarHudModo() {
    const dir = !!jogador.veiculo;
    document.body.classList.toggle('na-moto', !!jogador.veiculo?.moto);
    elVel.classList.toggle('oculto', !dir);
    elModoPe.classList.toggle('oculto', dir);
    // Alterna controles touch entre modo a pé (joystick) e dirigindo (volante + pedais)
    $('touch-pe-esq')?.classList.toggle('oculto', dir);
    $('touch-pe-dir')?.classList.toggle('oculto', dir);
    $('touch-carro-esq')?.classList.toggle('oculto', !dir);
    $('touch-carro-dir')?.classList.toggle('oculto', !dir);
    $('touch-ferr')?.classList.toggle('oculto', !(dir && jogador.veiculo.api?.ferr));
    atualizarBotaoFerr();
    if (dir) {
      elVeiculoNome.textContent = jogador.veiculo.nome;
      $('btn-sirene').classList.toggle('oculto', !jogador.veiculo.temSirene);
      $('btn-sirene').classList.toggle('ativo', !!jogador.veiculo.sirene);
    } else {
      $('btn-sirene').classList.add('oculto');
    }
  }

  // ---- T. rex da Selva Jurássica (carregado em segundo plano sem travar o início do jogo!)
  const trexOlharAlvo = new THREE.Vector3();
  const trexState = {
    inst: null,
    carregando: false,
    carregado: false,
    erro: false,
    x: 494,
    z: 274,
    rumo: Math.PI * 0.85, // rad em atan2(dz, dx) — no GLB, +X é frente, logo rotation.y = -rumo
    vel: 3.4,
    dist: 0,
    estado: 'patrulha', // 'patrulha' | 'rugindo' | 'perseguindo' | 'mordendo' | 'morto'
    hp: 500, tMorto: 0,
    timerEstado: 0,
    patrulhaAng: 2.8,
    avisoCooldown: 0,
    rugidoCooldown: 0,
    quadroAnim: 0,
  };

  function sincronizarTrexQualidade() {
    if (!trexState.inst) return;
    trexState.inst.definirQualidade({
      pbr: qualAtual.pbr,
      sombra: qualAtual.sombras && ALTO(qualAtual),
    });
  }

  function garantirTrex(avisar = false) {
    if (trexState.carregado) return Promise.resolve(trexState.inst);
    if (trexState.carregando) {
      if (avisar) mostrarToast('🦖 Carregando T. rex na Selva…');
      return trexState._prom;
    }
    trexState.carregando = true;
    if (avisar) mostrarToast('🦖 Carregando T. rex na Selva…');
    trexState._prom = criarTrex({
      url: `${BASE_BIB}/animais/trex/trex.glb`,
      pbr: qualAtual.pbr,
      sombra: qualAtual.sombras && ALTO(qualAtual),
    }).then(inst => {
      trexState.inst = inst;
      trexState.carregado = true;
      trexState.carregando = false;
      inst.grupo.position.set(trexState.x, 0.05, trexState.z);
      inst.grupo.rotation.set(0, -trexState.rumo, 0);
      inst.posar({ dist: 0, vel: 3.2, t: 0, bocaK: 0.72 });
      inst.grupo.visible = false;
      scene.add(inst.grupo);
      if (Math.hypot(jogador.x - SELVA_INFO.cx, jogador.z - SELVA_INFO.cz) < 120) {
        mostrarToast('🦖 O T. rex apareceu na clareira!');
      }
      return inst;
    }).catch(err => {
      console.warn('T. rex load skip:', err);
      trexState.carregando = false;
      trexState.erro = true;
      return null;
    });
    return trexState._prom;
  }

  function atualizarTrex(dt, t, px, py, pz) {
    const tr = trexState;
    if (fases.chefe?.ativa && fases.chefe.atualizar(dt, t, { x: px, y: jogador.y, z: pz }) !== 'morto') return;
    if (tr.estado === 'morto') {
      tr.tMorto += dt;
      if (tr.inst) { const u = Math.min(1, tr.tMorto / 1.2); tr.inst.grupo.rotation.set(0, -tr.rumo, 0); tr.inst.grupo.rotateX(u * u * 1.45); tr.inst.grupo.position.y = 0.05 + u * 0.2; }
      if (tr.tMorto > 90) { tr.estado = 'patrulha'; tr.hp = 500; tr.x = 494; tr.z = 274; if (tr.inst) tr.inst.grupo.rotation.set(0, -tr.rumo, 0); }
      return;
    }
    tr.avisoCooldown = Math.max(0, tr.avisoCooldown - dt);
    tr.rugidoCooldown = Math.max(0, tr.rugidoCooldown - dt);

    const { cx, cz, clareiraR, lagoX, lagoZ, lagoR } = SELVA_INFO;
    const distJog = Math.hypot(px - tr.x, pz - tr.z);
    const distJogCentro = Math.hypot(px - cx, pz - cz);
    const jogNaSelva = distJogCentro < 68;

    // Se o jogador se aproximar da selva, garante que o T. rex comece a baixar imediatamente
    if (!tr.carregado && !tr.carregando && !tr.erro && distJogCentro < 170) {
      garantirTrex(false);
    }

    // IA do T. rex (patrulha tranquila → rugido de alerta → perseguição na clareira → bote leve)
    let alvoX = tr.x, alvoZ = tr.z, velAlvo = 3.4;
    let rugido = 0, mordida = 0, parado = 0, usarOlhar = false;

    if (tr.estado === 'patrulha') {
      tr.patrulhaAng += dt * 0.16;
      const rPat = 21 + Math.sin(tr.patrulhaAng * 2) * 5;
      alvoX = cx + Math.cos(tr.patrulhaAng) * rPat;
      alvoZ = cz + Math.sin(tr.patrulhaAng) * (rPat * 0.85);
      velAlvo = 3.6;

      if (jogNaSelva && distJog < 44) {
        tr.estado = 'rugindo';
        tr.timerEstado = 1.35;
        if (tr.rugidoCooldown <= 0) {
          som.tocarRugidoTrex(Math.max(0.25, 1 - distJog / 65));
          tr.rugidoCooldown = 5.5;
        }
        if (tr.avisoCooldown <= 0) {
          mostrarToast('🦖 O T. rex viu você! CORRA!');
          tr.avisoCooldown = 14;
        }
      }
    } else if (tr.estado === 'rugindo') {
      tr.timerEstado -= dt;
      alvoX = px; alvoZ = pz;
      velAlvo = 0;
      parado = 1;
      usarOlhar = true;
      rugido = Math.sin(Math.max(0, Math.min(1, 1 - tr.timerEstado / 1.35)) * Math.PI);
      if (tr.timerEstado <= 0) {
        tr.estado = (jogNaSelva && distJog < 58) ? 'perseguindo' : 'patrulha';
      }
    } else if (tr.estado === 'perseguindo') {
      if (!jogNaSelva || distJog > 64) {
        tr.estado = 'patrulha';
      } else {
        alvoX = px; alvoZ = pz;
        velAlvo = 7.8; // mais rápido que corrida a pé (6.4 m/s), mas fácil de despistar de carro!
        usarOlhar = true;
        if (distJog < 7.2) {
          tr.estado = 'mordendo';
          tr.timerEstado = 1.15;
          if (tr.rugidoCooldown <= 0) {
            som.tocarRugidoTrex(1.0);
            tr.rugidoCooldown = 4.5;
          }
          // Empurrão brincalhão para dar emoção sem tela de game over
          const angEmp = Math.atan2(px - tr.x, pz - tr.z);
          if (jogador.veiculo) {
            const v = jogador.veiculo;
            v.vel = Math.max(v.vel, 10);
            v.dano?.(30, new THREE.Vector3(v.x, 1.2, v.z)); vida.dano(8, 'T. rex');
            if (tr.avisoCooldown <= 0) {
              mostrarToast('🦖 O T. rex bateu no carro! Acelere!');
              tr.avisoCooldown = 7;
            }
          } else {
            const empurrado = resolverColisoes(jogador.x + Math.sin(angEmp) * 7.5, jogador.z + Math.cos(angEmp) * 7.5, 0.45);
            jogador.x = empurrado.x;
            jogador.z = empurrado.z;
            jogador.vy = 4.5;
            jogador.noChao = false; jogador.yPico = jogador.y;
            vida.dano(35, 'T. rex');
            if (tr.avisoCooldown <= 0) {
              mostrarToast('🦖 Quase virou lanche do T. rex!');
              tr.avisoCooldown = 7;
            }
          }
        }
      }
    } else if (tr.estado === 'mordendo') {
      tr.timerEstado -= dt;
      alvoX = px; alvoZ = pz;
      velAlvo = 0.8;
      usarOlhar = true;
      const u = Math.max(0, Math.min(1, 1 - tr.timerEstado / 1.15));
      mordida = u < 0.7 ? u / 0.7 : (1 - (u - 0.7) / 0.3);
      rugido = u > 0.55 ? (u - 0.55) / 0.45 : 0;
      if (tr.timerEstado <= 0) {
        tr.estado = 'rugindo';
        tr.timerEstado = 1.0;
      }
    }

    // Movimento suave mantendo o T. rex dentro da clareira e fora do fundo da lagoa
    const dx = alvoX - tr.x, dz = alvoZ - tr.z;
    const distAlvo = Math.hypot(dx, dz);
    if (distAlvo > 0.5) {
      const rumoDesejado = Math.atan2(dz, dx);
      let diff = (rumoDesejado - tr.rumo + Math.PI) % (Math.PI * 2) - Math.PI;
      if (diff < -Math.PI) diff += Math.PI * 2;
      const maxTurn = (tr.estado === 'perseguindo' ? 2.4 : 1.55) * dt;
      tr.rumo += Math.max(-maxTurn, Math.min(maxTurn, diff));
    }
    tr.vel += (velAlvo - tr.vel) * Math.min(1, dt * 4.5);
    let nx = tr.x + Math.cos(tr.rumo) * tr.vel * dt;
    let nz = tr.z + Math.sin(tr.rumo) * tr.vel * dt;

    // Mantém o T. rex na reserva da selva (não invade o centro da cidade)
    const dCentro = Math.hypot(nx - cx, nz - cz);
    const maxRaio = clareiraR - 3;
    if (dCentro > maxRaio) {
      nx = cx + ((nx - cx) / dCentro) * maxRaio;
      nz = cz + ((nz - cz) / dCentro) * maxRaio;
    }
    // Contorna a lagoa
    const dLago = Math.hypot(nx - lagoX, nz - lagoZ);
    if (dLago < lagoR + 2.5 && dLago > 0.01) {
      nx = lagoX + ((nx - lagoX) / dLago) * (lagoR + 2.5);
      nz = lagoZ + ((nz - lagoZ) / dLago) * (lagoR + 2.5);
    }
    tr.dist += Math.hypot(nx - tr.x, nz - tr.z);
    tr.x = nx;
    tr.z = nz;

    if (!tr.inst) return;
    const visDist = qualAtual.viewDist + 45;
    const visivel = distJog <= visDist;
    tr.inst.grupo.visible = visivel;
    if (!visivel) return;

    tr.inst.grupo.position.set(tr.x, 0.05, tr.z);
    tr.inst.grupo.rotation.set(0, -tr.rumo, 0);

    // Atualiza IK/ossos a 60 Hz de perto e 30 Hz quando > 60 m (zero impacto no FPS!)
    tr.quadroAnim++;
    if (distJog > 60 && (tr.quadroAnim & 1) === 1) return;

    let olharVec = null;
    if (usarOlhar) {
      trexOlharAlvo.set(px, py + 0.4, pz);
      olharVec = trexOlharAlvo;
    }
    tr.inst.posar({
      dist: tr.dist,
      vel: tr.vel,
      olhar: olharVec,
      rugido,
      mordida,
      parado,
      t,
      bocaK: 0.72,
    });
  }

  function teleportar(pt) {
    sairMira(); jogador.plataforma = null;
    if (lua.ativa && !lua.cineAtiva) ambienteLua(false);
    if (loja.dentro) { loja.dentro = false; loja.grupo.visible = false; }
    interiores.sairForcado();
    npcsIA.aoMudarLocal('cidade');
    if (jogador.veiculo) {
      const v = jogador.veiculo;
      v.x = pt.x; v.z = pt.z; v.ry = pt.ang; v.vel = 0; v.steer = 0;
      v.obj.position.set(v.x, 0, v.z);
      assentar(v);
    } else {
      const [lx, lz] = lugarLivre(pt.x, pt.z, 0.45);
      jogador.x = lx; jogador.z = lz; jogador.y = CALCADA; jogador.vy = 0; jogador.ry = pt.ang;
    }
    camYaw = pt.ang;
    snapCam = true;
    minimapTimer = 99;
    if (pt.id === 'selva' && !trexState.carregado) {
      garantirTrex(true);
    } else {
      mostrarToast(`Teleportado para: ${pt.nome}`);
    }
  }

  function sincronizarModoInterior(emInt, forcar = false) {
    const ativo = !!emInt;
    if (!forcar && ativo === _modoInteriorAtivo) return;
    _modoInteriorAtivo = ativo;
    cidade.mundo.visible = !ativo;
    if (canteiro?.grupo) canteiro.grupo.visible = !ativo;
    ceu.mesh.visible = !ativo;
    rainLines.visible = !ativo && ehChuva;
    lua.definirPadVisivel(!ativo);
    vidaCao?.definirVisivel(!ativo);
    interiores?.definirExternosVisiveis(!ativo);
    loja?.definirFachadaVisivel(!ativo);
    missao?.definirVisivelExterno(!ativo);
    fases?.definirVisivel(!ativo);
    if (ativo && trexState.carregado && trexState.inst?.grupo) trexState.inst.grupo.visible = false;
    if (ativo) {
      for (const v of veiculos) v.obj.visible = false;
      lodVeic.esconder();
    }
    const sombPers = ativo ? false : qualAtual.sombras;
    for (const entry of cachePers.values()) {
      entry.inst.obj.traverse(m => { if (m.isMesh) m.castShadow = sombPers; });
    }
    if (ativo) {
      if (emCinema()) { renderer.toneMappingExposure = ehNoite ? 1.42 : 1.06; scene.environment = obterAmbiente(ehNoite); }   // as salas têm luz própria
      if (scene.background?.isColor) scene.background.setHex(0x0f172a);
      else scene.background = new THREE.Color(0x0f172a);
      if (scene.fog?.isFog) {
        scene.fog.color.setHex(0x0f172a);
        scene.fog.near = 250;
        scene.fog.far = 520;
      }
      hemi.color.setHex(0xfff4e0);
      hemi.groundColor.setHex(0x475569);
      hemi.intensity = 1.45;
      sun.color.setHex(0xfff1d6);
      sun.intensity = 1.15;
      fillSun.color.setHex(0xcbd5e1);
      fillSun.intensity = 0.45;
    } else {
      aplicarClima();
      snapSombra = true;
    }
  }

  // o que entra em cena depois (missões, eventos, pedestres) também passa a ler a luz pintada
  const jaPintados = new WeakSet(); let nCena = 0; const semPintura = new Set(['Lua', 'MarteSuperficie', 'MissaoMarte', 'HistoriaPortal']);
  function pintarNovos() { if (scene.children.length === nCena) return; nCena = scene.children.length; for (const o of scene.children) if (!jaPintados.has(o)) { jaPintados.add(o); if (!semPintura.has(o.name)) pintarObjeto(o); } }
  // Sombra calculada na hora. Na cidade com luz pintada ela cobre só o que se mexe, em volta do jogador (área e textura pequenas); na Lua e em Marte continua grande.
  let modoSombra = '', raioSombra = SR;
  function ajustarSombra() {
    const pintada = luzPintada.tem && !lua.ativa && !supMarte?.ativa, q = qualAtual, m = `${q.id}${pintada}`; luzPintada.forca(pintada ? 1 : 0);
    if (m === modoSombra) return; modoSombra = m; snapSombra = true; cidade.sombraFixaViva(!pintada);
    const res = pintada ? (ALTO(q) ? 1024 : 512) : (q.sombraRes || 1024), c = sun.shadow.camera; raioSombra = pintada ? (ALTO(q) ? 18 : 12) : q.sombraRaio;
    if (sun.shadow.mapSize.x !== res) { sun.shadow.mapSize.set(res, res); if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } }
    c.left = c.bottom = -raioSombra; c.right = c.top = raioSombra; c.updateProjectionMatrix();
  }
  function aplicarQualidade(id, avisar = false) {
    const q = QUALIDADES[id] || QUALIDADES.medio;
    qualAtual = q;
    try { localStorage.setItem('hryz_qualidade_v3', q.id); } catch (_) {}

    renderer.setPixelRatio(Math.min(devicePixelRatio, q.pixelRatio)); prAtual = renderer.getPixelRatio(); snapSombra = true;
    renderer.setSize(innerWidth, innerHeight);
    if (supMarte?.ativa) { camFarTerra = q.camFar; camera.far = 22000; }
    else if (lua.ativa) { camFarTerra = q.camFar; camera.far = 9000; }
    else camera.far = q.camFar;
    camera.updateProjectionMatrix();

    sun.castShadow = q.sombras; modoSombra = ''; ajustarSombra();

    sincronizarViaturaPolicia(q.pbr, q.sombras);
    sincronizarTrexQualidade();
    if (q.personagemCompleto && usandoPersLeve) carregarPersonagem(persIdx);
    else if (!q.personagemCompleto && !usandoPersLeve) ativarPersonagemLeve();

    for (const v of veiculos) {
      if (!v.ehPolicia) {
        v.obj.traverse(m => {
          if (m.isMesh) {
            m.castShadow = q.sombraPrincipal && (m.userData._sombraVeh !== undefined ? m.userData._sombraVeh : projetaSombra(m));
            if (m.userData.matPbr && m.userData.matLeve) {
              m.material = q.pbr ? m.userData.matPbr : m.userData.matLeve;
            }
          }
        });
      }
    }
    for (const entry of cachePers.values()) {
      entry.inst.obj.traverse(m => { if (m.isMesh) m.castShadow = q.sombras; });
    }

    rainGeo.setDrawRange(0, Math.min(RAIN_N, q.rainN) * 2);
    cidade.aplicarQualidade(q);
    lua.aplicarQualidade(q);
    ligarCinema(q).then(() => { if (qualAtual !== q || lua.ativa || supMarte?.ativa || _modoInteriorAtivo) { if (cineOk && qualAtual === q) cidade.usarCinema(cinema); return; } if (cineOk) cidade.usarCinema(cinema); aplicarClima(); });
    aplicarClima();
    if (_modoInteriorAtivo) sincronizarModoInterior(true, true);

    const btnQ = $('btn-qualidade');
    if (btnQ) btnQ.textContent = `⚡ ${q.rotulo}`;
    if (avisar) mostrarToast(`Qualidade: ${q.rotulo}${q.id === 'leve' ? ' (Máximo FPS)' : ''}`);
  }

  function ciclarCamera() {
    camModo = (camModo + 1) % 3; camPitchFP = 0; camRoll = 0; camOffOk = false; snapCam = true; tempoSemMouse = 0;
    if (camModo === 1 && !jogador.veiculo) camYaw = jogador.ry;                       // 1ª pessoa a pé: já olha para onde o personagem olha
    mostrarToast(['Câmera: 3ª Pessoa', 'Câmera: 1ª Pessoa (arraste para olhar)', 'Câmera: Aérea (Drone)'][camModo]);
  }
  // 1ª pessoa: a cabeça (com chapéu e cabelo, que são filhos do osso) encolhe a zero para o olho não ficar dentro dela; sem esqueleto o corpo some
  function esconderCabecaFP(ligar) {
    const obj = persAtual?.inst?.obj;
    if (!ligar) { if (fpOculto) { if (fpOculto.osso) fpOculto.osso.scale.setScalar(1); else if (!jogador.veiculo) fpOculto.obj.visible = true; fpOculto = null; } return; }
    if (!obj) return;
    if (fpOculto && fpOculto.obj !== obj) esconderCabecaFP(false);
    if (!fpOculto) { let osso = null; obj.traverse(o => { if (!osso && o.isBone && /^(head|Head|Cabeca|cabeca|mixamorigHead)$/.test(o.name)) osso = o; }); fpOculto = { obj, osso }; }
    if (fpOculto.osso) fpOculto.osso.scale.setScalar(0.001); else obj.visible = false;
  }
  function ciclarQualidade() {
    const i = ORDEM_QUAL.indexOf(qualAtual.id);
    limiteQps = economia ? 30 : 60; janelasRuins = 0; semAutoAte = performance.now() + 15000;
    aplicarQualidade(ORDEM_QUAL[(i + 1) % ORDEM_QUAL.length], true);
  }

  // Modo Tela Cheia + trava em Horizontal (landscape) no celular
  async function alternarTelaCheiaHorizontal() {
    try {
      if (!document.fullscreenElement) {
        const el = document.documentElement;
        if (el.requestFullscreen) await el.requestFullscreen({ navigationUI: 'hide' });
        else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
        if (screen.orientation?.lock) {
          await screen.orientation.lock('landscape').catch(() => {});
        }
        mostrarToast('Modo Horizontal / Tela Cheia ativado');
      } else {
        if (screen.orientation?.unlock) {
          try { screen.orientation.unlock(); } catch (_) {}
        }
        if (document.exitFullscreen) await document.exitFullscreen();
        else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
      }
    } catch (_) {
      mostrarToast('Gire o celular de lado para o modo horizontal');
    }
  }

  const aoMudarTelaCheia = () => {
    const ativo = !!(document.fullscreenElement || document.webkitFullscreenElement);
    document.body.classList.toggle('tela-cheia', ativo);
    const btnT = $('btn-tela');
    if (btnT) {
      btnT.classList.toggle('ativo', ativo);
      btnT.textContent = ativo ? '⛶ Sair' : '⛶ Horizontal';
    }
    setTimeout(() => {
      renderer.setSize(innerWidth, innerHeight);
      camera.aspect = innerWidth / innerHeight;
      camera.updateProjectionMatrix();
    }, 120);
  };
  document.addEventListener('fullscreenchange', aoMudarTelaCheia);
  document.addEventListener('webkitfullscreenchange', aoMudarTelaCheia);

  addEventListener('orientationchange', () => {
    setTimeout(() => {
      renderer.setSize(innerWidth, innerHeight);
      camera.aspect = innerWidth / innerHeight;
      camera.updateProjectionMatrix();
    }, 180);
  });

  function alternarAgachar(forcar = null) {
    if (modo !== 'jogo' || travado || balacam.ativa || jogador.veiculo || mira.ativa) return;
    som.desbloquear();
    jogador.agachado = forcar === null ? !jogador.agachado : !!forcar;
    if (jogador.agachado) jogador.sprintTravado = false;
    sincronizarBotoesPata();
  }

  function iniciarRolamento() {
    if (modo !== 'jogo' || travado || balacam.ativa || jogador.veiculo || mira.ativa) return;
    if (!jogador.noChao || jogador.rolando > 0.08) return;
    som.desbloquear();
    jogador.agachado = false;
    jogador.golpeando = 0;
    jogador.rolando = 0.66;
    sincronizarBotoesPata();
    som.tocarRolar();
    tocarAcao('AcrobaciaRolar', 0.08, { loop: false, velocidade: 1.35, forcar: true });
  }

  function desferirGolpe() {
    if (modo !== 'jogo' || travado || balacam.ativa || jogador.veiculo || mira.ativa || armas.ativa) return;
    if (ehCao()) {
      if (vidaCao.emCena()) return;
      som.desbloquear();
      vidaCao.latir(jogador, persAtual?.inst, { npcsPedestres: cidade.npcs || [], veiculos, trafego: cidade.trafego || [] });
      return;
    }
    if (!jogador.noChao || jogador.rolando > 0 || jogador.golpeando > 0.14) return;
    som.desbloquear();
    if (jogador.agachado) {
      jogador.agachado = false;
      sincronizarBotoesPata();
    }
    const idx = jogador.comboReset > 0 ? jogador.comboIdx : 0;
    const clipe = COMBO_SOCOS[idx % COMBO_SOCOS.length];
    jogador.comboIdx = (idx + 1) % COMBO_SOCOS.length;
    jogador.comboReset = 1.15;
    jogador.golpeando = 0.44;
    som.tocarSoco(idx);
    tocarAcao(clipe, 0.06, { loop: false, velocidade: 1.28, forcar: true });
    // Leve avanço de combate a cada golpe
    const passo = 0.28;
    const nx = jogador.x + Math.sin(jogador.ry) * passo, nz = jogador.z + Math.cos(jogador.ry) * passo;
    const col = jogador.plataforma ? moverNaPlataforma(nx, nz, 0.38) : resolverColisoes(nx, nz, 0.42);
    jogador.x = col.x; jogador.z = col.z;
  }

  addEventListener('keydown', e => {
    const ae = document.activeElement;
    const emCampoTexto = !!(ae && (ae.tagName === 'INPUT' || ae.tagName === 'TEXTAREA' || ae.tagName === 'SELECT' || ae.isContentEditable));
    const modalConfigAberto = !$('modal-config-ia')?.classList.contains('oculto');
    const modalProvaAberto = !$('modal-prova-fisica')?.classList.contains('oculto');
    const modalDesafioAberto = !$('modal-desafio-escola')?.classList.contains('oculto');
    if (emCampoTexto || modalConfigAberto || modalProvaAberto || modalDesafioAberto) {
      if (e.code === 'Escape') {
        if (emCampoTexto) ae.blur();
        if (ae?.id === 'ia-chat-input') npcsIA?.definirChatExpandido?.(false);
        if (modalConfigAberto) fecharConfigIA();
        if (modalProvaAberto) npcsIA?.escolaFisica?.fecharFolhaProva();
        if (modalDesafioAberto) npcsIA?.escolaMaterias?.fecharDesafio();
      }
      return;
    }
    const code = e.code;
    if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'AltLeft', 'AltRight', 'Tab'].includes(code)) e.preventDefault();
    if (!teclas.has(code)) {
      if (modo !== 'jogo') { /* abertura e sala tratam as próprias teclas */ }
      else if (marte.ativa) {
        if (code === 'Space') marte.dispararTiroUnico();
        else if (code === 'KeyF' || code === 'ShiftLeft' || code === 'ShiftRight') marte.ativarRajadaRapida();
        else if (code === 'KeyR' || code === 'KeyG' || code === 'Digit1' || code === 'Digit2' || code === 'Digit3') marte.lancarMissil();
        else if (code === 'KeyV') marte.ciclarCamera();
        else if (code === 'KeyQ') marte.iniciarGiro360(-1);
        else if (code === 'KeyE' || code === 'AltLeft' || code === 'AltRight') marte.iniciarGiro360(1);
        else if (code === 'Enter' && marte.emCutscene) marte.pularCutscene();
        else if (code === 'KeyP') entrarSala();
        else if (code === 'KeyM') {
          som.mudo = !som.mudo;
          marte.som.mudo = som.mudo; if (supMarte?.elVideoPouso) supMarte.elVideoPouso.muted = som.mudo;
          motorAudioIA.definirMudo(som.mudo);
          $('btn-som').textContent = som.mudo ? '🔇' : '🔊';
          mostrarToast(som.mudo ? 'Som silenciado' : 'Som ligado');
        }
        else if (code === 'KeyH') $('modal-ajuda').classList.toggle('oculto');
      }
      else if (lua.cineAtiva) {
        if (code === 'Enter') lua.pularCine();
      }
      else if (supMarte.ativa && supMarte.estado === 'cutscene_traje') {
        if (code === 'Enter' || code === 'Escape' || code === 'Space') supMarte.pularCutscenePouso();
      }
      else if (historia.cineAtiva) {
        if (code === 'Enter' || code === 'Escape' || code === 'Space') historia.pularCine();
      }
      else if (fases.obra?.controla) { if (code === 'Space' || code === 'Enter' || code === 'KeyE') fases.obra.soltar(); else if (code === 'KeyP') entrarSala(); }
      else if (code === 'KeyF' && historia.temArma && !jogador.veiculo) historia.disparar();
      else if (code === 'KeyE') { const it = interacaoAtual(); if (it) it.fazer(); else entrarOuSairVeiculo(); }
      else if ((code === 'KeyB' || code === 'ControlLeft' || code === 'ControlRight') && !jogador.veiculo) alternarAgachar();
      else if (code === 'AltLeft' || code === 'AltRight') iniciarRolamento();
      else if (code === 'ShiftLeft' || code === 'ShiftRight') {
        if (jogador.agachado) { jogador.agachado = false; sincronizarBotoesPata(); }
      }
      else if (code === 'KeyZ') { if (mira.ativa) sairMira(true); else entrarMira(true); }
      else if (code === 'Escape' && mira.ativa) sairMira(true);
      else if (code === 'KeyP') entrarSala();
      else if (code === 'KeyQ') ciclarQualidade();
      else if (jogador.veiculo?.api?.ferr && /^Digit[1-8]$/.test(code)) {
        const fe = jogador.veiculo.api.ferr, i = Math.floor((+code.slice(5) - 1) / 2);
        if (fe.eixos[i]?.id === 'vibracao' && code === 'Digit1') { fe.definir(i, fe.eixos[i].v > 0.5 ? 0 : 1); mostrarToast(fe.eixos[i].v > 0.5 ? 'Vibração LIGADA' : 'Vibração desligada'); }
      }
      else if (code === 'Digit1') trocarArma('pistola');
      else if (code === 'Digit2') trocarArma('metralhadora');
      else if (code === 'Digit3') trocarArma('sniper');
      else if (code === 'Digit4') trocarArma('fuzil_plasma');
      else if (code === 'KeyT' && fases.bombeiro?.ativa) fases.bombeiro.trocarFerramenta();
      else if (code === 'KeyT' && !jogador.veiculo && ehCao()) { som.desbloquear(); vidaCao.fazerXixiLivre(jogador, persAtual?.inst); }
      else if (code === 'KeyT' && poderes?.ativo) poderes.forca();
      else if (code === 'KeyG') trocarArma(null);
      else if (code === 'KeyX') armas.recarregar();
      else if (code === 'KeyN') ciclarHora();
      else if (code === 'KeyR') { ehChuva = !ehChuva; rainLines.visible = ehChuva; aplicarClima(); mostrarToast(ehChuva ? 'Chuva e pista molhada' : 'Tempo limpo'); }
      else if (code === 'KeyV') ciclarCamera();
      else if (code === 'KeyL' && jogador.veiculo?.temSirene) {
        jogador.veiculo.sirene = !jogador.veiculo.sirene;
        $('btn-sirene').classList.toggle('ativo', jogador.veiculo.sirene);
        mostrarToast(jogador.veiculo.sirene ? 'Sirene e Giroflex LIGADOS' : 'Sirene desligada');
      }
      else if (code === 'KeyF' && !jogador.veiculo && ehCao()) { som.desbloquear(); vidaCao.alternarFaro(); }
      else if (code === 'KeyF' && !jogador.veiculo && poderes?.ativo) poderes.rajada();
      else if (code === 'KeyF' && POSES[jogador.veiculo?.id]) acionarFerramenta();
      else if (code === 'KeyF' && jogador.veiculo?.api?.farois) {
        jogador.veiculo.farois = !jogador.veiculo.farois;
        jogador.veiculo.api.farois(jogador.veiculo.farois || ehNoite);
        mostrarToast(jogador.veiculo.farois ? 'Faróis acesos' : 'Faróis no automático');
      }
      else if (code === 'KeyM') {
        som.mudo = !som.mudo;
        marte.som.mudo = som.mudo; if (supMarte?.elVideoPouso) supMarte.elVideoPouso.muted = som.mudo;
        motorAudioIA.definirMudo(som.mudo);
        $('btn-som').textContent = som.mudo ? '🔇' : '🔊';
        mostrarToast(som.mudo ? 'Som silenciado' : 'Som ligado');
      }
      else if (code === 'KeyK') npcsIA.alternarMicrofone();
      else if (code === 'KeyH') $('modal-ajuda').classList.toggle('oculto');
      else if (code === 'Tab') alternarMapa();
      else if (code === 'Escape') {
        if (mapaAberto) fecharMapa();
        else if (npcsIA?._chatExpandido) npcsIA.definirChatExpandido(false);
        else if (npcsIA?._painelCasosAberto) { npcsIA._painelCasosAberto = false; npcsIA._renderPainelCasos(); }
        else if (npcsIA?.escolaFisica?._painelAberto) npcsIA.escolaFisica.fecharPainel();
        else if (npcsIA?.hospitalPlantao?._painelAberto) npcsIA.hospitalPlantao.fecharPainel();
        else menu.abrir();
      }
    }
    teclas.add(code);
  });
  addEventListener('keyup', e => teclas.delete(e.code));

  // Giro de câmera com suporte a multi-touch (não interfere no joystick nem nos pedais!)
  renderer.domElement.addEventListener('pointerdown', e => {
    if (e.target !== renderer.domElement || camPointerId !== null || modo === 'sala') return;          // na sala, arrastar gira o modelo do palco
    camPointerId = e.pointerId;
    arrastando = true;
    ultimoX = e.clientX; ultimoY = e.clientY;
  });
  renderer.domElement.addEventListener('mousedown', e => {
    if (modo !== 'jogo' || travado || balacam.ativa) return;
    if (marte.emVoo) {
      if (e.button === 0) marte.dispararTiroUnico();
      else if (e.button === 2) marte.ativarRajadaRapida();
      else if (e.button === 1) { e.preventDefault(); marte.lancarMissil(); }
      return;
    }
    if (e.button === 2) entrarMira(false);
    if (e.button === 0 && !jogador.veiculo) {
      if (armas.ativa) armas.gatilho(true);
      else if (fases.bombeiro?.ativa) jatoMouse = true;           // bombeiro: segurar o clique = jato da mangueira
      else desferirGolpe();
    }
  });
  addEventListener('mouseup', e => {
    if (e.button === 2 && mira.ativa && !mira.fixa) sairMira(false);
    if (e.button === 0) { armas.gatilho(false); jatoMouse = false; }
  });
  renderer.domElement.addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('pointermove', e => {
    if (!arrastando || e.pointerId !== camPointerId) return;
    const dx = e.clientX - ultimoX, dy = e.clientY - ultimoY;
    ultimoX = e.clientX; ultimoY = e.clientY;
    if (marte.emVoo) {
      marte.girarOlhar360(dx, dy);
      return;
    }
    if (mira.ativa) {
      const k = mira.fov / 56 * 0.85;
      mira.yaw -= dx * 0.0055 * k; mira.pitch = Math.max(-1.2, Math.min(0.6, mira.pitch - dy * 0.0045 * k));
      return;
    }
    camYaw -= dx * 0.0055;
    if (camModo === 1) camPitchFP = Math.max(-1.35, Math.min(1.25, camPitchFP - dy * 0.0045));   // 1ª pessoa: arrastar para baixo olha para baixo
    else camPitch = Math.max(0.06, Math.min(1.15, camPitch + dy * 0.0045));
    tempoSemMouse = 0;
  });
  const soltarCam = e => {
    if (e.pointerId !== camPointerId) return;
    arrastando = false;
    camPointerId = null;
    armas.gatilho(false);
  };
  addEventListener('pointerup', soltarCam);
  addEventListener('pointercancel', soltarCam);
  renderer.domElement.addEventListener('wheel', e => {
    if (marte.emVoo) { marte.zoomOlhar360(e.deltaY); return; }
    if (mira.ativa) { mira.fov = Math.max(3.5, Math.min(30, mira.fov * (1 + e.deltaY * 0.0012))); return; }
    camDist = Math.max(3.5, Math.min(18, camDist + e.deltaY * 0.006));
  }, { passive: true });

  // Botões da HUD
  $('btn-qualidade').onclick = ciclarQualidade;
  $('btn-noite').onclick = () => ciclarHora();
  $('btn-chuva').onclick = () => { ehChuva = !ehChuva; rainLines.visible = ehChuva; aplicarClima(); };
  $('btn-cam').onclick = () => {
    if (marte.ativa) { marte.ciclarCamera(); return; }
    ciclarCamera();
  };
  $('btn-tela').onclick = alternarTelaCheiaHorizontal;
  $('btn-ativar-horizontal').onclick = () => { $('aviso-girar').classList.add('dispensado'); alternarTelaCheiaHorizontal(); };
  $('btn-fechar-girar').onclick = () => $('aviso-girar').classList.add('dispensado');
  $('btn-sirene').onclick = () => {
    if (!jogador.veiculo?.temSirene) return;
    jogador.veiculo.sirene = !jogador.veiculo.sirene;
    $('btn-sirene').classList.toggle('ativo', jogador.veiculo.sirene);
  };
  $('btn-som').onclick = () => {
    som.mudo = !som.mudo;
    marte.som.mudo = som.mudo;
    motorAudioIA.definirMudo(som.mudo);
    $('btn-som').textContent = som.mudo ? '🔇' : '🔊';
  };
  $('btn-ajuda').onclick = () => $('modal-ajuda').classList.toggle('oculto');
  $('fechar-ajuda').onclick = () => $('modal-ajuda').classList.add('oculto');

  $('btn-hud-mais')?.addEventListener('click', e => {
    e.stopPropagation();
    $('hud-dir')?.classList.toggle('expandido');
  });
  document.querySelectorAll('#hud-dir .hud-sec').forEach(btn => {
    btn.addEventListener('click', () => $('hud-dir')?.classList.remove('expandido'));
  });
  document.querySelector('#hud-fase .fase-topo')?.addEventListener('click', () => {
    $('hud-fase')?.classList.toggle('compacto');
  });
  if (innerWidth <= 900 || innerHeight <= 540 || document.body.classList.contains('modo-touch') || matchMedia('(pointer: coarse)').matches) {
    $('hud-fase')?.classList.add('compacto');
  }

  // ---- Engrenagem de Configurações (⚙️ Gemini 4 Live API)
  const elModalCfg = $('modal-config-ia');
  const elCfgKey = $('cfg-gemini-key');
  const elCfgModel = $('cfg-gemini-model');
  const elCfgModelCustom = $('cfg-gemini-model-custom');
  const elCfgVol = $('cfg-ia-vol');
  const elCfgVolTxt = $('cfg-ia-vol-txt');
  const elCfgMic = $('cfg-ia-mic');
  const elCfgDebate = $('cfg-ia-debate');
  const elCfgFallback = $('cfg-ia-fallback');
  const elCfgStatus = $('cfg-ia-status');
  const elCfgBadge = $('cfg-key-badge');
  const elBtnConfigIA = $('btn-config-ia');
  const elSalaConfigIA = $('sala-config-ia');

  function atualizarIndicadorChaveIA() {
    const ok = ConfigIA.temChave();
    const cfg = ConfigIA.obter();
    elBtnConfigIA?.classList.toggle('chave-ok', ok);
    if (elSalaConfigIA) elSalaConfigIA.textContent = ok ? '⚙️ IA ✓' : '⚙️ IA';
    if (elCfgBadge) {
      elCfgBadge.textContent = ok ? 'Configurada ✓' : 'Não configurada';
      elCfgBadge.style.color = ok ? '#4ade80' : '#fbbf24';
    }
    const elModTag = $('ia-modelo-tag');
    if (elModTag) elModTag.textContent = cfg.modelo;
  }

  function definirStatusCfg(msg, tipo = '') {
    if (!elCfgStatus) return;
    elCfgStatus.textContent = msg;
    elCfgStatus.className = tipo;
  }

  function preencherModalCfg() {
    const cfg = ConfigIA.obter();
    if (elCfgKey) elCfgKey.value = cfg.apiKey || '';
    const opcoes = ['gemini-4-live', 'gemini-3.8-live', 'gemini-2.5-flash-native-audio-latest'];
    if (opcoes.includes(cfg.modelo)) {
      if (elCfgModel) elCfgModel.value = cfg.modelo;
      elCfgModelCustom?.classList.add('oculto');
    } else {
      if (elCfgModel) elCfgModel.value = 'custom';
      if (elCfgModelCustom) {
        elCfgModelCustom.value = cfg.modelo;
        elCfgModelCustom.classList.remove('oculto');
      }
    }
    const pctVol = Math.round((cfg.volumeMestre ?? 1) * 100);
    if (elCfgVol) elCfgVol.value = String(pctVol);
    if (elCfgVolTxt) elCfgVolTxt.textContent = `${pctVol}%`;
    if (elCfgMic) elCfgMic.value = cfg.modoMic || 'toggle';
    if (elCfgDebate) elCfgDebate.checked = cfg.debateAuto !== false;
    if (elCfgFallback) elCfgFallback.checked = cfg.vozFallback !== false;
    atualizarIndicadorChaveIA();
  }

  function obterModeloSelecionado() {
    if (elCfgModel?.value === 'custom') {
      return (elCfgModelCustom?.value || '').trim() || 'gemini-4-live';
    }
    return elCfgModel?.value || 'gemini-4-live';
  }

  function abrirConfigIA() {
    teclas.clear();
    preencherModalCfg();
    definirStatusCfg(ConfigIA.temChave()
      ? 'Chave ativa no navegador. Você pode testar ou atualizar abaixo.'
      : 'Cole sua chave do Google AI Studio para ativar voz ao vivo com Gemini 4 Live.');
    elModalCfg?.classList.remove('oculto');
  }

  function fecharConfigIA() {
    elModalCfg?.classList.add('oculto');
    teclas.clear();
  }

  elBtnConfigIA && (elBtnConfigIA.onclick = abrirConfigIA);
  elSalaConfigIA && (elSalaConfigIA.onclick = abrirConfigIA);
  $('cfg-ia-fechar') && ($('cfg-ia-fechar').onclick = fecharConfigIA);
  elModalCfg?.addEventListener('click', e => { if (e.target === elModalCfg) fecharConfigIA(); });

  elCfgModel?.addEventListener('change', () => {
    elCfgModelCustom?.classList.toggle('oculto', elCfgModel.value !== 'custom');
  });
  elCfgVol?.addEventListener('input', () => {
    if (elCfgVolTxt) elCfgVolTxt.textContent = `${elCfgVol.value}%`;
  });
  $('cfg-key-vis')?.addEventListener('click', () => {
    if (!elCfgKey) return;
    elCfgKey.type = elCfgKey.type === 'password' ? 'text' : 'password';
  });

  $('cfg-ia-salvar')?.addEventListener('click', () => {
    motorAudioIA.desbloquear();
    const salvo = ConfigIA.salvar({
      apiKey: elCfgKey?.value || '',
      modelo: obterModeloSelecionado(),
      volumeMestre: Number(elCfgVol?.value ?? 100) / 100,
      modoMic: elCfgMic?.value || 'toggle',
      debateAuto: !!elCfgDebate?.checked,
      vozFallback: !!elCfgFallback?.checked,
    });
    atualizarIndicadorChaveIA();
    definirStatusCfg(
      salvo.apiKey ? `Configurações salvas! Modelo: ${salvo.modelo}.` : 'Preferências salvas (sem chave API).',
      salvo.apiKey ? 'ok' : ''
    );
    mostrarToast(salvo.apiKey ? '⚙️ Chave Gemini 4 Live salva!' : '⚙️ Configurações de IA salvas');
  });

  $('cfg-ia-limpar')?.addEventListener('click', () => {
    if (elCfgKey) elCfgKey.value = '';
    ConfigIA.salvar({ apiKey: '' });
    atualizarIndicadorChaveIA();
    definirStatusCfg('Chave removida do navegador.', '');
    mostrarToast('🗑️ Chave da API removida');
  });

  $('cfg-ia-testar')?.addEventListener('click', async () => {
    const chave = (elCfgKey?.value || '').trim();
    const mod = obterModeloSelecionado();
    definirStatusCfg(`⏳ Testando conexão em tempo real com ${mod}…`, '');
    const res = await testarConexaoGeminiLive(chave, mod);
    if (res.ok) {
      definirStatusCfg(`✅ Conectado ao ${res.modelo} em ${res.ms} ms! Clique em Salvar para aplicar.`, 'ok');
    } else {
      definirStatusCfg(`❌ ${res.erro}`, 'err');
    }
  });

  atualizarIndicadorChaveIA();

  const selTp = $('select-teleporte');
  for (const pt of PONTOS_TELEPORTE) {
    const opt = document.createElement('option');
    opt.value = pt.id; opt.textContent = `📍 ${pt.nome}`;
    selTp.appendChild(opt);
  }
  selTp.onchange = () => {
    const pt = PONTOS_TELEPORTE.find(p => p.id === selTp.value);
    if (pt) teleportar(pt);
    selTp.blur();
  };

  // Controles touch (celulares/tablets em modo horizontal e vertical)
  const joyBase = $('joy-base'), joyKnob = $('joy-knob');
  let joyId = null, joyCx = 0, joyCy = 0;
  joyBase.addEventListener('pointerdown', e => {
    e.stopPropagation();
    joyId = e.pointerId; joyBase.setPointerCapture(joyId);
    const r = joyBase.getBoundingClientRect();
    joyCx = r.left + r.width / 2; joyCy = r.top + r.height / 2;
  });
  joyBase.addEventListener('pointermove', e => {
    if (e.pointerId !== joyId) return;
    const maxR = 40;
    const dx = e.clientX - joyCx, dy = e.clientY - joyCy;
    const d = Math.hypot(dx, dy);
    const nx = d > maxR ? (dx / d) * maxR : dx;
    const ny = d > maxR ? (dy / d) * maxR : dy;
    joyKnob.style.transform = `translate(${nx}px, ${ny}px)`;
    touch.mx = nx / maxR; touch.mz = ny / maxR;
  });
  const resetJoy = () => { joyId = null; joyKnob.style.transform = 'translate(0,0)'; touch.mx = 0; touch.mz = 0; };
  joyBase.addEventListener('pointerup', resetJoy);
  joyBase.addEventListener('pointercancel', resetJoy);

  function bindSegurar(id, onChange) {
    const el = $(id);
    if (!el) return;
    let pid = null;
    el.addEventListener('pointerdown', e => {
      e.stopPropagation(); e.preventDefault();
      pid = e.pointerId;
      try { el.setPointerCapture(pid); } catch (_) {}
      el.classList.add('ativo');
      onChange(true);
    });
    const soltar = e => {
      if (pid !== null && e.pointerId !== pid) return;
      pid = null;
      el.classList.remove('ativo');
      onChange(false);
    };
    el.addEventListener('pointerup', soltar);
    el.addEventListener('pointercancel', soltar);
  }

  const acionarInteracaoOuEntrar = () => { const it = interacaoAtual(); if (it) it.fazer(); else entrarOuSairVeiculo(); };
  $('touch-entrar').onclick = acionarInteracaoOuEntrar;
  elPrompt?.addEventListener('click', e => { e.stopPropagation(); acionarInteracaoOuEntrar(); });
  $('touch-mirar').onclick = () => { if (mira.ativa) sairMira(true); else entrarMira(true); };
  $('touch-recarregar').onclick = () => { som.desbloquear(); armas.recarregar(); };
  $('touch-sair').onclick = entrarOuSairVeiculo;
  bindSegurar('touch-pular', v => { touch.pular = v; });
  bindSegurar('touch-grau', v => { touch.grau = v; });
  bindSegurar('touch-babalu', v => { touch.babalu = v; });
  /** botão único da máquina: cavar → levantar → despejar (ou vibrar, no rolo) */
  function acionarFerramenta() { const v = jogador.veiculo; if (v && ctrlMaquina.acionar(v)) atualizarBotaoFerr(); }
  function atualizarBotaoFerr() { const n = ctrlMaquina.proxima(jogador.veiculo), b = $('btn-ferramenta'); b.classList.toggle('oculto', !n); if (n) b.querySelector('b').textContent = n; }
  $('btn-ferramenta').onclick = () => { som.desbloquear(); acionarFerramenta(); };
  let tToqueCorrer = 0;
  bindSegurar('touch-correr', v => {
    touch.correr = v;
    if (v) {
      tToqueCorrer = performance.now();
      if (jogador.agachado) { jogador.agachado = false; sincronizarBotoesPata(); }
    } else if (performance.now() - tToqueCorrer < 240) {
      jogador.sprintTravado = !jogador.sprintTravado;
      if (jogador.sprintTravado) jogador.agachado = false;
      sincronizarBotoesPata();
    }
  });
  bindSegurar('touch-agachar', v => { if (v) alternarAgachar(); });
  bindSegurar('touch-rolar', v => { if (v) iniciarRolamento(); });
  bindSegurar('touch-esq', v => { touch.esq = v; });
  bindSegurar('touch-dir', v => { touch.dir = v; });
  bindSegurar('touch-acel', v => { touch.acel = v; });
  bindSegurar('touch-freio', v => { touch.freio = v; });
  bindSegurar('touch-drift', v => { touch.drift = v; });
  bindSegurar('touch-ferr-mais', v => { touch.ferrMais = v; });
  bindSegurar('touch-ferr-menos', v => { touch.ferrMenos = v; });
  $('touch-ferr-eixo').onclick = () => {
    const fe = jogador.veiculo?.api?.ferr; if (!fe) return;
    if (fe.eixos[0].id === 'vibracao') { fe.definir(0, fe.eixos[0].v > 0.5 ? 0 : 1); mostrarToast(fe.eixos[0].v > 0.5 ? 'Vibração LIGADA' : 'Vibração desligada'); return; }
    touch.ferrEixo = ((touch.ferrEixo || 0) + 1) % fe.eixos.length; atualizarBotaoEixo();
  };
  function atualizarBotaoEixo() { const fe = jogador.veiculo?.api?.ferr; if (fe) $('touch-ferr-eixo').textContent = fe.eixos[0].id === 'vibracao' ? 'Vibrar' : fe.eixos[touch.ferrEixo || 0].nome; }
  $('touch-arma').onclick = () => {                                              // passa pelas armas que você já tem
    const ordem = [null, 'pistola', 'metralhadora', 'sniper', 'fuzil_plasma'].filter(id => !id || armas.possui.has(id));
    if (ordem.length === 1) { mostrarToast('Você ainda não tem armas: procure os ícones P, M e S no minimapa.'); return; }
    trocarArma(ordem[(ordem.indexOf(armas.atual) + 1) % ordem.length] ?? armas.atual);
  };
  bindSegurar('touch-atirar', v => {
    if (armas.ativa) armas.gatilho(v);
    else if (fases.bombeiro?.ativa) jatoToque = v;               // bombeiro: segurar = jato
    else if (v) desferirGolpe();
  });
  $('touch-ferramenta')?.addEventListener('click', () => { som.desbloquear(); fases.bombeiro?.trocarFerramenta(); });

  // ---- Mapa: fundo da cidade desenhado uma vez (ruas, rodovia, aeroporto, quadras, prédios pela altura), minimapa redondo que gira
  //      com a câmera e aproxima/afasta com a velocidade, e o mapa grande (Tab ou toque no minimapa) com teleporte pelos pontos.
  const MAPA = { x0: -90, z0: -280, x1: 640, z1: 700, px: 2 };
  const fundoMapa = (() => {
    const c = document.createElement('canvas'); c.width = (MAPA.x1 - MAPA.x0) * MAPA.px; c.height = (MAPA.z1 - MAPA.z0) * MAPA.px;
    const g = c.getContext('2d'), P = MAPA.px, X = x => (x - MAPA.x0) * P, Z = z => (z - MAPA.z0) * P, info = cidade.mapaInfo;
    g.fillStyle = '#15281e'; g.fillRect(0, 0, c.width, c.height);                                   // campo
    g.fillStyle = '#1f3a2a'; g.fillRect(X(2.5 * TILE), Z(1.5 * TILE), 31.5 * TILE * P, 33.5 * TILE * P);   // bairros
    // ruas (células de 12 m): primeiro o contorno escuro (1,2 m para cada lado), depois o asfalto claro, depois a faixa central amarela tracejada
    const cels = [...info.RUA].map(cel => cel.split(',').map(Number)), ruaSet = info.RUA, rotCx = X(info.ROT[0] * TILE), rotCz = Z(info.ROT[1] * TILE);
    g.fillStyle = '#0a1410';
    for (const [gx, gz] of cels) g.fillRect(X(gx * TILE - TILE / 2) - 3, Z(gz * TILE - TILE / 2) - 3, TILE * P + 7, TILE * P + 7);
    g.beginPath(); g.arc(rotCx, rotCz, 1.5 * TILE * P + 3, 0, 7); g.fill();
    g.fillStyle = '#9aa5b5';
    for (const [gx, gz] of cels) g.fillRect(X(gx * TILE - TILE / 2), Z(gz * TILE - TILE / 2), TILE * P + 1, TILE * P + 1);
    g.beginPath(); g.arc(rotCx, rotCz, 1.5 * TILE * P, 0, 7); g.fill();
    g.fillStyle = '#1f3a2a'; g.beginPath(); g.arc(rotCx, rotCz, 0.7 * TILE * P, 0, 7); g.fill();       // ilha da rotatória
    g.strokeStyle = 'rgba(250,204,21,0.85)'; g.lineWidth = 1.6; g.setLineDash([7, 6]); g.beginPath();
    for (const [gx, gz] of cels) {
      if (ruaSet.has((gx + 1) + ',' + gz)) { g.moveTo(X(gx * TILE), Z(gz * TILE)); g.lineTo(X((gx + 1) * TILE), Z(gz * TILE)); }
      if (ruaSet.has(gx + ',' + (gz + 1))) { g.moveTo(X(gx * TILE), Z(gz * TILE)); g.lineTo(X(gx * TILE), Z((gz + 1) * TILE)); }
    }
    g.stroke(); g.setLineDash([]);
    g.fillStyle = '#0a1410'; g.fillRect(X(info.RX - 16) - 3, Z(-260), 32 * P + 6, 1020 * P);
    g.fillStyle = '#8e99a9'; g.fillRect(X(info.RX - 16), Z(-260), 32 * P, 1020 * P);                // rodovia
    g.strokeStyle = '#facc15'; g.lineWidth = 2; g.beginPath(); g.moveTo(X(info.RX), Z(-260)); g.lineTo(X(info.RX), Z(760)); g.stroke();
    g.fillStyle = '#6b7280'; g.fillRect(X(60), Z(info.PISTA - 16), 480 * P, 32 * P);                // pista do aeroporto
    g.strokeStyle = '#e5e7eb'; g.setLineDash([14, 10]); g.beginPath(); g.moveTo(X(70), Z(info.PISTA)); g.lineTo(X(530), Z(info.PISTA)); g.stroke(); g.setLineDash([]);
    const sv = info.selva;                                                                             // selva, clareira e lagoa
    if (sv) { g.fillStyle = '#14532d'; g.fillRect(X(sv.minX), Z(sv.minZ), (sv.maxX - sv.minX) * P, (sv.maxZ - sv.minZ) * P);
      g.fillStyle = '#785c3e'; g.beginPath(); g.arc(X(sv.cx), Z(sv.cz), (sv.clareiraR || 32) * P, 0, 7); g.fill();
      g.fillStyle = '#0d9488'; g.beginPath(); g.arc(X(sv.lagoX), Z(sv.lagoZ), sv.lagoR * P, 0, 7); g.fill(); }
    g.fillStyle = '#8a6a48'; g.fillRect(X(140), Z(-30), 80 * P, 45 * P);                            // canteiro
    g.fillStyle = '#16a34a'; g.fillRect(X(40.5 * TILE - 48), Z(7 * TILE - 36), 96 * P, 72 * P);     // estádio
    // prédios e obstáculos pela altura (só o que tem área de prédio: postes e árvores ficam de fora)
    for (const b of cidade.colisores) {
      const w = b.maxX - b.minX, d = b.maxZ - b.minZ; if (w * d < 8) continue;
      const h = b.maxY ?? 4, k = Math.min(1, h / 40);
      g.fillStyle = `rgb(${Math.round(150 - 70 * k)},${Math.round(160 - 60 * k)},${Math.round(180 - 40 * k)})`;
      g.fillRect(X(b.minX), Z(b.minZ), w * P, d * P);
      g.strokeStyle = 'rgba(15,23,42,0.6)'; g.lineWidth = 1; g.strokeRect(X(b.minX), Z(b.minZ), w * P, d * P);
    }
    return c;
  })();
  // ícone redondo com letra/emoji, preso à borda quando fora do mapa
  function iconeMapa(ctx, x, y, cor, letra, r, W, H, prender = true) {
    if (prender) { x = Math.max(r + 2, Math.min(W - r - 2, x)); y = Math.max(r + 2, Math.min(H - r - 2, y)); }
    ctx.fillStyle = cor; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,.6)'; ctx.lineWidth = 1.5; ctx.stroke();
    if (letra) { ctx.fillStyle = '#0b1220'; ctx.font = `900 ${Math.round(r * 1.3)}px system-ui, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(letra, x, y + 0.5); }
  }
  function marcadoresMapa(ctx, toMM, W, H, esc, prender) {
    for (const v of veiculos) {                                                      // veículos dirigíveis
      if (v === jogador.veiculo) continue;
      const [vx, vz] = toMM(v.x, v.z); if (!prender && (vx < 0 || vz < 0 || vx > W || vz > H)) continue;
      if (vx < -10 || vz < -10 || vx > W + 10 || vz > H + 10) continue;
      ctx.fillStyle = v.ehPolicia ? '#38bdf8' : v.moto ? '#f43f5e' : v.maquina ? '#f59e0b' : '#fbbf24';
      ctx.beginPath(); ctx.arc(vx, vz, Math.max(2.6, esc * 1.4), 0, Math.PI * 2); ctx.fill();
    }
    const [tx, tz] = toMM(trexState.x, trexState.z);                                // T. rex
    iconeMapa(ctx, tx, tz, '#ef4444', '', 4.5 + Math.sin(performance.now() / 200), W, H, false);
    missao.desenharMinimapa(ctx, toMM, W, H);
    interiores.desenharMinimapa(ctx, toMM, W, H);
    fases.desenharMinimapa(ctx, toMM, W, H);
    const ev = vida2.ev?.alvo; if (ev) { const [cx, cz] = toMM(ev.x, ev.z); iconeMapa(ctx, cx, cz, '#facc15', '★', 7, W, H, true); }
  }
  // ---- GPS: rota pelas ruas até o alvo (busca em largura nas células de rua) e nome do lugar
  const RUAS = cidade.mapaInfo.RUA, elZona = $('mm-zona');
  const gps = { rota: null, x: 0, z: 0, ax: 1e9, az: 1e9, t: 0, dist: 0, alvo: null };
  function celRuaPerto(x, z, max = 3) {
    const cx = Math.round(x / TILE), cz = Math.round(z / TILE); let melhor = null, md = 1e9;
    for (let dz = -max; dz <= max; dz++) for (let dx = -max; dx <= max; dx++) {
      const gx = cx + dx, gz = cz + dz; if (!RUAS.has(gx + ',' + gz)) continue;
      const d = Math.hypot(gx * TILE - x, gz * TILE - z); if (d < md) { md = d; melhor = [gx, gz]; }
    }
    return melhor;
  }
  function rotaPelasRuas(x0, z0, x1, z1) {
    const a = celRuaPerto(x0, z0), b = celRuaPerto(x1, z1); if (!a || !b) return null;
    const kb = b[0] + ',' + b[1], veio = new Map([[a[0] + ',' + a[1], null]]), fila = [a];
    for (let i = 0; i < fila.length; i++) {
      const [gx, gz] = fila[i], k = gx + ',' + gz; if (k === kb) break;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = (gx + dx) + ',' + (gz + dz); if (veio.has(n) || !RUAS.has(n)) continue; veio.set(n, k); fila.push([gx + dx, gz + dz]); }
    }
    if (!veio.has(kb)) return null;
    const pts = []; for (let k = kb; k; k = veio.get(k)) { const [gx, gz] = k.split(',').map(Number); pts.push([gx * TILE, gz * TILE]); }
    pts.reverse(); pts.unshift([x0, z0]); pts.push([x1, z1]); return pts;
  }
  /** para onde o jogador deve ir agora: item da fase, cena da missão do refém ou o checkpoint (null na Lua/Marte, no cachorro e na missão em intro/fim) */
  function alvoGPS() {
    if (lua.ativa || supMarte.ativa) return null;
    if (vida2.ev) return { x: vida2.ev.alvo.x, z: vida2.ev.alvo.z, cor: '#facc15' };
    if (ehCao()) return null;
    if (fases.ativa && fases.ativa !== 'exploracao') {
      let melhor = null, md = 1e9; for (const it of fases.itens) { if (it.feito) continue; const d = Math.hypot(it.x - jogador.x, it.z - jogador.z); if (d < md) { md = d; melhor = it; } }
      return melhor ? { x: melhor.x, z: melhor.z, cor: '#38bdf8' } : null;
    }
    if (missao.estado === 'ativa' || missao.estado === 'percebeu') return { x: CENA.x, z: CENA.z, cor: '#ef4444' };
    if (missaoEmCurso()) return null;
    return null;
  }
  function zonaNome(x, z) {
    const info = cidade.mapaInfo, sv = info.selva;
    if (sv && x > sv.minX && x < sv.maxX && z > sv.minZ && z < sv.maxZ) return '🦖 Selva do T. rex';
    if (Math.abs(x - info.RX) < 20) return 'Rodovia';
    if (z > info.PISTA - 60 && x > 40 && x < 560) return 'Aeroporto';
    let melhor = null, md = 1e9; for (const p of PONTOS_TELEPORTE) { const d = Math.hypot(p.x - x, p.z - z); if (d < md) { md = d; melhor = p; } }
    if (melhor && md < 70) return melhor.nome;
    return x > 2.5 * TILE && x < 34 * TILE && z > 1.5 * TILE && z < 35 * TILE ? 'Cidade Hryz' : 'Campo';
  }
  function tracarRota(ctx, toMM, S) {
    const r = gps.rota; if (!r || r.length < 2) return;
    ctx.save(); ctx.lineJoin = ctx.lineCap = 'round'; ctx.beginPath();
    r.forEach(([wx, wz], i) => { const [mx, my] = toMM(wx, wz); if (i) ctx.lineTo(mx, my); else ctx.moveTo(mx, my); });
    ctx.strokeStyle = 'rgba(8,12,24,0.9)'; ctx.lineWidth = 7 * S; ctx.stroke();
    ctx.strokeStyle = gps.alvo?.cor || '#38bdf8'; ctx.lineWidth = 4 * S; ctx.stroke();
    ctx.restore();
  }
  const mmAnt = { x: 1e9, z: 1e9, yaw: 9, t: 0 };
  function desenharMinimapa(px, pz) {
    const agoraMM = performance.now();
    // parado e sem girar a câmera, o desenho não muda: refaz só a cada 0,45 s (poupa o celular)
    if (Math.abs(px - mmAnt.x) < 0.12 && Math.abs(pz - mmAnt.z) < 0.12 && Math.abs(anguloDiff(mmAnt.yaw, camYaw)) < 0.004 && agoraMM - mmAnt.t < 450) return;
    mmAnt.x = px; mmAnt.z = pz; mmAnt.yaw = camYaw; mmAnt.t = agoraMM;
    const W = elMinimap.width, H = elMinimap.height, ctx = mmCtx;
    const vel = Math.abs(jogador.veiculo?.vel || 0);
    const esc = (W / 150) * THREE.MathUtils.lerp(1.05, 0.5, Math.min(1, vel / 35));   // px por metro: afasta quando corre
    const yaw = camYaw, fx = Math.sin(yaw), fz = Math.cos(yaw), rx = -Math.cos(yaw), rz = Math.sin(yaw);
    const toMM = (wx, wz) => { const dx = wx - px, dz = wz - pz; return [W / 2 + (dx * rx + dz * rz) * esc, H / 2 - (dx * fx + dz * fz) * esc]; };
    ctx.save(); ctx.clearRect(0, 0, W, H);
    ctx.beginPath(); ctx.arc(W / 2, H / 2, W / 2 - 1, 0, Math.PI * 2); ctx.clip();
    ctx.fillStyle = '#1d3a2a'; ctx.fillRect(0, 0, W, H);
    // fundo: mesma transformação do toMM aplicada à imagem (mundo → tela)
    ctx.save();
    ctx.setTransform(rx * esc, -fx * esc, rz * esc, -fz * esc, W / 2 - (px * rx + pz * rz) * esc, H / 2 + (px * fx + pz * fz) * esc);
    ctx.drawImage(fundoMapa, MAPA.x0, MAPA.z0, MAPA.x1 - MAPA.x0, MAPA.z1 - MAPA.z0);
    ctx.restore();
    if (ehNoite) { ctx.fillStyle = 'rgba(2,6,23,0.35)'; ctx.fillRect(0, 0, W, H); }
    const S = W / 150;
    // cone de visão: para onde a câmera olha (o mapa gira com ela, então aponta sempre para cima)
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.moveTo(W / 2, H / 2); ctx.arc(W / 2, H / 2, W * 0.4, -Math.PI / 2 - 0.62, -Math.PI / 2 + 0.62); ctx.closePath(); ctx.fill();
    // rota até o alvo, pelas ruas
    const alvo = alvoGPS(); gps.alvo = alvo;
    if (alvo) {
      if (!gps.rota || Math.hypot(px - gps.ax, pz - gps.az) > 14 || Math.hypot(alvo.x - gps.x, alvo.z - gps.z) > 1 || agoraMM - gps.t > 4000) {
        gps.rota = rotaPelasRuas(px, pz, alvo.x, alvo.z) || [[px, pz], [alvo.x, alvo.z]]; gps.x = alvo.x; gps.z = alvo.z; gps.ax = px; gps.az = pz; gps.t = agoraMM;
      }
      gps.rota[0] = [px, pz]; gps.dist = Math.hypot(alvo.x - px, alvo.z - pz);
      tracarRota(ctx, toMM, S);
      const [tx, ty] = toMM(alvo.x, alvo.z), ddx = tx - W / 2, ddy = ty - H / 2, R = W / 2 - 13 * S;
      if (Math.hypot(ddx, ddy) > R) {                                                    // alvo fora do mapa: seta na borda apontando para ele
        const ang = Math.atan2(ddy, ddx), ex = W / 2 + Math.cos(ang) * R, ey = H / 2 + Math.sin(ang) * R;
        ctx.save(); ctx.translate(ex, ey); ctx.rotate(ang); ctx.fillStyle = alvo.cor; ctx.strokeStyle = '#0b1220'; ctx.lineWidth = 2 * S;
        ctx.beginPath(); ctx.moveTo(9 * S, 0); ctx.lineTo(-5 * S, -7 * S); ctx.lineTo(-2 * S, 0); ctx.lineTo(-5 * S, 7 * S); ctx.closePath(); ctx.stroke(); ctx.fill(); ctx.restore();
      }
    } else gps.rota = null;
    marcadoresMapa(ctx, toMM, W, H, esc, true);
    vidaCao?.desenharMinimapa(ctx, toMM, W, H, W / 150);
    // jogador no centro, apontando para onde ele (ou o veículo) olha em relação à câmera
    const ang = (jogador.veiculo ? jogador.veiculo.ry : jogador.ry) - yaw;
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(-ang); const s = W / 150;
    ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#0b1220'; ctx.lineWidth = 2 * s;
    ctx.beginPath(); ctx.moveTo(0, -8 * s); ctx.lineTo(6 * s, 7 * s); ctx.lineTo(0, 3.5 * s); ctx.lineTo(-6 * s, 7 * s); ctx.closePath(); ctx.stroke(); ctx.fill();
    ctx.restore();
    // norte
    const [nx, ny] = [W / 2 + (0 * rx - 1 * rz) * (W / 2 - 10 * s), H / 2 - (0 * fx - 1 * fz) * (W / 2 - 10 * s)];
    iconeMapa(ctx, nx, ny, 'rgba(15,23,42,0.85)', '', 8 * s, W, H, false);
    ctx.fillStyle = '#f8fafc'; ctx.font = `900 ${Math.round(10 * s)}px system-ui`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('N', nx, ny + 0.5);
    if (alvo) {                                                                          // distância até o alvo (embaixo, dentro do círculo)
      const txt = gps.dist >= 1000 ? (gps.dist / 1000).toFixed(1) + ' km' : Math.round(gps.dist / 5) * 5 + ' m';
      ctx.font = `800 ${Math.round(9.5 * s)}px system-ui`; const tw = ctx.measureText(txt).width + 10 * s;
      ctx.fillStyle = 'rgba(11,18,32,0.82)'; ctx.beginPath(); (ctx.roundRect ? ctx.roundRect.bind(ctx) : ctx.rect.bind(ctx))(W / 2 - tw / 2, H - 25 * s, tw, 14 * s, 7 * s); ctx.fill();
      ctx.fillStyle = alvo.cor; ctx.fillText(txt, W / 2, H - 17.5 * s);
    }
    ctx.restore();
    if (elZona) { const z = zonaNome(px, pz); if (elZona.textContent !== z) elZona.textContent = z; }
    ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(W / 2, H / 2, W / 2 - 1, 0, Math.PI * 2); ctx.stroke();
  }
  // mapa grande (norte para cima) com os pontos de teleporte clicáveis
  const elMapaG = $('mapa-grande'), cvMapaG = $('mapa-grande-cv'), elMapaPts = $('mapa-grande-pts');
  let mapaAberto = false;
  function desenharMapaGrande() {
    const r = cvMapaG.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
    cvMapaG.width = Math.round(r.width * dpr); cvMapaG.height = Math.round(r.height * dpr);
    const W = cvMapaG.width, H = cvMapaG.height, ctx = cvMapaG.getContext('2d');
    const V = { x0: -40, x1: 620, z0: -50, z1: 610 };                               // recorte com a cidade, a selva e o aeroporto
    const esc = Math.min(W / (V.x1 - V.x0), H / (V.z1 - V.z0)), ox = (W - (V.x1 - V.x0) * esc) / 2 - (V.x0 - MAPA.x0) * esc, oz = (H - (V.z1 - V.z0) * esc) / 2 - (V.z0 - MAPA.z0) * esc;
    const toMM = (wx, wz) => [ox + (wx - MAPA.x0) * esc, oz + (wz - MAPA.z0) * esc];
    ctx.fillStyle = '#1d3a2a'; ctx.fillRect(0, 0, W, H);
    ctx.drawImage(fundoMapa, ox, oz, (MAPA.x1 - MAPA.x0) * esc, (MAPA.z1 - MAPA.z0) * esc);
    if (gps.rota) tracarRota(ctx, toMM, dpr * 0.8);
    marcadoresMapa(ctx, toMM, W, H, esc, false);
    const [jx, jz] = toMM(jogador.veiculo ? jogador.veiculo.x : jogador.x, jogador.veiculo ? jogador.veiculo.z : jogador.z), a = jogador.veiculo ? jogador.veiculo.ry : jogador.ry;
    ctx.save(); ctx.translate(jx, jz); ctx.rotate(-a + Math.PI); ctx.fillStyle = '#fff'; ctx.strokeStyle = '#0b1220'; ctx.lineWidth = 2.5 * dpr; const k = 1.6 * dpr;
    ctx.beginPath(); ctx.moveTo(0, -9 * k); ctx.lineTo(7 * k, 8 * k); ctx.lineTo(0, 4 * k); ctx.lineTo(-7 * k, 8 * k); ctx.closePath(); ctx.stroke(); ctx.fill(); ctx.restore();
    // botões dos pontos (HTML por cima do canvas, para o toque)
    // um ponto clicável em cada lugar e o nome ao lado, sem um nome cobrir o outro (tenta acima, abaixo, direita, esquerda)
    elMapaPts.innerHTML = ''; const ocup = [];
    for (const pt of PONTOS_TELEPORTE) {
      const [x, y] = toMM(pt.x, pt.z), cx = x / dpr, cy = y / dpr;
      const ir = ev => { ev.stopPropagation(); if (missaoEmCurso()) { mostrarToast('Termine a missão antes de viajar.'); return; } fecharMapa(); teleportar(pt); };
      const pino = document.createElement('button'); pino.className = 'mapa-pino'; pino.style.left = cx + 'px'; pino.style.top = cy + 'px'; pino.title = pt.nome; pino.onclick = ir; elMapaPts.appendChild(pino);
      const b = document.createElement('button'); b.className = 'mapa-pt'; b.textContent = pt.nome; b.onclick = ir; elMapaPts.appendChild(b);
      const w = b.offsetWidth + 4, h = b.offsetHeight + 2;
      const opc = [[cx - w / 2, cy - h - 9], [cx - w / 2, cy + 9], [cx + 10, cy - h / 2], [cx - w - 10, cy - h / 2], [cx - w / 2, cy - 2 * h - 12], [cx - w / 2, cy + h + 12]];
      let [bx, by] = opc[0];
      for (const [qx, qy] of opc) { if (!ocup.some(o => qx < o[0] + o[2] && qx + w > o[0] && qy < o[1] + o[3] && qy + h > o[1])) { bx = qx; by = qy; break; } }
      ocup.push([bx, by, w, h]); b.style.left = bx + 'px'; b.style.top = by + 'px';
    }
  }
  function abrirMapa() { if (modo !== 'jogo') return; mapaAberto = true; elMapaG.classList.remove('oculto'); desenharMapaGrande(); }
  function fecharMapa() { mapaAberto = false; elMapaG.classList.add('oculto'); }
  function alternarMapa() { mapaAberto ? fecharMapa() : abrirMapa(); }
  elMinimap.addEventListener('click', abrirMapa);
  elMapaG.addEventListener('click', e => { if (e.target === elMapaG || e.target.id === 'mapa-grande-fechar') fecharMapa(); });
  addEventListener('resize', () => { if (mapaAberto) desenharMapaGrande(); });

  // ---- Abertura (passeio pulável pela cidade) → Sala (personagem, veículo e local) → Jogo
  let modo = 'jogo';
  let camFixa = null;                                                       // câmera parada (miniaturas e testes)
  for (const v of veiculos) v.vaga = { x: v.x, z: v.z, ry: v.ry };          // vaga original de cada veículo
  for (const v of veiculos) if (v.moto) estacionarMoto(v);
  [jogador.x, jogador.z] = lugarLivre(jogador.x, jogador.z, 0.45);              // começo do jogo fora dos carros estacionados
  for (const v of veiculos) {
    danoVeiculo(v, efeitos, { aoExplodir: q => {
      const dj = Math.hypot(jogador.x - q.x, jogador.z - q.z);
      if (jogador.veiculo === q) { sairSemAnimar(); persAtual.inst.obj.visible = true; vida.dano(55, 'explosão'); }
      else if (dj < 7) vida.dano(60 * (1 - dj / 7), 'explosão');
      for (const o of veiculos) if (o !== q && Math.hypot(o.x - q.x, o.z - q.z) < 6) o.dano?.(25);
      mostrarToast(`💥 ${q.nome} explodiu!`);
    } });
    v.aoVoltar = () => { if (jogador.veiculo === v) return false; colocarVeiculo(v, v.vaga.x, v.vaga.z, v.vaga.ry); return true; };
  }
  const abertura = new Abertura(camera, {
    aoTerminar: () => entrarSala(),
    aoPlano: (local, plano) => {
      veiculoPolicia.sirene = !!plano.sirene;
      if (plano.trex && trexState.carregado) {
        trexState.estado = 'rugindo'; trexState.timerEstado = 2.3;
        som.tocarRugidoTrex(0.8);
      }
    },
    estado: () => ({ trex: trexState.carregado ? { x: trexState.x, z: trexState.z, rumo: trexState.rumo } : null }),
  });
  const LONGE = [1e5, 0, 1e5];
  const _abAtualizar = abertura.atualizar.bind(abertura);
  abertura.atualizar = dt => {
    const r = _abAtualizar(dt);
    if (r) r.trexAlvo = r.plano.trex ? [camera.position.x, 0, camera.position.z] : LONGE;
    return r;
  };

  // moto parada: descanso lateral abaixado e inclinada para a esquerda, apoiada nele
  function estacionarMoto(v) { v.incl = 0; v.obj.rotation.set(0, v.ry, -0.11, 'YXZ'); v.api?.descanso?.(true); v.api?.esterco?.(0.35); }
  const piloto = new PilotoMoto();
  function colocarVeiculo(v, x, z, ry) {
    v.x = x; v.z = z; v.ry = ry; v.vel = 0; v.steer = 0; v.sirene = false;
    const vy = v.apenasMarte ? (supMarte?.carregado ? supMarte.altura(x, z) : 0) : 0;
    v.obj.position.set(x, vy, z); v.obj.rotation.set(0, ry, 0);
    if (v.apenasMarte) v.obj.visible = !!supMarte?.ativa;
    if (v.moto) estacionarMoto(v);
    v.api?.freio?.(false); v.api?.re?.(false);
  }
  function sairSemAnimar() {
    const v = jogador.veiculo; if (!v) return;
    jogador.veiculo = null; v.vel = 0; v.sirene = false;
    v.api?.freio?.(false); v.api?.re?.(false);
    if (v.moto) { estacionarMoto(v); persAtual?.inst.obj.rotation.set(0, v.ry, 0); }
    atualizarHudModo();
  }
  // põe o veículo escolhido no ponto do local (os outros voltam às vagas; quem estiver no caminho troca de vaga com ele)
  // e o personagem ao lado da porta do motorista
  function posicionarEscolha(esc) {
    const pt = ((esc.local === 'lua' || esc.local === 'marte')
      ? PONTOS_TELEPORTE.find(p => p.id === 'foguete')
      : PONTOS_TELEPORTE.find(p => p.id === esc.local)) || PONTOS_TELEPORTE[0];
    sairSemAnimar();
    for (const v of veiculos) colocarVeiculo(v, v.vaga.x, v.vaga.z, v.vaga.ry);
    const v = veiculos.find(o => o.id === esc.veic && !o.apenasMarte) || null;
    if (v) {
      for (const o of veiculos) if (o !== v && !o.apenasMarte && Math.hypot(o.vaga.x - pt.x, o.vaga.z - pt.z) < v.raio + o.raio + 5) colocarVeiculo(o, v.vaga.x, v.vaga.z, v.vaga.ry);
      colocarVeiculo(v, pt.x, pt.z, pt.ang);
      // personagem junto ao para-lama dianteiro esquerdo, de frente para a câmera (que fica à frente e à direita)
      const meio = v.api?.dims?.L ? v.api.dims.L / 2 : v.raio * 1.15, larg = v.api?.dims?.W ? v.api.dims.W / 2 : v.raio * 0.45;
      const fx = Math.sin(pt.ang), fz = Math.cos(pt.ang), ex = Math.cos(pt.ang), ez = -Math.sin(pt.ang);
      [jogador.x, jogador.z] = lugarLivre(pt.x + fx * meio * 0.55 + ex * (larg + 0.9), pt.z + fz * meio * 0.55 + ez * (larg + 0.9), 0.45);
    } else { [jogador.x, jogador.z] = lugarLivre(pt.x, pt.z, 0.45); }
    jogador.y = CALCADA; jogador.vy = 0; jogador.noChao = true; jogador.ry = pt.ang - 0.45;
    persAtual.inst.obj.position.set(jogador.x, jogador.y, jogador.z);
    persAtual.inst.obj.rotation.y = jogador.ry;
    if (pt.id === 'selva') garantirTrex(false);
    if (pt.id === 'foguete') lua.carregarFoguete().catch(() => {});
    const caoSala = ehCao();
    salaCentro.set(v && !caoSala ? (jogador.x + v.x) / 2 : jogador.x, 0, v && !caoSala ? (jogador.z + v.z) / 2 : jogador.z);
    salaRaio = caoSala ? 2.85 : (v ? Math.max(7.5, v.raio * 2.4 + 3.5) : 5.2);
    salaAltura = caoSala ? 1.15 : (v ? 2.2 + v.raio * 0.55 : 1.7);
    salaAlvoY = caoSala ? 0.50 : (v ? 1.0 + v.raio * 0.1 : 1.0);
    salaBase = pt.ang - (v && !caoSala ? 0.62 : 0.25); tSala = 0;
  }

  let tokenSala = 0;
  // palco 3D das abas Personagem e Veículo: o modelo escolhido rodando num pedestal (sala_palco.js); enquanto ele baixa, fica a arte
  const palco = new SalaPalco(renderer.domElement); let escPronta = null;
  // tamanho real do veículo (as partes opacas), sem a posição e o giro em que ele está estacionado: metade da diagonal, altura e centro
  const medidasDe = o => {
    const b = new THREE.Box3(), c = new THREE.Box3(), p = o.position.clone(), q = o.quaternion.clone(), z = new THREE.Vector3(), vis = o.visible; o.visible = true;       // longe do jogador ele está escondido
    o.position.set(0, 0, 0); o.quaternion.identity(); o.updateMatrixWorld(true);
    o.traverseVisible(m => { if (!m.isMesh || m.material?.transparent || m.material?.visible === false || !m.geometry?.attributes.position) return; if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); b.union(c.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld)); });
    o.position.copy(p); o.quaternion.copy(q); o.visible = vis; o.updateMatrixWorld(true); if (b.isEmpty()) return { larg: 2.4, alt: 1.5, meio: [0, 0] }; b.getSize(z); return { larg: Math.hypot(z.x, z.z) / 2, alt: Math.max(.6, Math.min(6, b.max.y)), meio: [(b.min.x + b.max.x) / 2, (b.min.z + b.max.z) / 2] };
  };
  function palcoDaSala(esc, aba) {
    if (!['pers', 'veic'].includes(aba) || !escPronta || escPronta.pers !== esc.pers || escPronta.veic !== esc.veic || !persAtual) { palco.esconder(); return false; }
    const v = aba === 'veic' && esc.veic !== 'nenhum' ? veiculos.find(o => o.id === esc.veic && !o.apenasMarte) : null; if (aba === 'veic' && esc.veic !== 'nenhum' && !v) { palco.esconder(); return false; }
    const cao = !v && ehCao(), m = sala.op.mapa.find(o => o.local === esc.local), l = sala.op.local.find(o => o.id === esc.local);
    palco.mostrar(v ? { obj: v.obj, id: v.id, ...(v.medidas ??= medidasDe(v.obj)), frente: .68 } : { obj: persAtual.inst.obj, id: esc.pers, larg: cao ? .62 : .56, alt: cao ? .82 : 1.84, frente: cao ? .75 : -.3 }, m?.cor || '#38bdf8'); palco.fundo(l?.fundo || m?.fundo || `${FUNDO}/cidade.webp`); return true;
  }
  async function aplicarEscolha(esc) {
    const token = ++tokenSala;
    sala.ocupado(true);
    try {
      const idx = Math.max(0, PERSONAGENS_DEF.findIndex(d => d.id === esc.pers));
      if (esc.pers === 'policial' && !qualAtual.personagemCompleto) { if (!usandoPersLeve) ativarPersonagemLeve(); }
      else if (usandoPersLeve || persIdx !== idx || !persAtual) await carregarPersonagem(idx);
      else pedidoPers++;                                                               // já é ele: cancela outro que ainda esteja baixando
    } catch (e) { console.warn('personagem não carregou', e); }
    if (token !== tokenSala) return;
    persAtual.inst.obj.visible = true;
    posicionarEscolha(esc); escPronta = { ...esc }; sala.ambiente();
    sala.ocupado(false);
  }

  // câmera da sala: gira devagar em volta do personagem e do carro, com o assunto fora do painel
  const salaCentro = new THREE.Vector3(146, 0, 166);
  let salaRaio = 8, salaAltura = 2.6, salaAlvoY = 1, salaBase = 0, tSala = 0;
  const _dirS = new THREE.Vector3(), _dirR = new THREE.Vector3(), _alvoS = new THREE.Vector3(), CIMA = new THREE.Vector3(0, 1, 0);
  function atualizarCamSala(dt) {
    tSala += dt;
    const salaAng = salaBase + 0.42 * Math.sin(tSala * 0.28);                                   // balanço suave em 3/4 de frente
    camera.position.set(salaCentro.x + Math.sin(salaAng) * salaRaio, salaAltura, salaCentro.z + Math.cos(salaAng) * salaRaio);
    _alvoS.set(salaCentro.x, salaAlvoY, salaCentro.z);
    _dirS.subVectors(_alvoS, camera.position).normalize();
    _dirR.crossVectors(_dirS, CIMA).normalize();
    if (innerWidth > innerHeight) _alvoS.addScaledVector(_dirR, -salaRaio * 0.22);             // texto à esquerda: assunto à direita
    _alvoS.y -= salaRaio * (innerWidth > innerHeight ? 0.1 : 0.2);                             // cartões embaixo: assunto mais para cima
    camera.lookAt(_alvoS);
    return { foco: { x: salaCentro.x, z: salaCentro.z }, trexAlvo: LONGE };
  }

  const MINI = './jogo/sala/cartas', FUNDO = './jogo/sala/fundos';   // artes feitas no Blender (jogo/sala/arte/)
  const novaArte = id => ['cidade', 'praca', 'vista', 'delegacia', 'escola', 'hospital', 'rotatoria', 'rodovia', 'condominio', 'parque'].includes(id) ? '?v=3' : ['sedan-sports', 'race', 'race-future', 'suv-luxury', 'suv'].includes(id) ? '?v=2' : '';   // arte refeita: endereço novo, para o celular não usar a guardada
  const ICONE_PERS = {
    ciber_heroi: '⚡', guerreiro_marte: '🪖', caramelo: '🐕', pastor: '🐕‍🦺', dalmata: '🐾', pug: '🐶',
    kael: '✋', policial: '👮', jovem_a: '🧑', bombeiro: '🧑‍🚒', astronauta: '👩‍🚀', operador: '👷', corredor: '🏃', silhueta: '👤',
  };
  const DESC_LOCAL = {
    delegacia: 'Comece ao lado da viatura, em frente à delegacia.',
    escola: 'Entre na escola e faça a prova da Sala 101.',
    hospital: 'Entre no plantão do hospital, ao lado da ambulância.',
    selva: 'A clareira do Rei da Selva, longe da cidade.',
    praca: 'O centro da cidade, perto de tudo e com táxi na porta.',
    rotatoria: 'A rotatória onde as avenidas se encontram.',
    rodovia: 'Reta comprida, boa para correr de carro.',
    aeroporto: 'Pista de pouso, aviões e muito espaço aberto.',
    estadio: 'O gramado e as arquibancadas do estádio.',
    vista: 'Torre em que se entra: o síndico leva você até o 52.',
    condominio: 'As casas do Jardim Hryz, atrás da portaria.',
    parque: 'Gramado, árvores e um campinho para explorar a pé.',
    canteiro: 'Máquinas, terra e a HRYZ TOWER em construção.',
    foguete: 'A plataforma de onde o foguete sai rumo à Lua.',
  };
  const sala = new Sala({
    mapa: [
      { id: 'cidade', nome: 'Hryz City', desc: 'A cidade inteira: eventos, veículos, curiosidades e missões.', icone: '🏙️', img: `${MINI}/mapa-cidade.webp`, fundo: `${FUNDO}/cidade.webp`, cor: '#38bdf8', tags: ['Mundo aberto', 'Eventos ao vivo', 'Carros para dirigir'], pers: 'jovem_a', local: 'praca', fase: 'jovem_a' },
      { id: 'pista', nome: 'Pista de corrida', desc: 'Protótipo HRYZ em três pistas com rampas, looping e parafuso. Quatro carros, três voltas.', icone: '🏁', img: `${MINI}/mapa-pista.webp`, fundo: `${FUNDO}/pista.webp`, cor: '#ff8a2a', tags: ['Looping', 'Rampas', '3 pistas'], especial: true, fase: 'pista' },
      { id: 'arena', nome: 'Arena HRYZ', desc: 'Heróis contra heróis, 3 contra 3, visto de cima. Derrube as torres e o núcleo inimigo.', icone: '⚔️', img: `${MINI}/mapa-arena.webp`, fundo: `${FUNDO}/arena.webp`, cor: '#43b4ff', tags: ['3 contra 3', 'Poderes', 'Top, Mid e Bot'], especial: true, fase: 'arena' },
      { id: 'esquina', nome: 'Tempo parado', desc: 'Uma vitrine explode na avenida. Pare o tempo, tire as pessoas de perto e volte o relógio se errar.', icone: '⏱️', img: `${MINI}/mapa-esquina.webp`, fundo: `${FUNDO}/esquina.webp`, cor: '#ff9a3d', tags: ['Parar o tempo', 'Voltar o tempo', 'Visual de cinema'], especial: true, fase: 'esquina' },
      { id: 'mare', nome: 'Maré Viva', desc: 'Dois irmãos, um navio e um recife em silêncio. Uma aventura no fundo do mar em dois capítulos.', icone: '🐠', img: `${MINI}/mapa-mare.webp`, fundo: `${FUNDO}/mare.webp`, cor: '#1fa7b8', tags: ['2 capítulos', '9 lugares', 'Tubarões e abismo'], especial: true, fase: 'mare' },
      { id: 'formigas', nome: 'Vida de Formiga', desc: 'Encolha até o tamanho de uma formiga. Seis espécies, 24 missões e um quintal que virou um mundo.', icone: '🐜', img: `${MINI}/mapa-formigas.webp`, fundo: `${FUNDO}/formigas.webp`, cor: '#d9743a', tags: ['6 espécies', '24 missões', 'Ande em qualquer parede'], especial: true, fase: 'formigas' },
      { id: 'lua', nome: 'Lua', desc: 'Base lunar, pouca gravidade e a nave que leva até Marte.', icone: '🌙', img: `${MINI}/mapa-lua.webp`, fundo: `${FUNDO}/lua.webp`, cor: '#a9c4ff', tags: ['Baixa gravidade', 'Base lunar'], pers: 'astronauta', local: 'lua', fase: 'astronauta' },
      { id: 'marte', nome: 'Marte', desc: 'Desça pela atmosfera, pouse entre as montanhas e terraforme o planeta.', icone: '🪐', img: `${MINI}/mapa-marte.webp`, fundo: `${FUNDO}/marte.webp`, cor: '#ff8a5c', tags: ['Voo e pouso', 'Terraformação'], pers: 'astronauta', local: 'marte', fase: 'astronauta' },
      { id: 'selva', nome: 'Selva do T. rex', desc: 'Enfrente o Rei da Selva numa luta em 3 etapas.', icone: '🦖', img: `${MINI}/mapa-selva.webp`, fundo: `${FUNDO}/selva.webp`, cor: '#8ee05a', pos: '8%', tags: ['Chefe em 3 etapas', 'Ponto fraco'], pers: 'kael', local: 'selva', fase: 'kael' },
      { id: 'rodovia', nome: 'Rodovia', desc: 'Corrida a pé, mais rápida que os carros, com três rivais.', icone: '⚡', img: `${MINI}/mapa-rodovia.webp${novaArte('rodovia')}`, fundo: `${FUNDO}/rodovia.webp${novaArte('rodovia')}`, cor: '#4fc3ff', tags: ['Supervelocidade', '3 rivais'], pers: 'ciber_heroi', local: 'rodovia', fase: 'ciber_heroi' },
      { id: 'canteiro', nome: 'Obra', desc: 'Escavadeira, rolo e guindaste para erguer a torre.', icone: '🏗️', img: `${MINI}/mapa-canteiro.webp`, fundo: `${FUNDO}/canteiro.webp`, cor: '#facc15', tags: ['Escavadeira', 'Guindaste'], pers: 'operador', local: 'canteiro', fase: 'operador' },
    ],
    pers: PERSONAGENS_DEF.filter(d => !d.ocultoNaSala).map(d => {
      const f = obterFaseDef(d.id);
      return {
        id: d.id, nome: d.nome, desc: f.desc, fase: f.badge,
        localPadrao: f.localPadrao, veicPadrao: f.veicPadrao,
        permiteVeic: f.permiteVeic, apenasLua: f.apenasLua,
        icone: ICONE_PERS[d.id] || '🧍', img: `${MINI}/pers-${d.id}.webp`, fundo: `${FUNDO}/pers-${d.id}.webp`,
      };
    }),
    veic: [{ id: 'nenhum', nome: 'A pé', desc: 'Começar andando', icone: '🚶' },
      ...veiculos.map(v => ({ id: v.id, nome: v.nome, desc: v.temSirene ? 'Com sirene (L)' : '', icone: '🚗', img: `${MINI}/veic-${v.id}.webp${novaArte(v.id)}`, fundo: `${FUNDO}/veic-${v.id}.webp${novaArte(v.id)}`, apenasMarte: !!v.apenasMarte }))],
    local: [
      { id: 'marte', nome: '🔴 Marte · Exosfera & Terraformação', desc: 'Chegue voando pelas nuvens e montanhas, pouse e terraforme Marte!', icone: '🪐', img: `${MINI}/local-marte.webp`, fundo: `${FUNDO}/marte.webp` },
      ...PONTOS_TELEPORTE.map(p => ({ id: p.id, desc: DESC_LOCAL[p.id], nome: p.nome.replace(/^\S+\s(?=Selva)/, ''), icone: '📍', img: `${MINI}/local-${p.id}.webp${novaArte(p.id)}`, fundo: `${FUNDO}/${p.id === 'selva' ? 'selva' : 'local-' + p.id}.webp` })),
      { id: 'lua', nome: '🌙 Lua · Expedição Lunar', desc: 'Base Lunar e Nave rumo a Marte', icone: '🌙', img: `${MINI}/local-lua.webp`, fundo: `${FUNDO}/lua.webp` },
    ],
  }, { pers: 'policial', veic: 'p71', local: 'delegacia' }, {
    aoMudar: esc => aplicarEscolha(esc),
    em3D: palcoDaSala,
    aoJogar: async esc => {
      if (esc.mapa === 'pista') return abrirPista();
      if (esc.mapa === 'arena') return abrirArena(); if (esc.mapa === 'esquina') return abrirEsquina(); if (esc.mapa === 'formigas') return abrirFormigas(); if (esc.mapa === 'mare') return abrirMare();
      await aplicarEscolha(esc);
      sala.fechar();
      modo = 'jogo';
      // Reinicia estado de fases anteriores para garantir que cada personagem jogue APENAS a sua fase!
      missao.desativar();
      fases.limpar();
      const persId = persAtual.def.id;
      const faseDef = obterFaseDef(persId);

      // 1A) Astronauta em Marte (Padrão) → Chega voando na Exosfera de Marte, atravessa nuvens e montanhas, pousa e terraforma!
      if (persId === 'astronauta' && esc.local === 'marte') {
        jogador.veiculo = null;
        som.desbloquear();
        await irParaMarteExosfera();
        return;
      }

      // 1B) Astronauta na Lua → Começa direto na Lua!
      if (persId === 'astronauta' && esc.local === 'lua') {
        jogador.veiculo = null;
        som.desbloquear();
        await irParaLua();
        return;
      }

      if (supMarte.ativa) ambienteMarteSolo(false);
      if (lua.ativa) ambienteLua(false);
      if (persId === 'astronauta') {
        await lua.carregarFoguete().catch(e => console.warn('foguete', e));
      }
      const v = (ehCao() || faseDef.permiteVeic === false) ? null : veiculos.find(o => o.id === esc.veic && !o.apenasMarte);
      if (v) { jogador.veiculo = v; persAtual.inst.obj.visible = !!v.moto; if (v.moto) { v.api?.descanso?.(false); v.incl = 0; v.obj.rotation.set(0, v.ry, 0, 'YXZ'); } jogador.x = v.x; jogador.z = v.z; }
      const pt = PONTOS_TELEPORTE.find(p => p.id === esc.local);
      if (!v && persId === 'astronauta' && pt) {
        jogador.ry = pt.ang;
        persAtual.inst.obj.rotation.y = jogador.ry;
      }
      camYaw = v ? v.ry : jogador.ry; camPitch = 0.28; snapCam = true; minimapTimer = 99;
      atualizarHudModo();
      som.desbloquear();

      // 2) Policial → ÚNICO personagem com a missão de salvar o refém!
      if (persId === 'policial') {
        if (!Q.has('semmissao')) missao.iniciar();
        mostrarToast(`👮 Fase Policial: Resgate da Refém! ${v ? `${v.nome} · L = sirene` : pt?.nome ?? ''}`);
      } else if (ehCao()) {
        // 3) Cães → Fase exclusiva Vida de Cachorro
        mostrarToast(`🐾 Vida de Cachorro (${persAtual.def.nome})! F = Modo Faro · E = Cheirar cães, lixo, hidrantes e Luna`);
      } else if (persId === 'astronauta') {
        // 4) Astronauta na Terra → Missão rápida de Pré-Lançamento antes de ir para a Lua!
        fases.iniciar('astronauta');
        mostrarToast('👩‍🚀 Pré-Lançamento na Terra: pegue as 2 células criogênicas (🔋) e ative o Terminal (🖥️) para embarcar no Foguete rumo à Lua!');
      } else {
        // 5) Demais personagens → Cada um com sua fase exclusiva
        fases.iniciar(persId);
        atualizarHudArma();
        if (persId === 'kael') garantirTrex(false);
        mostrarToast(faseDef.badge);
      }
    },
    aoRever: () => { sala.fechar(); iniciarAbertura(); },
    estrelas: id => { const f = faseCampanha(['pista', 'arena', 'esquina', 'formigas', 'mare'].includes(id) ? id : obterFaseDef(id).id); return f && !f.livre ? campanha.fase(f.id).estrelas : null; },
    criterios: id => { const f = id && faseCampanha(['pista', 'arena', 'esquina', 'formigas', 'mare'].includes(id) ? id : obterFaseDef(id).id); if (!f || f.livre) return []; const d = campanha.fase(f.id); return (f.criterios || []).map((texto, i) => ({ texto, ok: !!d.crit?.[i] })); },
  });
  telaCampanha = new TelaCampanha(campanha, {
    img: pers => ['pista', 'arena', 'esquina', 'formigas', 'mare'].includes(pers) ? `${MINI}/mapa-${pers}.webp` : `${MINI}/pers-${pers}.webp`,
    aoJogar: async pers => {
      if (pers === 'arena') return abrirArena(); if (pers === 'esquina') return abrirEsquina(); if (pers === 'formigas') return abrirFormigas(); if (pers === 'mare') return abrirMare();
      if (pers === 'pista') return abrirPista();                               // "Jogar" num cartão da campanha: escolhe o personagem e começa a fase dele
      if (modo === 'jogo') entrarSala();
      sala.escolher('pers', pers);
      // o botão da sala fica bloqueado ("Carregando…") enquanto o personagem escolhido carrega: espera liberar
      for (let i = 0; i < 600 && sala.elJogar.disabled; i++) await new Promise(r => setTimeout(r, 100));
      sala.elJogar.click();
    },
  });
  $('sala-campanha')?.addEventListener('click', () => telaCampanha.abrir());

  function entrarSala() {
    sairMira(); jogador.plataforma = null; travado = false; persAtual.inst.obj.rotation.x = 0;
    if (loja.dentro) { loja.dentro = false; loja.grupo.visible = false; }
    interiores.sairForcado();
    npcsIA.aoMudarLocal('cidade');
    if (npcsIA.micAtivo) npcsIA.alternarMicrofone(false);
    $('hud-ia-prox')?.classList.add('oculto');
    $('hud-delegacia-casos')?.classList.add('oculto');
    $('hud-escola-fisica')?.classList.add('oculto');
    $('hud-hospital-plantao')?.classList.add('oculto');
    npcsIA?.escolaFisica?.fecharFolhaProva();
    npcsIA?.escolaMaterias?.fecharDesafio();
    document.body.classList.remove('em-interior');
    marte.encerrar();
    if (supMarte.ativa) ambienteMarteSolo(false);
    if (lua.ativa) ambienteLua(false);
    missao.desativar();
    fases.limpar();
    sairSemAnimar();
    armas.equipar(null); atualizarHudArma();
    modo = 'sala';
    veiculoPolicia.sirene = false;
    sala.abrir();
    aplicarEscolha(sala.escolha);
  }
  function iniciarAbertura() {
    interiores.sairForcado();
    npcsIA.aoMudarLocal('cidade');
    if (npcsIA.micAtivo) npcsIA.alternarMicrofone(false);
    $('hud-ia-prox')?.classList.add('oculto');
    $('hud-delegacia-casos')?.classList.add('oculto');
    $('hud-escola-fisica')?.classList.add('oculto');
    $('hud-hospital-plantao')?.classList.add('oculto');
    npcsIA?.escolaFisica?.fecharFolhaProva();
    npcsIA?.escolaMaterias?.fecharDesafio();
    document.body.classList.remove('em-interior');
    sairSemAnimar();
    for (const v of veiculos) colocarVeiculo(v, v.vaga.x, v.vaga.z, v.vaga.ry);
    persAtual.inst.obj.visible = false;
    modo = 'abertura';
    abertura.iniciar();
  }
  $('btn-sala').onclick = () => { if (modo === 'jogo') entrarSala(); };

  // ---- Cidade viva, música, garagem e menu
  const guarda = (() => { try { return localStorage; } catch (_) { return null; } })();
  const vida2 = new VidaUrbana({ scene, som, toast: mostrarToast, tile: TILE, ruas: cidade.mapaInfo.RUA, pontos: n => { score += n; elScore.textContent = `${score} pts`; salvarProgresso(); garagem.conferir(); } });
  const musica = new Musica(guarda);
  const garagem = new Garagem({ scene, armazem: guarda, pontos: () => score, estrelas: () => campanha.total(), toast: mostrarToast }); garagem.conferir();
  // celular e tablet começam em 30 quadros firmes (menos calor e bateria); no menu dá para voltar aos 60
  { const v = guarda?.getItem('hryz_economia'); economia = v === '1' || (v == null && matchMedia('(pointer: coarse)').matches); if (economia) limiteQps = 30; }
  let tHora = 0, tGar = 0;
  /** hora do dia: a cada 2 s mistura a luz dourada por cima do clima de dia; ao cruzar o anoitecer troca o clima inteiro */
  function aplicarHora() {
    if (lua.ativa || supMarte.ativa || emInteriorAgora()) return;
    const n = noiteEm(vida2.hora); if (vida2.auto && n !== ehNoite && !missaoEmCurso()) { ehNoite = n; aplicarClima(); }
    if (ehNoite || ehChuva) { if (douradoAgora) { douradoAgora = 0; aplicarClima(); } return; }
    const k = vida2.auto ? dourado(vida2.hora) : 0; if (Math.abs(k - douradoAgora) < 0.02) return; douradoAgora = k;
    const M = (c, a, b) => c.setHex(a).lerp(corTmp.setHex(b), k);
    if (emCinema()) { aplicarClima(); return; }
    M(sun.color, 0xffe8c6, 0xffbe84); M(hemi.color, 0xdcecff, 0xe9dbe0); M(scene.fog.color, 0xc5dff4, 0xf3cdb0); if (scene.background?.isColor) scene.background.copy(scene.fog.color);
    ceu.dourar(k);
  }
  const emInteriorAgora = () => !!(loja.dentro || condominio.noAndar || interiores.localAtual !== 'cidade');
  const passeioLivre = () => modo === 'jogo' && !lua.ativa && !supMarte.ativa && !marte.emVoo && !emInteriorAgora() && !missaoEmCurso() && !historia.cineAtiva && !lua.cineAtiva && (!fases.ativa || fases.concluida || fases.ativa === 'explorador');
  function climaMusical() {
    if (modo !== 'jogo' || lua.ativa || supMarte.ativa || marte.emVoo || historia.cineAtiva || lua.cineAtiva || emInteriorAgora()) return null;
    if (fases.corrida?.ativa) return 'corrida'; if (fases.chefe?.lutando) return 'chefe'; if (missaoEmCurso() || fases.bombeiro?.ativa) return 'tensao'; return 'cidade';
  }
  const menu = new MenuJogo({
    garagem, musica, mapa: () => alternarMapa(), campanha: () => telaCampanha.abrir(),
    aoAbrir: () => { teclas.clear(); pausado = true; som.ctx?.suspend?.(); }, aoFechar: () => { pausado = false; ultimoQuadro = 0; som.ctx?.resume?.(); },
    aplicar: () => { if (modo === 'jogo') passo(1 / 60); },
    economia: { get: () => economia, set: v => { economia = v; limiteQps = v ? 30 : 60; semAutoAte = performance.now() + 15000; try { guarda?.setItem('hryz_economia', v ? '1' : '0'); } catch (_) { /* só nesta partida */ } } },
    hora: { texto: () => (vida2.auto ? 'Automático' : ehNoite ? 'Noite' : 'Dia') },
  });
  /** Autódromo: baixa e abre só quando a pessoa escolhe o mapa da pista */
  let autodromo = null, abrindoPista = false;
  async function abrirPista() {
    if (abrindoPista || autodromo?.ativa) return; abrindoPista = true; sala.ocupado(true); som.desbloquear();
    try {
      if (!autodromo) {
        const { Autodromo } = await import('./autodromo.js');
        autodromo = new Autodromo({
          renderer, armazem: guarda, ctxAudio: () => som.ctx, mudo: () => som.mudo, leve: () => qualAtual.id === 'leve',
          toque: () => document.body.classList.contains('modo-touch') || matchMedia('(pointer: coarse)').matches,
          aoSair: () => { ceu.mesh.visible = true; entrarSala(); }, aoEstrela: i => { if (campanha.marcar('pista', i)) garagem.conferir(); },
        });
      }
      if (sala.aberta) sala.fechar(); else entrarSalaSemAbrir(); modo = 'pista'; await autodromo.entrar();
    } catch (e) { console.warn('pista', e); mostrarToast('Não deu para abrir a pista. Confira a internet e tente de novo.'); autodromo?.sair?.(); if (modo !== 'sala') entrarSala(); } finally { abrindoPista = false; sala.ocupado(false); }
  }
  /** Arena HRYZ (3 contra 3 visto de cima): também só baixa quando a pessoa escolhe */
  let arena = null, abrindoArena = false;
  async function abrirArena() {
    if (abrindoArena || arena?.ativa) return; abrindoArena = true; sala.ocupado(true); som.desbloquear();
    try {
      if (!arena) {
        const { Arena } = await import('./arena.js');
        arena = new Arena({
          renderer, armazem: guarda, ctxAudio: () => som.ctx, mudo: () => som.mudo, leve: () => qualAtual.id === 'leve',
          toque: () => document.body.classList.contains('modo-touch') || matchMedia('(pointer: coarse)').matches,
          economia: () => economia, nitidez: pr => { if (modo === 'arena') { prAtual = Math.min(devicePixelRatio, pr); renderer.setPixelRatio(prAtual); janelasRuins = 0; semAutoAte = performance.now() + 6000; } },
          aoSair: () => { prAtual = Math.min(devicePixelRatio, qualAtual.pixelRatio); renderer.setPixelRatio(prAtual); ceu.mesh.visible = true; entrarSala(); }, aoEstrela: i => { if (campanha.marcar('arena', i)) garagem.conferir(); },
        });
      }
      if (sala.aberta) sala.fechar(); else entrarSalaSemAbrir(); modo = 'arena'; await arena.entrar();
    } catch (e) { console.warn('arena', e); mostrarToast('Não deu para abrir a arena. Confira a internet e tente de novo.'); if (arena?.ativa) arena.sair(); else if (modo !== 'sala') entrarSala(); } finally { abrindoArena = false; sala.ocupado(false); }
  }
  // Maré Viva: módulo à parte (jogo/mare.js), só baixado quando alguém abre
  let mare = null, abrindoMare = false;
  async function abrirMare() {
    if (abrindoMare || mare?.ativa) return; abrindoMare = true; sala.ocupado(true); som.desbloquear();
    try {
      if (!mare) { const { Mare } = await import('./mare.js'); mare = new Mare({ renderer, armazem: guarda, ctxAudio: () => som.ctx, mudo: () => som.mudo, qualidade: () => qualAtual.id, economia: () => economia, toque: () => document.body.classList.contains('modo-touch') || matchMedia('(pointer: coarse)').matches,
        nitidez: pr => { prAtual = Math.min(devicePixelRatio, pr); renderer.setPixelRatio(prAtual); janelasRuins = 0; semAutoAte = performance.now() + 6000; }, aoSair: () => { prAtual = Math.min(devicePixelRatio, qualAtual.pixelRatio); renderer.setPixelRatio(prAtual); ceu.mesh.visible = true; entrarSala(); }, aoEstrela: i => { if (campanha.marcar('mare', i)) garagem.conferir(); } }); }
      if (sala.aberta) sala.fechar(); else entrarSalaSemAbrir(); modo = 'mare'; await mare.entrar();
    } catch (e) { console.warn('mare', e); mostrarToast('Não deu para abrir a Maré Viva. Confira a internet e tente de novo.'); if (mare?.ativa) mare.sair(); else if (modo !== 'sala') entrarSala(); } finally { abrindoMare = false; sala.ocupado(false); }
  }
  // Vida de Formiga: módulo à parte (jogo/formigas.js), só baixado quando alguém abre
  let formigas = null, abrindoFormigas = false;
  async function abrirFormigas() {
    if (abrindoFormigas || formigas?.ativa) return; abrindoFormigas = true; sala.ocupado(true); som.desbloquear();
    try {
      if (!formigas) { const { Formigas } = await import('./formigas.js'); formigas = new Formigas({ renderer, armazem: guarda, ctxAudio: () => som.ctx, mudo: () => som.mudo, qualidade: () => qualAtual.id, economia: () => economia, toque: () => document.body.classList.contains('modo-touch') || matchMedia('(pointer: coarse)').matches,
        nitidez: pr => { prAtual = Math.min(devicePixelRatio, pr); renderer.setPixelRatio(prAtual); janelasRuins = 0; semAutoAte = performance.now() + 6000; }, aoSair: () => { prAtual = Math.min(devicePixelRatio, qualAtual.pixelRatio); renderer.setPixelRatio(prAtual); ceu.mesh.visible = true; entrarSala(); }, aoEstrela: i => { if (campanha.marcar('formigas', i)) garagem.conferir(); } }); }
      if (sala.aberta) sala.fechar(); else entrarSalaSemAbrir(); modo = 'formigas'; await formigas.entrar();
    } catch (e) { console.warn('formigas', e); mostrarToast('Não deu para abrir a Vida de Formiga. Confira a internet e tente de novo.'); if (formigas?.ativa) formigas.sair(); else if (modo !== 'sala') entrarSala(); } finally { abrindoFormigas = false; sala.ocupado(false); }
  }
  /** Esquina de cinema (o Kael para o tempo): cena separada, só baixa quando a pessoa escolhe */
  let esquina = null, abrindoEsquina = false;
  async function abrirEsquina() {
    if (abrindoEsquina || esquina?.ativa) return; abrindoEsquina = true; sala.ocupado(true); som.desbloquear();
    try {
      if (!esquina) { const { Esquina } = await import('./esquina.js'); esquina = new Esquina({ renderer, ctxAudio: () => som.ctx, mudo: () => som.mudo, qualidade: () => qualAtual.id, economia: () => economia, toque: () => document.body.classList.contains('modo-touch') || matchMedia('(pointer: coarse)').matches,
        nitidez: pr => { prAtual = Math.min(devicePixelRatio, pr); renderer.setPixelRatio(prAtual); janelasRuins = 0; semAutoAte = performance.now() + 6000; }, aoSair: () => { prAtual = Math.min(devicePixelRatio, qualAtual.pixelRatio); renderer.setPixelRatio(prAtual); ceu.mesh.visible = true; entrarSala(); } }); }
      if (sala.aberta) sala.fechar(); else entrarSalaSemAbrir(); modo = 'esquina'; await esquina.entrar();
    } catch (e) { console.warn('esquina', e); mostrarToast('Não deu para abrir a esquina. Confira a internet e tente de novo.'); if (esquina?.ativa) esquina.sair(); else if (modo !== 'sala') entrarSala(); } finally { abrindoEsquina = false; sala.ocupado(false); }
  }
  function entrarSalaSemAbrir() { entrarSala(); sala.fechar(); }
  /** automático → dia → noite → automático */
  function ciclarHora() {
    if (vida2.auto) { vida2.auto = false; ehNoite = false; } else if (!ehNoite) ehNoite = true; else { vida2.auto = true; ehNoite = noiteEm(vida2.hora); }
    douradoAgora = 0; aplicarClima(); aplicarHora(); mostrarToast(vida2.auto ? 'Dia e noite automáticos' : ehNoite ? 'Noite' : 'Dia');
  }

  // ---- Aplicar qualidade + clima inicial & esconder tela de carga
  aplicarQualidade(qualAtual.id, false);
  atualizarHudModo();
  try { await npcsIA.prontoLocal('cidade'); } catch (_) {}
  try {
    if (interiores?.salas) {
      for (const s of Object.values(interiores.salas)) {
        if (s?.grupo) renderer.compile(s.grupo, camera, scene);
      }
    }
    if (npcsIA?.npcs) {
      for (const n of npcsIA.npcs.values()) {
        if (n?.pers?.obj) {
          renderer.compile(n.pers.obj, camera, scene);
          if (n.placa) renderer.compile(n.placa, camera, scene);
          if (n.sombraContato) renderer.compile(n.sombraContato, camera, scene);
          break;
        }
      }
    }
    for (const v of veiculos) {
      if (v?.obj) renderer.compile(v.obj, camera, scene);
    }
    if (canteiro?.grupo) renderer.compile(canteiro.grupo, camera, scene);
    if (cidade?.mundo) renderer.compile(cidade.mundo, camera, scene);
    if (cidade.trafego?.[0]?.o) renderer.compile(cidade.trafego[0].o, camera, scene);
    if (cidade.npcs?.[0]?.p?.obj) renderer.compile(cidade.npcs[0].p.obj, camera, scene);
  } catch (_) {}
  atualizarProgresso(1, 'Cidade pronta!');
  lodVeic.iniciar();
  setTimeout(() => {
    try { loja.carregar().catch(() => {}); } catch (_) {}
    try { missao.carregar().catch(() => {}); } catch (_) {}
  }, 450);
  setTimeout(() => elTelaCarga.classList.add('oculto'), 220);
  if (Q.has('direto')) {
    modo = 'jogo';
    const pid = persAtual?.def?.id;
    if (pid === 'policial' && !Q.has('semmissao')) missao.iniciar();
    else if (pid && !ehCao() && pid !== 'policial') fases.iniciar(pid);
  }
  else if (Q.has('esquina')) { entrarSala(); abrirEsquina(); } else if (Q.has('formigas')) { entrarSala(); abrirFormigas(); } else if (Q.has('mare')) { entrarSala(); abrirMare(); }
  else if (Q.has('sala')) entrarSala();
  else iniciarAbertura();
  // Baixa o T. rex em segundo plano logo após o jogo abrir para estar pronto ao visitar a Selva
  setTimeout(() => garantirTrex(false), 900);
  setTimeout(() => lua.carregarFoguete().catch(e => console.warn('foguete', e)), 1500);

  // ---- Loop principal (60 FPS)
  const relogio = new THREE.Clock();
  const alvoCam = new THREE.Vector3();
  const posCamDesejada = new THREE.Vector3();
  let tTotal = 0;
  const vSol = new THREE.Vector3(), vDirL = new THREE.Vector3(), vDirR = new THREE.Vector3(), vDirU = new THREE.Vector3(), vCima = new THREE.Vector3(0, 1, 0), vFoco = new THREE.Vector3();
  const _sphCull = new THREE.Sphere(), _projCull = new THREE.Matrix4(), _frustumLua = new THREE.Frustum();
  const visibilidade = new SistemaVisibilidade({ larg: 64, alt: 24 });
  const _vCamTmp = new THREE.Vector3();
  let _ultKmhVel = -1, _ultMarcha = '', _ultVcVis = null, _ultVcKmh = -1, _ultVcMach = null, _ultVcTag = '', _ultOpSL = '', _ultTouchDest = null, _ultAlvoVis = null;
  let minimapTimer = 1, tMapaG = 0;
  let fpsQuadros = 0;
  let fpsAcum = 0;
  let fpsAtual = 60;

  function anguloDiff(a, b) {
    let d = (b - a + Math.PI) % (Math.PI * 2) - Math.PI;
    return d < -Math.PI ? d + Math.PI * 2 : d;
  }

  addEventListener('resize', () => {
    renderer.setPixelRatio(Math.min(devicePixelRatio, qualAtual.pixelRatio));
    renderer.setSize(innerWidth, innerHeight);
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
  });


  function passo(dtFixo = null, semRender = false) {
    const dtReal = dtFixo ?? Math.min(relogio.getDelta(), 0.05);
    const noPalco = modo === 'sala' && palco.ativo && sala.aberta; if (noPalco !== eraPalco) { eraPalco = noPalco; prAtual = Math.min(devicePixelRatio, noPalco ? NITIDEZ_PALCO : qualAtual.pixelRatio); renderer.setPixelRatio(prAtual); janelasRuins = boasSeguidas = 0; }      // antes da arena e da pista, para a nitidez do palco nunca vazar para elas
    if (mare?.ativa) { mare.atualizar(dtReal); musica.atualizar(dtReal, mare.clima, som.mudo, false); if (!semRender && mare.pronto) mare.render(); return; }
    if (formigas?.ativa) { formigas.atualizar(dtReal); musica.atualizar(dtReal, null, som.mudo, false); if (!semRender && formigas.pronto) formigas.render(); return; }
    if (esquina?.ativa) { esquina.atualizar(dtReal); musica.atualizar(dtReal, null, som.mudo, false); if (!semRender && esquina.pronto) esquina.render(); return; }
    if (arena?.ativa) {                                                          // Arena HRYZ: outra cena, outra câmera
      arena.atualizar(dtReal); musica.atualizar(dtReal, arena.estado === 'jogo' ? 'tensao' : null, som.mudo, arena.pausada);
      if (!semRender && arena.pronto) renderer.render(arena.scene, arena.camera); return;
    }
    if (autodromo?.ativa) {                                                      // mapa da pista: cena e câmera próprias; a cidade fica parada
      autodromo.atualizar(dtReal); musica.atualizar(dtReal, autodromo.estado === 'menu' ? null : 'corrida', som.mudo, autodromo.pausada);
      if (!semRender) renderer.render(autodromo.scene, autodromo.camera); return;
    }
    const emInterior = (interiores?.localAtual && interiores.localAtual !== 'cidade') || !!loja?.dentro;
    sincronizarModoInterior(emInterior);
    // câmera da bala: o mundo anda em câmera lenta (escala) enquanto a câmera segue a bala no tempo real
    const rBala = balacam.ativa ? balacam.atualizar(dtReal) : null;
    const dt = dtReal * (rBala ? rBala.escala : 1);
    tTotal += dt;
    tempoSemMouse += dt;

    // Medidor de FPS (atualizado a cada 0,5 s)
    fpsQuadros++;
    fpsAcum += dt;
    if (fpsAcum >= 0.5) {
      fpsAtual = Math.round(fpsQuadros / fpsAcum);
      if (elFps) {
        elFps.textContent = `${fpsAtual} FPS`;
        elFps.style.color = fpsAtual >= 45 ? '#4ade80' : (fpsAtual >= 25 ? '#facc15' : '#f87171');
      }
      fpsQuadros = 0;
      fpsAcum = 0;
    }

    // Atualiza luzes da viatura P71 (mesmo quando você está a pé!)
    for (const v of veiculos) {
      v.api?.ocupado?.(v === jogador.veiculo);
      if (!v.api?.luzes) continue;
      const mLuz = v.sirene || (v.maquina && v === jogador.veiculo) ? 'ligado' : 'off';
      if (v._ultModoLuz !== mLuz || v.obj.visible) {
        v._ultModoLuz = mLuz;
        v.api.luzes(tTotal, mLuz);   // máquina em uso: giroflex âmbar
      }
    }

    const tFrente = (touch.acel ? 1 : 0) - (touch.freio ? 1 : 0) - touch.mz;
    const tLado = (touch.dir ? 1 : 0) - (touch.esq ? 1 : 0) + touch.mx;

    // ---- MISSÃO MARTE (Decolagem -> Painel -> 3min Asteroides -> Portal + Chefe -> Marte 100% -> "Nos veremos lá")
    if (marte.ativa) {
      const mFrente = (teclas.has('KeyW') || teclas.has('ArrowUp') ? 1 : 0) - (teclas.has('KeyS') || teclas.has('ArrowDown') ? 1 : 0) + tFrente;
      const mLado = (teclas.has('KeyD') || teclas.has('ArrowRight') ? 1 : 0) - (teclas.has('KeyA') || teclas.has('ArrowLeft') ? 1 : 0) + tLado;
      const camM = marte.atualizar(dt, {
        frente: mFrente,
        lado: mLado,
        giroEsq: teclas.has('KeyQ'),
        giroDir: teclas.has('KeyE') || teclas.has('AltLeft') || teclas.has('AltRight'),
      });
      if (camM) {
        camera.position.copy(camM.p);
        camera.lookAt(camM.a);
        const fv = camM.fov || 56;
        if (camera.fov !== fv || camera.far !== 9000 || camera.near !== 0.25) {
          camera.fov = fv; camera.far = 9000; camera.near = 0.25;
          camera.updateProjectionMatrix();
        }
      }
      ceu.mesh.visible = false;
      scene.fog = null;
      if (marte.estado !== 'cine_decolagem') {
        sun.intensity = 0; hemi.intensity = 0; fillSun.intensity = 0;
      }
      if (!semRender) renderer.render(scene, camera);
      return;
    } else if (lua.ativa) {
      marte.atualizar(dt);
    }

    // ---- DESCIDA PELA EXOSFERA DE MARTE (Exosfera -> Nuvens -> Desfiladeiro das Montanhas -> Pouso no Solo)
    if (supMarte.ativa && supMarte.estado === 'descida') {
      setPrompt('');                                            // o aviso da cidade ("Entrar: viatura") não pode ficar na tela
      const dFrente = (teclas.has('KeyW') || teclas.has('ArrowUp') ? 1 : 0) - (teclas.has('KeyS') || teclas.has('ArrowDown') ? 1 : 0) + tFrente;
      const dLado = (teclas.has('KeyD') || teclas.has('ArrowRight') ? 1 : 0) - (teclas.has('KeyA') || teclas.has('ArrowLeft') ? 1 : 0) + tLado;
      const camD = supMarte.atualizarDescida(dt, { frente: dFrente, lado: dLado });
      if (camD) {
        camera.position.copy(camD.p);
        camera.lookAt(camD.a);
        const fv = camD.fov || 58;
        if (camera.fov !== fv || camera.far !== 22000 || camera.near !== 0.35) {
          camera.fov = fv; camera.far = 22000; camera.near = 0.35;
          camera.updateProjectionMatrix();
        }
      }
      ceu.mesh.visible = false;
      if (!semRender) renderer.render(scene, camera);
      return;
    }

    // ---- CUTSCENE DO DONO (vídeo): troca pelo traje de combate e saída da nave para o solo marciano
    if (supMarte.ativa && supMarte.estado === 'cutscene_traje') {
      setPrompt('');
      supMarte.atualizarCutsceneTraje(dt);
      return;                                                                         // o vídeo cobre a tela: não desenha a cena 3D (poupa o celular)
    }

    const jogando = modo === 'jogo' && !travado && !balacam.ativa && !vidaCao.emCena() && !['percebeu', 'intro'].includes(missao.estado);
    // abertura e sala: a câmera é da cena (cine.foco guia o que a cidade mostra); o jogador não se move
    let cine = null;
    if (modo === 'abertura') cine = abertura.atualizar(dt);
    if (modo === 'sala') cine = atualizarCamSala(dt);
    if (rBala) cine = { foco: rBala.foco, trexAlvo: [jogador.x, jogador.y, jogador.z] };
    const rLoja = loja.atualizar(dtReal, tTotal);
    interiores.atualizar(dtReal, tTotal);
    { const naTerra = !lua.ativa && !supMarte.ativa && modo === 'jogo'; condominio.atualizar(dt, naTerra); cidade.moradias.atualizar(dt, jogador.veiculo ? 1e5 : jogador.x, jogador.z, !lua.ativa && !supMarte.ativa); }
    if (rLoja) cine = { foco: rLoja.foco, trexAlvo: [1e5, 0, 1e5] };
    const rMis = modo === 'jogo' ? missao.camCena() : null;
    if (rMis) { if (mira.ativa) sairMira(); camera.position.copy(rMis.p); camera.lookAt(rMis.a); const fv = rMis.fov || 46; if (camera.fov !== fv) { camera.fov = fv; camera.updateProjectionMatrix(); } cine = { foco: { x: rMis.a.x, z: rMis.a.z }, trexAlvo: [jogador.x, jogador.y, jogador.z] }; }
    const rCao = modo === 'jogo' ? vidaCao.camCena() : null;
    if (rCao) { if (mira.ativa) sairMira(); camera.position.copy(rCao.p); camera.lookAt(rCao.a); const fv = rCao.fov || 44, nr = rCao.near || 0.4; if (camera.fov !== fv || camera.near !== nr) { camera.fov = fv; camera.near = nr; camera.updateProjectionMatrix(); } cine = { foco: rCao.foco, trexAlvo: [jogador.x, jogador.y, jogador.z] }; }
    const rLua = lua.cineAtiva ? lua.atualizarCine(dt) : null;
    if (rLua) { camera.position.copy(rLua.p); camera.lookAt(rLua.a); if (camera.fov !== rLua.fov) { camera.fov = rLua.fov; camera.updateProjectionMatrix(); } cine = { foco: { x: rLua.a.x, z: rLua.a.z }, trexAlvo: [1e5, 0, 1e5] }; }
    const rHist = modo === 'jogo' ? historia.atualizar(dt) : (historia.foraDoJogo(), null);
    if (rHist) { if (mira.ativa) sairMira(); camera.position.copy(rHist.p); camera.lookAt(rHist.a); const fv = rHist.fov || 48; if (camera.fov !== fv) { camera.fov = fv; camera.updateProjectionMatrix(); } cine = { foco: { x: rHist.a.x, z: rHist.a.z }, trexAlvo: [1e5, 0, 1e5] }; }
    const corrida = fases.corrida?.ativa ? fases.corrida : null, emProva = !!corrida?.controla;
    const rCor = corrida?.camCena();
    const rObra = fases.obra?.controla && modo === 'jogo' ? fases.obra.camCena() : null;
    if (rObra) { camera.position.copy(rObra.p); camera.lookAt(rObra.a); if (camera.fov !== rObra.fov) { camera.fov = rObra.fov; camera.updateProjectionMatrix(); } cine = { foco: { x: rObra.a.x, z: rObra.a.z }, trexAlvo: [1e5, 0, 1e5] }; snapCam = true; }
    if (rCor && modo === 'jogo') { camera.position.copy(rCor.p); camera.lookAt(rCor.a); if (camera.fov !== rCor.fov) { camera.fov = rCor.fov; camera.updateProjectionMatrix(); } cine = { foco: { x: rCor.a.x, z: rCor.a.z }, trexAlvo: [1e5, 0, 1e5] }; }
    if (camFixa) { camera.position.copy(camFixa.p); camera.lookAt(camFixa.a); cine = { foco: { x: camFixa.a.x, z: camFixa.a.z }, trexAlvo: [1e5, 0, 1e5] }; }
    let frente = !jogando ? 0 : (teclas.has('KeyW') || teclas.has('ArrowUp') ? 1 : 0) - (teclas.has('KeyS') || teclas.has('ArrowDown') ? 1 : 0) + tFrente;
    let lado = !jogando ? 0 : (teclas.has('KeyD') || teclas.has('ArrowRight') ? 1 : 0) - (teclas.has('KeyA') || teclas.has('ArrowLeft') ? 1 : 0) + tLado;
    const joyMag = Math.hypot(touch.mx, touch.mz);
    const sprint = jogando && !jogador.agachado && (teclas.has('ShiftLeft') || teclas.has('ShiftRight') || touch.correr || jogador.sprintTravado);
    const espaco = jogando && !mira.ativa && (teclas.has('Space') || touch.pular || touch.drift);
    if (mira.ativa) {                                                            // na luneta, as setas/WASD ajustam a mira em vez de andar
      const k = mira.fov / 56;
      mira.yaw -= lado * dt * 0.55 * k; mira.pitch = Math.max(-1.2, Math.min(0.6, mira.pitch + frente * dt * 0.45 * k));
      frente = 0; lado = 0;
    }

    let focoX, focoY, focoZ, focoYaw, velAbs = 0;

    if (jogador.veiculo) {
      // ==================== DIRIGINDO ====================
      const v = jogador.veiculo;
      const gas = v.queimado ? 0 : Math.max(-1, Math.min(1, frente));
      const dirInput = Math.max(-1, Math.min(1, -lado)); // + = esquerda

      // Velocidade com física de verdade (26/11, o dono achou a moto "acelera e para rápido demais"):
      // - motor: força máxima saindo do lugar e caindo perto da final (1 − (v/vmax)³); 0,4 × acel ≈ 0–100 km/h em ~3 s na moto
      // - solto: freio-motor + rolamento + vento (≈ 1,8 m/s² a 100 km/h), a moto vai embalada em vez de parar em 4 s
      // - freio: ~0,3 × freio (≈ 9–10 m/s², uma freada forte de verdade); o acelerador sobe e desce em rampa curta
      v.gasS = (v.gasS || 0) + (gas - (v.gasS || 0)) * Math.min(1, dt * (Math.abs(gas) > Math.abs(v.gasS || 0) ? 5 : 9));
      const g_ = v.gasS, va = Math.abs(v.vel), A0 = v.acel * 0.4;
      const solto = (0.4 + 0.035 * va + 0.0006 * va * va) * (v.maquina ? 3 : 1);
      if (g_ > 0.03 && v.vel > -0.5) {
        const k = Math.max(0, 1 - Math.pow(Math.max(0, v.vel) / v.velMax, 3));
        v.vel = Math.min(v.velMax, v.vel + (A0 * g_ * k - solto * (1 - g_)) * dt);
      } else if (g_ > 0.03) v.vel = Math.min(0, v.vel + v.freio * 0.3 * g_ * dt);                 // estava de ré: freia
      else if (g_ < -0.03 && v.vel > 0.5) v.vel = Math.max(0, v.vel + v.freio * 0.3 * g_ * dt);    // freio
      else if (g_ < -0.03) v.vel = Math.max(-v.velRe, v.vel + (A0 * 0.6 * g_ + (v.vel < 0 ? solto * (1 + g_) : 0)) * dt);   // ré
      else {                                                                                       // solto: embala
        const d = solto * dt; v.vel = Math.abs(v.vel) <= d ? 0 : v.vel - Math.sign(v.vel) * d;
      }

      // moto: grau (empina na roda de trás), babalu (levanta a traseira na freada) e queimar pneu (acelera parado segurando o freio da frente)
      const grauIn = v.moto && jogando && (teclas.has('ShiftLeft') || teclas.has('ShiftRight') || touch.grau);
      const babaluIn = v.moto && jogando && (teclas.has('KeyB') || touch.babalu);
      const queimando = v.moto && espaco && gas > 0.2 && Math.abs(v.vel) < 3;
      if (v.moto) {
        v.grau = v.grau || 0; v.babalu = v.babalu || 0; v.queima = v.queima || 0;
        const alvoG = grauIn && gas > 0.15 && v.vel > 2 && v.babalu < 0.02 ? 0.92 + 0.06 * Math.sin(tTotal * 2.3) : 0;   // equilíbrio do grau (~53°), oscilando de leve
        const alvoB = babaluIn && v.vel > 4 && v.grau < 0.02 ? 0.5 : 0;
        const antes = v.grau;
        v.grau += (alvoG - v.grau) * Math.min(1, dt * (alvoG > v.grau ? 2.4 : 3.2));
        v.babalu += (alvoB - v.babalu) * Math.min(1, dt * (alvoB > v.babalu ? 3.0 : 4.0));
        if (v.grau > 0.3) v.vel = Math.min(v.vel, 27);                            // no grau ela não passa de ~97 km/h
        if (v.babalu > 0.05) v.vel = Math.max(0, v.vel - 7 * dt);                  // babalu é freada forte só na roda da frente
        if (antes > 0.25 && v.grau < 0.08 && !v.pousou) { v.pousou = true; tremor = Math.max(tremor, 0.25); efeitos.emitir('poeira', new THREE.Vector3(v.x + Math.sin(v.ry) * 0.7, 0.2, v.z + Math.cos(v.ry) * 0.7), new THREE.Vector3(0, 0.8, 0), 0.8, 0.5, 1.4); }
        if (v.grau > 0.3) v.pousou = false;
        if (queimando) {                                                           // queima pneu: roda de trás girando no lugar, fumaça
          v.vel = 0; v.queima += dt * 70;
          fumacaDrift.emitir(v.x - Math.sin(v.ry) * 0.75, v.z - Math.cos(v.ry) * 0.75, v.ry, dt * 2);
        }
      }

      // Freio de mão / drift + fumaça leve de pneu
      if (espaco && !queimando) {
        v.vel *= Math.exp(-3.8 * dt);
        if (Math.abs(v.vel) > 7) fumacaDrift.emitir(v.x, v.z, v.ry, dt);
      }

      // Esterçamento suave dependente da velocidade
      const maxSteer = v.moto ? 0.62 / (1 + Math.abs(v.vel) * 0.06) * (1 - 0.6 * clamp01((v.grau || 0) + (v.babalu || 0))) : 0.56 / (1 + Math.abs(v.vel) * 0.032);
      const steerAlvo = dirInput * maxSteer;
      const voltando = Math.abs(steerAlvo) < Math.abs(v.steer) || steerAlvo * v.steer < 0;       // soltando ou invertendo a curva: o volante volta mais rápido
      v.steer += (steerAlvo - v.steer) * Math.min(1, dt * (voltando ? 14 : 8.5));

      const fatorDrift = espaco && Math.abs(v.vel) > 8 ? 1.55 : 1.0;
      const entreeixos = v.moto ? 1.375 : 2.9;
      if (Math.abs(v.vel) > 0.1) {
        const omega = (v.vel / entreeixos) * Math.tan(v.steer) * fatorDrift;
        v.ry += omega * dt;
      }

      const dx = Math.sin(v.ry) * v.vel * dt;
      const dz = Math.cos(v.ry) * v.vel * dt;
      const col = moverVeiculo(v, dx, dz);
      v.x = col.x; v.z = col.z;
      if (col.bateu) {
        const sen = Math.sign(v.vel) || 1, fx = Math.sin(v.ry) * sen, fz = Math.cos(v.ry) * sen, temLado = col.nx || col.nz, frente = temLado ? Math.max(0, -(fx * col.nx + fz * col.nz)) : 1, imp = Math.abs(v.vel) * frente;
        if (imp > 6) { v.dano?.((imp - 6) * 2.4, v.obj.position.clone().add(new THREE.Vector3(-col.nx * v.raio, 1, -col.nz * v.raio))); if (imp > 10) vida.dano((imp - 10) * 1.6, 'batida'); som.tocarBeep?.(90, 0.12, 0.25); }
        if (frente > 0.6) v.vel *= -0.25;                                          // de frente: para e volta um pouco
        else {                                                                     // de raspão: desliza na parede e o carro se alinha com ela
          v.vel *= Math.exp(-dt * (0.6 + 5 * frente));
          const lado = fx * -col.nz + fz * col.nx >= 0 ? 1 : -1, tx = -col.nz * lado * sen, tz = col.nx * lado * sen, dif = Math.atan2(Math.sin(Math.atan2(tx, tz) - v.ry), Math.cos(Math.atan2(tx, tz) - v.ry));
          v.ry += dif * Math.min(1, dt * 5);
        }
      }
      // carro × carro: empurra o outro (mais leve anda mais), os dois amassam pela velocidade do impacto
      for (const o of veiculos) {
        if (o === v || !o.obj.visible || o.voando) continue;
        const enc = encostoVeic(v, o); if (!enc) continue;
        const { nx, nz, sob } = enc, mv = v.raio * v.raio * (v.maquina ? 3 : 1), mo = o.raio * o.raio * (o.maquina ? 3 : 1);
        v.x += nx * sob * mo / (mv + mo); v.z += nz * sob * mo / (mv + mo);
        o.x -= nx * sob * mv / (mv + mo); o.z -= nz * sob * mv / (mv + mo); o.obj.position.x = o.x; o.obj.position.z = o.z; if (!o.maquina && alturaChao(o.x, o.z) == null) assentar(o);
        const imp = Math.abs(v.vel * (Math.sin(v.ry) * -nx + Math.cos(v.ry) * -nz));
        if (imp > 3) { v.dano?.(imp * 1.4); o.dano?.(imp * 1.8 * mv / (mv + mo) * 2); if (imp > 9) vida.dano((imp - 9) * 1.4, 'batida'); }
        v.vel *= imp > 3 ? -0.3 : 0.9;
      }

      v.dist += v.vel * dt;
      const hTer = alturaChao(v.x, v.z); if (hTer == null) assentar(v, dt); else v.pisoY = v.pisoX = v.pisoZ = 0;
      v.obj.position.set(v.x, hTer == null ? v.pisoY : hTer - 0.03, v.z);       // no canteiro a máquina desce no buraco / sobe no monte
      v.obj.rotation.set(0, v.ry, 0, 'YXZ');
      if (v.moto) {
        // moto: inclina para dentro da curva (ângulo de equilíbrio atan(v·ω/g)), levanta um pouco a frente ao acelerar e afunda ao frear
        const omega = Math.abs(v.vel) > 0.1 ? (v.vel / entreeixos) * Math.tan(v.steer) : 0;
        const alvo = THREE.MathUtils.clamp(Math.atan(v.vel * omega / 9.8), -0.85, 0.85);
        v.incl += (alvo - v.incl) * Math.min(1, dt * 5);
        const arfagem = gas > 0.1 && v.vel > 1 && v.vel < 25 ? -0.035 * gas : (gas < -0.1 && v.vel > 2 ? 0.03 : 0);
        v.arf = (v.arf || 0) + (arfagem - (v.arf || 0)) * Math.min(1, dt * 6);
        v.obj.rotation.z = -v.incl * (1 - clamp01(v.grau * 1.5)); v.obj.rotation.x = v.arf - v.grau + v.babalu + (v.pisoX || 0);
        // grau gira em volta do pneu de trás, babalu em volta do da frente: o contato com o chão fica parado
        const sc = v.sombraChao ?? (v.sombraChao = v.obj.getObjectByName('sombraChao') || null); if (sc) sc.visible = v.grau + v.babalu < 0.04;   // a sombra de contato não inclina junto
        const piv = v.grau > 1e-3 ? -0.685 : (v.babalu > 1e-3 ? 0.69 : 0);
        if (piv) {
          v.obj.updateMatrixWorld(true);
          const w = v.obj.localToWorld(new THREE.Vector3(0, 0, piv)), base = v.obj.position.y;
          v.obj.position.x += v.x + Math.sin(v.ry) * piv - w.x; v.obj.position.z += v.z + Math.cos(v.ry) * piv - w.z; v.obj.position.y += base - w.y;
        }
        v.api?.suspensao?.(THREE.MathUtils.clamp(v.arf * 1.5, -0.06, 0.06));
      } else {
        // Inclinação leve de suspensão na curva e na aceleração
        const rollAlvo = -v.steer * Math.min(Math.abs(v.vel) / 22, 1) * 0.11;
        const g2 = v.gasS || 0, pitchAlvo = (g2 > 0.1 && v.vel > -0.5 ? -0.022 * g2 : (g2 < -0.1 && v.vel > 2 ? -0.04 * g2 : 0));
        v.rolS = (v.rolS || 0) + (rollAlvo - (v.rolS || 0)) * Math.min(1, dt * 7);
        v.arfS = (v.arfS || 0) + (pitchAlvo - (v.arfS || 0)) * Math.min(1, dt * 7);
        v.obj.rotation.z = v.rolS + (v.pisoZ || 0);
        v.obj.rotation.x = v.arfS + (v.pisoX || 0);
      }

      // ferramentas da máquina de obra: 1/2 primeiro eixo, 3/4 segundo, 5/6 terceiro, 7/8 quarto (no celular: ▲ ▼ e o eixo escolhido)
      if (v.api?.ferr) {
        let manualFerr = false;
        v.api.ferr.eixos.forEach((e, i) => {
          if (e.id === 'vibracao') return;
          const mais = (jogando && teclas.has('Digit' + (2 * i + 1))) || (touch.ferrEixo === i && touch.ferrMais);
          const menos = (jogando && teclas.has('Digit' + (2 * i + 2))) || (touch.ferrEixo === i && touch.ferrMenos);
          if (mais !== menos) { v.api.ferr.mover(i, (mais ? 1 : -1) * dt); manualFerr = true; }
        });
        ctrlMaquina.atualizar(dt, v, manualFerr);
        if (v.api.vibrar) som.atualizarVibracao?.(v.api.vibrar(dt));
        // caçambas: a ponta abaixo do chão cava (tira terra e enche); virada para despejar, a terra cai (no basculante, se estiver embaixo)
        for (const c of v.api.cacambas || []) {
          const p = c.ponta(), h = alturaChao(p.x, p.z);
          if (h !== null && p.y < h - 0.04 && c.carga < c.cap) {
            const tirado = terreno.cavar(p.x, p.z, c.cap > 2 ? 1.3 : 0.8, Math.min(c.cap - c.carga, (c.cap > 2 ? 2.4 : 1.4) * dt));
            if (tirado > 0) { c.definirCarga(c.carga + tirado); fases.obra?.aoCavar(p.x, p.z, tirado); if (Math.random() < dt * 14) efeitos.emitir('poeira', p, new THREE.Vector3((Math.random() - 0.5) * 1.5, 1.2, (Math.random() - 0.5) * 1.5), 1.2, 0.5, 1.2); }
          }
          if (c.carga > 0.001 && c.despejando()) {
            const q = Math.min(c.carga, 1.8 * dt * (c.cap > 2 ? 1.6 : 1)), ce = c.centro();
            const bas = veiculos.find(o => o.id === 'basculante' && !o.queimado && o.api?.caixaCacamba && (() => { const cx = o.api.caixaCacamba(), mid = cx.a.clone().lerp(cx.b, 0.5), L = cx.a.distanceTo(cx.b);
              const d = new THREE.Vector3(ce.x - mid.x, 0, ce.z - mid.z), ax = cx.b.clone().sub(cx.a).setY(0).normalize(), lo = d.dot(ax), la = Math.abs(d.x * ax.z - d.z * ax.x);
              return Math.abs(lo) < L / 2 + 0.3 && la < cx.larg / 2 + 0.3 && ce.y > mid.y - 0.3; })());
            if (bas) bas.api.adicionarCarga(q); else { const hc = alturaChao(ce.x, ce.z) ?? 0; despejarTerra(ce.x, ce.z, q, c.cap > 2 ? 1.6 : 1.0); fases.obra?.aoDespejar(ce.x, ce.z, q); if (hc < ce.y && Math.random() < dt * 10) efeitos.emitir('terra', ce, new THREE.Vector3(0, -2, 0), 0.6, 0.5, 0.4, 6); }
            if (Math.random() < dt * 16) efeitos.emitir('terra', ce, new THREE.Vector3((Math.random() - 0.5), -3, (Math.random() - 0.5)), 0.5, 0.45, 0.3, 8);
            c.definirCarga(c.carga - q);
          }
        }
        if (v.id === 'basculante' && v.api.cargaAtual() > 0.001 && v.api.ferr.valor('cacamba') > 0.5) {     // a caçamba levantada despeja a terra atrás
          const q = Math.min(v.api.cargaAtual(), 5 * dt), p = v.obj.localToWorld(new THREE.Vector3(0, 0, -5.6 - Math.random() * 0.8));
          v.api.adicionarCarga(-q); despejarTerra(p.x, p.z, q, 1.8); fases.obra?.aoDespejar(p.x, p.z, q);
          if (Math.random() < dt * 18) efeitos.emitir('terra', v.obj.localToWorld(new THREE.Vector3((Math.random() - 0.5) * 1.6, 1.4, -4.4)), new THREE.Vector3(0, -2, -1.5), 0.7, 0.55, 0.4, 6);
        }
      }
      if (v.api) {
        if (v.moto) v.api.rodar(v.dist, v.queima || 0); else v.api.rodar(v.dist);
        v.api.esterco(v.moto ? v.steer * (1 / (1 + Math.abs(v.vel) * 0.05)) : v.steer);
        v.api.freio((gas < -0.05 && v.vel > 0.5) || espaco);
        v.api.re(v.vel < -0.2);
        v.api.seta(1, dirInput > 0.45 && Math.floor(tTotal * 2.6) % 2 === 0);
        v.api.seta(-1, dirInput < -0.45 && Math.floor(tTotal * 2.6) % 2 === 0);
      }

      jogador.x = v.x; jogador.z = v.z; jogador.ry = v.ry;
      if (v.moto && persAtual) {                                                    // piloto montado (sentado, mãos no guidão, pés nas pedaleiras)
        const inst = persAtual.inst;
        if (!usandoPersLeve && v.api?.pontos) {
          inst.obj.visible = true; tocarAcao('ParadoPro', 0.2); inst.atualizar(dt);
          if (!piloto.aplicar(inst, v.obj, v.api.pontos)) inst.obj.visible = false;
        } else inst.obj.visible = false;
      }
      focoX = v.x; focoY = (alturaChao(v.x, v.z) ?? v.pisoY ?? 0) + (v.focoAlt ?? (v.moto ? 1.15 : 1.3)); focoZ = v.z; focoYaw = v.ry;
      velAbs = Math.abs(v.vel);

      const kmh = Math.round(velAbs * 3.6);
      if (_ultKmhVel !== kmh) { _ultKmhVel = kmh; elVelNum.textContent = kmh; }
      const marcha = v.vel < -0.3 ? 'R' : (kmh < 2 ? 'P' : (kmh < 35 ? '1' : kmh < 70 ? '2' : kmh < 110 ? '3' : kmh < 150 ? '4' : '5'));
      if (_ultMarcha !== marcha) { _ultMarcha = marcha; elMarcha.textContent = marcha; }
      if (kmh > maxVelKmh) { maxVelKmh = kmh; elMaxVel.textContent = `${maxVelKmh} km/h`; }

      // Auto-alinha câmera atrás do carro ao dirigir sem mexer no mouse
      v.tRe = v.vel < -2 ? (v.tRe || 0) + dt : 0;                                       // tempo seguido de ré
      if (!arrastando && tempoSemMouse > 0.7 && Math.abs(v.vel) > 1.2) {
        const alvoYaw = v.tRe > 0.8 ? v.ry + Math.PI : v.ry;                            // só vira para trás se estiver de ré de verdade (0,8 s seguidos): o quique de uma batida não gira a câmera
        camYaw += anguloDiff(camYaw, alvoYaw) * Math.min(1, dt * (2.6 + 3.2 * clamp01(velAbs / Math.max(1, v.velMax))));
      }
      setPrompt('');
    } else {
      // ==================== A PÉ ====================
      jogador.rolando = Math.max(0, jogador.rolando - dt);
      jogador.golpeando = Math.max(0, jogador.golpeando - dt);
      jogador.comboReset = Math.max(0, jogador.comboReset - dt);

      const mag = Math.hypot(frente, lado);
      const movendo = mag > 0.08;
      const dirMundo = movendo ? Math.atan2(
        Math.sin(camYaw) * frente - Math.cos(camYaw) * lado,
        Math.cos(camYaw) * frente + Math.sin(camYaw) * lado
      ) : jogador.ry;

      const defAtual = persAtual?.def || {};
      const ehCiber = defAtual.id === 'ciber_heroi';
      const velMult = defAtual.velMult || 1;
      const VEL_200 = 200 / 3.6;    // 55.56 m/s (atinge 200 km/h no 1º segundo!)
      const VEL_2000 = 2000 / 3.6;  // 555.56 m/s (velocidade máxima gradual de 2.000 km/h!)

      // Curva de super-velocidade do Ciber-Herói (velocista):
      // - 0 -> 200 km/h no 1º segundo (56 m/s²)
      // - 200 -> 2.000 km/h crescendo gradualmente (~10–12 s de corrida contínua!)
      if (emProva) {                                                                // Grande Prêmio: a corrida move o herói (faixa, pulo e freio são do jogador)
        jogador.rolando = 0; jogador.agachado = false; jogador.golpeando = 0;
        const rp = modo === 'jogo' ? corrida.atualizar(dt, jogador, { lado: Math.max(-1, Math.min(1, lado)), freio: frente < -0.3, pulo: espaco }) : null;
        if (rp?.teleZ) { camera.position.z += rp.teleZ; flashDobra = 1; }
        if (rp?.posicionou) snapCam = true;
        camYaw = 0; if (!arrastando) camPitch += (0.2 - camPitch) * Math.min(1, dt * 3);
      } else if (ehCiber && !jogador.agachado && sprint && movendo && jogador.rolando <= 0) {
        const diffAng = Math.abs(anguloDiff(jogador.ry, dirMundo));
        if (diffAng > 1.35 && jogador.velCiber > VEL_200) jogador.velCiber *= Math.max(0.55, 1 - dt * 2.2);
        const acel = jogador.velCiber < VEL_200
          ? 56.0
          : (40.0 + 26.0 * (jogador.velCiber / VEL_2000));
        jogador.velCiber = Math.min(VEL_2000, Math.max(9.0, jogador.velCiber) + acel * dt * Math.min(1, mag));
      } else {
        // Freio suave com inércia ao soltar sprint ou parar
        const freio = ehCiber ? (movendo ? 130.0 : 220.0) : 999.0;
        jogador.velCiber = Math.max(0, (jogador.velCiber || 0) - freio * dt);
        if (jogador.velCiber < 1235 / 3.6 * 0.72) jogador.machQuebrado = false;
      }

      if (emProva) velAbs = jogador.velCiber;
      else if (jogador.rolando > 0) {
        if (movendo) jogador.ry += anguloDiff(jogador.ry, dirMundo) * Math.min(1, dt * 6);
        const velRolar = 7.2 * (ehCiber ? 1.28 : 1) * (0.62 + 0.38 * (jogador.rolando / 0.66));
        const passo = velRolar * dt;
        const nx = jogador.x + Math.sin(jogador.ry) * passo, nz = jogador.z + Math.cos(jogador.ry) * passo;
        const col = jogador.plataforma ? moverNaPlataforma(nx, nz, 0.38) : resolverColisoes(nx, nz, 0.42);
        jogador.x = col.x; jogador.z = col.z;
        velAbs = velRolar;
      } else if (movendo || (ehCiber && jogador.velCiber > 9.5) || (jogador.acPe || 0) > 0.04) {
        if (movendo) jogador.ry += anguloDiff(jogador.ry, dirMundo) * Math.min(1, dt * (ehCiber && jogador.velCiber > VEL_200 ? 7.5 : 11));
        // aceleração a pé: ~0,1 s para chegar à velocidade e ~0,07 s para parar (antes era instantâneo: o personagem arrancava e parava seco)
        jogador.acPe = (jogador.acPe || 0) + ((movendo ? 1 : 0) - (jogador.acPe || 0)) * Math.min(1, dt * (movendo ? 11 : 15));
        if (movendo) jogador.dirPe = dirMundo;
        const veloz = ehCiber && jogador.velCiber > 9.5;
        const fAc = veloz ? 1 : jogador.acPe;
        const dirMover = movendo ? dirMundo : (veloz ? jogador.ry : (jogador.dirPe ?? jogador.ry));
        const multAr = (ehKael() && !jogador.noChao ? 2.2 : (supMarte.jetpackUsando ? 1.9 : 1));
        const velPadrao = (jogador.agachado ? 1.95 : (sprint ? 6.5 * velMult : (mag > 0.62 ? 3.85 * Math.min(velMult, 1.18) : 2.45))) * multAr;
        const velBase = (ehCiber && jogador.velCiber > velPadrao) ? jogador.velCiber : velPadrao;
        const fatorGolpe = jogador.golpeando > 0 ? 0.35 : 1;
        const passo = velBase * fatorGolpe * (movendo ? Math.min(1, mag) : 1) * dt * fAc;
        const pl = jogador.plataforma;

        // Sub-stepping anti-tunneling: a 2.000 km/h o herói percorre ~9 m/quadro, então dividimos em sub-passos de até 1,1 m!
        const nSub = Math.min(28, Math.max(1, Math.ceil(passo / 1.1)));
        const sub = passo / nSub;
        const sx = Math.sin(dirMover) * sub, sz = Math.cos(dirMover) * sub;
        let bateuParede = false;
        for (let s = 0; s < nSub; s++) {
          const nx = jogador.x + sx, nz = jogador.z + sz;
          if (pl && !pl.interior && !jogador.noChao && jogador.y > pl.y + 0.95 && (nx < pl.minX + 0.4 || nx > pl.maxX - 0.4 || nz < pl.minZ + 0.4 || nz > pl.maxZ - 0.4)) {
            jogador.plataforma = null; mostrarToast('Você pulou do terraço!');
          }
          const col = jogador.plataforma ? moverNaPlataforma(nx, nz, 0.38) : resolverColisoes(nx, nz, 0.42, ehKael() ? jogador.y : -1e9);
          const dReal = Math.hypot(col.x - jogador.x, col.z - jogador.z);
          if (lua.ativa || supMarte.ativa || jogador.plataforma) {
            jogador.x = col.x;
            jogador.z = col.z;
          } else {
            jogador.x = Math.max(-240, Math.min(740, col.x));
            jogador.z = Math.max(-260, Math.min(740, col.z));
          }
          if (sub > 0.3 && dReal < sub * 0.32) { bateuParede = true; break; }
        }
        if (bateuParede && ehCiber && jogador.velCiber > 35) {
          jogador.velCiber *= 0.42;
          tremor = Math.max(tremor, 0.16);
        }
        if (!jogador.plataforma && !lua.ativa && !supMarte.ativa) for (const o of veiculos) {   // não atravessa os carros (só na Terra)
          if (o.voando || o.apenasMarte || jogador.y > 2.5) continue;
          if (Math.hypot(jogador.x - o.x, jogador.z - o.z) > 9) continue;
          const f = formaVeic(o), sn = Math.sin(o.ry), cs = Math.cos(o.ry), min = f.L + 0.3;
          for (const q of f.pts) { const ox = o.x + sn * q, oz = o.z + cs * q, ddx = jogador.x - ox, ddz = jogador.z - oz, d = Math.hypot(ddx, ddz); if (d < min && d > 1e-3) { jogador.x = ox + ddx / d * min; jogador.z = oz + ddz / d * min; } }
        }
        velAbs = velBase * fatorGolpe * (movendo ? Math.min(1, mag) : 1) * fAc;
      }

      // Estouro Sônico (Mach 1 = 1.235 km/h) + Recorde de Velocidade do Velocista!
      const velCiberKmh = ehCiber ? Math.round((jogador.velCiber || 0) * 3.6) : 0;
      if (ehCiber && velCiberKmh > maxVelKmh) {
        maxVelKmh = velCiberKmh;
        elMaxVel.textContent = `${maxVelKmh} km/h`;
      }
      if (ehCiber && velCiberKmh >= 1235 && !jogador.machQuebrado) {
        jogador.machQuebrado = true;
        som.tocarBoomSonico();
        rastroCiber.boomSonico(jogador.x, jogador.y, jogador.z);
        tremor = Math.max(tremor, 0.32);
        mostrarToast('💥 BARREIRA DO SOM QUEBRADA! MACH 1 (1.235 km/h)!');
      }

      const kael = ehKael();
      const chaoAqui = emProva ? corrida.altura : jogador.plataforma ? jogador.plataforma.y : (kael ? chaoComTelhado(jogador.x, jogador.z, jogador.y) : (alturaChao(jogador.x, jogador.z) ?? CALCADA));
      if (jogador.noChao) {
        if (chaoAqui < jogador.y - 0.6) { jogador.noChao = false; jogador.vy = 0; jogador.yPico = jogador.y; }     // saiu da beira (buraco, prédio)
        else jogador.y = chaoAqui;
      }
      // super pulo do Kael: segurar o pulo carrega (até 0,9 s); soltar pula de ~3 m (toque) até ~33 m (carga cheia, altura de prédio)
      if (kael && jogador.noChao && jogador.rolando <= 0 && !poderes.segurando) {
        if (espaco) { jogador.carga = Math.min(0.9, (jogador.carga || 0) + dt); elCarga.classList.remove('oculto'); elCargaBarra.style.transform = `scaleX(${(jogador.carga / 0.9).toFixed(3)})`; }
        else if (jogador.carga > 0) {
          const k = jogador.carga / 0.9; jogador.carga = 0; elCarga.classList.add('oculto');
          if (jogador.agachado) { jogador.agachado = false; sincronizarBotoesPata(); }
          jogador.golpeando = 0; jogador.vy = 10 + 24 * k; jogador.noChao = false; jogador.yPico = jogador.y;
          tocarAcao('PularAr', 0.08, { loop: false });
          if (k > 0.35) { for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; efeitos.emitir('poeira', new THREE.Vector3(jogador.x + Math.cos(a) * 0.5, jogador.y + 0.2, jogador.z + Math.sin(a) * 0.5), new THREE.Vector3(Math.cos(a) * 4, 0.5, Math.sin(a) * 4), 1.2, 0.8, 1.5); } tremor = Math.max(tremor, 0.2 * k); }
        }
      } else if (espaco && jogador.noChao && jogador.rolando <= 0 && !kael && (!emProva || (corrida.corre && corrida.tp > 0.45))) {
        if (jogador.agachado) { jogador.agachado = false; sincronizarBotoesPata(); }
        jogador.golpeando = 0;
        jogador.vy = supMarte.ativa ? 5.4 : (lua.ativa ? (ehCiber ? 5.6 : 4.7) : (defAtual.puloVy || 6.3));
        jogador.noChao = false; jogador.yPico = jogador.y;
        tocarAcao(defAtual.clipPulo || 'PularAr', 0.08, { loop: false });
        if (ehCiber) som.tocarBeep(520, 0.12, 0.06);
      }
      if (!jogador.noChao && jogador.carga) { jogador.carga = 0; elCarga.classList.add('oculto'); }
      if (!jogador.noChao) {
        const gAtivo = supMarte.ativa ? G_MARTE : (lua.ativa ? G_LUA : 17.5);
        jogador.vy -= gAtivo * dt;
        jogador.y += jogador.vy * dt;
        jogador.yPico = Math.max(jogador.yPico ?? jogador.y, jogador.y);
        const chao = emProva ? corrida.altura : jogador.plataforma ? jogador.plataforma.y : (kael ? chaoComTelhado(jogador.x, jogador.z, jogador.y - jogador.vy * dt) : (alturaChao(jogador.x, jogador.z) ?? CALCADA));
        if (jogador.y <= chao) {
          const queda = ((jogador.yPico ?? chao) - chao) * (supMarte.ativa ? G_MARTE / 17.5 : (lua.ativa ? G_LUA / 17.5 : 1));
          const limQueda = supMarte.ativa ? 8.5 : (ehCiber ? 5.5 : 3.5);
          if (lua.ativa) lua.atualizarJogador(dt, jogador, false, true, (jogador.yPico ?? chao) - chao);
          if (kael) poderes.pouso(jogador.x, chao, jogador.z, queda);
          else if (queda > limQueda) { vida.dano((queda - limQueda) * 9, 'queda'); if (queda < 14) mostrarToast(`Queda de ${queda.toFixed(0)} m!`); }
          jogador.y = chao; jogador.vy = 0; jogador.noChao = true; jogador.yPico = chao;
        }
      }
      if (jogador.noChao && !vidaCao.emCena() && !historia.controlaPose) {
        if (jogador.rolando > 0) { /* mantém AcrobaciaRolar */ }
        else if (jogador.golpeando > 0) { /* mantém Soco atual */ }
        else if (jogador.agachado) tocarAcao(movendo ? 'AgacharAndar' : 'AgacharParado', 0.16);
        else if (!movendo && !(ehCiber && jogador.velCiber > 9.5)) tocarAcao('ParadoPro', 0.20);
        else if (sprint || (ehCiber && jogador.velCiber > 14)) {
          const velAnimCiber = ehCiber ? (1.28 + Math.min(1, velCiberKmh / 2000) * 2.2) : 1;
          tocarAcao('CorrerSprint', 0.16, { velocidade: velAnimCiber });
          if (ehCiber) persAtual?.inst?.acao?.setEffectiveTimeScale?.(velAnimCiber);
        }
        else if (mag > 0.62) tocarAcao('Trotar', 0.18);
        else tocarAcao('AndarPro', 0.18);
      }

      // Rastro elétrico azul-safira / relâmpago quando o Ciber-Herói dá super-corrida, pulo ninja ou rolamento!
      if (ehCiber && ((sprint && movendo) || velCiberKmh > 35 || !jogador.noChao || jogador.rolando > 0)) {
        rastroCiber.emitir(jogador.x, jogador.y, jogador.z, jogador.ry, dt, !jogador.noChao || jogador.rolando > 0 || velCiberKmh > 250, velCiberKmh);
      }

      // Velocímetro digital + linhas de velocidade do Velocista
      if (elHudVelCiber) {
        const mostrarVc = ehCiber && jogando && velCiberKmh >= 25;
        if (_ultVcVis !== mostrarVc) { _ultVcVis = mostrarVc; elHudVelCiber.classList.toggle('oculto', !mostrarVc); }
        if (mostrarVc && _ultVcKmh !== velCiberKmh) {
          _ultVcKmh = velCiberKmh;
          const mach = velCiberKmh >= 1235;
          if (_ultVcMach !== mach) { _ultVcMach = mach; elHudVelCiber.classList.toggle('mach', mach); }
          elVcNum.textContent = velCiberKmh.toLocaleString('pt-BR');
          elVcBarra.style.transform = `scaleX(${Math.min(1, velCiberKmh / 2000).toFixed(2)})`;
          const tag = velCiberKmh >= 1980
            ? '🔥 VELOCIDADE MÁXIMA · MACH 1.6'
            : (mach ? `💥 SUPERSÔNICO · MACH ${(velCiberKmh / 1235).toFixed(2)}`
              : (velCiberKmh >= 600 ? '⚡⚡ HIPERVELOCIDADE'
                : (velCiberKmh >= 200 ? '⚡ SUPER-VELOCIDADE' : '⚡ ACELERANDO')));
          if (_ultVcTag !== tag) { _ultVcTag = tag; elVcTag.textContent = tag; }
        }
      }
      if (elSpeedLines) {
        flashDobra = Math.max(0, flashDobra - dt * 3.2);
        const opSL = (ehCiber && jogando && velCiberKmh > 140) ? Math.min(0.95, ((velCiberKmh - 140) / 1860) * 0.62 + flashDobra * 0.5).toFixed(2) : '0';
        if (_ultOpSL !== opSL) { _ultOpSL = opSL; elSpeedLines.style.opacity = opSL; }
      }

      if (lua.ativa) lua.atualizarJogador(dt, jogador, movendo, jogador.noChao, 0);
      if (mira.ativa) jogador.ry = mira.yaw;
      else if ((armas.ativa || camModo === 1) && jogador.rolando <= 0) jogador.ry += anguloDiff(jogador.ry, camYaw) * Math.min(1, dt * 14);   // armado ou em 1ª pessoa: o corpo vira para onde a câmera olha
      if (!vidaCao.emCena()) {
        persAtual.inst.obj.position.set(jogador.x, jogador.y, jogador.z);
        persAtual.inst.obj.rotation.y = jogador.ry;
        persAtual.inst.atualizar(dt);
      }
      persAtual.inst.obj.userData.armaFrente = persAtual.def.armaFrente || 0;
      armas.atualizar(dt, tTotal, persAtual.inst.obj, jogador.rolando <= 0);
      historia.aposJogador(dt);

      const altAlvo = ehCao() ? 0.58 : (jogador.rolando > 0 ? 0.95 : (jogador.agachado ? 1.04 : 1.45));
      jogador.focoAlt += (altAlvo - jogador.focoAlt) * Math.min(1, dt * 10);
      focoX = jogador.x; focoY = jogador.y + jogador.focoAlt; focoZ = jogador.z; focoYaw = jogador.ry;

      const inter = jogando ? interacaoAtual() : null;
      const perto = jogando && !inter && !ehCao() ? acharVeiculoPerto() : null;
      const destEntrar = !!perto || !!inter;
      if (_ultTouchDest !== destEntrar) {
        _ultTouchDest = destEntrar;
        $('touch-entrar')?.classList.toggle('tbtn-destaque', destEntrar);
      }
      setPrompt(inter ? inter.texto : (perto ? `[E] Entrar: ${perto.nome}` : ''));
    }

    if (jogador.veiculo) {
      armas.atualizar(dt, tTotal, null, false);
      jogador.velCiber = 0; jogador.machQuebrado = false;
      if (elHudVelCiber && _ultVcVis !== false) { _ultVcVis = false; elHudVelCiber.classList.add('oculto'); }
      if (elSpeedLines && _ultOpSL !== '0') { _ultOpSL = '0'; elSpeedLines.style.opacity = '0'; }
    }
    if (supMarte.ativa) {
      const camMarteTerra = supMarte.atualizarExploracao(dt, {
        jogador,
        movendo: !jogador.veiculo && Math.hypot(frente, lado) > 0.08,
        espacoPressionado: espaco,
        luzSol: sun,
        luzHemi: hemi,
      });
      if (camMarteTerra) {
        camera.position.copy(camMarteTerra.p);
        camera.lookAt(camMarteTerra.a);
        if (camera.fov !== camMarteTerra.fov) { camera.fov = camMarteTerra.fov; camera.updateProjectionMatrix(); }
        cine = { foco: { x: camMarteTerra.a.x, z: camMarteTerra.a.z }, trexAlvo: [1e5, 0, 1e5] };
      }
    }
    atualizarHudArma();
    if (!emInterior) missao.atualizar(dt, tTotal);
    balacam.atualizarEfeitos(dt);
    lua.atualizar(dt);
    efeitos.atualizar(dt); vida.atualizar(dt);
    if (!emInterior) {
      terreno?.atualizar(dt); poderes.atualizar(dt);
      vidaCao.atualizar(dt, tTotal, jogador, ehCao() ? persAtual?.inst : null, camera);
      for (const v of veiculos) v.atualizarDano?.(dt);
      fumacaDrift.atualizar(dt);
      rastroCiber.atualizar(dt);
    } else {
      for (const v of veiculos) v.atualizarDano?.(dt);
    }

    // Atualiza setores visíveis, trânsito, frota distante e T. rex apenas no exterior
    if (!emInterior && !supMarte.ativa) {
      if (cine) {
        const fx = cine.foco.x, fz = cine.foco.z;
        cidade.atualizar(dt, tTotal, fx, fz);
        const ta = cine.trexAlvo || [jogador.x, jogador.y, jogador.z];
        atualizarTrex(dt, tTotal, ta[0], ta[1], ta[2]);
        focoX = fx; focoZ = fz;
      } else {
        cidade.atualizar(dt, tTotal, focoX, focoZ, obstaculosTransito());
        atualizarTrex(dt, tTotal, focoX, focoY, focoZ);
        if (jogando) interagirTransito(dt);
      }
    }

    // ---- Som contínuo
    som.atualizar(tTotal, {
      dirigindo: !!jogador.veiculo,
      velAbs,
      sireneAtiva: !emInterior && (!!jogador.veiculo?.sirene || veiculos.some(v => v.sirene && Math.hypot(v.x - focoX, v.z - focoZ) < 45)),
    });

    const elAlvoBox = $('hud-alvo-box');
    if (elAlvoBox && !lua.ativa && !supMarte.ativa) {
      const mostrarAlvo = !emInterior && missaoEmCurso();
      if (_ultAlvoVis !== mostrarAlvo) { _ultAlvoVis = mostrarAlvo; elAlvoBox.style.display = mostrarAlvo ? '' : 'none'; }
    }

    // ---- Chuva 3D acompanha o jogador
    if (ehChuva && !lua.ativa && !supMarte.ativa) {
      const arr = rainGeo.attributes.position.array;
      const nChuva = Math.min(RAIN_N, qualAtual.rainN);
      for (let i = 0; i < nChuva; i++) {
        const s = rainSeeds[i];
        s.y -= s.vel * dt;
        if (s.y < 0) s.y += 28;
        const x = focoX + s.dx, y = s.y, z = focoZ + s.dz;
        const j = i * 6;
        arr[j] = x; arr[j + 1] = y; arr[j + 2] = z;
        arr[j + 3] = x - 0.14; arr[j + 4] = y - 1.1; arr[j + 5] = z;
      }
      rainGeo.attributes.position.needsUpdate = true;
    }

    // ---- Câmera (abertura/sala já posicionaram a câmera; senão 3ª pessoa / Capô / Aérea)
    const ciberKmhCam = (!jogador.veiculo && persAtual?.def?.id === 'ciber_heroi') ? (jogador.velCiber || 0) * 3.6 : 0;
    const veicCam = jogador.veiculo;
    const kvCam = veicCam ? clamp01(Math.abs(veicCam.vel) / Math.max(1, veicCam.velMax)) : 0;       // 0..1: fração da velocidade máxima
    const correndoCam = !veicCam && sprint && velAbs > 3;
    let fovDesejado = ciberKmhCam > 40 ? 56 + Math.min(1, ciberKmhCam / 2000) * 28 : 56;
    if (veicCam) fovDesejado = (camModo === 1 ? 68 : 56) + 14 * kvCam * kvCam;                      // o campo abre com a velocidade: sensação de corrida
    else if (camModo === 1) fovDesejado = 72 + (correndoCam ? 5 : 0);
    else if (correndoCam) fovDesejado += 4;
    const nearDesejado = supMarte.ativa ? 0.35 : (camModo === 1 ? 0.12 : 0.4);
    if (!cine && !mira.ativa && (Math.abs(camera.fov - fovDesejado) > 0.08 || camera.near !== nearDesejado)) {
      camera.fov += (fovDesejado - camera.fov) * Math.min(1, dt * 8);
      camera.near = nearDesejado;
      camera.updateProjectionMatrix();
    }
    if (fpOculto && (cine || mira.ativa || camModo !== 1)) esconderCabecaFP(false);
    if (cine) {
      // nada: a câmera da cena já foi posicionada
    } else if (mira.ativa) {
      // luneta: o olho do personagem, com a respiração mexendo de leve a mira
      // Shift: segura a respiração e a mira quase para
      const segura = teclas.has('ShiftLeft') || teclas.has('ShiftRight') || touch.correr;
      document.body.classList.toggle('respiracao', segura);
      const r = 0.0016 * (mira.fov / 14) * (segura ? 0.12 : 1), yaw = mira.yaw + Math.sin(tTotal * 0.9) * r + Math.sin(tTotal * 2.3) * r * 0.35, pit = mira.pitch + Math.sin(tTotal * 1.3 + 1) * r * 0.8;
      camera.position.set(jogador.x, jogador.y + 1.62, jogador.z);
      camera.lookAt(jogador.x + Math.sin(yaw) * Math.cos(pit) * 10, jogador.y + 1.62 + Math.sin(pit) * 10, jogador.z + Math.cos(yaw) * Math.cos(pit) * 10);
      // na luneta nada a menos de 2,5 m importa: corta a mureta e o que estiver colado no olho (a bala também ignora)
      if (camera.fov !== mira.fov || camera.near !== 2.5) { camera.fov = mira.fov; camera.near = 2.5; camera.updateProjectionMatrix(); }
      snapCam = true;
    } else if (camModo === 0) {
      const veic = jogador.veiculo;
      const pl = jogador.plataforma || comodoEm(jogador.x, jogador.z, jogador.y);
      let d = veic ? Math.max(camDist, veic.camDist) : (ehCao() ? Math.min(camDist, 3.8) : camDist);
      if (veic) d += kvCam * (veic.moto ? 0.9 : 1.7);                                    // afasta um pouco com a velocidade
      if (pl?.interior) d = Math.min(d, pl.camDistMax ?? 3.4);                   // dentro da sala a câmera fica perto (paredes)
      const h = (veic ? veic.camAlt : (ehCao() ? 1.28 : 1.7)) + Math.sin(camPitch) * d * 0.72;
      const hDist = Math.cos(camPitch) * d;
      const cxCam = focoX - Math.sin(camYaw) * hDist, czCam = focoZ - Math.cos(camYaw) * hDist;
      const chaoCam = pl?.interior ? pl.y : (alturaChao(cxCam, czCam) ?? 0);
      posCamDesejada.set(cxCam, Math.max(chaoCam + (ehCao() ? 0.55 : 0.85), focoY + h - 1.1), czCam);
      if (pl?.interior) {
        posCamDesejada.x = THREE.MathUtils.clamp(posCamDesejada.x, pl.minX + 0.15, pl.maxX - 0.15);
        posCamDesejada.z = THREE.MathUtils.clamp(posCamDesejada.z, pl.minZ + 0.15, pl.maxZ - 0.15);
        posCamDesejada.y = THREE.MathUtils.clamp(posCamDesejada.y, pl.y + 0.85, (pl.teto ?? 3.8) - 0.35);
      }
      const ombro = armas.ativa && !veic ? 0.62 : 0;                       // armado: câmera sobre o ombro direito
      if (ombro) posCamDesejada.add(_vCamTmp.set(-Math.cos(camYaw) * ombro, 0, Math.sin(camYaw) * ombro));
      if (!lua.ativa && !supMarte.ativa && !emProva) {                              // parede entre a câmera e o personagem: aproxima
        const fyC = focoY + (veic ? 1.2 : 0.1), k = folgaCamera(focoX, fyC, focoZ, posCamDesejada.x, posCamDesejada.y, posCamDesejada.z); camFolga = k < camFolga ? k : camFolga + (k - camFolga) * Math.min(1, dt * 3.5);
        if (camFolga < 0.995) { const kk = Math.min(k, camFolga); posCamDesejada.set(focoX + (posCamDesejada.x - focoX) * kk, fyC + (posCamDesejada.y - fyC) * kk + (1 - kk) * 0.25, focoZ + (posCamDesejada.z - focoZ) * kk); if (k < 0.98 && !veic) camera.position.lerp(posCamDesejada, Math.min(1, dt * 14)); }
      } else camFolga = 1;
      if (snapCam) { camera.position.copy(posCamDesejada); snapCam = false; camOffOk = false; }
      else if (veic && ciberKmhCam === 0) {
        // dirigindo: a câmera anda COLADA ao veículo (antes ela ficava 4–6 m para trás em alta velocidade, porque seguia a posição com atraso);
        // só o giro e a altura são suavizados
        if (!camOffOk) { camOff.set(camera.position.x - focoX, camera.position.y - focoY, camera.position.z - focoZ); camOffOk = true; }
        const k = Math.min(1, dt * (8 + 5 * kvCam));
        camOff.x += (posCamDesejada.x - focoX - camOff.x) * k;
        camOff.y += (posCamDesejada.y - focoY - camOff.y) * k;
        camOff.z += (posCamDesejada.z - focoZ - camOff.z) * k;
        camera.position.set(focoX + camOff.x, focoY + camOff.y, focoZ + camOff.z);
        const chaoC = alturaChao(camera.position.x, camera.position.z) ?? 0;
        if (camera.position.y < chaoC + 0.5) camera.position.y = chaoC + 0.5;
      } else {
        camOffOk = false;
        const lerpCam = ciberKmhCam > 150 ? Math.min(1, dt * (18 + (ciberKmhCam / 2000) * 35)) : Math.min(1, dt * 9);
        camera.position.lerp(posCamDesejada, lerpCam);
      }
      alvoCam.set(focoX, focoY + (veic ? 0.5 : 0.1), focoZ);
      if (veic && kvCam > 0.05) { const sg = veic.vel < 0 ? -1 : 1; alvoCam.x += Math.sin(veic.ry) * kvCam * 2.6 * sg; alvoCam.z += Math.cos(veic.ry) * kvCam * 2.6 * sg; }   // olha um pouco à frente na velocidade
      if (ombro) alvoCam.add(_vCamTmp.set(-Math.cos(camYaw) * ombro + Math.sin(camYaw) * 3, 0.15, Math.sin(camYaw) * ombro + Math.cos(camYaw) * 3));
      camera.lookAt(alvoCam);
      camRoll += ((veic ? (veic.steer || 0) * kvCam * 0.3 : 0) - camRoll) * Math.min(1, dt * 4);      // inclina para dentro da curva (esquerda = esterço positivo)
      if (Math.abs(camRoll) > 0.0008) camera.rotateZ(camRoll);
      if (tremor > 0.005) { camera.position.add(_vCamTmp.set((Math.random() - 0.5) * tremor, (Math.random() - 0.5) * tremor, (Math.random() - 0.5) * tremor)); }
    } else if (camModo === 1) {
      // ---- 1ª pessoa
      snapCam = false; camOffOk = false;
      if (jogador.veiculo) {
        const v = jogador.veiculo;
        const vyBase = alturaChao(v.x, v.z) ?? v.pisoY ?? 0;
        // olhar livre dentro do veículo (arrastar): até ~130° para os lados; soltou, a câmera volta a olhar para a frente
        if (!arrastando && tempoSemMouse > 1.4) { camYaw += anguloDiff(camYaw, v.ry) * Math.min(1, dt * 4); camPitchFP *= Math.max(0, 1 - dt * 3); }
        const yawO = v.ry + Math.max(-2.3, Math.min(2.3, anguloDiff(v.ry, camYaw)));
        const pit = Math.max(-0.7, Math.min(0.7, camPitchFP)) - 0.03, cpv = Math.cos(pit);
        const vib = (Math.sin(tTotal * 43) * 0.0035 + Math.sin(tTotal * 27) * 0.0025) * kvCam;     // trepidação da pista
        camera.position.set(v.x + Math.sin(v.ry) * v.capoZ, vyBase + v.capoY + vib, v.z + Math.cos(v.ry) * v.capoZ);
        camera.lookAt(camera.position.x + Math.sin(yawO) * cpv * 30, camera.position.y + Math.sin(pit) * 30, camera.position.z + Math.cos(yawO) * cpv * 30);
        camRoll += ((v.obj.rotation.z || 0) * (v.moto ? 0.5 : 0.8) - camRoll) * Math.min(1, dt * 6);   // acompanha a inclinação do carro (e da moto, pela metade)
        if (Math.abs(camRoll) > 0.0008) camera.rotateZ(camRoll);
        if (v.moto) esconderCabecaFP(true); else if (fpOculto) esconderCabecaFP(false);       // o piloto da moto aparece: sem a cabeça dele na frente do olho
      } else {
        esconderCabecaFP(true);
        const olho = jogador.y + jogador.focoAlt + (ehCao() ? 0.12 : 0.17);
        const vP = Math.min(velAbs, 8);
        bobAmp += ((jogador.noChao && jogador.rolando <= 0 && vP > 0.3 ? Math.min(1, vP / 6) : 0) - bobAmp) * Math.min(1, dt * 8);
        bobFase += dt * (3.0 + vP * 1.1);                                                   // ~2 passos/s andando, ~4/s correndo
        const bY = Math.sin(bobFase * 2) * 0.03 * bobAmp, bX = Math.cos(bobFase) * 0.02 * bobAmp;
        const sy = Math.sin(camYaw), cy = Math.cos(camYaw), cp = Math.cos(camPitchFP);
        camera.position.set(jogador.x + sy * 0.16 + cy * bX, olho + bY, jogador.z + cy * 0.16 - sy * bX);
        camera.lookAt(camera.position.x + sy * cp * 10, camera.position.y + Math.sin(camPitchFP) * 10, camera.position.z + cy * cp * 10);
        camRoll += (Math.cos(bobFase) * 0.006 * bobAmp - camRoll) * Math.min(1, dt * 8);        // balança de leve para o lado da passada
        if (Math.abs(camRoll) > 0.0004) camera.rotateZ(camRoll);
      }
      if (tremor > 0.005) { camera.position.add(new THREE.Vector3((Math.random() - 0.5) * tremor, (Math.random() - 0.5) * tremor, (Math.random() - 0.5) * tremor)); }
    } else {
      camOffOk = false;
      posCamDesejada.set(focoX - Math.sin(camYaw) * 28, focoY + 46, focoZ - Math.cos(camYaw) * 28);
      if (snapCam) { camera.position.copy(posCamDesejada); snapCam = false; }
      else camera.position.lerp(posCamDesejada, Math.min(1, dt * 5));
      camera.lookAt(focoX, focoY - 1, focoZ);
    }

    // ---- Culling em 4 Camadas pela Câmera (Frustum + Distância + Tamanho em Tela + Oclusão 2.5D): renderiza SOMENTE o visível!
    let frustumAtivo = null;
    if (!emInterior && !lua.ativa && !supMarte.ativa) {
      visibilidade.atualizar(camera, cidade.oclusores, {
        ativoOclusao: !mira.ativa && camModo !== 2,
        maxDistOclusor: 120,
        maxOclusores: 24,
      });
      const camX = camera.position.x, camZ = camera.position.z;
      const vDist2 = (qualAtual.viewDist + 20) * (qualAtual.viewDist + 20);
      frustumAtivo = cidade.cullarCamera(camera, focoX, focoZ, visibilidade);
      lua.cullarPad(visibilidade, camX, camZ, qualAtual.viewDist);
      vidaCao.cullar(visibilidade, camX, camZ, qualAtual.viewDist);
      interiores.cullarExternos(visibilidade, camX, camZ, qualAtual.viewDist);
      loja.cullarFachada(visibilidade, camX, camZ, qualAtual.viewDist);
      canteiro?.atualizar(dt, camX, camZ, visibilidade, Math.min(165, qualAtual.viewDist));

      for (let i = 0; i < veiculos.length; i++) {
        const v = veiculos[i];
        if (v.apenasMarte) { v.obj.visible = false; continue; }
        if (v === jogador.veiculo) { v.obj.visible = true; if (v.longe) v.longe.visible = false; continue; }
        const rVeh = v.moto ? 1.45 : Math.max(2.3, (v.raio || 2.2) * 1.3);
        const dVehMax = v.moto
          ? (qualAtual.id === 'leve' ? 24 : (qualAtual.id === 'medio' ? 30 : 58))
          : (v.detalhado
              ? (qualAtual.id === 'leve' ? 45 : (qualAtual.id === 'medio' ? 68 : 115))
              : (qualAtual.viewDist + 16));
        const minPxVeh = v.moto ? 22 : (v.detalhado ? 14 : 7);
        v.obj.visible = visibilidade.esferaVisivel(
          v.x, 1.35, v.z, rVeh, dVehMax * dVehMax, camX, camZ, minPxVeh
        );
        lodVeic.escolher(v, false, camX, camZ, qualAtual.id, ehNoite, camera.fov / 60);
      }
      if (trexState.carregado && trexState.inst?.grupo) {
        const dxT = trexState.x - focoX, dzT = trexState.z - focoZ;
        const maxT = qualAtual.viewDist + 45;
        trexState.inst.grupo.visible = (dxT * dxT + dzT * dzT) <= maxT * maxT
          && visibilidade.esferaVisivel(trexState.x, 4.0, trexState.z, 12.0, maxT * maxT, camX, camZ, 4);
      }
    } else if (lua.ativa || supMarte.ativa) {
      camera.updateMatrixWorld();
      _projCull.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
      _frustumLua.setFromProjectionMatrix(_projCull);
      frustumAtivo = _frustumLua;
      for (let i = 0; i < veiculos.length; i++) {
        const v = veiculos[i];
        if (v.longe) v.longe.visible = false;
        if (!!v.apenasMarte !== !!supMarte.ativa) { v.obj.visible = false; continue; }
        v.obj.visible = v === jogador.veiculo || v.apenasMarte;
      }
    }

    if (modo === 'jogo' && !lua.ativa && !supMarte.ativa) {
      npcsIA.atualizar(dtReal, tTotal, jogador, camera, interiores.localAtual, emInterior ? null : visibilidade);
    }

    if (jogando && !emInterior) {
      if (!_marcouPouso && supMarte?.ativa && !marte.emVoo && persAtual?.def?.id === 'astronauta') { _marcouPouso = true; marcarEtapaAstronauta(0); }
      if (fases.bombeiro?.ativa) fases.bombeiro.jato = jatoMouse || jatoToque || teclas.has('KeyF');
      fases.atualizar(dt, {
        bombeiro: fases.ativa === 'bombeiro' ? {
          jogador: { x: jogador.veiculo ? jogador.veiculo.x : jogador.x, z: jogador.veiculo ? jogador.veiculo.z : jogador.z, y: jogador.y },
          noVeiculo: !!jogador.veiculo, camYaw: mira.ativa ? mira.yaw : camYaw,
          caminhao: veiculos.find(v => v.id === 'bombeiros') || null, dentroCaminhao: jogador.veiculo?.id === 'bombeiros',
          virar: ry => { if (!jogador.veiculo) { jogador.ry = ry; persAtual.inst.obj.rotation.y = ry; } },
        } : null,
        jogador,
        velCiberKmh: Math.round((jogador.velCiber || 0) * 3.6),
        trexHp: trexState.hp,
        maxVelKmh,
        frustum: frustumAtivo,
        vis: !lua.ativa && !supMarte.ativa ? visibilidade : null,
      });
    }

    ajustarSombra(); pintarNovos();
    // ---- Sombra dinâmica segue o jogador (somente quando sombras estão ligadas)
    if (qualAtual.sombras && !emInterior) {
      // Lua e Marte: sol mais baixo no horizonte gerando sombras dramáticas nas rochas e montanhas!
      const off = supMarte.ativa
        ? vSol.set(-115, 78, -95)
        : (lua.ativa ? vSol.set(-130, 70, 110) : vSol.set(ehNoite ? 55 : -75, ehNoite ? 110 : 130, ehNoite ? -65 : 60));
      // a câmera da sombra anda em passos de 1 texel no plano da luz: sem isso a sombra "nada" e cintila a cada passo do jogador
      const dirL = vDirL.copy(off).normalize(), dirR = vDirR.crossVectors(vCima, dirL).normalize(), dirU = vDirU.crossVectors(dirL, dirR);
      const texel = 2 * raioSombra / sun.shadow.mapSize.x, fy = (lua.ativa || supMarte.ativa) ? focoY : 0;
      vFoco.set(focoX, fy, focoZ);
      const a = Math.round(vFoco.dot(dirR) / texel) * texel, b = Math.round(vFoco.dot(dirU) / texel) * texel, c = vFoco.dot(dirL);
      sun.target.position.copy(dirR).multiplyScalar(a).addScaledVector(dirU, b).addScaledVector(dirL, c);
      sun.position.copy(sun.target.position).add(off);
    }

    // ---- Céu acompanha a câmera + Minimapa (em frequência reduzida) + Render
    if (!emInterior) {
      ceu.mesh.position.copy(camera.position);
      ceu.mesh.scale.setScalar(camera.far * 0.92);
    }

    if (!supMarte.ativa && !lua.ativa) {
      minimapTimer += dt;
      if (minimapTimer >= qualAtual.minimapInterval) {
        minimapTimer = 0;
        desenharMinimapa(focoX, focoZ);
        if (mapaAberto && (tMapaG += qualAtual.minimapInterval) > 0.5) { tMapaG = 0; desenharMapaGrande(); }
      }
    }
    // sombras: o raio do sol é curto (Médio 32 m, Alto 42 m), então o passe custa pouco e é refeito A CADA QUADRO enquanto algo se mexe (a pé, veículo, pulo, golpe):
    // refazer a cada 2 quadros deixava a sombra um quadro atrasada (corpo "fantasma" piscando no Alto) e o custo alternava leve/pesado (quadros desiguais).
    // Parado, a cada 4 quadros basta.
    const rapido = (jogador.veiculo && Math.abs(jogador.veiculo.vel) > 3) || !jogador.noChao || lua.cineAtiva;
    const algoSeMexe = rapido || velAbs > 0.15 || jogador.rolando > 0 || jogador.golpeando > 0 || !!jogador.veiculo;
    if (noPalco) { palco.giro.atualizar(dtReal); if (!semRender) palco.desenhar(renderer, qualAtual.pbr ? obterAmbiente(false) : null); }
    else if (!semRender && !(modo === 'sala' && sala.cobre)) {                              // a arte do mapa cobre a tela: não desenha a cidade (poupa bateria)
      if (qualAtual.sombras) {
        renderer.shadowMap.autoUpdate = false;
        if (emInterior) {
          renderer.shadowMap.needsUpdate = false;
        } else if ((quadroSombra = (quadroSombra + 1) % (algoSeMexe ? 1 : 4)) === 0 || snapSombra) {
          renderer.shadowMap.needsUpdate = true;
          snapSombra = false;
        }
      }
      if (emCinema() && !emInterior && !lua.ativa && !supMarte.ativa && ceu.mesh.visible) cinema.desenhar(scene, camera, dt, renderer.toneMappingExposure, camModo === 1 ? 0 : Math.hypot(camera.position.x - (jogador.veiculo?.x ?? jogador.x), camera.position.y - (jogador.y + 1), camera.position.z - (jogador.veiculo?.z ?? jogador.z)) - .5); else renderer.render(scene, camera);
    }
    tremor *= Math.max(0, 1 - dt * 6);
    // cidade viva, garagem e música
    vida2.passarHora(dt); if ((tHora -= dt) <= 0) { tHora = 2; if (modo === 'jogo') aplicarHora(); if (emCinema() && cinema.nivel?.espelho) for (const o of [...veiculos.map(v => v.obj), jogador.obj, ...cachePers.values()].map(o => o?.inst?.obj || o)) if (o && !o.userData.refl) { o.userData.refl = true; refletir(o); } }
    const vj = jogador.veiculo, fj = vj || jogador; vida2.atualizar(dt, { x: fj.x, z: fj.z, livre: passeioLivre(), noVeiculo: !!vj });
    garagem.atualizar(dt, tTotal, { x: fj.x, y: vj ? (vj.y || 0) : jogador.y, z: fj.z, vel: Math.abs(vj ? vj.vel : (velAbs || 0)), veiculo: vj, ativo: modo === 'jogo' && !emInteriorAgora() && !supMarte.ativa && camModo !== 1 });
    if ((tGar += dt) > 0.12) { musica.atualizar(tGar, climaMusical(), som.mudo, document.body.classList.contains('ia-em-conversa')); tGar = 0; document.body.classList.toggle('tem-arma', armas.possui.size > 0); document.body.classList.toggle('fase-propria', !!(fases.corrida?.ativa || fases.chefe?.ativa || fases.obra?.ativa || fases.descobertas?.ativa)); }
  }

  // ---- Laço com limite de 60 quadros/s (celulares de 120 Hz desenhavam o dobro) e resolução dinâmica:
  //      se o aparelho não segura ~50 qps, a resolução interna baixa um pouco (até um piso por qualidade) e volta quando sobra folga.
  let quadroSombra = 0, janelaT = 0, janelaN = 0, boasSeguidas = 0;
  // Aparelho que não segura: depois de ~6 s abaixo de 38 qps JÁ no piso de resolução, o jogo desce uma qualidade sozinho (e no Leve passa a 30 qps fixos:
  // 30 estáveis são mais suaves e esquentam menos que 35 oscilando). Mexer na qualidade à mão dá 15 s de folga e volta aos 60 qps.
  let janelasRuins = 0, semAutoAte = 0, proximoQuadro = 0, eraPalco = false; const NITIDEZ_PALCO = 1.75;       // no palco da sala só há um modelo na tela: dá para desenhar bem nítido
  const PISO_PR = { leve: 0.6, medio: 0.75, alto: 0.85, ultra: 1 };
  function loop(agora = performance.now()) {
    requestAnimationFrame(loop);
    if (pausado) return;
    // Ritmo firme: o próximo quadro tem hora marcada, então o intervalo não oscila (em tela de 60 Hz desenha 1 a cada 2; em 120 Hz, 1 a cada 4)
    const naArena = modo === 'arena' && arena?.pronto ? arena.limites : modo === 'esquina' && esquina?.pronto ? esquina.limites : modo === 'formigas' && formigas?.pronto ? formigas.limites : modo === 'mare' && mare?.pronto ? mare.limites : null, alvoQps = naArena?.qps || limiteQps, falta = 1000 / alvoQps; if (agora < proximoQuadro - 4) return;
    proximoQuadro = agora - proximoQuadro > falta ? agora + falta : proximoQuadro + falta;
    const dtq = ultimoQuadro ? agora - ultimoQuadro : 16.7; ultimoQuadro = agora;
    passo();
    janelaT += dtq; janelaN++;
    if (janelaT > 2000) {
      const qps = janelaN * 1000 / janelaT; janelaT = 0; janelaN = 0;
      const teto = Math.min(devicePixelRatio, naArena?.pr || (eraPalco ? NITIDEZ_PALCO : qualAtual.pixelRatio)), piso = Math.min(teto, naArena?.piso || (PISO_PR[qualAtual.id] ?? 0.65));
      let novo = prAtual;
      boasSeguidas = qps > alvoQps * 0.965 ? boasSeguidas + 1 : 0;                   // sempre em relação ao limite: a 30 qps, 30 é ótimo e a imagem fica nítida
      if (qps < alvoQps * 0.78 && prAtual > piso) { novo = Math.max(piso, prAtual - 0.12); boasSeguidas = -3; }    // depois de descer, espera ~12 s para tentar subir
      else if (boasSeguidas >= 3 && prAtual < teto) { novo = Math.min(teto, prAtual + 0.06); boasSeguidas = 0; }
      if (Math.abs(novo - prAtual) > 0.01) { prAtual = novo; renderer.setPixelRatio(prAtual); }
      const sofrendo = qps < limiteQps * 0.64 && prAtual <= piso + 0.01 && modo === 'jogo' && !abertura.ativa && !lua.cineAtiva && !balacam.ativa && missao.estado !== 'intro';
      const naEsq = modo === 'esquina' || modo === 'formigas' || modo === 'mare', pesado = naArena && (naEsq || arena.estado === 'jogo' && !arena.pausada) && qps < alvoQps * 0.72 && prAtual <= piso + 0.01;
      janelasRuins = sofrendo || pesado ? janelasRuins + 1 : 0;
      if (pesado && janelasRuins >= 3 && agora > semAutoAte) { janelasRuins = 0; semAutoAte = agora + 8000; const m = (modo === 'mare' ? mare : modo === 'formigas' ? formigas : naEsq ? esquina : arena).aliviar(); if (m && !naEsq) arena.aviso('', m, 2.2); }
      if (!naArena && janelasRuins >= 3 && agora > semAutoAte) {
        janelasRuins = 0; semAutoAte = agora + 8000;
        const i = ORDEM_QUAL.indexOf(qualAtual.id);
        if (i > 0) { aplicarQualidade(ORDEM_QUAL[i - 1], false); mostrarToast(`📱 Aparelho no limite: qualidade ${qualAtual.rotulo} (menos calor)`); }
        else if (limiteQps > 30) { limiteQps = 30; mostrarToast('🔋 Modo econômico: 30 quadros por segundo (menos calor)'); }
      }
    }
  }
  window.__jogo = {
    pausar: v => { pausado = v; },
    palco: () => palco, entrarSala: () => entrarSala(), persInst: () => persAtual?.inst, animar: (n, o) => tocarAcao(n, 0, { forcar: true, ...o }), listaVeiculos: () => veiculos, formaVeic: id => formaVeic(veiculos.find(v => v.id === id)), lodVeic: () => lodVeic,
    vidaUrbana: () => vida2, pista: () => autodromo, arena: () => arena, abrirArena: () => abrirArena(), esquina: () => esquina, abrirEsquina: () => abrirEsquina(), formigas: () => formigas, abrirFormigas: () => abrirFormigas(), mare: () => mare, musica: () => musica, abrirMare: () => abrirMare(), abrirPista: () => abrirPista(), garagem: () => garagem, musica: () => musica,
    pers: async id => { const i = PERSONAGENS_DEF.findIndex(d => d.id === id); if (i >= 0) await carregarPersonagem(i); return persAtual.def.id; },
    poderes: () => ({ ativo: poderes.ativo, segurando: !!poderes.segurando, voando: poderes.voando.length, rombos: poderes.rombos.length, detritos: poderes.detritos.length, y: +jogador.y.toFixed(2), noChao: jogador.noChao, vida: vida.hp,
      npcs: (cidade.npcs || []).map(n => ({ x: +n.p.obj.position.x.toFixed(1), z: +n.p.obj.position.z.toFixed(1), vis: n.p.obj.visible, acertos: n.acertos || 0, morto: !!n.morto })),
      queimados: veiculos.filter(v => v.queimado).map(v => v.id) }),
    poderesObj: () => poderes,
    cena: () => scene, cam: () => camera, cidade: () => cidade,
    modo: () => modo,
    fisica: () => ({ vida: vida.hp, terrenoMin: terreno ? Math.min(...terreno.h) : null, terrenoMax: terreno ? Math.max(...terreno.h) : null,
      cargas: veiculos.filter(v => v.api?.cacambas || v.api?.cargaAtual).map(v => [v.id, ...(v.api.cacambas || []).map(c => +c.carga.toFixed(2)), v.api.cargaAtual ? +v.api.cargaAtual().toFixed(2) : null]),
      queimados: veiculos.filter(v => v.queimado).map(v => v.id), hp: veiculos.filter(v => v.hp < 100).map(v => [v.id, Math.round(v.hp)]), trex: trexState.hp }),
    danoTrex: n => danoTrex(n),
    veiculo: id => veiculos.find(v => v.id === id),
    missao, loja, interiores, npcsIA, escolaFisica: npcsIA?.escolaFisica, escolaMaterias: npcsIA?.escolaMaterias, hospitalPlantao: npcsIA?.hospitalPlantao, danoJogador: n => vida.dano(n), configIA: ConfigIA, audioIA: motorAudioIA, abrirConfigIA, fecharConfigIA,
    balacam, marte, supMarte, supMarteInfo: () => supMarte.info(), historia, historiaInfo: () => historia.info(), fasesObj: fases, mira: () => ({ ...mira }),
    frota: () => veiculos,
    persVisivel: () => !!persAtual?.inst?.obj?.visible,
    persAtualId: () => persAtual?.def?.id || null,
    fases: () => fases.estado(),
    qualidadeAtual: () => qualAtual.id,
    condominio: () => condominio, sairVeiculo: () => { if (jogador.veiculo) sairSemAnimar(); if (persAtual?.inst?.obj) persAtual.inst.obj.visible = true; },
    irParaPos: (x, z, ry = 0, terraco = false) => irPara({ x, z, ry }, terraco === 'manter' ? jogador.plataforma : terraco ? TORRE.terraco : null),
    mirar: (yaw, pitch, fov) => { if (!mira.ativa) entrarMira(true); mira.yaw = yaw; mira.pitch = pitch; if (fov) mira.fov = fov; },
    armaMira: (p) => { armas.miraFixa = p ? new THREE.Vector3(...p) : null; },
    camFixa: (p, a) => { camFixa = p ? { p: new THREE.Vector3(...p), a: new THREE.Vector3(...a) } : null; },
    pose: () => ({
      jogador: { x: jogador.x, y: jogador.y, z: jogador.z, ry: jogador.ry, acao: persAcao, agachado: jogador.agachado, rolando: jogador.rolando, golpeando: jogador.golpeando, sprintTravado: jogador.sprintTravado, velCiberKmh: Math.round((jogador.velCiber || 0) * 3.6), machQuebrado: !!jogador.machQuebrado },
      cam: { x: +camera.position.x.toFixed(2), y: +camera.position.y.toFixed(2), z: +camera.position.z.toFixed(2), fov: +camera.fov.toFixed(2) },
      veiculos: veiculos.map(v => ({ id: v.id, x: v.x, z: v.z, ry: v.ry, raio: v.raio })),
    }),
    tecla: (code, on) => { if (on) teclas.add(code); else teclas.delete(code); },
    acoes: {
      agachar: v => alternarAgachar(v),
      rolar: () => iniciarRolamento(),
      golpear: () => desferirGolpe(),
      trocarPers: idx => carregarPersonagem(idx),
      equipar: id => trocarArma(id),
    },
    caes: {
      estado: () => vidaCao.estado(),
      faro: v => vidaCao.alternarFaro(v),
      carregarNpcs: () => vidaCao.carregarNpcs(),
      irPertoDe: tipo => {
        const a = vidaCao.obterAlvo(tipo);
        if (!a) return null;
        jogador.veiculo = null;
        jogador.x = a.x - 1.05;
        jogador.z = a.z + 0.35;
        jogador.y = CALCADA;
        jogador.ry = Math.atan2(a.x - jogador.x, a.z - jogador.z);
        camYaw = jogador.ry + 0.35;
        snapCam = true;
        return { x: a.x, z: a.z, nome: a.nome || tipo };
      },
      interagir: () => { const it = interacaoAtual(); if (it) { it.fazer(); return it.texto; } return null; },
      latir: () => vidaCao.latir(jogador, persAtual?.inst, { npcsPedestres: cidade.npcs || [], veiculos, trafego: cidade.trafego || [] }),
      fazerXixi: () => vidaCao.fazerXixiLivre(jogador, persAtual?.inst),
      acelerarFilhotes: () => vidaCao.acelerarNascimento(jogador, persAtual?.inst),
    },
    abertura: { duracao: abertura.duracao, marcos: () => abertura.linha.map(s => [s.t0, s.t1, s.loc.id]), irPara: t => abertura.irPara(t), pular: () => abertura.pular(), iniciar: () => iniciarAbertura() },
    sala: { escolher: (campo, id) => sala.escolher(campo, id), jogar: () => document.getElementById('sala-jogar').click(), abrir: () => entrarSala() },
    passo: (dt, semRender = false) => passo(dt, semRender),
    camInfo: () => ({ yaw: +camYaw.toFixed(3), modo: camModo, pitchFP: +camPitchFP.toFixed(3), ryVeic: jogador.veiculo ? +jogador.veiculo.ry.toFixed(3) : null, vel: jogador.veiculo ? +jogador.veiculo.vel.toFixed(1) : null, fov: +camera.fov.toFixed(1), off: [camOff.x, camOff.y, camOff.z].map(n => +n.toFixed(2)), arrastando, sem: +tempoSemMouse.toFixed(2) }),
    render: () => ({ chamadas: renderer.info.render.calls, triangulos: renderer.info.render.triangles, geometrias: renderer.info.memory.geometries, texturas: renderer.info.memory.textures, pr: +renderer.getPixelRatio().toFixed(2), qualidade: qualAtual.id }),
    qualidade: id => aplicarQualidade(id, false),
    entrar: () => { entrarOuSairVeiculo(); snapCam = true; },
    teleportar: id => { const pt = PONTOS_TELEPORTE.find(p => p.id === id); if (pt) teleportar(pt); },
    irPara: (x, z, ang = 0) => teleportar({ id: 'custom', nome: 'Custom', x, z, ang }),
    lua: () => lua, viajar: d => viajar(d), irParaLua: () => irParaLua(), irParaMarte: () => irParaMarteExosfera(),
    noite: v => { ehNoite = v; aplicarClima(); },
    chuva: v => { ehChuva = v; rainLines.visible = ehChuva; aplicarClima(); },
    qualidade: id => aplicarQualidade(id, false),
    sirene: v => { if (jogador.veiculo?.temSirene) { jogador.veiculo.sirene = v; $('btn-sirene').classList.toggle('ativo', v); } },
    carregarTrex: () => garantirTrex(false),
    trex: () => ({
      carregado: trexState.carregado,
      estado: trexState.estado,
      x: trexState.x,
      z: trexState.z,
      visivel: !!trexState.inst?.grupo.visible,
    }),
    visibilidade: () => visibilidade.estado(),
    perf: () => ({
      fps: fpsAtual,
      qualidade: qualAtual.id,
      pr: +prAtual.toFixed(2),
      emInterior: _modoInteriorAtivo,
      calls: renderer.info.render.calls,
      triangles: renderer.info.render.triangles,
      geometries: renderer.info.memory.geometries,
      textures: renderer.info.memory.textures,
      programs: renderer.info.programs?.length || 0,
      ...cidade.getStats(),
      vis: visibilidade.estado(),
    }),
    stats: () => ({
      fps: fpsAtual,
      qualidade: qualAtual.id,
      calls: renderer.info.render.calls,
      triangles: renderer.info.render.triangles,
      geometries: renderer.info.memory.geometries,
      textures: renderer.info.memory.textures,
      ...cidade.getStats(),
    }),
  };
  passo(0.016);
  loop();
}
