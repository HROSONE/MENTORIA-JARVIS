// Aviãozinho de brinquedo movido a cordão torcido: palito de balsa, bloco do nariz vermelho, hélice vermelha com gancho de arame,
// asa de espuma branca com a marca HRYZ, cauda vermelha e o cordão amarelo que já vem torcido (supermola). Metros; +x = frente, +y = cima.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex } from '../../../core/motor.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** pontos de fixação, no sistema do avião */
export const GANCHO_FRENTE = V(0.070, -0.009, 0), GANCHO_CAUDA = V(-0.195, -0.009, 0);
export const RAIO_HELICE = 0.072;

function texBalsa() {
  return canvasTex(512, 64, (g, w, h) => {
    g.fillStyle = '#cf9c5a'; g.fillRect(0, 0, w, h);
    let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 70; i++) { g.strokeStyle = `rgba(110,70,30,${0.10 + r() * 0.20})`; g.lineWidth = 0.6 + r() * 1.6; const y = r() * h; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + (r() - 0.5) * 5, w * 0.6, y + (r() - 0.5) * 5, w, y + (r() - 0.5) * 3); g.stroke(); }
  }, { repete: true });
}
function texAsa() {            // face de cima da asa: texto legível de trás para a frente (topo do texto aponta para o nariz)
  return canvasTex(1024, 512, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = '#1d4f91'; g.font = '900 250px Inter, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('HRYZ', w / 2, h * 0.42);
    g.fillStyle = '#d8312b'; g.fillRect(w * 0.14, h * 0.66, w * 0.72, 10);
    g.fillStyle = '#1d4f91'; g.font = '800 70px Inter, Arial'; g.fillText('ANIMATION', w / 2, h * 0.82);
  });
}
function geoPa(compr, c0, c1, passo0, passo1, seg = 8) {         // pá da hélice: eixo radial +y, corda no plano z (inclinada pelo passo)
  const pos = [], idx = [];
  for (let i = 0; i <= seg; i++) {
    const u = i / seg, r = 0.008 + u * (compr - 0.008), c = c0 + (c1 - c0) * u, b = passo0 + (passo1 - passo0) * u;
    for (const zc of [-c * 0.42, c * 0.58]) pos.push(zc * Math.sin(b) + 0.0008 * Math.sin(u * 3), r, zc * Math.cos(b));
  }
  for (let i = 0; i < seg; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

export function criarAviao() {
  const g = new THREE.Group(); g.name = 'aviao';
  const balsa = new THREE.MeshStandardMaterial({ color: 0xffffff, map: texBalsa(), roughness: 0.75 });
  const vermelho = new THREE.MeshStandardMaterial({ color: 0xd8312b, roughness: 0.38, metalness: 0 });
  const espuma = new THREE.MeshStandardMaterial({ color: 0xf6f7f4, roughness: 0.92 });
  const arame = new THREE.MeshStandardMaterial({ color: 0xc9ced4, metalness: 1, roughness: 0.25 });
  const add = (geo, mat, x, y, z) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
  // palito de balsa
  add(new THREE.BoxGeometry(0.300, 0.006, 0.008), balsa, -0.050, 0, 0);
  // bloco do nariz (plástico vermelho) com o eixo da hélice
  add(new RoundedBoxGeometry(0.036, 0.030, 0.018, 3, 0.004), vermelho, 0.098, -0.004, 0);
  add(new THREE.CylinderGeometry(0.0013, 0.0013, 0.075, 10).rotateZ(Math.PI / 2), arame, 0.105, -0.009, 0);
  // gancho de arame traseiro (cauda)
  const gancho = (x, y) => { const t = new THREE.Mesh(new THREE.TorusGeometry(0.0042, 0.0007, 8, 20, Math.PI * 1.55), arame); t.position.set(x, y, 0); t.rotation.set(0, Math.PI / 2, Math.PI * 0.2); t.castShadow = true; g.add(t); return t; };
  add(new THREE.CylinderGeometry(0.0011, 0.0011, 0.012, 8), arame, -0.1925, -0.0035, 0);
  gancho(-0.1975, -0.0095);
  // asa de espuma (contorno com pontas arredondadas), sobre dois pilares de balsa
  const sh = new THREE.Shape(); const hs = 0.17, ch = 0.045;
  sh.moveTo(-ch, -hs + 0.03); sh.quadraticCurveTo(-ch, -hs, -ch + 0.03, -hs); sh.lineTo(ch - 0.03, -hs); sh.quadraticCurveTo(ch, -hs, ch, -hs + 0.03);
  sh.lineTo(ch, hs - 0.03); sh.quadraticCurveTo(ch, hs, ch - 0.03, hs); sh.lineTo(-ch + 0.03, hs); sh.quadraticCurveTo(-ch, hs, -ch, hs - 0.03); sh.closePath();
  const asaGeo = new THREE.ExtrudeGeometry(sh, { depth: 0.003, bevelEnabled: true, bevelThickness: 0.0006, bevelSize: 0.0006, bevelSegments: 1, curveSegments: 6 });
  asaGeo.rotateX(-Math.PI / 2);                                    // shape (x=corda, y=envergadura) → (x=corda, z=envergadura), espessura em +y
  const asa = add(asaGeo, espuma, 0.012, 0.0125, 0); asa.name = 'asa';
  add(new THREE.BoxGeometry(0.010, 0.008, 0.005), balsa, 0.040, 0.0075, 0); add(new THREE.BoxGeometry(0.010, 0.008, 0.005), balsa, -0.020, 0.0075, 0);
  // marca HRYZ na face de cima da asa (lida de trás para a frente, nunca espelhada)
  const decal = new THREE.Mesh(new THREE.PlaneGeometry(0.175, 0.078), new THREE.MeshBasicMaterial({ map: texAsa(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  decal.matrixAutoUpdate = false; decal.matrix.makeBasis(V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)).setPosition(0.012, 0.0163, 0); g.add(decal);
  // cauda: estabilizador e deriva vermelhos
  add(new THREE.BoxGeometry(0.036, 0.0025, 0.130), vermelho, -0.183, 0.0035, 0);
  add(new THREE.BoxGeometry(0.036, 0.040, 0.0025), vermelho, -0.186, 0.022, 0);
  // hélice
  const helice = new THREE.Group(); helice.position.set(0.1355, -0.009, 0); g.add(helice);
  const matPa = new THREE.MeshStandardMaterial({ color: 0xd8312b, roughness: 0.4, side: THREE.DoubleSide, transparent: true });
  const paGeo = geoPa(RAIO_HELICE, 0.020, 0.011, 0.62, 0.22);
  const pa1 = new THREE.Mesh(paGeo, matPa), pa2 = new THREE.Mesh(paGeo, matPa); pa2.rotation.x = Math.PI; pa1.castShadow = pa2.castShadow = true; helice.add(pa1, pa2);
  const cubo = new THREE.Mesh(new THREE.CylinderGeometry(0.0055, 0.0075, 0.012, 20).rotateZ(Math.PI / 2), vermelho); cubo.position.x = 0.004; cubo.castShadow = true; helice.add(cubo);
  const ponta = new THREE.Mesh(new THREE.SphereGeometry(0.0055, 16, 10), vermelho); ponta.scale.x = 0.9; ponta.position.x = 0.010; helice.add(ponta);
  const matDisco = new THREE.MeshBasicMaterial({ color: 0xff8a7a, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
  const disco = new THREE.Mesh(new THREE.CircleGeometry(RAIO_HELICE, 48).rotateY(Math.PI / 2), matDisco); disco.position.x = 0.002; helice.add(disco);
  // gancho de arame atrás do bloco (gira com a hélice): um S pequeno
  const gh = new THREE.Group(); gh.position.set(-0.066, 0, 0); helice.add(gh);
  const sFio = new THREE.Mesh(new THREE.TorusGeometry(0.0038, 0.0007, 8, 20, Math.PI * 1.5), arame); sFio.rotation.y = Math.PI / 2; sFio.position.y = 0.0035; gh.add(sFio);
  const haste = new THREE.Mesh(new THREE.CylinderGeometry(0.0010, 0.0010, 0.012, 8).rotateZ(Math.PI / 2), arame); haste.position.x = 0.006; gh.add(haste);

  /** estado da hélice: ângulo (rad) e rotações por segundo (controla o borrão) */
  function helicePose(ang, rps) {
    helice.rotation.x = ang;
    const r = sstep(6, 15, rps);
    matDisco.opacity = 0.22 * r; matPa.opacity = 1 - 0.7 * r; matPa.depthWrite = r < 0.1;
  }
  helicePose(0, 0);
  return { grupo: g, helice, helicePose, asa };
}

/** Cordão amarelo torcido (supermola): tubo que enrola em hélice ao longo de uma espinha. `atualizar` refaz a malha a cada quadro. */
export function criarCordao({ N = 170, R = 8, raio = 0.0029 } = {}) {
  const grupo = new THREE.Group(); grupo.name = 'cordao';
  const tex = canvasTex(64, 64, (c, w, h) => { c.fillStyle = '#f7c62f'; c.fillRect(0, 0, w, h); c.strokeStyle = '#c9961a'; c.lineWidth = 7; for (let k = -1; k < 3; k++) { c.beginPath(); c.moveTo(-8, h * (k + 0.5) / 2 + 12); c.lineTo(w + 8, h * (k + 0.5) / 2 - 12); c.stroke(); } }, { repete: true });
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, map: tex, roughness: 0.55 });
  const geo = new THREE.BufferGeometry();
  const P = new Float32Array((N + 1) * (R + 1) * 3), Nn = new Float32Array((N + 1) * (R + 1) * 3), UV = new Float32Array((N + 1) * (R + 1) * 2), IDX = [];
  for (let i = 0; i <= N; i++) for (let j = 0; j <= R; j++) { UV[(i * (R + 1) + j) * 2] = j / R; UV[(i * (R + 1) + j) * 2 + 1] = i / N * 14; }
  for (let i = 0; i < N; i++) for (let j = 0; j < R; j++) { const a = i * (R + 1) + j, b = a + 1, c = a + R + 1, d = c + 1; IDX.push(a, c, b, b, c, d); }
  geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(Nn, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(UV, 2)); geo.setIndex(IDX);
  const malha = new THREE.Mesh(geo, mat); malha.frustumCulled = false; malha.castShadow = true; grupo.add(malha);
  const arame = new THREE.MeshStandardMaterial({ color: 0xc9ced4, metalness: 1, roughness: 0.25 });
  const aro = () => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.0052, 0.0007, 8, 20), arame); m.castShadow = true; grupo.add(m); return m; };
  const aroI = aro(), aroF = aro();
  // arrays de trabalho
  const L = new Float32Array(N + 1), B = [], T = [], Nf = [], Bf = [], C = [];
  for (let i = 0; i <= N; i++) { B.push(V()); T.push(V()); Nf.push(V()); Bf.push(V()); C.push(V()); }
  const tmp = V(), tmp2 = V();
  function ampola(sMetros) { return 0; }
  /**
   * sp: pontos da espinha (THREE.Vector3[], ≥2). rh: raio da hélice (m) ou f(s01); passo: comprimento de uma volta (m);
   * fase: deslocamento (rad); nos: [{ s (0..1), amp }] amassados (raio da hélice e do tubo crescem perto deles).
   */
  function atualizar(sp, { rh = 0.005, passo = 0.016, fase = 0, nos = [], raioMult = 1 } = {}) {
    // reamostra por comprimento de arco
    const acum = [0]; for (let i = 1; i < sp.length; i++) acum.push(acum[i - 1] + sp[i].distanceTo(sp[i - 1]));
    const total = acum[acum.length - 1] || 1e-6; let k = 0;
    for (let i = 0; i <= N; i++) { const s = i / N * total; while (k < sp.length - 2 && acum[k + 1] < s) k++; const f = (s - acum[k]) / Math.max(1e-9, acum[k + 1] - acum[k]); B[i].copy(sp[k]).lerp(sp[k + 1], Math.min(1, Math.max(0, f))); L[i] = s; }
    const tang = (arr, out) => { for (let i = 0; i <= N; i++) { const a = arr[Math.max(0, i - 1)], b = arr[Math.min(N, i + 1)]; out[i].copy(b).sub(a).normalize(); } };
    const quadros = (pts, Tt, Nq, Bq) => {
      tang(pts, Tt);
      const ref = Math.abs(Tt[0].y) < 0.9 ? V(0, 1, 0) : V(1, 0, 0);
      Nq[0].copy(ref).addScaledVector(Tt[0], -ref.dot(Tt[0])).normalize(); Bq[0].crossVectors(Tt[0], Nq[0]);
      for (let i = 1; i <= N; i++) { Nq[i].copy(Nq[i - 1]).addScaledVector(Tt[i], -Nq[i - 1].dot(Tt[i])).normalize(); Bq[i].crossVectors(Tt[i], Nq[i]); }
    };
    quadros(B, T, Nf, Bf);
    for (let i = 0; i <= N; i++) {
      const s01 = L[i] / total; let kn = 0;
      for (const n of nos) kn += n.amp * Math.exp(-(((s01 - n.s) / 0.035) ** 2));
      const r = (typeof rh === 'function' ? rh(s01) : rh) * (1 + kn), ph = L[i] / passo * Math.PI * 2 + fase;
      C[i].copy(B[i]).addScaledVector(Nf[i], r * Math.cos(ph)).addScaledVector(Bf[i], r * Math.sin(ph));
    }
    const T2 = [], N2 = [], B2 = []; for (let i = 0; i <= N; i++) { T2.push(V()); N2.push(V()); B2.push(V()); }
    quadros(C, T2, N2, B2);
    for (let i = 0; i <= N; i++) {
      const s01 = L[i] / total; let kn = 0; for (const n of nos) kn += n.amp * Math.exp(-(((s01 - n.s) / 0.035) ** 2));
      const rr = raio * raioMult * (1 + 0.25 * kn) * (i === 0 || i === N ? 0.85 : 1);
      for (let j = 0; j <= R; j++) {
        const a = j / R * Math.PI * 2, nx = Math.cos(a), ny = Math.sin(a), o = (i * (R + 1) + j) * 3;
        tmp.copy(N2[i]).multiplyScalar(nx).addScaledVector(B2[i], ny);
        P[o] = C[i].x + tmp.x * rr; P[o + 1] = C[i].y + tmp.y * rr; P[o + 2] = C[i].z + tmp.z * rr; Nn[o] = tmp.x; Nn[o + 1] = tmp.y; Nn[o + 2] = tmp.z;
      }
    }
    geo.attributes.position.needsUpdate = true; geo.attributes.normal.needsUpdate = true;
    // argolas de arame nas pontas (perpendiculares ao cordão)
    for (const [a, i, d] of [[aroI, 0, 1], [aroF, N, -1]]) {
      a.position.copy(C[i]).addScaledVector(T2[i], -d * 0.004); tmp2.copy(a.position).add(T2[i]); a.lookAt(tmp2);
    }
    return total;
  }
  return { grupo, atualizar, malha };
}
