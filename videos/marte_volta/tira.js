// quadros em SEQUÊNCIA (a junção de quadros precisa disso): node tira.js pasta de ate [consulta]. Duas metades ao mesmo tempo = dois comandos.
const { abrir } = require('../core/harness'), fs = require('fs'), [, , pasta, de, ate, q = ''] = process.argv;
(async () => { fs.mkdirSync(pasta, { recursive: true }); const { p, fechar } = await abrir(__dirname, (/pagina=([^&]+)/.exec(q) || [0, 'index.html'])[1] + '?w=1920&h=1080&t=' + de / 30 + '&' + q, 1920, 1080); const a = Date.now(); let n = 0;
  for (let i = +de; i <= +ate; i++) { const f = pasta + '/f' + String(i).padStart(5, '0') + '.jpg', u = await p.evaluate(t => window.__frame(t, { jpeg: .96 }), i / 30); fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); n++; }
  console.log('PRONTO', de, ate, ((Date.now() - a) / n / 1000).toFixed(2), 's por quadro'); await fechar(); })().catch(e => { console.error('ERRO', String(e).slice(0, 700)); process.exit(1); });
