// Peças comuns dos gráficos 2D (estilo "holograma médico": azul-marinho, linhas azuis brilhantes, vermelho para perigo).
export const W = 1920, H = 1080;
export const COR = { azul: '#7fd0ff', azulF: '#2c86c9', verm: '#ff4d4d', roxo: '#b77bff', verde: '#6dffa0', amar: '#ffd166', lar: '#ff9f43', branco: '#eaf6ff', pele: '#f2c6a8' };
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const suave = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const sai = x => 1 - Math.pow(1 - clamp(x), 3);
export const faixa = (x, a, b) => clamp((x - a) / (b - a));          // 0 antes de a, 1 depois de b
export function rnd(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const FONTE = 'Etiqueta, "DejaVu Sans", "Liberation Sans", Arial, sans-serif';

/** fundo escuro com grade fina, poeira de luz e vinheta (perigo: puxa para o vermelho) */
export function fundo(c, t, { verm = 0, grade = 1 } = {}) {
  const g = c.createRadialGradient(W * 0.5, H * 0.45, 80, W * 0.5, H * 0.5, W * 0.75);
  g.addColorStop(0, verm ? '#2a0d14' : '#0d2740'); g.addColorStop(0.55, verm ? '#16070c' : '#08182a'); g.addColorStop(1, '#03080f');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  if (grade) {
    c.save(); c.strokeStyle = verm ? 'rgba(255,90,90,0.06)' : 'rgba(127,208,255,0.06)'; c.lineWidth = 1;
    const p = 60, o = (t * 12) % p; c.beginPath();
    for (let x = -p + o; x < W + p; x += p) { c.moveTo(x, 0); c.lineTo(x, H); }
    for (let y = -p + o * 0.5; y < H + p; y += p) { c.moveTo(0, y); c.lineTo(W, y); }
    c.stroke(); c.restore();
  }
  const r = rnd(7); c.save();
  for (let i = 0; i < 70; i++) {
    const x = (r() * W + t * (8 + r() * 14)) % W, y = (r() * H - t * (4 + r() * 8) + H * 4) % H, a = 0.08 + 0.18 * r();
    c.fillStyle = verm ? `rgba(255,140,140,${a})` : `rgba(150,215,255,${a})`; c.beginPath(); c.arc(x, y, 1 + r() * 2.2, 0, 7); c.fill();
  }
  c.restore();
}

/** traço com brilho */
export function brilho(c, cor, larg, desenho, blur = 18) {
  c.save(); c.strokeStyle = cor; c.lineWidth = larg; c.lineCap = 'round'; c.lineJoin = 'round';
  c.shadowColor = cor; c.shadowBlur = blur; desenho(); c.stroke(); c.shadowBlur = 0; c.restore();
}
export function circulo(c, x, y, r) { c.beginPath(); c.arc(x, y, Math.max(0.1, r), 0, Math.PI * 2); }
export function rret(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }

/** foto (placa 2304x1296) recortada para caber em (x,y,w,h), com zoom e centro em frações da placa */
export function foto(c, im, x, y, w, h, { r = 26, zoom = 1, cx = 0.5, cy = 0.5, borda = COR.azul, alfa = 1 } = {}) {
  if (!im) return;
  const asp = w / h; let sw = im.width / zoom, sh = sw / asp;
  if (sh > im.height / zoom) { sh = im.height / zoom; sw = sh * asp; }
  const sx = clamp(cx * im.width - sw / 2, 0, im.width - sw), sy = clamp(cy * im.height - sh / 2, 0, im.height - sh);
  c.save(); c.globalAlpha = alfa;
  c.shadowColor = 'rgba(0,0,0,0.6)'; c.shadowBlur = 40; rret(c, x, y, w, h, r); c.fillStyle = '#000'; c.fill(); c.shadowBlur = 0;
  rret(c, x, y, w, h, r); c.clip(); c.drawImage(im, sx, sy, sw, sh, x, y, w, h); c.restore();
  if (borda) { c.save(); c.globalAlpha = alfa; brilho(c, borda, 3, () => rret(c, x, y, w, h, r), 14); c.restore(); }
}

/** texto (só números e unidades) */
export function texto(c, s, x, y, { tam = 44, cor = COR.branco, alinha = 'center', peso = 'bold', brilhoCor = null } = {}) {
  c.save(); c.font = `${peso} ${tam}px ${FONTE}`; c.textAlign = alinha; c.textBaseline = 'middle'; c.fillStyle = cor;
  if (brilhoCor) { c.shadowColor = brilhoCor; c.shadowBlur = 16; }
  c.fillText(s, x, y); c.restore();
}

/** partículas que andam de A para B (fluxo); f = função posição(u) */
export function fluxo(c, n, t, cor, f, { vel = 0.5, tam = 5, seed = 1, alfa = 1 } = {}) {
  const r = rnd(seed); c.save(); c.fillStyle = cor; c.shadowColor = cor; c.shadowBlur = 12;
  for (let i = 0; i < n; i++) {
    const u = (r() + t * vel * (0.7 + 0.6 * r())) % 1, [x, y] = f(u, r());
    c.globalAlpha = alfa * Math.sin(Math.PI * u); circulo(c, x, y, tam * (0.6 + 0.6 * r())); c.fill();
  }
  c.restore();
}

// ------------------------------------------------------------------ corpo humano de frente (holograma)
// sistema local: corpo de 0..1000 de altura, centro x = 0; cabeça no topo. escala e posição por desenharCorpo.
export const PONTOS = {
  cabeca: [0, 95], cerebro: [0, 80], olho: [0, 100], boca: [0, 140], nariz: [0, 118], pescoco: [0, 185],
  coracao: [22, 300], pulmaoE: [-52, 290], pulmaoD: [52, 290], estomago: [28, 390], abdomen: [0, 440], rinsE: [-40, 420], rinsD: [40, 420],
  costas: [0, 400], maoE: [-205, 560], maoD: [205, 560], peE: [-62, 975], peD: [62, 975], joelhoE: [-58, 760], joelhoD: [58, 760],
  bracoE: [-160, 380], bracoD: [160, 380], coxaE: [-60, 640], coxaD: [60, 640], canelaE: [-60, 860], canelaD: [60, 860],
};
/** caminho da silhueta; queda (0..1) abaixa os braços (fraqueza), inch (0..1) incha o pé direito */
export function silhueta(c, { queda = 0, inch = 0 } = {}) {
  c.beginPath();
  c.ellipse(0, 95, 58, 74, 0, 0, Math.PI * 2);                                  // cabeça
  c.moveTo(-26, 160); c.lineTo(-26, 196); c.lineTo(26, 196); c.lineTo(26, 160);  // pescoço
  // tronco
  c.moveTo(-34, 192); c.bezierCurveTo(-110, 200, -128, 215, -132, 262);
  c.bezierCurveTo(-130, 340, -110, 400, -100, 470); c.bezierCurveTo(-112, 520, -118, 560, -110, 600);
  c.lineTo(110, 600); c.bezierCurveTo(118, 560, 112, 520, 100, 470); c.bezierCurveTo(110, 400, 130, 340, 132, 262);
  c.bezierCurveTo(128, 215, 110, 200, 34, 192); c.closePath();
  // braços (giram no ombro)
  for (const s of [-1, 1]) {
    const ang = s * lerp(0.16, 0.03, queda), ox = s * 122, oy = 232;
    const p = (x, y) => [ox + (x - ox) * Math.cos(ang) - (y - oy) * Math.sin(ang), oy + (x - ox) * Math.sin(ang) + (y - oy) * Math.cos(ang)];
    const pts = [[s * 112, 232], [s * 148, 236], [s * 162, 330], [s * 170, 430], [s * 176, 520], [s * 168, 560], [s * 150, 520], [s * 138, 430], [s * 124, 340]];
    pts.forEach((q, i) => { const [x, y] = p(...q); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.closePath();
    const [hx, hy] = p(s * 168, 568); c.moveTo(hx + 26, hy); c.ellipse(hx, hy, 24, 38, 0, 0, Math.PI * 2);
  }
  // pernas
  for (const s of [-1, 1]) {
    const k = s > 0 ? inch : 0;
    c.moveTo(s * 8, 590); c.lineTo(s * 106, 590); c.bezierCurveTo(s * 104, 700, s * (92 + 14 * k), 800, s * (86 + 16 * k), 930);
    c.lineTo(s * (92 + 26 * k), 985); c.lineTo(s * (28 - 8 * k), 990); c.lineTo(s * (36 - 6 * k), 930); c.bezierCurveTo(s * 30, 800, s * 18, 700, s * 8, 600); c.closePath();
  }
}
/** desenha o corpo em (cx, cy-topo) com altura h; devolve função que converte ponto local -> tela */
export function desenharCorpo(c, cx, topo, h, { cor = COR.azul, enchimento = 'rgba(60,150,220,0.16)', queda = 0, inch = 0, tremor = 0, t = 0 } = {}) {
  const s = h / 1000, dx = tremor * Math.sin(t * 61) * 4, dy = tremor * Math.cos(t * 47) * 3;
  const tela = (x, y) => [cx + dx + x * s, topo + dy + y * s];
  c.save(); c.translate(cx + dx, topo + dy); c.scale(s, s);
  silhueta(c, { queda, inch });
  const g = c.createLinearGradient(0, 0, 0, 1000); g.addColorStop(0, enchimento); g.addColorStop(1, 'rgba(20,60,110,0.10)');
  c.fillStyle = g; c.fill('nonzero');
  c.strokeStyle = cor; c.lineWidth = 3.2 / s; c.shadowColor = cor; c.shadowBlur = 18; c.stroke(); c.shadowBlur = 0;
  // linhas internas de "scanner"
  c.globalAlpha = 0.18; c.strokeStyle = cor; c.lineWidth = 1 / s;
  for (let y = 40; y < 1000; y += 22) { c.beginPath(); c.moveTo(-140, y); c.lineTo(140, y); c.stroke(); }
  c.restore();
  return { tela, s };
}
/** mancha brilhante (dor, calor, inchaço) em coordenadas de tela */
export function mancha(c, x, y, r, cor, a = 1) {
  c.save(); const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, cor); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.globalAlpha = a; c.globalCompositeOperation = 'lighter'; c.fillStyle = g; circulo(c, x, y, r); c.fill(); c.restore();
}
/** ondas concêntricas saindo de (x,y) */
export function ondas(c, x, y, t, cor, { n = 3, r0 = 20, r1 = 120, vel = 1.2, larg = 3 } = {}) {
  for (let i = 0; i < n; i++) {
    const u = (t * vel + i / n) % 1; c.save(); c.globalAlpha = 1 - u; brilho(c, cor, larg, () => circulo(c, x, y, lerp(r0, r1, u)), 10); c.restore();
  }
}
/** raios de dor (ziguezague) ao redor de (x,y) */
export function raiosDor(c, x, y, t, r = 90, cor = COR.verm, n = 7) {
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2 + 0.3, pul = 0.6 + 0.4 * Math.sin(t * 9 + i * 2);
    brilho(c, cor, 4, () => {
      c.beginPath(); const r0 = r * 0.55, r1 = r * (0.9 + 0.35 * pul);
      c.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0);
      c.lineTo(x + Math.cos(a + 0.12) * lerp(r0, r1, 0.5), y + Math.sin(a + 0.12) * lerp(r0, r1, 0.5));
      c.lineTo(x + Math.cos(a - 0.06) * lerp(r0, r1, 0.7), y + Math.sin(a - 0.06) * lerp(r0, r1, 0.7));
      c.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1);
    }, 14);
  }
}

// ------------------------------------------------------------------ morcego (silhueta) e água-viva 2D
export function morcego(c, x, y, esc, bat, { cor = '#0b0b10', pousado = 0 } = {}) {
  c.save(); c.translate(x, y); c.scale(esc, esc); c.fillStyle = cor;
  const asa = lerp(Math.sin(bat) * 0.9, -0.9, pousado);       // ângulo das asas
  for (const s of [-1, 1]) {
    c.save(); c.scale(s, 1); c.rotate(-asa * 0.6);
    c.beginPath(); c.moveTo(6, -4);
    c.quadraticCurveTo(40, -40, 95, -18 * (1 - pousado));
    c.quadraticCurveTo(85, -4, 92, 10); c.quadraticCurveTo(72, 2, 66, 14); c.quadraticCurveTo(50, 4, 40, 16); c.quadraticCurveTo(26, 6, 8, 10);
    c.closePath(); c.fill(); c.restore();
  }
  c.beginPath(); c.ellipse(0, 4, 12, 18, 0, 0, Math.PI * 2); c.fill();            // corpo
  c.beginPath(); c.arc(0, -14, 9, 0, Math.PI * 2); c.fill();                        // cabeça
  c.beginPath(); c.moveTo(-8, -18); c.lineTo(-11, -32); c.lineTo(-2, -21); c.moveTo(8, -18); c.lineTo(11, -32); c.lineTo(2, -21); c.fill(); // orelhas
  c.restore();
}
export function aguaViva(c, x, y, tam, t, { alfa = 1 } = {}) {
  c.save(); c.translate(x, y); c.globalAlpha = alfa;
  const pul = 1 + 0.08 * Math.sin(t * 6), w = tam * pul, h = tam * 1.15 / pul;
  const g = c.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, 'rgba(190,235,255,0.55)'); g.addColorStop(1, 'rgba(120,200,255,0.18)');
  c.fillStyle = g; c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, [w * 0.45, w * 0.45, w * 0.12, w * 0.12]); c.fill();
  c.strokeStyle = 'rgba(220,245,255,0.9)'; c.lineWidth = Math.max(1, tam * 0.03); c.shadowColor = '#bfe9ff'; c.shadowBlur = 10; c.stroke();
  // pintas de veneno no sino
  const r = rnd(3); c.fillStyle = 'rgba(255,255,255,0.8)';
  for (let i = 0; i < 18; i++) { circulo(c, (r() - 0.5) * w * 0.8, (r() - 0.6) * h * 0.8, tam * 0.025); c.fill(); }
  // 4 tentáculos com "pérolas"
  for (let i = 0; i < 4; i++) {
    const bx = lerp(-w * 0.42, w * 0.42, i / 3); c.beginPath(); c.moveTo(bx, h / 2);
    for (let k = 1; k <= 20; k++) c.lineTo(bx + Math.sin(t * 2 + k * 0.4 + i) * tam * 0.06, h / 2 + k * tam * 0.12);
    c.strokeStyle = 'rgba(220,240,255,0.6)'; c.lineWidth = Math.max(1, tam * 0.02); c.stroke();
    for (let k = 2; k <= 20; k += 2) { circulo(c, bx + Math.sin(t * 2 + k * 0.4 + i) * tam * 0.06, h / 2 + k * tam * 0.12, tam * (k % 4 ? 0.025 : 0.04)); c.fillStyle = 'rgba(255,255,255,0.85)'; c.fill(); }
  }
  c.restore();
}
