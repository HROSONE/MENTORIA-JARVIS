// Gráficos 2D dos bichos e das armas deles: quadro dos 7, cova, quarto com o morcego, palma da mão, régua, anéis, mordida,
// toxina, nervo, antídoto, UTI, arpão do caracol, picada, moeda, pisão no peixe-pedra, espinhos, cerdas da lagarta,
// coagulação, carrapato crescendo, bactéria, remédio, canudo x lambida, vírus da raiva e trio de fotos.
import { W, H, COR, clamp, lerp, suave, sai, faixa, rnd, fundo, brilho, circulo, rret, texto, fluxo, foto, morcego, aguaViva, mancha, ondas, raiosDor } from './base.js';
import { relogioFace } from './g_corpo.js';

const vinheta = (c, a = 0.6) => { const g = c.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, W * 0.7); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${a})`); c.fillStyle = g; c.fillRect(0, 0, W, H); };

// ------------------------------------------------------------------ os 7 (o último escondido)
export const SETE = ['i:polvo_04', 'i:cone_14', 'seq:iru:200', 'i:pedra_03', 'i:lonlarva_08', 'i:carrapato_00', null];
export function sete(c, s) {
  const { lt, img } = s; fundo(c, lt);
  const z = 1 + 0.04 * lt; c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2);
  const cw = 228, ch = 380, gap = 26, x0 = (W - (7 * cw + 6 * gap)) / 2, y0 = (H - ch) / 2 - 10;
  for (let i = 0; i < 7; i++) {
    const k = sai(faixa(lt, 0.15 + i * 0.42, 0.55 + i * 0.42)); if (!k) continue;
    const x = x0 + i * (cw + gap), y = y0 + (1 - k) * 60;
    if (SETE[i]) foto(c, img(SETE[i]), x, y, cw, ch, { r: 22, zoom: 1.7, alfa: k });
    else {
      c.save(); c.globalAlpha = k; rret(c, x, y, cw, ch, 22); c.fillStyle = '#0a0a0f'; c.fill(); c.restore();
      const pis = 0.6 + 0.4 * Math.sin(lt * 7); c.save(); c.globalAlpha = k; brilho(c, `rgba(255,70,70,${pis})`, 4, () => rret(c, x, y, cw, ch, 22), 24);
      texto(c, '?', x + cw / 2, y + ch / 2, { tam: 170, cor: '#ff5050', brilhoCor: '#ff2020' }); c.restore();
    }
    c.save(); c.globalAlpha = k; texto(c, String(i + 1), x + cw / 2, y + ch + 46, { tam: 40, cor: i === 6 ? '#ff6060' : COR.azul }); c.restore();
  }
  c.restore(); vinheta(c, 0.5);
}

// ------------------------------------------------------------------ cova à noite
export function cova(c, s) {
  const { lt } = s; const z = 1 + 0.05 * lt; c.save(); c.translate(W / 2, H * 0.6); c.scale(z, z); c.translate(-W / 2, -H * 0.6);
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#05070d'); g.addColorStop(0.7, '#141b2b'); g.addColorStop(1, '#090c12'); c.fillStyle = g; c.fillRect(-100, -100, W + 200, H + 200);
  mancha(c, 1450, 220, 260, 'rgba(200,215,255,0.25)'); circulo(c, 1450, 220, 70); c.fillStyle = '#dfe6ff'; c.shadowColor = '#cfe0ff'; c.shadowBlur = 50; c.fill(); c.shadowBlur = 0;
  c.fillStyle = '#05060a'; c.beginPath(); c.moveTo(-100, 860); c.quadraticCurveTo(W / 2, 780, W + 100, 870); c.lineTo(W + 100, H + 100); c.lineTo(-100, H + 100); c.fill();
  c.fillStyle = '#0b0d14'; c.beginPath(); c.ellipse(W / 2, 880, 330, 70, 0, Math.PI, 0); c.fill();            // monte de terra
  c.fillStyle = '#1b2130'; rret(c, W / 2 - 120, 520, 240, 360, [120, 120, 6, 6]); c.fill();                   // lápide
  c.strokeStyle = 'rgba(150,170,210,0.35)'; c.lineWidth = 3; rret(c, W / 2 - 120, 520, 240, 360, [120, 120, 6, 6]); c.stroke();
  c.fillStyle = 'rgba(150,170,210,0.35)'; c.fillRect(W / 2 - 8, 590, 16, 130); c.fillRect(W / 2 - 50, 630, 100, 16);
  for (let i = 0; i < 40; i++) { const x = (i * 97) % W, h = 20 + (i * 37) % 40; c.fillStyle = '#04050a'; c.beginPath(); c.moveTo(x, 900); c.lineTo(x + 6, 900 - h); c.lineTo(x + 12, 900); c.fill(); }
  c.restore();
  const n = c.createLinearGradient(0, 760, 0, H); n.addColorStop(0, 'rgba(120,140,180,0)'); n.addColorStop(1, `rgba(120,140,180,${0.25 + 0.05 * Math.sin(lt * 2)})`); c.fillStyle = n; c.fillRect(0, 700, W, H);
  vinheta(c, 0.7);
}

// ------------------------------------------------------------------ quarto à noite com o morcego
export function quarto(c, s) {
  const { lt, p, a } = s, f = a.fase;
  const luz = f === 'espanta' ? sai(faixa(lt, 0.15, 0.4)) : 0;
  // câmera: geral do quarto; no corte aproxima do pé
  const zoom = f === 'corte' ? lerp(1.2, 2.3, sai(faixa(lt, 0, 1.2))) : f === 'pousa' ? lerp(1.05, 1.35, sai(p)) : 1.04 + 0.03 * p;
  const foco = f === 'corte' || f === 'pousa' ? [1430, 640] : [W / 2, H / 2];
  c.save(); c.translate(W / 2, H / 2); c.scale(zoom, zoom); c.translate(-lerp(W / 2, foco[0], (zoom - 1) / 1.3), -lerp(H / 2, foco[1], (zoom - 1) / 1.3));
  // parede e chão
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, `rgb(${lerp(14, 70, luz)},${lerp(20, 55, luz)},${lerp(38, 40, luz)})`); g.addColorStop(1, `rgb(${lerp(8, 40, luz)},${lerp(11, 30, luz)},${lerp(20, 24, luz)})`);
  c.fillStyle = g; c.fillRect(-200, -200, W + 400, H + 400);
  c.fillStyle = `rgb(${lerp(10, 50, luz)},${lerp(12, 38, luz)},${lerp(20, 28, luz)})`; c.fillRect(-200, 820, W + 400, 600);
  // janela com lua e cortina
  const jx = 260, jy = 180, jw = 380, jh = 420;
  const ceu = c.createLinearGradient(0, jy, 0, jy + jh); ceu.addColorStop(0, '#0a1630'); ceu.addColorStop(1, '#1d3560'); c.fillStyle = ceu; c.fillRect(jx, jy, jw, jh);
  circulo(c, jx + 260, jy + 110, 46); c.fillStyle = '#e8eeff'; c.shadowColor = '#cfe0ff'; c.shadowBlur = 40; c.fill(); c.shadowBlur = 0;
  c.strokeStyle = '#2a3346'; c.lineWidth = 14; c.strokeRect(jx, jy, jw, jh); c.beginPath(); c.moveTo(jx + jw / 2, jy); c.lineTo(jx + jw / 2, jy + jh); c.stroke();
  c.fillStyle = 'rgba(60,80,120,0.55)'; c.beginPath(); c.moveTo(jx + jw - 10, jy - 20); c.quadraticCurveTo(jx + jw + 40 + Math.sin(lt * 1.5) * 25, jy + jh / 2, jx + jw + 10, jy + jh + 40); c.lineTo(jx + jw + 90, jy + jh + 40); c.lineTo(jx + jw + 90, jy - 20); c.fill();
  // feixe de luar no chão
  c.fillStyle = `rgba(160,190,255,${0.07 * (1 - luz)})`; c.beginPath(); c.moveTo(jx, jy + jh); c.lineTo(jx + jw, jy + jh); c.lineTo(jx + jw + 520, 1000); c.lineTo(jx + 260, 1000); c.fill();
  // cama com a pessoa dormindo (cabeça à esquerda, pé descoberto à direita)
  const resp = Math.sin(lt * 1.6) * 6;
  c.fillStyle = '#2a2230'; c.fillRect(780, 640, 760, 120); c.fillStyle = '#1b1620'; c.fillRect(760, 560, 28, 330); c.fillRect(1530, 620, 24, 270);
  c.fillStyle = '#c9d2e6'; rret(c, 800, 590, 200, 70, 30); c.fill();                                 // travesseiro
  const acorda = f === 'espanta' ? sai(faixa(lt, 0.4, 1.2)) : 0;
  c.fillStyle = '#e2b593'; circulo(c, 880, 580 - acorda * 60, 48); c.fill();                          // cabeça
  c.fillStyle = '#3a2a22'; c.beginPath(); c.arc(870, 565 - acorda * 60, 50, Math.PI * 0.9, Math.PI * 2.05); c.fill();
  c.fillStyle = '#4b6fb0'; c.beginPath(); c.moveTo(920, 640 - acorda * 40); c.quadraticCurveTo(1150, 560 + resp - acorda * 30, 1400, 610 + resp); c.lineTo(1440, 650); c.lineTo(920, 660); c.fill();   // cobertor
  c.fillStyle = '#e2b593'; c.beginPath(); c.ellipse(1460, 632, 40, 24, -0.25, 0, Math.PI * 2); c.fill();   // pé de fora
  // abajur
  c.fillStyle = '#20202a'; c.fillRect(640, 600, 90, 290); c.fillStyle = luz ? '#ffe9b0' : '#3b3b48'; c.beginPath(); c.moveTo(650, 520); c.lineTo(720, 520); c.lineTo(745, 600); c.lineTo(625, 600); c.fill();
  if (luz) mancha(c, 685, 560, 700, 'rgba(255,220,150,0.55)', luz);
  // morcego
  let bx, by, esc = 1.1, pousado = 0, bat = lt * 22;
  const pe = [1462, 606];
  if (f === 'dorme') { bx = jx + 120 + Math.sin(lt * 0.9) * 60; by = jy + 220 + Math.sin(lt * 1.7) * 30; esc = 0.55; }
  else if (f === 'entra') { const u = suave(p); bx = lerp(jx + 120, 1250, u); by = lerp(jy + 200, 420, u) + Math.sin(u * 9) * 40; esc = lerp(0.6, 1.1, u); }
  else if (f === 'pousa') { const u = sai(faixa(lt, 0, 0.9)); bx = lerp(1250, pe[0] + 10, u); by = lerp(420, pe[1] - 22, u); pousado = u; }
  else if (f === 'corte') { bx = pe[0] + 10; by = pe[1] - 22; pousado = 1; }
  else if (f === 'voa') { bx = 1100 + Math.cos(lt * 1.3) * 380; by = 360 + Math.sin(lt * 2.6) * 120; }
  else if (f === 'espanta') { const u = suave(faixa(lt, 0.3, 1.6)); bx = lerp(1100, jx + 100, u); by = lerp(380, jy + 160, u) - Math.sin(u * 3.14) * 120; esc = lerp(1.1, 0.5, u); }
  morcego(c, bx, by, esc, bat, { pousado });
  if (f === 'corte') {
    const k = faixa(lt, 0.6, 1.0); if (k) { c.save(); c.fillStyle = '#c8101c'; c.shadowColor = '#ff2030'; c.shadowBlur = 12; c.beginPath(); c.ellipse(pe[0] - 4, pe[1] + 8, 5, 3 + 6 * k, 0, 0, Math.PI * 2); c.fill();
      const gk = faixa(lt, 1.0, 2.0); if (gk) { c.beginPath(); c.moveTo(pe[0] - 7, pe[1] + 10); c.lineTo(pe[0] - 1, pe[1] + 10); c.lineTo(pe[0] - 3, pe[1] + 10 + 30 * gk); c.closePath(); c.fill(); } c.restore(); }
  }
  c.restore();
  if (!luz) { c.fillStyle = 'rgba(10,20,60,0.22)'; c.fillRect(0, 0, W, H); }
  vinheta(c, 0.65);
}

// ------------------------------------------------------------------ cabe na palma da mão
function mao(c, x, y, esc) {
  c.save(); c.translate(x, y); c.scale(esc, esc); c.beginPath();
  c.roundRect(-150, -120, 300, 330, 120);
  const dedos = [[-128, -120, 52, 210, -0.12], [-62, -150, 54, 250, -0.03], [4, -160, 54, 262, 0.02], [70, -140, 52, 236, 0.09]];
  for (const [dx, dy, w, h, r] of dedos) { c.save(); c.translate(dx + w / 2, dy + 40); c.rotate(r); c.roundRect(-w / 2, -h + 40, w, h, w / 2); c.restore(); }
  c.restore();
  c.save(); c.translate(x, y); c.scale(esc, esc); for (const [dx, dy, w, h, r] of dedos) { c.save(); c.translate(dx + w / 2, dy + 40); c.rotate(r); c.roundRect(-w / 2, -h + 40, w, h, w / 2); c.restore(); }
  c.translate(-150, 40); c.rotate(-0.7); c.roundRect(-40, -30, 80, 200, 40); c.restore();     // polegar
}
export function palma(c, s) {
  const { lt, a, img } = s; fundo(c, lt);
  const z = 1 + 0.06 * lt; c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2);
  c.save(); mao(c, W / 2, 620, 1.45); c.fillStyle = 'rgba(242,198,168,0.22)'; c.fill(); c.restore();
  c.save(); mao(c, W / 2, 620, 1.45); c.strokeStyle = COR.azul; c.lineWidth = 4; c.shadowColor = COR.azul; c.shadowBlur = 18; c.stroke(); c.restore();
  // o polvo no meio da palma
  const im = img(a.f); if (im) { c.save(); c.beginPath(); c.ellipse(W / 2, 640, 230, 175, -0.1, 0, Math.PI * 2); c.clip(); c.drawImage(im, im.width * 0.12, im.height * 0.05, im.width * 0.8, im.height * 0.9, W / 2 - 300, 640 - 230, 600, 460); c.restore();
    brilho(c, '#4aa8ff', 4, () => { c.beginPath(); c.ellipse(W / 2, 640, 230, 175, -0.1, 0, Math.PI * 2); }, 20); }
  c.restore(); vinheta(c, 0.5);
}

// ------------------------------------------------------------------ régua de tamanho
export function regua(c, s) {
  const { lt, a, img } = s; fundo(c, lt);
  const fx = 360, fy = 80, fw = 1200, fh = 560;
  foto(c, img(a.f), fx, fy, fw, fh, { zoom: 1 + 0.05 * lt, alfa: sai(faixa(lt, 0, 0.35)) });
  const x0 = 260, x1 = W - 260, y = 820, tot = a.tot, px = (x1 - x0) / tot, k = sai(faixa(lt, 0.2, 0.9));
  c.save(); rret(c, x0 - 30, y - 70, (x1 - x0 + 60) * k, 150, 14); c.fillStyle = 'rgba(255,240,200,0.10)'; c.fill(); c.restore();
  const passo = tot <= 12 ? 1 : 5;
  for (let i = 0; i <= tot; i++) {
    const x = x0 + i * px; if (x > x0 + (x1 - x0) * k + 1) break; const grande = i % passo === 0;
    brilho(c, COR.branco, grande ? 4 : 2, () => { c.beginPath(); c.moveTo(x, y - 60); c.lineTo(x, y - (grande ? 12 : 34)); }, 0);
    if (grande) texto(c, String(i), x, y + 22, { tam: 30, cor: 'rgba(234,246,255,0.8)' });
  }
  const kb = sai(faixa(lt, 0.8, 1.6)), xa = x0 + a.mn * px, xb = x0 + lerp(a.mn, a.mx, kb) * px;
  if (kb > 0) {
    c.save(); rret(c, xa, y - 60, Math.max(4, xb - xa), 48, 8); c.fillStyle = 'rgba(255,77,77,0.55)'; c.shadowColor = COR.verm; c.shadowBlur = 24; c.fill(); c.restore();
    for (const [xx, v] of [[xa, a.mn], [xb, a.mx]]) { brilho(c, COR.verm, 5, () => { c.beginPath(); c.moveTo(xx, y - 90); c.lineTo(xx, y - 10); }, 14); }
    texto(c, `${a.mn}`, xa, y - 118, { tam: 52, cor: '#fff', brilhoCor: COR.verm });
    if (kb > 0.95) texto(c, `${a.mx} cm`, xb + 30, y - 118, { tam: 52, cor: '#fff', brilhoCor: COR.verm });
  }
}

// ------------------------------------------------------------------ anéis azuis acendendo
export function aneis(c, s) {
  const { lt, p, a, img } = s; const im = img(a.f), mk = img(a.f + '#aneis'); if (!im) return;
  const z = 1.0 + 0.16 * p, sw = im.width / z, sh = im.height / z, sx = (im.width - sw) * 0.55, sy = (im.height - sh) * 0.5;
  c.drawImage(im, sx, sy, sw, sh, 0, 0, W, H);
  c.fillStyle = `rgba(0,10,25,${0.25 + 0.2 * p})`; c.fillRect(0, 0, W, H);
  if (mk) {
    const pul = (0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(lt * 7), 2)) * sai(faixa(lt, 0.3, 1.5));
    c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = pul;
    c.filter = 'blur(14px)'; c.drawImage(mk, sx, sy, sw, sh, 0, 0, W, H); c.filter = 'blur(4px)'; c.drawImage(mk, sx, sy, sw, sh, 0, 0, W, H);
    c.filter = 'none'; c.drawImage(mk, sx, sy, sw, sh, 0, 0, W, H); c.drawImage(mk, sx, sy, sw, sh, 0, 0, W, H); c.restore();
  }
  vinheta(c, 0.5);
}

// ------------------------------------------------------------------ mordida no dedo
export function mordida(c, s) {
  const { lt } = s; fundo(c, lt, { verm: 1 });
  const k = sai(faixa(lt, 0, 0.5)), fx = lerp(1700, 1080, k);
  // dedo vindo da direita (ponta arredondada com unha)
  c.save(); const dg = c.createLinearGradient(0, 460, 0, 650); dg.addColorStop(0, '#f2c6a6'); dg.addColorStop(0.5, '#e0a882'); dg.addColorStop(1, '#a8714f'); c.fillStyle = dg;
  c.beginPath(); c.moveTo(fx + 90, 468); c.lineTo(fx + 1000, 450); c.lineTo(fx + 1000, 660); c.lineTo(fx + 90, 640); c.bezierCurveTo(fx - 10, 640, fx - 10, 468, fx + 90, 468); c.fill();
  c.fillStyle = 'rgba(255,232,222,0.9)'; c.beginPath(); c.moveTo(fx + 40, 490); c.bezierCurveTo(fx + 20, 500, fx + 20, 560, fx + 50, 570); c.lineTo(fx + 170, 566); c.bezierCurveTo(fx + 180, 540, fx + 180, 505, fx + 170, 492); c.closePath(); c.fill();
  c.strokeStyle = 'rgba(120,70,45,0.4)'; c.lineWidth = 3; for (const dx of [330, 360, 640, 668]) { c.beginPath(); c.moveTo(fx + dx, 480); c.quadraticCurveTo(fx + dx - 10, 555, fx + dx, 630); c.stroke(); }
  c.restore();
  // bico do polvo (dois ganchos escuros) e o manto atrás
  const mord = faixa(lt, 0.45, 0.6), ab = lerp(0.5, 0.05, mord);
  mancha(c, 820, 560, 320, 'rgba(120,90,60,0.8)'); c.save(); c.fillStyle = '#2a1a12';
  c.save(); c.translate(1000, 555); c.rotate(-ab); c.beginPath(); c.moveTo(-90, -20); c.quadraticCurveTo(40, -110, 110, 0); c.quadraticCurveTo(30, -30, -80, 20); c.fill(); c.restore();
  c.save(); c.translate(1000, 565); c.rotate(ab); c.beginPath(); c.moveTo(-90, 20); c.quadraticCurveTo(30, 90, 95, 10); c.quadraticCurveTo(20, 30, -80, -10); c.fill(); c.restore(); c.restore();
  for (let i = 0; i < 7; i++) brilho(c, '#3d7dff', 5, () => circulo(c, 700 + (i % 4) * 70, 470 + Math.floor(i / 4) * 150 + Math.sin(i) * 20, 22), 14);
  if (mord > 0.9) { const kk = faixa(lt, 0.6, 1.8); mancha(c, 1110, 555, 60 + 200 * kk, 'rgba(183,123,255,0.9)', 1); fluxo(c, 30, lt, COR.roxo, (u, r) => [1110 + u * 600 * r, 555 + (r - 0.5) * 120 * u], { vel: 0.8, tam: 6, seed: 4 }); }
  if (lt > 0.58 && lt < 0.68) { c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(0, 0, W, H); }
}

// ------------------------------------------------------------------ toxina (frasco roxo) e "igual ao baiacu"
export function tetro(c, s) {
  const { lt } = s; fundo(c, lt);
  const x = W / 2, y = 560;
  c.save(); c.beginPath(); c.moveTo(x - 60, y - 280); c.lineTo(x - 60, y - 120); c.lineTo(x - 200, y + 200); c.quadraticCurveTo(x - 210, y + 260, x - 150, y + 260); c.lineTo(x + 150, y + 260); c.quadraticCurveTo(x + 210, y + 260, x + 200, y + 200); c.lineTo(x + 60, y - 120); c.lineTo(x + 60, y - 280); c.closePath();
  c.save(); c.clip(); const g = c.createLinearGradient(0, y - 40, 0, y + 260); g.addColorStop(0, 'rgba(200,140,255,0.9)'); g.addColorStop(1, 'rgba(120,40,220,0.95)'); c.fillStyle = g;
  c.beginPath(); c.moveTo(x - 300, y + 20 + Math.sin(lt * 3) * 8); for (let i = 0; i <= 60; i++) c.lineTo(x - 300 + i * 10, y + 20 + Math.sin(lt * 3 + i * 0.3) * 8); c.lineTo(x + 300, y + 300); c.lineTo(x - 300, y + 300); c.fill();
  fluxo(c, 18, lt, 'rgba(240,220,255,0.9)', (u, r) => [x + (r - 0.5) * 300 * (1 - u * 0.5), lerp(y + 240, y + 20, u)], { vel: 0.6, tam: 5, seed: 2 }); c.restore();
  c.restore(); brilho(c, 'rgba(230,240,255,0.9)', 4, () => { c.beginPath(); c.moveTo(x - 60, y - 280); c.lineTo(x - 60, y - 120); c.lineTo(x - 200, y + 200); c.quadraticCurveTo(x - 210, y + 260, x - 150, y + 260); c.lineTo(x + 150, y + 260); c.quadraticCurveTo(x + 210, y + 260, x + 200, y + 200); c.lineTo(x + 60, y - 120); c.lineTo(x + 60, y - 280); }, 16);
  mancha(c, x, y + 150, 380, 'rgba(183,123,255,0.6)', 0.6 + 0.2 * Math.sin(lt * 4));
  fluxo(c, 26, lt, COR.roxo, (u, r) => [x + (r - 0.5) * 120 + Math.sin(u * 8 + r * 9) * 60 * u, lerp(y - 280, y - 520, u)], { vel: 0.5, tam: 7, seed: 8 });
}
export function igual(c, s) {
  const { lt, a, img } = s; fundo(c, lt);
  const k1 = sai(faixa(lt, 0, 0.4)), k2 = sai(faixa(lt, 0.45, 0.85));
  const R = 300, xa = W / 2 - 480, xb = W / 2 + 480, y = H / 2;
  for (const [x, ref, k] of [[xa, a.a, k1], [xb, a.b, k2]]) { if (!k) continue; const im = img(ref);
    c.save(); c.globalAlpha = k; c.beginPath(); c.arc(x, y, R * (0.8 + 0.2 * k), 0, 7); c.clip(); if (im) c.drawImage(im, im.width * 0.2, 0, im.width * 0.6, im.height, x - R * 1.2, y - R, R * 2.4, R * 2); c.restore();
    c.save(); c.globalAlpha = k; brilho(c, COR.roxo, 6, () => circulo(c, x, y, R * (0.8 + 0.2 * k)), 26); c.restore(); }
  const k3 = sai(faixa(lt, 0.9, 1.3)); if (k3) {
    c.save(); c.globalAlpha = k3; brilho(c, COR.roxo, 22, () => { c.beginPath(); c.moveTo(W / 2 - 70, y - 30); c.lineTo(W / 2 + 70, y - 30); c.moveTo(W / 2 - 70, y + 30); c.lineTo(W / 2 + 70, y + 30); }, 26); c.restore();
    fluxo(c, 30, lt, COR.roxo, (u, r) => [lerp(xa + R, xb - R, u), y + Math.sin(u * 9 + r * 6) * 90], { vel: 0.7, tam: 6, seed: 3, alfa: k3 });
  }
}

// ------------------------------------------------------------------ nervo -> músculo (bloqueio / junção)
export function nervo(c, s) {
  const { lt, p, a } = s; fundo(c, lt);
  if (a.modo === 'juncao') return juncao(c, s);
  const y = 520, xn = 300, xm = 1500, bloq = suave(faixa(p, 0.3, 0.6)), xb = lerp(xn, xm, 0.55);
  // célula nervosa
  c.save(); circulo(c, xn, y, 80); c.fillStyle = 'rgba(255,220,120,0.25)'; c.fill(); c.restore(); brilho(c, COR.amar, 4, () => circulo(c, xn, y, 80), 16);
  for (let i = 0; i < 7; i++) { const an = Math.PI * (0.6 + i * 0.13); brilho(c, COR.amar, 3, () => { c.beginPath(); c.moveTo(xn + Math.cos(an) * 80, y + Math.sin(an) * 80); c.quadraticCurveTo(xn + Math.cos(an) * 150, y + Math.sin(an) * 150 + 20, xn + Math.cos(an + 0.2) * 210, y + Math.sin(an + 0.2) * 200); }, 10); }
  brilho(c, COR.amar, 10, () => { c.beginPath(); c.moveTo(xn + 80, y); c.bezierCurveTo(700, y - 60, 1000, y + 60, xm - 120, y); }, 14);
  // músculo (fibras listradas) que contrai com o sinal
  const pulsos = [0, 0.33, 0.66], ax = u => lerp(xn + 80, xm - 120, u), ay = u => y + Math.sin(u * Math.PI * 2) * -40 * (1 - Math.abs(u - 0.5));
  let contr = 0;
  for (const off of pulsos) {
    const u = (lt * 0.7 + off) % 1, xx = ax(u);
    const passa = bloq < 0.5 || xx < xb - 20;
    if (passa) { mancha(c, xx, ay(u), 50, 'rgba(255,240,170,1)', 1); if (u > 0.92) contr = Math.max(contr, 1 - (u - 0.92) / 0.08 * 0); }
    else if (xx < xb + 40) { mancha(c, xb - 20, ay(0.55), 70 * (1 - (xx - xb + 20) / 60), 'rgba(255,240,170,1)', 0.6); }
  }
  const sq = (1 - bloq) * (0.5 + 0.5 * Math.sin(lt * 4.4)) * 0.12;
  c.save(); c.translate(xm + 150, y); c.scale(1 - sq, 1 + sq * 0.6);
  rret(c, -150, -200, 300, 400, 90); c.fillStyle = bloq > 0.6 ? 'rgba(150,110,120,0.6)' : 'rgba(220,70,80,0.65)'; c.fill();
  c.strokeStyle = 'rgba(255,190,190,0.6)'; c.lineWidth = 3; for (let i = -130; i <= 130; i += 26) { c.beginPath(); c.moveTo(i, -180); c.lineTo(i, 180); c.stroke(); }
  c.restore();
  // toxina grudando no nervo
  if (bloq > 0) { const r = rnd(5); c.save(); for (let i = 0; i < 40; i++) { const u = 0.5 + r() * 0.12, x = ax(u) + (r() - 0.5) * 30, yy = ay(u) + (r() - 0.5) * 40; const k = faixa(bloq, r() * 0.5, r() * 0.5 + 0.5);
      c.fillStyle = COR.roxo; c.shadowColor = COR.roxo; c.shadowBlur = 14; circulo(c, lerp(x, x + (r() - 0.5) * 400, 1 - k), lerp(yy, yy - 300 + r() * 600, 1 - k), 7); c.fill(); } c.restore(); }
}
function juncao(c, s) {
  const { lt, p } = s, bloq = suave(faixa(p, 0.35, 0.65));
  // terminal do nervo (em cima) e músculo (embaixo)
  c.save(); c.beginPath(); c.moveTo(W / 2 - 60, 0); c.lineTo(W / 2 - 60, 220); c.bezierCurveTo(W / 2 - 360, 260, W / 2 - 360, 470, W / 2, 470); c.bezierCurveTo(W / 2 + 360, 470, W / 2 + 360, 260, W / 2 + 60, 220); c.lineTo(W / 2 + 60, 0); c.closePath();
  c.fillStyle = 'rgba(255,220,120,0.18)'; c.fill(); c.restore();
  brilho(c, COR.amar, 5, () => { c.beginPath(); c.moveTo(W / 2 - 60, 0); c.lineTo(W / 2 - 60, 220); c.bezierCurveTo(W / 2 - 360, 260, W / 2 - 360, 470, W / 2, 470); c.bezierCurveTo(W / 2 + 360, 470, W / 2 + 360, 260, W / 2 + 60, 220); c.lineTo(W / 2 + 60, 0); }, 16);
  for (let i = 0; i < 9; i++) { const x = W / 2 - 200 + i * 50, y = 380 + Math.sin(i * 2.1) * 30; brilho(c, COR.amar, 3, () => circulo(c, x, y, 20), 8); }
  c.save(); rret(c, 160, 620, W - 320, 420, 40); c.fillStyle = 'rgba(220,70,80,0.45)'; c.fill(); c.restore();
  brilho(c, '#ff8a8a', 4, () => rret(c, 160, 620, W - 320, 420, 40), 14);
  // receptores
  for (let i = 0; i < 12; i++) { const x = W / 2 - 330 + i * 60; brilho(c, bloq > 0.5 && i % 2 === 0 ? COR.roxo : '#7dffcf', 4, () => { c.beginPath(); c.moveTo(x - 14, 640); c.lineTo(x - 14, 610); c.lineTo(x + 14, 610); c.lineTo(x + 14, 640); }, 10); }
  // mensageiros atravessando o espaço; com a toxina eles param no meio
  const r = rnd(9); c.save(); c.shadowBlur = 10;
  for (let i = 0; i < 40; i++) { const u = (r() + lt * 0.8) % 1, x = W / 2 - 330 + r() * 660, ym = bloq > 0.5 ? lerp(480, 560, Math.min(u, 0.6)) : lerp(480, 610, u);
    c.fillStyle = c.shadowColor = '#7dffcf'; c.globalAlpha = 1 - (bloq > 0.5 ? u * 0.8 : 0); circulo(c, x, ym, 6); c.fill(); }
  c.restore();
  if (bloq) { const r2 = rnd(3); for (let i = 0; i < 30; i++) { const cores = ['#b77bff', '#ff6bd6', '#6bc4ff', '#ffd166']; const x = W / 2 - 340 + r2() * 680, y = lerp(-50, 596, sai(faixa(bloq, r2() * 0.4, r2() * 0.4 + 0.6)));
      c.save(); c.fillStyle = c.shadowColor = cores[i % 4]; c.shadowBlur = 14; circulo(c, x, y, 9); c.fill(); c.restore(); } }
  const contr = (1 - bloq) * (0.5 + 0.5 * Math.sin(lt * 5));
  for (let i = 0; i < 7; i++) brilho(c, `rgba(255,170,170,${0.35 + 0.4 * contr})`, 3, () => { c.beginPath(); const y = 700 + i * 45; c.moveTo(200, y); for (let x = 200; x <= W - 200; x += 40) c.lineTo(x, y + Math.sin(x * 0.02 + lt * 4) * 10 * contr); }, 6);
}

// ------------------------------------------------------------------ antídoto (não existe / existe)
export function antidoto(c, s) {
  const { lt, a } = s, tem = !!a.tem; fundo(c, lt);
  const x = W / 2, y = 560, cor = tem ? COR.verde : COR.azul;
  c.save(); rret(c, x - 140, y - 200, 280, 420, 40); c.fillStyle = tem ? 'rgba(109,255,160,0.10)' : 'rgba(127,208,255,0.06)'; c.fill(); c.restore();
  brilho(c, cor, 5, () => rret(c, x - 140, y - 200, 280, 420, 40), 20);
  c.save(); rret(c, x - 90, y - 290, 180, 90, 16); c.fillStyle = 'rgba(200,210,220,0.3)'; c.fill(); c.restore(); brilho(c, COR.branco, 3, () => rret(c, x - 90, y - 290, 180, 90, 16), 8);
  const nivel = tem ? 0.75 : 0.0; if (nivel) { c.save(); rret(c, x - 120, y + 200 - 380 * nivel, 240, 380 * nivel, 30); c.fillStyle = 'rgba(109,255,160,0.55)'; c.shadowColor = COR.verde; c.shadowBlur = 30; c.fill(); c.restore(); }
  brilho(c, cor, 4, () => { c.beginPath(); c.moveTo(x - 50, y - 20); c.lineTo(x + 50, y - 20); c.moveTo(x, y - 70); c.lineTo(x, y + 30); }, 14);    // cruz de remédio
  const k = sai(faixa(lt, 0.4, 1.0));
  if (!tem && k) brilho(c, COR.verm, 26, () => { c.beginPath(); const r = 330; c.moveTo(x - r, y - r); c.lineTo(lerp(x - r, x + r, k), lerp(y - r, y + r, k)); if (k > 0.5) { const k2 = (k - 0.5) * 2; c.moveTo(x + r, y - r); c.lineTo(lerp(x + r, x - r, k2), lerp(y - r, y + r, k2)); } }, 30);
  if (tem && k) { brilho(c, COR.verde, 22, () => { c.beginPath(); c.moveTo(x + 240, y + 40); c.lineTo(x + 320, y + 130); c.lineTo(lerp(x + 320, x + 500, k), lerp(y + 130, y - 120, k)); }, 26); ondas(c, x, y, lt, COR.verde, { n: 2, r0: 260, r1: 480 }); }
}

// ------------------------------------------------------------------ UTI: monitor e respirador
export function uti(c, s) {
  const { lt } = s; fundo(c, lt);
  const mx = 220, my = 170, mw = 900, mh = 600;
  rret(c, mx, my, mw, mh, 30); c.fillStyle = 'rgba(0,10,15,0.85)'; c.fill(); brilho(c, COR.azul, 4, () => rret(c, mx, my, mw, mh, 30));
  const linha = (y0, amp, cor, f) => brilho(c, cor, 4, () => { c.beginPath(); for (let i = 0; i <= mw - 80; i += 3) { const v = f(lt - (mw - 80 - i) / (mw - 80) * 3); const yy = y0 - v * amp; i ? c.lineTo(mx + 40 + i, yy) : c.moveTo(mx + 40, yy); } }, 12);
  linha(my + 150, 90, COR.verde, tt => { const b = tt * 80 / 60; return [0.1, 0, -0.2, 1, -0.3, 0, 0.2, 0][Math.floor(((b % 1) + 1) % 1 * 8)] || 0; });
  linha(my + 330, 60, '#6bc4ff', tt => Math.max(0, Math.sin(tt * 2 * Math.PI * 80 / 60)) ** 2);
  linha(my + 500, 70, COR.amar, tt => 0.5 + 0.5 * Math.sin(tt * 2 * Math.PI * 0.3));
  // respirador (fole sobe e desce)
  const rx = 1420, ry = 560, sopro = 0.5 + 0.5 * Math.sin(lt * 2 * Math.PI * 0.3);
  rret(c, rx - 180, ry - 330, 360, 640, 30); c.fillStyle = 'rgba(20,40,60,0.8)'; c.fill(); brilho(c, COR.azul, 4, () => rret(c, rx - 180, ry - 330, 360, 640, 30));
  const fh = lerp(120, 260, sopro); c.save(); c.translate(rx, ry + 200);
  for (let i = 0; i < 6; i++) { const yy = -i * fh / 6; brilho(c, COR.branco, 4, () => { c.beginPath(); c.moveTo(-110, yy); c.lineTo(-90, yy - fh / 12); c.lineTo(90, yy - fh / 12); c.lineTo(110, yy); }, 8); } c.restore();
  brilho(c, '#9fdcff', 10, () => { c.beginPath(); c.moveTo(rx, ry - 330); c.bezierCurveTo(rx, ry - 450, rx + 260, ry - 420, rx + 320, ry - 300); }, 12);
  fluxo(c, 10, lt, 'rgba(200,240,255,0.9)', u => [lerp(rx, rx + 320, u), ry - 330 - Math.sin(u * Math.PI) * 110], { vel: 0.6, tam: 6 });
}

// ------------------------------------------------------------------ caracol-cone: dente-arpão, tromba, disparo e veneno
function caracol(c, x, y, esc) {
  c.save(); c.translate(x, y); c.scale(esc, esc);
  c.beginPath(); c.moveTo(-260, -20); c.quadraticCurveTo(-200, -110, 40, -90); c.lineTo(230, -30); c.quadraticCurveTo(250, 0, 230, 20); c.lineTo(40, 70); c.quadraticCurveTo(-200, 80, -260, -20); c.closePath();
  const g = c.createLinearGradient(-260, -100, 240, 60); g.addColorStop(0, '#e8c9a0'); g.addColorStop(1, '#a8623a'); c.fillStyle = g; c.fill();
  c.save(); c.clip(); const r = rnd(4); c.fillStyle = '#6b3a22'; for (let i = 0; i < 40; i++) { c.beginPath(); c.ellipse(-240 + r() * 470, -90 + r() * 160, 10 + r() * 26, 6 + r() * 14, r() * 3, 0, 7); c.fill(); } c.restore();
  c.strokeStyle = 'rgba(255,255,255,0.4)'; c.lineWidth = 3; c.stroke();
  c.restore();
}
function peixinho(c, x, y, esc, t, morto = 0) {
  c.save(); c.translate(x, y); c.rotate(morto * 0.9); c.scale(esc, esc);
  c.fillStyle = morto > 0.5 ? '#c9b26a' : '#ffd36a'; c.beginPath(); c.ellipse(0, 0, 60, 28, 0, 0, 7); c.fill();
  c.beginPath(); const ab = Math.sin(t * 12) * 18 * (1 - morto); c.moveTo(50, 0); c.lineTo(95, -24 + ab); c.lineTo(95, 24 + ab); c.fill();
  c.fillStyle = '#123'; circulo(c, -32, -6, 6); c.fill(); c.restore();
}
export function arpao(c, s) {
  const { lt, p, a } = s, f = a.fase;
  // fundo do mar
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0b3a5c'); g.addColorStop(0.75, '#071e33'); g.addColorStop(1, '#3a3020'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.fillStyle = '#5a4a32'; c.beginPath(); c.moveTo(0, 900); for (let x = 0; x <= W; x += 60) c.lineTo(x, 900 + Math.sin(x * 0.01) * 14); c.lineTo(W, H); c.lineTo(0, H); c.fill();
  fluxo(c, 40, lt, 'rgba(180,220,255,0.35)', (u, r) => [r * W, lerp(H, 0, u)], { vel: 0.08, tam: 2.5, seed: 1 });
  if (f === 'dente') {
    // o dente-arpão de perto, com farpas e canal de veneno
    const rot = Math.sin(lt * 0.8) * 0.08 - 0.12; c.save(); c.translate(W / 2, H / 2); c.rotate(rot);
    c.beginPath(); c.moveTo(-620, -26); c.lineTo(420, -22); c.lineTo(470, -70); c.lineTo(500, -20); c.lineTo(640, 0); c.lineTo(500, 20); c.lineTo(470, 70); c.lineTo(420, 22); c.lineTo(-620, 26); c.closePath();
    c.fillStyle = 'rgba(235,240,245,0.92)'; c.shadowColor = '#cfe9ff'; c.shadowBlur = 30; c.fill(); c.shadowBlur = 0;
    c.fillStyle = 'rgba(183,123,255,0.85)'; c.fillRect(-600, -6, 1060, 12); fluxo(c, 16, lt, '#e7cfff', u => [lerp(-600, 460, u), 0], { vel: 0.6, tam: 6 });
    c.restore(); return;
  }
  const cx = 520, cy = 800; caracol(c, cx, cy, 1.4);
  // tromba sai da ponta e se estica até o peixe
  const pontaX = cx + 320, pontaY = cy - 30, alvoX = 1380, alvoY = 520;
  const ext = f === 'tromba' ? sai(faixa(lt, 0.3, 3.2)) * 0.82 : 0.82;
  const tx = lerp(pontaX, alvoX - 70, ext), ty = lerp(pontaY, alvoY + 20, ext);
  brilho(c, '#ff9fb8', 26, () => { c.beginPath(); c.moveTo(pontaX, pontaY); c.quadraticCurveTo(lerp(pontaX, tx, 0.5), pontaY - 120 * ext, tx, ty); }, 10);
  brilho(c, '#ffc7d6', 12, () => { c.beginPath(); c.moveTo(pontaX, pontaY); c.quadraticCurveTo(lerp(pontaX, tx, 0.5), pontaY - 120 * ext, tx, ty); }, 0);
  let fx = alvoX + Math.sin(lt * 1.3) * 30, fy = alvoY + Math.sin(lt * 2) * 15, morto = 0;
  if (f === 'disparo') { const k = sai(faixa(lt, 0.15, 0.35)); brilho(c, '#fff', 6, () => { c.beginPath(); c.moveTo(tx, ty); c.lineTo(lerp(tx, fx - 40, k), lerp(ty, fy, k)); }, 16); if (k >= 1) { mancha(c, fx - 40, fy, 140, 'rgba(255,255,255,0.9)', 1 - faixa(lt, 0.35, 0.8)); } }
  if (f === 'veneno') {
    morto = sai(faixa(lt, 0.3, 1.4)); const puxa = sai(faixa(lt, 1.0, 2.0)); fx = lerp(fx, tx + 60, puxa); fy = lerp(fy, ty, puxa);
    brilho(c, '#fff', 4, () => { c.beginPath(); c.moveTo(tx, ty); c.lineTo(fx - 40, fy); }, 12);
    const cores = ['#b77bff', '#ff6bd6', '#6bc4ff', '#ffd166', '#7dffcf'];
    cores.forEach((cor, i) => fluxo(c, 6, lt, cor, u => [lerp(tx, fx, u), lerp(ty, fy, u) + Math.sin(u * 10 + i) * 14], { vel: 1, tam: 7, seed: 10 + i }));
    mancha(c, fx, fy, 120, 'rgba(183,123,255,0.8)', morto);
  }
  peixinho(c, fx, fy, 1.3, lt, morto);
}

// ------------------------------------------------------------------ picada pequena no braço
export function picada(c, s) {
  const { lt } = s; const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0f5d8a'); g.addColorStop(1, '#052a45'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  fluxo(c, 50, lt, 'rgba(200,240,255,0.35)', (u, r) => [r * W, lerp(H, 0, u)], { vel: 0.12, tam: 3, seed: 2 });
  for (let i = 0; i < 6; i++) brilho(c, 'rgba(180,230,255,0.15)', 30, () => { c.beginPath(); c.moveTo(200 + i * 300 + Math.sin(lt + i) * 40, 0); c.lineTo(100 + i * 330, H); }, 0);
  // antebraço atravessando a tela (cotovelo à esquerda, punho e mão à direita)
  c.save(); c.translate(0, Math.sin(lt) * 6);
  const pg = c.createLinearGradient(0, 420, 0, 680); pg.addColorStop(0, '#f1c4a2'); pg.addColorStop(0.35, '#e2ac86'); pg.addColorStop(1, '#a8714f'); c.fillStyle = pg;
  c.beginPath(); c.moveTo(-60, 420); c.bezierCurveTo(500, 400, 1100, 450, 1560, 478); c.bezierCurveTo(1640, 470, 1700, 452, 1820, 440);
  c.bezierCurveTo(1960, 430, 1990, 470, 1990, 560); c.bezierCurveTo(1990, 650, 1900, 660, 1800, 640); c.bezierCurveTo(1700, 625, 1640, 615, 1560, 612);
  c.bezierCurveTo(1100, 640, 500, 700, -60, 690); c.closePath(); c.fill();
  c.fillStyle = 'rgba(255,240,228,0.35)'; c.beginPath(); c.ellipse(700, 470, 620, 16, 0.03, 0, Math.PI * 2); c.fill();       // brilho
  c.strokeStyle = 'rgba(120,70,45,0.35)'; c.lineWidth = 3; c.beginPath(); c.moveTo(1560, 480); c.quadraticCurveTo(1575, 545, 1560, 610); c.stroke();  // dobra do punho
  c.strokeStyle = 'rgba(150,100,70,0.22)'; c.lineWidth = 1.5; for (const v of [[400, 520, 600, 560], [800, 540, 1100, 570]]) { c.beginPath(); c.moveTo(v[0], v[1]); c.quadraticCurveTo((v[0] + v[2]) / 2, v[1] - 14, v[2], v[3]); c.stroke(); }  // veias
  const rr = rnd(9); c.strokeStyle = 'rgba(90,55,35,0.35)'; c.lineWidth = 1.2; for (let i = 0; i < 140; i++) { const x = rr() * 1500, y = 440 + rr() * 30 + x * 0.03; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 9, y - 4); c.stroke(); }  // pelinhos
  c.restore();
  // fio de tentáculo quase invisível que encosta
  const k = sai(faixa(lt, 0.1, 0.6)); brilho(c, 'rgba(230,245,255,0.55)', 2, () => { c.beginPath(); c.moveTo(1500, -20); c.bezierCurveTo(1300, 200, 1150, 300, lerp(1300, 1010, k), lerp(200, 470, k)); }, 8);
  for (let i = 0; i < 8; i++) { circulo(c, lerp(1500, lerp(1300, 1010, k), i / 8), lerp(-20, lerp(200, 470, k), i / 8), 4); c.fillStyle = 'rgba(255,255,255,0.7)'; c.fill(); }
  const d = faixa(lt, 0.6, 0.8); if (d) { c.save(); c.fillStyle = '#d8304a'; circulo(c, 1010, 478, 5); c.fill(); c.restore(); ondas(c, 1010, 478, lt, 'rgba(255,120,140,0.7)', { n: 2, r0: 6, r1: 60, vel: 0.9, larg: 2 }); }
}

// ------------------------------------------------------------------ menor que uma moeda
export function moeda(c, s) {
  const { lt } = s; fundo(c, lt);
  const z = 1 + 0.05 * lt; c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2);
  const mx = W / 2 - 280, my = H / 2, R = 300;      // moeda de ~25 mm => 1 mm = 24 px
  c.save(); const g = c.createRadialGradient(mx - 90, my - 110, 20, mx, my, R); g.addColorStop(0, '#fff1b8'); g.addColorStop(0.6, '#d9a93b'); g.addColorStop(1, '#8a6418');
  circulo(c, mx, my, R); c.fillStyle = g; c.shadowColor = 'rgba(0,0,0,0.6)'; c.shadowBlur = 40; c.fill(); c.restore();
  c.strokeStyle = 'rgba(120,80,10,0.8)'; c.lineWidth = 3; for (let i = 0; i < 120; i++) { const a = i / 120 * 6.283; c.beginPath(); c.moveTo(mx + Math.cos(a) * (R - 4), my + Math.sin(a) * (R - 4)); c.lineTo(mx + Math.cos(a) * (R - 22), my + Math.sin(a) * (R - 22)); c.stroke(); }
  circulo(c, mx, my, R - 50); c.strokeStyle = 'rgba(255,240,190,0.5)'; c.lineWidth = 4; c.stroke();
  // água-viva de 1,5 cm de sino = 36 px * 10 (escala do desenho)
  aguaViva(c, W / 2 + 330, H / 2 - 160, 260, lt);
  c.restore(); vinheta(c, 0.5);
}

// ------------------------------------------------------------------ pisão no peixe-pedra (corte lateral na água rasa)
function peixePedra(c, x, y, esc, { esp = 0, olho = 0 } = {}) {
  c.save(); c.translate(x, y); c.scale(esc, esc);
  const r = rnd(6); c.fillStyle = '#6d6a58'; c.beginPath(); c.moveTo(-260, 40);
  for (let i = 0; i <= 24; i++) { const a = Math.PI + i / 24 * Math.PI, rr = 1 + (r() - 0.5) * 0.12; c.lineTo(Math.cos(a) * 260 * rr, Math.sin(a) * 120 * rr + 40); }
  c.closePath(); c.fill();
  c.fillStyle = '#8a8466'; for (let i = 0; i < 26; i++) { c.beginPath(); c.arc(-220 + r() * 440, -40 + r() * 70, 10 + r() * 18, 0, 7); c.fill(); }
  if (olho) { c.fillStyle = '#e9e2b0'; circulo(c, -170, -10, 14 * olho); c.fill(); c.fillStyle = '#111'; circulo(c, -170, -10, 6 * olho); c.fill(); }
  // 13 espinhos dorsais
  for (let i = 0; i < 13; i++) {
    const k = faixa(esp, i * 0.04, i * 0.04 + 0.4); if (!k) continue; const bx = lerp(-150, 170, i / 12), by = -70 + Math.abs(bx) * 0.12;
    c.save(); c.translate(bx, by); c.rotate(lerp(1.2, 0, sai(k)));
    c.fillStyle = '#d9d2b8'; c.beginPath(); c.moveTo(-7, 0); c.lineTo(0, -110); c.lineTo(7, 0); c.fill();
    mancha(c, 0, 4, 26, 'rgba(183,123,255,0.9)', k); c.restore();
  }
  c.restore();
}
function perna(c, x, y, ang) {
  c.save(); c.translate(x, y); c.rotate(ang);
  const g = c.createLinearGradient(-90, 0, 60, 0); g.addColorStop(0, '#9c6a48'); g.addColorStop(0.45, '#dca784'); g.addColorStop(0.8, '#e8b894'); g.addColorStop(1, '#b98260'); c.fillStyle = g;
  c.beginPath(); c.moveTo(30, -720);                                   // frente da canela
  c.bezierCurveTo(38, -520, 22, -260, 38, -70);                        // tíbia até o tornozelo
  c.bezierCurveTo(70, -40, 140, -20, 196, 2);                          // peito do pé
  c.bezierCurveTo(232, 14, 236, 40, 206, 46);                          // ponta dos dedos
  c.lineTo(-40, 48); c.bezierCurveTo(-92, 48, -96, -6, -62, -40);      // sola e calcanhar
  c.bezierCurveTo(-48, -160, -100, -330, -92, -470);                  // tendão e panturrilha
  c.bezierCurveTo(-86, -600, -64, -680, -60, -720); c.closePath(); c.fill();
  c.strokeStyle = 'rgba(90,50,30,0.35)'; c.lineWidth = 3; c.stroke();
  c.fillStyle = 'rgba(255,235,220,0.35)'; c.beginPath(); c.ellipse(10, -400, 10, 230, 0.03, 0, Math.PI * 2); c.fill();   // brilho na canela
  c.fillStyle = 'rgba(120,70,45,0.35)'; c.beginPath(); c.ellipse(-8, -48, 18, 12, 0, 0, Math.PI * 2); c.fill();             // osso do tornozelo
  c.strokeStyle = 'rgba(110,60,40,0.45)'; c.lineWidth = 2;
  for (const dx of [150, 172, 192]) { c.beginPath(); c.moveTo(dx, 8); c.lineTo(dx + 6, 44); c.stroke(); }                   // divisão dos dedos
  c.fillStyle = 'rgba(255,225,215,0.8)'; c.beginPath(); c.ellipse(212, 22, 9, 6, 0.4, 0, Math.PI * 2); c.fill();             // unha
  c.restore();
}
export function pisao(c, s) {
  const { lt, p, a } = s, f = a.fase;
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#b9dcef'); g.addColorStop(0.32, '#9fd0ea'); g.addColorStop(0.33, '#2b87ad'); g.addColorStop(1, '#0d4566'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  // superfície com ondinhas
  c.fillStyle = 'rgba(255,255,255,0.5)'; c.beginPath(); c.moveTo(0, 355); for (let x = 0; x <= W; x += 20) c.lineTo(x, 355 + Math.sin(x * 0.02 + lt * 3) * 6); c.lineTo(W, 345); c.lineTo(0, 345); c.fill();
  for (let i = 0; i < 6; i++) brilho(c, 'rgba(255,255,255,0.10)', 40, () => { c.beginPath(); c.moveTo(150 + i * 330 + Math.sin(lt + i) * 30, 360); c.lineTo(60 + i * 360, H); }, 0);
  c.fillStyle = '#c8b48a'; c.beginPath(); c.moveTo(0, 930); for (let x = 0; x <= W; x += 40) c.lineTo(x, 930 + Math.sin(x * 0.013) * 16); c.lineTo(W, H); c.lineTo(0, H); c.fill();
  const px = 1180, py = 900;
  peixePedra(c, px, py, 1.0, { esp: f === 'pisa' ? faixa(lt, 2.6, 3.4) : 0, olho: 0 });
  // perna andando
  let lx, ly, ang;
  if (f === 'andar') { const u = (lt / 1.3) % 1; lx = lerp(200, 640, Math.min(1, lt / s.dur)) + Math.sin(u * Math.PI * 2) * 60; ly = 880 - Math.max(0, Math.sin(u * Math.PI * 2)) * 140; ang = Math.sin(u * Math.PI * 2) * 0.18; }
  else { const u = sai(faixa(lt, 0, 2.0)); lx = lerp(640, px - 90, u); ly = lerp(760, py - 115, u) - Math.sin(u * Math.PI) * 160; ang = lerp(0.2, 0, u); }
  perna(c, lx, ly, ang);
  // bolhas e respingos
  fluxo(c, 18, lt, 'rgba(255,255,255,0.6)', (u, r) => [lx + (r - 0.5) * 200, lerp(ly + 30, 360, u)], { vel: 0.5, tam: 4, seed: 5 });
  if (f === 'pisa' && lt > 2.0) mancha(c, px - 40, py - 120, 160, 'rgba(255,60,60,0.9)', faixa(lt, 2.0, 2.4) * (0.6 + 0.4 * Math.sin(lt * 10)));
}
export function espinhos(c, s) {
  const { lt, a } = s;
  if (a.fase === 'erguer') {
    fundo(c, lt); peixePedra(c, W / 2, 720, 2.2, { esp: faixa(lt, 0.2, 1.8), olho: 1 }); return;
  }
  // perfura: corte da pele com o espinho subindo e o veneno espalhando
  c.fillStyle = '#2a0a10'; c.fillRect(0, 0, W, H);
  const camadas = [['#f0c4a6', 0, 180], ['#e39a85', 180, 420], ['#f4d6a0', 420, 640]];
  for (const [cor, y0, y1] of camadas) { c.fillStyle = cor; c.fillRect(0, y0, W, y1 - y0); }
  c.fillStyle = 'rgba(180,30,40,0.7)'; for (let i = 0; i < 5; i++) { rret(c, 200 + i * 360, 300 + (i % 2) * 50, 220, 26, 13); c.fill(); }
  const k = sai(faixa(lt, 0.1, 0.8)), topoY = lerp(H + 50, 230, k);
  c.fillStyle = '#d9d2b8'; c.beginPath(); c.moveTo(W / 2 - 40, H + 60); c.lineTo(W / 2, topoY); c.lineTo(W / 2 + 40, H + 60); c.fill();
  brilho(c, '#fff', 3, () => { c.beginPath(); c.moveTo(W / 2 - 40, H + 60); c.lineTo(W / 2, topoY); c.lineTo(W / 2 + 40, H + 60); }, 10);
  fluxo(c, 16, lt, COR.roxo, u => [W / 2 + Math.sin(u * 20) * 6, lerp(H, topoY + 20, u)], { vel: 1.2, tam: 7, seed: 3, alfa: k });
  const v = sai(faixa(lt, 0.8, 3)); if (v) { mancha(c, W / 2, topoY + 60, 120 + 420 * v, 'rgba(183,123,255,0.75)', 0.9); mancha(c, W / 2, topoY + 60, 80 + 300 * v, 'rgba(255,60,80,0.6)', 0.6); }
  c.fillStyle = 'rgba(0,0,0,0.25)'; c.fillRect(0, 640, W, H);
}

// ------------------------------------------------------------------ cerdas da lagarta (toque / quebra)
function cerda(c, x, y, esc, ang, quebra = 0) {
  c.save(); c.translate(x, y); c.rotate(ang); c.scale(esc, esc);
  c.strokeStyle = '#3f6b2c'; c.lineWidth = 8; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -120); c.stroke();
  for (let i = 0; i < 6; i++) { const yy = -40 - i * 15, s = i % 2 ? 1 : -1; c.lineWidth = 4; c.beginPath(); c.moveTo(0, yy); c.lineTo(s * 40, yy - 30); c.stroke(); }
  if (!quebra) { c.fillStyle = '#c9e68a'; circulo(c, 0, -125, 7); c.fill(); }
  c.restore();
}
export function cerdas(c, s) {
  const { lt, a } = s;
  if (a.fase === 'toque') {
    // casca de árvore, a lagarta e a mão encostando
    const g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, '#3a2a1c'); g.addColorStop(0.5, '#5a4430'); g.addColorStop(1, '#3a2a1c'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    const r = rnd(8); c.strokeStyle = 'rgba(20,12,6,0.6)'; c.lineWidth = 6; for (let i = 0; i < 26; i++) { const x = r() * W; c.beginPath(); c.moveTo(x, 0); c.bezierCurveTo(x + 40, H / 3, x - 40, H * 0.6, x + 10, H); c.stroke(); }
    c.save(); c.translate(820, 560); c.rotate(-0.3); c.fillStyle = '#5f6b3a'; rret(c, -420, -70, 840, 140, 70); c.fill();
    for (let i = -400; i <= 400; i += 36) { cerda(c, i, -60, 0.9, -0.2 + Math.sin(i) * 0.3); cerda(c, i + 18, 60, 0.8, Math.PI + 0.2); } c.restore();
    const k = sai(faixa(lt, 0.2, 1.4)), hx = lerp(W + 300, 1180, k);
    c.save(); c.fillStyle = '#e2b08e'; rret(c, hx, 380, 900, 360, 160); c.fill(); for (let i = 0; i < 4; i++) { rret(c, hx - 230 + i * 20, 400 + i * 80, 300, 70, 35); c.fill(); } c.restore();
    if (k > 0.95) { const r2 = rnd(2); for (let i = 0; i < 9; i++) { const x = hx - 210 + r2() * 120, y = 420 + r2() * 300; c.fillStyle = '#d8304a'; circulo(c, x, y, 4); c.fill(); ondas(c, x, y, lt + i * 0.1, 'rgba(255,100,100,0.7)', { n: 1, r0: 4, r1: 30, larg: 2 }); } }
    vinheta(c, 0.55); return;
  }
  // quebra: corte da pele; pontas quebram e soltam o veneno até o vaso de sangue
  c.fillStyle = '#1a0d08'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#f0c4a6'; c.fillRect(0, 430, W, 140); c.fillStyle = '#e39a85'; c.fillRect(0, 570, W, 330); c.fillStyle = '#f4d6a0'; c.fillRect(0, 900, W, 180);
  c.save(); rret(c, 100, 760, W - 200, 90, 45); c.fillStyle = 'rgba(190,20,35,0.85)'; c.fill(); c.restore();
  fluxo(c, 30, lt, '#ff7070', (u, r) => [lerp(120, W - 120, u), 780 + r * 50], { vel: 0.4, tam: 9, seed: 1 });
  const k = sai(faixa(lt, 0, 1.0));
  for (let i = 0; i < 7; i++) { const x = 360 + i * 200, y = lerp(260, 440, k), q = k > 0.95 ? 1 : 0; cerda(c, x, y, 1.6, Math.PI, q);
    if (q) { const v = faixa(lt, 1.0 + i * 0.08, 3.2); fluxo(c, 8, lt, COR.lar, (u, r) => [x + (r - 0.5) * 80 * u, lerp(450, 770, u * v)], { vel: 0.6, tam: 6, seed: 20 + i, alfa: v }); mancha(c, x, 470, 60, 'rgba(255,159,67,0.9)', v); } }
}

// ------------------------------------------------------------------ coagulação (lonomia: o veneno desmancha o coágulo; saliva do morcego impede)
export function coagulacao(c, s) {
  const { lt, p, a } = s, lon = a.modo === 'lonomia'; fundo(c, lt, { verm: 1 });
  const y0 = 340, y1 = 740, furo = W / 2;
  c.save(); c.fillStyle = 'rgba(120,10,20,0.45)'; c.fillRect(0, y0, W, y1 - y0); c.restore();
  brilho(c, '#ff9a9a', 6, () => { c.beginPath(); c.moveTo(0, y0); c.lineTo(W, y0); c.moveTo(0, y1); c.lineTo(furo - 60, y1); c.moveTo(furo + 60, y1); c.lineTo(W, y1); }, 12);
  // glóbulos vermelhos correndo
  const r = rnd(5); for (let i = 0; i < 60; i++) { const u = (r() + lt * 0.15 * (0.7 + r() * 0.6)) % 1, x = u * W, y = y0 + 30 + r() * (y1 - y0 - 60);
    c.save(); c.translate(x, y); c.rotate(r() * 3); c.fillStyle = '#e0303e'; c.beginPath(); c.ellipse(0, 0, 26, 18, 0, 0, 7); c.fill(); c.fillStyle = '#b01c2a'; c.beginPath(); c.ellipse(0, 0, 10, 7, 0, 0, 7); c.fill(); c.restore(); }
  // rede de fibrina tentando fechar o furo; o veneno/saliva desmancha
  const tenta = sai(faixa(lt, 0, 1.2)), desmancha = suave(faixa(p, 0.35, 0.8)), rede = tenta * (1 - desmancha);
  const r2 = rnd(9); for (let i = 0; i < 30; i++) { const x1 = furo - 90 + r2() * 180, y1a = y1 - 20 + r2() * 60, x2 = furo - 90 + r2() * 180, y2 = y1 - 20 + r2() * 60;
    brilho(c, `rgba(255,230,140,${0.8 * rede})`, 3, () => { c.beginPath(); c.moveTo(x1, y1a); c.lineTo(x2, y2); }, 8); }
  const corT = lon ? COR.lar : '#7dffcf';
  fluxo(c, 40, lt, corT, (u, rr) => [lerp(-50, furo, u) + (rr - 0.5) * 60, lerp(y0 + 40, y1, u) + (rr - 0.5) * 120], { vel: 0.5, tam: 8, seed: 12, alfa: faixa(p, 0.15, 0.4) });
  // sangue escapando pelo furo
  const vaz = faixa(p, 0.45, 1); if (vaz) { mancha(c, furo, y1 + 120, 120 + 260 * vaz, 'rgba(200,10,25,0.9)', 0.9); fluxo(c, 20, lt, '#e0303e', (u, rr) => [furo + (rr - 0.5) * 300 * u, lerp(y1, y1 + 300, u)], { vel: 0.6, tam: 12, seed: 3, alfa: vaz }); }
}

// ------------------------------------------------------------------ carrapato: de alguns milímetros a cheio de sangue
export function crescer(c, s) {
  const { lt, a, img } = s; fundo(c, lt);
  const k1 = sai(faixa(lt, 0, 0.4)), k2 = sai(faixa(lt, 0.7, 1.3));
  foto(c, img(a.a), 170, 300, 560, 440, { alfa: k1, zoom: 1.4 });
  if (k2) { brilho(c, COR.verm, 10, () => { c.beginPath(); c.moveTo(800, 520); c.lineTo(lerp(800, 960, k2), 520); c.moveTo(930, 480); c.lineTo(970, 520); c.lineTo(930, 560); }, 16);
    foto(c, img(a.b), 1020, lerp(320, 140, k2), lerp(560, 760, k2), lerp(440, 800, k2), { alfa: k2, borda: COR.verm, zoom: 1.2 }); }
}

// ------------------------------------------------------------------ bactéria passando do carrapato para o sangue
function bastao(c, x, y, ang, esc, cor = '#ff5a6a') { c.save(); c.translate(x, y); c.rotate(ang); c.scale(esc, esc); rret(c, -26, -9, 52, 18, 9); c.fillStyle = cor; c.shadowColor = cor; c.shadowBlur = 12; c.fill(); c.restore(); }
export function bacteria(c, s) {
  const { lt, p, a } = s;
  if (a.fase === 'transmite') {
    c.fillStyle = '#1a0a0a'; c.fillRect(0, 0, W, H); c.fillStyle = '#f0c4a6'; c.fillRect(0, 300, W, 140); c.fillStyle = '#e39a85'; c.fillRect(0, 440, W, 640);
    c.save(); rret(c, 80, 760, W - 160, 120, 60); c.fillStyle = 'rgba(190,20,35,0.85)'; c.fill(); c.restore();
    // carrapato em cima com a boca dentro da pele
    c.save(); c.translate(W / 2, 200); c.fillStyle = '#5a3018'; c.beginPath(); c.ellipse(0, -10, 230, 150, 0, 0, 7); c.fill(); c.fillStyle = '#7a4a2a'; c.beginPath(); c.ellipse(-40, -60, 120, 70, 0, 0, 7); c.fill();
    c.strokeStyle = '#3a1e0e'; c.lineWidth = 14; for (let i = 0; i < 4; i++) for (const sx of [-1, 1]) { c.beginPath(); c.moveTo(sx * 150, -40 + i * 40); c.quadraticCurveTo(sx * 300, -80 + i * 50, sx * 380, 40 + i * 50); c.stroke(); }
    c.fillStyle = '#3a1e0e'; c.beginPath(); c.moveTo(-26, 120); c.lineTo(26, 120); c.lineTo(6, 430); c.lineTo(-6, 430); c.fill(); c.restore();
    for (let i = 0; i < 14; i++) { const u = ((lt * 0.35 + i / 14) % 1), x = W / 2 + Math.sin(i * 3.1) * 30 * u + (u > 0.6 ? (i - 7) * 60 * (u - 0.6) : 0), y = lerp(330, 800, u); bastao(c, x, y, i, 1.3); }
    return;
  }
  fundo(c, lt, { verm: 1 });
  // de perto: bastonetes se multiplicando dentro das células do vaso
  for (let i = 0; i < 5; i++) { const x = 260 + i * 350; c.save(); c.beginPath(); c.ellipse(x, 540, 160, 260, 0, 0, 7); c.fillStyle = 'rgba(255,150,160,0.18)'; c.fill(); c.restore(); brilho(c, '#ffb0b8', 3, () => { c.beginPath(); c.ellipse(x, 540, 160, 260, 0, 0, 7); }, 10); }
  const r = rnd(3), n = Math.floor(lerp(10, 90, sai(p)));
  for (let i = 0; i < n; i++) { const cel = i % 5, x = 260 + cel * 350 + (r() - 0.5) * 220, y = 540 + (r() - 0.5) * 380; bastao(c, x + Math.sin(lt * 2 + i) * 6, y, r() * 3, 1.1); }
}

// ------------------------------------------------------------------ remédio (antibiótico) atacando as bactérias
export function remedio(c, s) {
  const { lt, p } = s; fundo(c, lt);
  for (let i = 0; i < 4; i++) { const k = sai(faixa(lt, i * 0.15, i * 0.15 + 0.6)), x = 380 + i * 120, y = lerp(-100, 440 + (i % 2) * 120, k);
    c.save(); c.translate(x, y); c.rotate(0.6 + i * 0.3); rret(c, -90, -36, 180, 72, 36); c.fillStyle = '#ffffff'; c.fill(); c.beginPath(); c.roundRect(0, -36, 90, 72, [0, 36, 36, 0]); c.fillStyle = '#4aa8ff'; c.fill(); c.restore(); }
  const r = rnd(7); for (let i = 0; i < 40; i++) { const x = 1100 + r() * 600, y = 200 + r() * 680, morre = faixa(p, 0.3 + r() * 0.4, 0.5 + r() * 0.4);
    c.save(); c.globalAlpha = 1 - morre; bastao(c, x, y, r() * 3, 1.3, '#ff5a6a'); c.restore(); }
  fluxo(c, 50, lt, '#7fd0ff', (u, rr) => [lerp(700, 1500 + rr * 300, u), lerp(500, 200 + rr * 700, u)], { vel: 0.6, tam: 7, seed: 5, alfa: faixa(lt, 0.6, 1.2) });
}

// ------------------------------------------------------------------ não suga como canudo: corta e lambe
export function canudo(c, s) {
  const { lt, a } = s;
  if (a.fase === 'canudo') {
    fundo(c, lt);
    c.fillStyle = '#e2b593'; rret(c, 200, 720, W - 400, 260, 40); c.fill();
    c.save(); c.translate(W / 2 + 60, 400); c.rotate(0.35); c.fillStyle = '#fff'; c.fillRect(-26, -420, 52, 760);
    c.fillStyle = '#ff5a5a'; for (let y = -400; y < 330; y += 70) c.fillRect(-26, y, 52, 28);
    c.fillStyle = 'rgba(200,20,30,0.9)'; c.fillRect(-14, lerp(320, -380, (lt * 0.8) % 1), 28, 60); c.restore();
    morcego(c, W / 2 + 230, 110, 2.0, 0, { pousado: 1 });
    const k = sai(faixa(lt, 0.9, 1.6)); if (k) brilho(c, COR.verm, 30, () => { c.beginPath(); c.moveTo(W / 2 - 380, 120); c.lineTo(lerp(W / 2 - 380, W / 2 + 420, k), lerp(120, 900, k)); if (k > 0.5) { const k2 = (k - 0.5) * 2; c.moveTo(W / 2 + 420, 120); c.lineTo(lerp(W / 2 + 420, W / 2 - 380, k2), lerp(120, 900, k2)); } }, 30);
    return;
  }
  // lambe: corte em V na pele, gota de sangue e a língua indo e voltando
  fundo(c, lt);
  c.fillStyle = '#e2b593'; c.beginPath(); c.moveTo(0, 700); c.lineTo(900, 700); c.lineTo(960, 760); c.lineTo(1020, 700); c.lineTo(W, 700); c.lineTo(W, H); c.lineTo(0, H); c.fill();
  c.fillStyle = '#c8101c'; c.beginPath(); c.moveTo(915, 705); c.lineTo(960, 752); c.lineTo(1005, 705); c.fill();
  const gota = 0.5 + 0.5 * Math.sin(lt * 3); c.beginPath(); c.ellipse(960, 690 - 10 * gota, 50, 26 + 10 * gota, 0, 0, 7); c.fill();
  // cabeça do morcego de perfil
  c.save(); c.translate(1260, 450); c.fillStyle = '#2a1e1e'; c.beginPath(); c.ellipse(0, 0, 230, 170, -0.3, 0, 7); c.fill();
  c.beginPath(); c.moveTo(60, -150); c.lineTo(180, -330); c.lineTo(170, -120); c.fill(); c.beginPath(); c.ellipse(-200, 80, 110, 80, -0.4, 0, 7); c.fill();
  c.fillStyle = '#fff'; c.beginPath(); c.moveTo(-250, 120); c.lineTo(-232, 190); c.lineTo(-212, 128); c.fill();
  c.fillStyle = '#ff2030'; circulo(c, -60, -30, 12); c.fill(); c.restore();
  const lambe = Math.max(0, Math.sin(lt * 6)); c.save(); c.fillStyle = '#ff7f9a'; c.beginPath(); c.moveTo(1010, 610); c.quadraticCurveTo(lerp(1000, 940, lambe), lerp(640, 690, lambe), lerp(990, 950, lambe), lerp(650, 700, lambe)); c.lineTo(1030, 640); c.fill(); c.restore();
}

// ------------------------------------------------------------------ vírus da raiva
function virion(c, x, y, ang, esc, cor = '#ff6b6b') {
  c.save(); c.translate(x, y); c.rotate(ang); c.scale(esc, esc);
  c.beginPath(); c.moveTo(-60, -24); c.lineTo(30, -24); c.arc(30, 0, 24, -Math.PI / 2, Math.PI / 2); c.lineTo(-60, 24); c.closePath();
  c.fillStyle = cor; c.shadowColor = cor; c.shadowBlur = 16; c.fill(); c.shadowBlur = 0;
  c.strokeStyle = 'rgba(255,220,220,0.8)'; c.lineWidth = 3; for (let i = -54; i <= 30; i += 12) { c.beginPath(); c.moveTo(i, -24); c.lineTo(i, -36); c.moveTo(i, 24); c.lineTo(i, 36); c.stroke(); }
  c.restore();
}
export function virus(c, s) {
  const { lt, p, a } = s; fundo(c, lt, { verm: 1 });
  if (a.fase === 'particulas') {
    const r = rnd(4); for (let i = 0; i < 16; i++) { const x = r() * W, y = r() * H, sc = 0.8 + r() * 1.4; virion(c, x + Math.sin(lt * 0.7 + i) * 30, y + Math.cos(lt * 0.5 + i) * 20, r() * 6 + lt * 0.2, sc); }
    virion(c, W / 2, H / 2, lt * 0.3, 4.5 + 0.4 * p); return;
  }
  // subindo pelo nervo até o cérebro
  const bx = 1550, by = 420;
  c.save(); c.beginPath(); c.ellipse(bx, by, 300, 230, 0, 0, 7); c.fillStyle = `rgba(255,${lerp(180, 60, p)},${lerp(200, 70, p)},0.3)`; c.fill(); c.restore();
  brilho(c, p > 0.5 ? COR.verm : '#ffb0c0', 5, () => { c.beginPath(); c.ellipse(bx, by, 300, 230, 0, 0, 7); }, 20);
  for (let i = 0; i < 8; i++) brilho(c, 'rgba(255,180,190,0.5)', 3, () => { c.beginPath(); c.moveTo(bx - 260 + i * 70, by - 150); c.bezierCurveTo(bx - 230 + i * 70, by - 40, bx - 290 + i * 70, by + 40, bx - 240 + i * 70, by + 170); }, 6);
  if (p > 0.5) mancha(c, bx, by, 320, 'rgba(255,40,40,0.8)', faixa(p, 0.5, 1) * (0.7 + 0.3 * Math.sin(lt * 8)));
  const nv = u => [lerp(80, bx - 280, u), lerp(980, by + 60, u) + Math.sin(u * 7) * 60];
  brilho(c, COR.amar, 12, () => { c.beginPath(); for (let i = 0; i <= 50; i++) { const [x, y] = nv(i / 50); i ? c.lineTo(x, y) : c.moveTo(x, y); } }, 14);
  for (let i = 0; i < 9; i++) { const u = (lt * 0.18 + i / 9) % 1, [x, y] = nv(u), [x2, y2] = nv(Math.min(1, u + 0.01)); virion(c, x, y, Math.atan2(y2 - y, x2 - x), 0.9); }
}

// ------------------------------------------------------------------ trio de fotos (bois, cavalos, aves)
export function trio(c, s) {
  const { lt, a, img, dur } = s; c.fillStyle = '#05080d'; c.fillRect(0, 0, W, H);
  const ws = W / 3;
  [a.a, a.b, a.c].forEach((ref, i) => { const k = sai(faixa(lt, i * dur * 0.3, i * dur * 0.3 + 0.25)); if (!k) return; const im = img(ref); if (!im) return;
    c.save(); c.globalAlpha = k; c.beginPath(); c.rect(i * ws + 6, 0, ws - 12, H); c.clip();
    const sw = im.height * (ws / H), sx = (im.width - sw) / 2, z = 1 + 0.06 * lt; c.drawImage(im, sx + sw * (1 - 1 / z) / 2, im.height * (1 - 1 / z) / 2, sw / z, im.height / z, i * ws + 6, (1 - k) * 80, ws - 12, H); c.restore(); });
}
