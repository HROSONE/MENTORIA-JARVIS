// Editor do vídeo "7 animais" (16:9): lê linha.json e monta cada quadro em canvas 2D:
// fotos com movimento lento, sequências 3D (tubarão, irukandji), gráficos 2D, transição em chicote entre os bichos,
// cor de perigo, número do bicho no canto e escurecimento no fim. Protocolo de render: window.__total / window.__frame(t).
import { W, H, COR, clamp, lerp, suave, sai, FONTE, brilho, circulo } from './base.js';
import * as GC from './g_corpo.js';
import * as GB from './g_bichos.js';
import { mapa, iniciarMapa } from './mapa.js';

const G = { ...GC, ...GB, mapa };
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
    if (cache.size > 140) cache.delete(cache.keys().next().value);
  } else { cache.delete(u); cache.set(u, e); }
  return e.pr;
}
const img = ref => cache.get(urlDe(ref))?.img || null;
const SEQ_N = { tub: 75, iru: 720 };
const SEG_IRU = [0, 150, 300, 450, 600, 720];
function quadroSeq(pl, t) {
  const lt = Math.max(0, t - pl.t0), dur = pl.t1 - pl.t0;
  let fimSeg = SEQ_N[pl.src]; if (pl.src === 'iru') fimSeg = SEG_IRU.find(x => x > pl.ini) ?? 720;
  const disp = fimSeg - pl.ini - 1, prec = dur * 30, vel = Math.min(1, disp / prec);
  return Math.min(pl.ini + Math.floor(lt * 30 * vel), fimSeg - 1);
}
function refsDe(pl, t) {
  if (pl.k === 'foto') return [pl.f];
  if (pl.k === 'seq') return [`seq:${pl.src}:${quadroSeq(pl, t)}`];
  const r = ['f', 'a', 'b', 'c'].map(k => pl[k]).filter(v => typeof v === 'string' && v.includes(':'));
  if (pl.g === 'aneis') r.push(pl.f + '#aneis');
  if (pl.g === 'sete') r.push(...GB.SETE.filter(Boolean));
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
    const im = img(`seq:${pl.src}:${quadroSeq(pl, t)}`); if (im) c.drawImage(im, 0, 0, W, H);
  } else {
    const fn = G[pl.g]; if (fn) fn(c, { p, lt, dur, t, a: pl, img }); else { c.fillStyle = '#300'; c.fillRect(0, 0, W, H); }
  }
  c.restore();
}
function compor(dest, buf, pl, t, prev) {
  const lt = t - pl.t0; const entra = pl.p && !(prev && prev.p);
  const punch = entra ? 1 + 0.035 * (1 - sai(clamp(lt / 0.3))) : 1;
  dest.save();
  if (pl.p) dest.filter = 'contrast(1.14) saturate(1.12) brightness(0.9)';
  if (punch !== 1) { dest.translate(W / 2, H / 2); dest.scale(punch, punch); dest.translate(-W / 2, -H / 2); }
  dest.drawImage(buf, 0, 0); dest.restore();
  if (pl.p) {
    const g = dest.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, W * 0.72); g.addColorStop(0, 'rgba(120,0,0,0)'); g.addColorStop(1, 'rgba(110,0,0,0.5)');
    dest.fillStyle = g; dest.fillRect(0, 0, W, H);
    if (entra && lt < 0.12) { dest.fillStyle = `rgba(255,255,255,${0.22 * (1 - lt / 0.12)})`; dest.fillRect(0, 0, W, H); }
  }
}

// ------------------------------------------------------------------ número do bicho no canto
function selo(c, t, pl) {
  if (!pl.sec) return;
  const ini = PL.find(q => q.sec === pl.sec).t0, k = clamp((t - ini) / 0.35);
  const esc = k < 1 ? 1 + 0.5 * Math.sin(k * Math.PI) * (1 - k) + (1 - sai(k)) * 0.4 : 1, x = W - 86, y = 82;
  c.save(); c.globalAlpha = clamp((t - ini + 0.15) / 0.15); c.translate(x, y); c.scale(esc, esc);
  circulo(c, 0, 0, 44); c.fillStyle = 'rgba(4,14,26,0.62)'; c.fill();
  c.strokeStyle = COR.azul; c.lineWidth = 3.5; c.shadowColor = COR.azul; c.shadowBlur = 16; c.stroke(); c.shadowBlur = 0;
  c.font = `bold 50px ${FONTE}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.fillText(String(pl.sec), 0, 3);
  c.restore();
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
  const fim = clamp((t - (L.fim - 0.9)) / 0.9); if (fim > 0) { ctx.fillStyle = `rgba(0,0,0,${fim})`; ctx.fillRect(0, 0, W, H); }
}

window.__total = L.fim;
window.__planos = PL;
window.__setTime = t => quadro(t);
window.__frame = async (t, opc = {}) => { await quadro(t); return tela.toDataURL('image/jpeg', opc.jpeg ?? 0.9); };
window.__ready = true;
const Q = new URLSearchParams(location.search); if (Q.has('t')) quadro(+Q.get('t'));
