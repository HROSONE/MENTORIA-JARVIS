/* ======================= PARTE 1 ======================= */
const HZ = 640;
const litOf = d => d < .2 || d > .86 ? .25 : d < .27 ? lerp(.25, 1, range(d, .2, .27)) : d > .8 ? lerp(1, .25, range(d, .8, .86)) : 1;
function rigFor(d, lit) {
  const amb = mix('#8E8C9C', '#FFF6EA', lit), rim = mix('#9FB4FF', d > .6 ? '#FFB46A' : '#FFE2A8', lit);
  return rig({ amb, k: [d > .5 ? 1 : -1, -.25], sh: '#2a1a30', shO: .4 * lit, shD: 26, rims: [{ c: rim, k: [d > .5 ? -1 : 1, -.4], w: 7, o: .85 }] });
}
// casa da fazenda (frente), com fumaça na chaminé e janelas acesas ao amanhecer/noite
function house(x, y, s, lit = 1, t = 0) {
  const wall = mix('#EDE6D6', '#2a2832', 1 - lit), wd = mix('#C9BFAA', '#1c1b24', 1 - lit), roof = mix('#7A2A22', '#1e1215', 1 - lit), trim = mix('#FFFFFF', '#4a4858', 1 - lit);
  const on = lit < .7 ? 1 : 0, win = on ? '#FFC870' : '#9CC4E8';
  let p = `<g transform="translate(${x},${y}) scale(${s})">`;
  p += `<rect x="130" y="-500" width="54" height="150" fill="${mix('#8E5A48', '#2a1c1c', 1 - lit)}"/>`;
  p += `<rect x="-270" y="-270" width="540" height="270" fill="${wall}"/>`;
  for (let yy = -250; yy < 0; yy += 26) p += `<line x1="-270" y1="${yy}" x2="270" y2="${yy}" stroke="${wd}" stroke-width="3"/>`;
  p += `<path d="M-320 -262 L0 -470 L320 -262Z" fill="${roof}"/><path d="M-320 -262 L0 -470 L320 -262" fill="none" stroke="${trim}" stroke-width="8" stroke-linejoin="round"/>`;
  for (const wx of [-190, 120]) p += `<rect x="${wx}" y="-210" width="100" height="110" fill="${win}"/><path d="M${wx + 50} -210 V-100 M${wx} -155 H${wx + 100}" stroke="${trim}" stroke-width="6"/><rect x="${wx}" y="-210" width="100" height="110" fill="none" stroke="${trim}" stroke-width="8"/>`;
  if (on) p += `<ellipse cx="-140" cy="-155" rx="150" ry="130" fill="url(#gWarm)" opacity=".7"/><ellipse cx="170" cy="-155" rx="150" ry="130" fill="url(#gWarm)" opacity=".7"/>`;
  p += `<rect x="-40" y="-170" width="80" height="170" fill="${mix('#6B4A2E', '#1a1410', 1 - lit)}" stroke="${trim}" stroke-width="7"/>`;
  p += `<rect x="-300" y="-8" width="600" height="14" fill="${trim}" opacity=".9"/>`;
  // fumaça
  for (let i = 0; i < 6; i++) { const q = ((t * 24 + i * 70) % 420), a = 1 - q / 420; p += `<circle cx="${f1(157 + Math.sin(q * .03 + i) * 30 + q * .3)}" cy="${f1(-510 - q)}" r="${f1(22 + q * .12)}" fill="#E8E4EC" opacity="${op(a * .5)}"/>`; }
  return p + '</g>';
}
function mailbox(x, y, s) {
  return `<g transform="translate(${x},${y}) scale(${s})"><rect x="-8" y="-200" width="16" height="200" fill="#6B4A2E"/><path d="M-70 -200 L-70 -250 Q0 -300 70 -250 L70 -200Z" fill="#3E5A7A"/><rect x="-70" y="-205" width="140" height="10" fill="#2A3E56"/><text x="0" y="-222" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="22" letter-spacing="3" fill="#F4EEDD">OLSEN</text><rect x="52" y="-300" width="10" height="60" fill="#C0392B"/></g>`;
}
function farmyard(t, d, o = {}) {
  const lit = litOf(d);
  let s = lay(.05, sky(d, t)) + lay(.15, mesas(d, HZ - 10));
  s += lay(.35, windmill(300, HZ + 10, .78, t, lit) + barn(1640, HZ + 30, .86, lit));
  if (o.house !== 0) s += lay(.45, house(1000, HZ + 30, .86, lit, t));
  s += lay(.5, fence(-900, 3400, HZ + 60, .7, lit));
  s += lay(1, ground(HZ + 40, d, t, { lit, grain: o.grain }));
  return { s, lit };
}
// mulher em silhueta (de frente para a esquerda). arm: 0 (baixo) .. 1 (apontando para a esquerda)
function woman(o) {
  const P = Object.assign({ x: 0, y: 0, s: 1, flip: 1, body: '#1A1210', arm: 0, rim: '#FFC27A', old: 0, work: 0 }, o);
  const B = P.body, aa = lerp(8, 78, P.arm) + Math.sin(P.work * 9) * 6 * P.work;
  let s = `<path d="M-95 0 L95 0 Q62 -300 42 -520 L-42 -520 Q-62 -300 -95 0Z" fill="${B}"/>`;
  s += `<path d="M-46 -520 Q-64 -660 -42 -780 Q0 -822 42 -780 Q64 -660 46 -520Z" fill="${B}"/>`;
  s += `<path d="M-24 -800 L-24 -850 L24 -850 L24 -800Z" fill="${B}"/><ellipse cx="-4" cy="-905" rx="46" ry="54" fill="${B}"/><path d="M-50 -905 L-70 -898 L-48 -888Z" fill="${B}"/>`;
  s += `<circle cx="34" cy="-945" r="${P.old ? 22 : 28}" fill="${B}"/>`;
  s += `<g transform="translate(-8,-760) rotate(${f1(aa)})"><path d="M-17 0 L17 0 L12 240 L-12 240Z" fill="${B}"/><circle cy="248" r="19" fill="${B}"/></g>`;
  const id = rig({ amb: '#ffffff', k: [-1, -.2], shO: 0, rims: [{ c: P.rim, k: [1, -.3], w: 9, o: 1, glow: true }] });
  return `<g transform="translate(${f1(P.x)},${f1(P.y)}) scale(${f1(P.s * P.flip * 1000) / 1000},${f1(P.s * 1000) / 1000})" filter="url(#${id})"><ellipse cx="0" cy="10" rx="130" ry="22" fill="#000" opacity=".35" filter="url(#b12)"/>${s}</g>`;
}
// ponto do pescoço cortado (no mundo) para uma galinha de lado
const NECK = (x, y, s, flip = 1) => [x + flip * (541 - 738) * s, y + (250 - 948) * s];
const rings = (cx, cy, L, n = 4, col = '#FFE2A8') => Array.from({ length: n }, (_, i) => { const p = ((L * .9 + i / n) % 1); return `<circle cx="${f1(cx)}" cy="${f1(cy)}" r="${f1(14 + p * 150)}" fill="none" stroke="${col}" stroke-width="${f1(7 * (1 - p) + 1)}" opacity="${op((1 - p) * .8)}"/>`; }).join('');

/* ---------- 1. GANCHO (0–14): Mike vivendo entre as outras; dias passando até 18 meses ---------- */
const FLOCK = [ // x, y (chão), escala, variação, tipo, flip, fase
  [330, 830, .34, 'ruiva', 'L', 1, 0], [1560, 820, .32, 'preta', 'L', -1, 1.3], [620, 745, .24, 'dourada', 'F', 1, 2.1], [1340, 725, .2, 'branca', 'L', -1, .7],
  [250, 985, .46, 'dourada', 'F', 1, 3.1], [1700, 995, .44, 'ruiva', 'L', -1, 2.4], [1100, 705, .18, 'ruiva', 'L', -1, 4.2], [760, 1010, .42, 'branca', 'F', 1, 5.0]];
function sHook(t) {
  const L = t, cyc = range(L, .3, 12.4), d = (.33 + cyc * 5.0) % 1, days = 1 + Math.round(Math.pow(cyc, 1.6) * 547);
  const pull = easeInOut(range(L, .3, 5.8));
  setCam(lerp(930, 960, pull), lerp(770, 540, pull), lerp(2.0, 1.0, pull), lerp(-.4, .4, L / 14), [960, 540, 1]);
  const F = farmyard(t, d, { grain: true }); let s = F.s;
  const rg = rigFor(d, F.lit), v = F.lit < .5 ? 'noite' : null;
  const tl = Math.floor(cyc * 40);
  let ch = '';
  const fl = FLOCK.map((f, i) => { const j = (tl + i * 3) % 7; return { x: f[0] + (j - 3) * 18 * (i % 2 ? 1 : -1), y: f[1], s: f[2], v: v || f[3], tipo: f[4], flip: f[5], ph: f[6] + t * 7, walk: (j % 3) ? .8 : 0, peck: j % 3 === 0 ? .5 + .5 * Math.sin(t * 9 + i) : 0, rig: rg }; });
  fl.filter(f => f.y < 900).forEach(f => ch += chicken(f));
  ch += chicken({ x: 960 + Math.sin(t * .5) * 80, y: 930, s: .8, flip: 1, tipo: 'L', cab: false, v: v || 'branca', ph: t * 6.5, walk: .9, peck: Math.max(0, Math.sin(t * 2.2)) * .45, rig: rg, shadow: .4 });
  fl.filter(f => f.y >= 900).forEach(f => ch += chicken(f));
  s += lay(1, ch);
  let fx = VIG() + FULL('#000', (1 - F.lit) * .25);
  fx += cyc < 1 ? counter(t, days, false) : counter(t - 12.4, 548, true);
  return s + fx;
}
/* ---------- 2. FRUITA (14–40): amanhecer na fazenda dos Olsen ---------- */
function sFarm(t) {
  const L = t - 14, k = easeInOut(L / 26), d = .27;
  setCam(lerp(640, 1300, k), lerp(560, 600, k), lerp(1.0, 1.1, k), 0, [960, 540, 1]);
  const F = farmyard(t, d); let s = F.s; const rg = rigFor(d, 1);
  let ch = '';
  const BR = [[420, 800, .42, 'branca'], [700, 900, .5, 'ruiva'], [980, 830, .36, 'preta'], [1250, 940, .52, 'dourada'], [1480, 800, .38, 'branca'], [1760, 900, .46, 'ruiva'], [2000, 820, .4, 'preta'], [830, 760, .28, 'dourada']];
  BR.forEach((b, i) => { ch += chicken({ x: b[0] + Math.sin(L * .3 + i) * 40, y: b[1], s: b[2], v: b[3], flip: i % 2 ? -1 : 1, tipo: 'L', ph: L * 5 + i, walk: i % 3 === 0 ? .5 : 0, peck: i % 3 === 0 ? 0 : Math.max(0, Math.sin(L * 2.6 + i * 1.7)) * .7, rig: rg }); });
  // Lloyd sai de casa e atravessa o quintal, pequeno ao fundo
  const lx = lerp(1030, 1500, range(L, 3, 20));
  if (L > 3) ch += farmer({ x: lx, y: 790, s: .36, flip: -1, ph: L * 4, walk: range(L, 3, 4) * (1 - range(L, 20, 22)), rim: '#FFC88A', noAxe: 1 });
  s += lay(1, ch);
  s += lay(1.15, mailbox(1180, 1000, 1.25));
  // bando de pássaros no céu
  let bd = ''; for (let i = 0; i < 7; i++) { const x = ((L * 70 + i * 120) % 2600) - 300, y = 150 + i * 28 + Math.sin(L * 2 + i) * 14, w = Math.sin(L * 9 + i) * 8; bd += `<path d="M${f1(x - 18)} ${f1(y + w)} Q${f1(x)} ${f1(y - 8)} ${f1(x + 18)} ${f1(y + w)}" stroke="#3a2a30" stroke-width="3" fill="none"/>`; }
  s += lay(.1, bd);
  return s + FULL('#3A2008', .16) + VIG();
}
/* ---------- 3. COZINHA (40–62): 10 de setembro de 1945, jantar com a sogra ---------- */
function sKit(t) {
  const L = t - 40, zk = easeInOut(range(L, 3, 8));
  setCam(lerp(500, 1100, easeInOut(range(L, 3, 22))), lerp(340, 540, zk), lerp(2.2, 1.0, zk) + .05 * range(L, 8, 22), 0, [960, 540, 1]);
  const rg = rig({ amb: '#FFF1D8', k: [-1, -.2], sh: '#3a1a08', shO: .35, shD: 24, rims: [{ c: '#FFD08A', k: [1, -.3], w: 9, o: .9 }] });
  let s = lay(.9, `<rect x="-600" y="-300" width="3400" height="1100" fill="#D9BC8A"/><rect x="-600" y="-300" width="3400" height="1100" fill="url(#gWarm)" opacity=".25"/>` + Array.from({ length: 40 }, (_, i) => `<rect x="${-600 + i * 90}" y="-300" width="3" height="1100" fill="#B89868" opacity=".5"/>`).join('') + `<rect x="-600" y="760" width="3400" height="500" fill="#4A3322"/><rect x="-600" y="740" width="3400" height="30" fill="#6B4A2E"/>` + Array.from({ length: 30 }, (_, i) => `<line x1="${-600 + i * 130}" y1="770" x2="${-700 + i * 160}" y2="1300" stroke="#2E2014" stroke-width="3" opacity=".6"/>`).join(''));
  // janela com cortina e quintal lá fora; um carro passa (a sogra chegando)
  const cx = lerp(1000, 1700, range(L, 7, 13));
  let win = `<rect x="1230" y="170" width="420" height="380" fill="#9CD0F2"/><rect x="1230" y="420" width="420" height="130" fill="#B7A06A"/><path d="M1230 420 Q1340 380 1450 420 Q1550 390 1650 420 V440 H1230Z" fill="#8E6A7A" opacity=".6"/>`;
  const car = `<g transform="translate(${f1(cx)},0)"><rect x="-90" y="470" width="150" height="38" rx="10" fill="#2A3548"/><path d="M-60 470 Q-40 430 0 430 L30 430 Q50 450 55 470Z" fill="#2A3548"/><circle cx="-55" cy="510" r="14" fill="#111"/><circle cx="35" cy="510" r="14" fill="#111"/></g>`;
  win += `<g clip-path="url(#winClip)">${car}</g><rect x="1230" y="170" width="420" height="380" fill="none" stroke="#FFFFFF" stroke-width="14"/><path d="M1440 170 V550 M1230 360 H1650" stroke="#FFFFFF" stroke-width="10"/><path d="M1190 150 L1300 150 L1280 600 L1190 600Z M1690 150 L1580 150 L1600 600 L1690 600Z" fill="#B3282D"/>`;
  def(`<clipPath id="winClip"><rect x="1230" y="170" width="420" height="380"/></clipPath>`);
  // calendário
  const cal = `<g transform="translate(420,150)"><rect x="-130" y="-20" width="260" height="330" rx="8" fill="#F6F0E0" stroke="#7A6A50" stroke-width="5"/><rect x="-130" y="-20" width="260" height="70" rx="8" fill="#B3282D"/><text x="0" y="28" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="36" letter-spacing="5" fill="#FFF">SETEMBRO</text><text x="0" y="205" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="150" fill="#2A2018">10</text><text x="0" y="280" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="700" font-size="46" letter-spacing="6" fill="#6A5A40">1945</text><ellipse cx="0" cy="170" rx="${f1(110 * easeOut(range(L, 1, 2.6)))}" ry="${f1(78 * easeOut(range(L, 1, 2.6)))}" fill="none" stroke="#C0392B" stroke-width="8" opacity="${op(range(L, 1, 1.4))}"/></g>`;
  s += lay(.95, win + cal);
  // fogão, mesa com toalha xadrez, panela fumegando, três pratos
  let tb = `<rect x="130" y="470" width="260" height="320" fill="#1E1A1A"/><rect x="130" y="450" width="260" height="30" fill="#33292A"/><rect x="170" y="500" width="80" height="120" fill="#0d0b0b"/>`;
  tb += `<path d="M560 560 H1160 L1200 790 H520Z" fill="#B3282D"/>` + Array.from({ length: 7 }, (_, i) => `<line x1="${600 + i * 90}" y1="560" x2="${570 + i * 100}" y2="790" stroke="#fff" stroke-width="12" opacity=".7"/>`).join('') + `<rect x="540" y="540" width="640" height="28" rx="6" fill="#F2E8D4"/><rect x="610" y="790" width="22" height="200" fill="#3E2A1A"/><rect x="1090" y="790" width="22" height="200" fill="#3E2A1A"/>`;
  for (const px of [650, 850, 1050]) tb += `<ellipse cx="${px}" cy="545" rx="68" ry="16" fill="#FAF6EC" stroke="#CFC6B2" stroke-width="3"/>`;
  tb += `<rect x="780" y="440" width="140" height="100" rx="10" fill="#6A6A72"/><rect x="765" y="436" width="170" height="16" rx="6" fill="#8A8A92"/>`;
  for (let i = 0; i < 5; i++) { const q = (L * .5 + i / 5) % 1; tb += `<circle cx="${f1(850 + Math.sin(q * 8 + i) * 18)}" cy="${f1(430 - q * 260)}" r="${f1(16 + q * 26)}" fill="#FFF" opacity="${op((1 - q) * .45)}"/>`; }
  s += lay(1, tb);
  // personagens: Clara amassa a massa, aponta pro quintal; Lloyd pega o machado e sai pela porta
  const point = easeInOut(range(L, 11, 12.2)) * (1 - easeInOut(range(L, 16, 17)));
  let ps = woman({ x: 950, y: 990, s: .88, flip: 1, arm: point, work: L < 11 ? 1 : 0, rim: '#FFD08A' });
  const walkK = range(L, 13.5, 20);
  const lx = lerp(1560, 1930, walkK), lflip = L < 13 ? 1 : -1;
  ps += farmer({ x: lx, y: 990, s: .9, flip: lflip, ph: L * 4.4, walk: walkK > 0 && walkK < 1 ? 1 : 0, rim: '#FFC88A', axeUp: 0 });
  s += lay(1, ps);
  // porta de saída: luz branca invade quando ele sai
  const door = range(L, 18, 21);
  s += lay(1, `<rect x="1840" y="260" width="200" height="740" fill="#FFF3D0" opacity="${op(.25 + .75 * door)}"/><rect x="1840" y="260" width="200" height="740" fill="none" stroke="#6B4A2E" stroke-width="16"/>`);
  return s + FULL('#3A2008', .12) + VIG() + FULL('#fff', door * .9 * range(L, 20, 21.6)) + FULL('#000', 1 - range(L, 0, .5));
}
/* ---------- 4. A ESCOLHA (62–85): Lloyd atravessa o quintal; as galinhas fogem, Mike fica ---------- */
function sPick(t) {
  const L = t - 62, d = .32, rg = rigFor(d, 1), zk = easeInOut(range(L, 14, 22));
  setCam(lerp(900, 1180, easeInOut(range(L, 0, 22))), lerp(580, 760, zk), lerp(1.0, 2.3, zk), 0, [960, 540, 1]);
  const F = farmyard(t, d); let s = F.s;
  const lx = lerp(-300, 880, easeOut(range(L, 0, 14))), near = x => x > lx - 120 ? 1 : 0;
  let ch = '';
  const BR = [[620, 840, .44, 'branca', 1], [1500, 850, .4, 'preta', -1], [420, 940, .5, 'ruiva', 1], [800, 780, .3, 'dourada', 1], [1700, 780, .3, 'branca', -1], [1000, 760, .26, 'ruiva', -1]];
  BR.forEach((b, i) => { const fl = lx > b[0] - 420 && b[4] === 1 ? 1 : 0, runX = fl ? Math.max(0, (lx - (b[0] - 420))) * 1.2 : 0; ch += chicken({ x: b[0] - runX * 0 + runX, y: b[1], s: b[2], v: b[3], flip: fl ? -1 : b[4], tipo: 'L', ph: L * 12 + i, walk: fl ? 1 : 0, peck: fl ? 0 : Math.max(0, Math.sin(L * 2.4 + i)) * .6, rig: rg }); });
  const mk = { x: 1180, y: 930, s: .7, flip: 1, tipo: 'L', cab: true, ph: 0, walk: 0, peck: L < 15 ? Math.max(0, Math.sin(L * 2.3)) * .6 : lerp(.1, -.12, range(L, 15, 17)), tilt: L < 15 ? 0 : -6 * range(L, 15, 17), rig: rg };
  // halo dourado discreto em volta de Mike quando Lloyd chega perto
  const hal = range(L, 10, 16);
  s += lay(1, `<ellipse cx="1120" cy="720" rx="${f1(380 * hal)}" ry="${f1(300 * hal)}" fill="url(#gWarm)" opacity="${op(.45 * hal)}"/>`);
  ch += chicken(mk);
  s += lay(1, ch);
  // sombra de Lloyd se estendendo até Mike
  const reach = range(L, 12, 17);
  s += lay(1, `<path d="M${f1(lx)} 940 L${f1(lerp(lx, 1450, reach))} 1000 L${f1(lerp(lx, 1450, reach))} 880Z" fill="#000" opacity="${op(.35 * reach)}" filter="url(#b12)"/>`);
  s += lay(1.1, farmer({ x: lx, y: 1040, s: .8, flip: -1, ph: L * 4.4, walk: range(L, 0, .5) * (1 - range(L, 13.5, 14.5)), rim: '#FFC88A', axeUp: 0 }));
  return s + FULL('#3A2008', .12) + VIG() + FULL('#000', 1 - range(L, 0, .6));
}
/* ---------- 5. O TOCO (85–110): sombra do machado, golpe, penas ---------- */
function stump(x, y, s) {
  return `<g transform="translate(${x},${y}) scale(${s})"><path d="M-230 0 Q-240 220 -210 330 L210 330 Q240 220 230 0Z" fill="#5E4026"/><path d="M-230 0 Q-240 220 -210 330 L-120 330 Q-150 200 -140 0Z" fill="#000" opacity=".25"/>
  ${[-170, -90, 0, 80, 160].map(xx => `<path d="M${xx} 20 Q${xx + 10} 160 ${xx - 6} 320" stroke="#3E2A18" stroke-width="5" fill="none" opacity=".6"/>`).join('')}
  <ellipse cx="0" cy="0" rx="230" ry="62" fill="#C99A62"/>${[200, 160, 120, 80, 40].map(r => `<ellipse cx="0" cy="0" rx="${r}" ry="${f1(r * .27)}" fill="none" stroke="#A47848" stroke-width="3" opacity=".8"/>`).join('')}
  <path d="M-60 -8 L90 14" stroke="#5E4026" stroke-width="6" opacity=".7"/><path d="M-120 18 L-20 30" stroke="#5E4026" stroke-width="4" opacity=".6"/></g>`;
}
function sBlock(t) {
  const L = t - 85, d = .3, hit = 18.2, rg = rigFor(d, 1);
  const SX = 960, SY = 830, CS = .75, N = NECK(SX + 20, SY, CS);
  setCam(lerp(960, 930, easeInOut(L / 25)), lerp(560, 520, easeInOut(L / 25)), lerp(1.0, 1.22, easeInOut(range(L, 0, hit))), 0, [960, 540, 1]);
  let s = lay(.1, `<g filter="url(#bBg)">${sky(d, t)}${mesas(d, HZ - 30)}${barn(1450, HZ + 20, .55, 1, 0)}${fence(-600, 3000, HZ + 40, .6)}</g>`);
  s += lay(.6, `<g filter="url(#b4)">${ground(HZ + 20, d, t)}</g>`);
  s += lay(1, stump(SX, SY, 1.4));
  const drop = easeIn(range(L, 2.2, 3.1));
  if (L > 2.2 && L < hit + .05) s += lay(1, chicken({ x: SX + 20, y: lerp(-300, SY, drop), s: CS, tipo: 'L', cab: true, tilt: L > 3.1 ? 0 : -8, peck: L > 3.1 ? .08 + .06 * Math.sin(L * 4) : 0, rig: rg, shadow: 0 }));
  if (L >= hit + .05) s += lay(1, chicken({ x: SX + 20, y: SY, s: CS, tipo: 'L', cab: false, rig: rg, shadow: 0, tilt: 3 * Math.sin((L - hit) * 3) * (1 - range(L, hit, hit + 3)) }));
  // sombra do machado subindo lentamente e descendo
  const up = easeInOut(range(L, 5, hit - .9)), sw = easeIn(range(L, hit - .4, hit)), k = 1.21;
  const px = N[0] + lerp(322, 442, up) * k - sw * 160 * k, py = N[1] + (lerp(-87, -347, up) + sw * 380) * k + 60 * up;
  const ang = lerp(10, -70, up) + sw * 95;
  s += lay(1, `<g filter="url(#b30)" opacity="${op(.25 + .45 * up)}" transform="translate(${f1(px)},${f1(py)}) rotate(${f1(ang)}) scale(2.4)"><rect x="-14" y="-40" width="28" height="520" rx="12" fill="#0a0604"/><path d="M-14 -30 L-180 -90 Q-215 0 -180 90 L-14 30Z" fill="#0a0604"/></g>`);
  // braço e machado em silhueta entrando pela direita (primeiro plano)
  const ent = easeOut(range(L, 6, 12));
  s += `<g transform="translate(${f1(lerp(2200, 1640, ent) - sw * 250)},${f1(lerp(60, 20, ent) + up * 40 + sw * 250)}) rotate(${f1(-30 - 30 * up + sw * 120)})"><rect x="-26" y="-40" width="52" height="760" rx="24" fill="#0E0906"/><path d="M-26 -20 L-300 -110 Q-350 40 -300 190 L-26 100Z" fill="#1B1A1E"/><path d="M-300 -110 Q-350 40 -300 190" stroke="#E8EEF4" stroke-width="10" fill="none" opacity=".85"/></g>`;
  let fx = VIG();
  if (L > hit) {
    s += lay(1, feathers(85 + hit, t, 34, N[0], N[1] + 30));
    fx += FULL('#fff', 1 - range(L, hit + .05, hit + .22)) + FULL('#000', range(L, hit + .05, hit + .12) * (1 - range(L, hit + 1.4, hit + 2.4)));
  }
  return s + FULL('#3A2008', .15) + fx + FULL('#000', 1 - range(L, 0, .6));
}
/* ---------- 6. ELE SE LEVANTA (110–140): sem cabeça, anda, tenta se limpar, empoleira, tenta cantar ---------- */
function sUp(t) {
  const L = t - 110, d = .31, rg = rigFor(d, 1);
  const zk = easeInOut(range(L, 17, 25));
  setCam(lerp(960, 1260, easeInOut(range(L, 0, 30))), lerp(580, 700, zk), lerp(1.0, 1.55, zk), 0, [960, 540, 1]);
  const F = farmyard(t, d, { house: 0 }); let s = F.s;
  const rise = easeOut(range(L, 1.2, 2.6)), wob = Math.sin(L * 14) * (1 - range(L, 2.6, 4.2)) * 8;
  let ch = '';
  const look = range(L, 2.4, 3);
  ch += chicken({ x: 360, y: 880, s: .44, tipo: 'L', flip: -1, v: 'ruiva', peck: lerp(.6, -.1, look), tilt: -look * 6, rig: rg });
  ch += chicken({ x: 1560, y: 860, s: .4, tipo: 'L', flip: 1, v: 'preta', peck: lerp(.5, -.1, look), tilt: -look * 6, rig: rg });
  ch += chicken({ x: 1500, y: 770, s: .26, tipo: 'F', v: 'dourada', rig: rg });
  // trajetória de Mike: levanta, anda, ciscando; empoleira no varão; tenta cantar
  const walk = range(L, 3.6, 4.4) * (1 - range(L, 9.5, 10.2)) + range(L, 12, 12.6) * (1 - range(L, 14.2, 14.6));
  let mx = lerp(900, 1010, range(L, 3.8, 9.5)); const preen = range(L, 10, 11) * (1 - range(L, 15, 15.6));
  const jump = range(L, 14.4, 15.4); mx = lerp(mx, 1330, easeInOut(jump));
  const railY = 900 - 118, my = lerp(930, railY, easeOut(jump)) - Math.sin(jump * Math.PI) * 120;
  const onRail = L > 15.4;
  const wob2 = onRail ? Math.sin(L * 5) * 5 * (1 - range(L, 15.4, 19)) : 0;
  const crow = range(L, 21, 22.5) * (1 - range(L, 27, 28));
  const mike = chicken({ x: mx, y: my, s: .64, tipo: 'L', cab: false, sit: 1 - rise, tilt: lerp(70, 0, rise) + wob + wob2 - preen * 14 + crow * -8, ph: L * 6, walk, peck: preen * (.55 + .35 * Math.sin(L * 5)) + walk * Math.max(0, Math.sin(L * 2.6)) * .35 - crow * .12, rig: rg });
  // varão onde ele pousa
  s += lay(1, `<rect x="1180" y="${railY}" width="420" height="22" rx="8" fill="#8A6A48"/><rect x="1210" y="${railY}" width="22" height="130" fill="#6B4A2E"/><rect x="1550" y="${railY}" width="22" height="130" fill="#6B4A2E"/>`);
  ch += mike;
  s += lay(1, ch);
  if (onRail && crow > 0) { const N2 = NECK(mx, my, .64); s += lay(1, `<g opacity="${op(crow)}">${rings(N2[0], N2[1] - 20, L, 4)}</g>`); }
  // Lloyd entra, para, o machado cai
  const lx = lerp(2150, 1480, easeOut(range(L, 5, 9))), walkL = range(L, 5, 5.6) * (1 - range(L, 9, 9.6));
  s += lay(1.1, farmer({ x: lx, y: 1020, s: .95, flip: 1, ph: L * 4, walk: walkL, rim: '#FFC88A', noAxe: L > 9.6 ? 1 : 0, axeUp: 0 }));
  const fall = easeIn(range(L, 9.6, 10.1));
  if (L > 9.6) s += lay(1.1, `<g transform="translate(${f1(lx - 140 - fall * 40)},${f1(560 + fall * 440)}) rotate(${f1(-30 + fall * 100)})"><rect x="-14" y="-300" width="28" height="520" rx="12" fill="#5A3E28"/><path d="M-14 -290 L-150 -340 Q-185 -260 -150 -180 L-14 -230Z" fill="#8E98A2"/><path d="M-150 -340 Q-185 -260 -150 -180" stroke="#E8EEF4" stroke-width="7" fill="none"/></g>` + `<g opacity="${op(range(L, 10.1, 10.2) * (1 - range(L, 10.2, 11.2)))}">${Array.from({ length: 10 }, (_, i) => `<circle cx="${f1(lx - 170 + Math.cos(i) * 90 * range(L, 10.1, 11.1))}" cy="${f1(1000 - Math.abs(Math.sin(i * 1.7)) * 70 * range(L, 10.1, 11.1))}" r="${f1(14 + i % 3 * 6)}" fill="#C8A878" opacity=".6"/>`).join('')}</g>`);
  return s + FULL('#3A2008', .12) + VIG() + FULL('#000', 1 - range(L, 0, .9));
}
/* ---------- 7. A NOITE NO CELEIRO (140–162): dorme com o pescoço sob a asa; a porta abre ao amanhecer ---------- */
function sNight(t) {
  const L = t - 140, open = easeInOut(range(L, 9, 12)), up = easeOut(range(L, 14, 15.4));
  setCam(lerp(900, 1000, L / 22), lerp(560, 600, L / 22), lerp(1.15, 1.0, easeInOut(L / 18)), 0, [960, 540, 1]);
  let s = BIG(mix('#0E0D16', '#3A2A1A', open));
  let wall = '';
  for (let x = -400; x < 2600; x += 70) wall += `<rect x="${x}" y="-200" width="64" height="1000" fill="${mix('#1B1820', '#5A4028', open)}"/><rect x="${x + 64}" y="-200" width="6" height="1000" fill="#C8D8FF" opacity="${op(.25 * (1 - open))}"/>`;
  s += lay(.6, wall + `<rect x="-400" y="780" width="3600" height="900" fill="${mix('#14121A', '#6E5232', open)}"/>`);
  s += lay(.6, `<g opacity="${op(1 - open)}">${[0, 1, 2, 3, 4, 5].map(i => `<path d="M${420 + i * 220} -100 L${480 + i * 220} -100 L${640 + i * 240} 900 L${520 + i * 240} 900Z" fill="url(#beamM)" opacity=".55"/>`).join('')}</g>`);
  let hay = ''; for (let i = 0; i < 120; i++) { const x = (i * 97) % 2400 - 200, y = 820 + (i * 53) % 260; hay += `<path d="M${x} ${y} l${30 + i % 40} ${-6 - i % 12}" stroke="${mix('#4A4030', '#D9B060', open)}" stroke-width="4" stroke-linecap="round"/>`; }
  s += lay(.9, hay);
  const crate = `<g transform="translate(980,885)"><path d="M-330 -50 L330 -50 L330 170 L-330 170Z" fill="${mix('#2A2018', '#8A6038', open)}"/>${[-30, 40, 110].map(y => `<rect x="-330" y="${y}" width="660" height="8" fill="#000" opacity=".25"/>`).join('')}<rect x="-330" y="-50" width="660" height="20" fill="${mix('#3A2C20', '#B07A44', open)}"/></g>`;
  const breathe = Math.sin(L * 2.4) * 4;
  const rg = open > .3 ? rig({ amb: '#FFE9CC', k: [-1, -.2], shO: .35, shD: 24, rims: [{ c: '#FFD08A', k: [1, -.3], w: 8, o: .9 }] }) : rig({ amb: '#5A6488', k: [1, -.2], sh: '#0a0a20', shO: .3, shD: 20, rims: [{ c: '#AFC6FF', k: [-1, -.5], w: 6, o: .8 }] });
  const stand = up;
  const stepX = 980 - range(L, 15.2, 20) * 160;
  const ck = chicken({ x: stepX, y: 850 + breathe * (1 - stand) - stand * 20, s: .68, tipo: 'L', cab: false, sit: 1 - stand, tilt: lerp(-14, 0, stand), walk: range(L, 15.4, 16) * (1 - range(L, 19.6, 20)), ph: L * 6, rig: rg, shadow: 0 });
  s += lay(1, stand < .5 ? ck + crate : crate + ck);
  // porta abre à esquerda: luz quente + Lloyd em silhueta na entrada
  if (open > 0) {
    s += `<path d="M0 90 L${f1(1900 * open)} 380 L${f1(1900 * open)} 1100 L0 880Z" fill="url(#beamW)" opacity="${op(open * .95)}"/>` + dust(t, '#FFE6B0', open);
    s += lay(1, farmer({ x: lerp(-150, 330, easeOut(range(L, 10.4, 14))), y: 940, s: .95, flip: -1, ph: L * 4, walk: range(L, 10.4, 11) * (1 - range(L, 14, 14.8)), rim: '#FFE2A8', noAxe: 1, hat: 1 }));
  }
  return s + VIG() + FULL('#000', 1 - range(L, 0, .7));
}
/* ---------- 8. O CONTA-GOTAS (162–180): primeira refeição, depois ele sai andando ---------- */
function sDrop(t) {
  const L = t - 162, zo = easeInOut(range(L, 8, 15));
  setCam(960, 540, 1, 0, [960, 540, 1]);
  let s = BIG('#1A120C');
  s += lay(.3, `<ellipse cx="300" cy="300" rx="900" ry="700" fill="url(#gWarm)"/><g filter="url(#b12)"><rect x="-300" y="800" width="3000" height="900" fill="#3A2614"/><rect x="1500" y="520" width="140" height="300" rx="20" fill="#2A1C10"/><ellipse cx="1570" cy="520" rx="90" ry="24" fill="#D8C8A8" opacity=".5"/></g>`);
  const rg = rig({ amb: '#FFE4C0', k: [1, -.1], sh: '#1a0c08', shO: .55, shD: 34, rims: [{ c: '#FFC27A', k: [-1, -.6], w: 10, o: 1, glow: true }] });
  const cs = lerp(1.55, .8, zo);
  const nx = lerp(960, 900, zo), ny = lerp(560, 400, zo);
  const cxp = nx - (541 - 738) * cs, cyp = ny - (250 - 948) * cs;
  s += lay(1, chicken({ x: cxp, y: cyp, s: cs, tipo: 'L', cab: false, rig: rg, shadow: 0, walk: range(L, 14.5, 15) * .4, ph: L * 6 }));
  const dy = lerp(-500, 0, easeOut(range(L, .2, 1.2))) - range(L, 9, 12) * 400, sx = nx, tipY = ny - 108 * (cs / 1.55) - 20 + dy;
  s += lay(1, `<g transform="translate(${f1(sx)},${f1(tipY)}) scale(${f1(cs / 1.55 * 100) / 100})"><path d="M-22 -520 L22 -520 L18 -40 L4 0 L-4 0 L-18 -40Z" fill="#DDEFF5" opacity=".45" stroke="#F4FBFF" stroke-width="3"/><path d="M-12 -300 L12 -300 L10 -44 L3 -8 L-3 -8 L-10 -44Z" fill="#F6F1E2" opacity=".85"/><path d="M-30 -660 Q-40 -760 0 -770 Q40 -760 30 -660 L26 -520 L-26 -520Z" fill="#7A1E1A"/><path d="M-14 -740 Q-4 -760 12 -744" stroke="#C0392B" stroke-width="6" fill="none"/><rect x="-14" y="-500" width="5" height="440" fill="#fff" opacity=".6"/></g>`);
  let dr = '';
  for (let i = 0; i < 6; i++) { const t0 = 1.6 + i * .6, p = range(L, t0, t0 + .32); const k2 = cs / 1.55; if (p > 0 && p < 1) dr += `<ellipse cx="${f1(sx)}" cy="${f1(tipY + 10 + p * p * 100 * k2)}" rx="9" ry="12" fill="#FAF4E4"/>`; const q = range(L, t0 + .32, t0 + .6); if (q > 0 && q < 1) dr += `<ellipse cx="${f1(sx)}" cy="${f1(ny - 2)}" rx="${f1(10 + q * 22)}" ry="${f1(3 + q * 5)}" fill="none" stroke="#FAF4E4" stroke-width="3" opacity="${op(1 - q)}"/>`; }
  s += lay(1, dr);
  // Lloyd observa à direita quando a câmera abre
  s += lay(1, farmer({ x: lerp(2200, 1620, easeOut(range(L, 9, 13))), y: 1040, s: .95, flip: 1, rim: '#FFC27A', noAxe: 1, walk: 0 }));
  // contador: dia 1
  s += `<g opacity="${op(range(L, 14, 15))}">${counter(L - 14, 1, false, 1640, 140, .6)}</g>`;
  return s + VIG() + GRAIN_FX(t) + FULL('#000', 1 - range(L, 0, .5));
}
const FN = {};
FN.hook = sHook; FN.farm = sFarm; FN.kit = sKit; FN.pick = sPick; FN.block = sBlock; FN.up = sUp; FN.night = sNight; FN.drop = sDrop;
