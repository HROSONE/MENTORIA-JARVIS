// foto(s) de uma cena: node foto.js dados/teste saida quadro[,quadro] [larg alt] [extra da URL]
const { abrir } = require('../../core/harness'), fs = require('fs'), a = process.argv.slice(2);
(async () => { const [d, sai, qs, w = 1920, h = 1080, ex = ''] = a, t0 = Date.now(), { p, fechar } = await abrir(__dirname, `cena.html?d=${d}&${ex}`, +w, +h); console.log('abriu', ((Date.now() - t0) / 1000).toFixed(1), 's');
  for (const q of qs.split(',')) { const t = Date.now(), u = await p.evaluate(n => window.__quadro(n), +q); fs.writeFileSync(`${sai}_${q}.jpg`, Buffer.from(u.split(',')[1], 'base64')); console.log('quadro', q, ((Date.now() - t) / 1000).toFixed(2), 's'); } await fechar(); })().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
