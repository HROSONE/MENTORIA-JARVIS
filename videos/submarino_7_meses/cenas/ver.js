// OLHAR um cenário assado: ?cena=ver&s=rancho&cam=x,y,z&al=x,y,z&f=40&luz=1,0&ator=x,z,ang&expo=2.4 (eixos do Three.js)
import { THREE, renderer, scene, cam, V, olhar } from '../../cinco_casos/js/util3d.js';
import { abrir, sala, luz } from '../js/sub.js';
import { tripulante } from '../js/tripulante.js';
export async function montar({ POS, Q }) { const n = k => (Q.get(k) || '').split(',').filter(x => x).map(Number); scene.background = new THREE.Color(0x050608); scene.fog = null; const C = await abrir('assets/' + Q.get('s')), at = []; let D = null;
  if (Q.get('ator')) { D = await tripulante(Q.get('quem') || 'marujo'); scene.add(D.grupo); at.push(D.grupo); } sala(C, at); luz(C, ...(n('luz').length ? n('luz') : [1, 0]));
  return { dur: 1, atores: at, foco: D ? () => D.grupo.position.clone() : null, peito: D ? () => D.pos('spine_03') : null, quadro: t => { if (D) { const a = n('ator'); D.grupo.position.set(a[0], a[3] || 0, a[1]); D.grupo.rotation.y = a[2]; D.emPe(t); } olhar(V(...n('cam')), V(...n('al')), +(Q.get('f') || 45)); cam.near = .02; cam.far = 400; cam.updateProjectionMatrix(); POS.lente({ foco: 2, abertura: 0, brilho: .045, ao: .8, expo: +(Q.get('expo') || 2.7) }); } }; }
