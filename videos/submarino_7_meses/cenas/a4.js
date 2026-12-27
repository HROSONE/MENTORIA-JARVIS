// a4 "sem ver se lá fora é dia ou noite... o céu... o vento": olhos dele sobem pela chapa até onde haveria uma janela. Só parede.
import { THREE, scene, cam, V, clamp, lerp, olhar } from '../../cinco_casos/js/util3d.js'; import { abrir, sala, luz } from '../js/sub.js';
const e5 = u => { u = clamp(u); return u * u * u * (u * (6 * u - 15) + 10); };
export async function montar({ POS, Q }) { scene.background = new THREE.Color(0x030405); scene.fog = null; const C = await abrir('assets/parede'), dur = +(Q.get('dur') || 5.6); sala(C, []);
  return { dur, quadro: t => { const a = e5(t / (dur * .62)), b = t / dur, r = Math.sin(t * 1.5) * .004; luz(C, lerp(1.0, .62, e5((t - dur * .55) / (dur * .4))), 0); olhar(V(lerp(-.30, 0, a), lerp(1.36, 1.53, a) + r, lerp(1.02, .82, b)), V(lerp(-.42, 0, a), lerp(.92, 1.485, a) + r, 0), 46); cam.near = .02; cam.far = 20; cam.updateProjectionMatrix(); POS.lente({ foco: cam.position.z - .05, abertura: .003, brilho: .045, ao: .9, expo: 2.6 }); } }; }
