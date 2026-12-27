// Página de render: ?cena=id&w=&h=&t=. Cada cena é um módulo em cenas/ que devolve { dur, quadro(t) } e usa o motor de pós de avenida_tres.
import { THREE, renderer, scene, cam } from '../../cinco_casos/js/util3d.js';
import { criarPos, marca, comecar, TEMPOS } from '../../avenida_tres/js/motor.js';
import { ATORES } from '../../cinco_casos/js/gente.js';
import { fluir } from '../../biblioteca3d/animacoes/fluido.js';
import { sombra } from './sub.js';
const Q = new URLSearchParams(location.search), POS = criarPos(renderer, scene, cam); await document.fonts.load('700 60px "Barlow Condensed"', 'AÇ'); await document.fonts.load('600 60px "Barlow Condensed"', 'AÇ');
const M = await import(`../cenas/${Q.get('cena') || 'teste'}.js`), C = await M.montar({ POS, Q }), quadro = ATORES.length ? fluir(ATORES, C.quadro, C.dur) : C.quadro;
let ultimo = -9; async function pintar(t) { if (Math.abs(t - ultimo - 1 / 24) > .002 && Q.get('junta') !== '0') { POS.corte(); for (let k = 0; k < +(Q.get('aquece') || 8); k++) await um(t); } ultimo = t; await um(t); }
async function um(t) { comecar(renderer); await quadro(t); scene.updateMatrixWorld(true); marca('pose'); if (C.foco) { sombra(C.foco(), C.atores, C.sombra ?? .82); POS.ator(C.foco(), C.peito?.()); } marca('sombra'); POS.desenhar(); if (Q.get('crono')) console.log('TEMPOS', t, TEMPOS.join(' | ')); }
window.__total = C.dur; window.__setTime = t => pintar(+t); window.__frame = async (t, o = {}) => { await pintar(t); return renderer.domElement.toDataURL('image/jpeg', o.jpeg ?? .94); }; window.__ab = { renderer, scene, cam, POS, THREE, C }; if (Q.get('t')) await pintar(+Q.get('t')); window.__ready = true;
