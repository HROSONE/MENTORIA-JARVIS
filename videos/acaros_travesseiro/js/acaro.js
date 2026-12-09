// O ÁCARO da poeira (Dermatophagoides) em escala real: unidade = 1 mm, o corpo tem 0,30 mm.
// Corpo oval cor de creme e translúcido, com estrias finas na cutícula e o intestino escuro aparecendo por dentro; 4 pares de patas
// curtas com 5 segmentos e ventosa na ponta; gnatossoma (boca) com quelíceras e palpos na frente; cerdas, com 2 pares bem longos atrás.
// Todos os bichos de uma espécie usam as mesmas InstancedMesh (corpo, segmentos, juntas, cerdas): 60 ácaros custam ~6 chamadas de desenho.
// A aranha (comparação "parentes das aranhas") é a mesma máquina com outra configuração.
// Andar: marcha alternada em tetrápode. Cada pata tem uma fase; o pé fica plantado no chão durante 62% do passo e voa até o próximo apoio.
// Tudo é função de s (distância andada ao longo do trajeto), então qualquer quadro sai igual em qualquer ordem.
import * as THREE from 'three';
import { canvasTex, normalDeAltura } from './motor.js';
import { clamp, lerp, mulberry32 } from './util.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const CIMA = V(0, 1, 0);

// ------------------------------------------------------------------------------------------------ material com cara de bicho vivo (translúcido)
/** Soma uma borda de luz (fresnel) e um brilho interno fraco, que imitam a luz atravessando a cutícula fina. */
export function translucido(mat, { borda = [1.0, 0.92, 0.75], forca = 0.55, exp = 2.2, dentro = [0.9, 0.75, 0.5], brilhoDentro = 0.10 } = {}) {
  mat.onBeforeCompile = sh => {
    sh.uniforms.uBorda = { value: new THREE.Color(...borda).multiplyScalar(forca) };
    sh.uniforms.uDentro = { value: new THREE.Color(...dentro).multiplyScalar(brilhoDentro) };
    sh.uniforms.uExp = { value: exp };
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec3 uBorda; uniform vec3 uDentro; uniform float uExp;')
      .replace('#include <opaque_fragment>', `
        float fr = pow(1.0 - clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0), uExp);
        outgoingLight += uBorda * fr * diffuseColor.rgb + uDentro * diffuseColor.rgb;
        #include <opaque_fragment>`);
  };
  mat.customProgramCacheKey = () => 'transl' + forca + exp + brilhoDentro;
  return mat;
}

// ------------------------------------------------------------------------------------------------ geometrias unitárias (instanciadas)
function geoSegmento() {                                                                   // eixo y de 0 a 1: barril (incha no meio), afina 20%, com anel na junta
  const pts = []; for (let k = 0; k <= 12; k++) { const u = k / 12; const r = lerp(1, 0.8, u) * (0.86 + 0.2 * Math.sin(Math.PI * u) - 0.06 * Math.exp(-(((u - 0.92) / 0.05) ** 2))); pts.push(new THREE.Vector2(r, u)); }
  return new THREE.LatheGeometry(pts, 12);
}
function geoJunta() { return new THREE.SphereGeometry(1, 12, 9); }
/** cerda: comprimento 1, curvada, afinando até a ponta; raioRel = raio da base em relação ao comprimento */
function geoPelo(raioRel, curva = 0.12) {
  const N = 8, R = 5, pos = [], idx = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N, r = raioRel * (1 - 0.92 * u), cx = curva * u * u;
    for (let j = 0; j < R; j++) { const a = j / R * Math.PI * 2; pos.push(cx + Math.cos(a) * r, u, Math.sin(a) * r); }
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < R; j++) { const a = i * R + j, b = i * R + (j + 1) % R, c = a + R, d = b + R; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

// ------------------------------------------------------------------------------------------------ texturas da cutícula
function texEstrias(linhas = 150, sem = 3) {
  const W = 1024, H = 1024, R = mulberry32(sem);
  const fases = Array.from({ length: 6 }, () => [R() * 6.28, 1 + Math.floor(R() * 5), 0.4 + R() * 1.2]);
  return canvasTex(W, H, g => {
    const im = g.createImageData(W, H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const u = x / W, v = y / H;
      let w = 0; for (const [f, k, a] of fases) w += Math.sin(u * 6.2832 * k + f + v * 9 * a) * 0.012 * a;            // ondulação (periódica em u)
      w += 0.004 * Math.sin(u * 6.2832 * 23 + v * 40);
      const s = 0.5 + 0.5 * Math.sin((v + w) * linhas * 6.2832);
      const poro = ((x * 7919 + y * 104729) % 9973) < 3 ? 0.35 : 0;                                                     // poros raros
      const c = Math.round(clamp(110 + 110 * Math.pow(s, 1.6) - poro * 200, 0, 255));
      const i = (y * W + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = c; im.data[i + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  }, { repete: true, srgb: false });
}

// ------------------------------------------------------------------------------------------------ corpo do ácaro (idiossoma)
function geoCorpoAcaro() {
  const g = new THREE.SphereGeometry(1, 96, 64); g.rotateX(Math.PI / 2);                      // polos em ±z: as linhas de latitude viram anéis transversais
  const p = g.attributes.position, cor = [];
  for (let i = 0; i < p.count; i++) {
    let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const zz = z;                                                                              // -1 (trás) .. +1 (frente)
    let a = 0.122 * (1 - 0.30 * Math.max(0, zz) ** 2 - 0.12 * Math.max(0, -zz) ** 3);             // mais largo atrás do meio, afina na frente
    let b = 0.072 * (1 - 0.18 * Math.max(0, zz) ** 2);
    const c = 0.150;
    let X = x * a, Y = y * b, Z = z * c;
    if (Y < 0) Y *= 0.62;                                                                       // barriga achatada
    const sulco = 1 - 0.07 * Math.exp(-(((Z - 0.035) / 0.013) ** 2));                            // sulco entre o 2º e o 3º par de patas
    X *= sulco; Y *= Y > 0 ? sulco : 1;
    Y += 0.006 * Math.exp(-(((Z - 0.075) / 0.03) ** 2)) * (y > 0 ? 1 : 0);                        // escudo dorsal da frente
    p.setXYZ(i, X, Y, Z);
    // intestino escuro visto pela cutícula (dorso, meio do corpo) e manchas
    const dorso = clamp(y * 1.6), meio = Math.exp(-((X / 0.06) ** 2) - (((Z + 0.01) / 0.075) ** 2));
    const k = 1 - 0.48 * dorso * meio;
    cor.push(0.93 * k, 0.87 * k * (1 - 0.06 * meio * dorso), 0.74 * k * (1 - 0.18 * meio * dorso));
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(cor, 3));
  g.computeVertexNormals();
  return g;
}
function geoBoca() {                                                                          // gnatossoma: cone arredondado na frente
  const g = new THREE.SphereGeometry(1, 24, 16); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const z = p.getZ(i); const k = 1 - 0.45 * Math.max(0, z); p.setXYZ(i, p.getX(i) * 0.03 * k, p.getY(i) * 0.022 * k, z * 0.04); }
  g.computeVertexNormals(); return g;
}

// ------------------------------------------------------------------------------------------------ configurações das espécies
const PI = Math.PI;
function cerdasAcaro(R) {
  const L = [];
  const add = (x, y, z, dx, dy, dz, comp, longa = false) => L.push({ base: V(x, y, z), dir: V(dx, dy, dz).normalize(), comp, longa });
  // 2 pares bem longos atrás (o "rabo" de cerdas do Dermatophagoides) + 1 par médio
  add(0.035, 0.01, -0.145, 0.25, 0.25, -1, 0.26, true); add(-0.035, 0.01, -0.145, -0.25, 0.25, -1, 0.26, true);
  add(0.06, 0.0, -0.13, 0.55, 0.2, -1, 0.20, true); add(-0.06, 0.0, -0.13, -0.55, 0.2, -1, 0.20, true);
  add(0.08, -0.005, -0.10, 1, 0.1, -0.7, 0.12, true); add(-0.08, -0.005, -0.10, -1, 0.1, -0.7, 0.12, true);
  // laterais e do dorso, curtas, apontando para trás
  for (let i = 0; i < 18; i++) {
    const z = lerp(-0.12, 0.12, R()), lado = i % 2 ? 1 : -1;
    const ang = lerp(0.15, 1.35, R());                                                         // ângulo em volta do eixo (0 = lado, 1,57 = dorso)
    const ex = Math.cos(ang) * lado, ey = Math.sin(ang);
    const w = 0.112 * (1 - 0.3 * Math.max(0, z / 0.15) ** 2), h = 0.072;
    add(ex * w * 0.97, ey * h * 0.97, z, ex * 0.8, ey * 0.7, -1.0, lerp(0.025, 0.07, R()));
  }
  // na frente, duas cerdas que apontam para cima (verticais)
  add(0.02, 0.06, 0.08, 0.2, 1, 0.4, 0.06); add(-0.02, 0.06, 0.08, -0.2, 1, 0.4, 0.06);
  return L;
}
export const ESPECIE_ACARO = {
  nome: 'acaro',
  altura: 0.072,                                   // centro do corpo acima do chão
  passo: 0.085, duty: 0.62, ergue: 0.03,
  pernas: [
    // quadril (corpo), pé em repouso (x, z no corpo), comprimentos (coxa+fêmur, joelho+tíbia+tarso), raio base, fase da marcha
    { q: [0.072, -0.022, 0.105], r: [0.155, 0.205], L: [0.075, 0.105], raio: 0.0095, fase: 0.0 },
    { q: [0.092, -0.024, 0.060], r: [0.195, 0.095], L: [0.075, 0.100], raio: 0.0095, fase: 0.5 },
    { q: [0.094, -0.026, -0.035], r: [0.190, -0.080], L: [0.072, 0.098], raio: 0.009, fase: 0.0 },
    { q: [0.080, -0.026, -0.080], r: [0.150, -0.185], L: [0.075, 0.105], raio: 0.009, fase: 0.5 },
  ],
  raios: [1.0, 0.9, 0.78, 0.66, 0.52],             // trocânter, fêmur, joelho, tíbia, tarso (× raio da perna)
};
export const ESPECIE_ARANHA = {
  nome: 'aranha',
  altura: 0.11,
  passo: 0.16, duty: 0.6, ergue: 0.05,
  pernas: [
    { q: [0.045, 0.0, 0.11], r: [0.30, 0.42], L: [0.21, 0.28], raio: 0.013, fase: 0.0 },
    { q: [0.055, 0.0, 0.085], r: [0.38, 0.16], L: [0.19, 0.25], raio: 0.013, fase: 0.5 },
    { q: [0.055, 0.0, 0.055], r: [0.36, -0.10], L: [0.17, 0.22], raio: 0.012, fase: 0.0 },
    { q: [0.045, 0.0, 0.03], r: [0.30, -0.36], L: [0.21, 0.28], raio: 0.012, fase: 0.5 },
  ],
  raios: [1.0, 0.95, 0.8, 0.7, 0.5],
};

// ------------------------------------------------------------------------------------------------ a colônia
/**
 * criarBichos(especie, n) → { grupo, bichos, atualizar(t) }
 * Cada bicho (objeto em `bichos`) tem: trajeto(s) → {x, z, rumo}; s (distância andada); chao(x, z) → altura; escala; visivel;
 * comer (0..1, a boca desce e mexe); sente (0..1, levanta e balança as patas da frente); t0 (fase própria de tempo).
 */
export function criarBichos(especie, n, { semente = 7, sombra = true } = {}) {
  const R = mulberry32(semente), grupo = new THREE.Group(); grupo.name = especie.nome;
  const aranha = especie.nome === 'aranha';
  const estrias = texEstrias(aranha ? 60 : 260, semente);
  const normal = normalDeAltura(estrias, aranha ? 1.5 : 2.6); normal.repeat.set(1, 1);

  // materiais
  const matCorpo = translucido(new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.24, metalness: 0, normalMap: normal, normalScale: new THREE.Vector2(0.32, 0.32) }),
    aranha ? { borda: [0.6, 0.45, 0.3], forca: 0.25, brilhoDentro: 0.02 } : { forca: 0.75, exp: 1.8, brilhoDentro: 0.16 });
  const matPerna = translucido(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.38, metalness: 0 }), aranha ? { forca: 0.2, brilhoDentro: 0.02 } : { forca: 0.5, brilhoDentro: 0.10 });
  const matPelo = new THREE.MeshStandardMaterial({ color: aranha ? 0x3a2616 : 0xe8dcc0, roughness: 0.5 });

  // geometrias
  let geoC, geoC2 = null;
  if (aranha) {
    geoC = new THREE.SphereGeometry(1, 48, 32); { const p = geoC.attributes.position, cor = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); p.setXYZ(i, x * 0.07, y * 0.045 + 0.01, z * 0.085 + 0.07); const k = 0.55 + 0.2 * y; cor.push(0.42 * k, 0.29 * k, 0.17 * k); } geoC.setAttribute('color', new THREE.Float32BufferAttribute(cor, 3)); geoC.computeVertexNormals(); }
    geoC2 = new THREE.SphereGeometry(1, 48, 32); { const p = geoC2.attributes.position, cor = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); p.setXYZ(i, x * 0.10, y * 0.085 + 0.03, z * 0.14 - 0.12); const fol = Math.abs(x) < 0.25 && y > 0.3 ? 0.65 + 0.35 * Math.sin(z * 18) : 1; const k = (0.5 + 0.25 * y) * fol; cor.push(0.40 * k, 0.27 * k, 0.15 * k); } geoC2.setAttribute('color', new THREE.Float32BufferAttribute(cor, 3)); geoC2.computeVertexNormals(); }
  } else geoC = geoCorpoAcaro();
  const corpo = new THREE.InstancedMesh(geoC, matCorpo, n); grupo.add(corpo);
  const corpo2 = geoC2 ? new THREE.InstancedMesh(geoC2, matCorpo, n) : null; if (corpo2) grupo.add(corpo2);
  const boca = new THREE.InstancedMesh(aranha ? new THREE.SphereGeometry(0.02, 12, 8) : geoBoca(), matPerna, n); grupo.add(boca);
  const NP = especie.pernas.length * 2, NS = 5;
  const seg = new THREE.InstancedMesh(geoSegmento(), matPerna, n * (NP * NS + 4)); grupo.add(seg);         // + 4 segmentos dos palpos
  const junta = new THREE.InstancedMesh(geoJunta(), matPerna, n * (NP * (NS + 1) + 4)); grupo.add(junta);
  const cerdas = aranha ? cerdasAranha(R) : cerdasAcaro(R);
  const curtas = cerdas.filter(c => !c.longa), longas = cerdas.filter(c => c.longa);
  const peloC = new THREE.InstancedMesh(geoPelo(aranha ? 0.06 : 0.03, 0.15), matPelo, n * curtas.length); grupo.add(peloC);
  const peloL = new THREE.InstancedMesh(geoPelo(0.010, 0.10), matPelo, Math.max(1, n * longas.length)); grupo.add(peloL);
  let olhos = null;
  if (aranha) { olhos = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 0.08, metalness: 0.2 }), n * 8); grupo.add(olhos); }
  for (const m of [corpo, corpo2, boca, seg, junta, peloC, peloL, olhos]) if (m) { m.frustumCulled = false; m.castShadow = sombra; m.receiveShadow = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); }

  // cores por indivíduo (uns mais claros, outros mais amarelados)
  const bichos = [];
  const cCorpo = new THREE.Color(), cPerna = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const v = R();
    if (aranha) { cCorpo.setRGB(1, 1, 1); cPerna.setRGB(0.36, 0.24, 0.13); }
    else { cCorpo.setRGB(lerp(0.84, 0.92, v), lerp(0.78, 0.86, v), lerp(0.64, 0.74, v)); cPerna.setRGB(0.80 * lerp(0.92, 1, v), 0.60 * lerp(0.92, 1, v), 0.38 * lerp(0.92, 1, v)); }
    corpo.setColorAt(i, cCorpo); if (corpo2) corpo2.setColorAt(i, cCorpo); boca.setColorAt(i, cPerna);
    for (let k = 0; k < NP * NS + 4; k++) seg.setColorAt(i * (NP * NS + 4) + k, cPerna);
    for (let k = 0; k < NP * (NS + 1) + 4; k++) junta.setColorAt(i * (NP * (NS + 1) + 4) + k, cPerna);
    bichos.push({ i, trajeto: s => ({ x: 0, z: s, rumo: 0 }), s: 0, chao: () => 0, escala: 1, visivel: true, comer: 0, sente: 0, t0: R() * 10, fase: R() });
  }
  if (olhos) for (let i = 0; i < n * 8; i++) olhos.setColorAt(i, new THREE.Color(1, 1, 1));

  // pernas espelhadas: esquerda (x < 0) com a fase trocada (marcha alternada)
  const pernas = [];
  for (const lado of [1, -1]) for (const p of especie.pernas) pernas.push({ q: V(p.q[0] * lado, p.q[1], p.q[2]), r: V(p.r[0] * lado, 0, p.r[1]), L: p.L, raio: p.raio, fase: (p.fase + (lado < 0 ? 0.5 : 0)) % 1, lado, frente: p === especie.pernas[0] });

  // temporários
  const M = new THREE.Matrix4(), Mc = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = V(), P = V(), E = new THREE.Euler();
  const A = V(), B = V(), D = V(), N = V(), K = V(), F = V(), H = V(), fw = V(), rt = V(), tmp = V();
  const ZERO = new THREE.Matrix4().makeScale(0, 0, 0);

  function pePlantado(b, perna, s, alvo) {
    const st = especie.passo * b.escala, ph = s / st + perna.fase + b.fase, k = Math.floor(ph), u = ph - k, duty = especie.duty;
    const em = kk => { const sm = (kk + duty / 2 - perna.fase - b.fase) * st; const p = b.trajeto(sm); const c = Math.cos(p.rumo), sn = Math.sin(p.rumo); const x = p.x + (c * perna.r.x + sn * perna.r.z) * b.escala, z = p.z + (-sn * perna.r.x + c * perna.r.z) * b.escala; return [x, z]; };
    if (u < duty) { const [x, z] = em(k); return alvo.set(x, b.chao(x, z), z); }
    const w = (u - duty) / (1 - duty), ws = w * w * (3 - 2 * w), [x0, z0] = em(k), [x1, z1] = em(k + 1);
    const x = lerp(x0, x1, ws), z = lerp(z0, z1, ws);
    return alvo.set(x, b.chao(x, z) + Math.sin(PI * w) * especie.ergue * b.escala, z);
  }
  function segmento(mesh, idx, a, b, r) {
    D.subVectors(b, a); const l = D.length(); if (l < 1e-6) { mesh.setMatrixAt(idx, ZERO); return; }
    Q.setFromUnitVectors(CIMA, D.divideScalar(l)); M.compose(a, Q, S.set(r, l, r)); mesh.setMatrixAt(idx, M);
  }
  function bola(mesh, idx, a, r) { M.compose(a, Q.identity(), S.set(r, r, r)); mesh.setMatrixAt(idx, M); }

  function atualizar(t, perto = null) {
    for (const b of bichos) {
      const i = b.i, e = b.escala;
      const nSeg = NP * NS + 4, nJ = NP * (NS + 1) + 4;
      let some = !b.visivel;
      if (!some && perto && i > 0) { const q = b.trajeto(b.s); const dx = q.x - perto.p.x, dz = q.z - perto.p.z, dy = 0.07 - perto.p.y; some = dx * dx + dy * dy + dz * dz < perto.d * perto.d; }   // não deixa bicho tapar a câmera
      if (some) {
        for (const m of [corpo, corpo2, boca]) if (m) m.setMatrixAt(i, ZERO);
        for (let k = 0; k < nSeg; k++) seg.setMatrixAt(i * nSeg + k, ZERO);
        for (let k = 0; k < nJ; k++) junta.setMatrixAt(i * nJ + k, ZERO);
        for (let k = 0; k < curtas.length; k++) peloC.setMatrixAt(i * curtas.length + k, ZERO);
        for (let k = 0; k < longas.length; k++) peloL.setMatrixAt(i * longas.length + k, ZERO);
        if (olhos) for (let k = 0; k < 8; k++) olhos.setMatrixAt(i * 8 + k, ZERO);
        continue;
      }
      // pose do corpo: posição no trajeto, altura pela média do chão sob as patas, inclinação pela diferença frente/trás e esquerda/direita
      const p = b.trajeto(b.s), c = Math.cos(p.rumo), sn = Math.sin(p.rumo);
      fw.set(sn, 0, c); rt.set(c, 0, -sn);
      const h = (dx, dz) => b.chao(p.x + rt.x * dx * e + fw.x * dz * e, p.z + rt.z * dx * e + fw.z * dz * e);
      const hf = h(0, 0.14), ht = h(0, -0.14), he = h(-0.12, 0), hd = h(0.12, 0), hc = h(0, 0);
      const base = Math.max(hc, (hf + ht + he + hd) / 4);
      const bob = 0.004 * e * Math.sin((b.s / (especie.passo * e)) * PI * 4);
      const pitch = -Math.atan2(hf - ht, 0.28 * e) - b.comer * 0.22, roll = Math.atan2(hd - he, 0.24 * e);
      E.set(pitch, p.rumo, -roll, 'YXZ'); Q.setFromEuler(E);
      P.set(p.x, base + (especie.altura - b.comer * 0.012) * e + bob, p.z);
      Mc.compose(P, Q, S.set(e, e, e));
      corpo.setMatrixAt(i, Mc); if (corpo2) corpo2.setMatrixAt(i, Mc);
      // boca: desce e mexe quando come
      const mast = b.comer * Math.sin((t + b.t0) * 22) * 0.06;
      M.makeRotationX(0.25 * b.comer + mast); M.setPosition(0, -0.012, aranha ? 0.15 : 0.158); M.premultiply(Mc); boca.setMatrixAt(i, M);
      // pernas
      for (let k = 0; k < NP; k++) {
        const pr = pernas[k];
        H.copy(pr.q).applyMatrix4(Mc);
        pePlantado(b, pr, b.s, F);
        if (pr.frente && b.sente > 0) {                                                       // patas da frente "sentindo" o ar (como antenas)
          const w = Math.sin((t + b.t0) * 5.5 + (pr.lado > 0 ? 0 : 1.9));
          tmp.copy(fw).multiplyScalar(0.05 * e).addScaledVector(CIMA, (0.08 + 0.03 * w) * e).addScaledVector(rt, 0.02 * w * pr.lado * e);
          F.lerp(tmp.add(H), clamp(b.sente));
        }
        const L1 = pr.L[0] * e, L2 = pr.L[1] * e;
        D.subVectors(F, H); let d = D.length(); const dmax = (L1 + L2) * 0.995; if (d > dmax) { D.multiplyScalar(dmax / d); F.copy(H).add(D); d = dmax; }
        D.normalize();
        const cosA = clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1), sinA = Math.sqrt(1 - cosA * cosA);
        N.copy(CIMA).multiplyScalar(0.85).addScaledVector(rt, 0.55 * pr.lado); N.addScaledVector(D, -N.dot(D)).normalize();          // joelho para cima e para fora
        K.copy(H).addScaledVector(D, L1 * cosA).addScaledVector(N, L1 * sinA);
        // 5 segmentos: H → (trocânter) → (fêmur) → K → (joelho) → (tíbia) → (tarso) → F, com dobrinhas
        const pts = [H.clone(), H.clone().lerp(K, 0.28), K.clone(), null, null, F.clone()];
        tmp.subVectors(F, K); const nb = N.clone();
        pts[3] = K.clone().addScaledVector(tmp, 0.27).addScaledVector(nb, 0.006 * e);
        pts[4] = K.clone().addScaledVector(tmp, 0.62).addScaledVector(nb, 0.005 * e);
        const base0 = i * nSeg + k * NS, baseJ = i * nJ + k * (NS + 1);
        for (let s2 = 0; s2 < NS; s2++) {
          const r = pr.raio * especie.raios[s2] * e;
          segmento(seg, base0 + s2, pts[s2], pts[s2 + 1], r);
          bola(junta, baseJ + s2, pts[s2], r * 1.02);
        }
        bola(junta, baseJ + NS, F, pr.raio * (aranha ? 0.4 : 0.55) * e);                     // ventosa (ambulácro) na ponta
      }
      // palpos (2 de cada lado da boca, curtinhos), mexendo quando come
      for (let k = 0; k < 2; k++) {
        const lado = k ? 1 : -1, w = b.comer * Math.sin((t + b.t0) * 18 + k * 1.3) * 0.012 * e;
        A.set(0.022 * lado, -0.018, aranha ? 0.14 : 0.15).applyMatrix4(Mc);
        B.set(0.028 * lado, -0.03 - 0.01 * b.comer, (aranha ? 0.19 : 0.19)).applyMatrix4(Mc); B.y += w;
        const C2 = B.clone().add(tmp.copy(fw).multiplyScalar(0.022 * e)); C2.y -= 0.012 * e - w;
        segmento(seg, i * nSeg + NP * NS + k * 2, A, B, 0.008 * e); segmento(seg, i * nSeg + NP * NS + k * 2 + 1, B, C2, 0.006 * e);
        bola(junta, i * nJ + NP * (NS + 1) + k * 2, B, 0.0082 * e); bola(junta, i * nJ + NP * (NS + 1) + k * 2 + 1, C2, 0.006 * e);
      }
      // cerdas (presas ao corpo)
      const pelo = (mesh, lista, off) => lista.forEach((c, k) => { Q.setFromUnitVectors(CIMA, c.dir); M.compose(c.base, Q, S.setScalar(c.comp)); M.premultiply(Mc); mesh.setMatrixAt(off + k, M); });
      pelo(peloC, curtas, i * curtas.length); pelo(peloL, longas, i * longas.length);
      if (olhos) for (let k = 0; k < 8; k++) { const fx = [-0.012, 0.012, -0.03, 0.03, -0.022, 0.022, -0.036, 0.036][k], fy = [0.052, 0.052, 0.048, 0.048, 0.042, 0.042, 0.045, 0.045][k], fz = [0.148, 0.148, 0.14, 0.14, 0.152, 0.152, 0.128, 0.128][k], r = k < 2 ? 0.0055 : 0.0038; M.compose(tmp.set(fx, fy, fz), Q.identity(), S.setScalar(r)); M.premultiply(Mc); olhos.setMatrixAt(i * 8 + k, M); }
    }
    for (const m of [corpo, corpo2, boca, seg, junta, peloC, peloL, olhos]) if (m) m.instanceMatrix.needsUpdate = true;
  }
  return { grupo, bichos, atualizar, matCorpo, matPerna };
}

function cerdasAranha(R) {
  const L = [];
  for (let i = 0; i < 140; i++) {                                                                // pelos espalhados no abdômen e no cefalotórax
    const ab = i < 100, u = R() * 2 * PI, v = R() * 0.9 + 0.05;
    const x = Math.cos(u) * Math.sin(v * PI), y = Math.cos(v * PI), z = Math.sin(u) * Math.sin(v * PI);
    if (y < -0.3) continue;
    const base = ab ? V(x * 0.10, y * 0.085 + 0.03, z * 0.14 - 0.12) : V(x * 0.07, y * 0.045 + 0.01, z * 0.085 + 0.07);
    L.push({ base, dir: V(x * 0.6, y + 0.3, z * 0.6 - 0.7).normalize(), comp: lerp(0.02, 0.05, R()), longa: false });
  }
  return L;
}
