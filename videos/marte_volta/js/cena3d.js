// CENAS CURTAS em Three.js: cena3d.html?cena=m_mala&w=1920&h=1080&t=segundo. Cada cena (js/c3_marte.js e js/c3_terra.js) devolve { dur, quadro(t), foco, sol, ... }.
import { THREE, renderer, scene, cam, V, clamp, lerp, olhar } from '../../cinco_casos/js/util3d.js';
import { criarPos, marca, comecar } from '../../avenida_tres/js/motor.js';
import { ATORES } from '../../cinco_casos/js/gente.js';
import { fluir } from '../../biblioteca3d/animacoes/fluido.js';
const Q = new URLSearchParams(location.search), N = Q.get('cena'), POS = criarPos(renderer, scene, cam);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; cam.near = .05;
const M = await import(/^(m_campo|m_onibus|m_bici|m_poli|m_terra_por|m_noite)$/.test(N) ? './c3_terra.js' : './c3_marte.js'), E = await M.CENAS[N]({ POS });
const sol = E.luzSol || null; let quadro = E.quadro; if (ATORES.length && E.fluido !== false) quadro = fluir(ATORES, quadro, E.dur);
if (E.antes) await E.antes(quadro);
const JUNTA = Q.get('junta') !== '0', FPS = 24; let ultimo = -9;
async function um(t) { comecar(renderer); await quadro(t); scene.updateMatrixWorld(true); if (E.depois) E.depois(t); marca('pose'); POS.ator(E.ator ? E.ator(t) : V(1e6, 0, 0)); POS.desenhar(); }
async function pintar(t) { const corte = (E.cortes || []).some(c => ultimo < c && t >= c); if (JUNTA && (Math.abs(t - ultimo - 1 / FPS) > .002 || corte)) { POS.corte(); for (let k = 0; k < 8; k++) await um(t); } ultimo = t; await um(t); }
window.__total = E.dur; window.__setTime = t => pintar(+t); window.__frame = async (t, o = {}) => { await pintar(t); return renderer.domElement.toDataURL('image/jpeg', o.jpeg ?? .95); }; window.__ab = { renderer, scene, cam, THREE, POS, E }; console.log('DUR', E.dur); await pintar(+(Q.get('t') || 0)); window.__ready = true;
