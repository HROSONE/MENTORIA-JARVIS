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
  kael: { parado: 'Idle_Loop', corre: 'Jog_Fwd_Loop', bate: ['Punch_Jab', 'Punch_Cross'], h: ['Punch_Cross', null, 'OverhandThrow'], escolha: 'Idle_Loop' },
  velocista: { parado: 'Idle_Loop', corre: 'Sprint_Loop', bate: ['Punch_Jab', 'Punch_Cross', 'Melee_Hook'], h: ['Punch_Jab', null, 'Melee_Hook'], escolha: 'Idle_FoldArms_Loop' },
};
const COMUNS = ['Jump_Loop', 'Death01', 'Dance_Loop', 'Sprint_Loop'], VEL_CLIPE = { Jog_Fwd_Loop: 4.6, Sprint_Loop: 7.2 }, molde = new Map();
export async function moldeHeroi(id) {
  if (!molde.has(id)) molde.set(id, (async () => {
    const g = await new GLTFLoader().loadAsync(HEROIS[id].arena), G = GESTOS[id], inst = { obj: g.scene, clipes: [] }; await instalarAnimacoesUniversal(inst, { preCarregar: [...new Set([G.parado, G.corre, G.escolha, ...G.bate, ...G.h.filter(Boolean), ...COMUNS])] });
    const clipes = {}; for (const c of inst.clipes) { clipes[c.name] = c; clipes[c.name + '+'] = new THREE.AnimationClip(c.name + '+', c.duration, c.tracks.filter(t => !PERNAS.test(t.name))); } inst.mixer.stopAllAction();
    g.scene.traverse(o => { if (o.isMesh) { o.frustumCulled = false; o.material.envMapIntensity = 1.35; o.material.emissiveIntensity = 1.4; } }); return { cena: g.scene, clipes };
  })().catch(e => { molde.delete(id); throw e; }));
  return molde.get(id);
}
export class Ator {
  constructor(id, m, escala = 1.42) { this.id = id; this.G = GESTOS[id]; this.obj = new THREE.Group(); this.corpo = clone(m.cena); this.corpo.scale.multiplyScalar(escala); this.obj.add(this.corpo); this._raioX(); this.mx = new THREE.AnimationMixer(this.corpo); this.c = m.clipes; this.base = null; this.ry = 0; this.golpes = 0; this.vel = 0; this.sorte = Math.random() * 3; }
  /** silhueta lisa que só aparece onde uma torre ou uma pedra tampa o herói: ninguém se perde atrás do cenário */
  _raioX() { this.matX = new THREE.MeshBasicMaterial({ color: 0x2f6fae, depthFunc: THREE.GreaterDepth, depthWrite: false, toneMapped: false, fog: false }); const L = []; this.corpo.traverse(o => { if (o.isMesh) L.push(o); }); for (const o of L) { o.renderOrder = 2; const x = o.isSkinnedMesh ? new THREE.SkinnedMesh(o.geometry, this.matX) : new THREE.Mesh(o.geometry, this.matX); if (o.isSkinnedMesh) x.bind(o.skeleton, o.bindMatrix); x.frustumCulled = false; x.castShadow = false; x.renderOrder = 1; x.position.copy(o.position); x.quaternion.copy(o.quaternion); x.scale.copy(o.scale); o.parent.add(x); } }
  _base(nome, { fade = .16, uma = false, vel = 1 } = {}) { if (this.nomeBase === nome) { this.base.timeScale = vel; return; } const a = this.mx.clipAction(this.c[nome]); a.reset(); a.setLoop(uma ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = uma; a.timeScale = vel; a.setEffectiveWeight(1); if (!uma) a.time = this.sorte % a.getClip().duration; if (this.base) this.base.crossFadeTo(a, fade, false); a.play(); this.base = a; this.nomeBase = nome; }
  /** golpe por cima do que as pernas estiverem fazendo; dura `s` segundos */
  golpe(nome, s = .5) { const c = this.c[nome + '+']; if (!c) return; if (this.cima) this.cima.fadeOut(.05); const a = this.mx.clipAction(c); a.reset(); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; a.timeScale = c.duration / s; a.setEffectiveWeight(24); a.play(); this.cima = a; this.cimaAte = s; }
  ataca(cad) { this.golpe(this.G.bate[this.golpes++ % this.G.bate.length], Math.min(.62, .85 / cad)); }
  habilidade(i) { const n = this.G.h[i]; if (n) this.golpe(n, i === 2 ? .7 : .5); }
  atualizar(dt, { andando = false, vel = 5, ry = null, morto = false, voo = false, fim = false, escolha = false } = {}) {
    if (morto) this._base('Death01', { uma: true, fade: .1, vel: 1.3 }); else if (fim) this._base('Dance_Loop'); else if (escolha) this._base(this.G.escolha); else if (voo) this._base('Jump_Loop', { fade: .08 }); else if (andando) { const n = vel > 7.4 ? 'Sprint_Loop' : this.G.corre; this._base(n, { fade: .12, vel: vel / VEL_CLIPE[n] / 1.25 }); } else this._base(this.G.parado, { fade: .18 });
    if (this.cima) { this.cimaAte -= dt; if (this.cimaAte <= .1 && !this.sai) { this.cima.fadeOut(.1); this.sai = true; } if (this.cimaAte <= 0) { this.cima.stop(); this.cima = null; } } if (!this.cima) this.sai = false;
    if (ry != null) this.ry = giro(this.ry, ry, dt * 14); this.obj.rotation.y = this.ry; this.mx.update(dt);
  }
}
