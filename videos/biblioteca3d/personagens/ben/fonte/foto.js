// foto.js saida colunas w h "clipe,t,ang[,alt,dist,fov]" ...
const { chromium } = require('playwright'), fs = require('fs'), D = '/tmp/claude-0/s/667494073717/scratchpad/ben/'; (async () => {
  const [sai, col, w, h, ...L] = process.argv.slice(2), idx = fs.readFileSync('/home/user/MENTORIA-JARVIS/index.html', 'utf8'), mapa = idx.match(/<script type="importmap">([\s\S]*?)<\/script>/)[1].replace(/"\.\//g, '"/'), glb = process.env.GLB || D + 'h2/ben.glb';
  const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', e => console.log('ERRO', e.message.slice(0, 300))); p.on('console', m => m.type() === 'error' && console.log('CON', m.text().slice(0, 200)));
  await p.route('**/__ben.html', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(D + 'teste.html', 'utf8').replace('MAPA', mapa) })); await p.route('**/__ben.glb', r => r.fulfill({ contentType: 'model/gltf-binary', body: fs.readFileSync(glb) }));
  const M3 = '/tmp/claude-0/s/667494073717/scratchpad/tnode/node_modules/three'; await p.route('**/three@0.160.0/**', r => { const f = M3 + r.request().url().split('three@0.160.0')[1]; r.fulfill({ contentType: 'text/javascript', headers: { 'Access-Control-Allow-Origin': '*' }, body: fs.readFileSync(f) }); });
  await p.goto('http://localhost:3123/__ben.html'); await p.waitForFunction('window.pronto', null, { timeout: 60000 }); console.log((await p.evaluate('pronto')).join(' ')); let k = 0;
  for (const l of L) { const a = l.split(','); const u = await p.evaluate(([w, h, a]) => foto(+w, +h, a[0], +a[1], +a[2], ...(a.slice(3).map(Number))), [w, h, a]); fs.writeFileSync(`${D}h2/ft_${String(k++).padStart(2, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64')); }
  await b.close(); require('child_process').execFileSync('/tmp/claude-0/s/667494073717/scratchpad/cvenv/bin/python', ['-c', `
from PIL import Image
import sys
n,c,w,h=${k},${col},${w},${h}; o=Image.new('RGB',(c*w,(n+c-1)//c*h))
for k in range(n): o.paste(Image.open('${D}h2/ft_%02d.jpg'%k),(k%c*w,k//c*h))
o.save('${D}h2/${sai}',quality=92)`]); })();
