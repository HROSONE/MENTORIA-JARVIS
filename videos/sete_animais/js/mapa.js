// Mapa-múndi em projeção equiretangular (dados: world-atlas 50m, Natural Earth, domínio público; estados do Brasil: click_that_hood).
// O continente é desenhado uma vez num canvas grande (longitude -180..360, para o Pacífico não cortar) e recortado a cada quadro.
import { W, H, COR, clamp, lerp, suave, sai, faixa, brilho, circulo, ondas } from './base.js';
const K = 8, BW = 540 * K, BH = 180 * K;
const pr = (lon, lat) => [(lon + 180) * K, (90 - lat) * K];
let terra = null, paises = {}, estados = [];

function anel(path, coords, off) { coords.forEach(([lon, lat], i) => { const [x, y] = pr(lon + off, lat); i ? path.lineTo(x, y) : path.moveTo(x, y); }); path.closePath(); }
function caminhoGeo(geo, offs = [0, 360]) {
  const p = new Path2D(); const polys = geo.type === 'Polygon' ? [geo.coordinates] : geo.type === 'MultiPolygon' ? geo.coordinates : [];
  for (const off of offs) for (const poly of polys) for (const r of poly) anel(p, r, off); return p;
}
export async function iniciarMapa() {
  const topo = await (await fetch('midia/mapas/paises.json')).json();
  const fc = window.topojson.feature(topo, topo.objects.countries);
  terra = document.createElement('canvas'); terra.width = BW; terra.height = BH; const c = terra.getContext('2d');
  for (const f of fc.features) { const p = caminhoGeo(f.geometry); paises[f.id] = p; c.fillStyle = '#17415f'; c.fill(p); }
  c.strokeStyle = 'rgba(127,208,255,0.55)'; c.lineWidth = 1.2; for (const id in paises) c.stroke(paises[id]);
  const br = await (await fetch('midia/mapas/br_estados.json')).json();
  estados = br.map(e => { const p = new Path2D(); for (const r of e.r) anel(p, r, 0); return { ...e, p }; });
}
const AMERICAS = ['484', '320', '084', '340', '222', '558', '188', '591', '170', '862', '328', '740', '218', '604', '076', '068', '600', '032', '858', '152', '780'];
const REG = {
  indico: [[42, -2], [52, 12], [70, 20], [88, 18], [98, 8], [104, -4], [116, -12], [114, -34], [80, -38], [40, -34], [34, -20]],
  pacifico: [[100, 22], [122, 32], [150, 30], [185, 24], [215, 16], [215, -24], [180, -36], [152, -32], [150, -22], [140, -10], [125, -10], [108, -4]],
  ausNorte: [[112, -21], [120, -15], [126, -11], [131, -9.5], [137, -10.5], [142, -9], [146, -13], [150, -19], [154, -25], [150, -27], [145, -20], [139, -17.5], [134, -15], [128, -16], [122, -19.5], [114, -25]],
};
const VISTA = { indopac: [128, -5, 200], aus_asia: [124, -10, 78], aus_norte: [134, -19, 52], brasil_sse: [-51, -21, 34], americas: [-74, -4, 112], brasil: [-54, -13, 66] };

export function mapa(c, s) {
  const { lt, p, a } = s; const verm = '255,77,77';
  let [lo, la, sp] = VISTA[a.foco || a.reg]; const z = lerp(1.14, 1, sai(Math.min(1, lt / 2.5)));
  if (a.reg === 'americas' && a.foco === 'brasil') { const k = suave(faixa(p, 0.45, 0.95)); const [l2, a2, s2] = VISTA.americas; [lo, la, sp] = [lerp(l2, lo, k), lerp(a2, la, k), lerp(s2, sp, k)]; }
  sp *= z; const esc = W / (sp * K), [cx, cy] = pr(lo, la);
  // oceano
  const g = c.createRadialGradient(W / 2, H / 2, 100, W / 2, H / 2, W * 0.75); g.addColorStop(0, '#0b2a45'); g.addColorStop(1, '#030a14'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.save(); c.setTransform(esc, 0, 0, esc, W / 2 - cx * esc, H / 2 - cy * esc);
  // grade de latitude/longitude
  c.strokeStyle = 'rgba(127,208,255,0.10)'; c.lineWidth = 1 / esc; c.beginPath();
  for (let lon = -180; lon <= 360; lon += 10) { const [x] = pr(lon, 0); c.moveTo(x, 0); c.lineTo(x, BH); }
  for (let lat = -80; lat <= 80; lat += 10) { const [, y] = pr(0, lat); c.moveTo(0, y); c.lineTo(BW, y); } c.stroke();
  const [, ye] = pr(0, 0); c.strokeStyle = 'rgba(255,209,102,0.25)'; c.setLineDash([12 / esc, 10 / esc]); c.beginPath(); c.moveTo(0, ye); c.lineTo(BW, ye); c.stroke(); c.setLineDash([]);
  // região do bicho na água (por baixo do continente)
  const kr = sai(faixa(lt, 0.25, 1.1)), pul = 0.75 + 0.25 * Math.sin(lt * 4);
  const regs = a.reg === 'indopac' ? ['indico', 'pacifico'] : a.reg === 'aus_norte' ? ['ausNorte'] : [];
  for (const nome of regs) { const pth = new Path2D(); anel(pth, REG[nome], 0); c.save(); c.globalAlpha = kr; c.fillStyle = `rgba(${verm},${0.32 * pul})`; c.shadowColor = `rgb(${verm})`; c.shadowBlur = 40; c.fill(pth); c.strokeStyle = `rgba(${verm},0.9)`; c.lineWidth = 3 / esc; c.setLineDash([14 / esc, 10 / esc]); c.lineDashOffset = -lt * 40 / esc; c.stroke(pth); c.restore(); }
  c.drawImage(terra, 0, 0);
  // países ou estados em destaque
  if (a.reg === 'americas') { c.save(); c.globalAlpha = kr; c.fillStyle = `rgba(${verm},${0.55 * pul})`; c.shadowColor = `rgb(${verm})`; c.shadowBlur = 30; for (const id of AMERICAS) if (paises[id]) c.fill(paises[id]); c.restore();
    if (a.foco === 'brasil' && paises['076']) { const kb = faixa(p, 0.5, 0.85); c.save(); c.globalAlpha = kb; c.strokeStyle = '#fff'; c.lineWidth = 5 / esc; c.shadowColor = '#fff'; c.shadowBlur = 20; c.stroke(paises['076']); c.restore(); } }
  if (a.reg === 'brasil_sse') { for (const e of estados) { c.save(); c.strokeStyle = 'rgba(127,208,255,0.6)'; c.lineWidth = 1.5 / esc; c.stroke(e.p);
      if (e.sse) { c.globalAlpha = kr; c.fillStyle = `rgba(${verm},${0.6 * pul})`; c.shadowColor = `rgb(${verm})`; c.shadowBlur = 30; c.fill(e.p); } c.restore(); } }
  c.restore();
  // pontos pulsando (Austrália e Sudeste Asiático)
  if (a.foco === 'aus_asia') for (const [lon, lat, d] of [[134, -24, 0.3], [108, 4, 0.8], [121, 13, 1.1]]) {
    const k = faixa(lt, d, d + 0.3); if (!k) continue; const [x, y] = pr(lon, lat); const sx = W / 2 + (x - cx) * esc, sy = H / 2 + (y - cy) * esc;
    c.save(); c.globalAlpha = k; circulo(c, sx, sy, 12); c.fillStyle = '#fff'; c.shadowColor = COR.verm; c.shadowBlur = 20; c.fill(); c.restore(); ondas(c, sx, sy, lt, COR.verm, { n: 2, r0: 14, r1: 90 });
  }
  const v = c.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.7); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.55)'); c.fillStyle = v; c.fillRect(0, 0, W, H);
}
