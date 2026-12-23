// Renderiza a sequência 3D do tubarão em quadros JPEG 1920x1080 (protocolo window.__total / window.__frame).
const { renderizar } = require('../core/render');
renderizar(__dirname, { largPadrao: 1920, altPadrao: 1080, paginaPadrao: 'tubarao3d.html' });
