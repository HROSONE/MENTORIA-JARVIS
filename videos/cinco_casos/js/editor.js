// Editor de "5 casos reais" (16:9): lê linha.json e monta cada quadro em canvas 2D: fotos com movimento lento, cenas 3D e vídeos reais em quadros,
// gráficos 2D (g_casos.js), transição em chicote, número do caso no canto e títulos grandes. Protocolo: window.__total / window.__frame(t).
import { W, H, COR, clamp, lerp, suave, sai, rnd, FONTE, brilho, circulo } from './base.js';
import * as G from './g_casos.js';
import { iniciarMapa } from './mapa.js';
const tela = document.createElement('canvas'); tela.width = W; tela.height = H; document.body.appendChild(tela);
const ctx = tela.getContext('2d');
const bufA = new OffscreenCanvas(W, H), bufB = new OffscreenCanvas(W, H);
const L = await (await fetch('linha.json?' + Date.now())).json();
const PL = L.planos;
await iniciarMapa();

// ------------------------------------------------------------------ imagens (carregadas sob demanda, cache limitado)
const cache = new Map();
const urlDe = ref => {
  if (ref.startsWith('seq:')) { const [, src, n] = ref.split(':'); return `midia/${src}/f${String(n).padStart(5, '0')}.jpg`; }
  const [base, extra] = ref.split('#'); return 'midia/placas/' + base.replace(':', '_') + (extra ? '_' + extra + '.png' : '.jpg');
};
function carregar(ref) {
  const u = urlDe(ref); let e = cache.get(u);
  if (!e) {
    e = { img: null, pr: new Promise(ok => { const im = new Image(); im.onload = () => { e.img = im; ok(im); }; im.onerror = () => { console.warn('falta', u); ok(null); }; im.src = u; }) };
    cache.set(u, e);
    if (cache.size > 120) cache.delete(cache.keys().next().value);
  } else { cache.delete(u); cache.set(u, e); }
  return e.pr;
}
const img = ref => cache.get(urlDe(ref))?.img || null;
const NQ = await (await fetch('quadros.json?' + Date.now())).json();          // quantos quadros cada cena tem
function quadroSeq(pl, t) { const n = Math.min(pl.fim || 1e9, NQ[pl.src] || 1), disp = n - pl.ini - 1, prec = (pl.t1 - pl.t0) * 30, vel = pl.vel ? Math.min(pl.vel, disp / prec) : Math.min(1, disp / prec); return Math.max(0, Math.min(pl.ini + Math.floor(Math.max(0, t - pl.t0) * 30 * Math.max(0, vel) + 1e-3), n - 1)); }
function refsDe(pl, t) {
  if (pl.k === 'foto') return [pl.f];
  if (pl.k === 'seq') return [`seq:${pl.src}:${quadroSeq(pl, t)}`, ...(pl.f ? [pl.f] : [])];
  const r = [...(pl.f ? [pl.f] : []), ...(G.REFS[pl.g] ? G.REFS[pl.g](pl) : [])];
  return r;
}

// ------------------------------------------------------------------ um plano no buffer
function kenBurns(c, im, pl, p) {
  let s = 1, cx = 0.5, cy = 0.5;
  switch (pl.kb) {
    case 'in': s = lerp(1.0, 1.13, p); break; case 'out': s = lerp(1.13, 1.0, p); break;
    case 'esq': s = 1.1; cx = lerp(0.545, 0.455, p); break; case 'dir': s = 1.1; cx = lerp(0.455, 0.545, p); break;
    case 'cima': s = 1.1; cy = lerp(0.545, 0.455, p); break; case 'baixo': s = 1.1; cy = lerp(0.455, 0.545, p); break;
  }
  const sw = im.width / s, sh = im.height / s, sx = clamp(cx * im.width - sw / 2, 0, im.width - sw), sy = clamp(cy * im.height - sh / 2, 0, im.height - sh);
  c.drawImage(im, sx, sy, sw, sh, 0, 0, W, H);
  return (fx, fy) => [(fx * im.width - sx) / sw * W, (fy * im.height - sy) / sh * H];
}
function desenharPlano(c, pl, t) {
  const lt = Math.max(0, t - pl.t0), dur = pl.t1 - pl.t0, p = clamp(lt / dur);
  c.save(); c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  if (pl.k === 'foto') {
    const im = img(pl.f);
    if (im) {
      const conv = kenBurns(c, im, pl, p);
      if (pl.spot) {             // escurece tudo menos o bicho camuflado e marca com um anel
        const k = suave(clamp((lt - 0.8) / 0.8)), [x, y] = conv(pl.spot[0], pl.spot[1]), r = pl.spot[2] * W * 0.5;
        if (k) { c.save(); c.fillStyle = `rgba(0,0,0,${0.6 * k})`; c.beginPath(); c.rect(0, 0, W, H); c.ellipse(x, y, r * 1.25, r * 0.8, 0, 0, Math.PI * 2, true); c.fill('evenodd'); c.restore();
          c.save(); c.globalAlpha = k; c.setLineDash([18, 12]); c.lineDashOffset = -lt * 30; brilho(c, COR.azul, 4, () => { c.beginPath(); c.ellipse(x, y, r * 1.25, r * 0.8, 0, 0, Math.PI * 2); }, 16); c.restore(); }
      }
    }
    const v = c.createRadialGradient(W / 2, H / 2, H * 0.4, W / 2, H / 2, W * 0.72); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.42)'); c.fillStyle = v; c.fillRect(0, 0, W, H);
  } else if (pl.k === 'seq') {
    const im = img(`seq:${pl.src}:${quadroSeq(pl, t)}`); if (im) { if (pl.pb) c.filter = 'grayscale(1) brightness(0.74) contrast(1.32)'; c.imageSmoothingQuality = 'high'; c.drawImage(im, 0, 0, W, H); c.filter = 'none'; }
  } else {
    const fn = G[pl.g]; if (fn) fn(c, { p, lt, dur, t, a: pl, img }); else { c.fillStyle = '#300'; c.fillRect(0, 0, W, H); }
  }
  if (pl.pb) { const v = c.createRadialGradient(W / 2, H / 2, H * 0.34, W / 2, H / 2, W * 0.66); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.72)'); c.fillStyle = v; c.fillRect(0, 0, W, H); const r = rnd(Math.floor(t * 24) + 3); c.fillStyle = 'rgba(255,255,255,.06)'; for (let i = 0; i < 500; i++) c.fillRect(r() * W, r() * H, 2, 2); c.fillStyle = 'rgba(255,255,255,.16)'; if (r() > 0.6) c.fillRect(r() * W, 0, 2, H); }   // grão de filme antigo
  if (pl.sobre) G.SOBRE[pl.sobre](c, { p, lt, dur, t, a: pl, img });
  c.restore();
}
function compor(dest, buf, pl, t, prev) {
  const lt = t - pl.t0; const entra = pl.p && !(prev && prev.p);
  const punch = entra ? 1 + 0.06 * (1 - sai(clamp(lt / 0.32))) : pl.k === 'foto' && !pl.tr ? 1 + 0.030 * (1 - sai(clamp(lt / 0.45))) : 1;   // todo corte de foto assenta macio; no perigo, soco
  dest.save();
  if (pl.p) dest.filter = 'contrast(1.08) saturate(1.1) brightness(0.97)';
  if (punch !== 1) { dest.translate(W / 2, H / 2); dest.scale(punch, punch); dest.translate(-W / 2, -H / 2); }
  dest.drawImage(buf, 0, 0); dest.restore();
  if (pl.p) {
    const g = dest.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, W * 0.72); g.addColorStop(0, 'rgba(120,0,0,0)'); g.addColorStop(1, 'rgba(110,0,0,0.30)');
    dest.fillStyle = g; dest.fillRect(0, 0, W, H);
    if (entra && lt < 0.12) { dest.fillStyle = `rgba(255,255,255,${0.22 * (1 - lt / 0.12)})`; dest.fillRect(0, 0, W, H); }
  }
}

// ------------------------------------------------------------------ número do caso no canto
function selo(c, t, pl) {
  if (!pl.sec) return;
  const ini = PL.find(q => q.sec === pl.sec).t0, k = clamp((t - ini) / 0.35);
  const esc = k < 1 ? 1 + 0.5 * Math.sin(k * Math.PI) * (1 - k) + (1 - sai(k)) * 0.4 : 1, x = W - 86, y = 82;
  c.save(); c.globalAlpha = clamp((t - ini + 0.15) / 0.15); c.translate(x, y); c.scale(esc, esc);
  circulo(c, 0, 0, 44); c.fillStyle = 'rgba(16,8,8,0.66)'; c.fill();
  c.strokeStyle = '#ff5a48'; c.lineWidth = 3.5; c.shadowColor = '#ff5a48'; c.shadowBlur = 16; c.stroke(); c.shadowBlur = 0;
  c.font = `bold 50px ${FONTE}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.fillText(String(pl.sec), 0, 3);
  c.restore();
}

// ------------------------------------------------------------------ aviso honesto: o que é encenação
const LEG = { REC: 'RECONSTITUIÇÃO', 'REC-J': 'RECONSTITUIÇÃO · SEGUNDO A JUSTIÇA', ILUS: 'ILUSTRAÇÃO' };
function legenda(c, t, pl, i) {
  if (!pl.leg) return; let j = i; while (j > 0 && PL[j - 1].leg === pl.leg) j--; const k = clamp((t - PL[j].t0 - 0.1) / 0.25); if (!k) return;
  c.save(); c.globalAlpha = 0.92 * k; c.font = `700 25px ${FONTE}`; const w = c.measureText(LEG[pl.leg]).width; c.fillStyle = 'rgba(8,10,16,0.62)'; c.beginPath(); c.roundRect(44, 44, w + 58, 50, 10); c.fill();
  c.fillStyle = pl.leg === 'ILUS' ? '#7fd0ff' : '#ffce5a'; c.fillRect(44, 54, 6, 30); c.fillStyle = '#fff'; c.textBaseline = 'middle'; c.fillText(LEG[pl.leg], 70, 70); c.restore();
}

// ------------------------------------------------------------------ títulos grandes nos momentos importantes
const COR_TIT = { nome: '#5fc8ff', perigo: '#ff4d5e', termo: '#ffd25e' };
function titulo(c, t) {
  for (const tt of (L.titulos || [])) {
    if (t < tt.t0 || t > tt.t1) continue;
    const u = t - tt.t0, ent = sai(clamp(u / 0.28)), sa = 1 - clamp((t - (tt.t1 - 0.3)) / 0.3), al = Math.min(ent, sa);
    const cor = COR_TIT[tt.tipo] || '#fff', y = H - 190;
    c.save(); c.globalAlpha = al;
    const g = c.createLinearGradient(0, H - 380, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.72)'); c.fillStyle = g; c.fillRect(0, H - 380, W, 380);
    let tam = 112; c.font = `900 ${tam}px ${FONTE}`; while (c.measureText(tt.txt).width > W - 240 && tam > 60) { tam -= 4; c.font = `900 ${tam}px ${FONTE}`; }
    const larg = c.measureText(tt.txt).width, esc = 1.18 - 0.18 * ent;
    c.translate(W / 2, y); c.scale(esc, esc);
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.lineWidth = 10; c.strokeStyle = 'rgba(0,0,0,0.75)'; c.lineJoin = 'round'; c.strokeText(tt.txt, 0, 0);
    c.shadowColor = cor; c.shadowBlur = 26; c.fillStyle = '#fff'; c.fillText(tt.txt, 0, 0); c.shadowBlur = 0;
    const lb = (larg + 40) * sai(clamp((u - 0.12) / 0.35)); c.fillStyle = cor; c.fillRect(-lb / 2, tam * 0.58, lb, 8);
    if (tt.sub) { c.font = `italic 600 44px ${FONTE}`; c.globalAlpha = al * clamp((u - 0.25) / 0.3); c.lineWidth = 6; c.strokeText(tt.sub, 0, tam * 0.58 + 52); c.fillStyle = cor; c.fillText(tt.sub, 0, tam * 0.58 + 52); }
    c.restore();
  }
}

// ------------------------------------------------------------------ quadro
const TR = 0.34;
const achar = t => { let i = PL.findIndex(q => t >= q.t0 && t < q.t1); return i < 0 ? PL.length - 1 : i; };
async function quadro(t) {
  const i = achar(t), pl = PL[i], nx = PL[i + 1], pv = PL[i - 1];
  let trans = null;
  if (nx && nx.tr === 'chicote' && t > nx.t0 - TR / 2) trans = { a: pl, ta: t, b: nx, tb: nx.t0, m: (t - (nx.t0 - TR / 2)) / TR, pa: pv };
  else if (pl.tr === 'chicote' && pv && t < pl.t0 + TR / 2) trans = { a: pv, ta: pv.t1 - 1e-3, b: pl, tb: t, m: 0.5 + (t - pl.t0) / TR, pa: PL[i - 2] };
  const precisa = trans ? [...refsDe(trans.a, trans.ta), ...refsDe(trans.b, trans.tb)] : refsDe(pl, t);
  await Promise.all(precisa.map(carregar));
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  if (!trans) {
    const ba = bufA.getContext('2d'); desenharPlano(ba, pl, t); compor(ctx, bufA, pl, t, pv);
  } else {
    const ba = bufA.getContext('2d'), bb = bufB.getContext('2d');
    desenharPlano(ba, trans.a, trans.ta); desenharPlano(bb, trans.b, trans.tb);
    const e = suave(trans.m), off = e * W, borrao = Math.sin(Math.PI * clamp(trans.m)) * 140;
    for (const [buf, x0] of [[bufA, -off], [bufB, W - off]]) {
      ctx.save(); ctx.globalAlpha = 1 / 5;
      for (let k = -2; k <= 2; k++) ctx.drawImage(buf, x0 + k * borrao / 2, 0);
      ctx.restore();
    }
    ctx.fillStyle = `rgba(255,255,255,${0.12 * Math.sin(Math.PI * clamp(trans.m))})`; ctx.fillRect(0, 0, W, H);
  }
  selo(ctx, t, trans ? (trans.m > 0.5 ? trans.b : trans.a) : pl);
  { const q = trans ? (trans.m > 0.5 ? trans.b : trans.a) : pl; legenda(ctx, t, q, PL.indexOf(q)); }
  titulo(ctx, t);
  const fim = clamp((t - (L.fim - 0.9)) / 0.9); if (fim > 0) { ctx.fillStyle = `rgba(0,0,0,${fim})`; ctx.fillRect(0, 0, W, H); }
}

window.__total = L.fim;
window.__planos = PL;
window.__setTime = t => quadro(t);
window.__frame = async (t, opc = {}) => { await quadro(t); return tela.toDataURL('image/jpeg', opc.jpeg ?? 0.9); };
window.__ready = true;
const Q = new URLSearchParams(location.search); if (Q.has('t')) quadro(+Q.get('t'));
