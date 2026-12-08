/* ======================= PARTE 3 ======================= */
function daysCounter(L, a, b, dur) { return `<g>${counter(0, a + (b - a) * clamp(L / dur), false, 1660, 140, .6)}</g>`; }
function ferris(x, y, r, t) {
  let g = `<g transform="translate(${x},${y})"><path d="M-${r * .6} ${r + 200} L0 0 L${r * .6} ${r + 200}" stroke="#1A1220" stroke-width="14" fill="none"/>`;
  g += `<g transform="rotate(${f1(t * 8)})"><circle r="${r}" fill="none" stroke="#2A1C34" stroke-width="10"/><circle r="${r * .55}" fill="none" stroke="#2A1C34" stroke-width="6"/>`;
  for (let i = 0; i < 12; i++) { const a = i * 30, X = Math.sin(a * Math.PI / 180) * r, Y = -Math.cos(a * Math.PI / 180) * r; g += `<line x1="0" y1="0" x2="${f1(X)}" y2="${f1(Y)}" stroke="#2A1C34" stroke-width="5"/><g transform="translate(${f1(X)},${f1(Y)}) rotate(${f1(-t * 8)})"><rect x="-26" y="0" width="52" height="40" rx="8" fill="${['#B3282D', '#E8A33D', '#2E6B8A'][i % 3]}"/><circle cx="0" cy="-4" r="9" fill="#FFE2A8"/></g><circle cx="${f1(X * 1.0)}" cy="${f1(Y)}" r="9" fill="#FFD27A"/>`; }
  return g + `</g></g>`;
}
function curtain(open) { // cortina de teatro: duas metades que se abrem
  const w = 960 * (1 - open);
  const half = (x0, dir) => `<path d="M${x0} -100 L${x0 + dir * w} -100 L${x0 + dir * w} 1200 L${x0} 1200Z" fill="#8E1B26"/>` + Array.from({ length: 6 }, (_, i) => `<path d="M${x0 + dir * (w * (i + .5) / 6)} -100 L${x0 + dir * (w * (i + .5) / 6)} 1200" stroke="#5E0F18" stroke-width="22" opacity=".7"/>`).join('') + `<rect x="${dir > 0 ? x0 : x0 - w}" y="-100" width="${w}" height="40" fill="#C8A040"/>`;
  return half(0, 1) + half(1920, -1);
}
function loco(x, y, s, t) {
  let p = `<g transform="translate(${f1(x)},${y}) scale(${-s},${s})">`;
  p += `<rect x="-300" y="-280" width="450" height="170" rx="70" fill="#1B1B22"/><rect x="-300" y="-196" width="450" height="16" fill="#B3282D"/><rect x="-250" y="-340" width="52" height="80" fill="#1B1B22"/><rect x="-270" y="-360" width="92" height="30" rx="8" fill="#1B1B22"/><ellipse cx="-30" cy="-292" rx="46" ry="26" fill="#2A2A32"/><rect x="150" y="-380" width="190" height="270" rx="10" fill="#26262E"/><rect x="170" y="-340" width="130" height="90" fill="#FFD27A" opacity=".7"/><rect x="135" y="-392" width="230" height="22" fill="#14141A"/><path d="M-300 -110 L-380 -60 L-300 -60Z" fill="#4A4A52"/><circle cx="-300" cy="-206" r="24" fill="#FFF2B0"/>`;
  for (const wx of [-220, -110, 0, 220]) p += `<g transform="translate(${wx},-70) rotate(${f1(-t * 120)})"><circle r="${wx === 220 ? 52 : 70}" fill="#14141A" stroke="#6A6A72" stroke-width="8"/><line x1="0" y1="0" x2="${wx === 220 ? 40 : 54}" y2="0" stroke="#B8BEC4" stroke-width="8"/></g>`;
  p += `<rect x="-220" y="-86" width="440" height="12" fill="#B8BEC4" transform="translate(${f1(Math.sin(-t * 2.1) * 16)},0)"/>`;
  for (let i = 0; i < 6; i++) { const q = (t * .8 + i / 6) % 1; p += `<circle cx="${f1(-250 - q * 120)}" cy="${f1(-380 - q * 340)}" r="${f1(24 + q * 80)}" fill="#EEEAF0" opacity="${op((1 - q) * .6)}"/>`; }
  return p + '</g>';
}
function boxcar(x, y, s, t) {
  return `<g transform="translate(${f1(x)},${y}) scale(${s})"><rect x="-250" y="-320" width="500" height="250" fill="#7A3A22"/><rect x="-250" y="-330" width="500" height="22" fill="#4A2214"/><rect x="-60" y="-290" width="120" height="200" fill="#5A2A18" stroke="#2A1208" stroke-width="6"/>${Array.from({ length: 9 }, (_, i) => `<line x1="${-230 + i * 56}" y1="-310" x2="${-230 + i * 56}" y2="-76" stroke="#5A2A18" stroke-width="3"/>`).join('')}<rect x="-250" y="-76" width="500" height="22" fill="#1B1B22"/>${[-170, 170].map(wx => `<g transform="translate(${wx},-40) rotate(${f1(-t * 120)})"><circle r="40" fill="#14141A" stroke="#6A6A72" stroke-width="6"/><line x1="0" y1="0" x2="34" y2="0" stroke="#B8BEC4" stroke-width="6"/></g>`).join('')}</g>`;
}
/* ---------- 15. A TURNÊ (360–396): feira, teatro, estação ---------- */
function sTour(t) {
  const L = t - 360, sub = L < 12 ? 0 : L < 24 ? 1 : 2, l = L - sub * 12, rg = rig({ amb: '#FFF0D8', k: [0, -1], sh: '#200810', shO: .5, shD: 26, rims: [{ c: '#FFE6B0', k: [-1, -.5], w: 8, o: 1, glow: true }] });
  const days = daysCounter(L, 190, 470, 36);
  let s;
  if (sub === 0) { // feira ao anoitecer
    setCam(lerp(760, 1180, easeInOut(l / 12)), 560, lerp(1.1, 1.0, l / 12), 0, [960, 540, 1]);
    s = lay(.05, sky(.8, t)) + lay(.15, mesas(.8, HZ - 10)) + lay(.3, ferris(1500, 400, 320, t) + `<path d="M120 640 L320 380 L520 640Z" fill="#2A1622"/><path d="M1900 640 L2100 400 L2300 640Z" fill="#2A1622"/>`);
    let bl = ''; for (let i = 0; i < 40; i++) bl += `<circle cx="${-200 + i * 80}" cy="${470 + Math.sin(i * .8) * 30}" r="8" fill="#FFD27A" opacity="${op(.6 + .4 * Math.sin(t * 5 + i))}"/>`;
    s += lay(.5, bl + `<rect x="-600" y="640" width="4000" height="900" fill="#241824"/>`) + lay(1, `<rect x="-600" y="700" width="4000" height="900" fill="#2E2030"/>`);
    s += lay(1, `<path d="M520 860 L880 860 L840 1000 L560 1000Z" fill="#5A1A20"/><rect x="500" y="836" width="400" height="34" rx="8" fill="#C8A040"/><ellipse cx="700" cy="840" rx="260" ry="46" fill="#FFF0C8" opacity=".25" filter="url(#b12)"/>` + chicken({ x: 700, y: 836, s: .52, tipo: 'L', cab: false, ph: L * 5, walk: .2, rig: rg, shadow: .5 }));
    let cr = ''; for (let i = 0; i < 8; i++) cr += folk(lerp(-200 - i * 140, 2400, range(l, 0, 14) + 0), 1010 + (i % 2) * 24, .9, i % 2, L * 5 + i, 1); s += lay(1.1, cr);
  } else if (sub === 1) { // teatro
    setCam(960, lerp(580, 520, l / 12), lerp(1.0, 1.14, easeInOut(l / 12)), 0, [960, 540, 1]);
    s = BIG('#150C12') + lay(.4, `<rect x="-400" y="-300" width="3200" height="1100" fill="#2A1A24"/><path d="M700 -200 L1220 -200 L1700 880 L220 880Z" fill="url(#gSpot)" opacity=".45"/>`) + lay(.6, `<rect x="-400" y="860" width="3200" height="500" fill="#4A2E1E"/>` + Array.from({ length: 24 }, (_, i) => `<line x1="${-400 + i * 140}" y1="860" x2="${-700 + i * 200}" y2="1300" stroke="#2E1C12" stroke-width="4"/>`).join(''));
    s += lay(1, chicken({ x: 980, y: 880, s: .7, tipo: 'L', cab: false, ph: L * 5, walk: .3, rig: rg, shadow: .5 }));
    s += lay(1, Array.from({ length: 22 }, (_, i) => `<circle cx="${-120 + i * 105}" cy="1040" r="14" fill="#FFD27A" opacity="${op(.8 + .2 * Math.sin(t * 6 + i))}"/><ellipse cx="${-120 + i * 105}" cy="1040" rx="50" ry="26" fill="url(#gWarm)" opacity=".5"/>`).join(''));
    let cr = ''; for (let i = 0; i < 18; i++) cr += folk(-200 + (i * 151) % 2400, 1180 + (i % 2) * 90, 1.3, i % 3 !== 0, 0, 0); s += lay(1.25, cr);
    s += `<g opacity="${op(1)}">${curtain(easeInOut(range(l, .6, 3.4)))}</g>`;
    FL2 = [4, 5.1, 6, 7.3, 8.4, 9.6, 10.5]; FL2.forEach((f, i) => { const p = range(l, f, f + .25); if (p > 0 && p < 1) s += `<circle cx="${160 + (i * 331) % 1600}" cy="${900 + (i * 91) % 200}" r="${f1(50 + 360 * p)}" fill="#fff" opacity="${op((1 - p) * .5)}" filter="url(#b30)"/>` + FULL('#fff', (1 - p) * .14); });
  } else { // estação de trem: o trem passa; o carregador leva o caixote
    setCam(lerp(900, 1060, easeInOut(l / 12)), 570, 1.0, 0, [960, 540, 1]);
    s = lay(.05, sky(.36, t)) + lay(.15, mesas(.36, HZ - 10));
    s += lay(.4, `<rect x="200" y="300" width="900" height="360" fill="#9A4A32"/><path d="M160 300 L650 140 L1140 300Z" fill="#5A2A22"/><rect x="560" y="360" width="180" height="220" fill="#2A1A14"/>${[260, 400, 840, 980].map(x => `<rect x="${x}" y="380" width="90" height="120" fill="#FFD9A0"/>`).join('')}`);
    const pr = easeInOut(range(l, .5, 8)), lx = lerp(2900, -2400, pr);
    s += lay(.7, loco(lx, 820, .95, t) + [1, 2, 3, 4].map(k => boxcar(lx + 340 + k * 520, 820, .95, t)).join(''));
    s += lay(1, `<rect x="-600" y="860" width="4000" height="500" fill="#5A4A3A"/><rect x="-600" y="850" width="4000" height="18" fill="#C8B898"/>`);
    // carregador empurra o carrinho com o caixote
    const cx = lerp(-300, 1000, easeOut(range(l, 0, 9)));
    s += lay(1, `<g transform="translate(${f1(cx + 220)},0)"><rect x="-190" y="760" width="380" height="24" fill="#6B4A2E"/><circle cx="-130" cy="806" r="26" fill="#14141A"/><circle cx="130" cy="806" r="26" fill="#14141A"/><rect x="-140" y="540" width="280" height="220" fill="#3A281A"/>${chicken({ x: 0, y: 756, s: .28, tipo: 'L', cab: false, shadow: 0, rig: rg })}${Array.from({ length: 6 }, (_, i) => `<rect x="${-140 + i * 50}" y="540" width="14" height="220" fill="#9A6C3E"/>`).join('')}<rect x="-146" y="526" width="292" height="20" fill="#7A5634"/></g>`);
    s += lay(1.1, farmer({ x: cx - 60, y: 1030, s: .9, flip: -1, ph: L * 4.2, walk: range(l, 0, 9) < 1 ? 1 : 0, rim: '#FFE2A8', noAxe: 1 }));
  }
  return s + days + VIG() + GRAIN_FX(t) + FULL('#000', 1 - range(l, 0, .4)) + FULL('#000', range(l, 11.6, 12) * (sub < 2 ? 1 : 0));
}
let FL2 = [];
/* ---------- 16. O AUGE (396–430): estúdio de fotos, capas de revista, calendário correndo ---------- */
function cover(i, L) {
  const cols = ['#B3282D', '#1F4E8C', '#2E6B4A', '#C8861E', '#6A2E7A', '#B3282D'], t0 = .4 + i * 1.3, p = easeOut(range(L, t0, t0 + .9));
  if (L < t0) return '';
  const fx = [-300, 2200, -300, 2200, 960, 960][i % 6], fy = [100, 200, 900, 800, -500, 1600][i % 6], ex = [520, 1380, 760, 1200, 960, 1120][i % 6], ey = [520, 540, 580, 520, 540, 600][i % 6], er = [-10, 8, -5, 6, 0, -7][i % 6];
  return `<g transform="translate(${f1(lerp(fx, ex, p))},${f1(lerp(fy, ey, p))}) rotate(${f1(lerp((i % 2 ? 1 : -1) * 500, er, p))}) scale(${f1(lerp(1.8, 1, p) * 100) / 100})"><rect x="-190" y="-270" width="380" height="540" fill="#000" opacity=".35" transform="translate(14,18)" filter="url(#b12)"/><rect x="-190" y="-270" width="380" height="540" fill="#F4EEDD"/><rect x="-190" y="-270" width="380" height="110" fill="${cols[i % 6]}"/><text x="0" y="-196" text-anchor="middle" font-family="'DejaVu Serif',serif" font-weight="800" font-size="50" letter-spacing="3" fill="#FFF">A REVISTA</text><rect x="-170" y="-140" width="340" height="300" fill="#CFC8B4"/>${chicken({ x: 0, y: 130, s: .3, tipo: 'L', cab: false, shadow: 0, v: 'preta' })}<text x="0" y="214" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="22" fill="#14100A">MIKE, O GALO SEM CABEÇA</text></g>`;
}
function sPeak(t) {
  const L = t - 396;
  if (L < 14) {
    setCam(lerp(900, 1000, L / 14), 560, lerp(1.0, 1.25, easeInOut(L / 14)), 0, [960, 540, 1]);
    let s = BIG('#55555E') + lay(.4, `<rect x="-400" y="-300" width="3200" height="1200" fill="url(#gSpot)" opacity=".15"/><rect x="-400" y="860" width="3200" height="600" fill="#3A3A42"/>`);
    s += lay(.4, `<rect x="-400" y="-300" width="3200" height="1160" fill="#74747E"/><rect x="-400" y="-300" width="3200" height="1160" fill="url(#gSpot)" opacity=".25"/>`);
    const rg = rig({ amb: '#FFFFFF', k: [-1, -.2], sh: '#1a1a22', shO: .45, shD: 24, rims: [{ c: '#FFFFFF', k: [1, -.4], w: 7, o: .9 }] });
    s += lay(1, `<ellipse cx="900" cy="880" rx="200" ry="38" fill="#1a1a22" opacity=".4" filter="url(#b12)"/><rect x="740" y="868" width="320" height="26" rx="12" fill="#C8A040"/>` + chicken({ x: 900, y: 868, s: .72, tipo: 'L', cab: false, ph: L * 4, walk: .1, tilt: Math.sin(L * 1.3) * 3, rig: rg, shadow: 0 }));
    // fotógrafos: tripé com câmera de fole e refletor de flash
    const cam = (x, flip) => `<g transform="translate(${x},0) scale(${flip},1)"><path d="M0 560 L-90 1060 M0 560 L0 1070 M0 560 L90 1060" stroke="#14100C" stroke-width="12"/><rect x="-60" y="470" width="150" height="110" rx="10" fill="#14100C"/><path d="M-60 480 L-130 500 L-130 560 L-60 575Z" fill="#2A2018"/><circle cx="-146" cy="530" r="34" fill="#1A1A22" stroke="#6A6A72" stroke-width="6"/></g>`;
    s += lay(1.05, cam(1560, 1) + cam(240, -1) + folk(1640, 1040, .9, 1, 0, 0, '#0A0810') + folk(160, 1040, .9, 0, 0, 0, '#0A0810'));
    const fls = [1.2, 2.5, 3.6, 4.9, 6.1, 7.4, 8.5, 9.9, 11, 12.3]; let fx = '';
    fls.forEach((f, i) => { const p = range(L, f, f + .3); if (p > 0 && p < 1) { const side = i % 2 ? 1560 : 240; fx += `<circle cx="${side - (i % 2 ? 140 : -140)}" cy="530" r="${f1(40 + 700 * p)}" fill="#fff" opacity="${op((1 - p) * .8)}" filter="url(#b30)"/>` + FULL('#fff', (1 - p) * .55); } });
    return s + fx + VIG() + GRAIN_FX(t) + FULL('#000', 1 - range(L, 0, .5)) + FULL('#000', range(L, 13.5, 14));
  }
  if (L < 24) {
    const L2 = L - 14; setCam(960, 540, lerp(1.0, 1.1, L2 / 10), 0, [960, 540, 1]);
    let s = BIG('#241C16') + lay(.5, `<rect x="-400" y="-300" width="3200" height="1700" fill="#3A2A20" opacity=".5"/>`);
    let ps = ''; for (let i = 0; i < 6; i++) ps += cover(i, L2); s += lay(1, ps);
    return s + VIG() + GRAIN_FX(t) + FULL('#000', range(L2, 9.5, 10));
  }
  const L3 = L - 24, mes = ['SETEMBRO', 'OUTUBRO', 'NOVEMBRO', 'DEZEMBRO', 'JANEIRO', 'FEVEREIRO', 'MARÇO', 'ABRIL', 'MAIO', 'JUNHO', 'JULHO', 'AGOSTO', 'SETEMBRO', 'OUTUBRO', 'NOVEMBRO', 'DEZEMBRO', 'JANEIRO', 'FEVEREIRO', 'MARÇO'];
  setCam(960, 540, lerp(1.0, 1.12, L3 / 6), 0, [960, 540, 1]);
  const night = range(L3, 3, 6);
  let s = shedBG(lerp(.5, .95, night), t);
  const n = 19, dt = .26, k = Math.min(n - 1, Math.floor(L3 / dt)), pageTxt = (i) => `<text x="0" y="-210" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="58" letter-spacing="6" fill="#FFF">${mes[i]}</text><text x="0" y="80" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="150" fill="#2A2018">${i < 4 ? 1945 : i < 16 ? 1946 : 1947}</text>`;
  const page = (i, extra = '') => `<g transform="translate(960,560) ${extra}"><rect x="-300" y="-330" width="600" height="660" rx="12" fill="#F6F0E0" stroke="#7A6A50" stroke-width="6"/><rect x="-300" y="-330" width="600" height="130" rx="12" fill="#B3282D"/><g transform="translate(0,0)">${pageTxt(i)}</g></g>`;
  s += lay(1, page(k));
  if (k > 0) { const pp = range(L3, k * dt, k * dt + dt * .9); if (pp < 1 && L3 < (n - 1) * dt) s += lay(1, page(k - 1, `translate(${f1(pp * 400)},${f1(-pp * 120)}) rotate(${f1(pp * 40)})`).replace('<g transform="translate(960,560)', `<g opacity="${op(1 - pp)}" transform="translate(960,560)`)); }
  const end = L3 > (n - 1) * dt + .2;
  s += lay(1, `<ellipse cx="960" cy="560" rx="${f1(340 + 200 * (1 - range(L3, 5, 9)))}" ry="${f1(370 + 200 * (1 - range(L3, 5, 9)))}" fill="none" stroke="#000" stroke-width="900" opacity=".0"/>`);
  return s + FULL('#0A1030', night * .5) + VIG() + GRAIN_FX(t) + FULL('#000', range(L3, 8.6, 10)) + (end ? '' : '');
}
/* ---------- 17. O MOTEL (442–484): a noite em que ele engasga ---------- */
function sitMan(x, y, s, bow, col = '#120C14') {
  const bx = -bow * 110;
  return `<g transform="translate(${x},${y}) scale(${s})"><path d="M-30 -20 L-190 -20 L-190 40 L-30 50Z" fill="${col}"/><path d="M-170 -10 L-110 -10 L-110 200 L-170 200Z" fill="${col}"/><path d="M-60 -10 L50 -10 L${f1(40 + bx)} -300 L${f1(-70 + bx)} -300Z" fill="${col}"/><circle cx="${f1(-14 + bx)}" cy="-360" r="54" fill="${col}"/><path d="M${f1(-80 + bx)} -400 L${f1(50 + bx)} -400 L${f1(30 + bx)} -380 L${f1(-70 + bx)} -380Z" fill="${col}" opacity="${bow > .3 ? 0 : 1}"/><path d="M${f1(-20 + bx)} -290 Q${f1(-120 + bx * .5)} -150 ${f1(-150)} -40" stroke="${col}" stroke-width="40" fill="none" stroke-linecap="round"/></g>`;
}
function sMotel(t) {
  const L = t - 442, neon = (Math.sin(t * 13) > -.6 ? 1 : .35);
  if (L < 8) {
    setCam(lerp(1000, 1180, easeInOut(L / 8)), 560, lerp(1.0, 1.06, L / 8), 0, [960, 540, 1]);
    let s = lay(.05, BIG('#0A0814') + Array.from({ length: 70 }, (_, i) => `<circle cx="${(i * 193) % 3400 - 700}" cy="${(i * 71) % 520}" r="${1 + i % 3}" fill="#fff" opacity=".7"/>`).join('') + `<circle cx="300" cy="140" r="48" fill="#EEF2FF"/>`);
    s += lay(.3, `<rect x="-800" y="600" width="4400" height="900" fill="#14101C"/>`);
    let bd = `<rect x="200" y="320" width="1800" height="440" fill="#2C2833"/><rect x="180" y="300" width="1840" height="30" fill="#1A1620"/>`; for (let i = 0; i < 6; i++) { const x = 300 + i * 290; bd += `<rect x="${x}" y="440" width="120" height="320" fill="#1A1620"/><rect x="${x + 140}" y="470" width="90" height="100" fill="${i === 3 ? '#FFC870' : '#2A2438'}"/><text x="${x + 60}" y="430" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="34" fill="#C8B898">${i + 4}</text>`; }
    s += lay(.6, bd);
    s += lay(.8, `<rect x="440" y="150" width="14" height="650" fill="#222"/><rect x="330" y="140" width="400" height="150" rx="14" fill="#14101A" stroke="#FF3D8A" stroke-width="6" opacity="${op(.9)}"/><text x="530" y="220" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="86" letter-spacing="8" fill="#FF6AA8" opacity="${neon}" filter="url(#b4)">MOTEL</text><text x="530" y="220" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="86" letter-spacing="8" fill="#FFD0E4" opacity="${neon}">MOTEL</text><text x="530" y="270" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="40" letter-spacing="10" fill="#7AF0FF" opacity="${neon > .5 ? 1 : .2}">VAGAS</text><ellipse cx="530" cy="220" rx="420" ry="260" fill="url(#gNeonP)" opacity="${neon * .5}"/>`);
    s += lay(1, `<rect x="-800" y="760" width="4400" height="700" fill="#1A1624"/>` + truck(1560, 800, .55, 0, { night: 1, speed: 0 }));
    const lx = lerp(500, 1180, easeInOut(range(L, .8, 7.2)));
    s += lay(1.05, farmer({ x: lx, y: 830, s: .4, flip: -1, ph: L * 3.6, walk: range(L, .8, 1.4) * (1 - range(L, 7, 7.4)), rim: '#FF5AA0', noAxe: 1 }) + `<g transform="translate(${f1(lx + 26)},640)"><rect x="-40" y="0" width="80" height="70" fill="#6B4A2E"/><rect x="-40" y="0" width="80" height="8" fill="#9A6C3E"/>${[-24, -4, 16].map(a => `<line x1="${a}" y1="0" x2="${a}" y2="70" stroke="#3E2A18" stroke-width="3"/>`).join('')}</g>`);
    return s + VIG() + GRAIN_FX(t) + FULL('#000', 1 - range(L, 0, .6)) + FULL('#000', range(L, 7.4, 8));
  }
  const L2 = L - 8, wake = range(L2, 9.5, 10.5), choke = range(L2, 6, 9) * (1 - range(L2, 25, 28)), flicker = L2 > 29 ? (Math.sin(t * 30) > 0 ? .6 : 0) * (1 - range(L2, 29, 30)) : 1;
  const sup = L2 < 13 ? 0 : easeInOut(range(L2, 13, 18));
  const caseView = easeInOut(range(L2, 14, 16.5)) * (1 - easeInOut(range(L2, 26, 28)));
  setCam(lerp(1050, 1100, caseView), lerp(560, 700, caseView), lerp(1.0, 1.15, caseView) + .08 * range(L2, 0, 14) * (1 - caseView), 0, [960, 540, 1]);
  let s = BIG('#171122');
  s += lay(.7, `<rect x="-400" y="-300" width="3400" height="1100" fill="#2C2338"/>` + Array.from({ length: 40 }, (_, i) => `<line x1="${-400 + i * 90}" y1="-300" x2="${-400 + i * 90}" y2="800" stroke="#3A2E48" stroke-width="3"/>`).join('') + `<rect x="-400" y="800" width="3400" height="800" fill="#1E1828"/>`);
  // janela com persianas, luz de neon em faixas
  let bl = ''; for (let i = 0; i < 12; i++) bl += `<rect x="140" y="${190 + i * 38}" width="440" height="24" fill="#1A1626"/>`;
  s += lay(.8, `<rect x="130" y="180" width="460" height="470" fill="#FF3D8A" opacity="${op(.55 * neon * flicker)}"/>${bl}<rect x="120" y="170" width="480" height="490" fill="none" stroke="#221C2A" stroke-width="16"/>`);
  let st = ''; for (let i = 0; i < 12; i++) st += `<path d="M140 ${200 + i * 38} L580 ${200 + i * 38} L1080 ${760 + i * 24} L560 ${760 + i * 24}Z" fill="#FF3D8A" opacity="${op(.07 * neon * flicker)}"/>`;
  s += lay(.9, st);
  // cama com Lloyd, cômoda com o caixote do galo, mala no chão
  const bed = `<rect x="1100" y="720" width="740" height="60" fill="#3A2C2C"/><rect x="1100" y="780" width="740" height="200" fill="#2E2222"/><rect x="1790" y="560" width="40" height="420" fill="#2A1E1E"/><rect x="1100" y="640" width="220" height="90" rx="30" fill="#7A6A82"/>`;
  s += lay(1, bed);
  if (L2 < 7.8) s += lay(1, `<ellipse cx="1540" cy="720" rx="330" ry="${f1(56 + Math.sin(t * 1.8) * 4)}" fill="#4A3A52"/><circle cx="1250" cy="672" r="48" fill="#120C14"/>`);
  else s += lay(1, sitMan(1330, 730, 1.0, range(L2, 28, 31), '#120C14').replace(/rotate\([^)]*\)/, ''));
  s += lay(1, `<rect x="420" y="640" width="560" height="26" fill="#6B4A2E"/><rect x="440" y="666" width="30" height="320" fill="#4A3220"/><rect x="930" y="666" width="30" height="320" fill="#4A3220"/>`);
  const rg = rig({ amb: '#8E6A9A', k: [1, -.2], sh: '#0a0410', shO: .4, shD: 22, rims: [{ c: '#FF5AA0', k: [-1, -.4], w: 8, o: .9 * neon * flicker + .1 }] });
  const jerk = choke > 0 ? (Math.sin(t * 22) * 7 + Math.sin(t * 9) * 5) * choke : 0, collapse = easeIn(range(L2, 27, 31));
  s += lay(1, `<rect x="480" y="150" width="440" height="500" fill="#2A1C14" opacity=".9"/>` + chicken({ x: 700, y: 640, s: .6, tipo: 'L', cab: false, sit: .08 + .92 * collapse, tilt: jerk - collapse * 26, peck: choke > 0 ? .12 * Math.abs(Math.sin(t * 7)) : 0, rig: rg, shadow: 0 }));
  let bars = ''; for (let i = 480; i <= 920; i += 55) bars += `<rect x="${i - 8}" y="150" width="16" height="500" fill="#8A5A30"/>`;
  s += lay(1, bars + `<rect x="470" y="140" width="460" height="22" fill="#6B4A2E"/>`);
  const N = NECK(700, 640, .6);
  if (choke > .02 && collapse < .8) s += lay(1, `<g opacity="${op(choke * (1 - collapse))}">${rings(N[0], N[1] - 20 + collapse * 150, L2 * 1.6, 4, '#FF8A7A')}</g>`);
  // a mala: estojo com dois encaixes vazios das seringas
  if (caseView > 0) s += lay(1, `<g opacity="${op(caseView)}" transform="translate(1100,800)"><rect x="-480" y="-130" width="960" height="300" rx="16" fill="#5A3A2A"/><rect x="-450" y="-100" width="900" height="240" rx="10" fill="#7A1E2E"/>${[-1, 1].map(d => `<g transform="translate(0,${d * 62 + 12}) rotate(${d * 1.2})"><rect x="-330" y="-22" width="600" height="44" rx="12" fill="#4A0F1A"/><rect x="-390" y="-5" width="70" height="10" fill="#4A0F1A"/><rect x="270" y="-30" width="14" height="60" rx="5" fill="#4A0F1A"/></g>`).join('')}<path d="M-480 -130 L-480 -300 L480 -300 L480 -130" fill="#3A2418" stroke="#2A1810" stroke-width="8"/></g>` + (L2 > 16.5 && L2 < 26 ? armTo(1900, 100, 1100 + 180 * Math.sin(L2 * 5), 740 + 40 * Math.cos(L2 * 6), 56) + Array.from({ length: 5 }, (_, i) => { const p = range(L2, 17 + i * 1.2, 18.4 + i * 1.2); return p > 0 ? `<rect x="${f1(1500 - p * 900 + i * 40)}" y="${f1(820 - Math.sin(p * 3.14) * 200 + p * 150)}" width="90" height="50" rx="8" fill="${['#6A6A8A', '#8A6A5A', '#5A7A6A', '#9A8A5A', '#7A5A7A'][i]}" transform="rotate(${f1(p * 300)} 1500 820)"/>` : ''; }).join('') : ''));
  const dark = range(L2, 29.5, 31.5);
  return s + VIG() + GRAIN_FX(t) + FULL('#000', .35 * range(L2, 14, 29)) + FULL('#000', dark * .85) + FULL('#000', range(L2, 32.4, 33.9));
}
FN.tour = sTour; FN.peak = sPeak; FN.motel = sMotel;
/* ---------- 18. OS BOATOS (484–500): "vendi o galo"; outdoors de MIKE aparecem pelas estradas ---------- */
function sRumor(t) {
  const L = t - 484, d = lerp(.62, .78, L / 16), lit = litOf(d), rg = rigFor(d, lit);
  setCam(lerp(700, 1400, easeInOut(L / 16)), 600, 1.0, 0, [960, 540, 1]);
  let s = lay(.05, sky(d, t)) + lay(.15, mesas(d, HZ - 10));
  let gr = ''; for (let k = -1; k <= 2; k++) gr += `<g transform="translate(${k * 2600},0)">${ground(HZ + 40, d, t, { lit })}</g>`;
  s += lay(1, gr + `<rect x="-1500" y="780" width="6000" height="120" fill="${mix('#4A4A52', '#16161c', 1 - lit)}"/>` + Array.from({ length: 40 }, (_, i) => `<rect x="${-800 + i * 140}" y="838" width="70" height="9" fill="#F0E4A8" opacity=".8"/>`).join(''));
  // outdoors "MIKE" brotando ao longo da estrada (boatos), um por vez
  [[300, 'MIKE ESTÁ AQUI'], [1100, 'VEJA MIKE'], [1900, 'O GALO SEM CABEÇA']].forEach(([x, tx], i) => {
    const p = easeOut(range(L, 1.5 + i * 3.5, 2.6 + i * 3.5));
    s += lay(.85, `<g transform="translate(${x + 200},${HZ + 70}) scale(1,${f1(p * 100) / 100})" opacity="${op(p)}"><rect x="-150" y="-300" width="12" height="300" fill="#4A3626"/><rect x="138" y="-300" width="12" height="300" fill="#4A3626"/><rect x="-250" y="-440" width="500" height="170" rx="10" fill="${mix('#F4EEDD', '#3a3a44', 1 - lit)}" stroke="#2A1C10" stroke-width="10"/><text x="0" y="-370" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="${tx.length > 12 ? 40 : 56}" letter-spacing="4" fill="#B3282D">${tx}</text>${chicken({ x: 0, y: -285, s: .12, tipo: 'L', cab: false, shadow: 0, v: 'preta' }).replace('translate(0,-285)', 'translate(0,-285)')}</g>`);
  });
  // Lloyd caminha sozinho, de mãos vazias
  s += lay(1, farmer({ x: lerp(1300, 700, easeInOut(L / 16)) + 600 * (1 - range(L, 0, 1)), y: 960, s: .72, flip: 1, ph: L * 3.4, walk: 1, rim: '#FFC27A', noAxe: 1 }));
  return s + FULL('#3A2008', .1) + VIG() + FULL('#000', 1 - range(L, 0, .6)) + FULL('#000', range(L, 15.4, 16));
}
/* ---------- 19. A EXPLICAÇÃO (500–526): raio-X ---------- */
function sXray(t) {
  const L = t - 500, X = 880, Y = 940, S = 1.05, P = (px, py) => [X + (px - 738) * S, Y + (py - 948) * S];
  const z1 = easeInOut(range(L, 3, 6)), z2 = easeInOut(range(L, 12, 15)), z3 = easeInOut(range(L, 19, 22));
  const camZ = lerp(1.0, 2.1, z1) - (z2 > 0 ? lerp(0, 1.1, z2) : 0) + .0, zv = L < 12 ? lerp(1.0, 2.2, z1) : L < 19 ? lerp(2.2, 1.0, z2) : lerp(1.0, 1.0, z3);
  const [nx, ny] = P(560, 330);
  setCam(lerp(lerp(900, nx, z1), 900, z2), lerp(lerp(560, ny, z1), 560, z2), zv, 0, [960, 540, 1]);
  let s = BIG('#04121E');
  let grid = ''; for (let x = -400; x < 2400; x += 60) grid += `<line x1="${x}" y1="-400" x2="${x}" y2="1600" stroke="#0E3346" stroke-width="2"/>`; for (let y = -400; y < 1600; y += 60) grid += `<line x1="-400" y1="${y}" x2="2400" y2="${y}" stroke="#0E3346" stroke-width="2"/>`;
  s += lay(.4, grid);
  const wk = range(L, 19, 22) * (1 - range(L, 24.4, 25.4));
  s += lay(1, `<g opacity=".95">${chicken({ x: X, y: Y, s: S, tipo: 'L', cab: false, v: 'xray', shadow: 0, legCol: '#5FD8F0', walk: wk, ph: L * 7 })}</g>`);
  let o = '';
  const V = [[541, 262], [538, 292], [536, 324], [540, 356], [548, 388], [560, 418], [576, 446], [596, 470]];
  V.forEach(([px, py], i) => { const [x, y] = P(px, py); o += `<rect x="${f1(x - 16)}" y="${f1(y - 11)}" width="32" height="22" rx="7" fill="#DFF8FF" opacity="${op(.75 * range(L, .6 + i * .12, 1.2 + i * .12))}"/>`; });
  const glow = .6 + .4 * Math.sin(t * 6), bs = range(L, 3.6, 5.2);
  const [bx, by] = P(541, 262), [ex, ey] = P(515, 288);
  o += `<ellipse cx="${f1(bx)}" cy="${f1(by - 4)}" rx="${f1(70 * bs)}" ry="${f1(70 * bs)}" fill="url(#gCyan)" opacity="${op(bs * glow)}"/><path d="M${f1(bx - 10)} ${f1(by - 14)} Q${f1(bx)} ${f1(by - 30)} ${f1(bx + 12)} ${f1(by - 14)} L${f1(bx + 8)} ${f1(by + 16)} L${f1(bx - 8)} ${f1(by + 16)}Z" fill="#7CFFC8" opacity="${op(bs)}"/>`;
  o += `<ellipse cx="${f1(ex + 30)}" cy="${f1(ey - 30)}" rx="14" ry="22" fill="#FFE2A8" opacity="${op(range(L, 5.4, 6.4) * .9)}"/>`; // a orelha que sobrou
  const cutK = easeInOut(range(L, 6.6, 8)); const [c1x, c1y] = P(470, 210), [c2x, c2y] = P(640, 226);
  if (cutK > 0) o += `<line x1="${f1(c1x)}" y1="${f1(c1y)}" x2="${f1(lerp(c1x, c2x, cutK))}" y2="${f1(lerp(c1y, c2y, cutK))}" stroke="#FF4A4A" stroke-width="7" stroke-dasharray="18 12" stroke-linecap="round"/>`;
  const jv = range(L, 8.4, 9.8), pts = [[556, 258], [560, 300], [566, 340], [574, 380], [586, 420], [604, 456]].map(p => P(...p));
  if (jv > 0) o += `<path d="M${pts.map(p => f1(p[0]) + ' ' + f1(p[1])).join(' L')}" stroke="#FF6A6A" stroke-width="9" fill="none" stroke-linecap="round" opacity="${op(jv)}" stroke-dasharray="${f1(400 * jv)} 400"/>`;
  const cl = easeOut(range(L, 10, 11.6)); const [kx, ky] = P(556, 262);
  if (cl > 0) o += `<circle cx="${f1(kx)}" cy="${f1(ky)}" r="${f1(lerp(70, 20, cl))}" fill="none" stroke="#FFB0A0" stroke-width="4" opacity="${op(1 - .4 * cl)}"/><circle cx="${f1(kx)}" cy="${f1(ky)}" r="${f1(16 * cl)}" fill="#C83A3A"/>` + Array.from({ length: 9 }, (_, i) => { const a = i * .7; return `<line x1="${f1(kx + Math.cos(a) * 18)}" y1="${f1(ky + Math.sin(a) * 18)}" x2="${f1(kx + Math.cos(a + 2.2) * 18)}" y2="${f1(ky + Math.sin(a + 2.2) * 18)}" stroke="#FF8A7A" stroke-width="3" opacity="${op(cl)}"/>`; }).join('');
  // tronco cerebral comanda coração e pulmões (linhas pulsando)
  const on2 = range(L, 12.4, 14), hb = Math.pow(Math.max(0, Math.sin(t * 7.5)), 8), [hx, hy] = P(600, 640), [l1x, l1y] = P(680, 560), br = .5 + .5 * Math.sin(t * 2.4);
  if (on2 > 0) {
    o += `<path d="M${f1(bx)} ${f1(by + 14)} Q${f1(bx + 20)} ${f1((by + hy) / 2)} ${f1(hx)} ${f1(hy - 30)}" stroke="#7CFFC8" stroke-width="5" fill="none" stroke-dasharray="14 12" stroke-dashoffset="${f1(-t * 90)}" opacity="${op(on2 * .9)}"/><path d="M${f1(bx)} ${f1(by + 14)} Q${f1(bx + 60)} ${f1(by + 120)} ${f1(l1x)} ${f1(l1y - 20)}" stroke="#7CFFC8" stroke-width="5" fill="none" stroke-dasharray="14 12" stroke-dashoffset="${f1(-t * 90)}" opacity="${op(on2 * .9)}"/>`;
    o += `<g transform="translate(${f1(hx)},${f1(hy)}) scale(${f1((1 + .16 * hb) * 100) / 100})" opacity="${op(on2)}"><path d="M0 26 C-50 -6 -40 -48 -12 -40 C-4 -38 0 -30 0 -26 C0 -30 4 -38 12 -40 C40 -48 50 -6 0 26Z" fill="#FF5A6A" opacity=".9"/></g>`;
    o += `<ellipse cx="${f1(l1x)}" cy="${f1(l1y)}" rx="${f1(42 + 14 * br)}" ry="${f1(60 + 18 * br)}" fill="#FFB8C8" opacity="${op(on2 * .55)}" stroke="#FFE0E8" stroke-width="3" transform="rotate(20 ${f1(l1x)} ${f1(l1y)})"/>`;
  }
  // órgão de equilíbrio da bacia: faz as pernas andarem
  const [px0, py0] = P(776, 786), lg = range(L, 18.4, 20);
  if (lg > 0) { const pu = .5 + .5 * Math.sin(t * 7); o += `<ellipse cx="${f1(px0)}" cy="${f1(py0)}" rx="${f1(64 * lg * (1 + .1 * pu))}" ry="${f1(52 * lg * (1 + .1 * pu))}" fill="url(#gCyan)" opacity="${op(lg * .95)}"/>` + [0, 1, 2].map(i => `<circle cx="${f1(px0)}" cy="${f1(py0)}" r="${f1(20 + ((t * 1.4 + i / 3) % 1) * 160)}" fill="none" stroke="#7CFFC8" stroke-width="4" opacity="${op((1 - ((t * 1.4 + i / 3) % 1)) * lg * .7)}"/>`).join(''); }
  s += lay(1, o);
  s += `<rect x="0" y="${f1((L * 500) % 1500 - 200)}" width="1920" height="70" fill="#5FE6FF" opacity=".07"/>`;
  return s + VIG() + GRAIN_FX(t) + FULL('#000', 1 - range(L, 0, .6)) + FULL('#fff', range(L, 25.4, 25.95) * .9);
}
/* ---------- 20. FRUITA, MAIO: a festa, a estátua e os 18 meses (526–540) ---------- */
function sFest(t) {
  const L = t - 526, d = .46, lit = 1, rg = rigFor(d, 1), z = easeInOut(range(L, 0, 13));
  setCam(960, lerp(640, 540, z), lerp(1.3, 1.0, z), 0, [960, 540, 1]);
  let s = lay(.05, sky(d, t)) + lay(.15, mesas(d, HZ - 10));
  s += lay(.4, `<rect x="-200" y="330" width="560" height="320" fill="#C9B79A"/><rect x="1560" y="280" width="600" height="370" fill="#B58A6A"/>${[0, 1, 2, 3].map(i => `<rect x="${-150 + i * 120}" y="400" width="70" height="90" fill="#9CC4E8"/>`).join('')}${[0, 1, 2, 3, 4].map(i => `<rect x="${1620 + i * 110}" y="360" width="70" height="100" fill="#9CC4E8"/>`).join('')}`);
  s += lay(.5, `<rect x="-800" y="640" width="4400" height="900" fill="#9A8A72"/>`);
  // faixa atravessando a rua + bandeirolas
  s += lay(.6, `<path d="M-100 80 Q960 130 2020 80" stroke="#3A2A1C" stroke-width="8" fill="none"/>` + Array.from({ length: 30 }, (_, i) => { const x = -100 + i * 70, yy = 80 + Math.sin(i / 29 * Math.PI) * 50; return `<path d="M${x} ${f1(yy)} L${x + 50} ${f1(yy)} L${x + 25} ${f1(yy + 64)}Z" fill="${['#B3282D', '#E8A33D', '#2E6B8A', '#F4EEDD'][i % 4]}"/>`; }).join('') + `<g transform="translate(960,215) rotate(0)"><rect x="-480" y="-70" width="960" height="130" rx="10" fill="#F4EEDD" stroke="#B3282D" stroke-width="8"/><text x="0" y="-8" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="800" font-size="58" letter-spacing="3" fill="#B3282D">MIKE THE HEADLESS CHICKEN DAY</text><text x="0" y="40" text-anchor="middle" font-family="'DejaVu Sans',sans-serif" font-weight="700" font-size="30" letter-spacing="8" fill="#2A3A5A">FRUITA · COLORADO</text></g>`);
  // estátua dourada no pedestal de pedra
  s += lay(1, `<rect x="-800" y="840" width="4400" height="700" fill="#B7A88A"/><rect x="-800" y="830" width="4400" height="14" fill="#8A7A5E"/><rect x="780" y="780" width="360" height="110" fill="#8E8A82"/><rect x="760" y="760" width="400" height="30" fill="#A8A398"/>` + chicken({ x: 960, y: 762, s: .6, tipo: 'L', cab: false, v: 'dourada', rig: rg, shadow: 0 }));
  // gente e corredores (5 km)
  let cr = ''; const cols = ['#B3282D', '#2E6B8A', '#E8A33D', '#3E7A4A', '#7A3E8A'];
  for (let i = 0; i < 14; i++) { const x = ((L * (130 + (i % 4) * 25) + i * 330) % 2800) - 450; cr += folk(x, 1000 + (i % 3) * 36, .82 + (i % 3) * .06, i % 2, L * 11 + i, 1, cols[i % 5]); }
  s += lay(1.1, cr);
  s += lay(1, Array.from({ length: 8 }, (_, i) => `<g transform="translate(${300 + i * 190},${f1(300 - ((L * 40 + i * 70) % 160))})"><ellipse rx="34" ry="42" fill="${cols[i % 5]}"/><line x1="0" y1="42" x2="0" y2="220" stroke="#fff" stroke-width="2" opacity=".6"/></g>`).join(''));
  const fin = range(L, 10.2, 11.6);
  return s + FULL('#3A2008', .08) + VIG() + (fin > 0 ? `<g opacity="${op(fin)}">${FULL('#000', .35)}${counter(L - 10.2, 548, true, 960, 540, 1.5)}</g>` : '') + FULL('#000', range(L, 13.2, 14));
}
FN.rumor = sRumor; FN.xray = sXray; FN.fest = sFest;
