// O MUNDO MICRO da fronha (unidade = 1 mm): tecido de algodão em tela (percal 200 fios: um fio a cada 0,254 mm), fios torcidos com
// fibras, fiapos soltos, escamas de pele morta (placas finas de células achatadas), bolinhas de fezes de ácaro (10 a 40 µm), um fio de
// cabelo humano (0,07 mm, referência de tamanho) e poeira. chao(x, z) dá a altura da superfície do tecido para os pés dos ácaros.
import * as THREE from 'three';
import { canvasTex, normalDeAltura } from './motor.js';
import { clamp, lerp, mulberry32 } from './util.js';

export const PASSO = 0.254;              // distância entre fios (mm)
const A = 0.042, LW = 0.118, HH = 0.058; // ondulação (sobe e desce), meia-largura e meia-altura do fio achatado
export const MEIO = 2.3;                 // meio lado do retalho com geometria (mm); fora dele, um plano com a mesma trama em textura

const yUrd = (x, j) => A * Math.cos(Math.PI * x / PASSO + j * Math.PI);    // urdidura j (corre em x, em z = j·PASSO)
const yTra = (z, i) => -A * Math.cos(Math.PI * z / PASSO + i * Math.PI);   // trama i (corre em z, em x = i·PASSO)
/** altura do topo do tecido no ponto (x, z) */
export function chao(x, z) {
  const j = Math.round(z / PASSO), i = Math.round(x / PASSO);
  let h = -A - HH;
  const dz = (z - j * PASSO) / LW; if (Math.abs(dz) < 1) h = Math.max(h, yUrd(x, j) + HH * Math.sqrt(1 - dz * dz));
  const dx = (x - i * PASSO) / LW; if (Math.abs(dx) < 1) h = Math.max(h, yTra(z, i) + HH * Math.sqrt(1 - dx * dx));
  return h;
}
/** chão suavizado (para o corpo dos bichos não pular entre os fios) */
export function chaoMedio(x, z) { return 0.5 * chao(x, z) + 0.125 * (chao(x + 0.1, z) + chao(x - 0.1, z) + chao(x, z + 0.1) + chao(x, z - 0.1)); }

// ------------------------------------------------------------------------------------------------ texturas do fio (fibras torcidas)
function texFio(cor, sem = 1) {
  const R = mulberry32(sem), W = 512, H = 512;
  const c = new THREE.Color(cor);
  const corT = canvasTex(W, H, g => {
    g.fillStyle = `rgb(${c.r * 255 | 0},${c.g * 255 | 0},${c.b * 255 | 0})`; g.fillRect(0, 0, W, H);
    for (let k = 0; k < 900; k++) {                                                    // fibras na diagonal (torção em Z)
      const y0 = R() * H * 2 - H * 0.5, l = 0.75 + R() * 0.5, br = R();
      g.strokeStyle = br < 0.5 ? `rgba(255,255,255,${0.05 + R() * 0.12})` : `rgba(20,40,70,${0.04 + R() * 0.10})`;
      g.lineWidth = 1 + R() * 3; g.beginPath();
      for (let s = 0; s <= 12; s++) { const x = s / 12 * W; const y = y0 - x * 0.55 * l + Math.sin(s * 0.9 + k) * 3; s ? g.lineTo(x, y) : g.moveTo(x, y); }
      g.stroke();
      // repete deslocado por H (para costurar em v)
      g.beginPath(); for (let s = 0; s <= 12; s++) { const x = s / 12 * W; const y = y0 - x * 0.55 * l + Math.sin(s * 0.9 + k) * 3 + H; s ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
      g.beginPath(); for (let s = 0; s <= 12; s++) { const x = s / 12 * W; const y = y0 - x * 0.55 * l + Math.sin(s * 0.9 + k) * 3 - H; s ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    }
  }, { repete: true });
  const alt = canvasTex(256, 256, g => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, 256, 256);
    for (let k = 0; k < 260; k++) {
      const y0 = R() * 512 - 128; const v = R() < 0.5 ? 200 : 40;
      g.strokeStyle = `rgba(${v},${v},${v},0.5)`; g.lineWidth = 2 + R() * 3;
      for (const off of [-256, 0, 256]) { g.beginPath(); g.moveTo(0, y0 + off); g.lineTo(256, y0 + off - 256 * 0.55); g.stroke(); }
    }
  }, { repete: true, srgb: false });
  return { cor: corT, normal: normalDeAltura(alt, 3.5) };
}

// ------------------------------------------------------------------------------------------------ tecido
/** fio achatado ao longo de um eixo; eixo 'x' (urdidura j) ou 'z' (trama i) */
function geoFio(eixo, idx, de, ate, passoL = 0.012, R = 14) {
  const N = Math.ceil((ate - de) / passoL), pos = [], uv = [], ind = [];
  for (let k = 0; k <= N; k++) {
    const l = de + (ate - de) * k / N;
    const yc = eixo === 'x' ? yUrd(l, idx) : yTra(l, idx);
    const dy = (eixo === 'x' ? yUrd(l + 0.001, idx) : yTra(l + 0.001, idx)) - yc;   // inclinação: a seção fica perpendicular ao fio
    const incl = Math.atan2(dy, 0.001);
    const aperto = 1 - 0.10 * Math.abs(Math.cos(Math.PI * l / PASSO));               // fio mais apertado onde cruza
    for (let j = 0; j <= R; j++) {
      const a = j / R * Math.PI * 2, s = Math.cos(a) * LW * aperto, h = Math.sin(a) * HH;
      const dl = -h * Math.sin(incl), dh = h * Math.cos(incl);
      if (eixo === 'x') pos.push(l + dl, yc + dh, idx * PASSO + s); else pos.push(idx * PASSO + s, yc + dh, l + dl);
      uv.push(l / 0.30, j / R);
    }
  }
  for (let k = 0; k < N; k++) for (let j = 0; j < R; j++) { const a = k * (R + 1) + j, b = a + 1, c = a + R + 1, d = c + 1; ind.push(a, b, c, b, d, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ind); g.computeVertexNormals();
  return g;
}
function juntar(geos) {
  let nv = 0, ni = 0; for (const g of geos) { nv += g.attributes.position.count; ni += g.index.count; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), ind = new Uint32Array(ni);
  let ov = 0, oi = 0;
  for (const g of geos) {
    pos.set(g.attributes.position.array, ov * 3); nor.set(g.attributes.normal.array, ov * 3); uv.set(g.attributes.uv.array, ov * 2);
    const I = g.index.array; for (let k = 0; k < I.length; k++) ind[oi + k] = I[k] + ov;
    ov += g.attributes.position.count; oi += I.length; g.dispose();
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(ind, 1));
  return g;
}

/** textura da trama vista de longe (para o plano além do retalho) */
function texTramaLonge(cor) {
  const W = 512, c = new THREE.Color(cor);
  const alt = canvasTex(W, W, g => {
    const im = g.createImageData(W, W);
    for (let y = 0; y < W; y++) for (let x = 0; x < W; x++) {
      const X = x / W * 4 * PASSO, Z = y / W * 4 * PASSO;                              // 4 fios por repetição
      const h = (chao(X, Z) + A + HH) / (2 * A + 2 * HH), v = clamp(h) * 255 | 0, i = (y * W + x) * 4;
      im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  }, { repete: true, srgb: false });
  const corT = canvasTex(W, W, g => {
    const d = alt.image.getContext('2d').getImageData(0, 0, W, W).data, im = g.createImageData(W, W);
    for (let k = 0; k < W * W; k++) { const h = d[k * 4] / 255, s = 0.55 + 0.45 * h; im.data[k * 4] = c.r * 255 * s; im.data[k * 4 + 1] = c.g * 255 * s; im.data[k * 4 + 2] = c.b * 255 * s; im.data[k * 4 + 3] = 255; }
    g.putImageData(im, 0, 0);
  }, { repete: true });
  return { cor: corT, normal: normalDeAltura(alt, 6) };
}

export function criarTecido({ cor = 0xc2dbf2, semente = 2 } = {}) {
  const G = new THREE.Group(); G.name = 'tecido';
  const tx = texFio(cor, semente);
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, map: tx.cor, normalMap: tx.normal, normalScale: new THREE.Vector2(0.9, 0.9), roughness: 0.82, metalness: 0 });
  mat.onBeforeCompile = sh => {                                                              // brilho difuso de fibra (luz atravessa as bordas)
    sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `
      float frF = pow(1.0 - clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0), 2.5);
      outgoingLight += diffuseColor.rgb * frF * 0.22;
      #include <opaque_fragment>`);
  };
  const n = Math.ceil(MEIO / PASSO), geos = [];
  for (let k = -n; k <= n; k++) { geos.push(geoFio('x', k, -MEIO, MEIO)); geos.push(geoFio('z', k, -MEIO, MEIO)); }
  const malha = new THREE.Mesh(juntar(geos), mat); malha.castShadow = malha.receiveShadow = true; G.add(malha);
  // plano de longe com a mesma trama (fica um pouco abaixo, para não brigar com os fios de perto)
  const tl = texTramaLonge(cor); for (const t of [tl.cor, tl.normal]) t.repeat.set(200 / (4 * PASSO), 200 / (4 * PASSO));
  const longe = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ map: tl.cor, normalMap: tl.normal, roughness: 0.85 }));
  longe.rotation.x = -Math.PI / 2; longe.position.y = -A * 0.6; longe.receiveShadow = true; G.add(longe);
  // recorta o plano onde há geometria: um buraco não é preciso, pois os fios ficam por cima; só um tom de sombra embaixo
  return { grupo: G, mat, longe };
}

// ------------------------------------------------------------------------------------------------ fiapos (fibras soltas de algodão)
export function criarFiapos(n = 260, { cor = 0xc2dbf2, semente = 4, raio = MEIO * 0.95 } = {}) {
  const R = mulberry32(semente), geos = [];
  for (let k = 0; k < n; k++) {
    const x0 = (R() * 2 - 1) * raio, z0 = (R() * 2 - 1) * raio, y0 = chao(x0, z0) - 0.01;
    if (Math.abs(x0) < 0.45 && z0 > -1.4 && z0 < 0.7) { R(); R(); continue; }                // corredor do herói (quadro 0) limpo
    const L = lerp(0.12, 0.9, R() ** 1.6), pts = [new THREE.Vector3(x0, y0, z0)];
    let dir = new THREE.Vector3(R() - 0.5, 0.15 + R() * 0.5, R() - 0.5).normalize();
    const nseg = 10;
    for (let s = 1; s <= nseg; s++) {
      dir.add(new THREE.Vector3((R() - 0.5) * 0.7, (R() - 0.65) * 0.35, (R() - 0.5) * 0.7)).normalize();
      const p = pts[s - 1].clone().addScaledVector(dir, L / nseg);
      p.y = Math.max(p.y, chao(p.x, p.z) + 0.004);                                           // deita sobre o tecido sem atravessar
      pts.push(p);
    }
    const tubo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 28, lerp(0.0025, 0.0045, R()), 5, false);
    geos.push(tubo);
  }
  const g = juntar(geos.map(t => { if (!t.index) t = t.toNonIndexed(); return t; }));
  const c = new THREE.Color(cor).lerp(new THREE.Color(0xffffff), 0.25);
  const mat = new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 });
  const m = new THREE.Mesh(g, mat); m.castShadow = true; m.receiveShadow = true; return m;
}

// ------------------------------------------------------------------------------------------------ escamas de pele morta (corneócitos)
function texPele(sem = 9) {
  const R = mulberry32(sem), W = 512, pts = Array.from({ length: 70 }, () => [R() * W, R() * W]);
  const d2 = (x, y, p) => { let dx = Math.abs(x - p[0]), dy = Math.abs(y - p[1]); dx = Math.min(dx, W - dx); dy = Math.min(dy, W - dy); return dx * dx + dy * dy; };
  const alt = canvasTex(W, W, g => {
    const im = g.createImageData(W, W);
    for (let y = 0; y < W; y++) for (let x = 0; x < W; x++) {
      let a = 1e9, b = 1e9; for (const p of pts) { const d = d2(x, y, p); if (d < a) { b = a; a = d; } else if (d < b) b = d; }
      const borda = clamp((Math.sqrt(b) - Math.sqrt(a)) / 5), v = (120 + 110 * borda) | 0, i = (y * W + x) * 4;
      im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  }, { repete: true, srgb: false });
  const cor = canvasTex(W, W, g => {
    const d = alt.image.getContext('2d').getImageData(0, 0, W, W).data, im = g.createImageData(W, W);
    for (let k = 0; k < W * W; k++) { const h = d[k * 4] / 255, s = 0.82 + 0.18 * h; im.data[k * 4] = 240 * s; im.data[k * 4 + 1] = 228 * s; im.data[k * 4 + 2] = 205 * s; im.data[k * 4 + 3] = 255; }
    g.putImageData(im, 0, 0);
  }, { repete: true });
  return { cor, normal: normalDeAltura(alt, 2.5) };
}
function geoEscama(R) {
  const pts = [], N = 11; for (let k = 0; k < N; k++) { const a = k / N * Math.PI * 2, r = 0.65 + R() * 0.45; pts.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r * lerp(0.6, 1, R()))); }
  const forma = new THREE.Shape(new THREE.SplineCurve([...pts, pts[0]]).getPoints(48));
  const g = new THREE.ShapeGeometry(forma, 6); g.rotateX(-Math.PI / 2);
  // subdivide (para poder curvar) com uma grade de pontos interna: simples, curva os vértices existentes
  const p = g.attributes.position, uv = g.attributes.uv, cx = (R() - 0.5) * 0.5, cz = (R() - 0.5) * 0.5, k1 = lerp(0.12, 0.35, R()), k2 = lerp(-0.1, 0.2, R());
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, k1 * (x - cx) ** 2 + k2 * (z - cz) ** 2); uv.setXY(i, x * 0.35 + 0.5, z * 0.35 + 0.5); }
  g.computeVertexNormals(); return g;
}
/** n escamas instanciadas (4 formas); setar(i, pos, giro, tamanho, inclinação) */
export function criarEscamas(n = 80, semente = 11) {
  const R = mulberry32(semente), tx = texPele(semente);
  const mat = new THREE.MeshStandardMaterial({ map: tx.cor, normalMap: tx.normal, normalScale: new THREE.Vector2(0.8, 0.8), roughness: 0.55, side: THREE.DoubleSide, transparent: true, opacity: 0.9, depthWrite: true });
  mat.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `outgoingLight += diffuseColor.rgb * 0.10;\n#include <opaque_fragment>`); };
  const G = new THREE.Group(), formas = [];
  for (let f = 0; f < 4; f++) { const m = new THREE.InstancedMesh(geoEscama(R), mat, n); m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; m.count = 0; G.add(m); formas.push(m); }
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(), Z = new THREE.Matrix4().makeScale(0, 0, 0);
  for (const m of formas) { m.count = n; for (let i = 0; i < n; i++) m.setMatrixAt(i, Z); }
  return {
    grupo: G, mat,
    setar(i, pos, giro = 0, tam = 0.1, incl = [0, 0]) {
      const m = formas[i % 4], k = Math.floor(i / 4);
      if (!pos || tam <= 0) { m.setMatrixAt(k, Z); return; }
      E.set(incl[0], giro, incl[1]); Q.setFromEuler(E); M.compose(pos, Q, S.setScalar(tam)); m.setMatrixAt(k, M);
    },
    pronto() { for (const m of formas) m.instanceMatrix.needsUpdate = true; },
  };
}

// ------------------------------------------------------------------------------------------------ bolinhas de fezes (10 a 40 µm, marrons, com película brilhante)
export function criarBolinhas(n = 400, semente = 13) {
  const g = new THREE.SphereGeometry(1, 16, 12), p = g.attributes.position, R = mulberry32(semente);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const k = 1 + 0.06 * Math.sin(x * 5 + y * 3) + 0.04 * Math.sin(z * 7); p.setXYZ(i, x * k * 1.15, y * k * 0.92, z * k); }
  g.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ color: 0x7a5330, roughness: 0.3, metalness: 0.0 });
  const m = new THREE.InstancedMesh(g, mat, n); m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true;
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(), Z = new THREE.Matrix4().makeScale(0, 0, 0);
  const cores = []; for (let i = 0; i < n; i++) { const v = R(); m.setColorAt(i, new THREE.Color().setRGB(lerp(0.75, 1.15, v), lerp(0.7, 1.1, v), lerp(0.65, 1.0, v))); m.setMatrixAt(i, Z); cores.push(v); }
  return {
    malha: m, mat,
    setar(i, pos, r = 0.015, giro = 0) { if (!pos || r <= 0) { m.setMatrixAt(i, Z); return; } E.set(giro, giro * 1.7, 0); Q.setFromEuler(E); M.compose(pos, Q, S.setScalar(r)); m.setMatrixAt(i, M); },
    pronto() { m.instanceMatrix.needsUpdate = true; },
  };
}

// ------------------------------------------------------------------------------------------------ fio de cabelo humano (0,07 mm de diâmetro) atravessando o tecido
export function criarCabelo(pts, raio = 0.035) {
  const curva = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
  const g = new THREE.TubeGeometry(curva, 200, raio, 16, false);
  const cut = canvasTex(256, 64, gg => { gg.fillStyle = '#3a2618'; gg.fillRect(0, 0, 256, 64); for (let x = 0; x < 256; x += 9) { gg.strokeStyle = 'rgba(0,0,0,0.35)'; gg.lineWidth = 1.5; gg.beginPath(); gg.moveTo(x, 0); gg.bezierCurveTo(x + 4, 20, x - 3, 44, x + 2, 64); gg.stroke(); } }, { repete: true });
  cut.repeat.set(curva.getLength() / 0.05, 1);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: cut, roughness: 0.28, metalness: 0.05 }));
  m.castShadow = m.receiveShadow = true; return m;
}

/** poeira no ar (pontinhos que flutuam desfocados), para dar profundidade aos planos macro */
export function criarPoeiraAr(n = 300, caixa = [6, 3, 6], semente = 21) {
  const R = mulberry32(semente), pos = new Float32Array(n * 3), base = [];
  for (let i = 0; i < n; i++) base.push([(R() - 0.5) * caixa[0], R() * caixa[1] + 0.1, (R() - 0.5) * caixa[2], R() * 6.28, lerp(0.3, 1, R())]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({ color: 0xfff2dc, size: 0.018, sizeAttenuation: true, transparent: true, opacity: 0.6, depthWrite: false });
  const pts = new THREE.Points(g, mat); pts.frustumCulled = false;
  return {
    pontos: pts,
    atualizar(t) { for (let i = 0; i < n; i++) { const [x, y, z, f, v] = base[i]; pos[i * 3] = x + Math.sin(t * 0.3 * v + f) * 0.15; pos[i * 3 + 1] = y + Math.sin(t * 0.21 * v + f * 2) * 0.1; pos[i * 3 + 2] = z + Math.cos(t * 0.25 * v + f) * 0.15; } g.attributes.position.needsUpdate = true; },
  };
}

// ------------------------------------------------------------------------------------------------ mucosa do nariz (mm): tecido rosado e molhado, com vasinhos; incha e avermelha
function texMucosa(sem = 5) {
  const R = mulberry32(sem), W = 1024;
  const cor = canvasTex(W, W, g => {
    g.fillStyle = '#d99a94'; g.fillRect(0, 0, W, W);
    for (let k = 0; k < 600; k++) { const x = R() * W, y = R() * W, r = 10 + R() * 40, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${R() < 0.5 ? '240,180,170' : '190,110,105'},0.35)`); gr.addColorStop(1, 'rgba(200,120,110,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    for (let k = 0; k < 70; k++) {                                                              // vasinhos ramificados
      let x = R() * W, y = R() * W, a = R() * 6.28, w = 2.5 + R() * 3;
      for (let s = 0; s < 40; s++) { const nx = x + Math.cos(a) * 9, ny = y + Math.sin(a) * 9; g.strokeStyle = `rgba(150,30,40,${0.35 + R() * 0.2})`; g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(nx, ny); g.stroke(); x = nx; y = ny; a += (R() - 0.5) * 0.6; w *= 0.97; if (R() < 0.05) a += 0.8; }
    }
  }, { repete: true });
  const alt = canvasTex(512, 512, g => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512);
    for (let k = 0; k < 2500; k++) { const x = R() * 512, y = R() * 512, r = 3 + R() * 6, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(128,128,128,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  }, { repete: true, srgb: false });
  return { cor, normal: normalDeAltura(alt, 2.5) };
}
export function criarMucosa() {
  const G = new THREE.Group(); G.name = 'mucosa';
  const g = new THREE.PlaneGeometry(10, 10, 220, 220); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, base = Float32Array.from(p.array);
  const tx = texMucosa(); tx.cor.repeat.set(2, 2); tx.normal.repeat.set(6, 6);
  const m = new THREE.MeshPhysicalMaterial({ map: tx.cor, normalMap: tx.normal, normalScale: new THREE.Vector2(0.6, 0.6), roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.06, color: 0xffffff });
  const malha = new THREE.Mesh(g, m); malha.receiveShadow = true; malha.castShadow = true; G.add(malha);
  const altura = (x, z, k) => (0.10 + 0.08 * k) * Math.sin(x * 1.3 + Math.sin(z * 0.7) * 1.5) + (0.05 + 0.04 * k) * Math.sin(z * 2.1 + x * 0.4) + 0.02 * Math.sin(x * 5.3) * Math.sin(z * 4.1);
  let kAtual = -1;
  const M = {
    grupo: G, mat: m, altura: (x, z) => altura(x, z, Math.max(0, kAtual)),
    /** k 0 (normal) .. 1 (inflamada: inchada e vermelha) */
    inchar(k) {
      if (Math.abs(k - kAtual) < 0.01) return; kAtual = k;
      for (let i = 0; i < p.count; i++) { const x = base[i * 3], z = base[i * 3 + 2]; p.setY(i, altura(x, z, k)); }
      p.needsUpdate = true; g.computeVertexNormals();
      m.color.setRGB(1, lerp(1, 0.72, k), lerp(1, 0.70, k));
    },
  };
  M.inchar(0);
  return M;
}
