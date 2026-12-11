// Short "O que sobra de você" (9:16, 58 s, sem narração): direção plano a plano. O vídeo inteiro é função do tempo t.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { criarMotor } from '../../core/motor.js';
import { clamp, lerp, suave, suave5, sai, entra, ruido } from './util.js';
import { criarMundo, COVA, ZC, CX, Y_PISO } from './mundo.js';
import { criarCorpo } from './corpo.js';

export const { renderer, scene, cam, capturar, tela } = criarMotor({ exposicao: 1.05, near: 0.02, far: 300, fov: 32 });
renderer.localClippingEnabled = true;
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(tela.larg, tela.alt, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, cam));
// limpa pixels NaN/infinito (o brilho espalharia um NaN em blocos pretos)
composer.addPass(new ShaderPass({ uniforms: { tDiffuse: { value: null } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); if (any(isnan(c)) || any(isinf(c))) c = vec4(0.0, 0.0, 0.0, 1.0); gl_FragColor = min(c, vec4(40.0)); }' }));
const bloom = new UnrealBloomPass(new THREE.Vector2(tela.larg / 2, tela.alt / 2), 0.55, 0.5, 0.82); composer.addPass(bloom);
composer.addPass(new OutputPass());
scene.fog = new THREE.FogExp2(0x0a0f1a, 0.04);

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const faixa = (x, a, b) => clamp((x - a) / (b - a));

// ---------------------------------------------------------------------------------------------------- planos
export const PLANOS = [
  { id: 'gancho', t0: 0, t1: 3 },
  { id: 'grua', t0: 3, t1: 8 },
  { id: 'cova', t0: 8, t1: 13 },
  { id: 'terra', t0: 13, t1: 17 },
  { id: 'rosto', t0: 17, t1: 21 },
  { id: 'barriga', t0: 21, t1: 27 },
  { id: 'cabeca', t0: 27, t1: 32 },
  { id: 'peito', t0: 32, t1: 37 },
  { id: 'pele', t0: 37, t1: 43 },
  { id: 'cabelo', t0: 43, t1: 48 },
  { id: 'ossos', t0: 48, t1: 53 },
  { id: 'dentes', t0: 53, t1: 58 },
];
export const TOTAL = 58;
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];

// história s (0..1) por plano
const S_PL = { gancho: [0.10, 0.52], rosto: [0, 0.06], barriga: [0.06, 0.22], cabeca: [0.22, 0.32], peito: [0.32, 0.45], pele: [0.45, 0.62], cabelo: [0.62, 0.78], ossos: [0.78, 0.92], dentes: [0.92, 1.0] };
function historia(t) {
  const p = plano(t), u = (t - p.t0) / (p.t1 - p.t0), f = S_PL[p.id];
  if (!f) return 0;
  if (p.id === 'gancho') return lerp(f[0], f[1], entra(faixa(u, 0, 0.85)));
  if (p.id === 'dentes') return lerp(f[0], f[1], suave(faixa(u, 0, 0.45)));
  return lerp(f[0], f[1], suave(faixa(u, 0.05, 0.95)) * 0.85 + u * 0.15);
}
// tempo decorrido mostrado no contador (dias), interpolado em escala log
const MARCOS = [[0, 0], [0.10, 0.4], [0.22, 3], [0.32, 14], [0.45, 90], [0.62, 8 * 365], [0.70, 20 * 365], [0.78, 50 * 365], [0.92, 300 * 365], [1.0, 10000 * 365]];
export function diasDe(s) {
  for (let i = 1; i < MARCOS.length; i++) if (s <= MARCOS[i][0]) { const [s0, d0] = MARCOS[i - 1], [s1, d1] = MARCOS[i]; const k = (s - s0) / (s1 - s0);
    return Math.exp(lerp(Math.log(d0 + 1), Math.log(d1 + 1), k)) - 1; }
  return MARCOS[MARCOS.length - 1][1];
}
export function textoContador(d) {
  if (d < 1) { const h = Math.floor(d * 24); return { n: h, u: h === 1 ? 'HORA' : 'HORAS' }; }
  if (d < 14) return { n: Math.floor(d), u: Math.floor(d) === 1 ? 'DIA' : 'DIAS' };
  if (d < 60) { const k = Math.floor(d / 7); return { n: k, u: k === 1 ? 'SEMANA' : 'SEMANAS' }; }
  if (d < 730) { const k = Math.floor(d / 30.4); return { n: k, u: k === 1 ? 'MÊS' : 'MESES' }; }
  const a = Math.floor(d / 365); return { n: a.toLocaleString('pt-BR'), u: a === 1 ? 'ANO' : 'ANOS' };
}

// descida do caixão: pendurado até 5 s, pousa em 12,6 s
const CX_ALTO = 0.55;
function caixaoY(t) { return lerp(CX_ALTO, Y_PISO, suave5(faixa(t, 5.0, 12.6))); }

let M = null, C = null;
const DENTES = { x: -0.69, y: Y_PISO + 0.115, z: CX.zc };   // onde os dentes param depois que o crânio some
export async function construir() {
  M = await criarMundo(scene, renderer);
  C = await criarCorpo(M.W, M.caixao);
  return { total: TOTAL };
}

// ---------------------------------------------------------------------------------------------------- câmeras
const _alvo = V(), _p = V();
function olhar(pos, alvo, fov = 32, rolar = 0) { cam.position.copy(pos); cam.up.set(Math.sin(rolar), Math.cos(rolar), 0); cam.lookAt(alvo); if (cam.fov !== fov) { cam.fov = fov; cam.updateProjectionMatrix(); } }
const Zf = d => ZC + d;
const YC = Y_PISO;                                     // base do caixão no fundo
const yb = YC + 0.24;                                  // altura do corpo deitado (aprox.)
function camera(t) {
  const p = plano(t), u = (t - p.t0) / (p.t1 - p.t0), w = ruido(t * 0.35, 3) * 0.012, w2 = ruido(t * 0.3, 7) * 0.01;
  switch (p.id) {
    case 'gancho': { const k = sai(u); return olhar(V(-0.15 + w, yb + 0.35 - 0.05 * k, Zf(3.3 - 0.8 * k)), V(-0.2, yb + 0.02, CX.zc), 32); }
    case 'grua': { const k = suave(u); return olhar(V(lerp(4.6, 2.3, k) + w, lerp(3.6, 1.05, k), lerp(6.4, 3.5, k)), V(0, lerp(1.0, 0.35, k), lerp(-1.1, -0.5, k)), lerp(52, 44, k)); }
    case 'cova': { const k = suave(u), cy = caixaoY(t); return olhar(V(lerp(1.05, 0.95, k) + w, lerp(0.75, 0.2, k), lerp(0.1, 0.05, k)), V(-0.15, cy + 0.4, -0.45), 50); }
    case 'terra': { const k = suave(u); return olhar(V(0.1 + w, lerp(-0.55, -0.85, k), Zf(lerp(6.4, 5.4, k))), V(0.05, lerp(-0.95, -1.25, k), CX.zc), 32); }
    case 'rosto': { const k = suave(u); return olhar(V(lerp(-0.58, -0.66, k) + w, yb + 0.19, Zf(lerp(0.95, 0.72, k))), V(-0.70, yb + 0.05, CX.zc), 30); }
    case 'barriga': { const k = suave(u); return olhar(V(lerp(0.25, -0.05, k) + w, yb + 0.38, Zf(lerp(1.7, 1.45, k))), V(-0.18, yb + 0.03, CX.zc), 32); }
    case 'cabeca': { const k = suave(u); return olhar(V(lerp(-0.42, -0.58, k) + w, yb + 0.26 + w2, Zf(lerp(0.95, 0.8, k))), V(-0.74, yb + 0.02, CX.zc), 32); }
    case 'peito': { const k = suave(u); return olhar(V(lerp(-0.1, -0.3, k) + w, yb + 0.36, Zf(lerp(1.35, 1.2, k))), V(-0.42, yb + 0.03, CX.zc), 32); }
    case 'pele': { const k = suave(u); return olhar(V(lerp(0.15, -0.05, k) + w, yb + 0.42, Zf(lerp(3.6, 3.0, k))), V(-0.03, yb, CX.zc), 32); }
    case 'cabelo': { const k = suave(u); return olhar(V(lerp(0.85, 0.2, k) + w, lerp(yb + 0.18, yb + 0.5, k), Zf(lerp(1.3, 3.4, k))), V(lerp(-0.45, -0.05, k), yb, CX.zc), 32); }
    case 'ossos': { const k = suave(u); return olhar(V(lerp(0.0, -0.45, k) + w, yb + 0.38, Zf(lerp(2.3, 1.7, k))), V(lerp(-0.15, -0.6, k), yb - 0.02, CX.zc), 32); }
    case 'dentes': { const d = DENTES;
      if (u < 0.55) { const k = suave(u / 0.55); return olhar(V(d.x + lerp(0.22, 0.14, k) + w, d.y + lerp(0.16, 0.11, k), Zf(lerp(0.48, 0.34, k))), V(d.x, d.y, d.z), lerp(28, 24, k)); }
      const k = suave((u - 0.55) / 0.45);   // corte seco para a superfície: a lápide, câmera chegando devagar
      return olhar(V(lerp(-0.55, -0.95, k), lerp(0.85, 0.72, k), lerp(1.6, 1.05, k)), V(-1.85, lerp(0.5, 0.45, k), -0.38), 38); }
  }
}

// ---------------------------------------------------------------------------------------------------- estado do mundo por instante
function estado(t) {
  const p = plano(t), s = historia(t);
  const corte = !['grua', 'cova'].includes(p.id);
  const o = { modo: corte ? 'corte' : 'superficie', caixaoY: caixaoY(t), s, cam, nivel: 0, monte: 0.22, tampaAfunda: 0, chuva: true, retro: true, cintas: 0, descarga: 0, eras: faixa(s, 0.62, 1.0), quente: 0 };
  if (t < 13) {                       // antes do enterro: cova aberta, caixão nas cintas
    o.nivel = COVA.fundo; o.monte = 0; o.cintas = 1;
    o.retroAlvo = V(0, o.caixaoY + CX.H + CX.tampa + 1.25, CX.zc);
  } else if (t < 17) {                // terra sobre a tampa
    const u = (t - 13) / 4;
    o.nivel = lerp(COVA.fundo, 0, suave(faixa(u, 0.08, 0.95))); o.monte = 0.22 * suave(faixa(u, 0.8, 1));
    o.descarga = faixa(u, 0.02, 0.98); o.retroAlvo = V(0.1, 1.55, CX.zc + 0.05); o.origemTerra = 1.6; o.retro = false;
  } else { o.retroAlvo = V(0.1, 1.8, -1.5); }
  if (p.id === 'gancho') { o.caixaoY = Y_PISO; o.nivel = 0; o.monte = 0.22; o.cintas = 0; o.retroAlvo = V(0.1, 1.8, -1.5); }
  if (s > 0.01 || p.id === 'gancho' || p.id === 'terra') o.retro = false;
  o.tampaAfunda = faixa(s, 0.80, 0.92) * 0.9;
  o.eraCx = faixa(s, 0.3, 0.8);
  if (p.id === 'dentes') o.luzLapide = t >= 55.75 ? 1 : 0;
  if (['barriga', 'cabeca', 'peito', 'pele', 'cabelo', 'ossos', 'gancho'].includes(p.id)) o.quente = 0.9;
  return o;
}

let ultimo = null;
export function atualizar(t) {
  const p = plano(t), o = estado(t);
  camera(t);
  scene.fog.density = o.modo === 'corte' ? 0.012 : 0.045;
  renderer.toneMappingExposure = o.modo === 'corte' ? 1.1 : 1.35;
  M.atualizar(t, o);
  const esc = tela.alt / (2 * Math.tan(cam.fov * Math.PI / 360));
  C.atualizar(o.s, t, esc);
  bloom.strength = o.modo === 'corte' ? 0.6 : 0.45;
  ultimo = { p, o };
}
export function desenhar() { composer.render(); }

// contador (gravado na tela, estilo de letreiro antigo) e vinheta; desenhado na captura
export function tintas(t) {
  const p = plano(t), s = historia(t);
  const mostra = !['grua', 'cova'].includes(p.id) && !(p.id === 'terra' && t < 15.2);
  const op = p.id === 'terra' ? faixa(t, 15.2, 16.0) : p.id === 'dentes' ? 1 : 1;
  return (g, w, h) => {
    if (!mostra) return;
    const { n, u } = textoContador(diasDe(s));
    g.save(); g.globalAlpha = op; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    const y = h * 0.135;
    g.font = `800 ${Math.round(w * 0.16)}px "DejaVu Serif", Georgia, serif`;
    g.shadowColor = 'rgba(255,130,50,0.75)'; g.shadowBlur = w * 0.03; g.fillStyle = 'rgba(255,214,170,0.97)'; g.fillText(String(n), w / 2, y);
    g.font = `700 ${Math.round(w * 0.055)}px "DejaVu Serif", Georgia, serif`; g.shadowBlur = w * 0.015; g.fillStyle = 'rgba(255,225,195,0.9)';
    g.letterSpacing = `${Math.round(w * 0.012)}px`; g.fillText(u, w / 2, y + w * 0.075);
    g.restore();
  };
}
export function efeitos(t) {
  const p = plano(t);
  let flash = 0; if (p.id === 'gancho') flash = faixa(t, 2.55, 2.95) * 0.85; if (p.id === 'grua') flash = 0.85 * (1 - faixa(t, 3.0, 3.45));
  if (t >= 12.6 && t < 13) flash = 0;
  if (p.id === 'dentes' && t >= 55.75) flash = 0.7 * (1 - faixa(t, 55.75, 56.2));
  return { flash, subs: ['gancho'].includes(p.id) && t > 2.4 ? 6 : p.id === 'cova' || p.id === 'grua' ? 3 : 2 };
}
export const pecas = () => ({ M, C });
