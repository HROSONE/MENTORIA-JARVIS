// ====================================================================================================
// SUPERFÍCIE, ENTRADA PELA EXOSFERA E TERRAFORMAÇÃO DE MARTE (Hryz City)
// Construído com modelos 3D do Blender 4.0 e texturas/altimetria reais em domínio público da NASA/USGS:
//   - videos/biblioteca3d/cenarios/marte_superficie/marte_terreno.glb (1400m × 1400m + horizonte MOLA 14 km + Arco)
//   - videos/biblioteca3d/cenarios/marte_superficie/marte_rochas.glb  (6 famílias de rochas Perseverance PIA26481)
//   - videos/biblioteca3d/cenarios/marte_superficie/marte_estruturas.glb (Rover 6x6 + 4 Megaestruturas)
//   - videos/biblioteca3d/veiculos/nave_marte/nave_marte.glb (Nave HRYZ-MARS)
//
// Fluxo completo:
//   1. Entrada pela EXOSFERA de Marte (~180 km) com escudo de plasma incandescente;
//   2. Mergulho atravessando densas camadas 3D de NUVENS marcianas de gelo e poeira;
//   3. Voo rasante pilotável pelo DESFILADEIRO passando entre as MONTANHAS estratificadas (+130 m);
//   4. Frenagem retropropulsiva e POUSO NO SOLO da Bacia Jezero-Ares com tempestade radial de poeira;
//   5. EXPLORAÇÃO MÁXIMA (a pé com gravidade 0,38g + Jetpack Marciano OU dirigindo o Rover 6x6 Pressurizado);
//   6. TERRAFORMAÇÃO EM TEMPO REAL (0% → 100%): Pressão/Calor, Água Líquida (Lago + Rio), Escudo Magnético/Céu Azul e Biosfera Verde!
// ====================================================================================================
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export const ORIGEM_MARTE_SOLO = new THREE.Vector3(45000, 0, 45000);
export const G_MARTE = 6.65;   // ~38% da gravidade de jogo da Terra (17,5 * 0,38 = 6,65)

const L = 1400;
const N = 401;                                                                     // malha do terreno v2 (era 321)
const PASSO = L / (N - 1);

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const suave = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };

// Coordenadas locais (relativas a ORIGEM_MARTE_SOLO) dos marcos planetários
// Ordem da terraformação (v2, o dono achou a lógica errada: dava para ligar o Biodomo antes de ter água ou ar):
//   1. Amostras (4): o estudo do solo e do gelo diz onde e como agir;
//   2. Torre da Magnetosfera: sem campo magnético o vento solar arranca a atmosfera (foi assim que Marte a perdeu, MAVEN/NASA);
//   3. Usina Geotérmica: gases de estufa → mais pressão e calor;
//   4. Extrator Aquífero: água só fica líquida acima de ~6 mbar e 0 °C (ponto triplo), então vem depois da usina;
//   5. Biodomo: as plantas precisam de água e CO₂ e devolvem O₂ → por último.
const ORDEM_ESTACOES = ['torre', 'usina', 'aquifero', 'biodomo'];
const REQUISITO = { torre: null, usina: 'torre', aquifero: 'usina', biodomo: 'aquifero' };
const MOTIVO_BLOQUEIO = {
  torre: 'Colete as 4 amostras primeiro: elas mostram onde o campo magnético precisa ser criado.',
  usina: 'Sem a Torre da Magnetosfera, o vento solar levaria os gases embora. Ative a Torre antes.',
  aquifero: 'A água ferveria e congelaria com 6 mbar e −63 °C. Ative a Usina antes (pressão e calor).',
  biodomo: 'As plantas precisam de água líquida. Ative o Extrator Aquífero antes.',
};
const TEMPO_CALIBRAR = 3.5;   // segundos parado perto da estação para ligar
const LOCAIS = {
  pouso:   { x: 0,    z: 0,    ry: 0.0 },
  rover:   { x: -16,  z: 13,   ry: 2.35 },
  biodomo: { x: 38,   z: -22,  rCol: 12.6, rInt: 18.5, nome: 'Núcleo Biodomo Central (Biosfera & O₂)' },
  usina:   { x: -330, z: 230,  rCol: 10.2, rInt: 18.0, nome: 'Usina Geotérmica (Pressão & Calor)' },
  aquifero:{ x: 252,  z: 224,  rCol: 8.0,  rInt: 16.5, nome: 'Extrator Aquífero (Derreter Gelo Korolev)' },
  torre:   { x: 365,  z: -245, rCol: 8.5,  rInt: 16.5, nome: 'Torre da Magnetosfera (Escudo & Céu Azul)' },
};

const AMOSTRAS_DEF = [
  { id: 'am_canion',  x: 16,   z: -215, nome: 'Amostra Sedimentar · Boca do Desfiladeiro' },
  { id: 'am_arco',    x: 318,  z: -205, nome: 'Amostra de Arenito · Arco Natural Kimberley' },
  { id: 'am_dunas',   x: -248, z: 182,  nome: 'Amostra de Olivina · Dunas Escuras Séítah' },
  { id: 'am_mirante', x: -215, z: -335, nome: 'Amostra Basáltica · Cume da Montanha Titã' },
];

function texParticulaSuave(corHex = '#ffffff', corBorda = 'rgba(255,255,255,0)') {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 2, 64, 64, 62);
  gr.addColorStop(0.0, corHex);
  gr.addColorStop(0.42, corHex);
  gr.addColorStop(1.0, corBorda);
  g.fillStyle = gr;
  g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function texNuvemVolumetrica() {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d');
  g.clearRect(0, 0, 256, 256);
  const bolhas = [
    [128, 132, 92, 0.52], [86, 138, 72, 0.40], [172, 136, 74, 0.40],
    [114, 98, 68, 0.36], [150, 106, 62, 0.34], [128, 156, 76, 0.32],
  ];
  for (const [bx, by, br, op] of bolhas) {
    const gr = g.createRadialGradient(bx, by, br * 0.08, bx, by, br);
    gr.addColorStop(0.0, `rgba(255, 246, 236, ${op})`);
    gr.addColorStop(0.55, `rgba(242, 214, 190, ${op * 0.55})`);
    gr.addColorStop(1.0, 'rgba(220, 180, 150, 0)');
    g.fillStyle = gr;
    g.beginPath();
    g.arc(bx, by, br, 0, Math.PI * 2);
    g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

class SomMarteSolo {
  constructor() { this.ctx = null; this._timerSusp = null; }
  _garantir(dur = 0.6) {
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (AC) this.ctx = new AC();
    }
    if (this.ctx?.state === 'suspended') this.ctx.resume().catch(() => {});
    clearTimeout(this._timerSusp);
    this._timerSusp = setTimeout(() => { this.ctx?.suspend?.().catch(() => {}); }, Math.ceil(dur * 1000) + 120);
    return this.ctx;
  }
  reentrada() {
    const c = this._garantir(1.5); if (!c) return;
    const t0 = c.currentTime;
    const o = c.createOscillator(), g = c.createGain();
    o.type = 'sawtooth';
    o.frequency.setValueAtTime(92, t0);
    o.frequency.exponentialRampToValueAtTime(48, t0 + 1.4);
    g.gain.setValueAtTime(0.09, t0);
    g.gain.exponentialRampToValueAtTime(0.001, t0 + 1.45);
    o.connect(g).connect(c.destination);
    o.start(t0); o.stop(t0 + 1.5);
  }
  ativarEstacao() {
    const c = this._garantir(0.8); if (!c) return;
    const t0 = c.currentTime;
    for (const [f, dt] of [[330, 0], [440, 0.11], [660, 0.22], [880, 0.34]]) {
      const o = c.createOscillator(), g = c.createGain();
      o.type = 'triangle';
      o.frequency.setValueAtTime(f, t0 + dt);
      g.gain.setValueAtTime(0.13, t0 + dt);
      g.gain.exponentialRampToValueAtTime(0.001, t0 + dt + 0.36);
      o.connect(g).connect(c.destination);
      o.start(t0 + dt); o.stop(t0 + dt + 0.38);
    }
  }
  jetpack() {
    const c = this._garantir(0.25); if (!c) return;
    const t0 = c.currentTime;
    const o = c.createOscillator(), g = c.createGain();
    o.type = 'triangle';
    o.frequency.setValueAtTime(145, t0);
    o.frequency.exponentialRampToValueAtTime(98, t0 + 0.12);
    g.gain.setValueAtTime(0.045, t0);
    g.gain.exponentialRampToValueAtTime(0.001, t0 + 0.13);
    o.connect(g).connect(c.destination);
    o.start(t0); o.stop(t0 + 0.14);
  }
}

export class SuperficieMarte {
  constructor({ scene, camera, base, toast, onPontos, aoRegistrarRover, definirVisibilidadeJogador, aoPrepararGuerreiro, aoPousarNoSolo, aoSairParaSala, somMudo }) {
    this.scene = scene;
    this.camera = camera;
    this.base = base;
    this.toast = toast || (() => {});
    this.onPontos = onPontos || (() => {});
    this.aoRegistrarRover = aoRegistrarRover || (() => {});
    this.definirVisibilidadeJogador = definirVisibilidadeJogador || (() => {});
    this.aoPrepararGuerreiro = aoPrepararGuerreiro || (() => Promise.resolve());
    this.aoPousarNoSolo = aoPousarNoSolo || (() => {});
    this.aoSairParaSala = aoSairParaSala || (() => {});
    this.somMudo = somMudo || (() => false);

    this.som = new SomMarteSolo();
    this.loader = new GLTFLoader();
    this.texLoader = new THREE.TextureLoader();

    this.raiz = new THREE.Group();
    this.raiz.name = 'MarteSuperficie';
    this.raiz.position.copy(ORIGEM_MARTE_SOLO);
    this.raiz.visible = false;
    this.scene.add(this.raiz);

    this.H = new Float32Array(N * N);
    this.rochasCol = [];
    this.carregado = false;
    this.carregando = null;

    this.ativa = false;
    // 'inativa' | 'descida' | 'cutscene_traje' | 'explorando' | 'cine_terraformado'
    this.estado = 'inativa';
    this.t = 0;
    this.tDescida = 0;
    this.tCineTraje = 0;
    this.durCineTraje = 13.0;
    this.durDescida = 23.0;
    this.camDescidaModo = 0;     // 0 = 3ª pessoa heroica, 1 = Cockpit parabrisa, 2 = Asa cinematográfica
    this.desvioX = 0;
    this.desvioY = 0;
    this.velDesvioX = 0;
    this.velDesvioY = 0;

    // Estado da Terraformação em Tempo Real (0.0 -> 1.0)
    this.estacoes = {
      usina: false,       // +20%: Pressão & Calor
      aquifero: false,    // +20%: Água Líquida (Lago Korolev + Rio Neretva)
      torre: false,       // +20%: Escudo Magnético & Céu Azul
      biodomo: false,     // +20%: Biosfera & Oxigênio 21%
    };
    this.amostrasColetadas = 0;  // 0..4 (+5% cada = +20%)
    this.progressoAlvo = 0;      // 0..1
    this.progressoVisual = 0;    // interpola suavemente p/ transformar céu, água e vegetação ao vivo!
    this.celebrado100 = false;

    // Jetpack Marciano do Astronauta
    this.jetpackEnergia = 100;
    this.jetpackUsando = false;
    this._somJetCool = 0;

    // Referências 3D
    this.matTerreno = null;
    this.uniformVerde = { value: 0.0 };
    this.ceu = null;
    this.fogMarte = new THREE.FogExp2(0xcfa07c, 0.0008);                     // v2: neblina de poeira (os morros ao longe desbotam)
    this.nave = null;
    this.chamasNave = [];
    this.escudoPlasma = null;
    this.nuvensDescida = [];
    this.nuvensCeu = [];
    this.aguaGrupo = null;
    this.aguaUniforms = { t: { value: 0 }, kAgua: { value: 0 } };
    this.vegetacaoMesh = null;
    this.vegetacaoMatas = [];
    this.plumasTermicas = [];
    this.auroraMesh = null;
    this.feixeMag = null;
    this.amostrasObjs = [];
    this.balizasEstacoes = [];
    this.dustDevils = [];
    this.poeiraPouso = null;
    this.jatosJetpack = null;
    this.pegadas = null;
    this.pegI = 0;
    this.pegLado = 1;
    this.pegUlt = null;
    this.roverInfo = null;

    this._M4 = new THREE.Matrix4();
    this._Q = new THREE.Quaternion();
    this._E = new THREE.Euler();
    this._V = new THREE.Vector3();
    this._S = new THREE.Vector3(1, 1, 1);

    this._vincularHud();
  }

  _vincularHud() {
    this.elHudDescida = document.getElementById('hud-marte-descida');
    this.elDescCamada = document.getElementById('mdesc-camada');
    this.elDescAlt = document.getElementById('mdesc-alt');
    this.elDescVel = document.getElementById('mdesc-vel');
    this.elDescTemp = document.getElementById('mdesc-temp');
    this.elDescBarra = document.getElementById('mdesc-barra');
    this.elBtnCamDesc = document.getElementById('mdesc-btn-cam');
    this.elBtnPularDesc = document.getElementById('mdesc-btn-pular');

    this.elHudTerra = document.getElementById('hud-marte-terra');
    this.elTerraPct = document.getElementById('mterra-pct');
    this.elTerraBarra = document.getElementById('mterra-barra');
    this.elTerraPres = document.getElementById('mterra-pres');
    this.elTerraTemp = document.getElementById('mterra-temp');
    this.elTerraO2 = document.getElementById('mterra-o2');
    this.elTerraAgua = document.getElementById('mterra-agua');
    this.elTerraJet = document.getElementById('mterra-jet');
    this.elTerraAlvo = document.getElementById('mterra-alvo');
    this.elTerraLista = document.getElementById('mterra-objs');
    this.elBtnJetpack = document.getElementById('touch-jetpack-marte');

    // cutscene do dono (vídeo): chegada, troca pelo traje de combate e saída da nave
    this.elCinePouso = document.getElementById('cine-pouso-marte');
    this.elVideoPouso = document.getElementById('video-pouso-marte');
    this.elBtnPularCinePouso = document.getElementById('btn-pular-cine-pouso');
    this.elBtnSomCinePouso = document.getElementById('btn-som-cine-pouso');
    this.elBtnPularCinePouso?.addEventListener('click', () => this.pularCutscenePouso());
    this.elBtnSomCinePouso?.addEventListener('click', () => { const v = this.elVideoPouso; if (v) { v.muted = false; v.play().catch(() => {}); } this.elBtnSomCinePouso.classList.add('oculto'); });
    this.elVideoPouso?.addEventListener('ended', () => { if (this.ativa && this.estado === 'cutscene_traje') this._finalizarDesembarque(); });
    this.elVideoPouso?.addEventListener('error', () => { if (this.ativa && this.estado === 'cutscene_traje') this._finalizarDesembarque(); });
    this.elBtnCamDesc?.addEventListener('click', () => this.alternarCameraDescida());
    this.elBtnPularDesc?.addEventListener('click', () => this.pularDescida());

    if (this.elBtnJetpack) {
      const ligar = e => { e.preventDefault(); this.jetpackTouch = true; };
      const desligar = e => { e.preventDefault(); this.jetpackTouch = false; };
      this.elBtnJetpack.addEventListener('pointerdown', ligar);
      this.elBtnJetpack.addEventListener('pointerup', desligar);
      this.elBtnJetpack.addEventListener('pointercancel', desligar);
      this.elBtnJetpack.addEventListener('pointerleave', desligar);
    }

    addEventListener('keydown', e => {
      if (!this.ativa) return;
      if (this.estado === 'descida') {
        if (e.code === 'KeyV') this.alternarCameraDescida();
        if (e.code === 'Enter') this.pularDescida();
      } else if (this.estado === 'cutscene_traje') {
        if (e.code === 'Enter' || e.code === 'Escape') this.pularCutscenePouso();
      }
    });
  }

  alternarCameraDescida() {
    if (this.estado !== 'descida') return;
    this.camDescidaModo = (this.camDescidaModo + 1) % 3;
    const nomes = ['🎥 3ª Pessoa', '🪟 Cockpit', '✈️ Asa'];
    if (this.elBtnCamDesc) this.elBtnCamDesc.textContent = nomes[this.camDescidaModo];
  }

  // ====================================================================================================
  // CARREGAMENTO DOS MODELOS BLENDER + TEXTURAS NASA
  // ====================================================================================================
  async carregar(aoProgresso) {
    if (this.carregado) return;
    if (this.carregando) return this.carregando;

    this.carregando = (async () => {
      aoProgresso?.('Carregando Superfície de Marte (NASA MOLA/HiRISE)…');
      const pasta = `${this.base}/cenarios/marte_superficie`;
      const [terGltf, rocGltf, estGltf, naveGltf, meta] = await Promise.all([
        this.loader.loadAsync(`${pasta}/marte_terreno.glb`),
        this.loader.loadAsync(`${pasta}/marte_rochas.glb`),
        this.loader.loadAsync(`${pasta}/marte_estruturas.glb`),
        this.loader.loadAsync(`${this.base}/veiculos/nave_marte/nave_marte.glb`),
        fetch(`${pasta}/rochas_marte.json`).then(r => r.json()).catch(() => ({ rochas: [] })),
      ]);

      // 1. Terreno 1400m × 1400m + Horizonte 14 km + Arco Marciano + Shader vivo de detalhe NASA + vegetação de terraformação!
      const detTex = this.texLoader.load(`${pasta}/marte_detalhe_normal.jpg`);
      detTex.wrapS = detTex.wrapT = THREE.RepeatWrapping;
      const detCor = this.texLoader.load(`${pasta}/marte_detalhe_cor.jpg`);
      detCor.wrapS = detCor.wrapT = THREE.RepeatWrapping;

      terGltf.scene.traverse(o => {
        if (!o.isMesh) return;
        o.receiveShadow = true;
        o.castShadow = o.name === 'ArcoMarciano';
        if (o.name === 'MarteTerreno') {
          const p = o.geometry.attributes.position;
          for (let i = 0; i < p.count; i++) {
            const j = Math.round((p.getX(i) + L / 2) / PASSO);
            const k = Math.round((p.getZ(i) + L / 2) / PASSO);
            if (j >= 0 && j < N && k >= 0 && k < N) this.H[k * N + j] = p.getY(i);
          }
        }
        const m = o.material;
        if (m && m.normalMap && !m.userData.marteDet) {
          m.userData.marteDet = true;
          m.roughness = 0.94;
          m.metalness = 0.0;
          m.envMapIntensity = 0.25;
          const uVerde = this.uniformVerde;
          m.onBeforeCompile = sh => {
            sh.uniforms.detN = { value: detTex };
            sh.uniforms.detC = { value: detCor };
            sh.uniforms.uVerde = uVerde;
            sh.vertexShader = sh.vertexShader
              .replace('#include <common>', '#include <common>\nvarying vec3 vPosMarte;')
              .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPosMarte = position;');
            sh.fragmentShader = sh.fragmentShader
              .replace('#include <common>', '#include <common>\nuniform sampler2D detN;\nuniform sampler2D detC;\nuniform float uVerde;\nvarying vec3 vPosMarte;')
              .replace(
                '#include <color_fragment>',
                `#include <color_fragment>
                // cascalho de perto (foto da Curiosity, 4 m), some aos poucos até ~60 m
                float dCam = length(vViewPosition);
                float kDet = 1.0 - smoothstep(18.0, 70.0, dCam);
                float cas = texture2D(detC, vPosMarte.xz * 0.25).r * 0.65 + texture2D(detC, vPosMarte.xz * 0.061).r * 0.35;
                diffuseColor.rgb *= mix(1.0, 0.45 + cas * 1.1, kDet * 0.85);
                if (uVerde > 0.005) {
                  float bacia = smoothstep(26.0, -4.0, vPosMarte.y);
                  float ruidoBio = 0.5 + 0.5 * sin(vPosMarte.x * 0.055 + cos(vPosMarte.z * 0.048) * 2.5) * cos(vPosMarte.z * 0.062 - vPosMarte.x * 0.02);
                  float musgo = clamp(uVerde * bacia * smoothstep(0.28, 0.78, ruidoBio) * 0.78, 0.0, 0.76);
                  vec3 corMusgo = mix(vec3(0.11, 0.30, 0.10), vec3(0.20, 0.44, 0.15), ruidoBio);
                  diffuseColor.rgb = mix(diffuseColor.rgb, corMusgo, musgo);
                }`
              )
              .replace(
                'mapN.xy *= normalScale;',
                'mapN.xy *= normalScale;\n  vec3 dN = texture2D(detN, vNormalMapUv * 280.0).xyz * 2.0 - 1.0; mapN = normalize(vec3(mapN.xy + dN.xy * 0.85, mapN.z));'
              );
          };
          m.customProgramCacheKey = () => 'marteTerrenoNASAVivo';
          this.matTerreno = m;
        }
      });
      this.raiz.add(terGltf.scene);
      // Colisores das duas bases do Arco Natural Kimberley (318, -205, rot 38°)
      this.rochasCol.push(
        [ORIGEM_MARTE_SOLO.x + 311.0, ORIGEM_MARTE_SOLO.z - 210.5, 3.2],
        [ORIGEM_MARTE_SOLO.x + 325.0, ORIGEM_MARTE_SOLO.z - 199.5, 3.2]
      );

      // 2. Rochas instanciadas com textura real Perseverance PIA26481
      const formas = [];
      rocGltf.scene.traverse(o => {
        if (o.isMesh && /^RochaMarte\d/.test(o.name)) formas[+o.name.replace('RochaMarte', '')] = o;
      });
      const lista = meta?.rochas || [];
      for (let v = 0; v < formas.length; v++) {
        const f = formas[v];
        if (!f) continue;
        const minhas = lista.filter(r => r[4] === v);
        if (!minhas.length) continue;
        f.material.envMapIntensity = 0.25;
        const im = new THREE.InstancedMesh(f.geometry, f.material, minhas.length);
        im.castShadow = true;
        im.receiveShadow = true;
        minhas.forEach(([x, z, s, rot], i) => {
          this._Q.setFromEuler(this._E.set(0, rot, 0));
          const y = this.alturaLocal(x, z) - 0.14 * s;
          this._M4.compose(this._V.set(x, y, z), this._Q, this._S.set(s, s, s));
          im.setMatrixAt(i, this._M4);
          if (s > 0.72) this.rochasCol.push([x + ORIGEM_MARTE_SOLO.x, z + ORIGEM_MARTE_SOLO.z, s * 0.92]);
        });
        im.instanceMatrix.needsUpdate = true;
        im.computeBoundingSphere();
        this.raiz.add(im);
      }

      // 3. Megaestruturas de Terraformação + Rover Marciano 6x6 Pressurizado
      this._montarEstruturasERover(estGltf.scene);

      // 4. Nave HRYZ-MARS + Escudo de Plasma de Reentrada + Jatos Retropropulsivos
      this._montarNaveDescida(naveGltf.scene);

      // 5. Céu Atmosférico Dinâmico (Ocre NASA -> Azul Terraformado) + Fobos/Deimos + Nuvens 3D + Água + Biosfera + Efeitos
      this._criarCeuAtmosfera(`${pasta}/fobos.jpg`);
      this._criarCamadasNuvens();
      this._criarHidrosfera();
      this._criarBiosfera();
      this._criarEfeitosSuperficie();
      this._criarAmostrasEBalizas();

      this.carregado = true;
    })();
    return this.carregando;
  }

  _ajustarPbr(raizObj) {
    raizObj.traverse(m => {
      if (!m.isMesh) return;
      m.castShadow = true;
      m.receiveShadow = true;
      if (m.material) {
        m.material = m.material.clone();
        if (typeof m.material.metalness === 'number') m.material.metalness = Math.min(m.material.metalness, 0.36);
        m.material.envMapIntensity = 0.45;
      }
    });
  }

  _montarEstruturasERover(cenaEst) {
    const pegar = nome => {
      const orig = cenaEst.getObjectByName(nome);
      if (!orig) return null;
      const c = orig.clone(true);
      c.position.set(0, 0, 0);
      this._ajustarPbr(c);
      return c;
    };

    // Megaestruturas assentadas no terreno nivelado
    const mapaEst = [
      ['NucleoBiodomo', LOCAIS.biodomo],
      ['UsinaGeotermica', LOCAIS.usina],
      ['ExtratorAquifero', LOCAIS.aquifero],
      ['TorreMagnetosfera', LOCAIS.torre],
    ];
    this.objsEstacoes = {};
    for (const [nomeGlb, cfg] of mapaEst) {
      const obj = pegar(nomeGlb);
      if (!obj) continue;
      const y = this.alturaLocal(cfg.x, cfg.z);
      obj.position.set(cfg.x, y, cfg.z);
      this.raiz.add(obj);
      this.objsEstacoes[nomeGlb] = obj;
      this.rochasCol.push([ORIGEM_MARTE_SOLO.x + cfg.x, ORIGEM_MARTE_SOLO.z + cfg.z, cfg.rCol]);
    }

    // Esconde grama interna do Biodomo até ativar ou deixa semi-ativa como estufa embrionária
    this.objsEstacoes.NucleoBiodomo?.traverse(m => {
      if (m.isMesh && m.name.startsWith('Bio_Copa')) m.scale.setScalar(0.45);
    });

    // Rover Marciano 6x6 Pressurizado (registrado como veículo dirigível real em jogo.js!)
    const roverObj = pegar('RoverMarte6x6');
    if (roverObj) {
      const rodas = [];
      roverObj.traverse(o => {
        if (/^RodaRover\d$/.test(o.name)) rodas.push(o);
      });
      const wx = ORIGEM_MARTE_SOLO.x + LOCAIS.rover.x;
      const wz = ORIGEM_MARTE_SOLO.z + LOCAIS.rover.z;
      const wy = this.altura(wx, wz);
      roverObj.position.set(wx, wy, wz);
      roverObj.rotation.y = LOCAIS.rover.ry;
      roverObj.visible = false;
      this.scene.add(roverObj);

      const roverApi = {
        grupo: roverObj,
        rodar(dist) {
          const ang = dist / 0.52;
          for (const r of rodas) r.rotation.x = ang;
        },
        esterco(ang) {
          if (rodas[0]) rodas[0].rotation.y = ang * 0.85;
          if (rodas[1]) rodas[1].rotation.y = ang * 0.85;
        },
        freio() {},
        re() {},
        seta() {},
      };
      this.roverInfo = {
        id: 'rover_marte',
        nome: 'Rover Marciano 6×6 NASA',
        obj: roverObj,
        api: roverApi,
        x: wx,
        z: wz,
        ry: LOCAIS.rover.ry,
        vel: 0,
        steer: 0,
        dist: 0,
        acel: 28,
        velMax: 52,
        velRe: 16,
        freio: 34,
        raio: 2.3,
        sirene: false,
        farois: true,
        ehPolicia: false,
        apenasMarte: true,
        camDist: 8.2,
        camAlt: 3.1,
        capoY: 1.95,
        capoZ: 0.85,
      };
      this.aoRegistrarRover(this.roverInfo);
    }
  }

  _montarNaveDescida(cenaNave) {
    this.nave = new THREE.Group();
    const modelo = cenaNave.clone(true);
    this._ajustarPbr(modelo);
    modelo.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(modelo);
    const tam = new THREE.Vector3();
    box.getSize(tam);
    const esc = 9.5 / Math.max(tam.x, tam.y, tam.z, 0.001);
    modelo.scale.setScalar(esc);
    modelo.updateMatrixWorld(true);
    const box2 = new THREE.Box3().setFromObject(modelo);
    const centro = new THREE.Vector3();
    box2.getCenter(centro);
    // Assenta exatamente a base dos patins em y = 0!
    modelo.position.set(-centro.x, -box2.min.y, -centro.z);
    this.nave.add(modelo);

    // Chamas duplas de plasma + retropropulsão
    this.chamasNave = [];
    const matChama = new THREE.MeshBasicMaterial({
      color: 0x38bdf8, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const matNucleo = new THREE.MeshBasicMaterial({
      color: 0xfef08a, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false,
    });
    for (const sx of [-1.25, 1.25]) {
      const g = new THREE.Group();
      const c1 = new THREE.Mesh(new THREE.ConeGeometry(0.62, 5.2, 16), matChama);
      c1.rotation.x = -Math.PI / 2;
      c1.position.z = -2.6;
      const c2 = new THREE.Mesh(new THREE.ConeGeometry(0.32, 2.8, 12), matNucleo);
      c2.rotation.x = -Math.PI / 2;
      c2.position.z = -1.4;
      g.add(c1, c2);
      g.position.set(sx, 1.35, -4.4);
      this.nave.add(g);
      this.chamasNave.push(g);
    }

    // Escudo térmico incandescente de reentrada na Exosfera/Termosfera!
    const geoEsc = new THREE.SphereGeometry(5.6, 32, 20, 0, Math.PI * 2, 0, Math.PI * 0.56);
    this.matEscudoPlasma = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
      uniforms: { t: { value: 0 }, k: { value: 0 } },
      vertexShader: `
        varying vec2 vUv; varying vec3 vN;
        void main() {
          vUv = uv; vN = normalize(normalMatrix * normal);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }`,
      fragmentShader: `
        uniform float t, k; varying vec2 vUv; varying vec3 vN;
        void main() {
          float ponta = smoothstep(0.85, 0.0, vUv.y);
          float onda = 0.72 + 0.28 * sin(vUv.y * 26.0 - t * 38.0) * cos(vUv.x * 18.0 + t * 21.0);
          vec3 cor = mix(vec3(1.0, 0.28, 0.04), vec3(1.0, 0.88, 0.52), ponta);
          cor = mix(cor, vec3(0.45, 0.85, 1.0), smoothstep(0.75, 1.0, ponta) * 0.55);
          float a = k * onda * smoothstep(1.0, 0.18, vUv.y);
          gl_FragColor = vec4(cor * a * 1.35, a);
        }`,
    });
    this.escudoPlasma = new THREE.Mesh(geoEsc, this.matEscudoPlasma);
    this.escudoPlasma.rotation.x = Math.PI / 2;
    this.escudoPlasma.position.set(0, 1.45, 1.15);
    this.nave.add(this.escudoPlasma);

    this.raiz.add(this.nave);
  }

  _criarCeuAtmosfera(urlFobos) {
    const g = new THREE.Group();
    this.ceuUniforms = {
      uTerra: { value: 0.0 },      // 0 = Marte selvagem NASA (butterscotch), 1 = Marte terraformado (azul)
      uExosfera: { value: 0.0 },   // 1 = topo da Exosfera (céu negro estrelado acima da atmosfera!)
      uSolDir: { value: new THREE.Vector3(-0.52, 0.38, -0.76).normalize() },
    };

    const domo = new THREE.Mesh(
      new THREE.SphereGeometry(16500, 48, 32),
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        depthWrite: false,
        fog: false,
        uniforms: this.ceuUniforms,
        vertexShader: `
          varying vec3 vDir;
          void main() {
            vDir = normalize(position);
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }`,
        fragmentShader: `
          uniform float uTerra;
          uniform float uExosfera;
          uniform vec3 uSolDir;
          varying vec3 vDir;
          void main() {
            float h = clamp(vDir.y, -0.15, 1.0);
            float kH = pow(clamp(1.0 - max(h, 0.0), 0.0, 1.0), 2.4);

            // Paleta real NASA Curiosity/Perseverance (butterscotch no horizonte -> caramelo/salmão escuro no zênite)
            vec3 zenMarte = vec3(0.50, 0.36, 0.26);                 // v2: céu de dia claro e enevoado (cor de caramelo), não marrom escuro
            vec3 horMarte = vec3(0.88, 0.71, 0.55);
            vec3 ceuMarte = mix(zenMarte, horMarte, kH);

            // Paleta Marte Terraformado (azul-celeste profundo e horizonte dourado-claro respirável!)
            vec3 zenAzul = vec3(0.09, 0.32, 0.68);
            vec3 horAzul = vec3(0.68, 0.86, 0.98);
            vec3 ceuAzul = mix(zenAzul, horAzul, kH);

            vec3 cor = mix(ceuMarte, ceuAzul, uTerra);

            // Na Exosfera (alta altitude na chegada), o zênite abre para o negro do espaço sideral com limbo laranja embaixo!
            vec3 ceuExo = mix(vec3(0.01, 0.015, 0.03), vec3(0.92, 0.45, 0.18), pow(clamp(1.0 - max(h + 0.08, 0.0), 0.0, 1.0), 5.0));
            cor = mix(cor, ceuExo, uExosfera);

            // Disco solar marciano (~0,35° + halo Mie azulado real do entardecer/poeira fina de Marte!)
            float mu = max(dot(normalize(vDir), normalize(uSolDir)), 0.0);
            vec3 haloMarte = mix(vec3(0.72, 0.78, 0.88), vec3(1.0, 0.92, 0.78), uTerra);
            cor += haloMarte * pow(mu, 18.0) * 0.36 * (1.0 - uExosfera * 0.5);
            cor += vec3(1.0, 0.96, 0.88) * smoothstep(0.9994, 0.99985, mu) * 2.2;

            gl_FragColor = vec4(cor, 1.0);
          }`,
      })
    );
    g.add(domo);

    // Estrelas visíveis na Exosfera e levemente no zênite
    const nEst = 1800;
    const posE = new Float32Array(nEst * 3);
    let s = 42;
    const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < nEst; i++) {
      const u = rnd(), a = rnd() * Math.PI * 2, r = Math.sqrt(1 - u * u);
      posE.set([r * Math.cos(a) * 15500, (0.08 + u * 0.92) * 15500, r * Math.sin(a) * 15500], i * 3);
    }
    const geoE = new THREE.BufferGeometry();
    geoE.setAttribute('position', new THREE.BufferAttribute(posE, 3));
    this.matEstrelas = new THREE.PointsMaterial({
      color: 0xfff4ea, size: 1.7, sizeAttenuation: false, transparent: true, opacity: 0.25, fog: false, depthWrite: false,
    });
    g.add(new THREE.Points(geoE, this.matEstrelas));

    // As duas luas reais de Marte: Fobos (maior e irregular) e Deimos (pequena e brilhante)
    const texFobos = this.texLoader.load(urlFobos, t => { t.colorSpace = THREE.SRGBColorSpace; });
    this.fobos = new THREE.Mesh(
      new THREE.DodecahedronGeometry(62, 2),
      new THREE.MeshStandardMaterial({ map: texFobos, roughness: 0.92, fog: false })
    );
    this.fobos.scale.set(1.28, 0.92, 1.05);
    this.fobos.position.set(3600, 2600, -5200);
    g.add(this.fobos);

    this.deimos = new THREE.Mesh(
      new THREE.DodecahedronGeometry(24, 1),
      new THREE.MeshStandardMaterial({ map: texFobos, color: 0xe5d8c8, roughness: 0.9, fog: false })
    );
    this.deimos.position.set(-4800, 3900, -4400);
    g.add(this.deimos);

    // Anel de Aurora Planetária (acende ao ativar a Torre da Magnetosfera!)
    this.auroraMesh = new THREE.Mesh(
      new THREE.RingGeometry(2400, 4800, 64),
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        side: THREE.DoubleSide,
        fog: false,
        uniforms: { t: { value: 0 }, op: { value: 0 } },
        vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
        fragmentShader: `
          uniform float t, op; varying vec2 vUv;
          void main() {
            float r = length(vUv - 0.5) * 2.0;
            float faixa = sin(atan(vUv.y - 0.5, vUv.x - 0.5) * 10.0 + t * 0.8) * 0.5 + 0.5;
            vec3 cor = mix(vec3(0.10, 0.95, 0.65), vec3(0.22, 0.68, 1.0), faixa);
            float a = op * smoothstep(0.45, 0.72, r) * smoothstep(1.0, 0.76, r) * (0.55 + 0.45 * faixa);
            gl_FragColor = vec4(cor * a, a);
          }`,
      })
    );
    this.auroraMesh.rotation.x = Math.PI / 2;
    this.auroraMesh.position.set(0, 1450, 0);
    this.auroraMesh.visible = false;
    g.add(this.auroraMesh);

    this.ceu = g;
    this.raiz.add(g);
  }

  _criarCamadasNuvens() {
    this.texNuvem = texNuvemVolumetrica();
    // 1. Bancos volumétricos 3D na rota de descida (culling dinâmico por distância p/ zero overdraw pesado!)
    this.grupoNuvensDescida = new THREE.Group();
    let s = 91;
    const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);

    for (let i = 0; i < 28; i++) {
      const k = i / 28;
      const z = lerp(-1460, -560, k);
      const rota = this._pontoRotaDescida(6.0 + k * 6.4);
      const espalha = i % 3 === 0 ? 22 : 95;
      const x = rota.x + (rnd() - 0.5) * espalha * 2;
      const y = rota.y + (rnd() - 0.5) * (i % 3 === 0 ? 20 : 55);
      const mat = new THREE.SpriteMaterial({
        map: this.texNuvem,
        color: new THREE.Color().setHSL(0.065, 0.42, 0.78 + rnd() * 0.14),
        transparent: true,
        opacity: 0.66,
        depthWrite: false,
        fog: false,
      });
      const sp = new THREE.Sprite(mat);
      const esc = 68 + rnd() * 82;
      sp.scale.set(esc * 1.55, esc * 0.72, 1);
      sp.position.set(x, Math.max(135, y), z);
      sp.visible = false;
      this.grupoNuvensDescida.add(sp);
      this.nuvensDescida.push(sp);
    }
    this.raiz.add(this.grupoNuvensDescida);

    // 2. Camada planetária permanente de nuvens altas (cirrus ocre no início -> cúmulos brancos na terraformação!)
    this.grupoNuvensCeu = new THREE.Group();
    for (let i = 0; i < 18; i++) {
      const mat = new THREE.SpriteMaterial({
        map: this.texNuvem,
        color: 0xe8c7ad,
        transparent: true,
        opacity: 0.34,
        depthWrite: false,
        fog: false,
      });
      const sp = new THREE.Sprite(mat);
      const esc = 190 + rnd() * 210;
      sp.scale.set(esc * 1.8, esc * 0.58, 1);
      sp.position.set((rnd() - 0.5) * 3200, 360 + rnd() * 210, (rnd() - 0.5) * 3200);
      sp.userData.vx = 6 + rnd() * 9;
      this.grupoNuvensCeu.add(sp);
      this.nuvensCeu.push(sp);
    }
    this.raiz.add(this.grupoNuvensCeu);
  }

  _criarHidrosfera() {
    // Água líquida realista com ondas oblíquas + reflexo Fresnel que preenche o Lago Korolev e o Rio Neretva!
    const matAgua = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: true,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      uniforms: this.aguaUniforms,
      vertexShader: `
        uniform float t;
        varying vec3 vWorld;
        void main() {
          vec4 wp = modelMatrix * vec4(position, 1.0);
          float w1 = sin(dot(wp.xz, vec2(0.21, 0.13)) + t * 1.9);
          float w2 = sin(dot(wp.xz, vec2(-0.14, 0.24)) - t * 1.5);
          wp.y += (w1 + w2) * 0.055;
          vWorld = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }`,
      fragmentShader: `
        uniform float t, kAgua;
        varying vec3 vWorld;
        void main() {
          vec2 p = vWorld.xz;
          // 4 frentes de onda em direções não-ortogonais (zero grade pontilhada!)
          float g1 = cos(dot(p, vec2(0.37, 0.21)) + t * 2.2) * 0.35;
          float g2 = cos(dot(p, vec2(-0.26, 0.41)) - t * 1.8) * 0.30;
          float g3 = cos(dot(p, vec2(0.19, -0.49)) + t * 2.7) * 0.22;
          float g4 = cos(dot(p, vec2(-0.53, -0.17)) - t * 2.1) * 0.18;
          vec3 n = normalize(vec3((g1 * 0.37 - g2 * 0.26 + g3 * 0.19 - g4 * 0.53) * 0.28,
                                  1.0,
                                  (g1 * 0.21 + g2 * 0.41 - g3 * 0.49 - g4 * 0.17) * 0.28));
          vec3 vDir = normalize(cameraPosition - vWorld);
          float fresnel = pow(1.0 - clamp(dot(n, vDir), 0.0, 1.0), 3.2);

          float espuma = smoothstep(0.58, 0.98, 0.5 + 0.25 * (g1 + g2 + g3));
          vec3 azulProf = vec3(0.03, 0.25, 0.46);
          vec3 azulTurq = vec3(0.11, 0.54, 0.74);
          vec3 reflexoCeu = vec3(0.58, 0.82, 0.98);
          vec3 cor = mix(azulProf, azulTurq, 0.42 + 0.28 * g1);
          cor = mix(cor, reflexoCeu, clamp(fresnel * 0.72, 0.0, 0.72));

          vec3 dirSol = normalize(vec3(0.58, 0.62, 0.52));
          vec3 hVec = normalize(dirSol + vDir);
          float spec = pow(max(dot(n, hVec), 0.0), 72.0);
          cor += vec3(0.95, 0.98, 1.0) * (spec * 0.68 + espuma * 0.08);
          gl_FragColor = vec4(cor, clamp(kAgua * 0.91, 0.0, 0.91));
        }`,
    });

    this.aguaGrupo = new THREE.Group();
    // 1) Lago na Cratera Korolev: nível final em y = -8,75 m (fica ~10 m profundo na cratera e 0,55 m abaixo do píer do Extrator em -8,2 m!)
    const geoLago = new THREE.CircleGeometry(122, 64);
    geoLago.rotateX(-Math.PI / 2);
    const malhaLago = new THREE.Mesh(geoLago, matAgua);
    malhaLago.position.set(310, -8.75, 280);

    // 2) Rio Neretva: superfície inclinada acompanhando o declive natural do canal escavado de (45,45) até o Lago Korolev!
    const geoRio = new THREE.PlaneGeometry(250, 230, 56, 56);
    geoRio.rotateX(-Math.PI / 2);
    const posRio = geoRio.attributes.position;
    const cxRio = 152, czRio = 142;
    for (let i = 0; i < posRio.count; i++) {
      const wx = posRio.getX(i) + cxRio;
      const wz = posRio.getZ(i) + czRio;
      const tRio = clamp(((wx - 45.0) * 215.0 + (wz - 45.0) * 195.0) / (215.0 * 215.0 + 195.0 * 195.0), 0.0, 1.0);
      posRio.setY(i, -2.65 - 6.10 * tRio);
    }
    posRio.needsUpdate = true;
    geoRio.computeVertexNormals();
    const malhaRio = new THREE.Mesh(geoRio, matAgua);
    malhaRio.position.set(cxRio, 0, czRio);

    this.aguaGrupo.add(malhaLago, malhaRio);
    this.aguaGrupo.position.y = -10.5;   // começa sob o gelo e sobe até offset 0,0 quando kAgua = 1!
    this.aguaGrupo.visible = false;
    this.raiz.add(this.aguaGrupo);
  }

  _criarBiosfera() {
    // Árvores pioneiras marcianas de 3 copas cônicas sobrepostas (pinheiros/ciprestes ricos em volume e cor)!
    const camadas = [
      { r: 1.48, h: 1.95, y: 1.75, cBase: [0.09, 0.36, 0.16], cTopo: [0.16, 0.56, 0.24] },
      { r: 1.14, h: 1.80, y: 2.85, cBase: [0.11, 0.42, 0.18], cTopo: [0.20, 0.64, 0.28] },
      { r: 0.78, h: 1.60, y: 3.85, cBase: [0.14, 0.48, 0.21], cTopo: [0.26, 0.72, 0.33] },
    ];
    const posArr = [], normArr = [], corArr = [];
    for (const cm of camadas) {
      const g = new THREE.ConeGeometry(cm.r, cm.h, 9, 1).toNonIndexed();
      g.translate(0, cm.y, 0);
      const p = g.attributes.position, n = g.attributes.normal;
      for (let i = 0; i < p.count; i++) {
        const vx = p.getX(i), vy = p.getY(i), vz = p.getZ(i);
        posArr.push(vx, vy, vz);
        normArr.push(n.getX(i), n.getY(i), n.getZ(i));
        const kt = clamp((vy - (cm.y - cm.h * 0.5)) / cm.h, 0, 1);
        corArr.push(
          lerp(cm.cBase[0], cm.cTopo[0], kt),
          lerp(cm.cBase[1], cm.cTopo[1], kt),
          lerp(cm.cBase[2], cm.cTopo[2], kt)
        );
      }
      g.dispose();
    }
    const geoCopa = new THREE.BufferGeometry();
    geoCopa.setAttribute('position', new THREE.Float32BufferAttribute(posArr, 3));
    geoCopa.setAttribute('normal', new THREE.Float32BufferAttribute(normArr, 3));
    geoCopa.setAttribute('color', new THREE.Float32BufferAttribute(corArr, 3));
    const matCopa = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.74, metalness: 0.0 });

    const geoTronco = new THREE.CylinderGeometry(0.20, 0.32, 1.35, 7);
    geoTronco.translate(0, 0.62, 0);
    const matTronco = new THREE.MeshStandardMaterial({ color: 0x5c3a21, roughness: 0.92 });

    let s = 313;
    const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    const pontosBio = [];
    // Ao redor do Biodomo (38, -22), na Bacia Central e nas margens altas do Rio Neretva (sem encostas íngremes!)
    for (let i = 0; i < 290; i++) {
      let bx, bz;
      if (i < 110) {
        const a = rnd() * Math.PI * 2, r = 18 + rnd() * 68;
        bx = LOCAIS.biodomo.x + Math.cos(a) * r;
        bz = LOCAIS.biodomo.z + Math.sin(a) * r;
      } else if (i < 205) {
        const t = rnd() * 0.85;
        const lado = (rnd() < 0.5 ? -1 : 1) * (19 + rnd() * 28);
        bx = 45 + 215 * t + 24 * Math.sin(t * Math.PI * 2.4) + lado * 0.7;
        bz = 45 + 195 * t - 18 * Math.sin(t * Math.PI * 2.0) - lado * 0.7;
      } else {
        const a = rnd() * Math.PI * 2, r = 26 + rnd() * 140;
        bx = Math.cos(a) * r;
        bz = Math.sin(a) * r;
      }
      if (Math.hypot(bx, bz) < 16) continue;
      if (Math.hypot(bx - LOCAIS.biodomo.x, bz - LOCAIS.biodomo.z) < 16.5) continue;
      if (Math.hypot(bx - LOCAIS.rover.x, bz - LOCAIS.rover.z) < 9) continue;
      const by = this.alturaLocal(bx, bz);
      if (by < -1.1 || by > 14.5) continue;
      const declive = Math.hypot(this.alturaLocal(bx + 2.5, bz) - by, this.alturaLocal(bx, bz + 2.5) - by) / 2.5;
      if (declive > 0.32) continue;
      pontosBio.push({ x: bx, y: by - 0.12, z: bz, s: 0.68 + rnd() * 0.92, ry: rnd() * 6.28 });
    }

    this.pontosBio = pontosBio;
    this.bioCopas = new THREE.InstancedMesh(geoCopa, matCopa, pontosBio.length);
    this.bioTroncos = new THREE.InstancedMesh(geoTronco, matTronco, pontosBio.length);
    this.bioCopas.castShadow = true;
    this.bioCopas.visible = false;
    this.bioTroncos.visible = false;
    this.raiz.add(this.bioCopas, this.bioTroncos);
    this._atualizarEscalaBiosfera(0);
  }

  _atualizarEscalaBiosfera(kBio) {
    if (!this.bioCopas || !this.pontosBio?.length) return;
    const vis = kBio > 0.02;
    this.bioCopas.visible = vis;
    this.bioTroncos.visible = vis;
    if (!vis) return;
    for (let i = 0; i < this.pontosBio.length; i++) {
      const p = this.pontosBio[i];
      const atraso = (i / this.pontosBio.length) * 0.55;
      const esc = p.s * suave((kBio - atraso) / 0.45);
      this._Q.setFromEuler(this._E.set(0, p.ry, 0));
      this._M4.compose(this._V.set(p.x, p.y, p.z), this._Q, this._S.set(esc, esc, esc));
      this.bioCopas.setMatrixAt(i, this._M4);
      this.bioTroncos.setMatrixAt(i, this._M4);
    }
    this.bioCopas.instanceMatrix.needsUpdate = true;
    this.bioTroncos.instanceMatrix.needsUpdate = true;
  }

  _criarEfeitosSuperficie() {
    const texPo = texParticulaSuave('rgba(216,126,82,0.85)', 'rgba(180,90,52,0)');
    const texVapor = texParticulaSuave('rgba(235,246,255,0.85)', 'rgba(180,220,255,0)');
    const texChama = texParticulaSuave('rgba(96,210,255,0.95)', 'rgba(255,120,30,0)');

    // 1. Redemoinhos marcianos 3D (Dust Devils) vagando pelas planícies áridas!
    const posDD = [[-145, 95], [160, -85], [-210, -90], [95, 195]];
    for (const [dx, dz] of posDD) {
      const g = new THREE.Group();
      for (let k = 0; k < 9; k++) {
        const sp = new THREE.Sprite(new THREE.SpriteMaterial({
          map: texPo, transparent: true, opacity: 0.34 - k * 0.025, depthWrite: false,
        }));
        const larg = 4.5 + k * 2.4;
        sp.scale.set(larg, 8.5, 1);
        sp.position.y = 3.0 + k * 4.8;
        g.add(sp);
      }
      g.position.set(dx, this.alturaLocal(dx, dz), dz);
      this.raiz.add(g);
      this.dustDevils.push({ g, baseX: dx, baseZ: dz, fase: Math.random() * 6.28 });
    }

    // 2. Colunas térmicas gigantes da Usina Geotérmica (sobem 110 m quando a Usina é ativada!)
    this.grupoPlumaUsina = new THREE.Group();
    this.grupoPlumaUsina.position.set(LOCAIS.usina.x, this.alturaLocal(LOCAIS.usina.x, LOCAIS.usina.z) + 22, LOCAIS.usina.z);
    this.grupoPlumaUsina.visible = false;
    for (let i = 0; i < 22; i++) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({
        map: texVapor, color: i < 5 ? 0xffb37a : 0xeef6ff, transparent: true, opacity: 0.55, depthWrite: false,
      }));
      sp.userData.t = i / 22;
      sp.userData.lado = i % 2 === 0 ? -3.2 : 3.2;
      this.grupoPlumaUsina.add(sp);
      this.plumasTermicas.push(sp);
    }
    this.raiz.add(this.grupoPlumaUsina);

    // 3. Feixe planetário da Torre da Magnetosfera
    this.feixeMag = new THREE.Mesh(
      new THREE.CylinderGeometry(3.8, 1.3, 1600, 20, 1, true),
      new THREE.MeshBasicMaterial({
        color: 0x22d3ee, transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false,
      })
    );
    this.feixeMag.position.set(LOCAIS.torre.x, this.alturaLocal(LOCAIS.torre.x, LOCAIS.torre.z) + 826, LOCAIS.torre.z);
    this.feixeMag.visible = false;
    this.raiz.add(this.feixeMag);

    // 4. Nuvem radial de poeira vermelha levantada pelos motores no pouso e pelos passos/Rover!
    this.poeiraPouso = [];
    this.grupoPoeiraPouso = new THREE.Group();
    for (let i = 0; i < 28; i++) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({
        map: texPo, transparent: true, opacity: 0, depthWrite: false,
      }));
      this.grupoPoeiraPouso.add(sp);
      this.poeiraPouso.push({ sp, a: (i / 28) * Math.PI * 2, r: (i % 4) * 3.5 });
    }
    this.raiz.add(this.grupoPoeiraPouso);

    // 5. Jatos duplos do Jetpack Marciano (seguem as costas do Astronauta no ar!)
    this.jatosJetpack = new THREE.Group();
    for (const sx of [-0.215, 0.215]) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({
        map: texChama, blending: THREE.AdditiveBlending, transparent: true, opacity: 0.9, depthWrite: false,
      }));
      sp.scale.set(0.3, 1.0, 1);
      sp.position.set(sx, 0.66, -0.24);
      this.jatosJetpack.add(sp);
    }
    this.jatosJetpack.visible = false;
    this.scene.add(this.jatosJetpack);

    // 6. Pegadas da bota marciana no regolito ferruginoso
    const cPeg = document.createElement('canvas');
    cPeg.width = 64; cPeg.height = 128;
    const gPeg = cPeg.getContext('2d');
    gPeg.fillStyle = '#fff';
    gPeg.beginPath(); gPeg.ellipse(32, 64, 22, 56, 0, 0, Math.PI * 2); gPeg.fill();
    gPeg.globalCompositeOperation = 'destination-out';
    for (let y = 14; y < 118; y += 9) gPeg.fillRect(8, y, 48, 3.5);
    const tPeg = new THREE.CanvasTexture(cPeg);
    this.pegadas = new THREE.InstancedMesh(
      new THREE.PlaneGeometry(0.17, 0.34).rotateX(-Math.PI / 2),
      new THREE.MeshStandardMaterial({
        color: 0x4a2112, alphaMap: tPeg, transparent: true, opacity: 0.72, depthWrite: false,
        polygonOffset: true, polygonOffsetFactor: -2, roughness: 1,
      }),
      500
    );
    this.pegadas.count = 0;
    this.pegadas.frustumCulled = false;
    this.raiz.add(this.pegadas);
  }

  _criarAmostrasEBalizas() {
    // 4 Amostras Geológicas NASA com cristal e feixe luminoso vertical
    for (const def of AMOSTRAS_DEF) {
      const g = new THREE.Group();
      const y = this.alturaLocal(def.x, def.z);
      g.position.set(def.x, y, def.z);

      const ped = new THREE.Mesh(
        new THREE.CylinderGeometry(0.55, 0.75, 0.35, 10),
        new THREE.MeshStandardMaterial({ color: 0x451a03, roughness: 0.85 })
      );
      ped.position.y = 0.15;
      const cris = new THREE.Mesh(
        new THREE.OctahedronGeometry(0.62, 0),
        new THREE.MeshStandardMaterial({ color: 0xfbbf24, emissive: 0xf59e0b, emissiveIntensity: 1.5, roughness: 0.2 })
      );
      cris.position.y = 1.25;
      const feixe = new THREE.Mesh(
        new THREE.CylinderGeometry(0.18, 0.55, 28, 12, 1, true),
        new THREE.MeshBasicMaterial({ color: 0xfbbf24, transparent: true, opacity: 0.24, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false })
      );
      feixe.position.y = 14.0;
      g.add(ped, cris, feixe);
      this.raiz.add(g);
      this.amostrasObjs.push({ ...def, g, cris, coletada: false });
    }

    // Balizas holográficas verticais nas 4 Megaestruturas para orientar a exploração a quilômetros de distância!
    const balizasCfg = [
      { chave: 'usina',    cfg: LOCAIS.usina,    cor: 0xf97316, alt: 120 },
      { chave: 'aquifero', cfg: LOCAIS.aquifero, cor: 0x38bdf8, alt: 120 },
      { chave: 'torre',    cfg: LOCAIS.torre,    cor: 0xa855f7, alt: 120 },
      { chave: 'biodomo',  cfg: LOCAIS.biodomo,  cor: 0x22c55e, alt: 95 },
    ];
    for (const b of balizasCfg) {
      const y = this.alturaLocal(b.cfg.x, b.cfg.z);
      const anel = new THREE.Mesh(
        new THREE.RingGeometry(b.cfg.rCol + 1.2, b.cfg.rCol + 2.4, 36).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({ color: b.cor, transparent: true, opacity: 0.78, side: THREE.DoubleSide, depthWrite: false })
      );
      anel.position.set(b.cfg.x, y + 0.28, b.cfg.z);
      const coluna = new THREE.Mesh(
        new THREE.CylinderGeometry(0.45, 1.4, b.alt, 14, 1, true),
        new THREE.MeshBasicMaterial({ color: b.cor, transparent: true, opacity: 0.22, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false })
      );
      coluna.position.set(b.cfg.x, y + b.alt * 0.5, b.cfg.z);
      this.raiz.add(anel, coluna);
      this.balizasEstacoes.push({ ...b, anel, coluna });
    }
  }

  // ====================================================================================================
  // FÍSICA DE TERRENO, NORMAL E COLISÃO EM MARTE
  // ====================================================================================================
  alturaLocal(x, z) {
    const fx = clamp((x + L / 2) / PASSO, 0, N - 1.001);
    const fz = clamp((z + L / 2) / PASSO, 0, N - 1.001);
    const j = Math.floor(fx), k = Math.floor(fz);
    const a = fx - j, b = fz - k, i0 = k * N + j;
    return (
      this.H[i0] * (1 - a) * (1 - b)
      + this.H[i0 + 1] * a * (1 - b)
      + this.H[i0 + N] * (1 - a) * b
      + this.H[i0 + N + 1] * a * b
    );
  }

  altura(wx, wz) {
    return this.alturaLocal(wx - ORIGEM_MARTE_SOLO.x, wz - ORIGEM_MARTE_SOLO.z);
  }

  inclinacaoTerreno(wx, wz, ry) {
    const d = 1.6;
    const s = Math.sin(ry), c = Math.cos(ry);
    const hF = this.altura(wx + s * d, wz + c * d);
    const hT = this.altura(wx - s * d, wz - c * d);
    const hD = this.altura(wx - c * d, wz + s * d);
    const hE = this.altura(wx + c * d, wz - s * d);
    return {
      pitch: -Math.atan2(hF - hT, d * 2),
      roll: Math.atan2(hE - hD, d * 2),
    };
  }

  colidir(wx, wz, r) {
    const lim = L / 2 - 10;
    let x = clamp(wx, ORIGEM_MARTE_SOLO.x - lim, ORIGEM_MARTE_SOLO.x + lim);
    let z = clamp(wz, ORIGEM_MARTE_SOLO.z - lim, ORIGEM_MARTE_SOLO.z + lim);
    let bateu = false;

    // Colisão com a Nave Marte pousada em (0, 0)
    const obs = [[ORIGEM_MARTE_SOLO.x, ORIGEM_MARTE_SOLO.z, 4.1]];
    for (const [ox, oz, or] of obs.concat(this.rochasCol)) {
      const dx = x - ox, dz = z - oz;
      const d2 = dx * dx + dz * dz;
      const m = or + r;
      if (d2 < m * m && d2 > 1e-6) {
        const d = Math.sqrt(d2);
        x = ox + (dx / d) * m;
        z = oz + (dz / d) * m;
        bateu = true;
      }
    }
    return { x, z, bateu };
  }

  // ====================================================================================================
  // TRAJETÓRIA DA DESCIDA: EXOSFERA -> NUVENS -> MONTANHAS DO DESFILADEIRO -> POUSO NO SOLO
  // ====================================================================================================
  _xEixoCanion(z) {
    return 52.0 * Math.sin((z + 170.0) / 145.0) - 18.0 * Math.cos((z + 400.0) / 95.0);
  }

  _pontoRotaDescida(t) {
    // 0..6s: Exosfera/Termosfera (z: -1950 -> -1320, y: 690 -> 390)
    // 6..12.5s: Camada de Nuvens (z: -1320 -> -670, y: 390 -> 118)
    // 12.5..19.2s: Voo rasante por dentro do Desfiladeiro entre as Montanhas (+130m nas laterais!, z: -670 -> -85, y: 118 -> 26)
    // 19.2..23.0s: Frenagem retropropulsiva e Pouso suave em (0, 0, y=0)
    if (t < 6.0) {
      const k = t / 6.0;
      const z = lerp(-1950, -1320, k);
      const y = lerp(690, 390, suave(k));
      return { x: this._xEixoCanion(-670) * 0.4, y, z, fase: 'exosfera' };
    }
    if (t < 12.5) {
      const k = (t - 6.0) / 6.5;
      const z = lerp(-1320, -670, k);
      const y = lerp(390, 118, suave(k));
      const x = lerp(this._xEixoCanion(-670) * 0.4, this._xEixoCanion(-670), suave(k));
      return { x, y, z, fase: 'nuvens' };
    }
    if (t < 19.2) {
      const k = (t - 12.5) / 6.7;
      const z = lerp(-670, -85, k);
      const x = this._xEixoCanion(z) * (1.0 - suave((k - 0.78) / 0.22));
      const chao = this.alturaLocal(x, z);
      // Voa a ~34m->24m do piso do cânion enquanto as paredes laterais sobem a +95m..+132m!
      const y = Math.max(chao + lerp(36, 22, k), lerp(96, 24, suave(k)));
      return { x, y, z, fase: 'montanhas' };
    }
    const k = clamp((t - 19.2) / (this.durDescida - 19.2), 0, 1);
    const ks = suave(k);
    const z = lerp(-85, 0, ks);
    const x = lerp(this._xEixoCanion(-85) * 0.1, 0, ks);
    const yChao = this.alturaLocal(0, 0);
    const y = lerp(24, yChao, Math.pow(ks, 0.85));
    return { x, y, z, fase: 'pouso', kPouso: ks };
  }

  // ====================================================================================================
  // CONTROLE DE SESSÃO (INICIAR DESCIDA PELA EXOSFERA / POUSAR / ENCERRAR)
  // ====================================================================================================
  async iniciarEntradaExosfera() {
    await this.carregar();
    this.ativa = true;
    this.raiz.visible = true;
    this.estado = 'descida';
    if (this.elVideoPouso && this.elVideoPouso.preload !== 'auto') { this.elVideoPouso.preload = 'auto'; try { this.elVideoPouso.load(); } catch {} }   // baixa a cutscene durante a descida
    this.t = 0;
    this.tDescida = 0;
    this.voo = null; this._camDesc = null;
    this.camDescidaModo = 0;
    this.desvioX = 0;
    this.desvioY = 0;
    this.velDesvioX = 0;
    this.velDesvioY = 0;
    if (this.elBtnCamDesc) this.elBtnCamDesc.textContent = '🎥 3ª Pessoa';

    this.grupoNuvensDescida.visible = true;
    this.escudoPlasma.visible = true;
    for (const c of this.chamasNave) c.visible = true;
    if (this.roverInfo) {
      this.roverInfo.x = ORIGEM_MARTE_SOLO.x + LOCAIS.rover.x;
      this.roverInfo.z = ORIGEM_MARTE_SOLO.z + LOCAIS.rover.z;
      this.roverInfo.ry = LOCAIS.rover.ry;
      this.roverInfo.vel = 0;
      this.roverInfo.obj.position.set(this.roverInfo.x, this.altura(this.roverInfo.x, this.roverInfo.z), this.roverInfo.z);
      this.roverInfo.obj.rotation.set(0, LOCAIS.rover.ry, 0);
      this.roverInfo.obj.visible = true;
    }

    this.definirVisibilidadeJogador(false);
    document.body.classList.add('modo-superficie-marte', 'em-descida-marte');
    this.elHudDescida?.classList.remove('oculto');
    this.elHudTerra?.classList.add('oculto');
    this.som.reentrada();
    this._atualizarHudTerraformacao();
    this.toast('🪐 EXOSFERA DE MARTE! Atravessando as nuvens e o desfiladeiro das montanhas rumo ao solo! (WASD pilota · V câmera)');
  }

  pularDescida() {
    if (!this.ativa || this.estado !== 'descida') return;
    this._concluirPousoNoSolo();
  }

  _concluirPousoNoSolo() {
    const yPouso = this.alturaLocal(0, 0);
    this.nave.position.set(0, yPouso, 0);
    this.nave.rotation.set(0, 0, 0);
    this.escudoPlasma.visible = false;
    for (const c of this.chamasNave) c.visible = false;
    this.grupoNuvensDescida.visible = false;
    this.grupoNuvensCeu.visible = true;
    for (const p of this.poeiraPouso) p.sp.material.opacity = 0;
    this.ceuUniforms.uExosfera.value = 0;
    if (this.matEstrelas) this.matEstrelas.opacity = 0;                         // pular a descida cedo deixava o céu preso no modo espaço (estrelas)
    if (this.balizaPouso) this.balizaPouso.visible = false; this.voo = null;
    this.elHudDescida?.classList.add('oculto');
    Promise.resolve(this.aoPrepararGuerreiro()).catch(() => {});                 // o modelo do guerreiro carrega enquanto o vídeo passa
    if (!this.elCinePouso || !this.elVideoPouso) { this._finalizarDesembarque(); return; }
    // ---- a cutscene: o astronauta troca de roupa pelo traje de combate e desce da nave para o solo
    this.estado = 'cutscene_traje';
    this._desembarqueIniciado = false;
    this.definirVisibilidadeJogador(false);
    this.elCinePouso.classList.remove('oculto');
    const v = this.elVideoPouso;
    try {
      v.currentTime = 0; v.muted = !!this.somMudo();
      v.play().catch(() => {                                                       // o navegador barrou o som: toca mudo e oferece o botão de som
        v.muted = true; this.elBtnSomCinePouso?.classList.remove('oculto');
        v.play().catch(() => this._finalizarDesembarque());
      });
    } catch { this._finalizarDesembarque(); }
  }

  pularCutscenePouso() {
    if (!this.ativa || this.estado !== 'cutscene_traje') return;
    this._finalizarDesembarque();
  }

  /** chamado a cada quadro durante o vídeo (a cena 3D fica parada atrás da tela preta) */
  atualizarCutsceneTraje(dt) {
    if (!this.ativa || this.estado !== 'cutscene_traje') return;
    this.t += dt;
  }

  _finalizarDesembarque() {
    if (this._desembarqueIniciado) return;
    this._desembarqueIniciado = true;
    try { this.elVideoPouso?.pause(); } catch {}
    this.elCinePouso?.classList.add('oculto');
    this.elBtnSomCinePouso?.classList.add('oculto');
    this.estado = 'explorando';

    document.body.classList.remove('em-descida-marte');
    this.elHudDescida?.classList.add('oculto');
    this.elHudTerra?.classList.remove('oculto');
    this._atualizarHudTerraformacao();

    const spawnX = ORIGEM_MARTE_SOLO.x - 6.8;
    const spawnZ = ORIGEM_MARTE_SOLO.z + 5.2;
    const spawnY = this.altura(spawnX, spawnZ);
    Promise.resolve(this.aoPousarNoSolo({ x: spawnX, y: spawnY, z: spawnZ, ry: 2.15 })).finally(() => {
      if (this.ativa && this.estado === 'explorando') {
        this.definirVisibilidadeJogador(true);
      }
    });
    this.som.ativarEstacao();
    this.toast('🪖 Traje Guerreiro Marciano + Fuzil de Plasma equipados! Explore de Rover 6×6 [E], Jetpack [Espaço] e atire [Clique]!');
  }

  encerrar() {
    if (!this.ativa && !this.raiz.visible) return;
    this.ativa = false;
    this.estado = 'inativa';
    this.raiz.visible = false;
    this.jetpackTouch = false; this.ativando = null;
    try { this.elVideoPouso?.pause(); } catch {}
    this.elCinePouso?.classList.add('oculto');
    if (this.jatosJetpack) this.jatosJetpack.visible = false;
    if (this.roverInfo) this.roverInfo.obj.visible = false;
    document.body.classList.remove('modo-superficie-marte', 'em-descida-marte');
    this.elHudDescida?.classList.add('oculto');
    this.elHudTerra?.classList.add('oculto');
  }

  // ====================================================================================================
  // INTERAÇÕES E MECÂNICAS DE TERRAFORMAÇÃO (0% -> 100%)
  // ====================================================================================================
  _recalcularProgresso() {
    let p = this.amostrasColetadas * 0.05;   // até 0.20
    if (this.estacoes.usina) p += 0.20;
    if (this.estacoes.aquifero) p += 0.20;
    if (this.estacoes.torre) p += 0.20;
    if (this.estacoes.biodomo) p += 0.20;
    this.progressoAlvo = clamp(p, 0, 1);
    this._atualizarHudTerraformacao();

    if (this.progressoAlvo >= 0.999 && !this.celebrado100) {
      this.celebrado100 = true;
      this.estado = 'cine_terraformado';
      this.tCineTerra = 0;
      this.onPontos(2500);
      this.som.ativarEstacao();
      this.toast('🌍 MARTE 100% TERRAFORMADO! Água líquida, céu azul, magnetosfera e biosfera ativa!');
      try { this.aoTerraformado?.(); } catch (_) {}
    }
  }

  ativarEstacao(chave) {
    if (!this.estacoes.hasOwnProperty(chave) || this.estacoes[chave]) return false;
    this.estacoes[chave] = true;
    this.som.ativarEstacao();
    this.onPontos(500);

    if (chave === 'usina') {
      this.grupoPlumaUsina.visible = true;
      this.toast('🔥 Usina Geotérmica ATIVA! Gases estufa liberados: pressão atmosférica e calor subindo!');
    } else if (chave === 'aquifero') {
      this.aguaGrupo.visible = true;
      this.toast('💧 Extrator Aquífero ATIVO! O permafrost da Cratera Korolev está derretendo e formando o Lago e o Rio!');
    } else if (chave === 'torre') {
      this.feixeMag.visible = true;
      this.auroraMesh.visible = true;
      this.toast('🛡️ Torre da Magnetosfera ATIVA! Escudo planetário erguido e poeira dissipando rumo ao céu azul!');
    } else if (chave === 'biodomo') {
      this.objsEstacoes.NucleoBiodomo?.traverse(m => {
        if (m.isMesh && m.name.startsWith('Bio_Copa')) m.scale.setScalar(1.15);
      });
      this.toast('🌱 Síntese Biológica ATIVA! Oxigênio liberado e florestas pioneiras brotando pelo vale!');
    }

    const bal = this.balizasEstacoes.find(b => b.chave === chave);
    if (bal) {
      bal.anel.material.color.setHex(0x4ade80);
      bal.coluna.material.opacity = 0.08;
    }
    this._recalcularProgresso();
    return true;
  }

  /** a estação está liberada (o passo anterior da cadeia foi feito)? */
  estacaoLiberada(chave) {
    const req = REQUISITO[chave];
    if (req === null) return this.amostrasColetadas >= 4;
    return !!this.estacoes[req];
  }

  /** o próximo passo da terraformação, na ordem lógica */
  proximaEtapa(lx = 0, lz = 0) {
    if (this.amostrasColetadas < 4) {
      const rest = this.amostrasObjs.filter(a => !a.coletada).sort((a, b) => Math.hypot(a.x - lx, a.z - lz) - Math.hypot(b.x - lx, b.z - lz));
      if (rest.length) return { tipo: 'amostra', x: rest[0].x, z: rest[0].z, n: `🔬 Amostra: ${rest[0].nome}` };
    }
    for (const ch of ORDEM_ESTACOES) if (!this.estacoes[ch]) return { tipo: 'estacao', chave: ch, x: LOCAIS[ch].x, z: LOCAIS[ch].z, n: LOCAIS[ch].nome };
    return null;
  }

  obterInteracao(wx, wz, emVeiculo = false) {
    if (!this.ativa || this.estado !== 'explorando') return null;
    const lx = wx - ORIGEM_MARTE_SOLO.x;
    const lz = wz - ORIGEM_MARTE_SOLO.z;

    for (const chave of ORDEM_ESTACOES) {
      const cfg = LOCAIS[chave];
      if (this.estacoes[chave] || Math.hypot(lx - cfg.x, lz - cfg.z) >= cfg.rInt) continue;
      if (this.ativando?.chave === chave) {
        const pct = Math.round(100 * this.ativando.t / TEMPO_CALIBRAR);
        return { texto: `⏳ Calibrando ${cfg.nome}… ${pct}% (fique perto)`, fazer: () => {} };
      }
      if (!this.estacaoLiberada(chave)) {
        return { texto: `[E] 🔒 ${cfg.nome} (bloqueada)`, fazer: () => this.toast(`🔒 ${MOTIVO_BLOQUEIO[chave]}`) };
      }
      return {
        texto: `[E] ⚡ Ligar ${cfg.nome}`,
        fazer: () => { this.ativando = { chave, t: 0 }; this.som.ativarEstacao(); this.toast(`⏳ Calibrando ${cfg.nome}… fique perto por ${TEMPO_CALIBRAR.toFixed(1).replace('.', ',')} s`); },
      };
    }

    if (!emVeiculo && Math.hypot(lx, lz) < 7.2) {
      return {
        texto: '[E] 🚀 Voltar para a nave (Sala de Fases)',
        fazer: () => this.aoSairParaSala(),
      };
    }
    return null;
  }

  _atualizarHudTerraformacao(distAlvoTxt = '') {
    const pct = Math.round(this.progressoAlvo * 100);
    if (this.elTerraPct) this.elTerraPct.textContent = `${pct}%`;
    if (this.elTerraBarra) this.elTerraBarra.style.width = `${pct}%`;

    const kP = this.estacoes.usina ? 0.55 + this.progressoVisual * 0.45 : 0;
    const kH = this.estacoes.aquifero ? 0.65 + this.progressoVisual * 0.35 : 0;
    const kO = this.estacoes.biodomo ? 0.65 + this.progressoVisual * 0.35 : 0;

    const mbar = Math.round(lerp(6, 1013, clamp(kP, 0, 1)));
    const tempC = Math.round(lerp(-63, 19, clamp((kP + this.progressoVisual) * 0.5, 0, 1)));
    const o2 = (lerp(0.16, 20.9, clamp(kO, 0, 1))).toFixed(1);
    const agua = Math.round(clamp(kH, 0, 1) * 100);

    if (this.elTerraPres) this.elTerraPres.textContent = `${mbar} mbar`;
    if (this.elTerraTemp) this.elTerraTemp.textContent = `${tempC > 0 ? '+' : ''}${tempC} °C`;
    if (this.elTerraO2) this.elTerraO2.textContent = `${o2}%`;
    if (this.elTerraAgua) this.elTerraAgua.textContent = `${agua}%`;
    if (this.elTerraJet) this.elTerraJet.textContent = `${Math.round(this.jetpackEnergia)}%`;
    if (this.elTerraAlvo && distAlvoTxt) this.elTerraAlvo.textContent = distAlvoTxt;

    if (this.elTerraLista) {
      const linhas = [
        { feito: this.amostrasColetadas >= 4, livre: true,                            txt: `1. 🔬 Amostras do solo (${this.amostrasColetadas}/4)` },
        { feito: this.estacoes.torre,    livre: this.estacaoLiberada('torre'),    txt: '2. 🛡️ Torre da Magnetosfera (Planalto Kimberley)' },
        { feito: this.estacoes.usina,    livre: this.estacaoLiberada('usina'),    txt: '3. 🔥 Usina Geotérmica (Dunas Séítah)' },
        { feito: this.estacoes.aquifero, livre: this.estacaoLiberada('aquifero'), txt: '4. 💧 Extrator Aquífero (Cratera Korolev)' },
        { feito: this.estacoes.biodomo,  livre: this.estacaoLiberada('biodomo'),  txt: '5. 🌱 Biodomo Central (oxigênio)' },
      ];
      this.elTerraLista.innerHTML = linhas
        .map(l => `<div class="fase-item${l.feito ? ' ok' : ''}" style="${!l.feito && !l.livre ? 'opacity:.5' : ''}"><span>${l.feito ? '✅' : (l.livre ? '▶️' : '🔒')}</span><span>${l.txt}</span></div>`)
        .join('');
    }
  }

  // ====================================================================================================
  // ATUALIZAÇÃO POR QUADRO (DESCIDA EXOSFERA / EXPLORAÇÃO + JETPACK + ROVER / TERRAFORMAÇÃO AO VIVO)
  // ====================================================================================================
  // ====================================================================================================
  // DESCIDA PILOTADA (v2: o dono queria pilotar de verdade, não ver um trilho):
  //   0–5 s reentrada com escudo de plasma (controle reduzido); depois voo livre: A/D (joystick ←→) vira e inclina,
  //   W/S (joystick ↑↓) sobe/desce; a velocidade cai sozinha conforme desce (ar mais denso perto do chão).
  //   Perto da base (≤ 230 m e ≤ 150 m de altura) entra o MODO POUSO: a nave para de avançar, você a guia
  //   (W/S frente/trás, A/D lados) até o círculo verde, com uma ajuda leve; ela desce sozinha e toca o chão.
  //   Bater no terreno não mata: a nave é empurrada para cima e perde velocidade. Muito longe → o piloto automático vira de volta.
  // ====================================================================================================
  atualizarDescida(dt, controles = {}) {
    if (!this.ativa || this.estado !== 'descida') return null;
    this.t += dt;
    this.tDescida += dt;
    const g = this.tDescida;
    const v = this.voo || (this.voo = { x: this._xEixoCanion(-670) * 0.4, y: 690, z: -1950, yaw: 0, gama: -0.32, vel: 170, yawRate: 0, roll: 0, fase: 'voo', hx: 0, hz: 0, avisoT: 0 });
    const ctl = g < 5 ? 0.25 : 1;
    const inX = clamp(controles.lado || 0, -1, 1) * ctl, inY = clamp(controles.frente || 0, -1, 1) * ctl;
    const chao = this.alturaLocal(v.x, v.z);
    let agl = v.y - chao;
    const distBase = Math.hypot(v.x, v.z);
    v.avisoT = Math.max(0, v.avisoT - dt);

    if (v.fase === 'voo') {
      // direção: A/D giram (D = direita) e a nave inclina na curva
      // solto, o nariz vira devagar para a base (ajuda); A/D mandam (até ~26°/s)
      const yawBase = Math.atan2(-v.x, -v.z), dYb = Math.atan2(Math.sin(yawBase - v.yaw), Math.cos(yawBase - v.yaw));
      const guia = Math.abs(inX) < 0.1 && g > 5 ? clamp(dYb * 0.5, -0.22, 0.22) : 0;
      v.yawRate += (-inX * 0.45 + guia - v.yawRate) * Math.min(1, dt * 2.5);
      if (g > 8 && distBase > 1500) {                                     // longe demais: volta sozinho para a base
        const alvoYaw = Math.atan2(-v.x, -v.z), dY = Math.atan2(Math.sin(alvoYaw - v.yaw), Math.cos(alvoYaw - v.yaw));
        v.yawRate += clamp(dY, -0.6, 0.6) * dt * 2;
        if (v.avisoT <= 0) { this.toast('🧭 Muito longe da base: piloto automático virando a nave de volta.'); v.avisoT = 6; }
      }
      v.yaw += v.yawRate * dt;
      // altura: W sobe, S desce; solto = planeio suave descendo; na reentrada mergulha
      // solto, a nave segue uma rampa de aproximação até a base (fica ~70 m acima do chão ao chegar); W/S corrigem
      const gamaRampa = clamp(-Math.atan2(agl - 70, Math.max(120, distBase)), -0.45, 0.06);
      const gamaAlvo = g < 5 ? -0.32 : clamp(gamaRampa + inY * 0.45, -0.6, 0.4);
      v.gama += (gamaAlvo - v.gama) * Math.min(1, dt * 2.2);
      const velAlvo = clamp(38 + agl * 0.2, 38, 175) * (g < 5 ? 1.1 : 1);
      v.vel += (velAlvo - v.vel) * Math.min(1, dt * 0.7);
      const cg = Math.cos(v.gama);
      v.x += Math.sin(v.yaw) * cg * v.vel * dt; v.z += Math.cos(v.yaw) * cg * v.vel * dt; v.y += Math.sin(v.gama) * v.vel * dt;
      agl = v.y - this.alturaLocal(v.x, v.z);
      if (agl < 9) {                                                      // raspou no terreno: empurra para cima
        v.y = this.alturaLocal(v.x, v.z) + 9; v.gama = Math.max(v.gama, 0.3); v.vel *= 0.97;
        if (v.avisoT <= 0) { this.toast('⚠️ Cuidado com o terreno! Puxe para cima (W / joystick ↑).'); v.avisoT = 4; }
        agl = 9;
      }
      v.roll += (clamp(-v.yawRate * 0.75, -0.7, 0.7) - v.roll) * Math.min(1, dt * 4);
      if (g > 8 && distBase < 230 && agl < 150) {                         // chegou: modo pouso
        v.fase = 'pouso'; v.hx = Math.sin(v.yaw) * Math.min(v.vel, 22); v.hz = Math.cos(v.yaw) * Math.min(v.vel, 22);
        this.toast('🛬 MODO POUSO: guie a nave até o círculo verde (W/S frente/trás · A/D lados). Ela desce sozinha.');
      }
    } else {
      // pouso: velocidade horizontal pelos comandos (no sentido da nave) + ajuda leve para o círculo; descida automática
      const fwd = inY * 12, lado = -inX * 12, sy = Math.sin(v.yaw), cy = Math.cos(v.yaw);
      const semComando = Math.abs(inX) < 0.1 && Math.abs(inY) < 0.1;
      const d = Math.max(1e-3, distBase), ajuda = Math.min(20, d * 0.45) * (semComando ? 1 : 0.5);
      const alvoX = sy * fwd + cy * lado - (v.x / d) * ajuda, alvoZ = cy * fwd - sy * lado - (v.z / d) * ajuda;
      v.hx += (alvoX - v.hx) * Math.min(1, dt * 1.6); v.hz += (alvoZ - v.hz) * Math.min(1, dt * 1.6);
      v.x += v.hx * dt; v.z += v.hz * dt;
      let vy = agl > 30 ? -11 : (agl > 8 ? -4.5 : -1.6);
      if (d > 32 && agl < 12) vy = Math.max(0, (8 - agl) * 1.5);                    // fora do círculo: paira a ~8 m até chegar nele
      v.y = Math.max(this.alturaLocal(v.x, v.z), v.y + vy * dt);
      v.gama += (0 - v.gama) * Math.min(1, dt * 2); v.vel = Math.hypot(v.hx, v.hz, vy);
      v.roll += (clamp(inX * 0.25, -0.3, 0.3) - v.roll) * Math.min(1, dt * 3);
      agl = v.y - this.alturaLocal(v.x, v.z);
      if (agl <= 0.35) { this.voo = null; this._concluirPousoNoSolo(); return null; }
    }

    this.nave.position.set(v.x, v.y, v.z);
    this.nave.rotation.set(-v.gama, v.yaw, v.roll, 'YXZ');
    const sx = v.x, sy = v.y, sz = v.z, yaw = v.yaw;

    // escudo de plasma na reentrada
    const kPlasma = clamp(1.0 - Math.max(0, g - 3.5) / 3.0, 0, 1);
    this.escudoPlasma.visible = kPlasma > 0.02;
    this.matEscudoPlasma.uniforms.t.value = this.t;
    this.matEscudoPlasma.uniforms.k.value = kPlasma;

    // nuvens: visíveis à frente da nave (no sentido em que ela voa)
    this.grupoNuvensCeu.visible = g > 6;
    const fx = Math.sin(yaw), fz = Math.cos(yaw);
    for (const sp of this.nuvensDescida) {
      const dx = sp.position.x - sx, dy = sp.position.y - sy, dz = sp.position.z - sz;
      const frente = dx * fx + dz * fz, distNave = Math.hypot(dx, dy, dz);
      sp.visible = frente > 20 && distNave < 420 && distNave > 38;
      if (sp.visible) sp.material.opacity = 0.65 * suave((distNave - 38) / 45) * suave(1.0 - Math.max(0, distNave - 260) / 160);
    }

    // céu: da exosfera estrelada para o domo de Marte conforme desce
    const kExo = clamp((v.y - 380) / 260, 0, 1) * clamp(1 - Math.max(0, g - 2) / 6, 0, 1);
    this.ceuUniforms.uExosfera.value = kExo;
    this.matEstrelas.opacity = lerp(0.0, 0.95, kExo);

    // motores e poeira do pouso
    const puls = 1.0 + 0.22 * Math.sin(this.t * 52);
    const forcaMotor = v.fase === 'pouso' ? lerp(0.45, 1.5, clamp(agl / 40, 0, 1)) : 0.9 + 0.4 * clamp(v.gama + 0.3, 0, 1);
    for (const c of this.chamasNave) c.scale.set(1, 1, forcaMotor * puls);
    const kPo = v.fase === 'pouso' ? clamp(1 - agl / 22, 0, 1) : 0;
    for (const p of this.poeiraPouso) {
      p.sp.material.opacity = kPo * 0.52;
      if (kPo > 0.01) {
        const rr = 3.0 + ((this.t * 22 + p.r * 3) % 24);
        const px = sx + Math.cos(p.a + this.t * 0.7) * rr, pz = sz + Math.sin(p.a + this.t * 0.7) * rr;
        p.sp.position.set(px, this.alturaLocal(px, pz) + 1.4 + rr * 0.14, pz);
        p.sp.scale.setScalar(5.5 + rr * 0.45);
      }
    }
    // farol verde na base (o alvo do pouso)
    if (!this.balizaPouso) {
      const gB = new THREE.Group();
      const col = new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 420, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0x4ade80, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide, fog: false }));
      col.position.y = 210; gB.add(col);
      const anel = new THREE.Mesh(new THREE.RingGeometry(16, 19, 64), new THREE.MeshBasicMaterial({ color: 0x4ade80, transparent: true, opacity: 0.75, depthWrite: false, side: THREE.DoubleSide }));
      anel.rotation.x = -Math.PI / 2; anel.position.y = 0.25; gB.add(anel);
      gB.position.set(0, this.alturaLocal(0, 0), 0); this.raiz.add(gB); this.balizaPouso = gB;
    }
    this.balizaPouso.visible = true;

    // painel: camada, altura sobre o chão, velocidade, distância e seta para a base
    const dirBase = Math.atan2(-sx, -sz), dRel = Math.atan2(Math.sin(dirBase - yaw), Math.cos(dirBase - yaw));
    const seta = ['⬆️', '↖️', '⬅️', '↙️', '⬇️', '↘️', '➡️', '↗️'][((Math.round(dRel / (Math.PI / 4)) % 8) + 8) % 8];
    let camadaTxt = g < 5 ? '🌌 REENTRADA NA EXOSFERA · ESCUDO DE PLASMA' : (agl > 400 ? '🌌 ALTA ATMOSFERA' : (agl > 150 ? '☁️ CAMADA DE NUVENS DE GELO E POEIRA' : '🏔️ ENTRE AS MONTANHAS'));
    if (v.fase === 'pouso') camadaTxt = '🛬 MODO POUSO · GUIE ATÉ O CÍRCULO VERDE';
    camadaTxt += ` · 🎯 base ${Math.round(distBase)} m ${seta}`;
    if (this.elDescCamada) this.elDescCamada.textContent = camadaTxt;
    if (this.elDescAlt) this.elDescAlt.textContent = `${Math.max(0, Math.round(agl))} m`;
    if (this.elDescVel) this.elDescVel.textContent = `${Math.round(v.vel * 3.6).toLocaleString('pt-BR')} km/h`;
    if (this.elDescTemp) this.elDescTemp.textContent = `${Math.round(lerp(-58, 1400, kPlasma))} °C`;
    if (this.elDescBarra) this.elDescBarra.style.width = `${(clamp(1 - distBase / 2000, 0, 1) * 100).toFixed(1)}%`;

    // câmeras (sem tremor): 0 = atrás da nave, 1 = cockpit, 2 = asa
    const mundoNave = ORIGEM_MARTE_SOLO.clone().add(this.nave.position);
    this.ceu.position.copy(this.nave.position);
    if (this.camDescidaModo === 1) {
      return { p: mundoNave.clone().add(new THREE.Vector3(0, 2.35, 1.85).applyEuler(this.nave.rotation)), a: mundoNave.clone().add(new THREE.Vector3(0, 1.4, 48).applyEuler(this.nave.rotation)), fov: 64 };
    }
    if (this.camDescidaModo === 2) {
      return { p: mundoNave.clone().add(new THREE.Vector3(8.2, 2.8, -5.5).applyEuler(this.nave.rotation)), a: mundoNave.clone().add(new THREE.Vector3(-1.5, 1.0, 22).applyEuler(this.nave.rotation)), fov: 58 };
    }
    const dist = v.fase === 'pouso' ? 20 : 17, alt = v.fase === 'pouso' ? 9 : 5.5;
    const pAlvo = mundoNave.clone().add(new THREE.Vector3(-fx * dist, alt, -fz * dist));
    if (!this._camDesc || g < 0.1) this._camDesc = pAlvo.clone();
    this._camDesc.lerp(pAlvo, Math.min(1, dt * 4));
    return { p: this._camDesc.clone(), a: mundoNave.clone().add(new THREE.Vector3(fx * 18, v.fase === 'pouso' ? -2 : 1.2, fz * 18)), fov: 60 };
  }

  atualizarExploracao(dt, { jogador, movendo, espacoPressionado, luzSol, luzHemi }) {
    if (!this.ativa) return null;
    this.t += dt;

    // 1. Interpola suavemente a transformação planetária da Terraformação (0.0 -> 1.0)!
    if (Math.abs(this.progressoAlvo - this.progressoVisual) > 0.0005) {
      this.progressoVisual += (this.progressoAlvo - this.progressoVisual) * Math.min(1, dt * 0.9);
    }
    const kT = this.progressoVisual;
    // cada efeito vem da estação certa: céu azul/pressão = Usina (ar mais grosso; a Torre só segura o ar), água = Aquífero, verde = Biodomo
    const kCeuAzul = clamp((this.estacoes.usina ? 0.45 : 0) + (this.estacoes.torre ? 0.08 : 0) + (this.estacoes.usina ? kT * 0.47 : 0), 0, 1);
    const kAgua = this.estacoes.aquifero ? clamp(0.68 + kT * 0.32, 0, 1) : 0;
    const kBio = this.estacoes.biodomo ? clamp(0.68 + kT * 0.32, 0, 1) : (this.estacoes.aquifero ? 0.06 : 0);

    this.ceuUniforms.uTerra.value = kCeuAzul;
    this.uniformVerde.value = kBio;

    // Atualiza névoa atmosférica (poeira ocre densa -> atmosfera cristalina azulada!)
    this.fogMarte.color.setRGB(lerp(0.81, 0.62, kCeuAzul), lerp(0.63, 0.80, kCeuAzul), lerp(0.49, 0.95, kCeuAzul));
    this.fogMarte.density = lerp(0.0008, 0.00018, kCeuAzul);

    // Iluminação solar em Marte (alaranjada quente no início -> luz solar clara quando a poeira limpa!)
    if (luzSol) luzSol.color.setRGB(1.0, lerp(0.86, 0.97, kCeuAzul), lerp(0.72, 0.93, kCeuAzul));
    if (luzHemi) {
      luzHemi.color.setRGB(lerp(0.68, 0.48, kCeuAzul), lerp(0.46, 0.72, kCeuAzul), lerp(0.34, 0.96, kCeuAzul));
      luzHemi.groundColor.setRGB(lerp(0.45, 0.28, kBio), lerp(0.24, 0.36, kBio), lerp(0.15, 0.20, kBio));
    }

    // Água líquida subindo no Lago Korolev e no Rio Neretva!
    if (this.estacoes.aquifero || kAgua > 0.25) {
      this.aguaGrupo.visible = true;
      this.aguaUniforms.t.value = this.t;
      this.aguaUniforms.kAgua.value = kAgua;
      const yAlvoAgua = lerp(-10.5, 0.0, suave(kAgua));
      this.aguaGrupo.position.y += (yAlvoAgua - this.aguaGrupo.position.y) * Math.min(1, dt * 1.4);
    }

    // Árvores e biosfera crescendo ao redor do Biodomo e do Rio!
    if (this.estacoes.biodomo || kBio > 0.15) {
      this._atualizarEscalaBiosfera(kBio);
    }

    // Nuvens altas e Fobos/Deimos orbitando devagar
    for (const sp of this.nuvensCeu) {
      sp.position.x += sp.userData.vx * dt;
      if (sp.position.x > 1800) sp.position.x = -1800;
      sp.material.color.setRGB(lerp(0.91, 0.99, kCeuAzul), lerp(0.78, 0.99, kCeuAzul), lerp(0.68, 1.0, kCeuAzul));
      sp.material.opacity = lerp(0.32, 0.56, kCeuAzul);
    }
    if (this.fobos) {
      const af = this.t * 0.018;
      this.fobos.position.set(Math.cos(af) * 4800, 2650 + Math.sin(af * 2) * 180, -Math.sin(af) * 4800);
      this.fobos.rotation.y += dt * 0.08;
    }

    // Coluna térmica da Usina Geotérmica + Aurora da Torre da Magnetosfera + Dust Devils
    if (this.grupoPlumaUsina.visible) {
      for (const sp of this.plumasTermicas) {
        sp.userData.t = (sp.userData.t + dt * 0.22) % 1.0;
        const u = sp.userData.t;
        sp.position.set(sp.userData.lado + Math.sin(this.t * 1.8 + u * 8) * (2 + u * 14), u * 125, u * 18);
        sp.scale.setScalar(8 + u * 44);
        sp.material.opacity = Math.sin(u * Math.PI) * 0.55;
      }
    }
    if (this.auroraMesh.visible) {
      this.auroraMesh.material.uniforms.t.value = this.t;
      this.auroraMesh.material.uniforms.op.value = clamp(kCeuAzul * 0.85, 0.2, 0.85);
      this.feixeMag.material.opacity = 0.28 + 0.14 * Math.sin(this.t * 4.5);
    }
    for (const dd of this.dustDevils) {
      const kSeca = Math.max(0, 1.0 - kAgua * 1.2);
      dd.g.visible = kSeca > 0.05;
      if (dd.g.visible) {
        const nx = dd.baseX + Math.cos(this.t * 0.14 + dd.fase) * 42;
        const nz = dd.baseZ + Math.sin(this.t * 0.11 + dd.fase) * 42;
        dd.g.position.set(nx, this.alturaLocal(nx, nz), nz);
        dd.g.rotation.y += dt * 3.5;
        dd.g.scale.setScalar(kSeca);
      }
    }

    // 2. Coleta de amostras NASA + Bússola pro objetivo mais próximo!
    const jx = jogador.veiculo ? jogador.veiculo.x : jogador.x;
    const jz = jogador.veiculo ? jogador.veiculo.z : jogador.z;
    const lx = jx - ORIGEM_MARTE_SOLO.x;
    const lz = jz - ORIGEM_MARTE_SOLO.z;
    this.ceu.position.set(lx, 0, lz);

    for (const am of this.amostrasObjs) {
      if (am.coletada) continue;
      am.cris.rotation.y += dt * 2.2;
      am.cris.position.y = 1.25 + Math.sin(this.t * 3.2) * 0.22;
      if (Math.hypot(lx - am.x, lz - am.z) < 4.2) {
        am.coletada = true;
        am.g.visible = false;
        this.amostrasColetadas++;
        this.som.ativarEstacao();
        this.onPontos(300);
        this.toast(`🔬 ${am.nome} coletada! (${this.amostrasColetadas}/4)`);
        this._recalcularProgresso();
      }
    }

    // Inclinação realista 3D do Rover 6x6 nas dunas, rampas e encostas de Marte!
    if (this.roverInfo?.obj?.visible) {
      const rv = this.roverInfo;
      const inc = this.inclinacaoTerreno(rv.x, rv.z, rv.ry);
      rv.obj.rotation.order = 'YXZ';
      rv.obj.rotation.y = rv.ry;
      rv.obj.rotation.x = lerp(rv.obj.rotation.x, inc.pitch, Math.min(1, dt * 10));
      rv.obj.rotation.z = lerp(rv.obj.rotation.z, inc.roll, Math.min(1, dt * 10));
    }

    // 3. Jetpack Marciano do Astronauta (segurar Espaço no ar ou botão 🚀 JETPACK)!
    // v2 (o dono achou o voo ruim): segurar Espaço (ou o botão) liga o jetpack depois de 0,18 s, até do chão.
    // O empuxo leva a velocidade vertical a um alvo (sobe a ~5 m/s, ~3 m/s andando), com inércia; soltar = cai devagar (0,38 g).
    // Energia para ~9 s de voo; recarrega no chão depois de 0,7 s parado no solo. Teto de 60 m acima do chão.
    const segurando = !jogador.veiculo && (espacoPressionado || this.jetpackTouch);
    this._tSegJet = segurando ? (this._tSegJet || 0) + dt : 0;
    this._tNoChao = jogador.noChao ? (this._tNoChao || 0) + dt : 0;
    const altSolo = jogador.y - this.altura(jogador.x, jogador.z);
    const querJet = segurando && (!jogador.noChao || this._tSegJet > 0.18) && altSolo < 60;
    if (querJet && this.jetpackEnergia > 1.0 && this.estado === 'explorando') {
      this.jetpackUsando = true;
      if (jogador.noChao) { jogador.noChao = false; jogador.y += 0.05; }
      const vAlvo = (movendo ? 3.2 : 5.0) * (altSolo > 52 ? 0.2 : 1);
      jogador.vy += (clamp((vAlvo - jogador.vy) * 3.5, -8, 15) + G_MARTE) * dt;   // + g: o jogo tira a gravidade depois
      jogador.yPico = jogador.y;
      this.jetpackEnergia = Math.max(0, this.jetpackEnergia - 11 * dt);
      this.jatosJetpack.visible = true;
      this.jatosJetpack.position.set(jogador.x, jogador.y, jogador.z);
      this.jatosJetpack.rotation.y = jogador.ry;
      const scJ = 0.85 + 0.35 * Math.sin(this.t * 55);
      for (const ch of this.jatosJetpack.children) ch.scale.set(0.3, 1.0 * scJ, 1);
      this._somJetCool -= dt;
      if (this._somJetCool <= 0) { this.som.jetpack(); this._somJetCool = 0.13; }
    } else {
      this.jetpackUsando = false;
      this.jatosJetpack.visible = false;
      if (jogador.noChao && this._tNoChao > 0.7) this.jetpackEnergia = Math.min(100, this.jetpackEnergia + 30 * dt);
    }

    // Pegadas na areia vermelha quando anda a pé
    if (!jogador.veiculo && jogador.noChao && movendo) {
      if (!this.pegUlt || Math.hypot(lx - this.pegUlt[0], lz - this.pegUlt[1]) > 0.72) {
        this.pegUlt = [lx, lz];
        this.pegLado = -this.pegLado;
        const px = lx + Math.cos(jogador.ry) * 0.13 * this.pegLado;
        const pz = lz - Math.sin(jogador.ry) * 0.13 * this.pegLado;
        this._Q.setFromEuler(this._E.set(0, jogador.ry, 0));
        this._M4.compose(this._V.set(px, this.alturaLocal(px, pz) + 0.015, pz), this._Q, this._S.set(1, 1, 1));
        this.pegadas.setMatrixAt(this.pegI, this._M4);
        this.pegI = (this.pegI + 1) % 500;
        this.pegadas.count = Math.max(this.pegadas.count, this.pegI);
        this.pegadas.instanceMatrix.needsUpdate = true;
      }
    }

    // Bússola de objetivo mais próximo para guiar a exploração máxima
    // calibrando uma estação: precisa ficar perto até completar (sair cancela)
    if (this.ativando) {
      const cfg = LOCAIS[this.ativando.chave];
      if (Math.hypot(lx - cfg.x, lz - cfg.z) > cfg.rInt + 2) { this.toast(`❌ Calibração interrompida: volte para perto de ${cfg.nome}.`); this.ativando = null; }
      else if ((this.ativando.t += dt) >= TEMPO_CALIBRAR) { const ch = this.ativando.chave; this.ativando = null; this.ativarEstacao(ch); }
    }
    const prox = this.proximaEtapa(lx, lz);
    let txtAlvo = '🌍 Planeta 100% Terraformado · Exploração Livre!';
    if (this.ativando) txtAlvo = `⏳ Calibrando ${LOCAIS[this.ativando.chave].nome}: ${Math.round(100 * this.ativando.t / TEMPO_CALIBRAR)}%`;
    else if (prox) {
      const distM = Math.round(Math.hypot(prox.x - lx, prox.z - lz));
      const dirG = Math.atan2(prox.x - lx, prox.z - lz), seta = ['⬆️', '↗️', '➡️', '↘️', '⬇️', '↙️', '⬅️', '↖️'][((Math.round(((dirG - (jogador.ry || 0)) / (Math.PI / 4))) % 8) + 8) % 8];
      txtAlvo = `🧭 Próximo: ${prox.n} · ${distM} m ${seta}`;
    }
    // só o farol do próximo passo fica aceso (os outros apagados), para não confundir
    for (const b of this.balizasEstacoes || []) {
      const eProx = prox?.tipo === 'estacao' && prox.chave === b.chave;
      if (!this.estacoes[b.chave]) { b.coluna.material.opacity = eProx ? 0.34 : 0.05; b.anel.material.color.setHex(eProx ? 0xfacc15 : 0x64748b); }
    }
    this._atualizarHudTerraformacao(txtAlvo);

    // 4. Cutscene panorâmica de 5,5s ao atingir 100% de Terraformação!
    if (this.estado === 'cine_terraformado') {
      this.tCineTerra += dt;
      if (this.tCineTerra >= 5.5) {
        this.estado = 'explorando';
        return null;
      }
      const ang = this.tCineTerra * 0.48;
      const p = ORIGEM_MARTE_SOLO.clone().add(new THREE.Vector3(
        120 + Math.cos(ang) * 190,
        62,
        80 + Math.sin(ang) * 190
      ));
      const a = ORIGEM_MARTE_SOLO.clone().add(new THREE.Vector3(120, 4, 90));
      return { p, a, fov: 52 };
    }
    return null;
  }

  info() {
    return {
      ativa: this.ativa,
      carregado: this.carregado,
      estado: this.estado,
      tDescida: +this.tDescida.toFixed(2),
      progresso: Math.round(this.progressoAlvo * 100),
      progressoVisual: +this.progressoVisual.toFixed(3),
      amostras: this.amostrasColetadas,
      estacoes: { ...this.estacoes },
      jetpack: Math.round(this.jetpackEnergia),
      roverVisivel: !!this.roverInfo?.obj?.visible,
    };
  }
}
