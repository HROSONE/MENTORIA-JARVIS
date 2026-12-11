// Efeitos do Short "O que sobra de você": material que se desfaz (ruído 3D com borda de brasa), raio-X (fresnel azulado e transparente),
// poeira que sobe da parte que some (partículas determinísticas, função do tempo) e chuva.
import * as THREE from 'three';
import { mulberry32, clamp, lerp } from './util.js';

const NOISE = `
float hash13(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash13(i), hash13(i + vec3(1,0,0)), f.x), mix(hash13(i + vec3(0,1,0)), hash13(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(hash13(i + vec3(0,0,1)), hash13(i + vec3(1,0,1)), f.x), mix(hash13(i + vec3(0,1,1)), hash13(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm3(vec3 p){ return 0.55 * vnoise(p) + 0.3 * vnoise(p * 2.13 + 7.1) + 0.15 * vnoise(p * 4.7 + 3.3); }`;

/**
 * Prepara um material (Standard/Physical) para: dissolver (u.d 0..1), raio-X (u.x 0..1), brilho (u.brilho) e tingir/apodrecer (u.velho 0..1).
 * Devolve os uniforms; mexer em .value a cada quadro.
 */
export function preparar(mat, { cor = 0xff8a3c, escala = 22, borda = 0.07, rim = 0x8fc4ff, velhoCor = 0x2a2016, transparente = false } = {}) {
  const u = { uD: { value: 0 }, uX: { value: 0 }, uBrilho: { value: 0 }, uCor: { value: new THREE.Color(cor) }, uEsc: { value: escala },
    uBorda: { value: borda }, uRim: { value: new THREE.Color(rim) }, uVelho: { value: 0 }, uVelhoCor: { value: new THREE.Color(velhoCor) } };
  mat.transparent = transparente;
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPosObj;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPosObj = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vPosObj;
uniform float uD, uX, uBrilho, uEsc, uBorda, uVelho; uniform vec3 uCor, uRim, uVelhoCor;${NOISE}`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
float dissN = fbm3(vPosObj * uEsc);
float dissLim = uD * (1.0 + uBorda) - uBorda * 0.5;
if (uD > 0.0005 && dissN < dissLim) discard;
float dissBorda = (uD > 0.0005 && uD < 0.999) ? 1.0 - smoothstep(dissLim, dissLim + uBorda, dissN) : 0.0;`)
      .replace('#include <color_fragment>', `#include <color_fragment>
float manch = smoothstep(0.35, 0.75, fbm3(vPosObj * uEsc * 0.35 + 11.0));
diffuseColor.rgb = mix(diffuseColor.rgb, uVelhoCor * (0.6 + 0.6 * manch), clamp(uVelho * (0.55 + 0.6 * manch), 0.0, 1.0));`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
totalEmissiveRadiance += uCor * (dissBorda * 5.0 + uBrilho);`)
      .replace('#include <dithering_fragment>', `#include <dithering_fragment>
float fres = pow(1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.2);
gl_FragColor.rgb = mix(gl_FragColor.rgb, uRim * (0.10 + 1.25 * fres), uX * 0.85);
gl_FragColor.a *= mix(1.0, 0.035 + 0.55 * fres, uX);`);
  };
  mat.customProgramCacheKey = () => 'dissolver';
  mat.needsUpdate = true;
  return u;
}

// ---------------------------------------------------------------------------------------------------- poeira
let _texPo = null;
function texPo() {
  if (_texPo) return _texPo;
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.35, 'rgba(255,255,255,0.5)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64); _texPo = new THREE.CanvasTexture(c); return _texPo;
}
/**
 * Poeira que se solta de uma superfície: pontos sorteados nas malhas (mundo) quando a fonte é criada; cada grão nasce num instante
 * entre p0 e p1 do progresso, sobe devagar girando e apaga. atualizar(prog, tSeg) — prog 0..1 do sumiço, tSeg só para o tremular.
 */
export class Poeira {
  constructor(cena, malhas, { n = 600, cor = 0xffb070, tam = 0.012, sobe = 0.18, espalha = 0.05, vida = 0.35, semente = 3, aditivo = true, op = 0.9 } = {}) {
    const rnd = mulberry32(semente), pts = [], tmp = new THREE.Vector3();
    const fontes = malhas.filter(m => m.geometry?.attributes.position);
    for (let i = 0; i < n && fontes.length; i++) {
      const m = fontes[Math.floor(rnd() * fontes.length)], pa = m.geometry.attributes.position, k = Math.floor(rnd() * pa.count);
      if (m.isSkinnedMesh) { m.getVertexPosition(k, tmp); tmp.applyMatrix4(m.matrixWorld); } else tmp.fromBufferAttribute(pa, k).applyMatrix4(m.matrixWorld);
      pts.push({ p: tmp.clone(), nasce: rnd(), v: new THREE.Vector3((rnd() - 0.5) * espalha, sobe * (0.4 + rnd()), (rnd() - 0.5) * espalha), f: rnd() * 6.28, s: 0.5 + rnd() });
    }
    this.pts = pts; this.vida = vida;
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts.length * 3), 3));
    geo.setAttribute('alfa', new THREE.BufferAttribute(new Float32Array(pts.length), 1)); geo.setAttribute('tam', new THREE.BufferAttribute(new Float32Array(pts.length), 1));
    this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: aditivo ? THREE.AdditiveBlending : THREE.NormalBlending,
      uniforms: { uTex: { value: texPo() }, uCor: { value: new THREE.Color(cor) }, uTam: { value: tam }, uOp: { value: op }, uEsc: { value: 900 } },
      vertexShader: `attribute float alfa; attribute float tam; varying float vA; uniform float uTam, uEsc;
        void main(){ vA = alfa; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_PointSize = uEsc * uTam * tam / -mv.z; gl_Position = projectionMatrix * mv; }`,
      fragmentShader: `uniform sampler2D uTex; uniform vec3 uCor; uniform float uOp; varying float vA;
        void main(){ vec4 c = texture2D(uTex, gl_PointCoord); gl_FragColor = vec4(uCor, c.a * vA * uOp); }` });
    this.obj = new THREE.Points(geo, this.mat); this.obj.frustumCulled = false; this.obj.renderOrder = 20; cena.add(this.obj);
  }
  atualizar(prog, t = 0, escalaTela = 900) {
    const P = this.obj.geometry.attributes.position, A = this.obj.geometry.attributes.alfa, T = this.obj.geometry.attributes.tam;
    this.mat.uniforms.uEsc.value = escalaTela;
    let vivo = false;
    this.pts.forEach((g, i) => {
      const nasce = g.nasce * (1 - this.vida), idade = (prog - nasce) / this.vida;
      if (idade <= 0 || idade >= 1) { A.array[i] = 0; P.setXYZ(i, g.p.x, g.p.y, g.p.z); return; }
      vivo = true;
      const e = idade, w = Math.sin(t * 2 + g.f) * 0.01 * e;
      P.setXYZ(i, g.p.x + g.v.x * e + w, g.p.y + g.v.y * e, g.p.z + g.v.z * e + w);
      A.array[i] = Math.sin(Math.PI * Math.min(1, e * 1.4)) * (1 - e * 0.4); T.array[i] = g.s * (1 + e);
    });
    P.needsUpdate = A.needsUpdate = T.needsUpdate = true; this.obj.visible = vivo;
  }
}

// ---------------------------------------------------------------------------------------------------- chuva (riscos que caem; posição é função do tempo)
export class Chuva {
  constructor(cena, { n = 2200, caixa = [14, 9, 14], vel = 9, comp = 0.28, cor = 0xa9c4e8, op = 0.35, semente = 9 } = {}) {
    const r = mulberry32(semente); this.n = n; this.caixa = caixa; this.vel = vel; this.comp = comp;
    this.base = Array.from({ length: n }, () => [r(), r(), r(), 0.8 + 0.4 * r()]);
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 6), 3));
    this.obj = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: cor, transparent: true, opacity: op, depthWrite: false, fog: true }));
    this.obj.frustumCulled = false; cena.add(this.obj);
  }
  atualizar(t, centro, vento = 0.6) {
    const P = this.obj.geometry.attributes.position, [W, H, D] = this.caixa;
    this.base.forEach(([a, b, c, k], i) => {
      const y = centro.y + H * (0.5 - ((b + t * this.vel * k / H) % 1));
      const x = centro.x + (a - 0.5) * W + vento * (y - centro.y) * 0.08, z = centro.z + (c - 0.5) * D;
      P.setXYZ(2 * i, x, y, z); P.setXYZ(2 * i + 1, x - vento * 0.03, y - this.comp * k, z);
    });
    P.needsUpdate = true;
  }
}
