// Água-viva irukandji (Carukia barnesi), em centímetros: sino quase cúbico e transparente (~2 cm de largura, 2,5 cm de altura),
// verrugas brancas de nematocistos no sino, 4 pedálias nos cantos e 1 tentáculo longo por pedália com aglomerados
// alternados grandes e pequenos ("pérolas"). Tudo é função do tempo: pulso do sino e balanço dos tentáculos.
import * as THREE from 'three';
import { mulberry32, clamp } from '../../core/util.js';
import { COR_NEVOA } from './oceano.js';

export const R = 1.0, H = 2.5;             // meia largura e altura do sino (cm)
export const L_TENT = 34;                   // comprimento visível dos tentáculos (cm)
export const PASSO_AGL = 0.55;              // distância entre aglomerados (cm)
const TAU = Math.PI * 2;

// material "gel": transparente, brilha na borda (fresnel) e faz reflexo do sol; aditivo, com névoa
export function matGel({ cor = 0x9fd6ff, borda = 0xdff6ff, base = 0.025, forca = 0.9, pot = 2.4, reflexo = 1, inst = false } = {}) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { uCor: { value: new THREE.Color(cor) }, uBorda: { value: new THREE.Color(borda) }, uBase: { value: base }, uForca: { value: forca }, uPot: { value: pot },
      uReflexo: { value: reflexo }, uLuz: { value: new THREE.Vector3(0, 1, 0) }, uNev: { value: COR_NEVOA }, uDens: { value: 0.0075 }, uBrilho: { value: 1 } },
    vertexShader: `varying vec3 vN; varying vec3 vV; varying float vZ;
      void main(){
        #ifdef USE_INSTANCING
          mat4 im = instanceMatrix;
        #else
          mat4 im = mat4(1.0);
        #endif
        vec4 mv = modelViewMatrix * im * vec4(position,1.);
        vN = normalize(normalMatrix * mat3(im) * normal); vV = normalize(-mv.xyz); vZ = -mv.z;
        gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 uCor,uBorda,uLuz,uNev; uniform float uBase,uForca,uPot,uReflexo,uDens,uBrilho; varying vec3 vN,vV; varying float vZ;
      void main(){
        vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n;
        float f = pow(1.0 - abs(dot(n, vV)), uPot);
        vec3 r = reflect(-uLuz, n); float s = pow(max(dot(r, vV), 0.0), 50.0) * uReflexo;
        vec3 c = (uCor * uBase + uBorda * f * uForca + vec3(1.0) * s) * uBrilho;
        float nv = exp(-pow(uDens * vZ, 2.0));
        gl_FragColor = vec4(c * nv, 1.0); }`,
  });
}

// pulso do sino: contração rápida (0,22 s) e relaxamento lento; período de 1 s (o vídeo de 24 s fecha em laço)
export function pulso(t) { const f = ((t % 1) + 1) % 1; return f < 0.22 ? Math.sin(f / 0.22 * Math.PI / 2) : Math.pow(1 - (f - 0.22) / 0.78, 2.2); }

// ponto da superfície do sino: a em [0,1] da borda (0) ao topo (1), phi ângulo, k escala (camada interna < 1)
const SQ = 3.6;
function quadrado(phi) { const c = Math.abs(Math.cos(phi)), s = Math.abs(Math.sin(phi)); return Math.pow(Math.pow(c, SQ) + Math.pow(s, SQ), -1 / SQ); }
export function pontoSino(a, phi, p, k = 1, alvo = new THREE.Vector3()) {
  const ang = a * Math.PI / 2, m = 3.2;
  let rr = R * Math.pow(Math.cos(ang), 2 / m), y = H * Math.pow(Math.sin(ang), 2 / m);
  rr *= 1 - 0.07 * Math.pow(1 - a, 6);                                   // borda dobra para dentro
  rr *= 1 - 0.15 * p * Math.pow(1 - y / H, 0.8);                         // contração
  y *= 1 + 0.05 * p;
  rr *= quadrado(phi) * k; y = y * k + (1 - k) * 0.05;
  return alvo.set(rr * Math.cos(phi), y, rr * Math.sin(phi));
}

export function criarIrukandji() {
  const g = new THREE.Group(); g.name = 'irukandji';
  const NA = 44, NP = 72;
  const mkSino = (k, mat) => {
    const geo = new THREE.BufferGeometry(), pos = new Float32Array((NA + 1) * (NP + 1) * 3), idx = [];
    for (let i = 0; i < NA; i++) for (let j = 0; j < NP; j++) { const a = i * (NP + 1) + j, b = a + NP + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setIndex(idx);
    const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; g.add(m);
    return { geo, pos, k };
  };
  const MAT = {
    sino: matGel({ base: 0.03, forca: 0.95, pot: 2.2 }),
    sinoIn: matGel({ cor: 0xa8e0ff, base: 0.015, forca: 0.45, pot: 2.8, reflexo: 0.4 }),
    estomago: matGel({ cor: 0xffd7b8, borda: 0xffe6cf, base: 0.05, forca: 0.55, pot: 2.0, reflexo: 0.3 }),
    pedalia: matGel({ base: 0.05, forca: 0.9, pot: 2.0 }),
    tent: matGel({ cor: 0xcfeaff, borda: 0xeaf8ff, base: 0.12, forca: 0.8, pot: 1.6, reflexo: 0.6 }),
    perola: matGel({ cor: 0xffffff, borda: 0xffffff, base: 0.42, forca: 0.9, pot: 1.5, reflexo: 1.4, inst: true }),
    verruga: matGel({ cor: 0xffffff, borda: 0xffffff, base: 0.28, forca: 0.5, pot: 1.4, reflexo: 0.6, inst: true }),
  };
  const sino = mkSino(1, MAT.sino), sinoIn = mkSino(0.9, MAT.sinoIn);
  // velário: aba fina na borda, virada para dentro
  const velario = new THREE.Mesh(new THREE.RingGeometry(0.55, 0.97, 72, 1), matGel({ base: 0.02, forca: 0.5, pot: 1.2, reflexo: 0.5 })); velario.rotation.x = Math.PI / 2; velario.position.y = 0.05; g.add(velario);
  MAT.velario = velario.material;

  // estômago (manúbrio) pendurado no centro do sino
  const est = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.26, 1.1, 20, 4, true), MAT.estomago); est.position.y = 1.35; g.add(est);
  const estB = new THREE.Mesh(new THREE.SphereGeometry(0.27, 20, 12), MAT.estomago); estB.scale.y = 0.6; estB.position.y = 0.8; g.add(estB);
  // 4 gônadas finas nas paredes internas
  for (let i = 0; i < 4; i++) { const go = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 1.1, 4, 10), MAT.estomago); const ph = i * TAU / 4; go.position.set(Math.cos(ph) * 0.62, 1.25, Math.sin(ph) * 0.62); go.rotation.set(Math.sin(ph) * 0.25, 0, -Math.cos(ph) * 0.25); g.add(go); }

  // verrugas de nematocistos espalhadas no sino
  const rnd = mulberry32(3), NV = 110, verr = [];
  while (verr.length < NV) { const a = 0.06 + rnd() * 0.84; if (rnd() < Math.cos(a * Math.PI / 2) + 0.15) verr.push({ a, phi: rnd() * TAU, s: 0.014 + rnd() * 0.02 }); }
  const verrM = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), MAT.verruga, NV); verrM.frustumCulled = false; g.add(verrM);

  // pedálias nos 4 cantos (lâminas achatadas inclinadas para fora)
  const ped = [];
  for (let i = 0; i < 4; i++) {
    const phi = Math.PI / 4 + i * TAU / 4;
    const m = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), MAT.pedalia); m.scale.set(0.055, 0.44, 0.2); g.add(m);
    ped.push({ phi, m, ponta: new THREE.Vector3() });
  }

  // tentáculos: tubo reconstruído a cada quadro + aglomerados instanciados
  const NS = 220, tent = [];
  const nAgl = Math.floor(L_TENT / PASSO_AGL);
  const aglM = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), MAT.perola, nAgl * 4); aglM.frustumCulled = false; g.add(aglM);
  for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.BufferGeometry(), MAT.tent); m.frustumCulled = false; g.add(m); tent.push(m); }

  const _v = new THREE.Vector3(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = new THREE.Vector3();
  // ponto do tentáculo i a s cm da pedália, em coordenadas locais do grupo
  function pontoTent(i, s, t, alvo = new THREE.Vector3()) {
    const p0 = ped[i].ponta, phi = ped[i].phi, amp = 0.045 * s * (1 - Math.exp(-s / 4));
    const w1 = TAU * 5 / 24, w2 = TAU * 4 / 24;
    const ox = Math.cos(phi) * 0.5 * Math.sqrt(s), oz = Math.sin(phi) * 0.5 * Math.sqrt(s);
    return alvo.set(p0.x + ox * 0.6 + Math.sin(0.32 * s - w1 * t + i * 1.7) * amp,
                    p0.y - s * (1 - 0.0025 * s),
                    p0.z + oz * 0.6 + Math.cos(0.27 * s - w2 * t + i * 2.3) * amp);
  }
  function tamAgl(j) { return j % 2 === 0 ? 0.075 : 0.045; }     // grande, pequeno, grande…

  const MATS = Object.values(MAT);
  let ultimoT = null;
  function atualizar(t, { luzVista, brilho = 1, densidade = 0.0075, tamTent = 1 } = {}) {
    for (const m of MATS) { if (luzVista) m.uniforms.uLuz.value.copy(luzVista); m.uniforms.uBrilho.value = brilho; m.uniforms.uDens.value = densidade; }
    const p = pulso(t);
    for (const S of [sino, sinoIn]) {
      let o = 0;
      for (let i = 0; i <= NA; i++) for (let j = 0; j <= NP; j++) { pontoSino(i / NA, j / NP * TAU, p, S.k, _v); S.pos[o++] = _v.x; S.pos[o++] = _v.y; S.pos[o++] = _v.z; }
      S.geo.attributes.position.needsUpdate = true; S.geo.computeVertexNormals();
    }
    est.scale.set(1 - 0.12 * p, 1, 1 - 0.12 * p); velario.scale.set(1 - 0.15 * p, 1 - 0.15 * p, 1);
    verr.forEach((v, i) => { pontoSino(v.a, v.phi, p, 1.01, _v); _m.makeScale(v.s, v.s, v.s).setPosition(_v); verrM.setMatrixAt(i, _m); });
    verrM.instanceMatrix.needsUpdate = true;
    for (const P of ped) {
      pontoSino(0.02, P.phi, p, 1, _v);
      const sw = 0.12 * p;
      P.m.position.set(_v.x * 1.02, _v.y - 0.3, _v.z * 1.02);
      P.m.rotation.set(0, -P.phi, 0); P.m.rotateZ(-0.18 - sw);
      P.ponta.set(_v.x * 1.06 + Math.cos(P.phi) * 0.1, _v.y - 0.68, _v.z * 1.06 + Math.sin(P.phi) * 0.1);
    }
    if (ultimoT !== t) {
      for (let i = 0; i < 4; i++) {
        const pts = []; for (let k = 0; k <= 60; k++) pts.push(pontoTent(i, (k / 60) * L_TENT * tamTent, t));
        const c = new THREE.CatmullRomCurve3(pts);
        tent[i].geometry.dispose(); tent[i].geometry = new THREE.TubeGeometry(c, NS, 0.018, 5, false);
      }
      let n = 0;
      for (let i = 0; i < 4; i++) for (let j = 0; j < nAgl; j++) {
        const s = (j + 1) * PASSO_AGL * tamTent; pontoTent(i, s, t, _v);
        const r = tamAgl(j) * (1 - 0.35 * s / L_TENT);
        _m.compose(_v, _q, _s.set(r, r * 0.7, r)); aglM.setMatrixAt(n++, _m);
      }
      aglM.instanceMatrix.needsUpdate = true;
      ultimoT = t;
    }
  }
  return { grupo: g, atualizar, pontoTent, tamAgl, MAT, ped };
}
