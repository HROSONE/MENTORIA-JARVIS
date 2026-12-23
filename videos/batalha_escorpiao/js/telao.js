// Artes do telão da arena (canvas 1920x800). Tudo função do tempo.
const F = '"Arial Black", "DejaVu Sans", Arial, sans-serif';
const fundo = (c, w, h, a, b) => { const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.fillRect(0, 0, w, h); };
const txt = (c, s, x, y, tam, cor, al = 'center', larg = 1e4) => { c.font = `900 ${tam}px ${F}`; const m = c.measureText(s).width; if (m > larg) c.font = `900 ${tam * larg / m}px ${F}`; c.textAlign = al; c.textBaseline = 'middle'; c.fillStyle = cor; c.fillText(s, x, y); };
const marca = (c, w, h) => txt(c, 'HRYZ ANIMATION', w / 2, h - 58, 58, '#ffffff');
export const abertura = t => (c, w, h) => { fundo(c, w, h, '#0a3f8f', '#2aa3ff'); c.globalAlpha = 0.16; for (let i = -4; i < 24; i++) { c.fillStyle = '#fff'; c.save(); c.translate(i * 130 + (t * 90) % 130, 0); c.transform(1, 0, -0.5, 1, 0, 0); c.fillRect(0, 0, 46, h * 1.4); c.restore(); } c.globalAlpha = 1; txt(c, 'HRYZ ANIMATION', w / 2, h * 0.42, 210, '#ffffff', 'center', w * 0.92); txt(c, 'ARENA DO DESERTO', w / 2, h * 0.74, 96, '#ffd45a'); };
/** placar: rodada, dois nomes e barras de vida 0..1 */
export const placar = ({ rodada, a, b, va = 1, vb = 1 }) => (c, w, h) => {
  fundo(c, w, h, '#07172f', '#12386e'); c.fillStyle = '#0b2146'; c.fillRect(0, 0, w, 170); txt(c, rodada, w / 2, 90, 112, '#ffd45a');
  for (const [s, n, v, cor] of [[0, a, va, '#ff7a2e'], [1, b, vb, '#37c2ff']]) { const x = s ? w / 2 + 110 : 60, L = w / 2 - 170; txt(c, n, x + L / 2, 330, 120, '#ffffff', 'center', L); c.fillStyle = '#04101f'; c.fillRect(x, 440, L, 104); const l = (L - 20) * Math.max(0, v); c.fillStyle = v > 0.35 ? cor : '#ff2f3d'; c.fillRect(s ? x + 10 + (L - 20 - l) : x + 10, 450, l, 84); c.fillStyle = 'rgba(255,255,255,.28)'; c.fillRect(s ? x + 10 + (L - 20 - l) : x + 10, 450, l, 26); }
  txt(c, 'X', w / 2, 400, 170, '#ffd45a'); marca(c, w, h); };
