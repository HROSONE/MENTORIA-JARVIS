// Stills com parâmetros na URL (para testar ângulos): node ver.js <saida.png> <t> "dist=0.8&az=0&el=0.15" [W H]
const { abrir } = require('../core/harness');
(async () => {
  const [saida, t, qs = '', W = 540, H = 960] = process.argv.slice(2);
  const { p, fechar } = await abrir(__dirname, 'index.html?' + qs, +W, +H);
  await p.evaluate(x => window.__setTime(+x), t);
  await p.screenshot({ path: saida }); await fechar();
})();
