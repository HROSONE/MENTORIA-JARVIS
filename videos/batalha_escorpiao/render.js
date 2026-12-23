// Renderiza a edição completa (16:9, 1920x1080) em quadros JPEG (protocolo window.__total / window.__frame).
const { renderizar } = require('../core/render');
renderizar(__dirname, { largPadrao: 1920, altPadrao: 1080, fps: 24 });
