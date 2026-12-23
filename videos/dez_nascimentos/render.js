// Edição completa (16:9, 1920x1080, 30 qps) em quadros JPEG. Cenas 3D: node render.js --cena pipa_a → midia/pipa_a/f00000.jpg ...
const path = require('path'), { renderizar } = require('../core/render'), a = process.argv, i = a.indexOf('--cena');
const o = { largPadrao: 1920, altPadrao: 1080, fps: 30 };
if (i > 0) { const c = a[i + 1]; a.push('--saida', path.join(__dirname, 'midia', c)); o.paginaPadrao = `cenas3d.html?c=${c}&w=1600&h=900&aomeio=1`; try { o.so = JSON.parse(require('fs').readFileSync(path.join(__dirname, 'usados.json')))[c] || null; } catch { /* sem lista: todos */ } }
renderizar(__dirname, o).catch(e => { console.error(e); process.exit(1); });
