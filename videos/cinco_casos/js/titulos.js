// Estilos de título (tema investigação). Cada função desenha tt = { txt, sub, tipo } no instante u (s) de dur (s).
import { W, H, clamp, sai, rnd } from './base.js';
const P = '../biblioteca3d/fontes/';
const FONTES = { Maquina: 'SpecialElite.ttf', Etiqueta: 'BarlowCondensed-Bold.ttf', EtiquetaM: 'BarlowCondensed-Medium.ttf', Manchete: 'AbrilFatface.ttf', Serifa: 'PlayfairDisplay.ttf', Grossa: 'Anton.ttf', Estreita: 'Oswald.ttf', Pincel: 'PermanentMarker.ttf', Tipo: 'CourierPrime-Bold.ttf' };
export async function carregarFontes() { await Promise.all(Object.entries(FONTES).map(async ([n, f]) => { const x = new FontFace(n, `url(${P}${f})`, { weight: '100 900' }); await x.load(); document.fonts.add(x); })); }
const VERM = '#c2241c', X0 = 110;
const saida = (u, dur) => 1 - clamp((u - dur + 0.22) / 0.22);
const semente = s => [...s].reduce((a, q) => (a * 31 + q.charCodeAt(0)) >>> 0, 7);
function ajusta(c, txt, fonte, tam, max, min = 50) { do { c.font = fonte.replace('$', tam); if (c.measureText(txt).width <= max) break; tam -= 3; } while (tam > min); return tam; }
function larguraSub(c, tt, f) { if (!tt.sub) return 0; c.save(); c.font = f; const w = c.measureText(tt.sub).width; c.restore(); return w; }
function sombraBase(c, k) { const g = c.createLinearGradient(0, H - 420, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${0.6 * k})`); c.fillStyle = g; c.fillRect(0, H - 420, W, 420); }
function papel(c, x, y, w, h, r, cor, rasga = 7) {                          // tira de papel com borda rasgada e fibra
  c.save(); c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 26; c.shadowOffsetY = 12; c.fillStyle = cor; c.beginPath(); c.moveTo(x, y);
  for (let i = 0; i <= w; i += 16) c.lineTo(x + i, y + rasga * (r() - 0.5)); for (let i = 0; i <= h; i += 11) c.lineTo(x + w + rasga * 1.7 * (r() - 0.5), y + i); for (let i = w; i >= 0; i -= 16) c.lineTo(x + i, y + h + rasga * (r() - 0.5)); for (let i = h; i >= 0; i -= 11) c.lineTo(x + rasga * 1.7 * (r() - 0.5), y + i);
  c.closePath(); c.fill(); c.shadowColor = 'transparent'; c.clip(); for (let i = 0; i < w * h / 900; i++) { c.fillStyle = r() > 0.5 ? 'rgba(90,70,40,.10)' : 'rgba(255,255,255,.20)'; c.fillRect(x + w * r(), y + h * r(), 1 + 5 * r(), 1 + 1.5 * r()); } c.restore();
}
/** 1 · batido na máquina de escrever, letra por letra, numa tira de papel */
export function maquina(c, tt, u, dur) {
  const al = saida(u, dur), r = rnd(semente(tt.txt)); c.save(); c.globalAlpha = al; sombraBase(c, 0.7 * clamp(u / 0.2));
  const tam = ajusta(c, tt.txt, '$px Maquina', 104, W - 420), w = Math.max(c.measureText(tt.txt).width, larguraSub(c, tt, '44px Maquina')) + 110, h = tam + 62 + (tt.sub ? 62 : 0), y = H - 120 - h; c.translate(X0 + w / 2, y + h / 2); c.rotate(-0.014); c.translate(-w / 2, -h / 2 + 160 * (1 - sai(clamp(u / 0.22))));
  papel(c, 0, 0, w, h, r, '#ece3cd'); c.textBaseline = 'alphabetic'; c.textAlign = 'left'; const n = Math.ceil(tt.txt.length * clamp((u - 0.15) / Math.min(0.75, 0.05 * tt.txt.length))); let x = 55; c.font = `${tam}px Maquina`;
  for (let i = 0; i < n; i++) { const q = tt.txt[i], a = c.measureText(tt.txt.slice(0, i)).width; c.save(); c.translate(x + a, 38 + tam * 0.80 + 3 * (r() - 0.5)); c.rotate(0.03 * (r() - 0.5)); c.fillStyle = tt.tipo === 'perigo' ? `rgba(168,24,18,${0.84 + 0.16 * r()})` : `rgba(24,20,18,${0.80 + 0.2 * r()})`; c.fillText(q, 0, 0); c.restore(); }
  if (tt.sub) { c.globalAlpha = al * clamp((u - 0.75) / 0.2); c.font = '44px Maquina'; c.fillStyle = tt.tipo === 'perigo' ? '#2a2420' : '#9c2018'; c.fillText(tt.sub, 58, h - 34); } c.restore();
}
/** 2 · etiqueta amarela de prova da perícia */
export function etiqueta(c, tt, u, dur) {
  const al = saida(u, dur), k = sai(clamp(u / 0.3)); c.save(); c.globalAlpha = al; const tam = ajusta(c, tt.txt, '$px Etiqueta', 124, W - 640), w = c.measureText(tt.txt).width + 90, h = tam + 34, y = H - 150 - h - (tt.sub ? 66 : 0), cor = tt.tipo === 'perigo' ? VERM : '#f4c320', esc = tt.tipo === 'perigo' ? '#fff' : '#14120e';
  c.translate(X0 - (w + 500) * (1 - k), y); c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = 28; c.shadowOffsetY = 10; c.fillStyle = '#14120e'; c.fillRect(0, 0, 150, h); c.fillStyle = cor; c.fillRect(150, 0, w, h); c.shadowColor = 'transparent';
  c.save(); c.beginPath(); c.rect(150 + w - 0, 0, 46, h); c.clip(); for (let i = -h; i < h + 60; i += 34) { c.fillStyle = '#14120e'; c.beginPath(); c.moveTo(150 + w + i, h); c.lineTo(150 + w + i + 17, h); c.lineTo(150 + w + i + 17 + h, 0); c.lineTo(150 + w + i + h, 0); c.fill(); } c.restore();
  c.textBaseline = 'middle'; c.textAlign = 'center'; c.fillStyle = '#fff'; c.font = '34px EtiquetaM'; c.fillText('PROVA', 75, h * 0.25); c.font = `${h * 0.56}px Etiqueta`; c.fillText(tt.num || '1', 75, h * 0.66); c.textAlign = 'left'; c.fillStyle = esc; c.font = `${tam}px Etiqueta`; c.fillText(tt.txt, 195, h * 0.54);
  if (tt.sub) { c.font = '48px EtiquetaM'; const ws = (c.measureText(tt.sub).width + 60) * sai(clamp((u - 0.22) / 0.25)); c.fillStyle = 'rgba(20,18,14,.94)'; c.fillRect(150, h, ws, 66); c.beginPath(); c.rect(150, h, ws, 66); c.clip(); c.fillStyle = '#fff'; c.fillText(tt.sub, 180, h + 35); } c.restore();
}
/** 3 · recorte de manchete de jornal antigo */
export function manchete(c, tt, u, dur) {
  const al = saida(u, dur), k = sai(clamp(u / 0.26)), r = rnd(semente(tt.txt)); c.save(); c.globalAlpha = al * clamp(u / 0.1); sombraBase(c, 0.6 * k); const tam = ajusta(c, tt.txt, '$px Manchete', 118, W - 460), w = Math.max(c.measureText(tt.txt).width + 120, larguraSub(c, tt, '600 44px Serifa') + 110, 620), h = tam + 96 + (tt.sub ? 66 : 0);
  c.translate(W / 2, H - 100 - h / 2); c.rotate(-0.022 - 0.12 * (1 - k)); c.scale(1.35 - 0.35 * k, 1.35 - 0.35 * k); c.translate(-w / 2, -h / 2); papel(c, 0, 0, w, h, r, '#d9cba6', 5); c.fillStyle = '#1c1712'; c.fillRect(34, 24, w - 68, 5); c.fillRect(34, 33, w - 68, 2);
  c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.font = `${tam}px Manchete`; c.fillStyle = tt.tipo === 'perigo' ? '#8e1a14' : '#1c1712'; c.fillText(tt.txt, w / 2, 48 + tam * 0.86); if (tt.sub) { c.fillStyle = '#1c1712'; c.fillRect(w / 2 - 60, 74 + tam, 120, 2); c.font = '600 44px Serifa'; c.fillText(tt.sub, w / 2, h - 30); } else c.fillRect(34, h - 28, w - 68, 2); c.restore();
}
/** 4 · documentário de streaming: limpo, sem contorno nem brilho */
export function documentario(c, tt, u, dur) {
  const al = saida(u, dur); c.save(); c.globalAlpha = al; sombraBase(c, 1.1 * clamp(u / 0.25)); const tam = ajusta(c, tt.txt, '600 $px Estreita', 112, W - 420), y = H - 130 - (tt.sub ? 72 : 0), hb = tam * 1.02 + (tt.sub ? 76 : 0), kb = sai(clamp(u / 0.25));
  c.fillStyle = tt.tipo === 'perigo' ? '#e0281e' : '#e8b23a'; c.fillRect(X0, y - tam * 0.92 + hb * (1 - kb), 9, hb * kb); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.save(); c.beginPath(); c.rect(X0 + 30, y - tam * 1.25, W, tam * 1.42); c.clip(); c.fillStyle = '#f6f1e6'; c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 14; c.font = `600 ${tam}px Estreita`; c.fillText(tt.txt, X0 + 42, y + tam * 1.3 * (1 - sai(clamp((u - 0.08) / 0.34)))); c.restore();
  if (tt.sub) { c.globalAlpha = al * clamp((u - 0.32) / 0.25); c.font = '46px EtiquetaM'; c.letterSpacing = '3px'; c.fillStyle = '#d8cfbc'; c.shadowColor = 'rgba(0,0,0,.7)'; c.shadowBlur = 10; c.fillText(tt.sub, X0 + 44, y + 68); c.letterSpacing = '0px'; } c.restore();
}
/** 5 · fita de rotuladora, letra em relevo */
export function rotuladora(c, tt, u, dur) {
  const al = saida(u, dur), fita = (txt, x, y, tam, cor, ini, vel) => { c.font = `600 ${tam}px Estreita`; const L = [...txt].map(q => Math.max(c.measureText(q).width, tam * 0.24) + tam * 0.16), w = L.reduce((a, b) => a + b, 0) + tam * 0.9, h = tam * 1.42, k = clamp((u - ini) / vel); if (!k) return; c.save(); c.translate(x, y); c.beginPath(); c.rect(-40, -40, 40 + w * k, h + 100); c.clip(); c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 20; c.shadowOffsetY = 9; const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, cor[0]); g.addColorStop(0.16, cor[1]); g.addColorStop(0.85, cor[1]); g.addColorStop(1, cor[2]); c.fillStyle = g; c.fillRect(0, 0, w, h); c.shadowColor = 'transparent'; c.fillStyle = 'rgba(255,255,255,.16)'; c.fillRect(0, h * 0.07, w, h * 0.05); const r = rnd(semente(txt)); let q = tam * 0.45; c.textAlign = 'center'; c.textBaseline = 'middle';
    [...txt].forEach((s, i) => { const cx = q + L[i] / 2, cy = h * 0.52 + tam * 0.05 * (r() - 0.5); c.fillStyle = 'rgba(0,0,0,.45)'; c.fillText(s, cx + 3, cy + 4); c.fillStyle = `rgba(250,248,242,${0.88 + 0.12 * r()})`; c.fillText(s, cx, cy); q += L[i]; }); c.restore(); };
  c.save(); c.globalAlpha = al; sombraBase(c, 0.6 * clamp(u / 0.2)); let tam = 92; c.font = `600 ${tam}px Estreita`; const est = [...tt.txt].reduce((a, q) => a + c.measureText(q).width + tam * 0.16, tam); if (est > W - 300) tam *= (W - 300) / est; const y = H - 130 - tam * 1.42 - (tt.sub ? 84 : 0); c.translate(X0, y); c.rotate(-0.012);
  fita(tt.txt, 0, 0, tam, tt.tipo === 'perigo' ? ['#e4483c', '#b81f18', '#7c120e'] : ['#4a4e56', '#23262c', '#0e1013'], 0, 0.45); if (tt.sub) fita(tt.sub.toUpperCase(), 26, tam * 1.42 + 16, 40, tt.tipo === 'perigo' ? ['#4a4e56', '#23262c', '#0e1013'] : ['#e4483c', '#b81f18', '#7c120e'], 0.4, 0.35); c.restore();
}
/** 6 · bilhete anônimo: letras recortadas de revista */
export function recorte(c, tt, u, dur) {
  const al = saida(u, dur), F = ['Manchete', '900 # Serifa', 'Grossa', 'Tipo', 'Etiqueta', 'Maquina', '700 # Estreita'], C = [['#efe6cf', '#1a1612'], ['#b4231b', '#fff4e4'], ['#1b1a1c', '#f3ead6'], ['#e9bb35', '#1a1612'], ['#d8cba9', '#8e1a14'], ['#f7f3ea', '#1a1612'], ['#2d5563', '#f6eedc']], f = (i, t) => { const s = F[i]; return s.includes('#') ? s.replace('#', t + 'px') : `${t}px ${s}`; };
  c.save(); c.globalAlpha = al; sombraBase(c, 0.75 * clamp(u / 0.2)); let tam = 112, L, w; const monta = () => { const r = rnd(semente(tt.txt)); let ant = -1, ac = -1; L = [...tt.txt].map(q => { let i, k; do i = Math.floor(r() * F.length); while (i === ant); do k = Math.floor(r() * C.length); while (k === ac); ant = i; ac = k; const t = tam * (0.86 + 0.24 * r()); c.font = f(i, t); return { q, i, k, t, w: q === ' ' ? tam * 0.34 : c.measureText(q).width + tam * 0.24, rot: 0.13 * (r() - 0.5), dy: tam * 0.12 * (r() - 0.5), s: r() }; }); w = L.reduce((a, b) => a + b.w + 5, 0); }; monta(); while (w > W - 200 && tam > 50) { tam -= 4; monta(); }
  let x = W / 2 - w / 2; const y = H - 170 - (tt.sub ? 60 : 0); L.forEach((l, n) => { const k = sai(clamp((u - 0.02 - 0.5 * n / L.length) / 0.14)); if (l.q !== ' ' && k > 0) { const r = rnd(n * 97 + 5), h = tam * 1.32; c.save(); c.globalAlpha = al * k; c.translate(x + l.w / 2, y + l.dy); c.rotate(l.rot + 0.4 * (1 - k)); c.scale(1.5 - 0.5 * k, 1.5 - 0.5 * k); papel(c, -l.w / 2, -h / 2, l.w, h, r, C[l.k][0], 5); c.font = f(l.i, l.t); c.fillStyle = C[l.k][1]; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(l.q, 0, l.t * 0.05); c.restore(); } x += l.w + 5; });
  if (tt.sub) { c.globalAlpha = al * clamp((u - 0.55) / 0.2); c.font = '44px Maquina'; const ws = c.measureText(tt.sub).width + 60; c.translate(W / 2, H - 92); c.rotate(0.008); papel(c, -ws / 2, -34, ws, 68, rnd(9), '#ece3cd', 4); c.fillStyle = '#1a1612'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tt.sub, 0, 4); } c.restore();
}
export const ESTILOS = [['Máquina de escrever', maquina], ['Etiqueta de prova', etiqueta], ['Manchete de jornal', manchete], ['Documentário', documentario], ['Fita de rotuladora', rotuladora], ['Letras recortadas', recorte]];

// escolha do dono (24/12/2026): manchete, máquina de escrever e documentário misturados
//   manchete: abertura de cada caso e o desfecho · máquina: pessoas e provas · documentário: bichos e explicações
const BICHOS = /V[ÍI]BORA|NAJA|^BUD$|^DINGO$/;
export function desenhaTitulo(c, tt, u, dur) {
  const e = tt.estilo || (/^caso \d/.test(tt.sub || '') || tt.txt === 'NINGUÉM FOI CONDENADO' || tt.txt === 'NO DIA DO DEPOIMENTO' ? 'manchete' : (tt.tipo === 'nome' && !BICHOS.test(tt.txt)) || /CARTAS|ATIRA|PESO/.test(tt.txt) ? 'maquina' : 'documentario');
  ({ manchete, maquina, documentario })[e](c, tt, u, dur);
}
