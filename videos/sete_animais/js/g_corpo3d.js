// Sintomas no corpo em raio X 3D (corpo3d.js): substitui os bonecos de linha de g_corpo.js. A câmera sempre anda: abre no corpo e chega no ponto que a voz cita.
import { W, H, COR, clamp, lerp, suave, sai, faixa, rnd, fundo, brilho, circulo, rret, fluxo, mancha, ondas, raiosDor } from './base.js';
import { render3d, somar } from './corpo3d.js';
import { ondaECG, relogioFace } from './g_corpo.js';

const bater = (lt, bpm, exp = 5) => Math.pow(Math.max(0, Math.sin(lt * bpm / 60 * Math.PI * 2)), exp);
const duplo = (lt, bpm) => { const u = (lt * bpm / 60) % 1; return Math.exp(-Math.pow((u - 0.12) / 0.06, 2)) + 0.55 * Math.exp(-Math.pow((u - 0.34) / 0.07, 2)); };   // tum-tá
const resp = (lt, vel = 1) => 0.5 + 0.5 * Math.sin(lt * 2.0 * vel);
/** sinais correndo por um caminho de pontos do corpo */
function sinais(c, tela, nomes, lt, { cor = '#ffe08a', vel = 0.9, n = 7, tam = 6, alfa = 1, seed = 1, linha = 0.35 } = {}) {
  const q = nomes.map(tela), pos = u => { const k = clamp(u) * (q.length - 1), i = Math.min(q.length - 2, k | 0), f = k - i; return [lerp(q[i][0], q[i + 1][0], f), lerp(q[i][1], q[i + 1][1], f)]; };
  c.save(); c.globalAlpha = linha * alfa; brilho(c, cor, 2.5, () => { c.beginPath(); q.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); }, 8); c.restore();
  if (alfa > 0.02) fluxo(c, n, lt, cor, pos, { vel, tam, seed, alfa });
}
/** anéis em perspectiva no chão, sob os pés: dão peso ao corpo */
function chao(c, tela, lt, verm) {
  const [xe, ye] = tela('peE'), [xd, yd] = tela('peD'), x = (xe + xd) / 2, y = Math.max(ye, yd) + 14, r = Math.abs(xd - xe) + 90;
  for (let i = 0; i < 3; i++) { const u = (lt * 0.35 + i / 3) % 1; c.save(); c.globalAlpha = 0.5 * (1 - u); brilho(c, verm ? COR.verm : COR.azul, 2.5, () => { c.beginPath(); c.ellipse(x, y, r * (0.6 + u), r * 0.16 * (0.6 + u), 0, 0, Math.PI * 2); }, 10); c.restore(); }
}

// enquadramento por sintoma: ponto inicial -> final, distância inicial -> final, giro inicial -> final, deslocamento lateral
const CAM = {
  paralisia: ['quadril', 'costas', 4.6, 4.0, -0.45, 0.15], dormencia: ['maoD', 'ombroD', 1.5, 2.1, 0.55, 0.15], leve: ['maoD', 'cotoveloD', 1.5, 1.9, 0.6, 0.3], dor_mao: ['cotoveloD', 'maoD', 1.8, 1.1, 0.6, 0.4],
  costas: ['costas', 'costas', 2.5, 1.7, 2.5, 2.85], abdomen: ['costas', 'abdomen', 2.0, 1.5, -0.3, 0.1], vomito: ['abdomen', 'pescoco', 2.0, 1.9, 0.75, 0.95], suor: ['pescoco', 'cabeca', 1.7, 1.25, -0.6, -0.35],
  ansiedade: ['coracao', 'pescoco', 1.9, 1.5, -0.3, 0.05], pavor: ['pescoco', 'cabeca', 1.9, 1.15, 0.25, 0], alerta: ['centro', 'coracao', 3.4, 2.4, -0.4, 0.05], sindrome: ['centro', 'coracao', 3.6, 2.5, -0.6, 0.1],
  dor_pe: ['joelhoD', 'peD', 2.2, 1.0, 0.7, 0.45], inchaco: ['peD', 'peD', 1.1, 0.95, 0.5, 0.45], fraqueza: ['centro', 'costas', 3.6, 3.2, -0.65, -0.3], hematomas: ['centro', 'abdomen', 3.3, 2.5, -0.5, 0.1],
  manchas: ['maoE', 'costas', 1.5, 2.9, -0.4, 0.15], hemorragia: ['coracao', 'abdomen', 2.2, 1.9, -0.45, 0.35], febre: ['centro', 'coracao', 3.0, 2.3, 0.35, -0.1], cabeca: ['pescoco', 'cerebro', 1.7, 1.05, -0.9, -0.5],
  musculos: ['joelhoE', 'costas', 3.0, 3.2, -0.5, 0.0],
};
export function corpo(c, s) {
  const { p, lt, a, dur } = s, ef = a.ef, verm = !!a.p; fundo(c, lt, { verm });
  const [f1, f2, d1, d2, y1, y2] = CAM[ef] || CAM.alerta, m = suave(clamp(lt / Math.min(dur, 3.2)));
  const o = { t: lt, foco: f1, foco2: f2, mira: m, dist: d1, dist2: d2, yaw: lerp(y1, y2, sai(lt / Math.max(1.2, dur))), luz: {}, escala: {}, apaga: {}, org: 0.75 };
  const bpm = { pavor: 150, ansiedade: 140, alerta: 120, sindrome: 125 }[ef] ?? 80, bt = duplo(lt, bpm);
  o.escala.coracao = 1 + 0.07 * bt; o.luz.coracao = 0.25 + 0.35 * bt; const ar = resp(lt, ef === 'pavor' || ef === 'ansiedade' ? 2.4 : 1); o.escala.pulmao = 0.98 + 0.05 * ar;
  if (ef === 'paralisia') { o.cinza = lerp(0, 1.12, suave(p * 1.05)); o.apaga.pulmao = suave(faixa(p, 0.55, 0.95)); o.escala.pulmao = 0.98 + 0.05 * ar * (1 - o.apaga.pulmao); o.apaga.intestino = o.apaga.estomago = o.apaga.figado = suave(faixa(p, 0.45, 0.8)); }
  if (ef === 'costas') { o.org = 0.12; o.osso = 1.5; }
  if (ef === 'abdomen') { o.luz.intestino = 0.5 + 0.35 * Math.sin(lt * 7); o.luz.estomago = 0.3; }
  if (ef === 'vomito') { o.luz.estomago = 0.7 + 0.3 * Math.sin(lt * 6); o.escala.estomago = 1 + 0.06 * Math.sin(lt * 9); }
  if (ef === 'ansiedade') o.tremor = 0.8; if (ef === 'pavor') { o.tremor = 1.2; o.verm = 0.18 + 0.14 * bt; o.luz.cerebro = 0.6; }
  if (ef === 'alerta') { o.verm = 0.22 + 0.15 * bt; o.scan = 1.05 - (lt * 0.55 % 1.15); }
  if (ef === 'sindrome') { o.luz.intestino = 0.7 * faixa(lt, 0.2, 0.5); o.luz.coracao = 0.4 + 0.6 * bt; o.luz.cerebro = 0.8 * faixa(lt, 0.6, 0.9); o.luz.rim = 0.7 * faixa(lt, 0.4, 0.7); o.verm = 0.12; }
  if (ef === 'fraqueza') { o.queda = suave(lt / 1.7); o.pele = lerp(1, 0.6, o.queda); o.org = lerp(0.75, 0.4, o.queda); }
  if (ef === 'hematomas') { o.hemat = 0.35 + 0.65 * sai(lt / 1.0); o.org = 0.3; o.osso = 0.7; }
  if (ef === 'manchas') { o.manchas = sai(lt / 1.3); o.org = 0.25; o.osso = 0.6; }
  if (ef === 'febre') { const k = sai(lt / 1.6); o.cor = `rgb(${lerp(63, 255, k) | 0},${lerp(169, 105, k) | 0},${lerp(255, 40, k) | 0})`; o.febre = 0.8 * k; o.luz.cerebro = 0.5 * k; }
  if (ef === 'cabeca') { o.luz.cerebro = 0.55 + 0.45 * Math.sin(lt * 8); o.osso = 0.8; }
  if (ef === 'musculos') { o.verm = 0.10 + 0.12 * (0.5 + 0.5 * Math.sin(lt * 8)); o.org = 0.3; }
  if (ef === 'hemorragia') { for (const [n, d] of [['intestino', 0], ['estomago', 0.4], ['rim', 0.8], ['pulmao', 1.1], ['cerebro', 1.4]]) o.luz[n] = 0.75 * faixa(lt, d, d + 0.7); o.verm = 0.10; }
  if (ef === 'dor_pe' || ef === 'inchaco' || ef === 'dor_mao') { o.osso = 1.0; }
  const { cv, tela, px } = render3d(o); chao(c, tela, lt, verm); somar(c, cv);

  if (ef === 'paralisia') {
    const v = 1 - suave(p * 1.15); let i = 0;
    for (const cam of [['cerebro', 'pescoco', 'costas', 'quadril'], ['pescoco', 'ombroE', 'cotoveloE', 'maoE'], ['pescoco', 'ombroD', 'cotoveloD', 'maoD'], ['quadril', 'joelhoE', 'peE'], ['quadril', 'joelhoD', 'peD']]) sinais(c, tela, cam, lt, { vel: 0.9 * v + 0.05, alfa: v, seed: ++i * 7, linha: 0.55 });
  }
  if (ef === 'dormencia' || ef === 'leve') {
    const cam = ['maoD', 'cotoveloD', 'ombroD', 'pescoco'].map(tela), alc = ef === 'leve' ? 0.10 : sai(lt / Math.max(1.3, dur * 0.8)), r = rnd(4); c.save(); c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 240; i++) { const u = Math.pow(r(), 0.8) * alc * 3, k = Math.min(2, u | 0), f = u - k, x = lerp(cam[k][0], cam[k + 1][0], f), y = lerp(cam[k][1], cam[k + 1][1], f), l = px * 0.075;
      const pis = Math.pow(0.5 + 0.5 * Math.sin(lt * (9 + 9 * r()) + i * 3.1), 3); c.fillStyle = `rgba(200,235,255,${0.85 * pis})`; circulo(c, x + (r() - 0.5) * l, y + (r() - 0.5) * l, 1.5 + 4 * pis); c.fill(); }
    c.restore(); mancha(c, cam[0][0], cam[0][1], px * 0.07, 'rgba(255,90,90,0.9)', 0.45 + 0.2 * Math.sin(lt * 4));
  }
  const dor = (n, r, dy = 0) => { const [x, y] = tela(n), R = r * px, pul = 0.8 + 0.2 * Math.sin(lt * 8); mancha(c, x, y + dy, R * 1.5 * pul, 'rgba(255,35,30,0.95)', 0.6); raiosDor(c, x, y + dy, lt, R * 1.25); };
  if (ef === 'dor_mao') dor('maoD', 0.07); if (ef === 'costas') dor('costas', 0.13); if (ef === 'abdomen') dor('abdomen', 0.11); if (ef === 'cabeca') dor('cerebro', 0.11);
  if (ef === 'dor_pe' || ef === 'inchaco') { const k = ef === 'inchaco' ? 1.5 : 1; dor('peD', 0.07 * k); if (ef === 'dor_pe') sinais(c, tela, ['peD', 'joelhoD', 'coxaD', 'quadril'], lt, { cor: '#ff6a5a', vel: 1.3, n: 10, tam: 7, seed: 5 }); }
  if (ef === 'vomito') { const e = tela('estomago'), k = tela('pescoco'), b = tela('boca'); mancha(c, e[0], e[1], px * 0.16, 'rgba(140,255,110,0.85)', 0.6 + 0.2 * Math.sin(lt * 6));
    fluxo(c, 26, lt, '#a8ff8a', u => { const q = u < 0.75 ? u / 0.75 : 1, w = Math.max(0, (u - 0.75) / 0.25); return [lerp(lerp(e[0], k[0], q), b[0], w) + Math.sin(u * 14 + lt * 6) * 7, lerp(lerp(e[1], k[1], q), b[1], w)]; }, { vel: 0.9, tam: 9, seed: 9 }); }
  if (ef === 'suor') { const [x0, y0] = tela('cabeca'), r = rnd(11), L = px * 0.10; for (let i = 0; i < 46; i++) { const lado = r() < 0.5 ? -1 : 1, x = x0 + lado * L * (0.25 + 0.85 * r()), vel = 0.35 + 0.4 * r(), u = (lt * vel + r()) % 1, y = y0 - L * 0.9 + u * L * 3.4, g = 5 + 7 * r();
      c.save(); c.globalAlpha = Math.sin(Math.PI * u) * 0.95; const gr = c.createLinearGradient(x, y - g * 2, x, y + g); gr.addColorStop(0, 'rgba(190,235,255,0.2)'); gr.addColorStop(1, 'rgba(225,248,255,1)'); c.fillStyle = gr; c.shadowColor = '#9fe0ff'; c.shadowBlur = 10;
      c.beginPath(); c.moveTo(x, y - g * 2.4); c.quadraticCurveTo(x + g, y, x, y + g); c.quadraticCurveTo(x - g, y, x, y - g * 2.4); c.fill(); c.restore(); } }
  if (ef === 'ansiedade' || ef === 'pavor' || ef === 'alerta') { const [x, y] = tela('coracao'); ondas(c, x, y, lt, ef === 'ansiedade' ? COR.amar : COR.verm, { n: 3, r0: px * 0.05, r1: px * 0.42, vel: bpm / 90 }); if (ef !== 'alerta') sinais(c, tela, ['coracao', 'pescoco', 'cerebro'], lt, { cor: COR.amar, vel: 2, n: 8 }); }
  if (ef === 'sindrome') { const L = [['costas', 0], ['abdomen', 0.25], ['coracao', 0.5], ['cerebro', 0.75], ['maoD', 1.0], ['joelhoE', 1.1]]; for (const [n, d] of L) { const k = faixa(lt, d, d + 0.25); if (k) { const [x, y] = tela(n); mancha(c, x, y, px * 0.13 * k, 'rgba(255,50,45,0.9)', 0.7 * k); ondas(c, x, y, lt + d, COR.verm, { n: 2, r0: 8, r1: px * 0.17, vel: 1.4 }); } } }
  if (ef === 'musculos') for (const n of ['bracoE', 'bracoD', 'coxaE', 'coxaD', 'canelaE', 'canelaD']) { const [x, y] = tela(n), k = 0.5 + 0.5 * Math.sin(lt * 7 + x); mancha(c, x, y, px * (0.10 + 0.05 * k), 'rgba(255,60,50,0.95)', 0.5 + 0.35 * k); ondas(c, x, y, lt + x, COR.verm, { n: 1, r0: 10, r1: px * 0.14, vel: 1.6 }); }
  if (ef === 'hemorragia') { const r = rnd(8); c.save(); for (let i = 0; i < 60; i++) { const n = ['abdomen', 'estomago', 'coracao', 'costas'][r() * 4 | 0], [x, y] = tela(n), u = (lt * (0.3 + 0.4 * r()) + r()) % 1, k = faixa(lt, 0.3, 1.5); c.globalAlpha = Math.sin(Math.PI * u) * k; c.fillStyle = '#e0121f'; c.shadowColor = '#ff2030'; c.shadowBlur = 12; circulo(c, x + (r() - 0.5) * px * 0.24, y + (r() - 0.5) * px * 0.12 + u * px * 0.14, 3 + 6 * r()); c.fill(); } c.restore(); }
  if (ef === 'febre') {        // termômetro ao lado + ar quente subindo
    const k = lerp(0.35, 0.93, sai(lt / 1.8)), tx = 1500, ty = 210, th = 520; c.save(); rret(c, tx - 26, ty, 52, th, 26); c.fillStyle = 'rgba(255,255,255,0.10)'; c.fill(); brilho(c, COR.branco, 3, () => rret(c, tx - 26, ty, 52, th, 26));
    const g = c.createLinearGradient(0, ty + th, 0, ty); g.addColorStop(0, '#ff9a3c'); g.addColorStop(1, '#ff2a2a'); c.fillStyle = g; c.shadowColor = '#ff4a2a'; c.shadowBlur = 30; rret(c, tx - 11, ty + 14 + (th - 14) * (1 - k), 22, (th - 14) * k + 20, 11); c.fill(); circulo(c, tx, ty + th + 34, 50); c.fill(); c.restore();
    for (let i = 1; i < 12; i++) brilho(c, 'rgba(255,255,255,0.55)', i % 3 ? 2 : 4, () => { c.beginPath(); c.moveTo(tx + 32, ty + th * i / 12); c.lineTo(tx + (i % 3 ? 48 : 62), ty + th * i / 12); }, 0);
    const [x, y] = tela('pescoco'); fluxo(c, 40, lt, '#ffb066', (u, r) => [x + (r - 0.5) * px * 0.7 + Math.sin(u * 9 + r * 20) * 18, y + px * 0.35 - u * px * 0.95], { vel: 0.35, tam: 4, seed: 6, alfa: 0.7 });
  }
  if (ef === 'pavor') { const g = c.createRadialGradient(W / 2, H / 2, 260, W / 2, H / 2, W * 0.62); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(20,0,0,${0.75 + 0.2 * bt})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }
}

// ------------------------------------------------------------------ pulmões que param de encher
export function pulmoes(c, s) {
  const { p, lt, a, dur } = s; fundo(c, lt, { verm: !!a.p }); const fim = suave(faixa(p, 0.2, 0.85)), ar = resp(lt, lerp(1.5, 0.5, fim)) * (1 - fim);
  const { cv, tela, px } = render3d({ t: lt, foco: 'coracao', dist: 1.75, dist2: 1.2, mira: suave(p), yaw: lerp(-0.45, 0.2, sai(p)), so: ['pulmao', 'coracao'], osso: 0.45, pele: 0.9, luz: { pulmao: lerp(1, 0.15, fim), coracao: 0.3 * duplo(lt, 80) }, apaga: { pulmao: fim }, escala: { pulmao: 0.95 + 0.12 * ar, coracao: 1 + 0.06 * duplo(lt, 80) } });
  somar(c, cv);
  const b = tela('boca'), k = tela('pescoco'), pe = tela('pulmaoE'), pd = tela('pulmaoD'), xm = (pe[0] + pd[0]) / 2, ym = lerp(k[1], pe[1], 0.45);
  for (const [i, q] of [pe, pd].entries()) fluxo(c, 16, lt, '#c9f0ff', u0 => { const u = Math.cos(lt * 3) > 0 ? u0 : 1 - u0, A = [b, k, [xm, ym], q], z = u * 3, j = Math.min(2, z | 0), f = z - j; return [lerp(A[j][0], A[j + 1][0], f), lerp(A[j][1], A[j + 1][1], f)]; }, { vel: 0.8, tam: 7, seed: 3 + i, alfa: 1 - fim });
  if (fim > 0.6) { const q = 0.5 + 0.5 * Math.sin(lt * 9); c.save(); c.globalAlpha = faixa(fim, 0.6, 1) * (0.35 + 0.3 * q); const g = c.createRadialGradient(W / 2, H / 2, 300, W / 2, H / 2, W * 0.62); g.addColorStop(0, 'rgba(255,0,0,0)'); g.addColorStop(1, 'rgba(200,0,10,0.9)'); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore(); }
}

// ------------------------------------------------------------------ consciente, sem conseguir respirar
export function consciente(c, s) {
  const { p, lt, a } = s; fundo(c, lt, { verm: !!a.p }); const fim = suave(faixa(p, 0.1, 0.6)), pul = 0.5 + 0.5 * Math.sin(lt * 5);
  const { cv, tela, px } = render3d({ t: lt, foco: 'pescoco', foco2: 'boca', mira: suave(p), dist: 1.35, dist2: 1.12, yaw: lerp(0.85, 1.2, sai(p)), osso: 0.7, luz: { cerebro: 0.45 + 0.35 * pul, pulmao: 0.2 }, apaga: { pulmao: fim, coracao: 0 }, escala: { pulmao: 0.97 + 0.05 * resp(lt) * (1 - fim) } });
  somar(c, cv); const [bx, by] = tela('cerebro'), r = rnd(5); mancha(c, bx, by, px * 0.12, 'rgba(255,215,110,0.9)', 0.35 + 0.2 * pul);
  for (let i = 0; i < 18; i++) { const a1 = r() * 6.28, r1 = px * 0.06 * r(), a2 = a1 + (r() - 0.5) * 1.4, r2 = px * (0.03 + 0.05 * r()), k = Math.pow(0.5 + 0.5 * Math.sin(lt * 9 + i * 2), 2); brilho(c, `rgba(255,232,150,${k})`, 2.5, () => { c.beginPath(); c.moveTo(bx + Math.cos(a1) * r1, by + Math.sin(a1) * r1 * 0.8); c.lineTo(bx + Math.cos(a2) * r2, by + Math.sin(a2) * r2 * 0.8); }, 10); }
  ondas(c, bx, by, lt, COR.amar, { n: 2, r0: px * 0.10, r1: px * 0.22, vel: 0.9, larg: 2 });
}

// ------------------------------------------------------------------ coração
function traco(c, x0, y0, w, amp, t, { bpm = 80, irr = 0, plano = 0, cor = COR.verde } = {}) {
  const f = (tt) => { const b = tt * bpm / 60, j = irr ? Math.sin(Math.floor(b) * 12.9898) * 0.38 : 0; return ondaECG((((b + j) % 1) + 1) % 1) * (1 - plano) * (irr ? 0.6 + 0.5 * Math.abs(Math.sin(Math.floor(b) * 7.7)) : 1); };
  const cab = (t * 0.42 % 1) * w;                      // cabeça que varre a tela, como num monitor de verdade
  c.save(); for (let i = 0; i < w; i += 4) { const at = (cab - i + w) % w, k = 1 - at / w; if (at > w * 0.94) continue; const tt = t - at / w / 0.42; c.globalAlpha = 0.12 + 0.88 * Math.pow(k, 1.4);
    c.strokeStyle = cor; c.lineWidth = 5; c.beginPath(); c.moveTo(x0 + i, y0 - f(tt) * amp); c.lineTo(x0 + i + 4.5, y0 - f(tt + 4 / w / 0.42) * amp); c.stroke(); }
  c.globalAlpha = 1; c.shadowColor = cor; c.shadowBlur = 24; c.fillStyle = '#fff'; circulo(c, x0 + cab, y0 - f(t) * amp, 8); c.fill(); c.restore();
}
export function coracao(c, s) {
  const { p, lt, a } = s, falha = a.modo === 'falha', irr = a.modo === 'arritmia'; fundo(c, lt, { verm: !!a.p });
  const b = duplo(lt + (irr ? 0.16 * Math.sin(lt * 9) : 0), irr ? 135 : 70) * (falha ? lerp(1, 0.2, suave(p)) : 1), des = falha ? suave(p) : 0;
  const { cv, tela, px } = render3d({ t: lt, foco: 'coracao', dist: 0.74, dist2: 0.60, mira: suave(p), yaw: lerp(-0.4, 0.25, p), pitch: 0.05, so: ['coracao', 'pulmao'], osso: 0.25, pele: 0.5, org: 1, luz: { coracao: (0.15 + 0.5 * b) * (1 - des), pulmao: 0.05 }, apaga: { coracao: des * 0.75, pulmao: 0.6 }, escala: { coracao: 1 + 0.11 * b } });
  somar(c, cv); const [x, y] = tela('coracao'); mancha(c, x, y, px * (0.10 + 0.05 * b), 'rgba(255,40,50,0.8)', 0.35 * (1 - des)); ondas(c, x, y, lt, COR.verm, { n: 2, r0: px * 0.07, r1: px * 0.17, vel: irr ? 2 : 1 });
  const g = c.createLinearGradient(0, H - 330, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.7)'); c.fillStyle = g; c.fillRect(0, H - 330, W, 330);
  traco(c, 160, 850, 1600, 130, lt + 2, { bpm: irr ? 135 : 70, irr, plano: falha ? suave(faixa(p, 0.35, 0.95)) * 0.92 : 0, cor: falha ? '#ff5a5a' : COR.verde });
}
export function pressao(c, s) {
  const { lt, a } = s; fundo(c, lt, { verm: !!a.p });
  const sobe = sai(faixa(lt, 0.15, 1.5)), bpm = lerp(80, 150, sobe), b = duplo(lt, bpm);
  const r = render3d({ t: lt, foco: 'coracao', dist: 1.5, dist2: 1.3, mira: sobe, yaw: lerp(-0.35, -0.05, sobe), lado: 0.52, osso: 0.5, org: 0.45, so: ['coracao', 'pulmao', 'rim', 'cerebro'], luz: { coracao: 0.4 + 0.6 * b }, escala: { coracao: 1 + 0.10 * b }, verm: 0.08 + 0.10 * b * sobe });
  somar(c, r.cv);
  for (const [i, cam] of [['coracao', 'pescoco', 'cerebro'], ['coracao', 'ombroE', 'cotoveloE'], ['coracao', 'ombroD', 'cotoveloD'], ['coracao', 'costas', 'quadril']].entries()) sinais(c, r.tela, cam, lt, { cor: '#ff5548', vel: 0.8 + 1.4 * sobe, n: 12, tam: 7 + 4 * b, seed: 3 + i * 5, linha: 0.3 + 0.35 * b });
  // manômetro
  const cx = 500, cy = 540, R = 320, a0 = Math.PI * 0.8, a1 = Math.PI * 2.2; c.save(); circulo(c, cx, cy, R); const g = c.createRadialGradient(cx - 80, cy - 100, 20, cx, cy, R); g.addColorStop(0, 'rgba(22,44,66,0.95)'); g.addColorStop(1, 'rgba(4,12,22,0.95)'); c.fillStyle = g; c.fill(); c.restore(); brilho(c, COR.azul, 5, () => circulo(c, cx, cy, R));
  for (const [i0, i1, cor] of [[0, 0.5, COR.verde], [0.5, 0.72, COR.amar], [0.72, 1, COR.verm]]) { c.save(); c.globalAlpha = 0.85; c.lineCap = 'butt'; c.strokeStyle = cor; c.lineWidth = 22; c.beginPath(); c.arc(cx, cy, R - 34, lerp(a0, a1, i0) + 0.012, lerp(a0, a1, i1) - 0.012); c.stroke(); c.restore(); }
  for (let i = 0; i <= 30; i++) { const an = lerp(a0, a1, i / 30), r1 = R - 54, r2 = R - (i % 5 ? 70 : 88); brilho(c, 'rgba(230,245,255,0.8)', i % 5 ? 2 : 5, () => { c.beginPath(); c.moveTo(cx + Math.cos(an) * r1, cy + Math.sin(an) * r1); c.lineTo(cx + Math.cos(an) * r2, cy + Math.sin(an) * r2); }, 0); }
  const an = lerp(a0, a1, lerp(0.38, 0.90, sobe) + 0.035 * b * sobe); brilho(c, '#fff', 9, () => { c.beginPath(); c.moveTo(cx - Math.cos(an) * 50, cy - Math.sin(an) * 50); c.lineTo(cx + Math.cos(an) * (R - 80), cy + Math.sin(an) * (R - 80)); }, 18); circulo(c, cx, cy, 24); c.fillStyle = '#dff1ff'; c.fill();
  if (sobe > 0.8) ondas(c, cx, cy, lt, COR.verm, { n: 2, r0: R, r1: R + 90, vel: 1.4 });
}

// ------------------------------------------------------------------ rins que falham (vistos pelas costas)
export function rins(c, s) {
  const { p, lt } = s; fundo(c, lt, { verm: 1 }); const k = suave(faixa(p, 0.2, 0.85)), pis = k > 0.3 && k < 0.95 && Math.sin(lt * 23) > 0.5 ? 0.4 : 1;
  const { cv, tela, px } = render3d({ t: lt, foco: 'costas', dist: 1.5, dist2: 0.95, mira: suave(p), yaw: lerp(2.6, 3.25, sai(p)), so: ['rim', 'coracao'], osso: 0.6, luz: { rim: lerp(0.9, 0.0, k) * pis }, apaga: { rim: k }, verm: 0.08 });
  somar(c, cv); const h = tela('coracao'), m = tela('costas'), q = tela('quadril');
  for (const n of ['rinsE', 'rinsD']) { const [x, y] = tela(n); mancha(c, x, y, px * 0.09, 'rgba(255,70,60,0.9)', 0.45 * (1 - k)); if (k > 0.5) ondas(c, x, y, lt, COR.verm, { n: 2, r0: px * 0.05, r1: px * 0.13, vel: 1.3 });
    fluxo(c, 18, lt, k > 0.6 ? '#a4626a' : '#ff5a50', u => u < 0.6 ? [lerp(h[0], m[0], u / 0.6), lerp(h[1], y, u / 0.6)] : [lerp(m[0], x, (u - 0.6) / 0.4), y], { vel: lerp(0.9, 0.12, k), tam: 7, seed: 4 });
    fluxo(c, 12, lt, '#ffe08a', u => [lerp(x, q[0], u * u), lerp(y + px * 0.04, q[1], u)], { vel: 0.7, tam: 6, seed: 8, alfa: 1 - k }); }
}

// ------------------------------------------------------------------ sangramento no nariz e na gengiva
export function rosto(c, s) {
  const { p, lt } = s; fundo(c, lt, { verm: 1 });
  const { cv, tela, px } = render3d({ t: lt, foco: 'boca', dist: 1.0, dist2: 0.72, mira: suave(p), yaw: lerp(0.95, 0.75, p), osso: 0.75, org: 0.35, pele: 1.5, luz: {} }); somar(c, cv);
  const gota = (n, dx, dy, comp, d, l) => { const [x0, y0] = tela(n), x = x0 + dx * px, y = y0 + dy * px, k = sai(faixa(lt, d, d + 1.1)); if (!k) return; const L = comp * px * k; c.save(); const g = c.createLinearGradient(0, y, 0, y + L); g.addColorStop(0, '#8d0610'); g.addColorStop(1, '#f01c2c'); c.fillStyle = g; c.shadowColor = '#ff2030'; c.shadowBlur = 14;
    c.beginPath(); c.moveTo(x - l * 0.6, y); c.bezierCurveTo(x - l * 0.4, y + L * 0.5, x - l, y + L * 0.8, x - l, y + L); c.arc(x, y + L, l, Math.PI, 0, true); c.bezierCurveTo(x + l, y + L * 0.8, x + l * 0.4, y + L * 0.5, x + l * 0.6, y); c.fill(); c.restore(); };
  gota('nariz', 0.004, 0.012, 0.055, 0, 8); gota('nariz', -0.012, 0.012, 0.035, 0.25, 6); gota('boca', 0.006, 0.0, 0.05, 0.35, 8); gota('boca', -0.012, 0.0, 0.03, 0.55, 6);
}

// ------------------------------------------------------------------ a toxina saindo do corpo com o tempo
export function eliminar(c, s) {
  const { p, lt } = s; fundo(c, lt); const k = suave(p);
  const { cv, tela, px } = render3d({ t: lt, foco: 'quadril', foco2: 'costas', mira: k, dist: 4.4, dist2: 4.0, yaw: lerp(-0.5, 0.1, p), lado: -0.32, scan: 1.05 - k * 1.1, org: 0.75, luz: { figado: 0.4, rim: 0.5 } }); chao(c, tela, lt); somar(c, cv);
  const r = rnd(12), N = ['coracao', 'costas', 'abdomen', 'bracoE', 'bracoD', 'coxaE', 'coxaD', 'pescoco', 'canelaE', 'canelaD']; c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 130; i++) { const [x, y] = tela(N[r() * N.length | 0]), vivo = r(), sx = r() - 0.5, sy = r() - 0.5, f = faixa(k, vivo * 0.85, vivo * 0.85 + 0.15); c.globalAlpha = 0.85 * (1 - f); c.fillStyle = '#b77bff'; c.shadowColor = '#b77bff'; c.shadowBlur = 10; circulo(c, x + sx * px * (0.13 + 0.5 * f) + Math.sin(lt * 3 + i) * 5, y + sy * px * 0.25 - f * 60, 5); c.fill(); }
  c.restore(); relogioFace(c, W * 0.70, H * 0.48, 250, lt * 2.4, lt * 0.32 + 1);
}

// ------------------------------------------------------------------ UTI: monitor + ventilação mecânica no corpo
export function uti(c, s) {
  const { p, lt } = s; fundo(c, lt); const ar = 0.5 - 0.5 * Math.cos(lt * 2.1);
  const r = render3d({ t: lt, foco: 'pescoco', foco2: 'coracao', mira: suave(p), dist: 1.9, dist2: 1.65, yaw: lerp(0.55, 0.3, p), lado: 0.46, osso: 0.5, luz: { pulmao: 0.35 + 0.6 * ar, coracao: 0.5 * duplo(lt, 72) }, escala: { pulmao: 0.96 + 0.11 * ar, coracao: 1 + 0.07 * duplo(lt, 72) }, so: ['pulmao', 'coracao', 'cerebro'], org: 0.8 }); somar(c, r.cv);
  const [bx, by] = r.tela('boca'), tubo = () => { c.beginPath(); c.moveTo(bx, by); c.bezierCurveTo(bx + 120, by - 20, bx + 200, by - 260, W + 40, by - 200); };
  brilho(c, 'rgba(190,230,255,0.35)', 34, tubo, 10); brilho(c, 'rgba(235,250,255,0.9)', 3, tubo, 6);
  fluxo(c, 22, lt, '#d6f4ff', u0 => { const u = Math.sin(lt * 2.1) > 0 ? 1 - u0 : u0, q = 1 - u, X = [bx, bx + 120, bx + 200, W + 40], Y = [by, by - 20, by - 260, by - 200], f = A => A[0] * q * q * q + 3 * A[1] * q * q * u + 3 * A[2] * q * u * u + A[3] * u * u * u; return [f(X), f(Y)]; }, { vel: 0.8, tam: 6, seed: 3 });
  const x = 130, y = 190, w = 900, h = 620; c.save(); rret(c, x, y, w, h, 34); c.fillStyle = 'rgba(2,9,15,0.94)'; c.fill(); c.restore(); brilho(c, COR.azul, 4, () => rret(c, x, y, w, h, 34));
  c.save(); c.strokeStyle = 'rgba(127,208,255,0.09)'; c.lineWidth = 1; c.beginPath(); for (let i = 1; i < 18; i++) { c.moveTo(x + i * 50, y + 10); c.lineTo(x + i * 50, y + h - 10); } for (let i = 1; i < 12; i++) { c.moveTo(x + 10, y + i * 50); c.lineTo(x + w - 10, y + i * 50); } c.stroke(); c.restore();
  traco(c, x + 40, y + 210, w - 80, 130, lt + 3, { bpm: 72 });
  const onda = (y0, amp, f, cor) => { const cab = (lt * 0.42 % 1) * (w - 80); c.save(); c.strokeStyle = cor; c.lineWidth = 5; for (let i = 0; i < w - 80; i += 5) { const at = (cab - i + w - 80) % (w - 80); if (at > (w - 80) * 0.94) continue; const tt = lt + 3 - at / (w - 80) / 0.42; c.globalAlpha = 0.12 + 0.88 * Math.pow(1 - at / (w - 80), 1.4); c.beginPath(); c.moveTo(x + 40 + i, y0 - f(tt) * amp); c.lineTo(x + 46 + i, y0 - f(tt + 5 / (w - 80) / 0.42) * amp); c.stroke(); } c.restore(); };
  onda(y + 390, 80, t => Math.pow(Math.max(0, Math.sin(t * 72 / 60 * Math.PI)), 3) , COR.azul); onda(y + 550, 80, t => 0.5 - 0.5 * Math.cos(t * 2.1), COR.amar);
}

// ------------------------------------------------------------------ checar o corpo depois do passeio: a lupa acha o carrapato (foto real) atrás do joelho
export function checar(c, s) {
  const { p, lt, img, a } = s; fundo(c, lt); const achou = suave(faixa(p, 0.56, 0.70));
  const { cv, tela, px } = render3d({ t: lt, foco: 'costas', foco2: 'joelhoD', mira: suave(faixa(p, 0.1, 0.62)), dist: 3.0, dist2: 1.7, yaw: lerp(2.5, 3.0, suave(p)), org: 0.15, osso: 0.55, pele: 1.3 }); chao(c, tela, lt); somar(c, cv);
  const [kx, ky] = tela('joelhoD'), cam = ['pescoco', 'ombroD', 'cotoveloD', 'costas', 'quadril', 'joelhoD'].map(tela), u = suave(faixa(p, 0, 0.6)) * 5, j = Math.min(4, u | 0), f = suave(u - j);
  const x = lerp(cam[j][0], cam[j + 1][0], f), y = lerp(cam[j][1], cam[j + 1][1], f), R = lerp(115, 250, achou), lx = lerp(x, kx + 330, achou), ly = lerp(y, ky - 120, achou), im = img(a.f);
  if (achou > 0.02) { brilho(c, 'rgba(255,90,90,0.9)', 3, () => { c.beginPath(); c.moveTo(kx, ky); c.lineTo(lx, ly); }, 10); ondas(c, kx, ky, lt, COR.verm, { n: 2, r0: 8, r1: 60, vel: 1.5 }); }
  c.save(); c.shadowColor = 'rgba(0,0,0,0.7)'; c.shadowBlur = 40; c.strokeStyle = '#cfe6f5'; c.lineCap = 'round'; c.lineWidth = 34; c.beginPath(); c.moveTo(lx + R * 0.74, ly + R * 0.74); c.lineTo(lx + R * 1.45, ly + R * 1.45); c.stroke(); c.restore();
  c.save(); circulo(c, lx, ly, R); c.clip(); c.fillStyle = 'rgba(160,220,255,0.10)'; c.fillRect(lx - R, ly - R, 2 * R, 2 * R);
  if (im && achou > 0.02) { c.globalAlpha = achou; const z = lerp(1.25, 1.0, sai(faixa(p, 0.6, 1))), sh = im.height * 0.62 * z; c.drawImage(im, im.width * 0.5 - sh / 2, im.height * 0.5 - sh / 2, sh, sh, lx - R, ly - R, 2 * R, 2 * R); }
  c.globalAlpha = 1; const g = c.createLinearGradient(lx - R, ly - R, lx + R, ly + R); g.addColorStop(0, 'rgba(255,255,255,0.28)'); g.addColorStop(0.35, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(lx - R, ly - R, 2 * R, 2 * R); c.restore();
  brilho(c, achou > 0.5 ? COR.verm : COR.branco, 12, () => circulo(c, lx, ly, R), 20);
}
