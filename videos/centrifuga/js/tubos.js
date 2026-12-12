// Tubos de amostra de sangue (metros) e o líquido que se separa em camadas.
// O líquido usa MeshStandardMaterial com a cor trocada por altura (onBeforeCompile): luz e reflexo do ambiente continuam valendo.
// sep = 0: sangue inteiro, vermelho-escuro e turvo; sep = 1: plasma amarelo-palha em cima (~55%), faixa branca fina de glóbulos brancos
// e plaquetas, glóbulos vermelhos embaixo (~45%). No tubo moderno com gel, o gel fica entre o líquido e as células.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex } from '../../core/motor.js';

export const R_TUBO = 0.0065, L_TUBO = 0.1;

export function matLiquido({ altura, gel = false }) {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.18, metalness: 0, envMapIntensity: 1.2 });
  m.userData.u = { sep: { value: 0 }, altura: { value: altura }, gel: { value: gel ? 1 : 0 }, giro: { value: 0 } };
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, m.userData.u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLoc;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLoc = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vLoc; uniform float sep, altura, gel, giro;
      float hsh(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(hsh(i), hsh(i+vec2(1,0)), f.x), mix(hsh(i+vec2(0,1)), hsh(i+vec2(1,1)), f.x), f.y); }`)
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', `
      float y = clamp(vLoc.y / altura, 0.0, 1.0);
      float ang = atan(vLoc.z, vLoc.x);
      vec3 sangue = vec3(0.30, 0.012, 0.02), verm = vec3(0.24, 0.008, 0.016), plasma = vec3(0.93, 0.70, 0.26), branco = vec3(0.93, 0.90, 0.84), gelc = vec3(0.86, 0.88, 0.86);
      float s = clamp(sep, 0.0, 1.0);
      float frente = 1.0 - 0.55 * pow(s, 0.8);                       // topo da coluna de glóbulos vermelhos (desce até ~45%)
      float turvo = vn(vec2(ang * 3.0 + giro, y * 40.0)) * 0.5 + vn(vec2(ang * 7.0, y * 90.0 - giro)) * 0.5;
      vec3 cima = mix(sangue, plasma, smoothstep(0.15, 1.0, s) * (0.85 + 0.15 * turvo));   // acima da frente: clareia aos poucos
      cima = mix(cima, sangue, (1.0 - smoothstep(0.0, 0.06, y - frente)) * (1.0 - s) * 0.6);
      vec3 c = y > frente ? cima : mix(verm, sangue, 0.3 * (1.0 - s));
      float faixa = smoothstep(0.022, 0.0, abs(y - frente - 0.006)) * smoothstep(0.55, 0.95, s);
      c = mix(c, branco, faixa * 0.9);
      if (gel > 0.5) { float g = smoothstep(0.0, 0.01, y - frente - 0.012) * (1.0 - smoothstep(0.0, 0.01, y - frente - 0.075)); c = mix(c, gelc, g * smoothstep(0.85, 1.0, s)); }
      vec4 diffuseColor = vec4(c, 1.0);`);
  };
  return m;
}

const vidro = () => new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide, clearcoat: 1, envMapIntensity: 2.2 });
const plastico = () => new THREE.MeshPhysicalMaterial({ color: 0xf4f8ff, roughness: 0.12, metalness: 0, transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide, clearcoat: 0.6, envMapIntensity: 1.8 });

/** perfil de tubo com fundo redondo (LatheGeometry), da boca (y = L) ao fundo (y = 0) */
function perfilTubo(r, L, n = 10) {
  const pts = [];
  for (let i = n; i >= 0; i--) { const a = (i / n) * Math.PI / 2; pts.push(new THREE.Vector2(r * Math.sin(a), r - r * Math.cos(a))); }
  pts.reverse(); pts.push(new THREE.Vector2(r, L));
  return pts;
}

/** coluna de líquido dentro do tubo: fundo redondo + cilindro até `altura` */
function liquido(r, altura, mat) {
  const pts = perfilTubo(r, altura, 10); pts.push(new THREE.Vector2(0, altura));
  const g = new THREE.LatheGeometry(pts, 28);
  const m = new THREE.Mesh(g, mat); m.renderOrder = 1; return m;
}

/** tubo de vidro de 1900 (boca com borda virada), com sangue */
export function tuboVidro() {
  const g = new THREE.Group();
  const mat = matLiquido({ altura: 0.068 });
  g.add(liquido(R_TUBO * 0.86, 0.068, mat));
  const corpo = new THREE.Mesh(new THREE.LatheGeometry(perfilTubo(R_TUBO, L_TUBO), 32), vidro()); corpo.renderOrder = 2; g.add(corpo);
  const borda = new THREE.Mesh(new THREE.TorusGeometry(R_TUBO + 0.0006, 0.0009, 10, 32), vidro()); borda.rotation.x = Math.PI / 2; borda.position.y = L_TUBO; borda.renderOrder = 2; g.add(borda);
  return { grupo: g, mat, set(sep, giro = 0) { mat.userData.u.sep.value = sep; mat.userData.u.giro.value = giro; } };
}

const ETIQUETA = canvasTex(256, 512, (c, w, h) => {   // x = volta do tubo (o meio fica de frente), y = comprimento: o texto corre ao longo do tubo, como nas etiquetas reais
  c.fillStyle = '#fbfbf7'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#1d4f91'; c.fillRect(92, 0, 72, h);
  c.save(); c.translate(128, h / 2); c.rotate(-Math.PI / 2); c.fillStyle = '#fff'; c.font = '900 46px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ ANIMATION', 0, 2); c.restore();
  c.fillStyle = '#111'; for (let y = 60, i = 0; y < 452; i++) { const hh = [3, 6, 3, 9, 4, 3, 7][i % 7]; c.fillRect(176, y, 56, hh); y += hh + [4, 3, 6, 3][i % 4]; }
  c.save(); c.translate(52, h / 2); c.rotate(-Math.PI / 2); c.fillStyle = '#111'; c.font = '700 30px Arial'; c.textAlign = 'center'; c.fillText('SORO  5 mL', 0, 10); c.restore();
});
/** tubo de coleta de hoje: plástico, tampa amarela, etiqueta com código de barras e gel separador */
export function tuboColeta(corTampa = 0xf2c230) {
  const g = new THREE.Group();
  const mat = matLiquido({ altura: 0.066, gel: true });
  g.add(liquido(R_TUBO * 0.88, 0.066, mat));
  const corpo = new THREE.Mesh(new THREE.LatheGeometry(perfilTubo(R_TUBO, L_TUBO - 0.004), 32), plastico()); corpo.renderOrder = 2; g.add(corpo);
  const tampaMat = new THREE.MeshStandardMaterial({ color: corTampa, roughness: 0.45 });
  const tampa = new THREE.Mesh(new THREE.CylinderGeometry(R_TUBO * 1.32, R_TUBO * 1.32, 0.02, 32), tampaMat); tampa.position.y = L_TUBO + 0.004; g.add(tampa);
  const topo = new THREE.Mesh(new THREE.CylinderGeometry(R_TUBO * 1.0, R_TUBO * 1.25, 0.004, 32), tampaMat); topo.position.y = L_TUBO + 0.016; g.add(topo);
  for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2; const r = new THREE.Mesh(new THREE.BoxGeometry(0.0012, 0.017, 0.0012), tampaMat); r.position.set(Math.cos(a) * R_TUBO * 1.33, L_TUBO + 0.004, Math.sin(a) * R_TUBO * 1.33); g.add(r); }
  // etiqueta: meia volta do tubo (deixa uma janela para ver as camadas)
  const etG = new THREE.CylinderGeometry(R_TUBO * 1.03, R_TUBO * 1.03, 0.05, 32, 1, true, Math.PI * 0.55, Math.PI * 1.1);
  const et = new THREE.Mesh(etG, new THREE.MeshStandardMaterial({ map: ETIQUETA, roughness: 0.7 })); et.position.y = 0.06; et.renderOrder = 3; g.add(et);
  const verso = new THREE.Mesh(etG, new THREE.MeshStandardMaterial({ color: 0xf2f2ee, roughness: 0.8, side: THREE.BackSide })); verso.position.y = 0.06; verso.renderOrder = 3; g.add(verso);   // atrás: papel liso (sem texto espelhado)
  return { grupo: g, mat, set(sep, giro = 0) { mat.userData.u.sep.value = sep; mat.userData.u.giro.value = giro; } };
}
