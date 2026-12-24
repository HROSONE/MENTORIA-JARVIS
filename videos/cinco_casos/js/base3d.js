// Página das cenas 3D: ?c=nome&w=1920&h=1080. Cada cena (js/c_*.js) exporta { nome: { dur, criar } } e criar() devolve quadro(t).
import { THREE, renderer, scene, cam, lente } from './util3d.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { FXAAShader } from 'three/addons/shaders/FXAAShader.js';
import { composer, desenharTela, tela, passAO, Q } from '../../acaros_travesseiro/js/motor.js';
const ONDE = { teste: 'c_teste', uluru: 'c_uluru', india: 'c_india', casa: 'c_papagaio', papagaio: 'c_papagaio', pap: 'c_papagaio', franca: 'c_franca', aquario: 'c_mar', mar: 'c_mar', porto: 'c_mar', mesa: 'c_mesa', tribunal: 'c_mesa', papel: 'c_mesa' };
const nome = Q.get('c'), M = (await import('./' + ONDE[nome.split('_')[0]] + '.js')).default, D = M[nome];
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
{ const f = new ShaderPass(FXAAShader); f.material.uniforms.resolution.value.set(1 / tela.larg, 1 / tela.alt); composer.addPass(f); }
let pend = 0; { const m = THREE.DefaultLoadingManager, a = m.itemStart.bind(m), z = m.itemEnd.bind(m); m.itemStart = u => { pend++; a(u); }; m.itemEnd = u => { pend--; z(u); }; }
const ocioso = async () => { let k = 0; while (pend > 0 && k++ < 2000) await new Promise(r => setTimeout(r, 10)); };
const quadro0 = await D.criar(); await ocioso(); const { ATORES } = await import('./gente.js'), { fluir } = await import('../../biblioteca3d/animacoes/fluido.js'); window.__atores = ATORES;
const quadro = ATORES.length && Q.get('mov') !== '0' ? fluir(ATORES, quadro0, D.dur) : quadro0;
// three 0.160 não tem scene.environmentIntensity: aplica o valor em cada material
if (scene.environmentIntensity != null) { const J = new Set(); scene.traverse(o => { for (const m of o.material ? [].concat(o.material) : []) if (!J.has(m) && 'envMapIntensity' in m) { J.add(m); m.envMapIntensity *= scene.environmentIntensity; } }); }
const acc = document.createElement('canvas'), W = acc.width = tela.larg, H = acc.height = tela.alt, g = acc.getContext('2d'); renderer.domElement.style.display = 'none'; document.body.appendChild(acc); acc.style.cssText = 'display:block;width:100vw';
async function pintar(t, subs = D.subs || 1) { for (let k = 0; k < subs; k++) { await quadro(Math.max(0, t + (subs > 1 ? (k / subs - 0.5) / 60 : 0))); desenharTela(); g.globalAlpha = 1 / (k + 1); g.drawImage(renderer.domElement, 0, 0, W, H); } g.globalAlpha = 1; }
window.__total = D.dur; window.__setTime = t => pintar(+t, 1); window.__frame = async (t, o = {}) => { await pintar(t); if (renderer.getContext().isContextLost()) throw new Error('contexto perdido'); return acc.toDataURL('image/jpeg', o.jpeg ?? 0.93); };
// fundo em textura vira um plano 2x2 que o passe de oclusão desenhava de pé na origem (quadrado escuro): tira o fundo só durante o passe
{ const r = passAO.render.bind(passAO); passAO.render = (...x) => { const b = scene.background; scene.background = null; try { r(...x); } finally { scene.background = b; } }; }
lente({}); passAO.updateGtaoMaterial({ radius: D.ao ?? 0.35, distanceExponent: 1.4, thickness: 1.2, scale: 1, samples: 10 });
await pintar(+(Q.get('t') || 0), 1); window.__ready = true;
