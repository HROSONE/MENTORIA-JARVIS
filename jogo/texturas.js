// TEXTURAS DE CELULAR (KTX2): ficam comprimidas também dentro da placa de vídeo do celular, gastando de 4 a 8 vezes menos memória que JPG, PNG ou WEBP.
// Importar este arquivo antes de carregar qualquer GLB: todos os GLTFLoader do jogo passam a entender KTX2.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';

let leitor = null;
export function iniciarTexturas(renderer) {
  leitor ??= new KTX2Loader().setTranscoderPath('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/basis/').setWorkerLimit(2).detectSupport(renderer);
  return leitor;
}
const carregar = GLTFLoader.prototype.load;
GLTFLoader.prototype.load = function (...a) { if (leitor && !this.ktx2Loader) this.setKTX2Loader(leitor); return carregar.apply(this, a); };
