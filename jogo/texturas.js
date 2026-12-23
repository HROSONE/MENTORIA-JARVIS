// TEXTURAS DE CELULAR (KTX2): ficam comprimidas também dentro da placa de vídeo do celular, gastando de 4 a 8 vezes menos memória que JPG, PNG ou WEBP.
// Todo GLTFLoader do jogo passa por aqui: se o modelo está em jogo/tex/mapa.json, carrega a cópia comprimida; se ela falhar, carrega o original.
// Gerar de novo depois de mudar um modelo: jogo/tex/comprimir.mjs (e subir VERSAO).
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';

const VERSAO = 1, PASTA = new URL('./tex/', import.meta.url).href, RAIZ = 'videos/biblioteca3d/';
const mapa = new URLSearchParams(location.search).has('semktx') ? {} : await fetch(PASTA + 'mapa.json').then(r => r.ok ? r.json() : {}).catch(() => ({}));
let leitor = null;
export function iniciarTexturas(renderer) {
  if (!renderer) return leitor;                                                    // só pergunta pelo leitor já criado
  leitor ??= new KTX2Loader().setTranscoderPath('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/basis/').setWorkerLimit(2).detectSupport(renderer);
  return leitor;
}
const carregar = GLTFLoader.prototype.load;
GLTFLoader.prototype.load = function (url, pronto, progresso, erro) {
  if (leitor && !this.ktx2Loader) this.setKTX2Loader(leitor);
  const i = String(url).indexOf(RAIZ), nome = i < 0 ? null : mapa[String(url).slice(i + RAIZ.length).split('?')[0]];
  if (!nome || !leitor) return carregar.call(this, url, pronto, progresso, erro);
  return carregar.call(this, `${PASTA}${nome}?v=${VERSAO}`, pronto, progresso, e => { console.warn('textura de celular falhou, usando a original:', nome, e?.message || e); carregar.call(this, url, pronto, progresso, erro); });
};
