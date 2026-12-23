// MISSÃO "Refém na Rotatória" do Hryz City.
// Um assaltante faz uma mulher de refém na rua que chega à rotatória, cercado pela polícia. Há dois caminhos:
//  1) CONVERSAR: o jogador pode chegar perto do bandido (sem limite de aproximação) e falar com ele, por voz ou por texto, e também com os
//     policiais do cerco (que dão dicas). Se convencer o bandido (negociacao.js), ele solta a refém e se entrega, sem um tiro.
//  2) SNIPER: achar a arma no mapa, subir no terraço da torre residencial e acertar o bandido (qualquer parte do corpo ou a arma dele).
// Atirar com outra arma por perto ou ligar a sirene perto assusta o bandido: ele atira na refém e a polícia atira nele e em quem estiver
// perto. Ameaçar ou xingar também o tira do sério. O tiro de sniper vira a câmera da bala (balacam.js).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Personagem } from '../videos/biblioteca3d/personagens/elenco/elenco.js';
import { ik2 } from './armas.js';
import { Negociacao, respostaBandido, tomBandido, respostaPolicial, instrucaoBandido, instrucaoPolicial, POLICIAIS_CERCO } from './negociacao.js';
import { CerebroPlastico, EMOCOES, TEMA_PARA_SENTIDO } from './cerebro.js';
const Q = new URLSearchParams(location.search);

const RAIO_VOZ = 10;                                          // alcance da conversa (igual ao dos NPCs de IA)
export const CENA = { x: 252, z: 212 };                         // onde o bandido está (rua que chega à rotatória pelo norte)
// torre residencial de 12 andares (264, 156): porta ao sul; terraço da cobertura a 37,8 m com mureta de 0,9 m (medido por raio)
export const TORRE = {
  porta: { x: 264, z: 161.9 },
  terraco: { y: 38.55, minX: 259.4, maxX: 271.8, minZ: 148.2, maxZ: 160.6, obst: [{ minX: 265.2, maxX: 269.2, minZ: 154.6, maxZ: 159.0 }] },
  chegada: { x: 262.4, z: 158.0, ry: 0.0 },
  alcapao: { x: 261.6, z: 153.6 },
};
export const PONTOS_ARMA = [
  { id: 'pistola', nome: 'Pistola', letra: 'P', cor: '#60a5fa', x: 214, z: 150 },
  { id: 'metralhadora', nome: 'Metralhadora', letra: 'M', cor: '#c084fc', x: 352, z: 150 },
  { id: 'sniper', nome: 'Sniper', letra: 'S', cor: '#4ade80', x: 414, z: 252 },
];
export const LOJA_PORTA = { x: 120, z: 162.0 };

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
// falas da cena (balões sobre a cabeça de quem fala)
const FALAS = {
  bandido: ['Ninguém chega perto ou ela morre!', 'Para trás! PARA TRÁS!', 'Eu quero um carro e ninguém me seguindo!', 'Tira esse helicóptero daqui!', 'Eu não tô brincando!'],
  refem: ['Socorro! Por favor!', 'Eu tenho filhos… por favor…', 'Me ajuda…', 'Não atira, por favor!'],
  policia: ['Calma! Ninguém precisa se machucar.', 'Solta ela e a gente conversa.', 'Atiradores em posição… aguardem.', 'Abaixa a arma! Agora!'],
};
const CIMA = V(0, 1, 0);
const suave = t => t * t * (3 - 2 * t);

function texBrilho(cor) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, cor); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
}
/** marcador de chão: anel girando + feixe de luz vertical */
function criarMarcador(cor, raio = 1.6, altura = 26) {
  const g = new THREE.Group();
  const anel = new THREE.Mesh(new THREE.RingGeometry(raio * 0.78, raio, 40), new THREE.MeshBasicMaterial({ color: cor, transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false }));
  anel.rotation.x = -Math.PI / 2; anel.position.y = 0.08; g.add(anel);
  const feixe = new THREE.Mesh(new THREE.CylinderGeometry(raio * 0.55, raio * 0.75, altura, 20, 1, true), new THREE.MeshBasicMaterial({ color: cor, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }));
  feixe.position.y = altura / 2; g.add(feixe);
  g.userData = { anel, feixe };
  return g;
}
/** segura uma pistola com as duas mãos mirando `alvo` (mesma pose da pistola do jogador) */
function segurarPistola(obj, pistola, alvo, tremor = 0, t = 0) {
  const osso = n => obj.getObjectByName(n);
  obj.updateWorldMatrix(true, true);
  const peito = osso('Peito'), OD = osso('BracoD').getWorldPosition(V()), OE = osso('BracoE').getWorldPosition(V());
  const P = peito.getWorldPosition(V());
  const frente = alvo.clone().sub(P).setY(0).normalize(), direita = V().crossVectors(frente, CIMA).normalize();
  const cabo = OD.clone().lerp(OE, 0.45).addScaledVector(frente, 0.48).addScaledVector(CIMA, -0.02);
  if (tremor) cabo.add(V(Math.sin(t * 23) * tremor, Math.sin(t * 17 + 1) * tremor, 0));
  const dir = alvo.clone().sub(cabo).normalize();
  pistola.quaternion.setFromRotationMatrix(new THREE.Matrix4().lookAt(V(), dir.clone().negate(), CIMA));
  pistola.position.copy(cabo); pistola.updateMatrixWorld(true);
  ik2(osso('BracoD'), osso('AntebracoD'), osso('MaoD'), cabo.clone().addScaledVector(CIMA, -0.02), direita.clone().multiplyScalar(0.6).addScaledVector(CIMA, -1));
  ik2(osso('BracoE'), osso('AntebracoE'), osso('MaoE'), pistola.localToWorld(V(-0.012, -0.045, 0)), direita.clone().multiplyScalar(-0.6).addScaledVector(CIMA, -1));
}

export class Missao {
  /**
   * opc: { scene, camera, armas, som, base (biblioteca3d), jogo: { jogador(), noTerraco(), noVeiculo(), sireneLigada(), toast(msg), irTerraco(), descerTerraco(),
   *        atingirJogador(), reviver(), hud(objetivo, detalhe) } }
   */
  constructor(opc) {
    Object.assign(this, opc);
    this.estado = 'inativa';            // inativa | ativa | percebeu | vitoria | falha | concluida
    this.t = 0; this.seq = 0; this.acoes = [];
    this.efeitos = [];
    this.el = {
      card: document.getElementById('missao-card'), titulo: document.getElementById('mc-titulo'), texto: document.getElementById('mc-texto'),
      botao: document.getElementById('mc-botao'), dano: document.getElementById('tela-dano'),
    };
    this.el.botao.addEventListener('click', () => this._botaoCard?.());
  }

  async carregar() {
    if (this._promCarga) return this._promCarga;
    this._promCarga = (async () => {
    const gl = new GLTFLoader(), B = this.base, E = `${B}/personagens/elenco`;
    const [band, refem, pol] = await Promise.all([Personagem.carregar(`${E}/maniaco.glb`), Personagem.carregar(`${E}/mae.glb`), Personagem.carregar(`${E}/npc/policial.glb`).catch(() => Personagem.carregar(`${E}/policial.glb`))]);   // os 5 policiais do cerco usam a versão leve (8 mil triângulos em vez de 79 mil); bandido e refém ficam completos (a bullet cam chega perto)
    this.bandido = band; this.refem = refem; this.policiais = [pol, pol.clonar(), pol.clonar(), pol.clonar(), pol.clonar()];
    for (const p of [band, refem, ...this.policiais]) { p.obj.rotation.order = 'YXZ'; p.obj.traverse(m => { if (m.isMesh) { m.castShadow = p === band || p === refem; m.frustumCulled = false; } }); this.scene.add(p.obj); p.piscarAuto(true); }   // (só a dupla faz sombra: menos passes de sombra com esqueleto)
    const pistolaBase = this.armas.modelos.pistola.raiz;
    const copiaPistola = () => { const c = pistolaBase.clone(true); c.visible = true; this.scene.add(c); return c; };
    this.armaBandido = copiaPistola();
    this.armasPol = this.policiais.map(copiaPistola);
    // viaturas, cones e faixa de isolamento
    try {
      const pc = (await gl.loadAsync(`${B}/veiculos/police.glb`)).scene, cone = (await gl.loadAsync(`${B}/veiculos/cone.glb`)).scene;
      // cerco: 8 viaturas fechando a rua dos dois lados (sul, perto da rotatória, e norte, atrás do bandido)
      const POS_VIAT = [[246.2, 227, -2.5], [258.2, 226, 2.45], [240.6, 233.6, -1.9], [263.6, 234.2, 2.0], [252.2, 231.5, 3.05], [247.0, 195.6, 0.7], [257.0, 195.2, -0.75], [252, 190.4, 0.05]];
      this.viaturas = POS_VIAT.map(([x, z, ry]) => { const o = pc.clone(true); o.scale.setScalar(1.7); o.position.set(x, 0, z); o.rotation.y = ry; this.scene.add(o); return o; });
      const amb = (await gl.loadAsync(`${B}/veiculos/ambulance.glb`)).scene; amb.scale.setScalar(1.7); amb.position.set(268.5, 0, 236.5); amb.rotation.y = 2.5; this.scene.add(amb); this.viaturas.push(amb);
      this.cones = [];
      for (const [x, z] of [[245.4, 204], [247, 203.5], [250, 203.2], [253, 203.2], [256, 203.5], [258.6, 204], [245.4, 219.8], [258.6, 219.6]]) { const o = cone.clone(true); o.scale.setScalar(1.7); o.position.set(x, 0, z); this.scene.add(o); this.cones.push(o); }
    } catch (e) { console.warn('viaturas da missão', e); }
    // faixa de isolamento (listras e "POLÍCIA · NÃO ULTRAPASSE")
    const cf = document.createElement('canvas'); cf.width = 512; cf.height = 32; const gf = cf.getContext('2d');
    gf.fillStyle = '#facc15'; gf.fillRect(0, 0, 512, 32); gf.fillStyle = '#111'; gf.font = '900 20px system-ui'; gf.textBaseline = 'middle';
    for (let i = 0; i < 2; i++) gf.fillText('POLÍCIA · NÃO ULTRAPASSE ·', 6 + i * 256, 17);
    const texF = new THREE.CanvasTexture(cf); texF.wrapS = THREE.RepeatWrapping; texF.colorSpace = THREE.SRGBColorSpace;
    this.faixas = [];
    for (const [x0, z0, x1, z1] of [[243.5, 203.9, 260.5, 203.9], [242.5, 219.7, 261.5, 219.7]]) {
      const L = Math.hypot(x1 - x0, z1 - z0), t = texF.clone(); t.needsUpdate = true; t.repeat.set(L / 9, 1);
      const f = new THREE.Mesh(new THREE.PlaneGeometry(L, 0.14), new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide }));
      f.position.set((x0 + x1) / 2, 0.95, (z0 + z1) / 2); f.rotation.y = -Math.atan2(z1 - z0, x1 - x0); this.scene.add(f); this.faixas.push(f);
    }
    // helicóptero da polícia circulando com holofote sobre a cena
    this.heli = this._criarHeli(); this.scene.add(this.heli);
    // giroflex das viaturas (sprites piscando)
    this.giros = [];
    for (const v of (this.viaturas || []).slice(0, 8)) for (const [dx, cor] of [[-0.35, '#ff2a2a'], [0.35, '#2a6bff']]) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texBrilho(cor), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
      s.scale.setScalar(1.6); s.position.copy(v.localToWorld(V(dx / 1.7, 1.25, 0))); this.scene.add(s); this.giros.push(s);
    }
    // pontos de arma: a arma girando sobre um anel colorido
    this.pegaveis = PONTOS_ARMA.map(p => {
      const g = criarMarcador(p.cor, 1.4, 18); g.position.set(p.x, 0.15, p.z);
      const m = this.armas.modelos[p.id].raiz.clone(true); m.visible = true; m.scale.setScalar(p.id === 'pistola' ? 3.2 : 1.8); m.position.y = 1.2; m.rotation.x = -Math.PI / 2;
      const giro = new THREE.Group(); giro.add(m); g.add(giro); g.userData.giro = giro;
      this.scene.add(g); return { ...p, g };
    });
    this.marcTorre = criarMarcador('#38bdf8', 1.5, 60); this.marcTorre.position.set(TORRE.porta.x, 0.15, TORRE.porta.z); this.scene.add(this.marcTorre);
    this.marcAlcapao = criarMarcador('#38bdf8', 0.6, 2.2); this.marcAlcapao.position.set(TORRE.alcapao.x, TORRE.terraco.y + 0.02, TORRE.alcapao.z); this.scene.add(this.marcAlcapao);
    this.marcLoja = criarMarcador('#facc15', 1.2, 14); this.marcLoja.position.set(LOJA_PORTA.x, 0.15, LOJA_PORTA.z); this.scene.add(this.marcLoja);
    this.texClarao = texBrilho('rgba(255,220,140,1)');
    this._montarCena();
    this._mostrar(false);
    this.pronta = true;          // só agora a cena inteira existe (bandido, viaturas, armas, marcadores)
    })();
    return this._promCarga;
  }

  _criarHeli() {
    const g = new THREE.Group(), azul = new THREE.MeshStandardMaterial({ color: 0x1e3a8a, roughness: 0.45, metalness: 0.3 }), preto = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.6 }),
      branco = new THREE.MeshStandardMaterial({ color: 0xf1f5f9, roughness: 0.5 }), vidro = new THREE.MeshStandardMaterial({ color: 0x93c5fd, roughness: 0.05, metalness: 0.4 });
    const corpo = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), azul); corpo.scale.set(1.25, 1.15, 2.4); g.add(corpo);
    const faixa = new THREE.Mesh(new THREE.SphereGeometry(1.01, 20, 14, 0, Math.PI * 2, Math.PI * 0.55, Math.PI * 0.12), branco); faixa.scale.copy(corpo.scale); g.add(faixa);
    const cab = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), vidro); cab.scale.set(1.05, 0.9, 1.3); cab.position.set(0, 0.15, 1.15); cab.rotation.x = 0.35; g.add(cab);
    const cauda = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.32, 5.2, 10), azul); cauda.rotation.x = Math.PI / 2; cauda.position.set(0, 0.35, -4.4); g.add(cauda);
    const der = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.2, 0.8), azul); der.position.set(0, 0.9, -6.8); g.add(der);
    for (const s of [1, -1]) { const sk = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 3.6), preto); sk.position.set(s * 0.95, -1.35, 0.1); g.add(sk); for (const z of [-0.8, 0.9]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.4, 0.06), preto); p.position.set(s * 0.85, -1.1, z); g.add(p); } }
    const rotor = new THREE.Group(); rotor.position.y = 1.35; g.add(rotor);
    for (let i = 0; i < 4; i++) { const pa = new THREE.Mesh(new THREE.BoxGeometry(10, 0.05, 0.32), preto); pa.rotation.y = i * Math.PI / 4 * 2 / 2 + i * Math.PI / 4; rotor.add(pa); }
    const disco = new THREE.Mesh(new THREE.CircleGeometry(5, 32), new THREE.MeshBasicMaterial({ color: 0x111111, transparent: true, opacity: 0.12, side: THREE.DoubleSide, depthWrite: false }));
    disco.rotation.x = -Math.PI / 2; rotor.add(disco);
    const rc = new THREE.Group(); rc.position.set(0.18, 0.9, -6.9); g.add(rc); const pc = new THREE.Mesh(new THREE.BoxGeometry(0.04, 1.4, 0.12), preto); rc.add(pc);
    // holofote: cone de luz aditivo apontado para baixo (orientado no laço)
    const cone = new THREE.Mesh(new THREE.ConeGeometry(4.5, 1, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff7d6, transparent: true, opacity: 0.09, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    cone.geometry.translate(0, -0.5, 0); this.holofote = cone; this.scene.add(cone);
    g.userData = { rotor, rc }; g.scale.setScalar(0.9);
    return g;
  }

  _mostrar(v) {
    this._atoresVisiveis = v;
    for (const o of [this.bandido.obj, this.refem.obj, ...this.policiais.map(p => p.obj), this.armaBandido, ...this.armasPol, ...(this.viaturas || []), ...(this.giros || []), ...(this.cones || []), ...(this.faixas || []), this.heli, this.holofote]) if (o) o.visible = v;
    for (const p of this.pegaveis) p.g.visible = v && !this.armas.possui.has(p.id);
    this.marcTorre.visible = this.marcAlcapao.visible = v;
  }

  /** posições e poses iniciais (também usado para tentar de novo) */
  _montarCena() {
    const b = this.bandido, r = this.refem;
    b.obj.position.set(CENA.x, 0, CENA.z); b.obj.rotation.set(0, 0, 0);
    r.obj.position.set(CENA.x - 0.08, 0, CENA.z + 0.42); r.obj.rotation.set(0, 0.05, 0);
    b.tocar('Parado'); r.tocar('Assustado');
    b.rosto({ expressao: 'raiva', forca: 0.9 }); r.rosto({ expressao: 'medo', forca: 1 });
    const posPol = [[248.8, 223.4], [252.6, 222.8], [256.4, 223.6], [247.6, 198.6], [256.8, 198.2]];
    this.policiais.forEach((p, i) => { p.obj.position.set(...[posPol[i][0], 0, posPol[i][1]]); p.obj.rotation.set(0, Math.atan2(CENA.x - posPol[i][0], CENA.z - posPol[i][1]), 0); p.tocar('Parado'); p.rosto({ expressao: 'neutro' }); p._caido = 0; p._anda = null; });
    b._caido = 0; r._caido = 0; b._maosAlto = 0; b._miraPolicia = false; b._arma = null; r._anda = null;
    for (const p of [b, r]) { p.obj.rotation.x = 0; p.obj.position.y = 0; p.piscarAuto(true); }
    for (const p of this.policiais) { p.obj.rotation.x = 0; p.obj.position.y = 0; }
    this.armaBandido.visible = true;
    this.nervoso = 0;
  }

  iniciar(comIntro = true) {
    if (!this.pronta) return this.carregar().then(() => this.iniciar(comIntro));
    if (this.estado !== 'inativa' && this.estado !== 'falha') return;
    this.t = 0; this.acoes = []; this.tFala = 2; this.iFala = 0; this.graca = 3;   // alguns segundos sem detecção ao (re)começar
    this._limparFalas?.();
    this._montarCena(); this._mostrar(true);
    this.neg = new Negociacao(); this._ultConversa = -99; this._giro = 0; this._convenceu = false; this._traiu = false;   // _traiu: ameaçou, xingou ou atirou perto (campanha)
    this._iniciarCerebro();
    this._registrarFalantes();
    if (comIntro) return this._intro();
    this.estado = 'ativa';
    this._cardInicio();
  }

  /** Encerra e oculta completamente a missão do refém (usada quando o jogador escolhe outro personagem na Sala). */
  desativar() {
    if (this.estado === 'intro' && this._pularIntro) {
      removeEventListener('keydown', this._pularIntro, true);
      document.body.classList.remove('em-cine');
      document.getElementById('mi-intro')?.classList.add('oculto');
    }
    if (this.estado === 'ativa') this._salvarCerebro();
    this.estado = 'inativa';
    this.acoes = [];
    this._removerFalantes();
    this._painelCerebro(false);
    this._limparFalas?.();
    this._fecharCard();
    this.el.dano?.classList.remove('visivel');
    if (this.pronta) this._mostrar(false);
    this.jogo?.hud?.('', '');
  }

  // abertura da missão: noticiário de urgência com cortes para o cerco, o bandido, a refém e o negociador
  _intro() {
    this.estado = 'intro'; this.tIntro = 0; this.iPlanoIntro = -1;
    document.body.classList.add('em-cine'); document.getElementById('mi-intro').classList.remove('oculto');
    this._pularIntro = e => { if (['Enter', 'Space', 'Escape', 'NumpadEnter'].includes(e.code)) { e.preventDefault(); e.stopImmediatePropagation(); this.pularIntro(); } };
    addEventListener('keydown', this._pularIntro, true);
    document.getElementById('mi-pular').onclick = () => this.pularIntro();
  }
  pularIntro() {
    if (this.estado !== 'intro') return;
    removeEventListener('keydown', this._pularIntro, true);
    document.body.classList.remove('em-cine'); document.getElementById('mi-intro').classList.add('oculto');
    this._limparFalas(); this.estado = 'ativa'; this._cardInicio();
  }
  _cardInicio() {
    this._card('MISSÃO: REFÉM NA ROTATÓRIA',
      `Um assaltante, <b>Jorge</b>, faz uma mulher de <b>refém</b> na rua que chega à <b>Rotatória</b>. A polícia cercou, mas não tem ângulo de tiro.<br><br>
       <b>Dois caminhos:</b><br>
       🗣️ <b>Convença-o.</b> Pode chegar perto à vontade. Fale com os policiais do cerco (eles dão dicas) e com o bandido, pelo microfone (tecla <b>K</b>) ou pelo chat 💬. Se ele confiar em você, solta a refém e se entrega, sem um tiro.<br>
       🎯 <b>Sniper.</b> Pegue a <b class="c-s">SNIPER (S)</b>, suba no <b class="c-t">terraço da torre (▲)</b> e acerte o bandido: no corpo ou na arma dele. Mais balas só na <b class="c-l">Loja de Munição ($)</b>.<br><br>
       ⚠️ Atirar com outra arma por perto, ligar a sirene ou ameaçar e xingar o bandido o deixa em pânico: ele atira na refém e a polícia abre fogo.`,
      'Entendi', () => this._fecharCard());
  }

  get ativa() { return this.estado === 'ativa'; }

  /** câmera das cenas da missão: a abertura de urgência e o desfecho ruim (vistos de perto, do lado da polícia) */
  camCena() {
    if (this.estado === 'intro') {
      const PL = [
        [0, 3.4, [224, 36, 182], [232, 29, 190], [252, 0, 213], [252, 0, 213], null],
        [3.4, 6.4, [250.6, 1.25, 230.2], [251.0, 1.3, 228.2], [252, 1.45, 212.6], [252, 1.5, 212.6], ['bandido', 'Ninguém chega perto ou ela morre!']],
        [6.4, 8.9, [252.7, 1.62, 215.6], [252.4, 1.6, 214.6], [251.95, 1.55, 212.7], [251.95, 1.55, 212.7], ['refem', 'Socorro! Por favor!']],
        [8.9, 11.6, [253.9, 1.85, 225.6], [253.5, 1.8, 224.6], [252, 1.5, 212.6], [252, 1.5, 212.6], ['policia', 'Calma! Ninguém precisa se machucar.']],
      ];
      const tt = this.tIntro, i = PL.findIndex(p => tt < p[1]);
      if (i < 0) { this.pularIntro(); return null; }
      const pl = PL[i], u = suave((tt - pl[0]) / (pl[1] - pl[0]));
      if (i !== this.iPlanoIntro) { this.iPlanoIntro = i; if (pl[6]) this._falar(pl[6][0], pl[6][1], pl[1] - pl[0] - 0.2); }
      return { p: V(...pl[2]).lerp(V(...pl[3]), u), a: V(...pl[4]).lerp(V(...pl[5]), u), fov: i === 0 ? 50 : 42 };
    }
    if (this.estado !== 'percebeu') return null;
    const u = Math.min(1, (this.t - this.tFalha) / 3.5);
    return { p: V(247.2 + u * 0.9, 1.95 - u * 0.25, 218.6 - u * 1.6), a: V(252, 1.0, 212.6) };
  }

  /** alvos esféricos para a câmera da bala: { tipo: 'bandido' | 'arma' | 'refem', parte, centro, raio } */
  alvosBala() {
    if (this.estado !== 'ativa') return [];
    const lista = [];
    const partes = (pers, tipo) => {
      const o = pers.obj; o.updateWorldMatrix(true, true); const n = k => o.getObjectByName(k), w = k => n(k).getWorldPosition(V());
      lista.push({ tipo, parte: 'cabeça', centro: w('Cabeca').add(V(0, 0.09, 0)), raio: 0.13 });
      lista.push({ tipo, parte: 'peito', centro: w('Peito'), raio: 0.2 });
      lista.push({ tipo, parte: 'barriga', centro: w('Coluna'), raio: 0.18 });
      lista.push({ tipo, parte: 'quadril', centro: w('Quadril'), raio: 0.17 });
      for (const l of ['D', 'E']) {
        lista.push({ tipo, parte: 'braço', centro: w('Braco' + l).lerp(w('Antebraco' + l), 0.5), raio: 0.07 });
        lista.push({ tipo, parte: 'braço', centro: w('Antebraco' + l).lerp(w('Mao' + l), 0.5), raio: 0.06 });
        lista.push({ tipo, parte: 'perna', centro: w('Coxa' + l).lerp(w('Canela' + l), 0.5), raio: 0.1 });
        lista.push({ tipo, parte: 'perna', centro: w('Canela' + l).lerp(w('Pe' + l), 0.5), raio: 0.075 });
      }
    };
    partes(this.bandido, 'bandido'); partes(this.refem, 'refem');
    lista.push({ tipo: 'arma', parte: 'arma', centro: this.armaBandido.localToWorld(V(0, 0.0, -0.06)), raio: 0.1 });
    return lista;
  }

  /** a bala chegou (chamado pela câmera da bala no instante do impacto) */
  aoImpacto(res) {
    if (this.estado !== 'ativa') return;
    if (res.tipo === 'bandido' || res.tipo === 'arma') this._vitoria(res);
    else if (res.tipo === 'refem') this._falhar('Você acertou a refém.', { refemAtingida: true });
    else {
      this.nervoso = 6; this.cerebro?.perceber('atirou_perto', 1); this._traiu = true;
      this.bandido.rosto({ expressao: 'medo', forca: 1 });
      this.jogo.toast(this.armas.reserva.sniper > 0 ? 'Errou! O bandido se assustou, mas não sabe de onde veio o tiro. Tente de novo.' : 'Errou! E a sniper está sem balas: compre na Loja de Munição ($).');
    }
  }

  /** tiros de pistola/metralhadora (gancho do Armas.aoAtirar) */
  aoTiroComum(ponto, id) {
    if (!this.ativa || id === 'sniper') return;
    const j = this.jogo.jogador();
    if (Math.hypot(j.x - CENA.x, j.z - CENA.z) < 140 || (ponto && Math.hypot(ponto.x - CENA.x, ponto.z - CENA.z) < 30)) { this.cerebro?.perceber('atirou_perto', 1); this._traiu = true; this._falhar('O bandido ouviu os tiros.'); }
  }

  /** interação com E: subir/descer da torre (a loja é tratada pela própria loja) */
  interacao() {
    const j = this.jogo.jogador();
    if (this.jogo.noTerraco()) {
      if (Math.hypot(j.x - TORRE.alcapao.x, j.z - TORRE.alcapao.z) < 1.4) return { texto: '[E] Descer do terraço', fazer: () => this.jogo.descerTerraco() };
    } else if (!this.jogo.noVeiculo() && Math.hypot(j.x - TORRE.porta.x, j.z - TORRE.porta.z) < 2.4) {
      return { texto: '[E] Subir ao terraço da torre', fazer: () => this.jogo.irTerraco() };
    }
    return null;
  }

  definirVisivelExterno(v) {
    this._visivelExterno = !!v;
    const visGeral = !!v && this.estado !== 'inativa';
    for (const o of [this.bandido?.obj, this.refem?.obj, ...(this.policiais || []).map(p => p.obj), this.armaBandido, ...(this.armasPol || []), ...(this.viaturas || []), ...(this.giros || []), ...(this.cones || []), ...(this.faixas || []), this.heli, this.holofote]) {
      if (o) o.visible = visGeral && (o !== this.bandido?.obj && o !== this.refem?.obj && o !== this.armaBandido && !this.policiais?.some(p => p.obj === o) && !this.armasPol?.includes(o) ? true : !!this._atoresVisiveis);
    }
    if (!v) {
      for (const o of [this.bandido?.obj, this.refem?.obj, ...(this.policiais || []).map(p => p.obj), this.armaBandido, ...(this.armasPol || [])]) if (o) o.visible = false;
    }
    for (const p of (this.pegaveis || [])) p.g.visible = visGeral && !this.armas.possui.has(p.id);
    if (this.marcTorre) this.marcTorre.visible = visGeral;
    if (this.marcAlcapao) this.marcAlcapao.visible = visGeral;
    if (this.marcLoja) this.marcLoja.visible = !!v;
  }

  // ------------------------------------------------------------------------------------------- laço
  atualizar(dt, t) {
    if (!this.pronta) return;
    if (this._visivelExterno === false) return;
    this.t += dt;
    for (const s of (this.giros || [])) { const k = (Math.sin(t * 9 + s.position.x) > 0) ? 1 : 0.15; s.material.opacity = k; }
    for (const p of (this.pegaveis || [])) {
      if (!p.g.visible) continue;
      p.g.userData.giro.rotation.y += dt * 1.6; p.g.userData.giro.position.y = Math.sin(t * 2.4) * 0.15;
      p.g.userData.anel.rotation.z += dt;
    }
    for (const m of [this.marcTorre, this.marcAlcapao, this.marcLoja]) if (m?.visible) m.userData.anel.rotation.z += dt * 0.8;
    this._efeitos(dt);
    if (this.estado === 'inativa') return;
    const j = this.jogo.jogador();
    if (this.estado === 'intro') this.tIntro += dt;
    if (this.camera.position.distanceTo(V(CENA.x, 30, CENA.z)) < 320) this._animarHeli(dt, t);
    // falas de tempos em tempos (bandido, refém e negociador) enquanto o jogador está por perto ou olhando pela luneta
    if (this.estado === 'ativa') {
      this.tFala -= dt;
      const perto = Math.hypot(j.x - CENA.x, j.z - CENA.z) < 170 || this.camera.fov < 25;
      const conversando = this.t - (this._ultConversa ?? -99) < 14;                  // enquanto você conversa, ele não fica gritando as falas de cena
      if (this.tFala <= 0 && perto && !conversando) {
        const ordem = ['bandido', 'refem', 'bandido', 'policia'], quem = ordem[this.iFala % 4], lista = FALAS[quem];
        this._falar(quem, lista[Math.floor(this.iFala / 4) % lista.length], 3.2); this.iFala++; this.tFala = 4.5 + Math.random() * 2.5;
      }
    }
    this._atualizarFalas(dt);
    // pegar armas: basta passar por cima (a pé ou de carro)
    for (const p of this.pegaveis) {
      if (!p.g.visible) continue;
      if (Math.hypot(j.x - p.x, j.z - p.z) < (this.jogo.noVeiculo() ? 3.2 : 1.9)) {
        this.armas.pegar(p.id); p.g.visible = false; this.armas._som('engatilhar');
        this.jogo.toast(p.id === 'sniper' ? 'Você pegou a SNIPER (tecla 3) · 1 bala. Agora suba no terraço da torre (▲).' : `Você pegou a ${p.nome.toUpperCase()} (tecla ${p.id === 'pistola' ? 1 : 2}). Mas com ela não dá para salvar a refém.`);
      }
    }
    // atores
    // longe da cena (e sem cena de câmera) os atores ficam parados: poupa CPU (7 esqueletos com IK)
    const dCam = this.camera.position.distanceTo(V(CENA.x, 1, CENA.z));
    const longe = dCam > 170 && this.estado !== 'intro' && this.estado !== 'percebeu' && this.estado !== 'vitoria';
    // de longe os personagens completos (≈27 chamadas e 85 mil triângulos cada) nem são desenhados; as viaturas e o helicóptero continuam
    const mostrarAtores = this.estado !== 'inativa' && (dCam < 90 || this.camera.fov < 25);
    if (mostrarAtores !== this._atoresVisiveis) { this._atoresVisiveis = mostrarAtores; for (const o of [this.bandido.obj, this.refem.obj, this.armaBandido, ...this.policiais.map(p => p.obj), ...this.armasPol]) o.visible = mostrarAtores; }
    if (!longe || (this._q = (this._q || 0) + 1) % 30 === 0) this._animarAtores(longe ? dt * 30 : dt, t);
    if (this.estado === 'ativa') {
      this.nervoso = Math.max(0, this.nervoso - dt); this.graca = Math.max(0, (this.graca || 0) - dt);
      if (this.nervoso <= 0 && this.bandido._estadoRosto !== 'raiva') { this.bandido.rosto({ expressao: 'raiva', forca: 0.9 }); this.bandido._estadoRosto = 'raiva'; }
      const d = Math.hypot(j.x - CENA.x, j.z - CENA.z);
      // (não há mais "limite de aproximação": dá para chegar perto e conversar. Só a sirene ligada por perto ainda o assusta.)
      if (this.graca <= 0 && this.jogo.sireneLigada() && d < 90) this._falhar('A sirene assustou o bandido.');
      this._sentirCerebro(dt, d);
    }
    // ações programadas (sequências de vitória/derrota)
    this.acoes = this.acoes.filter(a => { if (this.t >= a.t) { a.f(); return false; } return true; });
    this._hud(j);
  }

  _animarHeli(dt, t) {
    const h = this.heli; if (!h?.visible) return;
    const a = t * 0.11, R = 42;
    h.position.set(CENA.x + Math.cos(a) * R, 34 + Math.sin(t * 0.4) * 1.2, CENA.z + Math.sin(a) * R);
    h.rotation.set(0.08, -a, -0.12);                                                     // de lado, inclinado para dentro da curva
    h.userData.rotor.rotation.y += dt * 38; h.userData.rc.rotation.x += dt * 60;
    const alvo = V(CENA.x + Math.sin(t * 0.7) * 1.5, 0, CENA.z + Math.cos(t * 0.5) * 1.5), de = h.position.clone().add(V(0, -1.2, 0));
    const L = de.distanceTo(alvo);
    this.holofote.position.copy(de); this.holofote.scale.set(1, L, 1);
    this.holofote.quaternion.setFromUnitVectors(V(0, -1, 0), alvo.clone().sub(de).normalize());
    this.holofote.material.opacity = this.jogo.noite?.() ? 0.2 : 0.09;
  }

  /** balão de fala sobre a cabeça. `atorForcado`/`nome`: quando fala um policial específico do cerco (senão fala o negociador) */
  _falar(quem, texto, dur = 3, atorForcado = null, nome = null) {
    const el = document.getElementById('baloes-missao'); if (!el) return;
    const ator = atorForcado || (quem === 'bandido' ? this.bandido : quem === 'refem' ? this.refem : this.policiais[1]);
    if (ator._caido) return;
    const chave = atorForcado ? `p${this.policiais.indexOf(atorForcado)}` : quem;
    for (const f of this.falas || []) if (f.chave === chave) f.vida = 0;
    const d = document.createElement('div'); d.className = `balao b-${quem}`;
    const rotulo = nome || { bandido: 'Bandido', refem: 'Refém', policia: 'Negociador' }[quem];
    d.innerHTML = `<span class="b-nome"></span><span class="b-txt"></span>`;
    d.querySelector('.b-nome').textContent = rotulo;
    el.appendChild(d);
    (this.falas ||= []).push({ quem, chave, ator, el: d, txt: texto, t: 0, vida: dur });
  }
  _atualizarFalas(dt) {
    if (!this.falas?.length) return;
    const cam = this.camera;
    this.falas = this.falas.filter(f => {
      f.t += dt; f.vida -= dt;
      if (f.vida <= 0) { f.el.remove(); return false; }
      f.el.querySelector('.b-txt').textContent = f.txt.slice(0, Math.floor(f.t * 32));
      const cab = f.ator.obj.getObjectByName('Cabeca').getWorldPosition(V()).add(V(0, 0.42, 0)), pt = cab.clone().project(cam);
      const dist = cam.position.distanceTo(cab), on = pt.z < 1 && Math.abs(pt.x) < 1.05 && Math.abs(pt.y) < 1.05 && dist * cam.fov / 56 < 95;
      f.el.style.opacity = on ? 1 : 0;
      if (on) f.el.style.transform = `translate(${((pt.x * 0.5 + 0.5) * innerWidth).toFixed(0)}px, ${((-pt.y * 0.5 + 0.5) * innerHeight).toFixed(0)}px) translate(-50%, -100%)`;
      return true;
    });
  }
  _limparFalas() { for (const f of this.falas || []) f.el.remove(); this.falas = []; }

  _hud(j) {
    if (this.estado === 'ativa') {
      const temS = this.armas.possui.has('sniper'), balas = temS ? this.armas.estado.sniper.municao + this.armas.reserva.sniper : 0;
      let alvo, txt;
      const dCena = Math.hypot(j.x - CENA.x, j.z - CENA.z);
      if (!this.jogo.noTerraco() && dCena < 60) {
        const c = Math.round(this.neg?.confianca || 0), barra = '▰'.repeat(Math.round(c / 10)) + '▱'.repeat(10 - Math.round(c / 10));
        this.jogo.hud('MISSÃO · REFÉM NA ROTATÓRIA', dCena > RAIO_VOZ + 1 ? `Chegue a ${RAIO_VOZ} m do bandido para conversar (${Math.round(dCena)} m) · ou use a sniper` : `Fale com ele (K ou 💬) · confiança ${barra} ${c}%`);
        return;
      }
      if (!temS) { alvo = PONTOS_ARMA[2]; txt = 'Pegue a SNIPER (S no mapa) ou vá negociar com o bandido'; }
      else if (balas <= 0) { alvo = LOJA_PORTA; txt = 'Sem balas: vá à Loja de Munição ($)'; }
      else if (!this.jogo.noTerraco()) { alvo = TORRE.porta; txt = 'Suba no terraço da torre (▲)'; }
      else { alvo = CENA; txt = 'Botão direito (ou Z / Mirar): luneta · clique: atirar'; }
      const d = Math.round(Math.hypot(j.x - alvo.x, j.z - alvo.z));
      this.jogo.hud('MISSÃO · REFÉM NA ROTATÓRIA', `${txt}${this.jogo.noTerraco() && temS && balas > 0 ? '' : ` · ${d} m`}`);
    } else if (this.estado === 'vitoria' || this.estado === 'concluida') this.jogo.hud('MISSÃO CUMPRIDA', this._convenceu ? 'Você convenceu o bandido! Refém salva.' : 'Refém salva! Explore Hryz City.');
    else if (this.estado === 'percebeu' || this.estado === 'falha') this.jogo.hud('MISSÃO FRACASSADA', 'O bandido percebeu você.');
  }

  _animarAtores(dt, t) {
    const b = this.bandido, r = this.refem;
    for (const p of [b, r, ...this.policiais]) {
      if (p._caido > 0) { p._caido = Math.min(1, p._caido + dt * 1.6); const k = suave(p._caido); p.obj.rotation.x = p._lado * k * (Math.PI / 2 - 0.08); p.obj.position.y = 0.12 * k; continue; }
      if (p._anda) {                                                                           // anda/corre até um ponto
        const a = p._anda, dx = a.x - p.obj.position.x, dz = a.z - p.obj.position.z, dist = Math.hypot(dx, dz);
        if (dist < 0.3) { p._anda = null; p.tocar(a.fim || 'Parado'); }
        else { const vel = a.vel * dt; p.obj.position.x += dx / dist * Math.min(vel, dist); p.obj.position.z += dz / dist * Math.min(vel, dist); p.obj.rotation.y = Math.atan2(dx, dz); }
      }
      p.atualizar(dt);
    }
    // bandido: braço esquerdo prende a refém, a pistola encostada na cabeça dela (ou apontada para a polícia se percebeu)
    if (!b._caido && r.obj.visible) {
      b.obj.updateWorldMatrix(true, true); r.obj.updateWorldMatrix(true, true);
      const cabR = r.obj.getObjectByName('Cabeca').getWorldPosition(V()).add(V(0, 0.06, 0)), peitoR = r.obj.getObjectByName('Peito').getWorldPosition(V());
      const frente = V(Math.sin(b.obj.rotation.y), 0, Math.cos(b.obj.rotation.y)), direita = V().crossVectors(frente, CIMA).normalize();
      const n = k => b.obj.getObjectByName(k);
      if (b._maosAlto > 0) {                                                                    // rendido: mãos para o alto
        b._maosAlto = Math.min(1, b._maosAlto + dt * 2);
        for (const [l, s] of [['D', 1], ['E', -1]]) { const om = n('Braco' + l).getWorldPosition(V()); ik2(n('Braco' + l), n('Antebraco' + l), n('Mao' + l), om.clone().add(V(0, 0.55 * b._maosAlto + 0.05, 0)).addScaledVector(direita, s * 0.28).addScaledVector(frente, 0.05), direita.clone().multiplyScalar(s).addScaledVector(CIMA, -0.3)); }
      } else if (!b._arma) {
        const mira = b._miraPolicia ? this.policiais[1].obj.position.clone().add(V(0, 1.4, 0)) : cabR.clone().addScaledVector(direita, -0.3);
        const tremor = this.nervoso > 0 ? 0.012 : 0.004;
        let cabo;
        if (b._miraPolicia) { segurarPistola(b.obj, this.armaBandido, mira, tremor, t); }
        else {
          cabo = cabR.clone().addScaledVector(direita, 0.17).addScaledVector(frente, -0.02).add(V(Math.sin(t * 21) * tremor, Math.sin(t * 15) * tremor, 0));
          const dirC = cabR.clone().sub(cabo).normalize();
          this.armaBandido.quaternion.setFromRotationMatrix(new THREE.Matrix4().lookAt(V(), dirC.clone().negate(), CIMA));
          this.armaBandido.position.copy(cabo); this.armaBandido.updateMatrixWorld(true);
          ik2(n('BracoD'), n('AntebracoD'), n('MaoD'), cabo.clone().addScaledVector(CIMA, -0.02), direita.clone().multiplyScalar(0.7).addScaledVector(CIMA, -1));
          ik2(n('BracoE'), n('AntebracoE'), n('MaoE'), peitoR.clone().add(V(0, 0.16, 0)).addScaledVector(direita, 0.12).addScaledVector(frente, 0.08), direita.clone().multiplyScalar(-1).addScaledVector(CIMA, -0.4));
        }
      }
    }
    // policiais mirando no bandido
    const alvoPol = b.obj.getObjectByName('Cabeca').getWorldPosition(V());
    this.policiais.forEach((p, i) => { if (!p._caido && !p._anda) segurarPistola(p.obj, this.armasPol[i], alvoPol, 0.003, t + i); });
    // arma do bandido voando (tiro na arma) ou caindo
    if (b._arma) {
      const a = b._arma; a.v.y -= 9.8 * dt; this.armaBandido.position.addScaledVector(a.v, dt); this.armaBandido.rotation.x += a.w * dt; this.armaBandido.rotation.z += a.w * 0.6 * dt;
      if (this.armaBandido.position.y < 0.03) { this.armaBandido.position.y = 0.03; a.v.multiplyScalar(0.3); a.v.y = Math.abs(a.v.y) * 0.25; a.w *= 0.4; }
    }
  }

  _cair(p, paraTras = true) { if (p._caido) return; p._caido = 0.001; p._lado = paraTras ? -1 : 1; p._anda = null; p.rosto({ expressao: 'grito', forca: 0.6, piscar: 1 }); p.piscarAuto(false); }

  _tiroNPC(origem, alvo) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.texClarao, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    s.position.copy(origem); s.scale.setScalar(0.6); this.scene.add(s); this.efeitos.push({ o: s, vida: 0.06 });
    const dist = origem.distanceTo(alvo), r = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, dist), new THREE.MeshBasicMaterial({ color: 0xfff0b0, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false }));
    r.position.copy(origem).lerp(alvo, 0.5); r.lookAt(alvo); this.scene.add(r); this.efeitos.push({ o: r, vida: 0.07 });
    const sAtual = this.armas.atual; this.armas.atual = 'pistola'; this.armas._som('tiro', 0.45); this.armas.atual = sAtual;
  }
  _efeitos(dt) { this.efeitos = this.efeitos.filter(e => { e.vida -= dt; if (e.vida <= 0) { this.scene.remove(e.o); e.o.material.dispose(); e.o.geometry?.dispose(); return false; } return true; }); }
  _depois(seg, f) { this.acoes.push({ t: this.t + seg, f }); }
  _boca(arma) { return arma.localToWorld(V(0, 0.032, -0.16)); }

  // ------------------------------------------------------------------------------------------- desfechos
  _falhar(motivo, { refemAtingida = false } = {}) {
    if (this.estado !== 'ativa') return;
    this.estado = 'percebeu'; this.tFalha = this.t; document.body.classList.add('em-cine'); this._salvarCerebro();
    this._removerFalantes();
    this.jogo.toast('⚠️ ' + motivo);
    const b = this.bandido, r = this.refem, j0 = this.jogo.jogador();
    const perto = !this.jogo.noTerraco() && Math.hypot(j0.x - CENA.x, j0.z - CENA.z) < 50;
    b.rosto({ expressao: 'grito', forca: 1 }); this._falar('bandido', 'EU AVISEI!!', 1.6);
    if (refemAtingida) { this._cair(r, false); }
    else this._depois(0.9, () => { this._tiroNPC(this._boca(this.armaBandido), r.obj.getObjectByName('Cabeca').getWorldPosition(V())); this._cair(r, false); });
    this._depois(1.3, () => { b._miraPolicia = true; });
    [1.55, 1.75, 2.0].forEach((s, i) => this._depois(s, () => { this._tiroNPC(this._boca(this.armasPol[i]), b.obj.getObjectByName('Peito').getWorldPosition(V())); if (i === 1) this._cair(b, true); }));
    if (perto) [2.5, 2.7].forEach((s, i) => this._depois(s, () => {
      const j = this.jogo.jogador(); this._tiroNPC(this._boca(this.armasPol[i * 2]), V(j.x, 1.2, j.z));
      if (i === 1) { this.el.dano.classList.add('visivel'); this.jogo.atingirJogador(); }
    }));
    this._depois(perto ? 4.2 : 3.6, () => {
      this.estado = 'falha'; document.body.classList.remove('em-cine');
      this._card('MISSÃO FRACASSADA', `${motivo}<br><br>${refemAtingida ? 'Mire com calma: a cabeça do bandido fica logo atrás da dela.' : 'O bandido atirou na refém e a polícia abriu fogo.'}${perto ? '<br><b>Você estava perto demais e também foi atingido.</b>' : ''}<br><br>Dica: converse com calma (fale do nome dele, da filha, garanta que ninguém atira e ofereça uma saída), ou use a <b class="c-s">sniper</b> de cima do <b class="c-t">terraço da torre</b>.`,
        'Tentar de novo', () => { this._fecharCard(); this.el.dano.classList.remove('visivel'); this.jogo.reviver(); this.iniciar(false); this._fecharCard(); });   // recomeça sempre longe da cena
    });
  }

  _vitoria(res) {
    this.estado = 'vitoria'; this._removerFalantes();
    const b = this.bandido, r = this.refem;
    if (res.tipo === 'arma') {
      const dir = res.dir.clone().setY(0).normalize();
      b._arma = { v: dir.multiplyScalar(6).add(V(0, 3.5, 0)), w: 18 }; b._maosAlto = 0.001;
      b.rosto({ expressao: 'surpresa', forca: 1 });
    } else {
      this._cair(b, true);
      b._arma = { v: V(0.6, 1.2, -0.8), w: 6 };
    }
    // a refém corre para trás das viaturas; os policiais avançam
    if (res.tipo === 'arma') this._depois(0.5, () => this._falar('bandido', 'Tá bom, tá bom! Eu me rendo!', 2.6));
    this._depois(1.1, () => this._falar('policia', res.tipo === 'arma' ? 'Mãos na cabeça! Refém segura!' : 'Suspeito no chão! Refém segura!', 2.6));
    this._depois(2.4, () => this._falar('refem', 'Obrigada… obrigada!', 2.4));
    this._depois(0.7, () => { r.rosto({ expressao: 'surpresa', forca: 1 }); r._anda = { x: 252, z: 233, vel: 3.0, fim: 'Assustado' }; r.tocar('Correr'); r.obj.rotation.x = 0; });
    this.policiais.forEach((p, i) => this._depois(1.0 + i * 0.25, () => {
      if (i === 1) return;
      p._anda = { x: CENA.x + (i - 1) * 1.6, z: CENA.z + 2.2, vel: 2.2, fim: 'Parado' }; p.tocar('Correr');
    }));
    const parte = res.tipo === 'arma' ? 'na ARMA do bandido: ele largou a pistola e se rendeu' : `no ${res.parte === 'cabeça' ? 'na cabeça' : res.parte} do bandido`.replace('no na', 'na');
    this._depois(4.2, () => {
      this.estado = 'concluida';
      this._card('MISSÃO CUMPRIDA!', `Tiro de <b>${res.dist.toFixed(0)} m</b>, acertou ${parte}.<br><br>A refém está salva e a polícia assumiu a ocorrência. 👏<br><br>Agora a cidade é sua: dirija, explore a Selva ou volte à loja.`,
        'Continuar', () => { this._fecharCard(); this.jogo.aoConcluir?.({ criterios: [true, false, false] }); });
    });
  }


  // ------------------------------------------------------------------------------------------- conversa e rendição
  /** põe o bandido e os policiais do cerco no sistema de conversa dos NPCs de IA (chat, microfone K, voz do Gemini) */
  _registrarFalantes() {
    const ia = this.npcsIA;
    if (!ia?.registrarNpcExterno || this._falantes || !this.pronta) return;
    this._falantes = [];
    const b = this.bandido;
    ia.registrarNpcExterno({ id: 'cerco_bandido', nome: 'Bandido Jorge', cargo: 'Assaltante', voz: 'Fenrir', vozTts: Q.get('vozbandido') || 'Algenib', ttsAvancado: true, cor: '#ef4444', pitch: 0.8, instrucao: () => instrucaoBandido() }, b, {
      posicao: () => ({ x: b.obj.position.x, z: b.obj.position.z }),
      ativo: () => this.estado === 'ativa' || ((this.estado === 'vitoria' || this.estado === 'concluida') && this._convenceu),   // na rendição ele ainda fala (antes o áudio zerava ao mudar o estado)
      aoFalaJogador: (txt, npc, viaVoz) => this._aoFalaParaBandido(txt, viaVoz),
      aoFalaNpc: txt => this._aoFalaDoBandido(txt),
      aoBoca: v => b.rosto({ boca: v }),
      respostaPadrao: () => 'Eu não tô entendendo… fala direito comigo.',
    });
    this._falantes.push('cerco_bandido');
    for (const d of POLICIAIS_CERCO) {
      const p = this.policiais[d.indice]; if (!p) continue;
      ia.registrarNpcExterno({ ...d, instrucao: () => instrucaoPolicial(d) }, p, {
        posicao: () => ({ x: p.obj.position.x, z: p.obj.position.z }),
        ativo: () => this.estado === 'ativa',
        aoFalaJogador: () => { this._ultConversa = this.t; return null; },
        aoFalaNpc: txt => this._falar('policia', txt, Math.min(7, 2.4 + txt.length * 0.05), p, d.nome),
        aoBoca: v => p.rosto({ boca: v }),
        respostaPadrao: txt => respostaPolicial(txt, this.neg, this._giro++),
      });
      this._falantes.push(d.id);
    }
  }
  _removerFalantes() {
    if (!this._falantes) return;
    for (const id of this._falantes) this.npcsIA?.removerNpcExterno?.(id);
    this._falantes = null;
  }
  // ------------------------------------------------------------------------------------------- cérebro plástico do bandido
  _iniciarCerebro() {
    let arm = null; try { arm = globalThis.localStorage; } catch { arm = null; }
    const q = new URLSearchParams(globalThis.location?.search || '');
    this.cerebro = new CerebroPlastico(arm);
    if (q.has('cerebrozero')) this.cerebro.apagar(); else this.cerebro.carregar();
    this._cerebroSalvo = false; this._cbAcum = 0; this._cbDist = null;
    this._painelCerebro(q.has('cerebro'));
  }
  _salvarCerebro(desfecho = null) {
    if (!this.cerebro || this._cerebroSalvo) return;
    this._cerebroSalvo = true; this.cerebro.salvar(desfecho); this._painelCerebro(this._cbPainelLigado);
  }
  /** sentidos contínuos, no máximo 4 vezes por segundo */
  _sentirCerebro(dt, d) {
    const cb = this.cerebro; if (!cb) return;
    this._cbAcum += dt; if (this._cbAcum < 0.25) return;
    const passo = this._cbAcum; this._cbAcum = 0;
    if (this._cbDist != null && d < 12 && (this._cbDist - d) / passo > 4.5 && !this.jogo.noVeiculo()) cb.perceber('chegou_perto_rapido', 0.6);
    this._cbDist = d;
    if (d < 15 && this.armas?.atual) cb.perceber('arma_na_mao', passo);
    if (d < RAIO_VOZ + 2 && this.t - this._ultConversa > 20) cb.perceber('silencio_longo', passo);
    cb.atualizar(passo);
    if (this._cbPainelLigado) this._painelCerebro(true);
  }
  /** painel de teste (só com ?cerebro no endereço) */
  _painelCerebro(ligar) {
    this._cbPainelLigado = !!ligar;
    let el = globalThis.document?.getElementById('painel-cerebro');
    if (!ligar) { el?.remove(); return; }
    if (!el) { el = document.createElement('div'); el.id = 'painel-cerebro'; el.style.cssText = 'position:fixed;right:10px;top:84px;z-index:60;background:rgba(8,12,24,.82);color:#e2e8f0;font:12px/1.35 system-ui,sans-serif;padding:8px 10px;border-radius:10px;min-width:180px;pointer-events:none'; document.body.appendChild(el); }
    const cb = this.cerebro; if (!cb) return;
    const cor = { confianca: '#22c55e', medo: '#a78bfa', raiva: '#ef4444', curiosidade: '#38bdf8', cansaco: '#94a3b8' };
    const nome = { confianca: 'Confiança', medo: 'Medo', raiva: 'Raiva', curiosidade: 'Curiosidade', cansaco: 'Cansaço' };
    el.innerHTML = '<b>🧠 Cérebro do Jorge</b>' + EMOCOES.map(e => `<div style="display:flex;align-items:center;gap:6px;margin-top:3px"><span style="width:76px">${nome[e]}</span><span style="flex:1;height:7px;background:#1e293b;border-radius:4px;overflow:hidden"><span style="display:block;height:100%;width:${Math.round(cb.emo[e] * 100)}%;background:${cor[e]}"></span></span><span style="width:26px;text-align:right">${Math.round(cb.emo[e] * 100)}</span></div>`).join('')
      + `<div style="display:flex;align-items:center;gap:6px;margin-top:3px"><span style="width:76px">Mágoa</span><span style="flex:1;height:7px;background:#1e293b;border-radius:4px;overflow:hidden"><span style="display:block;height:100%;width:${Math.round(cb.magoa * 100)}%;background:#f97316"></span></span><span style="width:26px;text-align:right">${Math.round(cb.magoa * 100)}</span></div>`
      + `<div style="margin-top:4px">Intenção: <b>${cb.intencao()}</b> · fala vale ×${cb.fatorConvencimento().toFixed(2)}</div>`
      + `<div style="opacity:.8">Lembra: ${cb.memorias.map(m => m.id).join(', ') || '—'}${cb.missoes ? ` · ${cb.missoes}ª vez` : ''}</div>`;
  }

  /** linha de contexto que acompanha as mensagens escritas para o modelo (o jogo sabe o quanto o bandido confia) */
  _estadoParaModelo() { return `[Confiança do bandido ${Math.round(this.neg?.confianca || 0)}%]${this.cerebro ? ' ' + this.cerebro.resumoParaModelo() : ''}`; }

  /** o jogador falou com o bandido (digitando ou por voz): mede o quanto convenceu */
  _aoFalaParaBandido(txt, viaVoz = false) {
    if (this.estado !== 'ativa' || !this.neg) return null;
    this._ultConversa = this.t;
    const cb = this.cerebro;
    const r = this.neg.aplicar(txt, this.t, cb ? { fator: cb.fatorConvencimento(), limitePanico: cb.limitePanico(), multQueda: cb.multQueda(), rodadasExtras: cb.rodadasExtras() } : {});
    if (r.palavras < 2) return null;
    if (cb) {
      if (r.ameaca) cb.perceber('ameacou', 1); else if (r.insulto) cb.perceber('xingou', 1);
      if (r.ameaca || r.insulto) this._traiu = true;
      for (const s of new Set(r.temas.map(t => TEMA_PARA_SENTIDO[t]).filter(Boolean))) cb.perceber(s, 1);
    }
    const b = this.bandido;
    if (r.ameaca || r.insulto) {
      this.nervoso = 5; b.rosto({ expressao: 'grito', forca: 0.8 }); b._estadoRosto = 'grito';
      this.jogo.toast('😠 Ele não gosta de ameaça nem de xingamento: a confiança despencou!');
    } else if (r.depois > r.antes + 0.5) {
      this.jogo.toast(`🤝 Confiança ${Math.round(r.antes)}% → ${Math.round(r.depois)}%`);
    }
    this._ajustarRostoBandido();
    const resposta = respostaBandido(this.neg, r, this._giro++), tom = tomBandido(this.neg, r);
    if (r.evento === 'panico') { this._salvarCerebro('panico'); this._depois(1.2, () => this._falhar('Você o provocou demais e ele perdeu a cabeça.')); return { resposta, tom, direto: true }; }   // direto: sem esperar o modelo escrever
    if (r.evento === 'rendeu') {
      const cue = '[Você foi convencido pelo jogador: solte a refém e se renda agora. Diga isso em uma ou duas frases.]';
      this._rendicao();
      if (viaVoz) this.npcsIA?.dizerComoNpc?.('cerco_bandido', cue, resposta, tom);
      return { resposta, tom, prefixo: cue };
    }
    // prefixo (voz do Gemini Live) leva só a confiança; o estado emocional só vai para o modelo de texto do TTS, senão o Live pode ler em voz alta
    return { resposta, tom, prefixo: this._estadoParaModelo(), prefixoTts: `${this._estadoParaModelo()} [Estado emocional: ${tom}]` };
  }
  /** o bandido falou (voz do Gemini ou frase pronta): balão sobre a cabeça e, se o modelo disse que se rende, vale (com um mínimo de confiança) */
  _aoFalaDoBandido(txt) {
    if (!txt) return;
    if (this.estado === 'ativa') this._falar('bandido', txt, Math.min(8, 2.6 + txt.length * 0.05));
    const t = ' ' + txt.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z ]+/g, ' ') + ' ';
    if (this.estado === 'ativa' && this.neg && this.neg.confianca >= 45
      && / (me rendo|me entrego|vou soltar ela|vou soltar a refem|solto ela|solto a refem|estou largando a arma|largo a arma) /.test(t)
      && !/ nao (me rendo|me entrego|vou soltar|solto|largo) /.test(t)) {
      this.neg.confianca = 100; this.neg.estado = 'rendeu'; this._rendicao();
    }
  }
  _ajustarRostoBandido() {
    const b = this.bandido, n = this.neg.nivel, e = this.cerebro?.emo;
    const ex = e && e.medo > 0.8 ? 'medo' : e && e.raiva > 0.75 && n < 3 ? 'raiva' : n === 0 ? 'raiva' : n === 1 ? 'neutro' : 'medo';
    if (b._estadoRosto !== ex && this.nervoso <= 0) { b.rosto({ expressao: ex, forca: n === 3 ? 0.5 : 0.8 }); b._estadoRosto = ex; }
  }

  /** ele foi convencido: baixa a arma, solta a refém e se entrega */
  _rendicao() {
    if (this.estado !== 'ativa') return;
    this.estado = 'vitoria'; this._convenceu = true; this._salvarCerebro('rendeu');      // o bandido continua na conversa: a fala de rendição dele sai depois (voz do Gemini ou TTS)
    const b = this.bandido, r = this.refem;
    this.jogo.toast('🤝 Você o convenceu! Ele está se rendendo.');
    b._miraPolicia = false; b._estadoRosto = 'medo'; b.rosto({ expressao: 'medo', forca: 0.7 }); b.piscarAuto(true);
    b._arma = { v: V(0.5, 0.8, 0.8), w: 5 }; b._maosAlto = 0.001;                              // a pistola cai da mão e ele levanta as mãos
    this._depois(0.5, () => { r.rosto({ expressao: 'surpresa', forca: 1 }); r._anda = { x: 252, z: 233, vel: 2.6, fim: 'Assustado' }; r.tocar('Correr'); r.obj.rotation.x = 0; });
    this.policiais.forEach((p, i) => this._depois(1.8 + i * 0.25, () => {
      if (i === 1) return;
      p._anda = { x: CENA.x + (i - 1) * 1.6, z: CENA.z + 2.4, vel: 2.2, fim: 'Parado' }; p.tocar('Correr');
    }));
    this._depois(1.6, () => this._falar('policia', 'Mãos na cabeça, Jorge. Você fez a escolha certa.', 3));
    this._depois(3.6, () => this._falar('refem', 'Obrigada… obrigada!', 2.4));
    this._depois(12, () => { if (this._convenceu) this._removerFalantes(); });          // dá tempo de ele terminar de falar
    this._depois(6.4, () => {
      this.estado = 'concluida';
      this._card('MISSÃO CUMPRIDA, SEM UM TIRO!', `Você convenceu <b>Jorge</b> a soltar a refém e se entregar, só na conversa (${this.neg.rodadas} falas).<br><br>A refém está salva e ele vai responder pelo que fez, com um advogado, como você prometeu. 🤝<br><br>Agora a cidade é sua: dirija, explore a Selva ou volte à loja.`,
        'Continuar', () => { this._fecharCard(); this.jogo.aoConcluir?.({ criterios: [true, true, !this._traiu] }); });
    });
  }

  _card(titulo, html, botao, aoClicar) {
    this.el.titulo.textContent = titulo; this.el.texto.innerHTML = html; this.el.botao.textContent = botao; this._botaoCard = aoClicar;
    this.el.card.classList.remove('oculto');
  }
  _fecharCard() { this.el.card.classList.add('oculto'); }
  get cardAberto() { return !this.el.card.classList.contains('oculto'); }

  /** desenha os marcadores no minimapa (toMM: mundo → canvas) */
  desenharMinimapa(ctx, toMM, W, H) {
    if (this.estado === 'inativa') return;
    const borda = (x, y) => [Math.max(9, Math.min(W - 9, x)), Math.max(9, Math.min(H - 9, y))];
    const icone = (wx, wz, cor, letra, r = 7) => {
      const [x, y] = borda(...toMM(wx, wz));
      ctx.fillStyle = cor; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(0,0,0,.6)'; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.fillStyle = '#0b1220'; ctx.font = `900 ${r + 3}px system-ui, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(letra, x, y + 0.5);
    };
    if (this.estado === 'ativa' || this.estado === 'percebeu') {
      const [cx, cy] = toMM(CENA.x, CENA.z), [x1, y1] = toMM(CENA.x + 1, CENA.z), esc = Math.hypot(x1 - cx, y1 - cy);
      ctx.fillStyle = 'rgba(56,189,248,0.14)'; ctx.strokeStyle = 'rgba(56,189,248,0.7)'; ctx.setLineDash([3, 3]); ctx.lineWidth = 1.2;       // alcance da conversa
      ctx.beginPath(); ctx.arc(cx, cy, Math.max(2, RAIO_VOZ * esc), 0, Math.PI * 2); ctx.fill(); ctx.stroke(); ctx.setLineDash([]);
    }
    for (const p of this.pegaveis) if (p.g.visible) icone(p.x, p.z, p.cor, p.letra);
    icone(LOJA_PORTA.x, LOJA_PORTA.z, '#facc15', '$');
    icone(TORRE.porta.x, TORRE.porta.z, '#38bdf8', '▲', 7);
    if (this.estado === 'ativa' || this.estado === 'percebeu') icone(CENA.x, CENA.z, '#ef4444', '✖', 7 + Math.sin(performance.now() / 180) * 1.2);
  }
}
