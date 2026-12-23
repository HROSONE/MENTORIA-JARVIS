// Gráficos 2D do corpo humano: sintomas, pulmões, coração, pressão, rins, rosto, consciência, eliminar a toxina, checar o corpo.
import { W, H, COR, clamp, lerp, suave, sai, faixa, rnd, fundo, brilho, circulo, rret, texto, fluxo, PONTOS, silhueta, desenharCorpo, mancha, ondas, raiosDor } from './base.js';

// ------------------------------------------------------------------ órgãos
export function formaCoracao(c, x, y, r) {
  c.beginPath(); c.moveTo(x, y + r * 0.95);
  c.bezierCurveTo(x - r * 1.25, y + r * 0.1, x - r * 1.05, y - r * 0.95, x, y - r * 0.38);
  c.bezierCurveTo(x + r * 1.05, y - r * 0.95, x + r * 1.25, y + r * 0.1, x, y + r * 0.95); c.closePath();
}
export function desenharPulmoes(c, x, y, esc, exp, cor = COR.azul, alfa = 0.85) {
  c.save(); c.translate(x, y); c.scale(esc, esc); c.globalAlpha = alfa;
  brilho(c, cor, 6, () => { c.beginPath(); c.moveTo(0, -150); c.lineTo(0, -40); c.moveTo(0, -40); c.lineTo(-40, 0); c.moveTo(0, -40); c.lineTo(40, 0); }, 14);
  for (const s of [-1, 1]) {
    c.save(); c.scale(s * (1 + exp * 0.1), 1 + exp * 0.08);
    c.beginPath(); c.moveTo(22, -60); c.bezierCurveTo(70, -150, 150, -90, 160, 10); c.bezierCurveTo(170, 110, 150, 170, 90, 175);
    c.bezierCurveTo(40, 178, 24, 140, 22, 90); c.closePath();
    const g = c.createLinearGradient(0, -120, 0, 180); g.addColorStop(0, cor + 'aa'); g.addColorStop(1, cor + '33');
    c.fillStyle = g; c.fill(); c.lineWidth = 4; c.strokeStyle = cor; c.shadowColor = cor; c.shadowBlur = 16; c.stroke(); c.shadowBlur = 0;
    c.globalAlpha *= 0.5; c.lineWidth = 2;                                   // brônquios
    for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(40, -10 + i * 4); c.quadraticCurveTo(80, 10 + i * 18, 70 + i * 12, 40 + i * 22); c.stroke(); }
    c.restore();
  }
  c.restore();
}
function rim(c, x, y, r, cor, a) {
  c.save(); c.globalAlpha = a; c.beginPath(); c.ellipse(x, y, r * 0.62, r, 0, 0, Math.PI * 2); c.fillStyle = cor + '55'; c.fill();
  brilho(c, cor, 4, () => { c.beginPath(); c.ellipse(x, y, r * 0.62, r, 0, 0, Math.PI * 2); }, 16);
  c.restore();
}
/** cabeça de perfil olhando para a direita, topo em (x,y), altura h */
export function perfil(c, x, y, h, { cor = COR.azul, boca = 0 } = {}) {
  const s = h / 600; c.save(); c.translate(x, y); c.scale(s, s);
  c.beginPath(); c.moveTo(-170, 160); c.bezierCurveTo(-190, 20, -80, -20, 20, 0); c.bezierCurveTo(120, 20, 160, 90, 165, 170);
  c.lineTo(172, 215); c.quadraticCurveTo(215, 255, 205, 275); c.lineTo(178, 282);   // testa e nariz
  c.lineTo(182, 305 - boca * 4); c.quadraticCurveTo(190, 312, 180, 320 + boca * 10); c.lineTo(178, 336 + boca * 10);  // lábios
  c.quadraticCurveTo(186, 372, 150, 392); c.quadraticCurveTo(110, 405, 70, 400);          // queixo
  c.lineTo(50, 470); c.lineTo(-90, 470); c.bezierCurveTo(-110, 380, -190, 330, -170, 160); c.closePath();
  c.fillStyle = 'rgba(60,150,220,0.16)'; c.fill(); c.strokeStyle = cor; c.lineWidth = 4 / s * s; c.lineWidth = 5; c.shadowColor = cor; c.shadowBlur = 18; c.stroke();
  c.restore();
  return (px, py) => [x + px * s, y + py * s];
}

// ------------------------------------------------------------------ corpo com sintomas
const FOCO = { dormencia: ['maoD', 1.45], dor_mao: ['maoD', 1.7], costas: ['costas', 1.4], abdomen: ['abdomen', 1.45], vomito: ['estomago', 1.25],
  suor: ['cabeca', 1.25], dor_pe: ['peD', 1.9], inchaco: ['peD', 1.8], cabeca: ['cabeca', 1.5], hematomas: ['coxaE', 1.1], febre: ['coracao', 1.05] };

export function corpo(c, s) {
  const { p, lt, a } = s, ef = a.ef, verm = !!a.p;
  fundo(c, lt, { verm });
  const cx = W * 0.5, topo = 70, h = 940;
  // câmera: aproxima devagar do ponto afetado
  const [nome, zf] = FOCO[ef] || ['coracao', 1.08], pt = PONTOS[nome], escH = h / 1000;
  const fx = cx + pt[0] * escH, fy = topo + pt[1] * escH, z = lerp(1, zf, sai(Math.min(1, lt / 2.2)));
  c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-lerp(W / 2, fx, (z - 1) / (zf - 1 || 1) * 0.85), -lerp(H / 2, fy, (z - 1) / (zf - 1 || 1) * 0.85));
  const ruim = ['paralisia', 'pavor', 'alerta', 'hemorragia'].includes(ef);
  const corL = ef === 'pavor' || ef === 'alerta' ? COR.verm : COR.azul;
  const queda = ef === 'fraqueza' ? suave(lt / 1.6) : 0, inch = ef === 'inchaco' ? sai(lt / 1.2) : 0;
  const tremor = ef === 'ansiedade' ? 1 : ef === 'pavor' ? 1.4 : 0;
  const { tela, s: es } = desenharCorpo(c, cx, topo, h, { cor: corL, queda, inch, tremor, t: lt, enchimento: ef === 'fraqueza' ? `rgba(60,150,220,${0.16 - 0.1 * queda})` : undefined });
  const P = n => tela(...PONTOS[n]);
  const clipCorpo = () => { c.translate(cx, topo); c.scale(es, es); silhueta(c, { queda, inch }); c.setTransform(c.getTransform()); };
  const dentro = (fn) => { c.save(); const m = c.getTransform(); c.translate(cx, topo); c.scale(es, es); silhueta(c, { queda, inch }); c.clip(); c.setTransform(m); fn(); c.restore(); };
  const bate = (bpm) => Math.pow(Math.max(0, Math.sin(lt * bpm / 60 * Math.PI * 2)), 6);
  // coração sempre presente, discreto
  const [hx, hy] = P('coracao'); const bpm = ef === 'pavor' || ef === 'ansiedade' ? 150 : ef === 'leve' ? 70 : 85;
  c.save(); c.globalAlpha = 0.85; formaCoracao(c, hx, hy, 30 * (1 + 0.18 * bate(bpm))); c.fillStyle = (ef === 'pavor' || ef === 'ansiedade' || ruim) ? '#ff5a5a' : '#ff7a8a'; c.shadowColor = '#ff4d4d'; c.shadowBlur = 20; c.fill(); c.restore();

  if (ef === 'paralisia') {
    // nervos com sinais que param; o cinza sobe dos pés e das mãos
    const nervos = [['cabeca', 'pescoco'], ['pescoco', 'abdomen'], ['pescoco', 'maoE'], ['pescoco', 'maoD'], ['abdomen', 'peE'], ['abdomen', 'peD']];
    for (const [a1, b1] of nervos) {
      const [x1, y1] = P(a1), [x2, y2] = P(b1);
      brilho(c, 'rgba(255,220,120,0.5)', 2, () => { c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); }, 6);
      fluxo(c, 4, lt, '#ffe08a', u => [lerp(x1, x2, u), lerp(y1, y2, u)], { vel: 0.9 * (1 - p), tam: 5, seed: x2 | 0, alfa: 1 - suave(p * 1.3) });
    }
    dentro(() => { const yc = lerp(H + 40, 120, suave(p * 1.1)); const g = c.createLinearGradient(0, yc - 120, 0, yc); g.addColorStop(0, 'rgba(120,130,145,0)'); g.addColorStop(1, 'rgba(150,160,175,0.62)'); c.fillStyle = g; c.fillRect(0, yc - 120, W, H * 2); });
    const [lx, ly] = P('pulmaoE'); desenharPulmoes(c, (lx + P('pulmaoD')[0]) / 2, ly + 10, 0.42, Math.sin(lt * 2.2) * (1 - p) , p > 0.6 ? '#9aa7b5' : COR.azul, 0.7);
  }
  if (ef === 'dormencia' || ef === 'leve') {
    const [x1, y1] = P('maoD'), [x2, y2] = P('bracoD'), [x3, y3] = P('pescoco'), alcance = ef === 'leve' ? 0.15 : sai(p);
    const r = rnd(4); c.save(); c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 90; i++) {
      const u = r() * alcance, j = r(); const x = u < 0.5 ? lerp(x1, x2, u * 2) : lerp(x2, x3, u * 2 - 1), y = u < 0.5 ? lerp(y1, y2, u * 2) : lerp(y2, y3, u * 2 - 1);
      const pis = 0.5 + 0.5 * Math.sin(lt * 18 + i * 3.1); c.fillStyle = `rgba(180,225,255,${0.7 * pis})`; circulo(c, x + (j - 0.5) * 40, y + (r() - 0.5) * 30, 2 + 3 * pis); c.fill();
    }
    c.restore();
    if (ef === 'leve') mancha(c, x1, y1, 40, 'rgba(255,90,90,0.6)', 0.5 + 0.2 * Math.sin(lt * 3));
  }
  if (ef === 'dor_mao') { const [x, y] = P('maoD'); mancha(c, x, y, 80, 'rgba(255,60,60,0.9)', 0.7 + 0.3 * Math.sin(lt * 8)); raiosDor(c, x, y, lt, 90); }
  if (ef === 'costas' || ef === 'abdomen') {
    const [x, y] = P(ef); const pul = 0.75 + 0.25 * Math.sin(lt * 7);
    mancha(c, x, y, 160 * pul, 'rgba(255,50,50,0.95)', 0.9); raiosDor(c, x, y, lt, 150);
    if (ef === 'costas') { brilho(c, 'rgba(255,120,120,0.8)', 5, () => { c.beginPath(); const [a1, b1] = P('pescoco'); c.moveTo(a1, b1 + 20); c.lineTo(x, y + 80); }, 12); }
  }
  if (ef === 'vomito') {
    const [x, y] = P('estomago'), [mx, my] = P('boca');
    c.save(); c.translate(x, y); c.rotate(lt * 2); for (let i = 0; i < 3; i++) { brilho(c, '#9cff7a', 4, () => { c.beginPath(); c.arc(0, 0, 30 + i * 18, i, i + 3.5); }, 12); } c.restore();
    mancha(c, x, y, 90, 'rgba(140,255,110,0.8)', 0.6);
    fluxo(c, 10, lt, '#a8ff8a', u => [lerp(x, mx, u) + Math.sin(u * 12 + lt * 6) * 8, lerp(y, my, u)], { vel: 0.8, tam: 7, seed: 9 });
  }
  if (ef === 'suor') {
    const r = rnd(11); c.save();
    for (let i = 0; i < 26; i++) {
      const [bx, by] = P(r() < 0.5 ? 'cabeca' : 'pescoco'), ox = (r() - 0.5) * (r() < 0.5 ? 110 : 240), u = (lt * (0.35 + 0.3 * r()) + r()) % 1;
      const x = bx + ox, y = by - 40 + u * 220; c.globalAlpha = Math.sin(Math.PI * u);
      c.fillStyle = 'rgba(170,225,255,0.95)'; c.beginPath(); c.moveTo(x, y - 14); c.quadraticCurveTo(x + 9, y + 2, x, y + 8); c.quadraticCurveTo(x - 9, y + 2, x, y - 14); c.fill();
    }
    c.restore();
  }
  if (ef === 'ansiedade' || ef === 'pavor') {
    const [x, y] = P('cabeca'); ondas(c, x, y, lt, ef === 'pavor' ? COR.verm : COR.amar, { n: 3, r0: 70, r1: 200, vel: 1.6 });
    ondas(c, hx, hy, lt, COR.verm, { n: 2, r0: 30, r1: 110, vel: 2.5 });
    if (ef === 'pavor') dentro(() => { c.fillStyle = `rgba(255,30,30,${0.18 + 0.1 * bate(150)})`; c.fillRect(0, 0, W, H); });
  }
  if (ef === 'alerta' || ef === 'sindrome') {
    const pts = ef === 'sindrome' ? ['costas', 'abdomen', 'cabeca', 'coracao', 'estomago'] : ['coracao'];
    pts.forEach((n, i) => { const k = ef === 'sindrome' ? faixa(lt, i * 0.3, i * 0.3 + 0.3) : 1; if (!k) return; const [x, y] = P(n); mancha(c, x + (n === 'costas' ? -40 : 0), y, 110 * k, 'rgba(255,60,60,0.9)', 0.8 * k); ondas(c, x, y, lt + i * 0.2, COR.verm, { n: 2, r0: 20, r1: 120 }); });
    if (ef === 'alerta') ondas(c, W / 2, H * 0.48, lt, COR.verm, { n: 3, r0: 300, r1: 620, vel: 0.8, larg: 4 });
  }
  if (ef === 'dor_pe' || ef === 'inchaco') { const [x, y] = P('peD'); mancha(c, x + 10, y - 20, 70 + 60 * inch, 'rgba(255,60,60,0.95)', 0.85); raiosDor(c, x + 10, y - 20, lt, 70 + 40 * inch); }
  if (ef === 'fraqueza') { for (const n of ['maoE', 'maoD']) { const [x, y] = P(n); mancha(c, x, y + 20 * queda, 60, 'rgba(140,160,190,0.6)', queda); } }
  if (ef === 'hematomas' || ef === 'manchas') {
    const r = rnd(ef === 'manchas' ? 21 : 13), n = ef === 'manchas' ? 90 : 26; const zonas = ['bracoE', 'bracoD', 'coxaE', 'coxaD', 'canelaE', 'canelaD', 'abdomen', 'coracao'];
    dentro(() => { for (let i = 0; i < n; i++) {
      const t0 = r() * 1.4, k = faixa(lt, t0, t0 + 0.5), [x, y] = P(zonas[(r() * zonas.length) | 0]), ox = (r() - 0.5) * 90, oy = (r() - 0.5) * 120;
      if (ef === 'hematomas') mancha(c, x + ox, y + oy, (60 + r() * 50) * k, 'rgba(110,40,170,0.95)', k);
      else { c.fillStyle = `rgba(255,70,80,${0.85 * k})`; circulo(c, x + ox, y + oy, (8 + r() * 9) * k); c.fill(); }
    } });
  }
  if (ef === 'hemorragia') {
    dentro(() => { for (const [n, d] of [['abdomen', 0], ['estomago', 0.3], ['pulmaoE', 0.6], ['cerebro', 0.9], ['coxaD', 1.2]]) { const [x, y] = P(n), k = faixa(lt, d, d + 1.4); mancha(c, x, y, 170 * k, 'rgba(200,10,25,0.95)', 0.95 * k); } });
  }
  if (ef === 'febre') {
    dentro(() => { const g = c.createLinearGradient(0, H, 0, 0); g.addColorStop(0, `rgba(255,200,60,${0.35 * sai(p)})`); g.addColorStop(1, `rgba(255,40,40,${0.6 * sai(p)})`); c.fillStyle = g; c.fillRect(0, 0, W, H); });
    // termômetro à direita (sem número)
    const tx = W / 2 + 330, ty = 230, th = 520, nivel = lerp(0.35, 0.92, sai(p));
    c.save(); rret(c, tx - 22, ty, 44, th, 22); c.fillStyle = 'rgba(255,255,255,0.08)'; c.fill(); brilho(c, COR.branco, 3, () => rret(c, tx - 22, ty, 44, th, 22));
    circulo(c, tx, ty + th + 30, 46); c.fillStyle = '#ff4040'; c.shadowColor = '#ff4040'; c.shadowBlur = 24; c.fill();
    rret(c, tx - 10, ty + th * (1 - nivel), 20, th * nivel + 20, 10); c.fill(); c.restore();
    for (let i = 1; i < 10; i++) brilho(c, 'rgba(255,255,255,0.5)', 2, () => { c.beginPath(); c.moveTo(tx + 26, ty + th * i / 10); c.lineTo(tx + 44, ty + th * i / 10); }, 0);
  }
  if (ef === 'cabeca') { const [x, y] = P('cabeca'); mancha(c, x, y - 20, 120, 'rgba(255,50,50,0.95)', 0.6 + 0.35 * Math.sin(lt * 9)); raiosDor(c, x, y - 10, lt, 130); }
  if (ef === 'musculos') {
    for (const n of ['bracoE', 'bracoD', 'coxaE', 'coxaD', 'canelaE', 'canelaD']) { const [x, y] = P(n), k = 0.6 + 0.4 * Math.sin(lt * 8 + x);
      for (let i = -2; i <= 2; i++) brilho(c, `rgba(255,80,80,${0.8 * k})`, 3, () => { c.beginPath(); c.moveTo(x + i * 9, y - 50); c.quadraticCurveTo(x + i * 12, y, x + i * 9, y + 50); }, 10); }
  }
  c.restore();
  if (ef === 'pavor') { const g = c.createRadialGradient(W / 2, H / 2, 200, W / 2, H / 2, W * 0.7); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(60,0,0,${0.5 + 0.2 * Math.sin(lt * 9)})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }
}

// ------------------------------------------------------------------ pulmões que param
export function pulmoes(c, s) {
  const { p, lt, a } = s; fundo(c, lt, { verm: !!a.p });
  const fim = suave(faixa(p, 0.15, 0.85)), fase = lt * lerp(2.4, 0.6, fim), exp = Math.sin(fase) * (1 - fim);
  const cor = fim > 0.55 ? '#a3adbb' : COR.azul;
  desenharPulmoes(c, W / 2, H * 0.55, 1.75 + 0.05 * sai(p), exp, cor, 0.95);
  // ar entrando e saindo pela traqueia
  fluxo(c, 14, lt, 'rgba(200,240,255,0.9)', u => [W / 2 + Math.sin(u * 20) * 6, lerp(H * 0.55 - 270, H * 0.55 - 90, exp > 0 ? u : 1 - u)], { vel: 1.2 * (1 - fim), tam: 6, seed: 3, alfa: 1 - fim });
  // diafragma
  brilho(c, cor, 4, () => { c.beginPath(); c.moveTo(W / 2 - 330, H * 0.55 + 340 - exp * 20); c.quadraticCurveTo(W / 2, H * 0.55 + 240 - exp * 50, W / 2 + 330, H * 0.55 + 340 - exp * 20); }, 12);
  if (fim > 0.6) { c.save(); c.globalAlpha = faixa(p, 0.6, 0.9); c.fillStyle = 'rgba(255,40,40,0.10)'; c.fillRect(0, 0, W, H); c.restore(); }
}

// ------------------------------------------------------------------ consciente enquanto não respira
export function consciente(c, s) {
  const { p, lt, a } = s; fundo(c, lt, { verm: !!a.p });
  const pf = perfil(c, 520, 170, 760);
  // cérebro ativo
  const [bx, by] = pf(-10, 150); mancha(c, bx, by, 190, 'rgba(255,220,120,0.9)', 0.55 + 0.25 * Math.sin(lt * 5));
  const r = rnd(5);
  for (let i = 0; i < 16; i++) { const a1 = r() * 6.28, a2 = a1 + (r() - 0.5) * 1.5, r1 = 30 + r() * 80, r2 = 60 + r() * 90, k = 0.5 + 0.5 * Math.sin(lt * 10 + i * 2);
    brilho(c, `rgba(255,230,150,${k})`, 2.5, () => { c.beginPath(); c.moveTo(bx + Math.cos(a1) * r1, by + Math.sin(a1) * r1 * 0.7); c.lineTo(bx + Math.cos(a2) * r2, by + Math.sin(a2) * r2 * 0.7); }, 10); }
  // olho aberto (pisca uma vez)
  const [ox, oy] = pf(110, 190), pis = Math.abs(lt - 1.3) < 0.08 ? 0.1 : 1;
  c.save(); c.beginPath(); c.ellipse(ox, oy, 26, 16 * pis, 0, 0, Math.PI * 2); c.fillStyle = '#eaf6ff'; c.fill(); circulo(c, ox + 8, oy, 9 * pis); c.fillStyle = '#123'; c.fill(); c.restore();
  // pulmões parando ao lado
  const fim = suave(faixa(p, 0.1, 0.8)); desenharPulmoes(c, 1400, 560, 0.95, Math.sin(lt * lerp(2.2, 0.5, fim)) * (1 - fim), fim > 0.5 ? '#a3adbb' : COR.azul, 0.9);
  brilho(c, 'rgba(255,255,255,0.25)', 2, () => { c.beginPath(); c.moveTo(ox + 60, oy); c.lineTo(1180, 560); }, 0);
}

// ------------------------------------------------------------------ coração, ECG e pressão
export function ondaECG(u) {               // u: fase 0..1 de um batimento
  if (u < 0.10) return Math.sin(u / 0.10 * Math.PI) * 0.12;
  if (u < 0.16) return 0; if (u < 0.19) return -0.18; if (u < 0.23) return 1; if (u < 0.27) return -0.35;
  if (u < 0.40) return 0; if (u < 0.55) return Math.sin((u - 0.40) / 0.15 * Math.PI) * 0.25; return 0;
}
function tracoECG(c, x0, y0, w, amp, t, { bpm = 80, irregular = 0, plano = 0, cor = COR.verde, desaparece = 1 } = {}) {
  brilho(c, cor, 4, () => {
    c.beginPath();
    for (let i = 0; i <= w; i += 3) {
      const tt = t - (w - i) / w * 3, b = tt * bpm / 60, jit = irregular ? Math.sin(Math.floor(b) * 12.9898) * 0.35 * irregular : 0;
      const u = ((b + jit) % 1 + 1) % 1, k = Math.min(1, (w - i) / w * 3 + 0.0);
      let v = ondaECG(u) * (1 - plano * clamp((tt - (t - 3 * (1 - k))), 0, 1));
      if (plano) v *= 1 - plano;
      const y = y0 - v * amp; i ? c.lineTo(x0 + i, y) : c.moveTo(x0 + i, y);
    }
  }, 14);
}
export function coracao(c, s) {
  const { p, lt, a } = s, falha = a.modo === 'falha', irr = a.modo === 'arritmia';
  fundo(c, lt, { verm: !!a.p });
  const b = lt * (irr ? 110 : 75) / 60 + (irr ? Math.sin(lt * 7) * 0.4 : 0), forca = falha ? lerp(1, 0.25, suave(p)) : 1;
  const bat = Math.pow(Math.max(0, Math.sin(b * Math.PI * 2)), 4) * forca;
  const cor = falha ? `rgb(${lerp(255, 150, p)},${lerp(80, 60, p)},${lerp(90, 80, p)})` : '#ff5a6a';
  c.save(); formaCoracao(c, W / 2, 420, 210 * (1 + 0.14 * bat)); const g = c.createRadialGradient(W / 2 - 60, 360, 20, W / 2, 420, 260);
  g.addColorStop(0, '#ffb0b8'); g.addColorStop(1, cor); c.fillStyle = g; c.shadowColor = '#ff3040'; c.shadowBlur = 40 * (0.4 + bat); c.fill(); c.restore();
  brilho(c, 'rgba(255,220,220,0.6)', 5, () => { c.beginPath(); c.moveTo(W / 2 - 50, 250); c.bezierCurveTo(W / 2 - 60, 170, W / 2 - 20, 150, W / 2 - 10, 120); c.moveTo(W / 2 + 40, 255); c.bezierCurveTo(W / 2 + 80, 170, W / 2 + 140, 170, W / 2 + 150, 130); }, 10);
  ondas(c, W / 2, 420, lt * (irr ? 1.8 : 1.2), 'rgba(255,90,90,0.8)', { n: 2, r0: 230, r1: 360 });
  tracoECG(c, 260, 900, 1400, 120 * forca, lt, { bpm: irr ? 110 : 75, irregular: irr ? 1 : 0, plano: falha ? suave(faixa(p, 0.5, 1)) * 0.85 : 0, cor: falha ? COR.verm : COR.verde });
}
export function ecg(c, s) {
  const { p, lt } = s; fundo(c, lt, { verm: 1 });
  rret(c, 160, 220, W - 320, 640, 30); c.fillStyle = 'rgba(0,10,15,0.75)'; c.fill(); brilho(c, 'rgba(255,90,90,0.8)', 3, () => rret(c, 160, 220, W - 320, 640, 30));
  const corte = 0.25; // o traço fica reto a partir daqui
  brilho(c, p > corte ? COR.verm : COR.verde, 5, () => {
    c.beginPath(); for (let i = 0; i <= W - 420; i += 3) {
      const tt = lt - (W - 420 - i) / (W - 420) * 2.2, b = tt * 95 / 60; let v = ondaECG(((b % 1) + 1) % 1);
      if (tt > s.dur * corte) v = 0; const y = 540 - v * 230; i ? c.lineTo(210 + i, y) : c.moveTo(210 + i, y);
    }
  }, 16);
}
export function pressao(c, s) {
  const { p, lt, a } = s; fundo(c, lt, { verm: !!a.p });
  const cx = W / 2 - 280, cy = 600, R = 330;
  c.save(); circulo(c, cx, cy, R); c.fillStyle = 'rgba(5,15,25,0.8)'; c.fill(); c.restore(); brilho(c, COR.azul, 4, () => circulo(c, cx, cy, R));
  const a0 = Math.PI * 0.8, a1 = Math.PI * 2.2;
  for (let i = 0; i <= 30; i++) { const an = lerp(a0, a1, i / 30), r1 = R - 20, r2 = R - (i % 5 ? 45 : 70), cor = i > 21 ? COR.verm : i > 15 ? COR.amar : COR.verde;
    brilho(c, cor, i % 5 ? 3 : 5, () => { c.beginPath(); c.moveTo(cx + Math.cos(an) * r1, cy + Math.sin(an) * r1); c.lineTo(cx + Math.cos(an) * r2, cy + Math.sin(an) * r2); }, 8); }
  const alvo = lerp(0.42, 0.9, sai(faixa(lt, 0.2, 1.6))) + 0.06 * Math.sin(lt * 9) + 0.03 * Math.sin(lt * 23);
  const an = lerp(a0, a1, alvo);
  brilho(c, '#ffffff', 8, () => { c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(an) * (R - 60), cy + Math.sin(an) * (R - 60)); }, 16);
  circulo(c, cx, cy, 22); c.fillStyle = '#fff'; c.fill();
  // artéria pulsando à direita
  const pul = 1 + 0.25 * Math.pow(Math.max(0, Math.sin(lt * 9)), 3) * alvo;
  const ax = 1330, ay = 600; c.save(); c.beginPath(); c.ellipse(ax, ay, 120 * pul, 300, 0, 0, Math.PI * 2); c.fillStyle = 'rgba(200,30,40,0.5)'; c.fill(); c.restore();
  brilho(c, COR.verm, 5, () => { c.beginPath(); c.ellipse(ax, ay, 120 * pul, 300, 0, 0, Math.PI * 2); }, 18);
  fluxo(c, 24, lt, '#ff6b6b', u => [ax + Math.sin(u * 30) * 50 * pul, lerp(ay + 290, ay - 290, u)], { vel: 1.6 * alvo, tam: 10, seed: 6 });
}

// ------------------------------------------------------------------ rins que falham
export function rins(c, s) {
  const { p, lt } = s; fundo(c, lt, { verm: 1 });
  const k = suave(faixa(p, 0.15, 0.9)), cor = k > 0.5 ? '#8f98a6' : '#ff9aa8', pis = k > 0.3 && Math.sin(lt * 23) > 0.6 ? 0.5 : 1;
  for (const sx of [-1, 1]) {
    const x = W / 2 + sx * 260, y = 520; rim(c, x, y, 230, cor, (1 - 0.5 * k) * pis);
    fluxo(c, 18, lt, k > 0.5 ? '#9aa' : '#ff6b6b', u => [lerp(W / 2 + sx * 40, x - sx * 80, u), y + Math.sin(u * 9) * 30], { vel: 1 - k * 0.9, tam: 7, seed: 4 + sx });
    fluxo(c, 10, lt, '#ffe08a', u => [x + sx * 10, lerp(y + 120, y + 420, u)], { vel: 0.8 * (1 - k), tam: 6, seed: 8 + sx, alfa: 1 - k });
  }
  brilho(c, 'rgba(255,90,90,0.8)', 10, () => { c.beginPath(); c.moveTo(W / 2 - 20, 160); c.lineTo(W / 2 - 20, 980); c.moveTo(W / 2 + 20, 160); c.lineTo(W / 2 + 20, 980); }, 14);
}

// ------------------------------------------------------------------ rosto sangrando (nariz e gengiva)
export function rosto(c, s) {
  const { p, lt } = s; fundo(c, lt, { verm: 1 });
  const pf = perfil(c, 720, 120, 880, { boca: 1 });
  const [nx, ny] = pf(185, 282), [bx, by] = pf(182, 318);
  const gota = (x, y, comp, d) => { const k = sai(faixa(lt, d, d + 1.2)); c.save(); c.fillStyle = '#d0101e'; c.shadowColor = '#ff2030'; c.shadowBlur = 10;
    c.beginPath(); c.moveTo(x - 5, y); c.lineTo(x + 5, y); c.lineTo(x + 3, y + comp * k); c.arc(x, y + comp * k, 7, 0, Math.PI); c.closePath(); c.fill(); c.restore(); };
  gota(nx - 6, ny, 120, 0.1); gota(nx + 4, ny + 4, 70, 0.6);
  c.save(); c.fillStyle = 'rgba(220,20,40,0.85)'; c.beginPath(); c.ellipse(bx - 4, by, 10, 6, 0, 0, Math.PI * 2); c.fill(); c.restore();
  gota(bx - 2, by + 8, 90, 0.4);
}

// ------------------------------------------------------------------ toxina saindo do corpo com o tempo
export function eliminar(c, s) {
  const { p, lt } = s; fundo(c, lt);
  desenharCorpo(c, W * 0.38, 80, 920, {});
  const r = rnd(12), k = suave(p);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 90; i++) { const x = W * 0.38 + (r() - 0.5) * 220, y = 200 + r() * 760, vivo = r() > k;
    if (!vivo) continue; c.fillStyle = `rgba(183,123,255,${0.8})`; circulo(c, x + Math.sin(lt * 3 + i) * 6, y, 6); c.fill(); }
  c.restore();
  relogioFace(c, W * 0.72, H * 0.5, 230, lt * 2.2, lt * 0.3);
}
export function relogioFace(c, x, y, R, angMin, angHora) {
  c.save(); circulo(c, x, y, R); c.fillStyle = 'rgba(5,15,25,0.85)'; c.fill(); c.restore();
  brilho(c, COR.azul, 5, () => circulo(c, x, y, R), 20);
  for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2, r2 = R - (i % 5 ? 18 : 36);
    brilho(c, COR.branco, i % 5 ? 2 : 5, () => { c.beginPath(); c.moveTo(x + Math.cos(a) * (R - 10), y + Math.sin(a) * (R - 10)); c.lineTo(x + Math.cos(a) * r2, y + Math.sin(a) * r2); }, 0); }
  [12, 3, 6, 9].forEach((n, i) => { const a = -Math.PI / 2 + i * Math.PI / 2; texto(c, String(n), x + Math.cos(a) * (R - 70), y + Math.sin(a) * (R - 70), { tam: R * 0.18 }); });
  brilho(c, COR.branco, 12, () => { c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(angHora - Math.PI / 2) * R * 0.5, y + Math.sin(angHora - Math.PI / 2) * R * 0.5); }, 10);
  brilho(c, COR.azul, 7, () => { c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(angMin - Math.PI / 2) * R * 0.8, y + Math.sin(angMin - Math.PI / 2) * R * 0.8); }, 14);
  circulo(c, x, y, 14); c.fillStyle = '#fff'; c.fill();
}
export function relogio(c, s) {
  const { p, lt, a } = s; fundo(c, lt);
  const horas = a.modo === 'horas';
  // minutos: o ponteiro grande anda ~20 min; horas: o grande gira várias voltas
  const angMin = horas ? sai(p) * Math.PI * 2 * 5 : sai(p) * Math.PI * 2 * (20 / 60), angHora = horas ? Math.PI * 2 * (2 / 12) + sai(p) * Math.PI * 2 * (5 / 12) : Math.PI * 2 * (3 / 12) + angMin / 12;
  relogioFace(c, W / 2, H / 2, 360, angMin, angHora);
  // arco do tempo que passou
  brilho(c, horas ? COR.lar : COR.amar, 10, () => { c.beginPath(); c.arc(W / 2, H / 2, 400, -Math.PI / 2, -Math.PI / 2 + Math.min(angMin, Math.PI * 2 - 0.01)); }, 18);
}

// ------------------------------------------------------------------ checar corpo e roupa (lupa)
export function checar(c, s) {
  const { p, lt } = s; fundo(c, lt);
  const { tela } = desenharCorpo(c, W * 0.42, 70, 940, {});
  // roupa: camiseta e bermuda em linhas tracejadas
  c.save(); c.setLineDash([10, 8]); brilho(c, 'rgba(255,209,102,0.7)', 3, () => {
    const q = (x, y) => tela(x, y); c.beginPath(); let [x, y] = q(-140, 215); c.moveTo(x, y);
    for (const [px, py] of [[-175, 330], [-140, 350], [-118, 300], [-112, 590], [112, 590], [118, 300], [140, 350], [175, 330], [140, 215]]) { [x, y] = q(px, py); c.lineTo(x, y); } c.closePath();
    [x, y] = q(-112, 590); c.moveTo(x, y); for (const [px, py] of [[-110, 720], [-12, 720], [0, 640], [12, 720], [110, 720], [112, 590]]) { [x, y] = q(px, py); c.lineTo(x, y); }
  }, 8); c.restore();
  // lupa desce pelo corpo; acha o carrapato atrás do joelho
  const achou = faixa(p, 0.62, 0.72), [kx, ky] = tela(66, 780);
  const y = lerp(tela(0, 150)[1], ky, suave(faixa(p, 0, 0.62))), x = lerp(W * 0.42 + 140 * Math.sin(lt * 2.5), kx, achou);
  c.save(); c.fillStyle = '#2a1408'; circulo(c, kx, ky, 7); c.fill(); for (let i = 0; i < 8; i++) { const an = i / 8 * 6.28; c.strokeStyle = '#2a1408'; c.lineWidth = 2; c.beginPath(); c.moveTo(kx, ky); c.lineTo(kx + Math.cos(an) * 12, ky + Math.sin(an) * 12); c.stroke(); } c.restore();
  c.save(); circulo(c, x, y, 95); c.fillStyle = 'rgba(160,220,255,0.10)'; c.fill(); c.restore();
  brilho(c, achou > 0.5 ? COR.verm : COR.branco, 8, () => circulo(c, x, y, 95), 16);
  brilho(c, COR.branco, 18, () => { c.beginPath(); c.moveTo(x + 67, y + 67); c.lineTo(x + 170, y + 170); }, 10);
  if (achou > 0.5) ondas(c, kx, ky, lt, COR.verm, { n: 2, r0: 12, r1: 60, vel: 1.5 });
}
