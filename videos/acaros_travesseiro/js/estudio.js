// ESTÚDIO de produto (metros): fundo infinito azul-claro, luz de softbox, e os objetos dos números:
// balança de precisão com 1 g de poeira, colchão cortado ao meio (camadas + ácaros como pontinhos), travesseiro velho cortado (enchimento + poeira).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex, normalDeAltura } from './motor.js';
import { mulberry32, clamp, lerp } from './util.js';
import { criarBalanca, criarMontePoeira } from './objetos.js';
import { criarTravesseiro, texRugas, texPano, AZUL } from './quarto.js';

const mat = (cor, r = 0.6, m = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: r, metalness: m, ...extra });

function fundoInfinito(cor = 0xa9c6e2) {
  const NX = 40, NV = 60, L = 10, R = 1.4, pos = [], idx = [];
  const prof = v => {                                                                        // v 0..1: chão (z 3 → 0), curva, parede (y 0 → 5)
    const c1 = 3, arco = Math.PI / 2 * R, c3 = 5, tot = c1 + arco + c3, s = v * tot;
    if (s < c1) return [3 - s, 0];
    if (s < c1 + arco) { const a = (s - c1) / R; return [-Math.sin(a) * R, R - Math.cos(a) * R]; }
    return [-R, R + (s - c1 - arco)];
  };
  for (let j = 0; j <= NV; j++) { const [z, y] = prof(j / NV); for (let i = 0; i <= NX; i++) pos.push((i / NX - 0.5) * L, y, z); }
  for (let j = 0; j < NV; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat(cor, 0.95)); m.receiveShadow = true; return m;
}

// ------------------------------------------------------------------------------------------------ colchão em corte
function texEspuma(sem = 2) {
  const R = mulberry32(sem);
  const cor = canvasTex(512, 512, g => {
    g.fillStyle = '#e8d9a8'; g.fillRect(0, 0, 512, 512);
    for (let k = 0; k < 2600; k++) { const x = R() * 512, y = R() * 512, r = 2 + R() * 7; g.fillStyle = `rgba(150,120,60,${0.15 + R() * 0.25})`; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); g.fillStyle = 'rgba(255,248,220,0.35)'; g.beginPath(); g.arc(x - r * 0.3, y - r * 0.3, r * 0.5, 0, Math.PI * 2); g.fill(); }
  }, { repete: true });
  return cor;
}
function texAcolchoado() {
  const alt = canvasTex(512, 512, g => {
    g.fillStyle = '#9a9a9a'; g.fillRect(0, 0, 512, 512);
    g.strokeStyle = '#303030'; g.lineWidth = 6;
    for (let k = -4; k < 8; k++) { g.beginPath(); g.moveTo(k * 128, 0); g.lineTo(k * 128 + 512, 512); g.stroke(); g.beginPath(); g.moveTo(k * 128 + 512, 0); g.lineTo(k * 128, 512); g.stroke(); }
    const gr = g.createRadialGradient(256, 256, 0, 256, 256, 90); gr.addColorStop(0, 'rgba(255,255,255,0.4)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  }, { repete: true, srgb: false });
  return normalDeAltura(alt, 3);
}
export function criarColchaoCorte() {
  const G = new THREE.Group(); G.name = 'colchaoCorte';
  const W = 1.4, D = 0.95, R = mulberry32(5);
  const capa = new THREE.MeshStandardMaterial({ color: 0xf4f4f0, roughness: 0.85, normalMap: texAcolchoado(), normalScale: new THREE.Vector2(0.8, 0.8) }); capa.normalMap.repeat.set(5, 4);
  const camadas = [[0.0, 0.025, mat(0x8d8f93, 0.9)], [0.025, 0.145, null], [0.145, 0.205, new THREE.MeshStandardMaterial({ map: texEspuma(), roughness: 0.95 })], [0.205, 0.255, capa]];
  for (const [y0, y1, m] of camadas) {
    if (!m) continue;
    const b = new THREE.Mesh(new RoundedBoxGeometry(W, y1 - y0, D, 2, 0.006), m); b.position.set(0, (y0 + y1) / 2, -D / 2); b.castShadow = b.receiveShadow = true; G.add(b);
  }
  // molas ensacadas: hélices de aço em bolsas de tecido (visíveis no corte)
  const helice = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 60 }, (_, i) => { const a = i / 59 * Math.PI * 2 * 5; return new THREE.Vector3(Math.cos(a) * 0.028, 0.006 + i / 59 * 0.108, Math.sin(a) * 0.028); })), 200, 0.0014, 6, false);
  const nx = 22, nz = 15, molas = new THREE.InstancedMesh(helice, mat(0xb7bcc2, 0.3, 1), nx * nz), bolsas = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.031, 0.031, 0.118, 16, 1), mat(0xe9e7e1, 0.95, 0, { transparent: true, opacity: 0.55 }), nx * nz);
  const M = new THREE.Matrix4(); let k = 0;
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++, k++) { const x = -W / 2 + 0.033 + i * 0.0635, z = -0.033 - j * 0.0635; M.makeTranslation(x, 0.025, z); molas.setMatrixAt(k, M); M.makeTranslation(x, 0.085, z); bolsas.setMatrixAt(k, M); }
  molas.castShadow = true; G.add(molas, bolsas);
  const fundoMolas = new THREE.Mesh(new THREE.BoxGeometry(W, 0.12, D - 0.002), mat(0x3a3a3a, 1)); fundoMolas.position.set(0, 0.085, -D / 2 - 0.004); G.add(fundoMolas);
  // ácaros: pontinhos claros concentrados na capa e na espuma de cima, que vão aparecendo
  const N = 16000, pos = new Float32Array(N * 3), ordem = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    const naFace = R() < 0.55, y = naFace ? lerp(0.15, 0.255, R() ** 0.6) : 0.256, x = (R() - 0.5) * W * 0.98, z = naFace ? 0.0015 : -R() * D;
    pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z; ordem[i] = R();
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('ordem', new THREE.BufferAttribute(ordem, 1));
  const pm = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uK: { value: 0 }, uTam: { value: 0.0032 }, uAlt: { value: 1920 } },
    vertexShader: 'attribute float ordem; uniform float uK; uniform float uTam; uniform float uAlt; varying float vA; void main(){ vA = step(ordem, uK); vec4 mv = modelViewMatrix * vec4(position,1.0); gl_PointSize = uTam * projectionMatrix[1][1] * uAlt * 0.5 / -mv.z; gl_Position = projectionMatrix * mv; }',
    fragmentShader: 'varying float vA; void main(){ vec2 d = gl_PointCoord - 0.5; float r = length(d); float a = smoothstep(0.5, 0.0, r); if (vA < 0.5) discard; gl_FragColor = vec4(vec3(1.0, 0.86, 0.58) * a * 0.75, 1.0); }',
  });
  const pts = new THREE.Points(g, pm); pts.frustumCulled = false; G.add(pts);
  return { grupo: G, pontos: pm };
}

// ------------------------------------------------------------------------------------------------ travesseiro velho cortado ao meio
function texEnchimento(sem = 4) {
  const R = mulberry32(sem);
  return canvasTex(1024, 512, g => {
    g.fillStyle = '#e9e4d6'; g.fillRect(0, 0, 1024, 512);
    for (let k = 0; k < 5000; k++) {                                                        // fibras de poliéster encaracoladas
      const x = R() * 1024, y = R() * 512, r = 3 + R() * 14; g.strokeStyle = `rgba(${R() < 0.5 ? '255,255,250' : '170,160,140'},${0.25 + R() * 0.35})`; g.lineWidth = 0.8 + R();
      g.beginPath(); g.arc(x, y, r, R() * 6.28, R() * 6.28 + 2 + R() * 3); g.stroke();
    }
    for (let k = 0; k < 1500; k++) {                                                        // poeira cinza-marrom (mais perto da face de cima, onde fica a cabeça)
      const y = 512 * Math.pow(R(), 1.8), x = R() * 1024, r = 1 + R() * 5;
      g.fillStyle = `rgba(${90 + R() * 40},${80 + R() * 30},${65 + R() * 25},${0.3 + R() * 0.5})`; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    }
    const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, 'rgba(120,100,70,0.45)'); gr.addColorStop(0.35, 'rgba(140,120,80,0.15)'); gr.addColorStop(1, 'rgba(140,120,80,0.05)');
    g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  });
}
export function criarTravesseiroCorte() {
  const t = criarTravesseiro({ velho: true, sem: 31 });
  const plano = new THREE.Plane(new THREE.Vector3(0, 0, -1), 0);                              // mantém z < 0 (metade de trás); o corte olha para +z
  t.mat.clippingPlanes = [plano]; t.mat.map.repeat.set(1, 1); t.mat.side = THREE.DoubleSide; t.mat.clipShadows = true;
  // tampa do corte: contorno da seção z = 0 do travesseiro
  const a = 0.66, b = 0.14, sp = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e), pts = [];
  for (let i = 0; i < 128; i++) {
    const th = i / 128 * Math.PI * 2, x = Math.cos(th), y = Math.sin(th);
    const fofo = 1 - Math.pow(Math.abs(sp(x, 0.45)), 6);
    pts.push(new THREE.Vector2(sp(x, 0.45) * a / 2 * 0.995, sp(y, 0.9) * b / 2 * (0.15 + 0.85 * Math.sqrt(clamp(fofo))) * 0.99));
  }
  const tampaG = new THREE.ShapeGeometry(new THREE.Shape(pts), 1);
  const uv = tampaG.attributes.uv, p = tampaG.attributes.position; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / a + 0.5, 1 - (p.getY(i) / b + 0.5));
  const tampa = new THREE.Mesh(tampaG, new THREE.MeshStandardMaterial({ map: texEnchimento(), roughness: 1, normalMap: texRugas(44, 80, 1.5), normalScale: new THREE.Vector2(1.2, 1.2) }));
  tampa.position.z = 0.0005; t.grupo.add(tampa);
  return { ...t, tampa, plano };
}

// ------------------------------------------------------------------------------------------------ o estúdio
export function construirEstudio(pai) {
  const G = new THREE.Group(); G.name = 'estudio'; pai.add(G);
  G.add(fundoInfinito());
  const chave = new THREE.DirectionalLight(0xfff4e8, 1.9); chave.position.set(-2.2, 3.2, 2.6); chave.castShadow = true;
  chave.shadow.mapSize.set(2048, 2048); Object.assign(chave.shadow.camera, { left: -1.5, right: 1.5, top: 1.5, bottom: -1.5, near: 0.5, far: 10 }); chave.shadow.bias = -0.0004; chave.shadow.normalBias = 0.01; chave.shadow.radius = 8;
  const pre = new THREE.DirectionalLight(0xdbe9ff, 0.55); pre.position.set(2.5, 1.5, 2);
  const rec = new THREE.DirectionalLight(0xffffff, 1.1); rec.position.set(0.5, 2.5, -3);
  const hemi = new THREE.HemisphereLight(0xffffff, 0x8a9cb0, 0.35);
  G.add(chave, chave.target, pre, rec, hemi);
  // balança com o grama de poeira
  const bal = criarBalanca(); bal.grupo.position.set(0, 0, 0); G.add(bal.grupo);
  const monte = criarMontePoeira(); monte.position.set(0, 0.035, 0.03); bal.grupo.add(monte);
  // colchão em corte
  const col = criarColchaoCorte(); col.grupo.position.set(0, 0, 0); G.add(col.grupo);
  // travesseiro velho em corte
  const tv = criarTravesseiroCorte(); tv.grupo.position.set(0, 0.07, 0); G.add(tv.grupo);
  const I = [chave.intensity, pre.intensity, rec.intensity, hemi.intensity];
  return { g: G, bal, monte, col, tv, chave, luz(k) { [chave, pre, rec, hemi].forEach((l, i) => { l.intensity = I[i] * k; }); } };
}
