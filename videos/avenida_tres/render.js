// 10 s em Full HD: node render.js --saida pasta [--trabalhadores 2] [--de N --ate N]
require('../core/render').renderizar(__dirname, { largPadrao: 1920, altPadrao: 1080, fps: 30, trabalhadoresPadrao: 2, jpegPadrao: 0.95, paginaPadrao: 'index.html?w=1920&h=1080' }).catch(e => { console.error(e); process.exit(1); });
