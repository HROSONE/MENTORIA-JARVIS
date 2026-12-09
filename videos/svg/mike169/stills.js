// uso: node stills.js <pagina.html> <saida_dir> t1 t2 ...   (1920x1080)
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [page, out, ...ts] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--disable-gpu'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('ERR:', e.message));
  p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE:', m.text()); });
  await p.goto('file://' + path.resolve(page) + '?hideui&still', { waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.__ready, null, { timeout: 120000 });
  for (const t of ts) { await p.evaluate(t => window.__seek(t), +t); await p.screenshot({ path: `${out}/s${String(t).padStart(6, '0').replace('.', '_')}.png` }); }
  await b.close();
})();
