// Texturas procedurais (canvas) do cemitério: corte do solo em camadas, terra revolvida, grama molhada, madeira de mogno, cetim pregueado,
// granito com musgo e o número do contador. Tudo determinístico (mesma semente = mesma imagem).
import * as THREE from 'three';
import { mulberry32 } from './util.js';

function tex(w, h, desenhar, { srgb = true, repete = false } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); desenhar(g, w, h, c);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repete) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
// canvas de relevo (tons de cinza) a partir de uma cor de canvas
function relevo(fonte, { contraste = 1.3 } = {}) {
  const c = document.createElement('canvas'); c.width = fonte.width; c.height = fonte.height; const g = c.getContext('2d');
  g.filter = `grayscale(1) contrast(${contraste})`; g.drawImage(fonte, 0, 0); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return t;
}
const rgb = (r, g, b, a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;
function grãos(g, w, h, rnd, n, cor, tam = [0.5, 2.2], alfa = [0.1, 0.5]) {
  for (let i = 0; i < n; i++) { const s = tam[0] + rnd() * (tam[1] - tam[0]); g.fillStyle = cor(rnd, alfa[0] + rnd() * (alfa[1] - alfa[0])); g.fillRect(rnd() * w, rnd() * h, s, s); }
}
function pedra(g, x, y, r, rnd, base) {
  const n = 9, pts = []; for (let i = 0; i < n; i++) { const a = i / n * 6.283, k = r * (0.7 + 0.45 * rnd()); pts.push([x + Math.cos(a) * k * 1.25, y + Math.sin(a) * k * 0.85]); }
  const [cr, cg, cb] = base; const gr = g.createLinearGradient(x - r, y - r, x + r, y + r);
  gr.addColorStop(0, rgb(cr * 1.35, cg * 1.35, cb * 1.35)); gr.addColorStop(0.6, rgb(cr, cg, cb)); gr.addColorStop(1, rgb(cr * 0.45, cg * 0.45, cb * 0.45));
  g.fillStyle = gr; g.beginPath(); pts.forEach(([a, b], i) => i ? g.lineTo(a, b) : g.moveTo(a, b)); g.closePath(); g.fill();
  g.strokeStyle = 'rgba(10,6,3,0.55)'; g.lineWidth = Math.max(1, r * 0.08); g.stroke();
  g.fillStyle = 'rgba(255,240,220,0.10)'; g.beginPath(); g.ellipse(x - r * 0.3, y - r * 0.3, r * 0.35, r * 0.18, -0.6, 0, 6.28); g.fill();
}
function raiz(g, x, y, comp, ang, esp, rnd, prof = 0) {
  g.strokeStyle = rgb(120 + rnd() * 40, 88 + rnd() * 25, 60, 0.85); g.lineCap = 'round';
  let px = x, py = y, a = ang;
  for (let i = 0; i < 26; i++) {
    a += (rnd() - 0.5) * 0.45; const nx = px + Math.cos(a) * comp / 26, ny = py + Math.sin(a) * comp / 26;
    g.lineWidth = Math.max(0.6, esp * (1 - i / 30)); g.beginPath(); g.moveTo(px, py); g.lineTo(nx, ny); g.stroke();
    if (prof < 2 && rnd() < 0.12) raiz(g, nx, ny, comp * 0.45, a + (rnd() - 0.5) * 1.6, esp * 0.55, rnd, prof + 1);
    px = nx; py = ny;
  }
}

/** Corte do solo: cobre x∈[-L/2, L/2] e y∈[-H, 0] (topo = superfície). Camadas: húmus, terra escura, subsolo e argila avermelhada. */
export function texCorteSolo({ L = 8, H = 4, px = 340 } = {}) {
  const W = Math.round(L * px), Hp = Math.round(H * px), rnd = mulberry32(21); let fonte;
  const cor = tex(W, Hp, (g, w, h, c) => {
    fonte = c;
    const camadas = [[0, [36, 25, 17]], [0.28, [46, 32, 21]], [0.85, [74, 52, 34]], [1.65, [104, 62, 38]], [2.6, [96, 58, 40]], [H, [80, 50, 36]]];
    // fundo em faixas onduladas
    for (let x = 0; x < w; x += 2) {
      for (let k = 0; k < camadas.length - 1; k++) {
        const y0 = (camadas[k][0] + (k ? 0.06 * Math.sin(x / px * 2.1 + k * 3) + 0.03 * Math.sin(x / px * 7.7 + k) : 0)) * px;
        const y1 = (camadas[k + 1][0] + 0.06 * Math.sin(x / px * 2.1 + (k + 1) * 3) + 0.03 * Math.sin(x / px * 7.7 + k + 1)) * px;
        const gr = g.createLinearGradient(0, y0, 0, y1); const a = camadas[k][1], b = camadas[k + 1][1];
        gr.addColorStop(0, rgb(...a)); gr.addColorStop(0.75, rgb(...a.map((v, i) => (v * 3 + b[i]) / 4))); gr.addColorStop(1, rgb(...b));
        g.fillStyle = gr; g.fillRect(x, y0, 2, y1 - y0 + 1);
      }
    }
    // manchas e grãos
    for (let i = 0; i < 1400; i++) { const x = rnd() * w, y = rnd() * h, r = 10 + rnd() * 40; const gr = g.createRadialGradient(x, y, 0, x, y, r); const c = rnd() < 0.5 ? '0,0,0' : '255,220,180'; gr.addColorStop(0, `rgba(${c},0.07)`); gr.addColorStop(1, `rgba(${c},0)`); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    grãos(g, w, h, rnd, 160000, (r, a) => r() < 0.5 ? rgb(15, 10, 6, a) : rgb(190, 150, 110, a * 0.5));
    // cascalho e pedras (mais fundo = mais pedra)
    for (let i = 0; i < 3200; i++) { const y = Math.pow(rnd(), 0.8) * h, x = rnd() * w, prof = y / px; const r = (1.2 + rnd() * (prof > 1.4 ? 7 : 4)) * (rnd() < 0.03 ? 2.4 : 1);
      const v = rnd(); const base = prof > 1.6 ? [96 + v * 30, 76 + v * 22, 62 + v * 16] : [84 + v * 40, 78 + v * 34, 70 + v * 28]; pedra(g, x, y, r, rnd, base); }
    // raízes que descem da superfície, mais densas em cima
    for (let i = 0; i < 40; i++) raiz(g, rnd() * w, rnd() * 0.05 * px, (0.4 + rnd() * 1.4) * px, Math.PI / 2 + (rnd() - 0.5) * 0.9, 2 + rnd() * 5, rnd);
    for (let i = 0; i < 220; i++) { g.strokeStyle = 'rgba(160,120,80,0.35)'; g.lineWidth = 0.8; const x = rnd() * w, y = rnd() * 0.9 * px; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + 10, y + 20, x - 12, y + 40, x + (rnd() - 0.5) * 30, y + 60 + rnd() * 60); g.stroke(); }
    // galerias de minhoca (canais escuros) e minhocas
    for (let i = 0; i < 90; i++) { const x = rnd() * w, y = (0.1 + rnd() * 1.6) * px; g.strokeStyle = 'rgba(12,7,4,0.55)'; g.lineWidth = 3 + rnd() * 4; g.beginPath(); g.moveTo(x, y);
      g.bezierCurveTo(x + (rnd() - 0.5) * 80, y + 30, x + (rnd() - 0.5) * 80, y + 60, x + (rnd() - 0.5) * 60, y + 90 + rnd() * 50); g.stroke(); }
    for (let i = 0; i < 16; i++) { const x = rnd() * w, y = (0.15 + rnd() * 1.1) * px; g.strokeStyle = 'rgba(176,96,92,0.95)'; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y);
      g.bezierCurveTo(x + 14, y - 8, x + 22, y + 12, x + 38, y + 4); g.stroke(); g.strokeStyle = 'rgba(230,170,160,0.5)'; g.lineWidth = 1.5; g.stroke(); }
    // linha de grama/raiz fina no topo
    g.fillStyle = 'rgba(20,30,12,1)'; g.fillRect(0, 0, w, 0.025 * px);
  });
  return { map: cor, bump: relevo(fonte) };
}

/** Terra revolvida (a cova cheia): torrões das camadas misturadas, mais solta e escura. */
export function texTerraRevolvida({ L = 2.6, H = 2.2, px = 340 } = {}) {
  const W = Math.round(L * px), Hp = Math.round(H * px), rnd = mulberry32(33); let fonte;
  const cor = tex(W, Hp, (g, w, h, c) => {
    fonte = c; g.fillStyle = rgb(48, 34, 23); g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const x = rnd() * w, y = rnd() * h, r = 6 + rnd() * 30; const k = rnd();
      g.fillStyle = k < 0.35 ? rgb(34, 24, 16, 0.85) : k < 0.7 ? rgb(76, 52, 34, 0.8) : rgb(104, 64, 40, 0.75);
      g.beginPath(); g.ellipse(x, y, r, r * (0.6 + 0.3 * rnd()), rnd() * 3, 0, 6.28); g.fill();
      g.strokeStyle = 'rgba(10,6,3,0.18)'; g.lineWidth = 1; g.stroke(); }
    grãos(g, w, h, rnd, 70000, (r, a) => r() < 0.5 ? rgb(10, 7, 4, a) : rgb(170, 130, 95, a * 0.5));
    for (let i = 0; i < 260; i++) pedra(g, rnd() * w, rnd() * h, 2 + rnd() * 8, rnd, [100, 90, 80]);
  });
  return { map: cor, bump: relevo(fonte) };
}

export function texGrama() {
  const rnd = mulberry32(5); let fonte;
  const cor = tex(1024, 1024, (g, w, h, c) => {
    fonte = c; g.fillStyle = '#1a2414'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26000; i++) { const x = rnd() * w, y = rnd() * h, l = 6 + rnd() * 16, a = -Math.PI / 2 + (rnd() - 0.5) * 0.9;
      g.strokeStyle = rnd() < 0.15 ? rgb(70, 64, 34, 0.8) : rgb(30 + rnd() * 30, 52 + rnd() * 40, 24 + rnd() * 18, 0.85); g.lineWidth = 1 + rnd();
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
    for (let i = 0; i < 300; i++) { g.fillStyle = 'rgba(40,28,18,0.35)'; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 8 + rnd() * 20, 5 + rnd() * 12, 0, 0, 6.28); g.fill(); }
  }, { repete: true });
  const b = relevo(fonte); b.wrapS = b.wrapT = THREE.RepeatWrapping;
  return { map: cor, bump: b };
}

/** mogno envernizado (veios ao longo de u) */
export function texMogno({ escuro = 1 } = {}) {
  const rnd = mulberry32(77);
  return tex(1024, 512, (g, w, h) => {
    g.fillStyle = rgb(74 * escuro, 26 * escuro, 16 * escuro); g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 1) { const v = Math.sin(y * 0.09 + Math.sin(y * 0.013) * 6) * 0.5 + 0.5; g.fillStyle = rgb(40 + 60 * v, 12 + 22 * v, 8 + 12 * v, 0.35); g.fillRect(0, y, w, 1); }
    for (let i = 0; i < 260; i++) { const y = rnd() * h; g.strokeStyle = rgb(26, 8, 5, 0.25 + rnd() * 0.3); g.lineWidth = 0.6 + rnd() * 1.6; g.beginPath(); g.moveTo(0, y);
      for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 4 + (rnd() - 0.5) * 2); g.stroke(); }
    for (let i = 0; i < 6; i++) { const x = rnd() * w, y = rnd() * h; for (let k = 0; k < 9; k++) { g.strokeStyle = 'rgba(30,8,4,0.25)'; g.beginPath(); g.ellipse(x, y, 30 - k * 3, 8 - k * 0.8, 0, 0, 6.28); g.stroke(); } }
  }, { repete: true });
}
/** cetim pregueado (pregas verticais em v) */
export function texCetim() {
  return tex(512, 512, (g, w, h) => {
    for (let x = 0; x < w; x++) { const v = Math.pow(Math.abs(Math.sin(x / w * Math.PI * 14)), 0.6); g.fillStyle = rgb(170 + 70 * v, 164 + 70 * v, 150 + 66 * v); g.fillRect(x, 0, 1, h); }
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,0.08)'); gr.addColorStop(1, 'rgba(0,0,0,0.12)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }, { repete: true });
}
/** granito velho com musgo e liquen */
export function texGranito({ semente = 3, musgo = 0.5 } = {}) {
  const rnd = mulberry32(semente);
  return tex(512, 512, (g, w, h) => {
    g.fillStyle = rgb(92, 92, 96); g.fillRect(0, 0, w, h);
    grãos(g, w, h, rnd, 40000, (r, a) => { const k = r(); return k < 0.4 ? rgb(30, 30, 34, a) : k < 0.8 ? rgb(160, 158, 160, a) : rgb(120, 96, 80, a); }, [0.6, 2.6], [0.2, 0.7]);
    for (let i = 0; i < 90 * musgo; i++) { const x = rnd() * w, y = h * (0.45 + rnd() * 0.55), r = 6 + rnd() * 30; g.fillStyle = rgb(48 + rnd() * 30, 70 + rnd() * 30, 28, 0.35 + rnd() * 0.4); g.beginPath(); g.ellipse(x, y, r, r * 0.7, 0, 0, 6.28); g.fill(); }
    for (let i = 0; i < 40; i++) { g.fillStyle = rgb(170, 170, 120, 0.25); g.beginPath(); g.arc(rnd() * w, rnd() * h, 2 + rnd() * 8, 0, 6.28); g.fill(); }
    for (let i = 0; i < 6; i++) { g.strokeStyle = 'rgba(20,20,20,0.35)'; g.lineWidth = 1; g.beginPath(); let x = rnd() * w, y = 0; g.moveTo(x, y); while (y < h) { x += (rnd() - 0.5) * 20; y += 10 + rnd() * 20; g.lineTo(x, y); } g.stroke(); }
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(20,18,10,0.5)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }, { repete: true });
}
/** letreiro do contador gravado no corte do solo: texto em relevo claro com brilho quente */
export function texContador(txt, { w = 1024, h = 256 } = {}) {
  return tex(w, h, (g) => {
    g.clearRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = `900 ${h * 0.56}px "DejaVu Sans", Arial, sans-serif`;
    g.shadowColor = 'rgba(255,150,60,0.9)'; g.shadowBlur = h * 0.12; g.fillStyle = 'rgba(255,200,140,0.92)'; g.fillText(txt, w / 2, h / 2);
    g.shadowBlur = 0; g.fillStyle = 'rgba(255,236,210,0.95)'; g.fillText(txt, w / 2, h / 2);
  });
}
export { tex };
