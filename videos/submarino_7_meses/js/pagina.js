// Página de render: ?cena=id&w=&h=&t=. Cada cena é um módulo em cenas/ que devolve { dur, quadro(t) } e usa o motor de pós de avenida_tres.
import { THREE, renderer, scene, cam } from '../../cinco_casos/js/util3d.js';
import { criarPos, marca, comecar, TEMPOS } from '../../avenida_tres/js/motor.js';
import { ATORES } from '../../cinco_casos/js/gente.js';
import { fluir } from '../../biblioteca3d/animacoes/fluido.js';
import { sombra } from './sub.js';
const Q = new URLSearchParams(location.search), POS = criarPos(renderer, scene, cam); await document.fonts.load('700 60px "Barlow Condensed"', 'AÇ'); await document.fonts.load('600 60px "Barlow Condensed"', 'AÇ'); for (const f of ['Special Elite', 'Courier Prime', 'Anton']) await document.fonts.load(`60px "${f}"`, 'AÇ').catch(() => 0);
const M = await import(`../cenas/${Q.get('cena') || 'teste'}.js`), C = await M.montar({ POS, Q }), quadro = ATORES.length ? fluir(ATORES, C.quadro, C.dur) : C.quadro;
const TELA = document.createElement('canvas');   // letreiros por cima (1920x1080), só nas cenas que têm C.tela(ctx, t)
let ultimo = -9; async function pintar(t) { if (Math.abs(t - ultimo - 1 / 24) > .002 && Q.get('junta') !== '0') { POS.corte(); for (let k = 0; k < +(Q.get('aquece') || 8); k++) await um(t); } ultimo = t; await um(t); }
async function um(t) { comecar(renderer); await quadro(t); scene.updateMatrixWorld(true); marca('pose'); if (C.foco) { sombra(C.foco(), C.atores, C.sombra ?? .82); POS.ator(C.foco(), C.peito?.()); } marca('sombra'); POS.desenhar(); if (Q.get('crono')) console.log('TEMPOS', t, TEMPOS.join(' | ')); }
window.__total = C.dur; window.__setTime = t => pintar(+t); window.__frame = async (t, o = {}) => { await pintar(t); const D = renderer.domElement; const SB = typeof C.subs === 'function' ? C.subs(t) : C.subs; if (SB > 1) { // rastro de velocidade: média de `subs` instantes dentro do obturador
  TELA.width = D.width; TELA.height = D.height; const x = TELA.getContext('2d'); x.drawImage(D, 0, 0); for (let k = 1; k < SB; k++) { await um(t + k / SB * (C.obturador ?? .6) / 24); x.globalAlpha = 1 / (k + 1); x.drawImage(D, 0, 0); } x.globalAlpha = 1; if (C.tela) { x.save(); x.scale(D.width / 1920, D.width / 1920); C.tela(x, t); x.restore(); } return TELA.toDataURL('image/jpeg', o.jpeg ?? .94); }
  if (!C.tela) return D.toDataURL('image/jpeg', o.jpeg ?? .94); TELA.width = D.width; TELA.height = D.height; const x = TELA.getContext('2d'); x.drawImage(D, 0, 0); x.save(); x.scale(D.width / 1920, D.width / 1920); C.tela(x, t); x.restore(); return TELA.toDataURL('image/jpeg', o.jpeg ?? .94); }; window.__ab = { renderer, scene, cam, POS, THREE, C }; if (Q.get('t')) await pintar(+Q.get('t')); window.__ready = true;
