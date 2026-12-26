// Editor do filme (16:9, 24 qps): lê linha.json e monta cada quadro em canvas 2D: cenas renderizadas e vídeos reais (seq), fotos da NASA com câmera (foto), desenhos (g), títulos.
import { carregarFontes, desenhaTitulo } from '../../cinco_casos/js/titulos.js';
import { W, H, clamp, lerp, suave, macio, sai, rnd, carregarSprites, txt } from './ceu.js';
import * as G from './g_marte.js';
const FPS = 24, tela = document.createElement('canvas'); tela.width = W; tela.height = H; document.body.appendChild(tela); const ctx = tela.getContext('2d'), bA = new OffscreenCanvas(W, H), bB = new OffscreenCanvas(W, H);
const L = await (await fetch('linha.json?' + Date.now())).json(), PL = L.planos, TR = .34; await Promise.all([carregarFontes(), carregarSprites()]);
const cache = new Map(), urlSeq = (s, n) => `midia/f/${s}/f${String(n).padStart(5, '0')}.jpg`, urlDe = r => r.startsWith('seq:') ? urlSeq(...r.split(':').slice(1)) : `midia/foto/${r}.jpg`;
function carregar(r) { let e = cache.get(r); if (e) { cache.delete(r); cache.set(r, e); return e.pr; } e = { img: null }; e.pr = new Promise(ok => { const i = new Image(); i.onload = () => { e.img = i; ok(); }; i.onerror = () => { console.warn('FALTA', urlDe(r)); ok(); }; i.src = urlDe(r); }); cache.set(r, e); if (cache.size > 24) cache.delete(cache.keys().next().value); return e.pr; }
const img = r => cache.get(r)?.img || null;
/** quadro da sequência: ini + tempo × fps da fonte × vel; segura no último */
function nSeq(pl, t) { const f = pl.ini + Math.max(0, t - pl.t0) * (pl.fps || FPS) * (pl.vel || 1) + 1e-3; return Math.min(Math.floor(f), pl.fim ?? 1e9); }
const refs = (pl, t) => [...(pl.k === 'foto' ? [pl.f] : pl.k === 'seq' ? [`seq:${pl.src}:${nSeq(pl, t)}`] : []), ...(pl.f2 ? [pl.f2] : []), ...(pl.fs || [])];
function camera(c, im, C0, C1, u) { const cx = lerp(C0[0], C1[0], u) * im.width, cy = lerp(C0[1], C1[1], u) * im.height, w = Math.exp(lerp(Math.log(C0[2]), Math.log(C1[2]), u)) * im.width, h = w * H / W; c.imageSmoothingQuality = 'high'; c.drawImage(im, clamp(cx - w / 2, 0, Math.max(0, im.width - w)), clamp(cy - h / 2, 0, Math.max(0, im.height - h)), w, h, 0, 0, W, H); }
function vinheta(c, a = .42) { const v = c.createRadialGradient(W / 2, H / 2, H * .42, W / 2, H / 2, W * .70); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${a})`); c.fillStyle = v; c.fillRect(0, 0, W, H); }
function desenhar(c, pl, t) {
  const lt = Math.max(0, t - pl.t0), dur = pl.t1 - pl.t0, p = clamp(lt / dur); c.save(); c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  if (pl.k === 'foto') { const im = img(pl.f); if (im) { if (pl.filtro) c.filter = pl.filtro; camera(c, im, pl.de, pl.ate, pl.reto ? p : lerp(p, suave(p), .6)); c.filter = 'none'; if (pl.f2) { const k = macio((lt - pl.troca[0]) / (pl.troca[1] - pl.troca[0])), j = img(pl.f2); if (j && k > 0) { c.globalAlpha = k; camera(c, j, pl.de2 || pl.de, pl.ate2 || pl.ate, p); c.globalAlpha = 1; } } vinheta(c); } }
  else if (pl.k === 'seq') { const im = img(`seq:${pl.src}:${nSeq(pl, t)}`); if (im) { if (pl.filtro) c.filter = pl.filtro; c.imageSmoothingQuality = 'high'; const z = pl.zoom ? lerp(pl.zoom[0], pl.zoom[1], suave(p)) : 1, fx = pl.foco?.[0] ?? .5, fy = pl.foco?.[1] ?? .5, w = im.width / z, h = Math.min(im.height, w * H / W); c.drawImage(im, (im.width - w) * fx, (im.height - h) * fy, w, h, 0, 0, W, H); c.filter = 'none'; if (pl.vin) vinheta(c, pl.vin); } }
  else if (G[pl.g]) G[pl.g](c, { p, lt, dur, t, a: pl, img }); else { c.fillStyle = '#300'; c.fillRect(0, 0, W, H); }
  if (pl.cor) { c.fillStyle = pl.cor; c.fillRect(0, 0, W, H); } if (pl.sobre) G.SOBRE[pl.sobre](c, { p, lt, dur, t, a: pl, img });
  if (pl.aviso) { const k = clamp((lt - .2) / .3); c.globalAlpha = .9 * k; c.font = '30px EtiquetaM'; const w = c.measureText(pl.aviso).width; c.fillStyle = 'rgba(8,10,16,.62)'; c.beginPath(); c.roundRect(44, 44, w + 46, 48, 10); c.fill(); c.fillStyle = '#7fd0ff'; c.fillRect(44, 53, 5, 30); c.fillStyle = '#fff'; c.textBaseline = 'middle'; c.fillText(pl.aviso, 66, 69); c.globalAlpha = 1; }
  c.restore();
}
/** tremida do motor: soma de senos, sem salto */
const treme = (t, a) => [a * (Math.sin(t * 61) + .6 * Math.sin(t * 97 + 1)), a * (Math.sin(t * 73 + 2) + .6 * Math.sin(t * 113))];
function por(d, b, pl, t, prev) { d.save(); const lt = t - pl.t0, s = pl.k === 'foto' && !pl.tr && prev ? 1 + .022 * (1 - sai(lt / .45)) : 1; if (pl.treme) { const [x, y] = treme(t, pl.treme); d.translate(W / 2 + x, H / 2 + y); d.scale(1.02, 1.02); d.translate(-W / 2, -H / 2); } else if (s !== 1) { d.translate(W / 2, H / 2); d.scale(s, s); d.translate(-W / 2, -H / 2); } d.drawImage(b, 0, 0); d.restore(); if (pl.tr === 'clarao' && lt < .5) { d.fillStyle = `rgba(255,250,240,${.95 * (1 - lt / .5) ** 2})`; d.fillRect(0, 0, W, H); } if (pl.tr === 'preto' && lt < .5) { d.fillStyle = `rgba(0,0,0,${1 - suave(lt / .5)})`; d.fillRect(0, 0, W, H); } }
async function quadro(t) {
  let i = PL.findIndex(q => t >= q.t0 - 1e-6 && t < q.t1 - 1e-6); if (i < 0) i = PL.length - 1; const pl = PL[i], nx = PL[i + 1], pv = PL[i - 1]; let T = null; const D = q => q.dtr || (q.tr === 'fusao' ? .7 : TR), eh = q => q && (q.tr === 'chicote' || q.tr === 'fusao');
  if (eh(nx) && t > nx.t0 - D(nx) / 2) T = { a: pl, ta: t, b: nx, tb: nx.t0, m: (t - (nx.t0 - D(nx) / 2)) / D(nx), tr: nx.tr }; else if (eh(pl) && pv && t < pl.t0 + D(pl) / 2) T = { a: pv, ta: pv.t1 - 1e-3, b: pl, tb: t, m: .5 + (t - pl.t0) / D(pl), tr: pl.tr };
  await Promise.all((T ? [...refs(T.a, T.ta), ...refs(T.b, T.tb)] : refs(pl, t)).map(carregar)); ctx.globalAlpha = 1; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); const a = bA.getContext('2d'), b = bB.getContext('2d');
  if (!T) { desenhar(a, pl, t); por(ctx, bA, pl, t, pv); } else { desenhar(a, T.a, T.ta); desenhar(b, T.b, T.tb); if (T.tr === 'fusao') { ctx.drawImage(bA, 0, 0); ctx.globalAlpha = suave(T.m); ctx.drawImage(bB, 0, 0); ctx.globalAlpha = 1; } else { const e = suave(T.m), off = e * W, bo = Math.sin(Math.PI * clamp(T.m)) * 140; for (const [q, x] of [[bA, -off], [bB, W - off]]) for (let k = 0; k < 6; k++) { ctx.globalAlpha = 1 / (k + 1); ctx.save(); ctx.beginPath(); ctx.rect(x, 0, W, H); ctx.clip(); ctx.drawImage(q, x + (k / 5 - .5) * bo, 0); ctx.restore(); } ctx.globalAlpha = 1; } }
  for (const q of L.titulos) if (t >= q.t0 && t <= q.t1) desenhaTitulo(ctx, q, t - q.t0, q.t1 - q.t0);
  const f = clamp((t - (L.fim - 1.1)) / .9); if (f > 0) { ctx.fillStyle = `rgba(0,0,0,${f})`; ctx.fillRect(0, 0, W, H); }
}
window.__total = L.fim; window.__planos = PL; window.__setTime = quadro; window.__frame = async (t, o = {}) => { await quadro(t); return tela.toDataURL('image/jpeg', o.jpeg ?? .93); }; window.__ready = true; const Q = new URLSearchParams(location.search); if (Q.has('t')) quadro(+Q.get('t'));
