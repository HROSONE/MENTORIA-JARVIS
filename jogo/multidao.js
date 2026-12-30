// MULTIDÃO, parte 2: desenha dezenas de pedestres quase pelo preço de um (a mesma ideia dos robôs da Arena, com esqueleto de verdade).
//
// Antes: cada pedestre eram ~22 malhas com pele (22 desenhos por pessoa) e um esqueleto calculado no processador a cada quadro; por isso cabiam 2 a 5.
// Agora, para cada modelo:
//   - as ~22 malhas viram uma só, com a cor de cada material guardada no vértice;
//   - as animações são gravadas uma vez numa textura (matriz de cada osso em cada quadro) e a placa de vídeo dobra o esqueleto sozinha;
//   - todas as pessoas do mesmo modelo saem num desenho só. De longe entra uma versão com ~15 % dos triângulos (mesmos vértices, outro índice).
// Roupa, cabelo e pele mudam de cor por pessoa, então 8 modelos viram uma rua cheia de gente diferente.
import * as THREE from 'three';
import { Personagem } from '../videos/biblioteca3d/personagens/elenco/elenco.js';
import { obterClipeUniversal } from '../videos/biblioteca3d/animacoes/universal.js';
import { pintar } from './luz_pintada/luz_pintada.js';
import { MeshoptSimplifier } from './lib/meshopt_simplifier.module.js';
import { Povo } from './multidao_regras.js';

// clipe: [nome na biblioteca, quadros por segundo gravados, repete]
const CLIPES = {
  andar: ['AndarPro', 30, true], trotar: ['Trotar', 30, true], parado: ['ParadoPro', 10, true],
  celular: ['ConversarCelular', 12, true], bracos: ['BracosCruzados', 10, true], conversa: ['ConversarEmPe', 12, true], acuado: ['AgacharParado', 10, true], cair: ['CairMorto', 20, false],
};
const TIPOS = ['homem', 'mae', 'jovem_b', 'velha', 'entregador', 'lia', 'davi', 'policial'];
const SOLTA = /M_(olho|iris|pupila|brilho|narina|boca_dentro|lingua|dente|aro|perola|botao|zip|sapato_det|tenis_det|mochila_det|radio|distintivo)$/;   // miudezas que somem de longe
const zonaDe = n => /camisa|jaq|vestido|gola|cardiga|blusa/.test(n) ? 1 : /jeans|calca|saia/.test(n) ? 2 : /cabelo|sobrancelha/.test(n) ? 3 : /pele|labio|ruga|narina/.test(n) ? 4 : 0;
const PALETA = {
  1: [0xb23a3a, 0x2f5d8c, 0xe8e2d4, 0x3b7a57, 0xd9a441, 0x6b4a86, 0x24282f, 0xc96f4a, 0x7fa8c9, 0x8c8f94, 0xd46a8a, 0x4b5b34].map(c => new THREE.Color(c)),
  2: [0x26324a, 0x3f4f6b, 0x1f2024, 0x6a5b48, 0x8a8478, 0x4a4238].map(c => new THREE.Color(c)),
  3: [0x120d0a, 0x2a1a10, 0x4a2c17, 0x7a5230, 0x8f8a84].map(c => new THREE.Color(c)),
  4: [0xe3b08a, 0xc98f68, 0xa86f4b, 0x7d4e33, 0x54331f, 0xefc4a3].map(c => new THREE.Color(c)),
};
const LE = ['getX', 'getY', 'getZ', 'getW'];
const LONGE = 15, FUSAO = 0.22, folga = () => new Promise(r => setTimeout(r, 0));

function corMedia(tex) {                                                               // tecido estampado -> uma cor só: com poucos vértices, a estampa viraria manchas esticadas
  const im = tex?.image; if (!im) return null; const S = 32, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, S, S); const d = g.getImageData(0, 0, S, S).data, k = new THREE.Color(), s = new THREE.Color(0, 0, 0);
  for (let i = 0; i < d.length; i += 4) s.add(k.setRGB(d[i] / 255, d[i + 1] / 255, d[i + 2] / 255, THREE.SRGBColorSpace)); return s.multiplyScalar(4 / d.length);
}

/** junta as malhas do personagem numa geometria só; as duas versões (perto e longe) usam os mesmos vértices */
function juntar(obj) {
  const M = []; obj.traverse(o => { if (o.isSkinnedMesh) M.push(o); }); const nV = M.reduce((a, m) => a + m.geometry.attributes.position.count, 0), ossos = M[0].skeleton.bones;
  const pos = new Float32Array(nV * 3), nor = new Float32Array(nV * 3), cor = new Float32Array(nV * 3), osso = new Uint8Array(nV * 4), peso = new Float32Array(nV * 4), marca = new Uint8Array(nV * 4), ind = [], indL = [], soma = [0, 1, 2, 3, 4].map(() => [0, 0, 0, 0]);
  const cabeca = ossos.map(b => { for (let o = b; o; o = o.parent) if (o.name === 'Cabeca') return 1; return 0; }); let b0 = 0; const c = new THREE.Color();
  for (const m of M) {
    const g = m.geometry, A = g.attributes, n = A.position.count, mt = m.material, nome = mt.name.replace(/\.\d+$/, ''), z = zonaDe(nome), le = corMedia(mt.map), mapa = m.skeleton.bones.map(b => ossos.indexOf(b));
    for (let i = 0; i < n; i++) {
      const k = b0 + i; pos.set([A.position.getX(i), A.position.getY(i), A.position.getZ(i)], k * 3); nor.set([A.normal.getX(i), A.normal.getY(i), A.normal.getZ(i)], k * 3);
      c.copy(mt.color); if (A.color && mt.vertexColors) { c.r *= A.color.getX(i); c.g *= A.color.getY(i); c.b *= A.color.getZ(i); } if (le) c.multiply(le);
      cor.set([c.r, c.g, c.b], k * 3); const s = soma[z]; s[0] += c.r; s[1] += c.g; s[2] += c.b; s[3]++;
      let cab = 0; for (let j = 0; j < 4; j++) { const w = A.skinWeight[LE[j]](i), o = mapa[A.skinIndex[LE[j]](i)]; osso[k * 4 + j] = o; peso[k * 4 + j] = w; cab += w * cabeca[o]; }
      marca[k * 4] = z; marca[k * 4 + 1] = Math.round(cab * 255);
    }
    const ix = g.index, q = ix ? ix.count : n, solta = SOLTA.test(nome); for (let i = 0; i < q; i++) { const v = b0 + (ix ? ix.getX(i) : i); ind.push(v); if (!solta) indL.push(v); }
    b0 += n;
  }
  const media = soma.map(s => s[3] ? new THREE.Color(s[0] / s[3], s[1] / s[3], s[2] / s[3]) : null);
  for (let k = 0; k < nV; k++) { const m = media[marca[k * 4]]; if (marca[k * 4]) for (let j = 0; j < 3; j++) cor[k * 3 + j] /= Math.max(0.004, m.toArray()[j]); }     // zonas que trocam de cor guardam só a variação
  const attr = { position: new THREE.BufferAttribute(pos, 3), normal: new THREE.BufferAttribute(nor, 3), color: new THREE.BufferAttribute(cor, 3), osso: new THREE.BufferAttribute(osso, 4), peso: new THREE.BufferAttribute(peso, 4), marca: new THREE.BufferAttribute(marca, 4) };
  const I = new Uint32Array(ind), L = new Uint32Array(indL); let longe = L; try { longe = MeshoptSimplifier.simplify(L, pos, 3, Math.floor(ind.length * 0.15 / 3) * 3, 0.06)[0]; } catch (e) { console.warn('multidão: sem versão de longe', e); }
  return { attr, perto: I, longe, media, ossos, inversas: M[0].skeleton.boneInverses };
}

/** grava as animações: cada linha da textura é um quadro, cada osso ocupa 3 pontos (matriz 3x4) */
async function gravar(p, G) {
  const nO = G.ossos.length, larg = nO * 3, linhas = [], faixas = {}, m = new THREE.Matrix4(), peE = G.ossos.findIndex(b => b.name === 'PeE'), v = new THREE.Vector3();
  for (const [k, [nome, fps, repete]] of Object.entries(CLIPES)) {
    const clip = await obterClipeUniversal(p.obj, nome), dur = clip.duration, n = Math.max(2, Math.round(dur * fps) + (repete ? 0 : 1)), mx = new THREE.AnimationMixer(p.obj), a = mx.clipAction(clip); if (!repete) { a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; } a.play();
    const ini = linhas.length, pe = []; for (let i = 0; i < n; i++) {
      /* o último instante do clipe volta para a pose de descanso: para um pouco antes */ mx.setTime(repete ? dur * i / n : (dur - 0.08) * i / (n - 1)); p.obj.updateMatrixWorld(true); const l = new Uint16Array(larg * 4);
      for (let o = 0; o < nO; o++) { const e = m.multiplyMatrices(G.ossos[o].matrixWorld, G.inversas[o]).elements; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) l[(o * 3 + r) * 4 + c] = THREE.DataUtils.toHalfFloat(e[c * 4 + r]); }
      linhas.push(l); if (peE >= 0) { G.ossos[peE].getWorldPosition(v); pe.push([v.y, v.z]); }
    }
    // velocidade natural do passo: quanto o pé anda para trás enquanto está no chão (para não escorregar)
    let vel = 0; if (['andar', 'trotar'].includes(k) && pe.length) { const y0 = Math.min(...pe.map(q => q[0])), y1 = Math.max(...pe.map(q => q[0])), S = []; pe.forEach((q, i) => { const w = pe[(i + 1) % n]; if (q[0] < y0 + (y1 - y0) * 0.22 && w[1] < q[1]) S.push((q[1] - w[1]) * n / dur); }); S.sort((a, b) => a - b); vel = S[S.length >> 1] || 0; }
    faixas[k] = { ini, n, dur, repete, vel }; mx.stopAllAction(); mx.uncacheRoot(p.obj); await folga();
  }
  const d = new Uint16Array(larg * 4 * linhas.length); linhas.forEach((l, i) => d.set(l, i * larg * 4)); const tx = new THREE.DataTexture(d, larg, linhas.length, THREE.RGBAFormat, THREE.HalfFloatType); tx.needsUpdate = true; return { tx, faixas };
}

const VERT_DEF = `uniform highp sampler2D tOssos; uniform float nuca; uniform vec3 pivo; attribute vec4 osso; attribute vec4 peso; attribute vec4 marca;
attribute vec4 iPos; attribute vec4 iPose; attribute vec4 iCor1; attribute vec4 iCor2; attribute vec4 iCor3; attribute vec4 iCor4;
vec4 mL0, mL1, mL2;
void ossoSoma(float o, float w, int a, int b, float k) { if (w < 0.004) return; int c = int(o + 0.5) * 3;
  mL0 += w * mix(texelFetch(tOssos, ivec2(c, a), 0), texelFetch(tOssos, ivec2(c, b), 0), k); mL1 += w * mix(texelFetch(tOssos, ivec2(c + 1, a), 0), texelFetch(tOssos, ivec2(c + 1, b), 0), k); mL2 += w * mix(texelFetch(tOssos, ivec2(c + 2, a), 0), texelFetch(tOssos, ivec2(c + 2, b), 0), k); }
vec3 giraY(vec3 p, float a) { float s = sin(a), c = cos(a); return vec3(c * p.x + s * p.z, p.y, c * p.z - s * p.x); }
`;
function material(tx, nuca, pivo) {
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true }); mat.name = 'multidao';
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, mat.userData.u);
    sh.vertexShader = VERT_DEF + sh.vertexShader
      .replace('#include <color_vertex>', `#include <color_vertex>
        { float z = marca.x; vColor.rgb *= z < 0.5 ? vec3(1.0) : z < 1.5 ? iCor1.rgb : z < 2.5 ? iCor2.rgb : z < 3.5 ? iCor3.rgb : iCor4.rgb; }`)
      .replace('#include <beginnormal_vertex>', `mL0 = mL1 = mL2 = vec4(0.0); int qA = int(iPose.x + 0.5), qB = int(iPose.y + 0.5);
        ossoSoma(osso.x, peso.x, qA, qB, iPose.z); ossoSoma(osso.y, peso.y, qA, qB, iPose.z); ossoSoma(osso.z, peso.z, qA, qB, iPose.z); ossoSoma(osso.w, peso.w, qA, qB, iPose.z);
        vec3 objectNormal = normalize(vec3(dot(mL0.xyz, normal), dot(mL1.xyz, normal), dot(mL2.xyz, normal))); float gCab = iCor4.w * marca.y / 255.0; if (gCab != 0.0) objectNormal = giraY(objectNormal, gCab); objectNormal = giraY(objectNormal, iPos.w);`)
      .replace('#include <begin_vertex>', `vec4 p4 = vec4(position, 1.0); vec3 transformed = vec3(dot(mL0, p4), dot(mL1, p4), dot(mL2, p4)) / max(0.001, peso.x + peso.y + peso.z + peso.w);
        if (gCab != 0.0) { int cc = int(nuca + 0.5) * 3; vec4 v4 = vec4(pivo, 1.0); vec3 pv = vec3(dot(texelFetch(tOssos, ivec2(cc, qB), 0), v4), dot(texelFetch(tOssos, ivec2(cc + 1, qB), 0), v4), dot(texelFetch(tOssos, ivec2(cc + 2, qB), 0), v4)); transformed = pv + giraY(transformed - pv, gCab); }
        transformed = giraY(transformed * iPose.w, iPos.w) + iPos.xyz;`);
  };
  mat.userData.u = { tOssos: { value: tx }, nuca: { value: nuca }, pivo: { value: pivo } }; mat.customProgramCacheKey = () => 'multidao1';
  return pintar(mat, true);
}

class Modelo {
  constructor(G, B, max, grupo) {
    this.faixas = B.faixas; this.media = G.media; this.max = max; const iN = G.ossos.findIndex(b => b.name === 'Cabeca'), pv = new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().copy(G.inversas[iN]).invert());
    const mat = material(B.tx, iN, pv); this.tris = [G.perto.length / 3, G.longe.length / 3];
    this.nivel = [G.perto, G.longe].map(ix => {
      const g = new THREE.InstancedBufferGeometry(); for (const k in G.attr) g.setAttribute(k, G.attr[k]); g.setIndex(new THREE.BufferAttribute(G.attr.position.count < 65536 ? new Uint16Array(ix) : ix, 1));
      const a = {}; for (const k of ['iPos', 'iPose', 'iCor1', 'iCor2', 'iCor3', 'iCor4']) { a[k] = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a[k].setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a[k]); }
      g.instanceCount = 0; const m = new THREE.Mesh(g, mat); m.name = 'multidao'; m.frustumCulled = false; m.matrixAutoUpdate = false; m.castShadow = m.receiveShadow = false; m.raycast = () => {}; m.visible = false; grupo.add(m); return { g, a, m, n: 0 };
    });
  }
}

export class Multidao {
  constructor({ grupo, base, malha, colidir, piso }) {
    this.grupo = new THREE.Group(); this.grupo.name = 'Multidao'; this.grupo.matrixAutoUpdate = false; grupo.add(this.grupo); this.base = base; this.povo = new Povo({ malha, colidir, piso, tipos: TIPOS.length }); this.modelos = []; this.lista = []; this.pronta = false; this.quer = [0, 45, 60]; this.mundo = null; this.visiveis = 0; this.feitos = 0;
    const s = document.createElement('canvas'); s.width = s.height = 64; const g = s.getContext('2d'), gr = g.createRadialGradient(32, 32, 3, 32, 32, 31); gr.addColorStop(0, 'rgba(0,0,0,.55)'); gr.addColorStop(.5, 'rgba(0,0,0,.26)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    this.sombra = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.15, 1.15).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(s), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 80);
    this.sombra.frustumCulled = false; this.sombra.count = 0; this.sombra.raycast = () => {}; this.sombra.matrixAutoUpdate = false; this.grupo.add(this.sombra); this._m = new THREE.Matrix4();
  }
  /** carrega os modelos em segundo plano, um por vez, sem travar o jogo. quantos: a qualidade Leve usa menos modelos (menos download e memória) */
  carregar(quantos = TIPOS.length) {
    this.querTipos = Math.max(this.querTipos || 0, Math.min(quantos, TIPOS.length));
    return this._prom ??= (async () => {
      await MeshoptSimplifier.ready;
      while (this.feitos < this.querTipos) {
        const arq = TIPOS[this.feitos++];
        try { const p = await Personagem.carregar(`${this.base}/personagens/elenco/npc/${arq}.glb`); p.obj.position.set(0, 0, 0); p.obj.updateMatrixWorld(true); const G = juntar(p.obj); await folga(); const B = await gravar(p, G); this.modelos.push(Object.assign(new Modelo(G, B, 24, this.grupo), { arq })); p.obj.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } }); }
        catch (e) { console.warn('multidão: modelo pulado', arq, e); }
        await folga();
      }
      if (!this.modelos.length) throw new Error('nenhum modelo da multidão carregou');
      this.povo.tipos = this.modelos.length; for (const n of this.povo.gente) { n.tipo = n.id % this.modelos.length; n.cor = n.anim = null; } this.pronta = true; this._aplica();
    })().finally(() => { this._prom = null; if (this.feitos < this.querTipos) return this.carregar(this.querTipos); });
  }
  definir(quantos, raio, visao, tipos) { this.quer = [quantos, raio, visao]; if (this.pronta) this._aplica(); return this.carregar(tipos); }
  _aplica() {
    this.povo.definir(...this.quer); const L = this.povo.gente; this.lista.length = 0;
    for (const n of L) {
      if (!n.cor) this._veste(n);
      if (!n.p) { n.p = { obj: Object.assign(new THREE.Object3D(), { visible: false }) }; n.multidao = true; }                                   // mesma forma que os poderes, os cães e os carros já esperam (n.p.obj.position / visible)
      this.lista.push(n);
    }
  }
  _veste(n) {
    const R = this.povo.R, M = this.modelos[n.tipo % this.modelos.length], farda = M.arq === 'policial', pega = (z, chance) => !M.media[z] ? new THREE.Color(1, 1, 1) : R() < chance ? PALETA[z][(R() * PALETA[z].length) | 0] : M.media[z];
    n.cor = [null, farda ? M.media[1] : pega(1, 0.85), farda ? (M.media[2] || PALETA[2][0]) : pega(2, 0.8), M.arq === 'velha' ? M.media[3] : pega(3, 0.8), pega(4, 0.75)]; n.esc = 0.95 + R() * 0.1; n.anim = null;
  }
  passo(dt, x, z, vista) {
    if (!this.pronta || dt <= 0) return; const j = this.mundo?.() || {}; this.povo.passo(dt, { x, z, ...j, vista }); if (j.monstro && Math.hypot(j.monstro.x - x, j.monstro.z - z) < 90) this.povo.perigo(j.monstro.x, j.monstro.z, 26, 2);
    for (const n of this.lista) { const o = n.p.obj; o.position.set(n.x, n.y, n.z); o.rotation.y = n.ry; if (!n.ativo) o.visible = false; else this._anima(n, dt); }
  }
  _anima(n, dt) {
    const F = this.modelos[n.tipo % this.modelos.length].faixas, v = n.anda || 0; let k = 'parado', vel = 1;
    if (n.estado === 'caido') k = 'cair'; else if (n.estado === 'levantar') { k = 'cair'; vel = -F.cair.dur / 1.5; }
    else if (n.estado === 'acuado') k = 'acuado'; else if (v > 2.7) { k = 'trotar'; vel = v / (F.trotar.vel || 3); } else if (v > 0.25) { k = 'andar'; vel = v / (F.andar.vel || 1.4); }
    else if (n.estado === 'parado') k = n.gesto && F[n.gesto] ? n.gesto : 'parado';
    if (k === 'andar' || k === 'trotar') vel = Math.max(0.55, Math.min(2, vel / n.esc));
    let a = n.anim; if (!a) a = n.anim = { k, t: k === 'cair' ? 0 : n.passo * 7 % F[k].dur, ant: null, tAnt: 0, m: 1 };
    // troca de animação só se o pedido se mantém por um instante (evita tremer entre andar e parar)
    if (a.k !== k) { a.espera = (a.espera || 0) + dt; if (a.espera > (k === 'cair' ? 0 : 0.07)) { const passada = F[a.k].vel && F[k].vel; a.ant = a.k; a.tAnt = a.t; a.t = passada ? a.t / F[a.k].dur * F[k].dur : k === 'cair' ? 0 : n.passo * 7 % F[k].dur; a.k = k; a.m = 0; a.espera = 0; } else vel = 1; } else a.espera = 0;
    a.t += dt * vel; const f = F[a.k]; if (f.repete) a.t = ((a.t % f.dur) + f.dur) % f.dur; else a.t = Math.max(0, Math.min(f.dur, a.t)); if (a.m < 1) a.m = Math.min(1, a.m + dt / FUSAO);
  }
  /** depois da câmera: escolhe quem aparece e enche os lotes. ve(x, y, z) devolve se está na tela */
  desenhar(ve, cam) {
    if (!this.pronta) return 0; for (const M of this.modelos) M.nivel[0].n = M.nivel[1].n = 0; let ns = 0;
    for (const n of this.lista) {
      const o = n.p.obj; if (!n.ativo || !n.anim || !(o.visible = !!ve(n.x, n.y, n.z))) { o.visible = false; continue; }
      const M = this.modelos[n.tipo % this.modelos.length], d = Math.hypot(n.x - cam.x, n.y + 1 - cam.y, n.z - cam.z), perto = d < (n.perto ? LONGE + 1.5 : LONGE); n.perto = perto; const N = M.nivel[perto ? 0 : 1]; if (N.n >= M.max) { o.visible = false; continue; }
      const i = N.n++, a = N.a, A = n.anim, f = M.faixas[A.k]; let q0, q1, m;
      const quad = (f, t) => f.repete ? t / f.dur * f.n : t / f.dur * (f.n - 1);
      if (A.m < 1 && A.ant) { const g = M.faixas[A.ant]; q0 = g.ini + Math.min(g.n - 1, Math.round(quad(g, A.tAnt)) % g.n); q1 = f.ini + Math.min(f.n - 1, Math.round(quad(f, A.t)) % f.n); m = A.m * A.m * (3 - 2 * A.m); }
      else { const q = quad(f, A.t), b = Math.min(f.n - 1, Math.floor(q)); q0 = f.ini + b; q1 = f.ini + (f.repete ? (b + 1) % f.n : Math.min(f.n - 1, b + 1)); m = q - b; }
      a.iPos.setXYZW(i, n.x, n.y, n.z, n.ry); a.iPose.setXYZW(i, q0, q1, m, n.esc); const c = n.cor; for (let z = 1; z < 5; z++) a['iCor' + z].setXYZW(i, c[z].r, c[z].g, c[z].b, z === 4 ? n.olhar : 0);
      if (ns < 80) this.sombra.setMatrixAt(ns++, this._m.makeTranslation(n.x, n.y + 0.015, n.z));
    }
    let v = 0; for (const M of this.modelos) for (const N of M.nivel) { N.g.instanceCount = N.n; N.m.visible = N.n > 0; v += N.n; if (N.n) for (const k in N.a) { const b = N.a[k]; b.clearUpdateRanges?.(); b.needsUpdate = true; } }
    this.sombra.count = ns; this.sombra.visible = ns > 0; this.sombra.instanceMatrix.needsUpdate = true; return this.visiveis = v;
  }
  info() { const e = {}; for (const n of this.povo.gente) if (n.ativo) e[n.estado] = (e[n.estado] || 0) + 1; return { pronta: this.pronta, total: this.povo.gente.length, visiveis: this.visiveis, estados: e, tris: this.modelos.map(m => [m.arq, ...m.tris]), nos: this.povo.malha.length }; }
}
