// Laboratório do "Bateria de sal grosso": bancada no estúdio azul, 4 copos com água salgada, cobre e prego galvanizado,
// fios com garras jacaré, multímetro amarelo, LED vermelho, fonte de bancada, capela de exaustão com placa de aviso,
// detector de gás, bolhas, gás amarelo-esverdeado e as partículas do "dentro do copo" (íons e elétrons, ilustração).
import * as THREE from 'three';
import { canvasTex, texFumaca } from '../../core/motor.js';
import { materialSal } from './salina.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const MESA = 0.92;                                     // altura do tampo
export const COPO = { R: 0.034, H: 0.088, agua: 0.066 };

export const MAT = {
  vidro: new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.03, transparent: true, opacity: 0.2, clearcoat: 1, clearcoatRoughness: 0.03, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 1.6 }),
  agua: new THREE.MeshPhysicalMaterial({ color: 0x7cc4e6, roughness: 0.05, transparent: true, opacity: 0.42, clearcoat: 1, depthWrite: false, envMapIntensity: 1.2 }),
  cobre: new THREE.MeshStandardMaterial({ color: 0xd07a3e, roughness: 0.28, metalness: 1.0 }),
  zinco: new THREE.MeshStandardMaterial({ color: 0xb4b9bd, roughness: 0.42, metalness: 1.0 }),
  carbono: new THREE.MeshStandardMaterial({ color: 0x2b2b2e, roughness: 0.55, metalness: 0.2 }),
  vermelho: new THREE.MeshStandardMaterial({ color: 0xd8262a, roughness: 0.4 }),
  preto: new THREE.MeshStandardMaterial({ color: 0x17191c, roughness: 0.45 }),
  aco: new THREE.MeshStandardMaterial({ color: 0xc8cdd2, roughness: 0.3, metalness: 1.0 }),
  amarelo: new THREE.MeshStandardMaterial({ color: 0xf2c21b, roughness: 0.5 }),
  cinzaEsc: new THREE.MeshStandardMaterial({ color: 0x30363e, roughness: 0.5 }),
  azulEsc: new THREE.MeshStandardMaterial({ color: 0x1d4f91, roughness: 0.45 }),
  bancada: new THREE.MeshPhysicalMaterial({ color: 0xf7f9fc, roughness: 0.3, clearcoat: 0.5 }),
  tampo: new THREE.MeshStandardMaterial({ color: 0x2f4157, roughness: 0.4 }),
  madeira: new THREE.MeshStandardMaterial({ color: 0x9a6a3e, roughness: 0.7 }),
};

// ------------------------------------------------------------------------------------------------ visores (texto em canvas, com cache)
const _cache = new Map();
function texVisor(texto, { fundo = '#9fb59a', cor = '#12181a', w = 512, h = 256, fonte = 'bold 150px "DejaVu Sans Mono", monospace', sub = '' } = {}) {
  const k = texto + fundo + cor + sub;
  if (_cache.has(k)) return _cache.get(k);
  const t = canvasTex(w, h, (g) => {
    g.fillStyle = fundo; g.fillRect(0, 0, w, h);
    g.fillStyle = cor; g.textAlign = 'right'; g.textBaseline = 'middle'; g.font = fonte; g.fillText(texto, w - 70, h / 2 + 8);
    if (sub) { g.font = 'bold 70px Arial'; g.textAlign = 'right'; g.fillText(sub, w - 12, h / 2 + 30); }
  });
  _cache.set(k, t); return t;
}

// ------------------------------------------------------------------------------------------------ um copo-célula: vidro, água salgada, cobre (esq.) e prego (dir.)
function criarCelula({ eletrodos = 'pilha' } = {}) {
  const g = new THREE.Group();
  const { R, H } = COPO;
  const corpo = new THREE.Mesh(new THREE.CylinderGeometry(R, R * 0.96, H, 48, 1, true), MAT.vidro); corpo.position.y = H / 2; corpo.renderOrder = 6; g.add(corpo);
  const fundo = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.96, R * 0.96, 0.004, 48), MAT.vidro); fundo.position.y = 0.002; g.add(fundo);
  const bico = new THREE.Mesh(new THREE.TorusGeometry(R, 0.0018, 8, 48), MAT.vidro); bico.rotation.x = Math.PI / 2; bico.position.y = H; g.add(bico);
  for (let k = 1; k <= 3; k++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.0008, 0.0006), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.7 })); m.position.set(-0.004, H * 0.25 * k, R + 0.0004); g.add(m); }
  const agua = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.95, R * 0.93, 1, 40), MAT.agua.clone()); agua.geometry.translate(0, 0.5, 0); agua.position.y = 0.004; agua.scale.y = COPO.agua; agua.renderOrder = 5; g.add(agua);
  const turvo = { valor: 0 };                                              // sal dissolvendo: a água fica um pouco leitosa
  const c = new THREE.Color(0x7cc4e6), cs = new THREE.Color(0xd8e8ee);
  let A, B;
  if (eletrodos === 'pilha') {
    A = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.125, 0.0012), MAT.cobre); A.position.set(-R * 0.55, 0.07, 0); A.castShadow = true; g.add(A);
    B = new THREE.Group(); B.position.set(R * 0.55, 0.0, 0); g.add(B);
    const haste = new THREE.Mesh(new THREE.CylinderGeometry(0.0026, 0.0026, 0.115, 12), MAT.zinco); haste.position.y = 0.072; B.add(haste);
    const ponta = new THREE.Mesh(new THREE.ConeGeometry(0.0026, 0.008, 12), MAT.zinco); ponta.rotation.x = Math.PI; ponta.position.y = 0.011; B.add(ponta);
    const cabeca = new THREE.Mesh(new THREE.CylinderGeometry(0.0062, 0.0062, 0.0018, 20), MAT.zinco); cabeca.position.y = 0.13; B.add(cabeca);
    B.traverse(o => { if (o.isMesh) o.castShadow = true; });
  } else {                                                                  // eletrólise: duas barras de carbono
    A = new THREE.Mesh(new THREE.CylinderGeometry(0.0035, 0.0035, 0.13, 16), MAT.carbono); A.position.set(-R * 0.5, 0.072, 0); g.add(A);
    B = new THREE.Mesh(new THREE.CylinderGeometry(0.0035, 0.0035, 0.13, 16), MAT.carbono); B.position.set(R * 0.5, 0.072, 0); g.add(B);
  }
  return {
    grupo: g, agua, A, B,
    /** pontos de contato (mundo): topo do cobre/barra A e cabeça do prego/barra B */
    contatoA: () => A.localToWorld(V(0, eletrodos === 'pilha' ? 0.058 : 0.062, 0)),
    contatoB: () => (eletrodos === 'pilha' ? B.localToWorld(V(0, 0.13, 0)) : B.localToWorld(V(0, 0.062, 0))),
    turvar(k) { agua.material.color.copy(c).lerp(cs, k * 0.5); agua.material.opacity = 0.42 + 0.18 * k; },
    mostrarEletrodos(v) { A.visible = v; B.visible = v; },
  };
}

// ------------------------------------------------------------------------------------------------ fio com garra jacaré
function garra(mat) {
  const g = new THREE.Group();
  const corpo = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.026, 0.007), mat); corpo.position.y = 0.013; g.add(corpo);
  const boca = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.012, 0.0025), MAT.aco); boca.position.set(0, -0.004, 0.0015); g.add(boca);
  const boca2 = boca.clone(); boca2.position.z = -0.0015; g.add(boca2);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
/** fio entre dois pontos (mundo) com uma barriga para baixo; set(k) desenha até k (0..1) e põe a garra na ponta */
export function criarFio(pai, a, b, { cor = 'vermelho', barriga = 0.05, raio = 0.0016, altura = 0.06, saidaB = null } = {}) {
  const mat = MAT[cor], sB = saidaB ? saidaB.clone().normalize() : V(0, 1, 0);
  const meio = a.clone().lerp(b, 0.5); meio.y = Math.min(a.y, b.y) - barriga + altura * 0.2;
  const curva = new THREE.CatmullRomCurve3([a.clone().add(V(0, 0.028, 0)), a.clone().add(V(0, altura, 0)), meio, b.clone().addScaledVector(sB, saidaB ? 0.07 : altura), b.clone().addScaledVector(sB, 0.028)]);
  const geo = new THREE.TubeGeometry(curva, 96, raio, 8, false);
  const fio = new THREE.Mesh(geo, mat); fio.castShadow = true; pai.add(fio);
  const gA = garra(mat), gB = garra(mat); pai.add(gA, gB); gA.position.copy(a); gB.position.copy(b); gB.quaternion.setFromUnitVectors(V(0, 1, 0), sB);
  const total = geo.index.count;
  return {
    fio, curva, gA, gB,
    set(k, garraB = null) {
      fio.visible = gA.visible = k > 0.001; gB.visible = k > 0.001;
      fio.geometry.setDrawRange(0, Math.floor(total * Math.min(1, k) / 6) * 6);
      if (garraB) gB.position.copy(garraB); else gB.position.copy(b);
    },
    ponto: s => curva.getPointAt(Math.min(1, Math.max(0, s))),
  };
}

// ------------------------------------------------------------------------------------------------ LED vermelho 5 mm
export function criarLED() {
  const g = new THREE.Group();
  const lente = new THREE.MeshPhysicalMaterial({ color: 0xff3030, roughness: 0.15, transparent: true, opacity: 0.85, clearcoat: 1, emissive: 0xff1010, emissiveIntensity: 0 });
  const domo = new THREE.Mesh(new THREE.CapsuleGeometry(0.0025, 0.0055, 8, 20), lente); domo.position.y = 0.0105; g.add(domo);
  const aba = new THREE.Mesh(new THREE.CylinderGeometry(0.0029, 0.0029, 0.001, 20), lente); aba.position.y = 0.0065; g.add(aba);
  const perna1 = new THREE.Mesh(new THREE.CylinderGeometry(0.00035, 0.00035, 0.04, 6), MAT.aco); perna1.position.set(-0.0012, -0.014, 0); g.add(perna1);
  const perna2 = new THREE.Mesh(new THREE.CylinderGeometry(0.00035, 0.00035, 0.044, 6), MAT.aco); perna2.position.set(0.0012, -0.016, 0); g.add(perna2);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: canvasTex(128, 128, (c, w, h) => { const gr = c.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,90,70,1)'); gr.addColorStop(0.25, 'rgba(255,40,30,0.5)'); gr.addColorStop(1, 'rgba(255,0,0,0)'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  halo.position.y = 0.011; halo.scale.setScalar(0.0001); g.add(halo);
  const luz = new THREE.PointLight(0xff2a1a, 0, 0.6, 1.6); luz.position.y = 0.012; g.add(luz);
  return { grupo: g, anodo: () => perna2.localToWorld(V(0, -0.02, 0)), catodo: () => perna1.localToWorld(V(0, -0.018, 0)),
    acender(k) { lente.emissiveIntensity = 3.5 * k; halo.scale.setScalar(0.0001 + 0.06 * k); halo.material.opacity = k; luz.intensity = 0.25 * k; } };
}

// ------------------------------------------------------------------------------------------------ multímetro amarelo
function criarMultimetro() {
  const g = new THREE.Group();
  const corpo = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.16, 0.034), MAT.amarelo); g.add(corpo);
  const frente = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.14, 0.004), MAT.cinzaEsc); frente.position.z = 0.017; g.add(frente);
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.058, 0.03), new THREE.MeshBasicMaterial({ map: texVisor('0.00', { sub: 'V' }) })); tela.position.set(0, 0.04, 0.0195); g.add(tela);
  const seletor = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.006, 24), MAT.preto); seletor.rotation.x = Math.PI / 2; seletor.position.set(0, -0.012, 0.021); g.add(seletor);
  const marca = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 0.012), new THREE.MeshBasicMaterial({ map: canvasTex(512, 100, (c, w, h) => { c.fillStyle = '#30363e'; c.fillRect(0, 0, w, h); c.fillStyle = '#f2c21b'; c.font = 'bold 62px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ ANIMATION', w / 2, h / 2 + 3, 490); }) }));
  marca.position.set(0, 0.067, 0.0193); g.add(marca);
  for (const [x, m] of [[-0.018, MAT.preto], [0.018, MAT.vermelho]]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.004, 16), m); b.rotation.x = Math.PI / 2; b.position.set(x, -0.055, 0.02); g.add(b); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  let atual = '';
  return { grupo: g, tela, bornes: () => [V(-0.018, -0.055, 0.022), V(0.018, -0.055, 0.022)].map(p => g.localToWorld(p)),
    set(txt, aceso = 1) { if (txt !== atual) { tela.material.map = texVisor(txt, { sub: 'V', fundo: aceso > 0.5 ? '#b9e0a8' : '#9fb59a' }); tela.material.needsUpdate = true; atual = txt + aceso; } } };
}

// ------------------------------------------------------------------------------------------------ fonte de bancada (sem número de tensão no visor)
function criarFonte() {
  const g = new THREE.Group();
  const caixa = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.12, 0.2), MAT.azulEsc); caixa.position.y = 0.06; g.add(caixa);
  const frente = new THREE.Mesh(new THREE.BoxGeometry(0.205, 0.105, 0.004), MAT.cinzaEsc); frente.position.set(0, 0.06, 0.1); g.add(frente);
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.03), new THREE.MeshBasicMaterial({ map: texVisor('- - -', { fundo: '#120404', cor: '#ff3b2a', fonte: 'bold 130px "DejaVu Sans Mono", monospace' }) })); tela.position.set(-0.05, 0.085, 0.1025); g.add(tela);
  const marca = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.016), new THREE.MeshBasicMaterial({ map: canvasTex(512, 80, (c, w, h) => { c.fillStyle = '#30363e'; c.fillRect(0, 0, w, h); c.fillStyle = '#ffffff'; c.font = 'bold 54px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ ANIMATION', w / 2, h / 2 + 3, 500); }) }));
  marca.position.set(-0.05, 0.045, 0.1025); g.add(marca);
  const botao = new THREE.Group(); botao.position.set(0.05, 0.08, 0.104); g.add(botao);
  const b1 = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.013, 0.012, 24), MAT.preto); b1.rotation.x = Math.PI / 2; b1.position.z = 0.006; botao.add(b1);
  const marcaB = new THREE.Mesh(new THREE.BoxGeometry(0.002, 0.008, 0.002), MAT.amarelo); marcaB.position.set(0, 0.007, 0.0125); botao.add(marcaB);
  const liga = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.012, 0.006), MAT.vermelho); liga.position.set(0.08, 0.035, 0.103); g.add(liga);
  for (const [x, m] of [[0.03, MAT.vermelho], [0.07, MAT.preto]]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.01, 16), m); b.rotation.x = Math.PI / 2; b.position.set(x, 0.035, 0.105); g.add(b); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return { grupo: g, botao, tela, liga, bornes: () => [V(0.03, 0.035, 0.11), V(0.07, 0.035, 0.11)].map(p => g.localToWorld(p)),
    ligar(on) { tela.material.map = texVisor(on ? 'ON' : 'OFF', { fundo: '#120404', cor: on ? '#ff3b2a' : '#5a1a14', fonte: 'bold 130px "DejaVu Sans Mono", monospace' }); } };
}

// ------------------------------------------------------------------------------------------------ capela de exaustão com placa de aviso
function criarCapela() {
  const g = new THREE.Group();
  const W = 0.9, D = 0.62, H = 0.95;
  const int = new THREE.MeshStandardMaterial({ color: 0x23282f, roughness: 0.6, side: THREE.DoubleSide });
  const ext = new THREE.MeshStandardMaterial({ color: 0xe9eef3, roughness: 0.4 });
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(W, H), int); fundo.position.set(0, H / 2, -D / 2); g.add(fundo);
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.04, H, D), ext); l.position.set(s * (W / 2 + 0.02), H / 2, 0); l.castShadow = true; g.add(l); const li = new THREE.Mesh(new THREE.PlaneGeometry(D, H), int); li.rotation.y = -s * Math.PI / 2; li.position.set(s * W / 2, H / 2, 0); g.add(li); }
  const teto = new THREE.Mesh(new THREE.BoxGeometry(W + 0.08, 0.16, D), ext); teto.position.set(0, H + 0.08, 0); g.add(teto);
  const tetoI = new THREE.Mesh(new THREE.PlaneGeometry(W, D), int); tetoI.rotation.x = Math.PI / 2; tetoI.position.set(0, H - 0.001, 0); g.add(tetoI);
  // grade do exaustor no teto
  const grade = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.2), new THREE.MeshBasicMaterial({ map: canvasTex(256, 128, (c, w, h) => { c.fillStyle = '#101317'; c.fillRect(0, 0, w, h); c.fillStyle = '#4a525c'; for (let i = 0; i < 16; i++) c.fillRect(8 + i * 15, 10, 8, h - 20); }) }));
  grade.rotation.x = Math.PI / 2; grade.position.set(0, H - 0.003, -0.12); g.add(grade);
  // janela (sash) de vidro meio aberta, com a placa
  const sash = new THREE.Mesh(new THREE.PlaneGeometry(W, 0.5), new THREE.MeshPhysicalMaterial({ color: 0xdde8f0, roughness: 0.05, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false })); sash.position.set(0, 0.62, D / 2); g.add(sash);
  const caixilho = new THREE.Mesh(new THREE.BoxGeometry(W + 0.02, 0.025, 0.02), ext); caixilho.position.set(0, 0.37, D / 2); caixilho.castShadow = true; g.add(caixilho);
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.1), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 300, (c, w, h) => {
    c.fillStyle = '#ffcf1a'; c.fillRect(0, 0, w, h); c.fillStyle = '#111'; for (let x = -h; x < w; x += 70) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x + 35, 0); c.lineTo(x + 35 + h * 0.18, h * 0.18); c.lineTo(x + h * 0.18, h * 0.18); c.fill(); c.beginPath(); c.moveTo(x, h); c.lineTo(x + 35, h); c.lineTo(x + 35 + h * 0.18, h * 0.82); c.lineTo(x + h * 0.18, h * 0.82); c.fill(); }
    c.fillStyle = '#111'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = 'bold 92px Arial'; c.fillText('CLORO', w / 2, h * 0.4, 980); c.font = 'bold 58px Arial'; c.fillText('NÃO TENTE EM CASA', w / 2, h * 0.66, 980);
  }) }));
  placa.position.set(0, 0.8, D / 2 + 0.002); g.add(placa);
  return { grupo: g, W, D, H, placa, exaustor: V(0, H - 0.01, -0.12) };
}

// ------------------------------------------------------------------------------------------------ detector de gás
function criarDetector() {
  const g = new THREE.Group();
  const corpo = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.11, 0.03), new THREE.MeshStandardMaterial({ color: 0xf08a1c, roughness: 0.5 })); corpo.position.y = 0.055; g.add(corpo);
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.046, 0.028), new THREE.MeshBasicMaterial({ map: texVisor('Cl₂', { fundo: '#0b1a10', cor: '#3dff7a', fonte: 'bold 140px Arial' }) })); tela.position.set(0, 0.072, 0.0155); g.add(tela);
  const luz = new THREE.Mesh(new THREE.SphereGeometry(0.005, 16, 10), new THREE.MeshStandardMaterial({ color: 0x400000, emissive: 0xff1a1a, emissiveIntensity: 0 })); luz.position.set(0, 0.105, 0.008); g.add(luz);
  const pl = new THREE.PointLight(0xff2020, 0, 1.2, 1.5); pl.position.set(0, 0.11, 0.05); g.add(pl);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return { grupo: g, alarme(k, pisca) { const on = k > 0 && pisca; luz.material.emissiveIntensity = on ? 4 : 0; pl.intensity = on ? 0.8 * k : 0;
    tela.material.map = texVisor(k > 0 ? 'Cl₂' : '0.0', { fundo: k > 0 && pisca ? '#3a0505' : '#0b1a10', cor: k > 0 ? '#ff4040' : '#3dff7a', fonte: 'bold 140px Arial' }); } };
}

// ------------------------------------------------------------------------------------------------ partículas
const ruido = (x) => Math.sin(x * 1.7) * 0.5 + Math.sin(x * 3.1 + 1.3) * 0.3 + Math.sin(x * 7.3 + 2.1) * 0.2;
const rnd = i => ((Math.sin(i * 127.1 + 311.7) * 43758.5453) % 1 + 1) % 1;
/** gás (sprites de fumaça tingidos); atualizar(t, origem, alvo, forca, suga) */
export function criarGas(pai, n = 70) {
  const tex = texFumaca(), sp = [];
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: 0xd6e65a, transparent: true, depthWrite: false, opacity: 0 })); s.renderOrder = 8; pai.add(s); sp.push(s); }
  return {
    sp,
    /** t: tempo desde o início; o0: ponto de saída; vento: deriva (V) por segundo; suga: 0..1 puxa para `exaustor`; dens: 0..1 */
    atualizar(t, o0, { vento = V(0, 0, 0), dens = 1, suga = 0, exaustor = null, alturaMax = 0.5 } = {}) {
      sp.forEach((s, i) => {
        const vida = 2.6 + 1.4 * rnd(i), fase = rnd(i + 3) * vida, tau = ((t + fase) % vida), nasc = t + fase - tau;
        if (t + fase < vida && rnd(i + 9) > Math.min(1, t * 0.8)) { s.visible = false; return; }
        const k = tau / vida;
        const p = o0.clone().add(V(ruido(i + tau * 0.9) * 0.02 * (1 + 3 * k), Math.min(alturaMax, 0.09 * tau + 0.03 * tau * tau), ruido(i * 1.3 + tau) * 0.02 * (1 + 3 * k)));
        p.addScaledVector(vento, tau);
        if (suga > 0 && exaustor) p.lerp(exaustor, Math.min(1, suga * (0.3 + 0.9 * k)));
        s.position.copy(p); s.visible = true;
        const tam = 0.02 + 0.13 * k; s.scale.set(tam, tam, tam);
        s.material.opacity = dens * 0.42 * Math.sin(Math.PI * Math.min(1, k * 1.1)) * (1 - 0.6 * suga);
        s.material.rotation = i + tau * 0.4;
      });
    },
    esconder() { sp.forEach(s => { s.visible = false; }); },
  };
}
/** bolhas (esferas pequenas) subindo de pontos; set(t, fontes[], taxa) */
export function criarBolhas(pai, n = 160) {
  const im = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.55, clearcoat: 1, envMapIntensity: 2 }), n);
  im.frustumCulled = false; pai.add(im); const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = V(), p = V();
  return {
    malha: im,
    set(t, fontes, { taxa = 1, topo = 0.07, raio = 0.0012, cor = null } = {}) {
      for (let i = 0; i < n; i++) {
        const f = fontes[i % fontes.length], vida = 0.5 + 0.7 * rnd(i), tau = (t + rnd(i + 1) * vida) % vida;
        if (!f || rnd(i + 5) > taxa) { m.makeScale(0, 0, 0); im.setMatrixAt(i, m); continue; }
        const y = f.y + Math.min(topo, (0.06 + 0.12 * rnd(i + 2)) * tau * (0.6 + tau));
        p.set(f.x + (rnd(i + 3) - 0.5) * 0.006 + Math.sin(tau * 9 + i) * 0.0008, y, f.z + (rnd(i + 4) - 0.5) * 0.004);
        const r = raio * (0.4 + 0.9 * rnd(i + 6)) * (y - f.y >= topo ? 0 : 1);
        s.setScalar(r); m.compose(p, q, s); im.setMatrixAt(i, m);
      }
      im.instanceMatrix.needsUpdate = true;
    },
    esconder() { for (let i = 0; i < n; i++) { m.makeScale(0, 0, 0); im.setMatrixAt(i, m); } im.instanceMatrix.needsUpdate = true; },
  };
}
/** "dentro do copo": íons (ilustração) — zinco (cinza-azulado) saindo do prego, sódio (roxo) e cloreto (verde) vagando; elétrons (amarelos) no fio */
export function criarIons(pai) {
  const N = 220, geo = new THREE.SphereGeometry(1, 16, 12);
  const mats = [new THREE.MeshPhysicalMaterial({ color: 0x9cb4d0, roughness: 0.25, metalness: 0.6, clearcoat: 1, emissive: 0x16243a, emissiveIntensity: 0.4 }),
    new THREE.MeshPhysicalMaterial({ color: 0xa65be0, roughness: 0.25, clearcoat: 1, emissive: 0x3a145a, emissiveIntensity: 0.5 }),
    new THREE.MeshPhysicalMaterial({ color: 0x4fd36a, roughness: 0.25, clearcoat: 1, emissive: 0x0f4a1c, emissiveIntensity: 0.5 })];
  const ims = mats.map(mt => { const im = new THREE.InstancedMesh(geo, mt, N); im.frustumCulled = false; pai.add(im); return im; });
  const el = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ color: 0xffe14a }), 40); el.frustumCulled = false; pai.add(el);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = V(), p = V();
  return {
    set(t, { centro, R, h, prego, fio = null, ativo = 1 }) {
      // zinco: nasce na superfície do prego e se afasta
      for (let i = 0; i < N; i++) {
        const vida = 3.5, tau = (t + rnd(i) * vida) % vida, a = rnd(i + 1) * Math.PI * 2, y0 = prego.y + 0.01 + rnd(i + 2) * h * 0.8;
        const d = 0.003 + tau * 0.006; p.set(prego.x + Math.cos(a) * d, y0 + ruido(i + tau) * 0.002, prego.z + Math.sin(a) * d);
        s.setScalar(0.00085 * Math.min(1, tau * 3) * ativo); m.compose(p, q, s); ims[0].setMatrixAt(i, m);
        // sódio e cloreto: passeiam pela água
        for (const [k, sinal] of [[1, 1], [2, -1]]) {
          const b = i * 7 + k * 1000, rr = Math.sqrt(rnd(b)) * R * 0.85, aa = rnd(b + 1) * 6.283 + t * 0.15 * sinal * (0.5 + rnd(b + 3)), yy = centro.y + 0.008 + rnd(b + 2) * h * 0.85 + ruido(b + t * 0.7) * 0.003;
          p.set(centro.x + Math.cos(aa) * rr + ruido(b * 0.3 + t) * 0.002, yy, centro.z + Math.sin(aa) * rr);
          s.setScalar((k === 1 ? 0.00065 : 0.00105) * ativo); m.compose(p, q, s); ims[k].setMatrixAt(i, m);
        }
      }
      ims.forEach(im => { im.instanceMatrix.needsUpdate = true; });
      for (let i = 0; i < 40; i++) {
        if (!fio) { m.makeScale(0, 0, 0); el.setMatrixAt(i, m); continue; }
        const u = ((t * 0.35 + i / 40) % 1); fio.ponto ? p.copy(fio.ponto(u)) : p.set(0, 0, 0);
        s.setScalar(0.0011 * ativo); m.compose(p, q, s); el.setMatrixAt(i, m);
      }
      el.instanceMatrix.needsUpdate = true;
    },
    mostrar(v) { ims.forEach(im => { im.visible = v; }); el.visible = v; },
  };
}

// ------------------------------------------------------------------------------------------------ fileira de 4 copos (a pilha) e o resto da bancada
export const XC = [-0.36, -0.2, -0.04, 0.12];
export function criarFileira(pai, { base = V(0, MESA, 0.06), comLED = false } = {}) {
  const copos = XC.map(x => { const c = criarCelula(); c.grupo.position.set(base.x + x, base.y, base.z); pai.add(c.grupo); return c; });
  pai.updateMatrixWorld(true);
  // fios em série: cobre do copo i -> prego do copo i+1 (pretos e vermelhos alternados)
  const fios = [0, 1, 2].map(i => criarFio(pai, copos[i].contatoA(), copos[i + 1].contatoB(), { cor: i % 2 ? 'preto' : 'vermelho', barriga: 0.0, altura: 0.045 }));
  let led = null, fLed = [];
  if (comLED) {
    led = criarLED(); led.grupo.position.set(base.x + 0.24, base.y + 0.05, base.z + 0.02); pai.add(led.grupo); pai.updateMatrixWorld(true);
    fLed = [criarFio(pai, copos[3].contatoA(), led.anodo(), { cor: 'vermelho', barriga: 0.0, altura: 0.04, saidaB: V(-1, 0, 0.35) }), criarFio(pai, copos[0].contatoB(), led.catodo(), { cor: 'preto', barriga: 0.0, altura: 0.12, saidaB: V(-0.3, 0, -1) })];
  }
  return { copos, fios, led, fLed };
}

export function criarBancada(pai) {
  const b = new THREE.Group(); pai.add(b);
  const movel = new THREE.Mesh(new THREE.BoxGeometry(2.9, MESA - 0.03, 0.75), MAT.bancada); movel.position.set(0.5, (MESA - 0.03) / 2, -0.02); movel.castShadow = movel.receiveShadow = true; b.add(movel);
  const tampo = new THREE.Mesh(new THREE.BoxGeometry(2.94, 0.03, 0.79), MAT.tampo); tampo.position.set(0.5, MESA - 0.015, -0.02); tampo.receiveShadow = true; b.add(tampo);
  const mult = criarMultimetro(); mult.grupo.position.set(-0.12, MESA + 0.08, -0.2); mult.grupo.rotation.x = -0.15; b.add(mult.grupo);
  const fonte = criarFonte(); fonte.grupo.position.set(0.58, MESA, -0.05); fonte.grupo.rotation.y = -0.2; b.add(fonte.grupo);
  const capela = criarCapela(); capela.grupo.position.set(1.32, MESA, -0.05); b.add(capela.grupo);
  const cE = criarCelula({ eletrodos: 'eletrolise' }); cE.grupo.position.set(1.32, MESA, 0.02); b.add(cE.grupo);
  const det = criarDetector(); det.grupo.position.set(1.08, MESA, 0.12); det.grupo.rotation.y = 0.35; b.add(det.grupo);
  // pote de sal (o da praia) e uma colher
  return { grupo: b, mult, fonte, capela, cE, det };
}
