// O QUARTO (metros; piso em y = 0): cama de casal encostada na parede do fundo (cabeceira em z = -2,2), colchão, lençol e fronha azul-claros,
// edredom branco moldado sobre o corpo, travesseiro fofo com a marca da cabeça, criado-mudo (Poly Haven) com termo-higrômetro HRYZ,
// janela na parede da esquerda (luar à noite, sol de manhã) com cortina fina e feixe de luz com poeira. A pessoa dormindo vem do elenco realista.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex, normalDeAltura, brilho } from './motor.js';
import { mulberry32, clamp, lerp } from './util.js';
import { materialPH, modeloPH } from '../../biblioteca3d/polyhaven/ph.js';
import { criarLucasReal, URL_REAL } from './pessoa.js';
import { criarHigrometro } from './objetos.js';

export const QX = 2.0, QZ0 = -2.2, QZ1 = 1.8, QH = 2.7;
export const CAMA = { x: 0, z0: -2.2 + 0.06, larg: 1.45, comp: 1.98, topo: 0.56 };   // topo do colchão
export const AZUL = 0xc2dbf2;                                                        // a fronha e o lençol (o mesmo azul do micro)
const mat = (cor, r = 0.7, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: r, metalness: 0, ...extra });

// ------------------------------------------------------------------------------------------------ texturas de pano (rugas)
export function texRugas(sem = 1, n = 60, forte = 1) {
  const R = mulberry32(sem);
  const alt = canvasTex(512, 512, g => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512);
    for (let k = 0; k < n; k++) {
      const x = R() * 512, y = R() * 512, a = R() * Math.PI, l = 60 + R() * 220, w = 6 + R() * 22;
      g.save(); g.translate(x, y); g.rotate(a);
      for (const dx of [-512, 0, 512]) for (const dy of [-512, 0, 512]) {
        const gr = g.createLinearGradient(0, -w, 0, w); gr.addColorStop(0, 'rgba(128,128,128,0)'); gr.addColorStop(0.5, `rgba(${R() < 0.5 ? 220 : 40},${R() < 0.5 ? 220 : 40},${R() < 0.5 ? 220 : 40},${0.25 * forte})`); gr.addColorStop(1, 'rgba(128,128,128,0)');
        g.fillStyle = gr; g.beginPath(); g.ellipse(dx, dy, l / 2, w, 0, 0, Math.PI * 2); g.fill();
      }
      g.restore();
    }
    for (let k = 0; k < 20000; k++) { const v = 110 + R() * 40 | 0; g.fillStyle = `rgba(${v},${v},${v},0.25)`; g.fillRect(R() * 512, R() * 512, 1.5, 1.5); }   // trama
  }, { repete: true, srgb: false });
  return normalDeAltura(alt, 2.2);
}
export function texPano(cor, sem = 3, manchas = 0) {
  const R = mulberry32(sem), c = new THREE.Color(cor);
  return canvasTex(512, 512, g => {
    g.fillStyle = `rgb(${c.r * 255 | 0},${c.g * 255 | 0},${c.b * 255 | 0})`; g.fillRect(0, 0, 512, 512);
    for (let y = 0; y < 512; y += 2) { g.fillStyle = `rgba(255,255,255,${0.025 + R() * 0.03})`; g.fillRect(0, y, 512, 1); }
    for (let x = 0; x < 512; x += 2) { g.fillStyle = `rgba(0,0,0,${0.02 + R() * 0.02})`; g.fillRect(x, 0, 1, 512); }
    for (let k = 0; k < manchas; k++) {                                                    // manchas amarelas de suor/tempo (travesseiro velho)
      const x = R() * 512, y = R() * 512, r = 30 + R() * 110, gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, `rgba(170,128,60,${0.3 + R() * 0.3})`); gr.addColorStop(0.6, 'rgba(180,140,70,0.15)'); gr.addColorStop(0.82, 'rgba(140,100,50,0.24)'); gr.addColorStop(1, 'rgba(190,150,70,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    }
  }, { repete: true });
}

// ------------------------------------------------------------------------------------------------ travesseiro (superelipsoide fofo, com costura e marca da cabeça)
/** geometria do travesseiro: largura a (x), altura b (y), profundidade c (z); afundar(k, x, z, r) cria a marca da cabeça */
export function geoTravesseiro(a = 0.66, b = 0.14, c = 0.44) {
  const g = new THREE.SphereGeometry(1, 96, 48), p = g.attributes.position, base = new Float32Array(p.array.length);
  const sp = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const X = sp(x, 0.45) * a / 2, Z = sp(z, 0.45) * c / 2;
    const fofo = (1 - Math.pow(Math.abs(sp(x, 0.45)), 6)) * (1 - Math.pow(Math.abs(sp(z, 0.45)), 6));   // afina na borda (costura)
    const Y = sp(y, 0.9) * b / 2 * (0.15 + 0.85 * Math.pow(clamp(fofo), 0.5));
    base[i * 3] = X; base[i * 3 + 1] = Y; base[i * 3 + 2] = Z;
  }
  p.array.set(base); g.computeVertexNormals();
  g.userData.base = base;
  g.userData.afundar = (k, cx = 0, cz = 0.02, r = 0.15) => {
    for (let i = 0; i < p.count; i++) {
      const X = base[i * 3], Y = base[i * 3 + 1], Z = base[i * 3 + 2];
      const d2 = ((X - cx) ** 2 + (Z - cz) ** 2) / (r * r), f = Math.exp(-d2) * (Y > -0.01 ? 1 : 0.2);
      p.setY(i, Y - k * f * (Y + b / 2) * 0.55);
    }
    p.needsUpdate = true; g.computeVertexNormals();
  };
  return g;
}
export function criarTravesseiro({ cor = AZUL, velho = false, etiqueta = false, sem = 5 } = {}) {
  const geo = geoTravesseiro();
  const m = new THREE.MeshStandardMaterial({ map: texPano(velho ? 0xebe4d2 : cor, sem, velho ? 16 : 0), normalMap: texRugas(sem, 50, 1.2), normalScale: new THREE.Vector2(0.7, 0.7), roughness: 0.88, sheen: 0 });
  m.map.repeat.set(1, 1); m.normalMap.repeat.set(1.3, 1);
  const malha = new THREE.Mesh(geo, m); malha.castShadow = malha.receiveShadow = true;
  const G = new THREE.Group(); G.add(malha);
  if (etiqueta) {                                                                            // etiqueta costurada no canto: HRYZ
    const tx = canvasTex(256, 128, g => {
      g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, 256, 128); g.strokeStyle = '#c9c2b4'; g.lineWidth = 4; g.strokeRect(6, 6, 244, 116);
      g.fillStyle = '#1f3c66'; g.font = '900 54px "DejaVu Sans", Arial, sans-serif'; g.textAlign = 'center'; g.fillText('HRYZ', 128, 66);
      g.font = '700 20px "DejaVu Sans", Arial, sans-serif'; g.fillStyle = '#4a5868'; g.fillText('ANIMATION', 128, 98);
    });
    const et = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.0375), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.8, side: THREE.DoubleSide }));
    et.position.set(0.325, 0.0, 0.205); et.rotation.set(0.25, 0.55, -0.15); G.add(et);
  }
  return { grupo: G, malha, geo, mat: m };
}

// ------------------------------------------------------------------------------------------------ edredom moldado sobre o corpo
function geoEdredom(corpo, fim = 0.25) {          // fim < 0: o edredom acaba antes do pé da cama (pés de fora)
  const NX = 110, NZ = 120, x0 = -0.95, x1 = 0.95, z0 = CAMA.z0 + 0.62, z1 = CAMA.z0 + CAMA.comp + fim;
  const g = new THREE.PlaneGeometry(1, 1, NX, NZ); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, uv = g.attributes.uv, R = mulberry32(8), meio = CAMA.larg / 2 + 0.015;
  // altura do corpo numa grade, borrada (o edredom é grosso e não marca cada osso)
  let Hc = new Float32Array(p.count);
  for (let i = 0; i < p.count; i++) Hc[i] = corpo(lerp(x0, x1, p.getX(i) + 0.5) - CAMA.x, lerp(z0, z1, p.getZ(i) + 0.5));
  const C = NX + 1;
  for (let it = 0; it < 6; it++) {
    const o = new Float32Array(p.count);
    for (let r = 0; r <= NZ; r++) for (let c = 0; c <= NX; c++) {
      let s = 0, n = 0; for (let dr = -3; dr <= 3; dr++) for (let dc = -3; dc <= 3; dc++) { const rr = r + dr, cc = c + dc; if (rr < 0 || rr > NZ || cc < 0 || cc > NX) continue; s += Hc[rr * C + cc]; n++; }
      o[r * C + c] = Math.max(s / n, Hc[r * C + c] * 0.85);
    }
    Hc = o;
  }
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i) + 0.5, v = p.getZ(i) + 0.5;
    let x = lerp(x0, x1, u), z = lerp(z0, z1, v), y = CAMA.topo + 0.035;
    y += Hc[i] * 1.0 + 0.03;                                                                         // volume do corpo por baixo
    y += 0.012 * Math.sin(x * 9 + z * 3) * Math.sin(z * 6.5 + 1) + 0.008 * Math.sin(x * 17 - z * 11);   // ondulações do pano
    const dx = Math.abs(x - CAMA.x) - meio;
    if (dx > 0) { const qued = dx; x = CAMA.x + Math.sign(x - CAMA.x) * (meio + 0.02 * Math.min(1, qued * 8)); y = CAMA.topo + 0.03 - qued * 1.05 + 0.01 * Math.sin(z * 14); }   // cai pela lateral
    const dz = z - (CAMA.z0 + CAMA.comp + 0.015);
    if (dz > 0) { z = CAMA.z0 + CAMA.comp + 0.035; y = CAMA.topo + 0.03 - dz * 1.05; }      // cai no pé da cama
    // dobra de cima (a barra virada), mais grossa
    const dzc = z - z0; if (dzc < 0.09) y += 0.018 * (1 - dzc / 0.09);
    if (fim < 0) y -= 0.035 * clamp((v - 0.86) / 0.14) * (1 - clamp(Hc[i] / 0.06));              // a barra solta encosta no colchão entre as pernas
    p.setXYZ(i, x, y, z); uv.setXY(i, u * 2, v * 2);
  }
  g.computeVertexNormals(); return g;
}

// ------------------------------------------------------------------------------------------------ janela, cortina e lá fora
function texNoiteFora() {
  return canvasTex(1024, 1024, g => {
    const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, '#0b1830'); gr.addColorStop(0.65, '#1d3558'); gr.addColorStop(1, '#2a4468');
    g.fillStyle = gr; g.fillRect(0, 0, 1024, 1024);
    const R = mulberry32(4); for (let k = 0; k < 260; k++) { g.fillStyle = `rgba(255,255,255,${0.2 + R() * 0.6})`; g.fillRect(R() * 1024, R() * 560, 1.5, 1.5); }
    const lua = g.createRadialGradient(700, 230, 0, 700, 230, 160); lua.addColorStop(0, 'rgba(240,246,255,1)'); lua.addColorStop(0.18, 'rgba(230,240,255,0.95)'); lua.addColorStop(0.22, 'rgba(160,190,230,0.35)'); lua.addColorStop(1, 'rgba(60,90,140,0)');
    g.fillStyle = lua; g.fillRect(0, 0, 1024, 1024);
    // silhueta de coqueiro e prédios (noite tropical)
    g.fillStyle = '#060b14';
    for (let k = 0; k < 9; k++) { const x = k * 120 - 20 + R() * 40, h = 180 + R() * 240; g.fillRect(x, 1024 - h, 90 + R() * 30, h); }
    g.fillStyle = 'rgba(255,214,140,0.8)'; for (let k = 0; k < 70; k++) g.fillRect(R() * 1024, 1024 - R() * 300, 6, 8);
    g.strokeStyle = '#060b14'; g.lineWidth = 16; g.beginPath(); g.moveTo(250, 1024); g.quadraticCurveTo(230, 700, 300, 420); g.stroke();
    g.fillStyle = '#060b14';
    for (let k = 0; k < 9; k++) { const a = k / 9 * Math.PI * 2; g.save(); g.translate(300, 420); g.rotate(a); g.beginPath(); g.ellipse(110, 0, 120, 16, 0.25, 0, Math.PI * 2); g.fill(); g.restore(); }
  });
}
function texDiaFora() {
  return canvasTex(1024, 1024, g => {
    const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, '#6fa8e0'); gr.addColorStop(0.7, '#bcd9f2'); gr.addColorStop(1, '#e8f1f8');
    g.fillStyle = gr; g.fillRect(0, 0, 1024, 1024);
    const R = mulberry32(6); g.fillStyle = 'rgba(255,255,255,0.75)'; for (let k = 0; k < 14; k++) { g.beginPath(); g.ellipse(R() * 1024, 150 + R() * 300, 80 + R() * 140, 20 + R() * 30, 0, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = '#5c7a52'; for (let k = 0; k < 30; k++) { g.beginPath(); g.arc(R() * 1024, 900 + R() * 140, 60 + R() * 90, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = '#d9d2c4'; for (let k = 0; k < 6; k++) { const x = k * 190 + R() * 40, h = 220 + R() * 200; g.fillRect(x, 1024 - h, 140, h); }
  });
}

// ------------------------------------------------------------------------------------------------ o quarto
export async function construirQuarto(pai, { pessoa = 'trilheiro', fimEdredom = 0.25, folga = 0 } = {}) {
  const G = new THREE.Group(); G.name = 'quarto'; pai.add(G);
  // piso, paredes, teto
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(2 * QX, QZ1 - QZ0), materialPH('wood_floor_worn', { rep: [2.6, 2.6] }));
  piso.rotation.x = -Math.PI / 2; piso.position.set(0, 0, (QZ0 + QZ1) / 2); piso.receiveShadow = true; G.add(piso);
  const pmat = materialPH('painted_plaster_wall', { rep: [2, 1.4], extra: { color: new THREE.Color(0xe8e2d6) } });
  const parede = (w, h, x, y, z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), pmat); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; G.add(m); return m; };
  parede(2 * QX, QH, 0, QH / 2, QZ0, 0);                                                     // fundo
  parede(QZ1 - QZ0, QH, QX, QH / 2, (QZ0 + QZ1) / 2, -Math.PI / 2);                         // direita
  parede(2 * QX, QH, 0, QH / 2, QZ1, Math.PI);                                               // frente (atrás da câmera)
  // esquerda com o vão da janela (z de -1,55 a -0,35; y de 0,95 a 2,2)
  const JZ0 = -1.55, JZ1 = -0.35, JY0 = 0.95, JY1 = 2.2, xL = -QX;
  const pe = (z0, z1, y0, y1) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(z1 - z0, y1 - y0), pmat); m.position.set(xL, (y0 + y1) / 2, (z0 + z1) / 2); m.rotation.y = Math.PI / 2; m.receiveShadow = true; G.add(m); };
  pe(QZ0, JZ0, 0, QH); pe(JZ1, QZ1, 0, QH); pe(JZ0, JZ1, 0, JY0); pe(JZ0, JZ1, JY1, QH);
  const teto = new THREE.Mesh(new THREE.PlaneGeometry(2 * QX, QZ1 - QZ0), mat(0xf2efe8, 0.95)); teto.rotation.x = Math.PI / 2; teto.position.set(0, QH, (QZ0 + QZ1) / 2); G.add(teto);
  const rod = mat(0xf4f1ea, 0.5);
  for (const [w, x, z, ry] of [[2 * QX, 0, QZ0 + 0.01, 0], [QZ1 - QZ0, QX - 0.01, (QZ0 + QZ1) / 2, -Math.PI / 2], [QZ1 - QZ0, -QX + 0.01, (QZ0 + QZ1) / 2, Math.PI / 2]]) { const r = new THREE.Mesh(new THREE.BoxGeometry(w, 0.09, 0.015), rod); r.position.set(x, 0.045, z); r.rotation.y = ry; G.add(r); }
  // janela: marco branco, vidro, lá fora (noite / dia)
  const marco = mat(0xf3f1ec, 0.45);
  const caixa = (w, h, d, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), marco); m.position.set(x, y, z); m.castShadow = true; G.add(m); };
  caixa(0.16, 0.06, JZ1 - JZ0 + 0.1, xL + 0.02, JY0 - 0.03, (JZ0 + JZ1) / 2);                 // peitoril
  caixa(0.08, 0.05, JZ1 - JZ0, xL, JY1 + 0.02, (JZ0 + JZ1) / 2);
  for (const z of [JZ0, (JZ0 + JZ1) / 2, JZ1]) caixa(0.08, JY1 - JY0, 0.05, xL, (JY0 + JY1) / 2, z);
  caixa(0.06, 0.04, JZ1 - JZ0, xL, (JY0 + JY1) / 2 + 0.1, (JZ0 + JZ1) / 2);
  const foraMat = new THREE.MeshBasicMaterial({ map: texNoiteFora(), fog: false });
  const texNoite = foraMat.map, texDia = texDiaFora();
  const fora = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), foraMat); fora.position.set(xL - 3.2, 1.6, (JZ0 + JZ1) / 2); fora.rotation.y = Math.PI / 2; G.add(fora);
  const vidro = new THREE.Mesh(new THREE.PlaneGeometry(JZ1 - JZ0, JY1 - JY0), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.12, metalness: 0 }));
  vidro.position.set(xL - 0.01, (JY0 + JY1) / 2, (JZ0 + JZ1) / 2); vidro.rotation.y = Math.PI / 2; G.add(vidro);
  // cortina fina (voal) de cada lado, com dobras
  const corMat = new THREE.MeshStandardMaterial({ color: 0xf4f0e6, roughness: 0.9, transparent: true, opacity: 0.78, side: THREE.DoubleSide });
  const cortinas = [];
  for (const [za, zb] of [[JZ0 - 0.3, JZ0 + 0.22], [JZ1 - 0.22, JZ1 + 0.3]]) {
    const cg = new THREE.PlaneGeometry(zb - za, 2.35, 60, 20); const cp = cg.attributes.position; const base = Float32Array.from(cp.array);
    const c = new THREE.Mesh(cg, corMat); c.rotation.y = Math.PI / 2; c.position.set(xL + 0.12, 1.2, (za + zb) / 2); c.userData = { base, cg }; G.add(c); cortinas.push(c);
  }
  // cama: estrutura de madeira, cabeceira, colchão, lençol
  const mad = materialPH('oak_veneer_01', { rep: [1.5, 1] });
  const L2 = CAMA.larg / 2, zc = CAMA.z0 + CAMA.comp / 2;
  const est = new THREE.Mesh(new RoundedBoxGeometry(CAMA.larg + 0.08, 0.3, CAMA.comp + 0.06, 3, 0.02), mad); est.position.set(CAMA.x, 0.27, zc); est.castShadow = est.receiveShadow = true; G.add(est);
  const cab = new THREE.Mesh(new RoundedBoxGeometry(CAMA.larg + 0.16, 1.1, 0.07, 3, 0.025), mad); cab.position.set(CAMA.x, 0.55, QZ0 + 0.04); cab.castShadow = cab.receiveShadow = true; G.add(cab);
  for (const sx of [-1, 1]) { const pe2 = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.14, 0.06), mad); pe2.position.set(CAMA.x + sx * (L2 - 0.02), 0.07, CAMA.z0 + CAMA.comp - 0.05); G.add(pe2); }
  const lencol = new THREE.MeshStandardMaterial({ map: texPano(AZUL, 9), normalMap: texRugas(9, 40, 0.6), roughness: 0.9 }); lencol.map.repeat.set(3, 3); lencol.normalMap.repeat.set(2, 2);
  const colchao = new THREE.Mesh(new RoundedBoxGeometry(CAMA.larg, 0.17, CAMA.comp, 4, 0.05), lencol); colchao.position.set(CAMA.x, CAMA.topo - 0.085, zc); colchao.castShadow = colchao.receiveShadow = true; G.add(colchao);

  // pessoa dormindo de barriga para cima, cabeça no travesseiro, virada um pouco para a câmera
  const P = await criarLucasReal({ url: URL_REAL(pessoa) });
  P.grupo.rotation.x = -Math.PI / 2; G.add(P.grupo);
  const TRAV = { x: CAMA.x - 0.28, z: CAMA.z0 + 0.32 };                                     // travesseiro do lado esquerdo da cama (o do dono)
  P.reset(); P.grupo.position.set(0, 0, 0); P.grupo.updateMatrixWorld(true);
  const cabeca = P.pos('head');
  P.grupo.position.set(TRAV.x - cabeca.x, CAMA.topo + 0.125 - cabeca.y, TRAV.z + 0.06 - cabeca.z);
  /** pose deitada: vira (cabeça para o lado da câmera), ergue (levanta a cabeça), olhos (0 fechados .. 1 abertos), espirro (0..1) */
  const posePessoa = ({ vira = 0.35, ergue = 0, olhos = 0, espirro = 0, coca = 0 } = {}) => {
    P.reset();
    P.dobrar('neck_01', ergue * 30 + 10, vira * 18, 0).dobrar('head', ergue * 12 + 8, vira * 26, 0);
    P.dobrar('thigh_l', 0, 0, 3).dobrar('thigh_r', 0, 0, -3);
    // braços ao longo do corpo (IK): mãos ao lado do quadril, cotovelo para fora
    const pel = P.pos('pelvis');
    for (const [lado, s] of [['l', 1], ['r', -1]]) {
      const alvo = pel.clone().add(new THREE.Vector3(s * 0.22, -0.1, 0.02));
      if (lado === 'r' && coca > 0) alvo.lerp(P.pos('head').add(new THREE.Vector3(-0.03, 0.09, 0.02)), coca);   // mão coçando o olho
      P.ik('upperarm_' + lado, 'lowerarm_' + lado, 'hand_' + lado, alvo, new THREE.Vector3(s, -0.4, 0.2));
    }
    P.rosto({ piscar: 1 - olhos, esforco: espirro, boca: espirro * 0.6 });
    P.ossos.hand_l.scale.setScalar(0.01); P.ossos.hand_r.scale.setScalar(coca > 0 ? 1 : 0.01);          // mãos embaixo do edredom (não furam o pano)
  };
  posePessoa();
  // travesseiros (o dele, com a marca da cabeça, e o do lado, liso)
  const trav = criarTravesseiro({ sem: 5 }); trav.grupo.position.set(TRAV.x, CAMA.topo + 0.065, TRAV.z); trav.grupo.rotation.set(-0.05, 0.03, 0); trav.geo.userData.afundar(1, 0.0, 0.04, 0.13); G.add(trav.grupo);
  const trav2 = criarTravesseiro({ sem: 6 }); trav2.grupo.position.set(CAMA.x + 0.36, CAMA.topo + 0.065, TRAV.z + 0.01); trav2.grupo.rotation.set(-0.05, -0.04, 0); G.add(trav2.grupo);
  // edredom por cima do corpo (até o peito)
  // volume do corpo por baixo do edredom: cápsulas nos ossos (posições reais do personagem deitado)
  const caps = [['spine_03', 'pelvis', 0.15], ['spine_02', 'spine_02', 0.16], ['thigh_l', 'calf_l', 0.085], ['thigh_r', 'calf_r', 0.085], ['calf_l', 'foot_l', 0.065], ['calf_r', 'foot_r', 0.065], ['foot_l', 'ball_l', 0.07], ['foot_r', 'ball_r', 0.07],
    ['upperarm_l', 'hand_l', 0.1], ['upperarm_r', 'hand_r', 0.1], ['hand_l', 'middle_03_l', 0.1], ['hand_r', 'middle_03_r', 0.1], ['clavicle_l', 'clavicle_r', 0.12], ['spine_03', 'spine_01', 0.17]].map(([a, b, r]) => [P.pos(a), P.pos(b), r + (/pelvis|spine|thigh/.test(a) ? folga : 0)]);
  const _p = new THREE.Vector3(), _ab = new THREE.Vector3(), _ap = new THREE.Vector3();
  const corpo = (x, z) => {
    let h = 0;
    for (const [a, b, r] of caps) {
      _ab.set(b.x - a.x, 0, b.z - a.z); _ap.set(x + CAMA.x - a.x, 0, z - a.z);
      const k = clamp(_ap.dot(_ab) / Math.max(1e-6, _ab.lengthSq())), px = a.x + (b.x - a.x) * k, pz = a.z + (b.z - a.z) * k, py = a.y + (b.y - a.y) * k;
      const d2 = ((x + CAMA.x - px) ** 2 + (z - pz) ** 2) / (r * r * 2.2);
      if (d2 < 1) h = Math.max(h, (py + r - CAMA.topo) * Math.sqrt(1 - d2) + 0.01);
    }
    return h;
  };
  const edMat = new THREE.MeshStandardMaterial({ map: texPano(0xeef0f3, 12), normalMap: texRugas(12, 70, 1.4), normalScale: new THREE.Vector2(1.1, 1.1), roughness: 0.92, side: THREE.DoubleSide });
  edMat.map.repeat.set(2, 2);
  const edredom = new THREE.Mesh(geoEdredom(corpo, fimEdredom), edMat); edredom.castShadow = edredom.receiveShadow = true; G.add(edredom);

  // criado-mudo com termo-higrômetro e despertador
  const cm = await modeloPH('painted_wooden_nightstand'); cm.position.set(CAMA.x + L2 + 0.38, 0, QZ0 + 0.3); G.add(cm);
  const higro = criarHigrometro(); higro.grupo.position.set(cm.position.x - 0.05, 0.616, cm.position.z + 0.1); higro.grupo.rotation.y = -0.45; G.add(higro.grupo);
  const rel = await modeloPH('alarm_clock_01'); rel.position.set(cm.position.x + 0.13, 0.616, cm.position.z - 0.06); rel.rotation.y = -0.6; G.add(rel);

  // luzes: lua (azul, entra pela janela), céu ambiente fraco, preenchimento quente bem baixo (luz da rua) ; sol de manhã
  const lua = new THREE.DirectionalLight(0x9db8ea, 2.2); lua.position.set(xL - 3.5, 3.6, (JZ0 + JZ1) / 2 + 0.8); lua.target.position.set(0, 0.5, -1.2); lua.castShadow = true;
  lua.shadow.mapSize.set(2048, 2048); Object.assign(lua.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); lua.shadow.bias = -0.0005; lua.shadow.normalBias = 0.02; lua.shadow.radius = 4;
  const ceu = new THREE.HemisphereLight(0x5f7cb0, 0x2a2018, 0.35);
  const rua = new THREE.PointLight(0xffb070, 0.0, 6, 2); rua.position.set(1.6, 2.2, 1.2);
  G.add(lua, lua.target, ceu, rua);
  // feixe de luz da janela (cunha de luz com poeira)
  const feixe = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.62, 3.2, 24, 1, true), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { uCor: { value: new THREE.Color(0x9db8ea) }, uForca: { value: 0.08 } },
    vertexShader: 'varying vec2 vU; varying vec3 vN; varying vec3 vV; void main(){ vU = uv; vec4 mv = modelViewMatrix * vec4(position,1.0); vV = -mv.xyz; vN = normalMatrix * normal; gl_Position = projectionMatrix * mv; }',
    fragmentShader: 'uniform vec3 uCor; uniform float uForca; varying vec2 vU; varying vec3 vN; varying vec3 vV; void main(){ float f = abs(dot(normalize(vN), normalize(vV))); float a = pow(f, 1.5) * smoothstep(0.0, 0.25, vU.y) * smoothstep(1.0, 0.6, vU.y); gl_FragColor = vec4(uCor * a * uForca, 1.0); }',
  }));
  const dirFeixe = new THREE.Vector3().subVectors(lua.target.position, lua.position).normalize();
  feixe.position.set(xL + 0.9, 1.15, (JZ0 + JZ1) / 2 + 0.2); feixe.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dirFeixe); G.add(feixe);

  const Q = {
    g: G, pessoa: P, posePessoa, trav, trav2, TRAV, edredom, higro, cm, lua, ceu, rua, feixe, fora, foraMat, texNoite, texDia, cortinas, colchao,
    /** k = 0 noite, 1 manhã de sol */
    luz(k, t = 0) {
      lua.color.setRGB(lerp(0.62, 1.0, k), lerp(0.72, 0.88, k), lerp(0.92, 0.70, k)); lua.intensity = lerp(2.2, 2.6, k);
      ceu.color.setRGB(lerp(0.37, 0.75, k), lerp(0.49, 0.82, k), lerp(0.69, 0.92, k)); ceu.intensity = lerp(0.35, 0.55, k);
      feixe.material.uniforms.uCor.value.copy(lua.color); feixe.material.uniforms.uForca.value = lerp(0.07, 0.10, k);
      foraMat.map = k > 0.5 ? texDia : texNoite; foraMat.needsUpdate = true;
      for (const c of cortinas) {                                                         // cortina mexendo devagar com o vento
        const { base, cg } = c.userData, p = cg.attributes.position;
        for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1]; p.setZ(i, 0.03 * Math.sin(x * 22) + 0.02 * Math.sin(x * 9 + t * 1.3 + y) * (1.2 - y / 2.35)); }
        p.needsUpdate = true; cg.computeVertexNormals();
      }
    },
  };
  Q.luz(0, 0);
  return Q;
}
