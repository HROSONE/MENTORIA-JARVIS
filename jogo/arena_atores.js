// ARENA HRYZ, heróis na tela: um modelo leve por herói, repetido nos dois times, com os movimentos da biblioteca universal.
// O golpe mexe só da cintura para cima: as pernas continuam correndo enquanto ele bate.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { instalarAnimacoesUniversal } from '../videos/biblioteca3d/animacoes/universal.js';
import { HEROIS } from './arena_herois.js';
const PERNAS = /^(pelvis|thigh|calf|foot|ball|Quadril|Coxa|Canela|Pe[ED]|Ponteira|Root|Raiz)/, giro = (de, para, k) => { let d = (para - de) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return de + d * Math.min(1, k); };
export const GESTOS = {
  guerreiro_hryz: { parado: 'Sword_Idle', corre: 'Jog_Fwd_Loop', bate: ['Punch_Cross', 'Melee_Hook'], h: ['Punch_Cross', 'Melee_Hook', null], escolha: 'Idle_FoldArms_Loop' },
  kael: { parado: 'Idle_Loop', corre: 'Jog_Fwd_Loop', bate: ['Punch_Jab', 'Punch_Cross', 'Melee_Hook'], atira: 'Spell_Simple_Shoot', h: [null, null, null], escolha: 'Idle_Loop' },
  ben: { parado: 'Idle_Loop', corre: 'Jog_Fwd_Loop', bate: ['Punch_Cross'], h: [null, null, null], escolha: 'Idle_Loop' },
  velocista: { parado: 'Idle_Loop', corre: 'Sprint_Loop', bate: ['Punch_Jab', 'Punch_Cross', 'Melee_Hook'], h: ['Punch_Jab', null, 'Melee_Hook'], escolha: 'Idle_FoldArms_Loop' },
};
const COMUNS = ['OverhandThrow', 'Crouch_Idle_Loop', 'Jump_Loop', 'Death01', 'Dance_Loop', 'Sprint_Loop'], VEL_CLIPE = { Jog_Fwd_Loop: 4.6, Sprint_Loop: 7.2 }, molde = new Map();
export async function moldeHeroi(id) {
  if (!molde.has(id)) molde.set(id, (async () => {
    const g = await new GLTFLoader().loadAsync(HEROIS[id].arena), G = GESTOS[id], inst = { obj: g.scene, clipes: [] }; await instalarAnimacoesUniversal(inst, { preCarregar: [...new Set([G.parado, G.corre, G.escolha, ...G.bate, ...G.h.filter(Boolean), ...(G.atira ? [G.atira] : []), ...COMUNS])] });
    const clipes = {}; for (const c of inst.clipes) { clipes[c.name] = c; clipes[c.name + '+'] = new THREE.AnimationClip(c.name + '+', c.duration, c.tracks.filter(t => !PERNAS.test(t.name))); } inst.mixer.stopAllAction();
    g.scene.traverse(o => { if (o.isMesh) { o.frustumCulled = false; const f = HEROIS[id].fosco; o.material.envMapIntensity = f ? .8 : 1.35; if (f) { o.material.roughness = 1; o.material.color.setScalar(f); } o.material.emissiveIntensity = 1.4; } }); return { cena: g.scene, clipes };
  })().catch(e => { molde.delete(id); throw e; }));
  return molde.get(id);
}
const BRACO = { omr: /^(upperarm_r|BracoD)$/, cor: /^(lowerarm_r|AntebracoD)$/, mar: /^(hand_r|MaoD)$/, oml: /^(upperarm_l|BracoE)$/, col: /^(lowerarm_l|AntebracoE)$/, mal: /^(hand_l|MaoE)$/ }, V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), V3 = new THREE.Vector3(), V4 = new THREE.Vector3(), V5 = new THREE.Vector3(), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), Q3 = new THREE.Quaternion();
export class Ator {
  constructor(id, m, escala = 1.42) { this.id = id; this.G = GESTOS[id]; this.obj = new THREE.Group(); this.corpo = clone(m.cena); this.corpo.scale.multiplyScalar(escala); this.obj.add(this.corpo); this._raioX(); this.mx = new THREE.AnimationMixer(this.corpo); this.c = m.clipes; this.base = null; this.ry = 0; this.golpes = 0; this.vel = 0; this.sorte = Math.random() * 3; this.gesto = null; this.peso = 0; this.B = {}; this.corpo.traverse(o => { if (!o.isBone) return; for (const [k, r] of Object.entries(BRACO)) if (r.test(o.name)) this.B[k] = o; }); }
  /** braço apontado para uma direção do mundo, por cima da animação (k = força) */
  _aponta(lado, dir, k, dobra) {
    const B = this.B, L = [[B['om' + lado], B['co' + lado]], [B['co' + lado], B['ma' + lado]]]; for (let i = 0; i < 2; i++) { const [o, f] = L[i]; if (!o || !f) return; o.updateWorldMatrix(true, false); f.updateWorldMatrix(false, false); const a = V1.setFromMatrixPosition(o.matrixWorld), d = V2.setFromMatrixPosition(f.matrixWorld).sub(a).normalize(), alvo = V3.copy(dir); if (dobra) alvo.addScaledVector(dobra, i ? 1 : -1).normalize(); Q1.setFromUnitVectors(d, alvo); o.getWorldQuaternion(Q2); Q3.copy(Q2).premultiply(Q1); o.parent.getWorldQuaternion(Q1).invert(); Q3.premultiply(Q1); o.quaternion.slerp(Q3, k); }
  }
  /** onde está a mão direita (de lá sai a corrente do Ben) */
  maoD(v) { const m = this.B.mar; if (!m) return v.copy(this.obj.position).setY(this.obj.position.y + 1.4); m.updateWorldMatrix(true, false); return v.setFromMatrixPosition(m.matrixWorld); }
  /** de onde sai o poder: o meio das duas mãos */
  maos(v) { const B = this.B; if (!B.mar || !B.mal) return v.copy(this.obj.position).setY(this.obj.position.y + 1.9); B.mar.updateWorldMatrix(true, false); B.mal.updateWorldMatrix(true, false); return v.setFromMatrixPosition(B.mar.matrixWorld).add(V1.setFromMatrixPosition(B.mal.matrixWorld)).multiplyScalar(.5); }
  /** silhueta lisa que só aparece onde uma torre ou uma pedra tampa o herói: ninguém se perde atrás do cenário */
  _raioX() { this.matX = new THREE.MeshBasicMaterial({ color: 0x2f6fae, depthFunc: THREE.GreaterDepth, depthWrite: false, toneMapped: false, fog: false }); const L = []; this.corpo.traverse(o => { if (o.isMesh) L.push(o); }); for (const o of L) { o.renderOrder = 2; const x = o.isSkinnedMesh ? new THREE.SkinnedMesh(o.geometry, this.matX) : new THREE.Mesh(o.geometry, this.matX); if (o.isSkinnedMesh) x.bind(o.skeleton, o.bindMatrix); x.frustumCulled = false; x.castShadow = false; x.renderOrder = 1; x.position.copy(o.position); x.quaternion.copy(o.quaternion); x.scale.copy(o.scale); o.parent.add(x); } }
  _base(nome, { fade = .16, uma = false, vel = 1 } = {}) { if (this.nomeBase === nome) { this.base.timeScale = vel; return; } const a = this.mx.clipAction(this.c[nome]); a.reset(); a.setLoop(uma ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = uma; a.timeScale = vel; a.setEffectiveWeight(1); if (!uma) a.time = this.sorte % a.getClip().duration; if (this.base) this.base.crossFadeTo(a, fade, false); a.play(); this.base = a; this.nomeBase = nome; }
  /** golpe por cima do que as pernas estiverem fazendo; dura `s` segundos */
  golpe(nome, s = .5) { const c = this.c[nome + '+']; if (!c) return; if (this.cima) this.cima.fadeOut(.05); const a = this.mx.clipAction(c); a.reset(); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; a.timeScale = c.duration / s; a.setEffectiveWeight(24); a.play(); this.cima = a; this.cimaAte = s; }
  ataca(cad, tiro = false, forte = false) { if (forte) { this.golpe('Melee_Hook', .42); return; } if (tiro && this.G.atira) { this.golpe(this.G.atira, Math.min(.5, .8 / cad)); return; } this.golpe(this.G.bate[this.golpes++ % this.G.bate.length], Math.min(.62, .85 / cad)); }
  habilidade(i) { const n = this.G.h[i]; if (n) this.golpe(n, i === 2 ? .7 : .5); }
  atualizar(dt, { andando = false, vel = 5, ry = null, morto = false, voo = false, fim = false, escolha = false, laser = false, ergue = 0, corda = null } = {}) {
    if (morto) this._base('Death01', { uma: true, fade: .1, vel: 1.3 }); else if (fim) this._base('Dance_Loop'); else if (escolha) this._base(this.G.escolha); else if (ergue && ergue < .4) this._base('Crouch_Idle_Loop', { fade: .1 }); else if (voo) this._base('Jump_Loop', { fade: .08 }); else if (andando) { const n = vel > 7.4 ? 'Sprint_Loop' : this.G.corre; this._base(n, { fade: .12, vel: vel / VEL_CLIPE[n] / 1.25 }); } else this._base(this.G.parado, { fade: .18 });
    if (this.cima) { this.cimaAte -= dt; if (this.cimaAte <= .1 && !this.sai) { this.cima.fadeOut(.1); this.sai = true; } if (this.cimaAte <= 0) { this.cima.stop(); this.cima = null; } } if (!this.cima) this.sai = false;
    if (ry != null) this.ry = giro(this.ry, ry, dt * 14); this.obj.rotation.y = this.ry; this.mx.update(dt);
    if (corda && !morto) { this.obj.updateMatrixWorld(true); this._aponta('r', corda.dir, corda.k * .96, V5.set(0, -.10, 0)); }   // braço que gira, joga ou segura a corrente
    const g = laser ? 'laser' : ergue ? 'ergue' : null; if (g) this.gesto = g; this.peso = Math.max(0, Math.min(1, this.peso + (g ? dt * 11 : -dt * 7))); if (this.peso > 0 && !morto) {             // mãos à frente soltando o laser, ou agarrando o chão e erguendo a rocha
      const s = Math.sin(this.ry), c = Math.cos(this.ry), k = this.peso; this.obj.updateMatrixWorld(true); if (this.gesto === 'laser') for (const [l, d] of [['r', 1], ['l', -1]]) this._aponta(l, V4.set(s + c * d * .20, -.06, c - s * d * .20).normalize(), k, V5.set(-c * d * .16, .05, s * d * .16));
      else { if (ergue) this.sobe = ergue; const q = Math.min(1, Math.max(0, ((this.sobe || 1) - .3) / .4)), e = q * q * (3 - 2 * q); for (const [l, d] of [['r', 1], ['l', -1]]) this._aponta(l, V4.set(s * (1 - e) + s * .12 - c * d * (.34 - .1 * e), -.75 + 1.75 * e, c * (1 - e) + c * .12 + s * d * (.34 - .1 * e)).normalize(), k, V5.set(-c * d * .22 * e, .02, s * d * .22 * e)); }
    }
  }
}
