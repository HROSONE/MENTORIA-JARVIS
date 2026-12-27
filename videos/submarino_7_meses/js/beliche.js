// A cama dele: leito do meio, à esquerda, no quarto de nove camas. Deita o tripulante, põe a manta, a cortina que corre e o fio de luz.
import { THREE, scene, V, canvasTex } from '../../cinco_casos/js/util3d.js';
import { ATORES } from '../../cinco_casos/js/gente.js'; import { deitar } from '../../cinco_casos/js/dormir.js';
import { abrir, sala, luz, ilumina } from './sub.js'; import { tripulante } from './tripulante.js'; import { cortina } from './objetos.js';
export const LEITO = { x: -.70, topo: .945, cab: -.67, pe: -2.38, frente: -.368, teto: 1.40 };
/** op.vira: rosto para o corredor (+) ou parede (-); op.manta: cor */
export async function beliche({ vira = -.55, manta = 0x34507c, ate = -.24, braco = 'l', quem = 'marujo' } = {}) { const C = await abrir('assets/quarto9'), D = await tripulante(quem); const k = ATORES.indexOf(D); if (k >= 0) ATORES.splice(k, 1);
  const cama = new THREE.Group(); cama.position.set(LEITO.x, LEITO.topo - .545, -1.42); cama.rotation.y = Math.PI; scene.add(cama);
  const B = deitar(D, cama, { vira, larg: .60, aba: 0, abaFim: 0, fim: .94, ate, braco, cor: manta, nCab: 0, corTrav: 0xd4d6d4, zCab: -.70 });
  D.grupo.traverse(o => { if (o.isMesh && (o === D.fios || o.material.name === 'cabelo')) { o.material.specularIntensity = .35; o.material.roughness = .62; o.material.color?.multiplyScalar(1.7); } });
  for (const m of B.trav) { m.material.envMapIntensity = .25; ilumina(m.material, 'sonda'); m.castShadow = m.receiveShadow = false; }
  const c = cortina(1.86, .50); c.position.set(LEITO.frente, 1.375, -.47); c.rotation.y = Math.PI / 2; scene.add(c); sala(C, [cama, c]); luz(C, 1, 0); const lamp = k => { for (const n in C.malhas) if (/^luzcama/.test(C.malhas[n].material.name)) C.malhas[n].material.emissiveIntensity = (C.malhas[n].material.userData.forca || 16) * k; };
  return { C, D, lamp, cama, B, cortina: c, atores: [cama, c], olho: () => D.pos('head') }; }
/** fio de luz que entra pela fresta: refletor com máscara. mira(de, para, largura 0..1, força) */
export function filete(cor = 0xfff0d8) { const W = 256, t = canvasTex(W, W, x => { x.fillStyle = '#000'; x.fillRect(0, 0, W, W); }), x = t.image.getContext('2d'), l = new THREE.SpotLight(cor, 0, 6, .5, .1, 2); l.map = t; l.castShadow = false; scene.add(l, l.target); let u = -1;
  return { l, mira(de, para, larg, forca, ang = 0) { l.position.copy(de); l.target.position.copy(para); l.intensity = forca; if (Math.abs(larg - u) > .002) { u = larg; x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = '#000'; x.fillRect(0, 0, W, W); x.translate(W / 2, W / 2); x.rotate(ang); const g = x.createLinearGradient(-W * larg / 2, 0, W * larg / 2, 0); g.addColorStop(0, '#000'); g.addColorStop(.22, '#fff'); g.addColorStop(.78, '#fff'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(-W * larg / 2, -W, W * larg, W * 2); t.needsUpdate = true; } } }; }
