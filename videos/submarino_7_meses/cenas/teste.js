// TESTE de 5 s: a câmera nasce no meio das latas, sobe e encontra o tripulante vindo pelo corredor com a cabeça quase no teto.
import { THREE, renderer, scene, cam, V, clamp, lerp, olhar } from '../../cinco_casos/js/util3d.js';
import { abrir, reflexo, latas, estrado, luz, CAMADA } from '../js/sub.js';
import { tripulante } from '../js/tripulante.js';
const e5 = u => { u = clamp(u); return u * u * u * (u * (6 * u - 15) + 10); };
const suave = u => { u = clamp(u); return .5 * u * u * (3 - 2 * u) + .5 * e5(u); };
export async function montar({ POS, Q }) { scene.background = new THREE.Color(0x050608); scene.fog = null; const [C, D] = await Promise.all([abrir('assets/corredor'), tripulante('marujo')]);
  const L = latas({ camadas: 3, perto: -7.4 }), E = estrado(3 * CAMADA); scene.add(D.grupo); reflexo(C, V(0, 1.35, -6), V(-.58, .3, -12), V(.58, 2.24, .3), [D.grupo]); luz(C, 1, 0);
  const A = V(0, E.topo, -2.55), B = V(.02, E.topo, -8.0), PIS = [.9, 2.7, 4.1];
  return { dur: 5, atores: [D.grupo], D, foco: () => D.grupo.position.clone(), quadro: t => { D.andar(t, V().lerpVectors(A, B, -.1), V().lerpVectors(A, B, 1.1), -.5, 5.5); const o = D.grupo.position, sobe = e5((t - 1.5) / 1.2) - e5((t - 3.4) / 1);
    D.girar('head', [1, 0, 0], -.10 * sobe); D.girar('neck_01', [1, 0, 0], -.04 * sobe); const c = clamp(Math.max(0, ...PIS.map(p => 1 - Math.abs(t - p) / .11))); D.expressao({ 'eye-left-closure': c, 'eye-right-closure': c, 'mouth-open': -.14, 'eyebrows-left-inner-up': .25 * sobe, 'eyebrows-right-inner-up': .25 * sobe });
    const u = suave((t - .15) / 4.75), cp = V(lerp(-.30, .17, u), E.topo + lerp(.10, 1.38, u), lerp(-9.15, -9.75, u)), al = V(lerp(-.05, 0, u), lerp(E.topo + .10, o.y + 1.52, e5((t - .5) / 3)), lerp(-6.5, o.z, u)); olhar(cp, al, lerp(44, 34, u)); cam.near = .02; cam.far = 40; cam.updateProjectionMatrix();
    const f = lerp(1.0, cp.distanceTo(V(o.x, o.y + 1.6, o.z)), e5((t - .3) / 1.7)); POS.lente({ foco: f, abertura: .0045, brilho: .045, ao: .8, expo: 2.7, borrao: .5 }); } }; }
