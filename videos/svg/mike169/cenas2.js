/* ======================= PARTE 2 ======================= */
const nightOf = d => (1 - litOf(d)) / .75;
function armTo(x1, y1, x2, y2, w = 64) {
  return `<line x1="${f1(x1)}" y1="${f1(y1)}" x2="${f1(x2)}" y2="${f1(y2)}" stroke="#4A3626" stroke-width="${w + 8}" stroke-linecap="round"/><line x1="${f1(x1)}" y1="${f1(y1)}" x2="${f1(x2)}" y2="${f1(y2)}" stroke="#140E0A" stroke-width="${w}" stroke-linecap="round"/><circle cx="${f1(x2)}" cy="${f1(y2)}" r="${f1(w * .56)}" fill="#140E0A" stroke="#4A3626" stroke-width="4"/>`;
}
function dropperProp(tx, ty, k) {
  return `<g transform="translate(${f1(tx)},${f1(ty)}) scale(${f1(k * 100) / 100})"><path d="M-22 -520 L22 -520 L18 -40 L4 0 L-4 0 L-18 -40Z" fill="#DDEFF5" opacity=".5" stroke="#F4FBFF" stroke-width="3"/><path d="M-12 -300 L12 -300 L10 -44 L3 -8 L-3 -8 L-10 -44Z" fill="#F6F1E2" opacity=".9"/><path d="M-30 -660 Q-40 -760 0 -770 Q40 -760 30 -660 L26 -520 L-26 -520Z" fill="#7A1E1A"/><path d="M-14 -740 Q-4 -760 12 -744" stroke="#C0392B" stroke-width="6" fill="none"/><rect x="-14" y="-500" width="5" height="440" fill="#fff" opacity=".6"/></g>`;
}
function shedBG(d, t) {
  const n = nightOf(d), flick = .85 + .15 * Math.sin(t * 9) * Math.sin(t * 3.1);
  let s = BIG(mix('#3A281A', '#0E0D16', n));
  let w = ''; for (let x = -400; x < 2800; x += 74) w += `<rect x="${x}" y="-200" width="68" height="1100" fill="${mix('#7A5634', '#1B1820', n)}"/><rect x="${x + 68}" y="-200" width="6" height="1100" fill="#000" opacity=".3"/>`;
  w += `<rect x="-400" y="800" width="3600" height="900" fill="${mix('#6E5232', '#14121A', n)}"/><rect x="-400" y="790" width="3600" height="16" fill="${mix('#4A3420', '#0c0b12', n)}"/>`;
  const sk = mix('#9CD0F2', '#0B1230', n);
  w += `<rect x="120" y="180" width="300" height="330" fill="${sk}"/><circle cx="${f1(270 + (1 - n) * 40)}" cy="${f1(300 + n * 20)}" r="${n > .5 ? 28 : 40}" fill="${n > .5 ? '#EEF2FF' : '#FFF4D6'}" opacity=".9"/><rect x="120" y="180" width="300" height="330" fill="none" stroke="#2A1C10" stroke-width="18"/><path d="M270 180 V510 M120 345 H420" stroke="#2A1C10" stroke-width="10"/>`;
  w += `<path d="M1700 -100 V150" stroke="#222" stroke-width="5"/><path d="M1650 150 L1750 150 L1780 215 L1620 215Z" fill="#2A2A2E"/><ellipse cx="1700" cy="230" rx="${f1(420 * flick)}" ry="${f1(360 * flick)}" fill="url(#gWarm)" opacity="${op(.4 + .45 * n)}"/><circle cx="1700" cy="222" r="14" fill="#FFF0C0"/>`;
  return s + lay(.6, w);
}
function bench(x, y, w) { return `<rect x="${x}" y="${y}" width="${w}" height="30" rx="6" fill="#8A6038"/><rect x="${x + 30}" y="${y + 30}" width="26" height="300" fill="#5E4026"/><rect x="${x + w - 56}" y="${y + 30}" width="26" height="300" fill="#5E4026"/><rect x="${x}" y="${y}" width="${w}" height="8" fill="#B07A44"/>`; }
const kernels = (cx, cy, L, n, k = 1) => Array.from({ length: n }, (_, i) => { const t0 = i * .35, p = range(L, t0, t0 + .4); if (p <= 0 || p >= 1) return ''; return `<ellipse cx="${f1(cx + (i % 3 - 1) * 8)}" cy="${f1(cy - 160 * k + p * p * 160 * k)}" rx="7" ry="10" fill="#F2C94C" stroke="#B8902A" stroke-width="2" transform="rotate(${i * 40} ${f1(cx)} ${f1(cy - 160 * k + p * p * 160 * k)})"/>`; }).join('');

/* ---------- 9. A ROTINA (180–212): gotas, milho, minhoca, dias e noites, a balança ---------- */
function sCare(t) {
  const L = t - 180, ph = L < 8 ? 0 : L < 16 ? 1 : L < 24 ? 2 : 3;
  const dd = L < 16 ? .5 : L < 24 ? (.33 + (L - 16) * .26) % 1 : .5, night = nightOf(dd);
  const growth = lerp(.52, .8, easeInOut(L / 32));
  const days = 2 + Math.round(Math.pow(L / 32, 1.8) * 150);
  const zA = lerp(1.7, 1.45, range(L, 0, 8)), zB = 1.5, zC = lerp(1.2, 1.0, range(L, 16, 20)), zD = 1.0;
  const zz = L < 8 ? zA : L < 16 ? zB : L < 24 ? zC : zD;
  setCam(lerp(980, 1100, range(L, 22, 27)), lerp(560, 540, range(L, 14, 20)), zz, 0, [960, 540, 1]);
  let s = shedBG(dd, t);
  const rg = rig({ amb: mix('#FFE9CC', '#5A6488', night), k: [1, -.15], sh: '#1a0c08', shO: .45, shD: 28, rims: [{ c: night > .5 ? '#AFC6FF' : '#FFC27A', k: [-1, -.5], w: 9, o: .95, glow: true }] });
  const onScale = L >= 24;
  const mxp = onScale ? 1120 : 980, myp = onScale ? 745 : 830;
  const sleeping = night > .6 && ph === 2;
  s += lay(1, bench(onScale ? 700 : 560, onScale ? 790 : 830, 900));
  const N = NECK(mxp, myp, growth);
  let fgs = '';
  if (ph === 0) {
    const dy = lerp(-500, 0, easeOut(range(L, .2, 1.2)));
    const tipY = N[1] - 60 + dy;
    fgs += armTo(2150, -300, N[0] + 4, tipY - 770 * .7 * .55, 70) + dropperProp(N[0], tipY, .7);
    for (let i = 0; i < 8; i++) { const t0 = 1.4 + i * .75, p = range(L, t0, t0 + .36); if (p > 0 && p < 1) fgs += `<ellipse cx="${f1(N[0])}" cy="${f1(tipY + 8 + p * p * 60)}" rx="9" ry="12" fill="#FAF4E4"/>`; const q = range(L, t0 + .36, t0 + .7); if (q > 0 && q < 1) fgs += `<ellipse cx="${f1(N[0])}" cy="${f1(N[1])}" rx="${f1(10 + q * 24)}" ry="${f1(3 + q * 5)}" fill="none" stroke="#FAF4E4" stroke-width="3" opacity="${op(1 - q)}"/>`; }
  } else if (ph === 1) {
    const l1 = L - 8;
    if (l1 < 4) { fgs += armTo(1900 - range(l1, 0, .8) * 140, -200, N[0] + 60, N[1] - 120, 66) + kernels(N[0], N[1], l1 - .8, 9, .75); }
    else { const lo = easeInOut(range(l1, 4.2, 6.5)), hy = N[1] - 330 + lo * 190, wl = Math.min(150, Math.max(0, N[1] - 6 - (hy + 20))); fgs += armTo(1900, -200, N[0] + 14, hy - 40, 66); let wp = `M${f1(N[0] + 14)} ${f1(hy + 20)}`; const n = 8; for (let i = 1; i <= n; i++) wp += ` L${f1(N[0] + 14 + Math.sin(l1 * 9 + i * 1.3) * 12 * (i / n))} ${f1(hy + 20 + wl * i / n)}`; fgs += `<path d="${wp}" stroke="#D88A8A" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="${wp}" stroke="#F0B4B0" stroke-width="4" fill="none" stroke-linecap="round" opacity=".6"/>`; }
  }
  const dial = onScale ? (() => { const lb = lerp(2.8, 7.9, easeInOut(range(L, 25, 30.5))), a = -130 + lb / 10 * 260; let g = `<g transform="translate(560,470)"><circle r="190" fill="#EEE7D4" stroke="#3A2A1C" stroke-width="14"/><circle r="168" fill="none" stroke="#B0A488" stroke-width="3"/>`; for (let i = 0; i <= 50; i++) { const aa = (-130 + i * 5.2) * Math.PI / 180, big = i % 5 === 0, r1 = big ? 128 : 144; g += `<line x1="${f1(Math.sin(aa) * r1)}" y1="${f1(-Math.cos(aa) * r1)}" x2="${f1(Math.sin(aa) * 160)}" y2="${f1(-Math.cos(aa) * 160)}" stroke="#2A1C10" stroke-width="${big ? 5 : 2}"/>`; if (big && i % 10 === 0) g += `<text x="${f1(Math.sin(aa) * 104)}" y="${f1(-Math.cos(aa) * 104 + 11)}" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="30" fill="#2A1C10">${i / 5}</text>`; } g += `<text x="0" y="80" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="30" letter-spacing="4" fill="#7A1E1A">LB</text><g transform="rotate(${f1(a)})"><path d="M-7 14 L0 -150 L7 14Z" fill="#B3282D"/></g><circle r="14" fill="#2A1C10"/></g>`; return g; })() : '';
  const platform = onScale ? `<rect x="900" y="760" width="440" height="22" rx="8" fill="#7A8088"/><rect x="1080" y="782" width="80" height="48" fill="#5A6068"/>` : '';
  const mk = chicken({ x: mxp, y: myp, s: growth, tipo: 'L', cab: false, sit: sleeping ? .9 : 0, tilt: sleeping ? -10 : 0, ph: L * 5, walk: ph === 2 && !sleeping ? .5 : 0, peck: ph === 1 ? Math.max(0, Math.sin(L * 3)) * .15 : 0, rig: rg });
  s += lay(1, dial + platform + mk + fgs);
  // Lloyd cruza o fundo durante a passagem dos dias
  if (ph === 2) s += lay(.9, farmer({ x: lerp(-200, 2200, ((L - 16) * .25) % 1), y: 960, s: .7, flip: -1, ph: L * 4, walk: 1, rim: '#FFC27A', noAxe: 1 }));
  s += FULL('#0A1030', night * .4);
  s += `<g opacity="${op(range(L, 3, 4))}">${counter(0, days, false, 1650, 140, .6)}</g>`;
  return s + VIG() + GRAIN_FX(t);
}
/* ---------- 10. A LIMPEZA (212–232): seringa tira o muco do pescoço, várias vezes ao dia ---------- */
function syringeProp(tx, ty, pull, fill) {
  return `<g transform="translate(${f1(tx)},${f1(ty)})"><path d="M0 0 L70 -7 L70 7Z" fill="#C8D0D8"/><rect x="70" y="-14" width="30" height="28" fill="#8A9098"/><rect x="100" y="-36" width="330" height="72" rx="8" fill="#DDEFF5" opacity=".55" stroke="#F4FBFF" stroke-width="4"/><rect x="104" y="-30" width="${f1(320 * fill)}" height="60" rx="6" fill="#EBDDA0" opacity=".9"/><rect x="430" y="-9" width="${f1(60 + pull * 260)}" height="18" fill="#8A9098"/><rect x="${f1(490 + pull * 260)}" y="-34" width="18" height="68" rx="6" fill="#6A7078"/><rect x="408" y="-46" width="24" height="92" rx="6" fill="#8A9098"/></g>`;
}
function sClean(t) {
  const L = t - 212, dd = (.33 + L * .16) % 1, night = nightOf(dd), cyc = (L % 6.6) / 6.6;
  setCam(960, 540, 1, 0, [960, 540, 1]);
  let s = shedBG(dd, t);
  // relógio na parede (horas passando)
  const hAng = L * 80, mAng = L * 960;
  s += lay(.6, `<g transform="translate(1000,250)"><circle r="120" fill="#F2EAD6" stroke="#3A2A1C" stroke-width="12"/>${Array.from({ length: 12 }, (_, i) => `<line x1="0" y1="-98" x2="0" y2="-112" stroke="#2A1C10" stroke-width="${i % 3 ? 3 : 6}" transform="rotate(${i * 30})"/>`).join('')}<line x1="0" y1="8" x2="0" y2="-66" stroke="#2A1C10" stroke-width="9" stroke-linecap="round" transform="rotate(${f1(hAng)})"/><line x1="0" y1="10" x2="0" y2="-96" stroke="#7A1E1A" stroke-width="5" stroke-linecap="round" transform="rotate(${f1(mAng)})"/><circle r="9" fill="#2A1C10"/></g>`);
  const rg = rig({ amb: mix('#FFE4C0', '#5A6488', night), k: [1, -.1], sh: '#1a0c08', shO: .55, shD: 34, rims: [{ c: night > .5 ? '#AFC6FF' : '#FFC27A', k: [-1, -.6], w: 10, o: 1, glow: true }] });
  const cs = 1.55, N = [960, 570], cxp = N[0] - (541 - 738) * cs, cyp = N[1] - (250 - 948) * cs;
  s += lay(1, chicken({ x: cxp, y: cyp, s: cs, tipo: 'L', cab: false, rig: rg, shadow: 0, peck: .03 * Math.sin(L * 6) }));
  // muco: bolhas que crescem no pescoço e somem quando a seringa aspira
  const grow = range(cyc, 0, .3), suck = range(cyc, .55, .8);
  const mu = grow * (1 - suck);
  let fg = '';
  if (mu > 0) for (let i = 0; i < 4; i++) { const r = (16 + i * 7) * mu * (1 + .12 * Math.sin(L * 8 + i)); fg += `<circle cx="${f1(N[0] + (i - 1.5) * 16)}" cy="${f1(N[1] - 6 - (i % 2) * 8)}" r="${f1(r)}" fill="#EBDDA0" opacity=".75" stroke="#FFF7D0" stroke-width="3"/>`; }
  const enter = easeInOut(range(cyc, .3, .52)) * (1 - easeInOut(range(cyc, .82, 1)));
  const pull = easeInOut(range(cyc, .55, .8)), tx = N[0] + 10 + (1 - enter) * 1000, ty = N[1] - 14;
  if (enter > .001) { const sx = tx, endx = sx + 430 + pull * 260 + 520; fg += armTo(endx, ty - 300 * (1 - 0) - 200, endx - 40, ty, 74) + syringeProp(sx, ty, pull, pull); }
  s += lay(1, fg);
  // contagem de limpezas: pontinhos de dia
  return s + FULL('#0A1030', night * .4) + VIG() + GRAIN_FX(t);
}
/* ---------- 11. O LABORATÓRIO (232–262): cientistas examinam; a radiografia fica de costas pra câmera ---------- */
function sLab(t) {
  const L = t - 232, push = easeInOut(range(L, 21, 29));
  setCam(lerp(960, 1220, push), lerp(560, 470, push), lerp(1.0, 1.6, push), 0, [960, 540, 1]);
  let s = BIG('#51726E');
  s += lay(.5, `<rect x="-400" y="-300" width="3200" height="1100" fill="#6F918C"/>` + Array.from({ length: 32 }, (_, i) => `<line x1="${-400 + i * 110}" y1="-300" x2="${-400 + i * 110}" y2="800" stroke="#5B7C77" stroke-width="3"/>`).join('') + `<rect x="-400" y="800" width="3200" height="700" fill="#3A4848"/><rect x="-400" y="790" width="3200" height="14" fill="#2A3636"/>`);
  // estante com vidros à esquerda, janela à direita
  let sh = `<rect x="80" y="140" width="420" height="30" fill="#8A6A48"/><rect x="80" y="320" width="420" height="30" fill="#8A6A48"/>`; for (let i = 0; i < 5; i++) sh += `<rect x="${110 + i * 78}" y="${70 + (i % 2) * 8}" width="52" height="70" rx="8" fill="#B8E0D8" opacity=".6" stroke="#E8FFFA" stroke-width="3"/><rect x="${116 + i * 78}" y="${110 + (i % 2) * 8}" width="40" height="26" fill="${['#E8A0A0', '#E8D898', '#A8D8A0'][i % 3]}" opacity=".8"/><rect x="${110 + i * 78}" y="${250 + (i % 3) * 6}" width="52" height="70" rx="8" fill="#B8E0D8" opacity=".6" stroke="#E8FFFA" stroke-width="3"/>`;
  sh += `<rect x="1500" y="140" width="320" height="360" fill="#C8E8FF"/><rect x="1500" y="140" width="320" height="360" fill="none" stroke="#E8F0F0" stroke-width="16"/><path d="M1660 140 V500 M1500 320 H1820" stroke="#E8F0F0" stroke-width="10"/>`;
  s += lay(.6, sh);
  // mesa de aço, lâmpada de teto
  s += lay(.9, `<path d="M760 -100 L1160 -100 L1500 800 L420 800Z" fill="url(#gSpot)" opacity=".4"/>`);
  s += lay(1, `<rect x="520" y="800" width="880" height="34" rx="6" fill="#B8C0C4"/><rect x="520" y="800" width="880" height="9" fill="#E8EEF0"/><rect x="560" y="834" width="26" height="260" fill="#8A9094"/><rect x="1334" y="834" width="26" height="260" fill="#8A9094"/>`);
  // caixa de luz (lightbox) na parede de fundo — vista de costas: só brilho difuso
  const lbOn = easeInOut(range(L, 13, 16));
  s += lay(.8, `<g opacity="${op(lbOn)}"><rect x="1240" y="260" width="440" height="300" rx="14" fill="#BFF4FF" opacity=".9" filter="url(#b12)"/><rect x="1260" y="280" width="400" height="260" fill="#E9FDFF" opacity=".85"/><path d="M1460 290 Q1440 360 1470 420 Q1450 480 1470 530" stroke="#8ADCF0" stroke-width="24" fill="none" opacity=".55" filter="url(#b4)"/><ellipse cx="1460" cy="420" rx="520" ry="360" fill="url(#gCyan)" opacity=".35"/></g>`);
  const rg = rig({ amb: '#F6F6F0', k: [1, -.2], sh: '#0a1818', shO: .4, shD: 24, rims: [{ c: '#FFF4D6', k: [-1, -.5], w: 8, o: .9, glow: true }] });
  const react = range(L, 6.8, 7.4) * (1 - range(L, 10, 11));
  const step = Math.sin(L * 5) * 24 * range(L, 6, 7) * (1 - range(L, 11, 12));
  s += lay(1, chicken({ x: 960 + step, y: 800, s: .66, tipo: 'L', cab: false, ph: L * 7, walk: range(L, 6, 7) * (1 - range(L, 11, 12)) * .8, rig: rg, shadow: .3, tilt: 0 }));
  // cientistas (silhuetas com jaleco claro)
  const sc = { body: '#E4E9EC', hat: 0, noAxe: 1, rim: '#9FE8FF' };
  const aIn = easeOut(range(L, .3, 4.5)), bIn = easeOut(range(L, 1.5, 5.5));
  const ptL = easeInOut(range(L, 5, 6.2)) * (1 - easeInOut(range(L, 12, 13)));
  const toLB = range(L, 14, 15);
  let sci = farmer(Object.assign({ x: lerp(-250, 480, aIn) - react * 40, y: 1010, s: .86, flip: toLB > .5 ? 1 : -1, walk: aIn > 0 && aIn < .98 ? 1 : 0, ph: L * 4, axeUp: ptL * .35 }, sc));
  sci += farmer(Object.assign({ x: lerp(2200, 1460, bIn) + react * 40, y: 1010, s: .86, flip: 1, walk: bIn > 0 && bIn < .98 ? 1 : 0, ph: L * 4 + 1 }, sc));
  sci += farmer(Object.assign({ x: lerp(2200, 1200, easeOut(range(L, 3, 8))), y: 905, s: .62, flip: 1, walk: range(L, 3, 8) > 0 && range(L, 3, 8) < .98 ? 1 : 0, ph: L * 4 + 2 }, sc));
  s += lay(1.05, sci);
  const flash = range(L, 28.4, 29.4);
  return s + FULL('#9FE8FF', lbOn * .06) + VIG() + FULL('#fff', flash) + FULL('#000', 1 - range(L, 0, .5));
}
/* ---------- 12. A ESTRADA (262–288): a picape dos Olsen cruza o oeste, do dia ao anoitecer ---------- */
function truck(x, y, s, t, o = {}) {
  const wr = t * (o.speed || 300) / 62 * 57.3, body = '#2E6B6B', dark = '#1B3F3F';
  let p = `<g transform="translate(${f1(x)},${f1(y)}) scale(${s})">`;
  if (o.night) p += `<path d="M265 -178 L1100 -300 L1100 -40Z" fill="url(#beamW)" opacity=".45"/>`;
  for (let i = 0; i < 8; i++) { const q = ((t * 1.2 + i / 8) % 1); p += `<circle cx="${f1(-250 - q * 420)}" cy="${f1(-30 - q * 80 - (i % 3) * 8)}" r="${f1(16 + q * 60)}" fill="#C8A878" opacity="${op((1 - q) * .45)}"/>`; }
  p += `<rect x="-235" y="-92" width="480" height="40" rx="8" fill="#1a1a1e"/>`;
  p += `<path d="M-240 -100 L-240 -230 L30 -230 L30 -100Z" fill="${body}"/><rect x="-240" y="-232" width="272" height="12" fill="${dark}"/>`;
  // caixote com Mike dentro (só o toco aparece acima da borda)
  p += `<rect x="-200" y="-320" width="190" height="92" fill="#8A6038"/>${[-170, -130, -90, -50].map(a => `<line x1="${a}" y1="-318" x2="${a}" y2="-230" stroke="#5E4026" stroke-width="4"/>`).join('')}<rect x="-200" y="-322" width="190" height="10" fill="#B07A44"/>`;
  p += chicken({ x: -108, y: -232, s: .17, tipo: 'L', cab: false, shadow: 0 });
  p += `<path d="M-205 -320 L-10 -320" stroke="#B07A44" stroke-width="10"/>`;
  p += `<path d="M30 -100 L30 -300 Q36 -334 76 -336 L140 -336 Q170 -332 186 -296 L214 -214 L214 -214 L214 -100Z" fill="${body}"/><path d="M60 -296 Q64 -318 80 -318 L136 -318 Q156 -314 168 -290 L186 -240 L60 -240Z" fill="#CFE8F0" opacity=".85"/><path d="M214 -214 L250 -190 L250 -100 L214 -100Z M214 -214 L260 -214" fill="${body}"/>`;
  p += `<rect x="214" y="-212" width="46" height="112" rx="10" fill="${body}"/><rect x="238" y="-160" width="14" height="60" fill="#D8D8D8"/>`;
  p += `<text x="125" y="-168" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="24" letter-spacing="2" fill="#F4EEDD">OLSEN</text>`;
  p += `<circle cx="258" cy="-176" r="16" fill="${o.night ? '#FFF2B0' : '#E8D898'}"/>${o.night ? `<circle cx="258" cy="-176" r="60" fill="url(#gWarm)" opacity=".8"/>` : ''}`;
  p += `<path d="M-230 -100 Q-150 -190 -70 -100Z" fill="${dark}"/><path d="M90 -100 Q170 -192 250 -100Z" fill="${dark}"/>`;
  for (const wx of [-150, 170]) p += `<g transform="translate(${wx},-58) rotate(${f1(wr)})"><circle r="64" fill="#111"/><circle r="64" fill="none" stroke="#2a2a30" stroke-width="6"/><circle r="32" fill="#B8BEC4"/>${[0, 72, 144, 216, 288].map(a => `<line x1="0" y1="0" x2="0" y2="-30" stroke="#6A7078" stroke-width="5" transform="rotate(${a})"/>`).join('')}<circle r="9" fill="#444"/></g>`;
  return p + '</g>';
}
function pole(x, y, h) { return `<rect x="${x - 7}" y="${y - h}" width="14" height="${h}" fill="#4A3626"/><rect x="${x - 60}" y="${y - h + 24}" width="120" height="10" fill="#4A3626"/><rect x="${x - 60}" y="${y - h + 70}" width="120" height="8" fill="#4A3626"/>`; }
function sRoad(t, o = {}) {
  const L = t - o.t0, dur = o.dur, brand = o.brand !== 0, d = o.d0 + (o.d1 - o.d0) * (L / dur), lit = litOf(d), night = d > .72;
  const spd = o.speed || 200, tx = 300 + L * spd, cx = tx + 130;
  setCam(cx, 610, 1, 0, [960, 540, 1]);
  const camAt = p => 960 + (cx - 960) * p;
  let s = lay(.05, sky(d, t)) + lay(.15, mesas(d, HZ - 10));
  // silhuetas do circo ao longe no fim da viagem
  if (o.carnival) { const k = range(L, dur - 9, dur - 3), X = camAt(.35) + 900 - 420 * k; let c = ''; for (let i = 0; i < 4; i++) c += `<path d="M${X + i * 120} 640 L${X + i * 120 + 50} 560 L${X + i * 120 + 100} 640Z" fill="#2A1622"/>`; for (let i = 0; i < 14; i++) c += `<circle cx="${X + i * 36}" cy="${600 + Math.sin(i) * 14}" r="${5 + (i % 2) * 2}" fill="#FFD27A" opacity="${op(k * (.6 + .4 * Math.sin(t * 5 + i)))}"/>`; c += `<ellipse cx="${X + 170}" cy="610" rx="260" ry="110" fill="url(#gWarm)" opacity="${op(k * .5)}"/>`; s += lay(.35, c); }
  // postes e fios
  let po = '', wires = ''; const k0 = Math.floor((camAt(.8) - 1500) / 560), k1 = Math.floor((camAt(.8) + 1500) / 560);
  for (let k = k0; k <= k1; k++) { po += pole(k * 560, HZ + 70, 330); wires += `<path d="M${k * 560 - 50} ${HZ - 260 + 24} Q${k * 560 + 230} ${HZ - 260 + 110} ${(k + 1) * 560 - 50} ${HZ - 260 + 24}" stroke="#2a2a30" stroke-width="3" fill="none"/>`; }
  s += lay(.8, po + wires);
  // outdoor com a marca (diegético): uma só vez, passa por volta de 40% da viagem
  const bX = 960 + (300 + .42 * dur * spd + 130 - 960) * .8;
  if (brand) s += lay(.8, `<g transform="translate(${f1(bX)},${HZ + 70})"><rect x="-150" y="-280" width="12" height="280" fill="#4A3626"/><rect x="138" y="-280" width="12" height="280" fill="#4A3626"/><rect x="-250" y="-420" width="500" height="190" rx="10" fill="${mix('#F4EEDD', '#3a3a44', 1 - lit)}" stroke="#2A1C10" stroke-width="10"/><text x="0" y="-298" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="62" letter-spacing="6" fill="#B3282D">HRYZ</text><text x="0" y="-246" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="42" letter-spacing="9" fill="#2A3A5A">ANIMATION</text></g>`);
  // chão que acompanha a câmera + estrada
  let gr = ''; for (let k = Math.floor((cx - 1500) / 2600) - 1; k <= Math.floor((cx + 1500) / 2600) + 1; k++) gr += `<g transform="translate(${k * 2600},0)">${ground(HZ + 40, d, t, { lit })}</g>`;
  s += lay(1, gr + `<rect x="${f1(cx - 1500)}" y="780" width="3000" height="130" fill="${mix('#4A4A52', '#16161c', 1 - lit)}"/><rect x="${f1(cx - 1500)}" y="780" width="3000" height="8" fill="#E8D8A8" opacity=".6"/>` + Array.from({ length: 30 }, (_, i) => { const x0 = Math.floor((cx - 1500) / 140) * 140 + i * 140; return `<rect x="${x0}" y="842" width="70" height="9" fill="#F0E4A8" opacity=".85"/>`; }).join(''));
  s += lay(1, truck(tx, 905, .98, t, { night, speed: spd }));
  const fx = FULL('#3A2008', (1 - lit) * .0 + .1) + VIG() + FULL('#000', (1 - lit) * .2);
  return s + fx + (L < .5 ? FULL('#000', 1 - range(L, 0, .5)) : '') + (L > dur - .5 && o.fadeEnd ? FULL('#000', range(L, dur - .5, dur)) : '');
}
FN.road = t => sRoad(t, { t0: 262, dur: 26, d0: .44, d1: .84, carnival: 1 });
FN.road2 = t => sRoad(t, { t0: 430, dur: 12, d0: .9, d1: .96, speed: 180, brand: 0 });
/* ---------- 13. O SHOW (288–322): fachada do circo, fila, bilheteria; depois palco, plateia e flashes ---------- */
function folk(x, y, s, hat, ph, walk, col = '#07050A') {
  const b = Math.abs(Math.sin(ph)) * 6 * walk;
  return `<g transform="translate(${f1(x)},${f1(y - b)}) scale(${s})"><path d="M-62 0 Q-70 -140 -44 -250 Q0 -290 44 -250 Q70 -140 62 0Z" fill="${col}"/><ellipse cx="0" cy="-300" rx="40" ry="46" fill="${col}"/>${hat ? `<path d="M-72 -330 Q0 -344 72 -330 Q64 -320 0 -322 Q-64 -320 -72 -330Z M-40 -332 Q-38 -380 0 -382 Q38 -380 40 -332Z" fill="${col}"/>` : ''}<path d="M-34 -306 Q-30 -340 0 -344" stroke="#FFD9A0" stroke-width="3" fill="none" opacity=".4"/></g>`;
}
function sShow(t) {
  const L = t - 288, inside = L >= 12;
  const bulbs = (x0, x1, y, sag, n, tt) => { let b = `<path d="M${x0} ${y} Q${(x0 + x1) / 2} ${y + sag} ${x1} ${y}" stroke="#2A1A10" stroke-width="4" fill="none"/>`; for (let i = 0; i <= n; i++) { const u = i / n, x = x0 + (x1 - x0) * u, yy = y + sag * 2 * u * (1 - u), on = .6 + .4 * Math.sin(tt * 5 + i * 1.3); b += `<circle cx="${f1(x)}" cy="${f1(yy + 10)}" r="34" fill="#FFD27A" opacity="${op(.22 * on)}" filter="url(#b12)"/><circle cx="${f1(x)}" cy="${f1(yy + 10)}" r="10" fill="#FFF0C0" opacity="${op(on)}"/>`; } return b; };
  if (!inside) {
    setCam(lerp(700, 1500, easeInOut(range(L, 0, 12))), 560, lerp(1.0, 1.12, easeInOut(L / 12)), 0, [960, 540, 1]);
    let s = lay(.1, BIG('#120A18') + `<circle cx="1500" cy="150" r="46" fill="#EEF2FF" opacity=".9"/>` + Array.from({ length: 60 }, (_, i) => `<circle cx="${(i * 233) % 3600 - 800}" cy="${(i * 97) % 520}" r="${1 + i % 3}" fill="#fff" opacity=".7"/>`).join(''));
    s += lay(.3, `<rect x="-800" y="560" width="4400" height="800" fill="#1E1420"/>`);
    // tenda: fachada com cortina de entrada e placa da marca
    let tent = `<path d="M900 560 L1500 -40 L2100 560Z" fill="#7E1820"/>` + Array.from({ length: 6 }, (_, i) => `<path d="M${1500 - 600 + i * 200} 560 L1500 -40 L${1500 - 400 + i * 200} 560Z" fill="#E8D8B8" opacity=".85"/>`).join('') + `<rect x="900" y="560" width="1200" height="320" fill="#5A1A20"/>` + Array.from({ length: 12 }, (_, i) => `<rect x="${900 + i * 100}" y="560" width="50" height="320" fill="#E8D8B8" opacity=".8"/>`).join('') + `<path d="M1350 880 L1350 640 Q1500 600 1650 640 L1650 880Z" fill="#FFB060" opacity=".9"/><path d="M1350 640 Q1500 600 1650 640 L1500 880 Z" fill="#7A2A18" opacity=".5"/>`;
    tent += `<rect x="1100" y="470" width="800" height="76" rx="8" fill="#14101A" stroke="#FFD27A" stroke-width="5"/><text x="1500" y="522" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="50" letter-spacing="9" fill="#FFE2A8">HRYZ ANIMATION</text>`;
    s += lay(.6, tent + bulbs(900, 2100, 560, 70, 18, t) + bulbs(-200, 900, 380, 90, 12, t + 1));
    // cartaz do galo + bilheteria com "25¢"
    s += lay(1, `<g transform="translate(560,700)"><rect x="-190" y="-340" width="380" height="500" rx="12" fill="#F2E3B8" stroke="#6B4A2E" stroke-width="10"/><text x="0" y="-250" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="76" fill="#B3282D">MIKE</text><text x="0" y="-190" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="30" letter-spacing="2" fill="#2A1C10">O GALO SEM CABEÇA</text>${chicken({ x: 0, y: 100, s: .26, tipo: 'L', cab: false, shadow: 0, v: 'preta' })}</g>`);
    s += lay(1, `<g transform="translate(1000,900)"><rect x="-130" y="-300" width="260" height="300" fill="#6B4A2E"/><rect x="-130" y="-300" width="260" height="26" fill="#B3282D"/><rect x="-90" y="-250" width="180" height="90" fill="#FFD9A0"/><rect x="-110" y="-120" width="220" height="12" fill="#3E2A18"/><circle cx="0" cy="-330" r="64" fill="#14101A" stroke="#FFD27A" stroke-width="6"/><text x="0" y="-312" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="50" fill="#FFE2A8">25¢</text></g>`);
    // fila de gente entrando na tenda
    let q = ''; for (let i = 0; i < 9; i++) { const prog = range(L, 0.5 + i * .35, 11 + i * .1), x = lerp(-150 + i * 20, 1500, prog) + 0, xx = i < 4 ? lerp(1200 - i * 90, 1500, range(L, 4 + i * 1.2, 12)) : lerp(-100 - i * 40, 1180 - (i - 4) * 90, easeOut(range(L, 0, 6 + i * .3))); q += folk(xx, 930 + (i % 2) * 20, .85 + (i % 3) * .05, i % 2, L * 5 + i, i < 4 ? 0 : (range(L, 0, 6) < 1 ? 1 : 0)); }
    s += lay(1.1, q);
    // moedas caindo na bilheteria
    for (let i = 0; i < 5; i++) { const t0 = 1 + i * 2.1, p = range(L, t0, t0 + .45); if (p > 0 && p < 1) s += lay(1, `<ellipse cx="${f1(1000 + 30 * Math.sin(i))}" cy="${f1(560 + p * p * 70)}" rx="16" ry="${f1(16 * Math.abs(Math.cos(p * 9)))}" fill="#D8DCE2" stroke="#8A9098" stroke-width="3"/>`); }
    return s + FULL('#0A0608', .25) + VIG() + FULL('#000', range(L, 11.4, 12) + (1 - range(L, 0, .5)));
  }
  const L2 = L - 12, zk = easeInOut(range(L2, 0, 14));
  setCam(960, lerp(560, 460, zk), lerp(1.0, 1.55, zk), 0, [960, 540, 1]);
  let s = BIG('#120A10');
  let tent = ''; for (let i = -12; i < 14; i++) tent += `<path d="M960 -300 L${f1(960 + i * 200)} 880 L${f1(960 + (i + 1) * 200)} 880Z" fill="${i % 2 ? '#7E1820' : '#E8D8B8'}" opacity="${i % 2 ? .9 : .75}"/>`;
  s += lay(.3, tent + `<rect x="-1500" y="880" width="5000" height="1200" fill="#1E120E"/><rect x="-1500" y="-600" width="5000" height="2200" fill="#000" opacity=".45"/>`);
  s += lay(.45, bulbs(-300, 960, 160, 120, 10, t) + bulbs(960, 2300, 160, 120, 10, t + 2) + bulbs(-300, 2300, 300, 160, 20, t + 4));
  s += lay(1, `<path d="M780 -100 L1140 -100 L1440 900 L480 900Z" fill="url(#gSpot)" opacity=".55"/><ellipse cx="960" cy="720" rx="260" ry="52" fill="#FFF0C8" opacity=".3" filter="url(#b12)"/><path d="M820 720 L1100 720 L1080 900 L840 900Z" fill="#5A1A20"/><rect x="800" y="696" width="320" height="34" rx="8" fill="#C8A040"/><rect x="830" y="900" width="260" height="32" rx="6" fill="#C8A040"/>`);
  const rg = rig({ amb: '#FFF2DC', k: [0, -1], sh: '#200810', shO: .5, shD: 28, rims: [{ c: '#FFE6B0', k: [0, -1], w: 8, o: 1, glow: true }] });
  s += lay(1, chicken({ x: 975, y: 700, s: .5, tipo: 'L', cab: false, ph: L2 * 5, walk: .25, peck: Math.max(0, Math.sin(L2 * 2)) * .3, rig: rg, shadow: .5 }));
  let cr = ''; for (let i = 0; i < 30; i++) { const row = i % 2, x = -300 + (i * 131) % 2600, y = 1040 + row * 90 + Math.sin(t * 2 + i) * 4; cr += folk(x, y, 1.15 + row * .25, i % 3 !== 0, 0, 0); }
  s += lay(1.25, cr);
  let fx = ''; const FL = [1.0, 1.7, 2.3, 3.1, 3.6, 4.4, 5.0, 5.7, 6.3, 7.4, 8.2, 9.1, 10, 10.8, 11.9, 13, 14.6, 16, 17.2, 19, 20.4];
  FL.forEach((f, i) => { const p = range(L2, f, f + .25); if (p > 0 && p < 1) { const x = 160 + (i * 263) % 1600, y = 800 + (i * 131) % 260; fx += `<circle cx="${x}" cy="${y}" r="${f1(60 + 400 * p)}" fill="#fff" opacity="${op((1 - p) * .55)}" filter="url(#b30)"/>` + FULL('#fff', (1 - p) * .16); } });
  return s + fx + VIG() + GRAIN_FX(t) + FULL('#000', 1 - range(L2, 0, .6)) + (L2 > 21.4 ? FULL('#000', range(L2, 21.4, 22)) : '');
}
/* ---------- 14. A FAMA (322–360): jornais, dinheiro, o preço do galo, a tampa do caixote ---------- */
function paper(i, L) {
  const heads = ['GALO VIVE SEM CABEÇA', 'O GALO DE FRUITA', 'MILAGRE DE MIKE', 'VEJA O GALO SEM CABEÇA'], names = ['O CORREIO', 'A GAZETA', 'O DIÁRIO', 'O PROGRESSO'];
  const t0 = .5 + i * 1.5, p = easeOut(range(L, t0, t0 + .9)), ang0 = (i % 2 ? 1 : -1) * 520, fx = [-300, 2200, -300, 2200, 700, 1300, 560, 1360, 960][i % 9], fy = [100, 300, 900, 800, -400, 1500, -300, 1400, 1500][i % 9];
  const ex = [560, 1360, 800, 1180, 440, 1480, 980, 700, 1240][i % 9], ey = [440, 520, 600, 560, 520, 480, 470, 600, 540][i % 9], er = [-9, 7, -4, 11, 5, -12, 2, 8, -6][i % 9];
  const x = lerp(fx, ex, p), y = lerp(fy, ey, p), r = lerp(ang0, er, p), sc = lerp(1.8, 1, p);
  if (L < t0) return '';
  return `<g transform="translate(${f1(x)},${f1(y)}) rotate(${f1(r)}) scale(${f1(sc * 100) / 100})"><rect x="-200" y="-260" width="400" height="520" fill="#000" opacity=".35" transform="translate(14,18)" filter="url(#b12)"/><rect x="-200" y="-260" width="400" height="520" fill="#EAE0C4"/><rect x="-200" y="-260" width="400" height="520" fill="none" stroke="#B8AC8C" stroke-width="4"/><text x="0" y="-198" text-anchor="middle" font-family="'DejaVu Serif',serif" font-weight="800" font-size="42" fill="#1E1A14">${names[i % 4]}</text><line x1="-180" y1="-176" x2="180" y2="-176" stroke="#1E1A14" stroke-width="4"/><text x="0" y="-120" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="27" fill="#14100A">${heads[i % 4]}</text>${Array.from({ length: 11 }, (_, k) => `<rect x="${-180 + (k % 2) * 190}" y="${40 + Math.floor(k / 2) * 34}" width="${k % 2 ? 170 : 170}" height="9" fill="#8A7E64" opacity=".75"/>`).join('')}<rect x="-180" y="-100" width="210" height="130" fill="#C8BC9C"/>${chicken({ x: -76, y: 20, s: .13, tipo: 'L', cab: false, shadow: 0, v: 'preta' })}</g>`;
}
function sFame(t) {
  const L = t - 322;
  if (L < 14) {
    setCam(960, 540, lerp(1.0, 1.08, L / 14), 0, [960, 540, 1]);
    let s = BIG('#2A1C14') + lay(.5, `<rect x="-400" y="-300" width="3200" height="1700" fill="#3A281A" opacity=".5"/>`);
    let ps = ''; for (let i = 0; i < 9; i++) ps += paper(i, L);
    s += lay(1, ps);
    return s + VIG() + GRAIN_FX(t);
  }
  const L2 = L - 14;
  if (L2 < 12) { // dinheiro e livro-caixa
    setCam(lerp(900, 1000, L2 / 12), 560, lerp(1.0, 1.15, easeInOut(L2 / 12)), 0, [960, 540, 1]);
    let s = shedBG(.5, t) + lay(1, bench(300, 800, 1400));
    let money = ''; const stackH = easeOut(range(L2, .5, 9)) * 22;
    for (let k = 0; k < Math.floor(stackH); k++) money += `<rect x="1220" y="${800 - (k + 1) * 14}" width="300" height="14" rx="3" fill="#6BA36B" stroke="#3E6E3E" stroke-width="3"/><rect x="1250" y="${800 - (k + 1) * 14 + 3}" width="240" height="8" fill="#8EC48E" opacity=".6"/>`;
    for (let i = 0; i < 12; i++) { const t0 = .6 + i * .75, p = range(L2, t0, t0 + .7); if (p > 0 && p < 1) money += `<g transform="translate(${f1(1370 + Math.sin(i * 2) * 120)},${f1(lerp(-100, 700, p * p))}) rotate(${f1(p * 280 + i * 30)})"><rect x="-70" y="-30" width="140" height="60" rx="5" fill="#7FB87F" stroke="#3E6E3E" stroke-width="3"/><circle r="16" fill="#3E6E3E" opacity=".6"/></g>`; }
    const lg = `<g transform="translate(700,800) rotate(-3)"><path d="M-300 0 L-300 -70 L0 -100 L300 -70 L300 0Z" fill="#E8DFC2" stroke="#6B5A3A" stroke-width="5"/><path d="M0 -100 V0" stroke="#6B5A3A" stroke-width="5"/>${[0, 1, 2, 3].map(i => `<line x1="-270" y1="${-70 + i * 16}" x2="-30" y2="${-84 + i * 16}" stroke="#A89A78" stroke-width="2"/>`).join('')}<text x="150" y="-34" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="46" fill="#14501E" transform="rotate(-4 150 -34)" opacity="${op(range(L2, 3, 4))}">US$ 4.500</text><text x="150" y="-8" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="700" font-size="24" letter-spacing="5" fill="#7A1E1A" opacity="${op(range(L2, 3.8, 4.6))}">POR MÊS</text></g>`;
    s += lay(1, lg + money);
    return s + VIG() + GRAIN_FX(t) + FULL('#000', range(L2, 11.4, 12));
  }
  const L3 = L2 - 12;
  setCam(lerp(900, 980, L3 / 12), 560, lerp(1.2, 1.0, easeInOut(L3 / 8)), 0, [960, 540, 1]);
  let s = shedBG(.5, t) + lay(1, bench(520, 800, 900));
  const rg = rig({ amb: '#FFE9CC', k: [1, -.15], sh: '#1a0c08', shO: .45, shD: 28, rims: [{ c: '#FFC27A', k: [-1, -.5], w: 9, o: .95, glow: true }] });
  const lid = easeInOut(range(L3, 8.2, 10));
  s += lay(1, `<g transform="translate(990,800)"><rect x="-290" y="-560" width="580" height="560" fill="#3A281A"/><rect x="-290" y="-560" width="580" height="560" fill="#000" opacity=".25"/></g>`);
  s += lay(1, chicken({ x: 990, y: 790, s: .7, tipo: 'L', cab: false, ph: L3 * 4, walk: .15, rig: rg }));
  let bars = ''; for (let i = -290; i <= 290; i += 58) bars += `<rect x="${i - 9}" y="-560" width="18" height="560" fill="#9A6C3E"/><rect x="${i + 2}" y="-560" width="5" height="560" fill="#C99A62" opacity=".7"/>`;
  s += lay(1, `<g transform="translate(990,800)">${bars}<rect x="-300" y="-30" width="600" height="30" fill="#7A5634"/><rect x="-300" y="-570" width="14" height="570" fill="#7A5634"/><rect x="286" y="-570" width="14" height="570" fill="#7A5634"/></g>`);
  const tg = easeOut(range(L3, 1, 2.2));
  s += lay(1, `<g transform="translate(1290,${f1(lerp(300, 420, tg))}) rotate(${f1(Math.sin(L3 * 2.5) * 4 * (1 - range(L3, 3, 8)))})"><line x1="0" y1="-120" x2="0" y2="0" stroke="#3E2A18" stroke-width="5"/><rect x="-150" y="0" width="300" height="130" rx="12" fill="#F2E3B8" stroke="#6B4A2E" stroke-width="7"/><circle cx="0" cy="12" r="8" fill="#6B4A2E"/><text x="0" y="62" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="700" font-size="26" letter-spacing="4" fill="#7A1E1A">VALE</text><text x="0" y="108" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="50" fill="#14501E">US$ 10.000</text></g>`);
  s += lay(1, `<g transform="translate(990,${f1(lerp(-120, 240, lid))})"><rect x="-320" y="-34" width="640" height="46" rx="6" fill="#7A5634" stroke="#3E2A18" stroke-width="5"/></g>`);
  return s + VIG() + GRAIN_FX(t) + FULL('#000', range(L3, 10.4, 12));
}
FN.care = sCare; FN.clean = sClean; FN.lab = sLab; FN.show = sShow; FN.fame = sFame;
