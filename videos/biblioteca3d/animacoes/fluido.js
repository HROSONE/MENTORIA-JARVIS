// MOVIMENTO FLUIDO: passe de acabamento para personagens realistas (criarLucasReal / cinco_casos/js/gente.js).
// Antes de renderizar, toca a cena inteira sem desenhar (60 poses por segundo), guarda a pose de cada ator e trata o movimento como um animador:
//   1. alisa os cantos do movimento (arranque e parada sem tranco)
//   2. a cabeça chega antes do corpo nas viradas; braços, mãos e dedos chegam depois e assentam (mola com um pouco de sobra)
//   3. trava os pés no chão (sem patinar) e cria passos de verdade quando o corpo gira ou anda sem que as pernas mexam
//   4. joga o peso para a perna de apoio, respira e nunca fica cravado
// Tudo é função do tempo, então os quadros podem ser renderizados fora de ordem e em paralelo.
//
//   const quadro2 = fluir([P1, P2], quadro, dur);  await quadro2(t)
// Opções por ator em P.fl:  { pernas: true, vida: 1, mola: 1, guia: 0.6, suave: 0.05, maosFirmes: false, contato: { r: true, l: true } }
//   maosFirmes: braços não atrasam (segura arma ou vara com as duas mãos).   contato: a mão fica exatamente onde a cena a pôs (volante, porta, chão).
//   P.presos = [{ obj, osso, quando }]: objeto que acompanha o osso depois do tratamento.   P.depois = [t => …]: panos recalculados no fim.
// Fontes das técnicas: theorangeduck.com (trava dos pés, molas amortecidas), Kovar et al. 2002 (footskate cleanup), princípios de sobreposição e continuidade.
import * as THREE from 'three';

export const FLUIDO = { assando: false };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Qn = () => new THREE.Quaternion(), UP = V(0, 1, 0);
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), suave = u => { u = clamp(u); return u * u * u * (u * (6 * u - 15) + 10); };
const volta = a => Math.atan2(Math.sin(a), Math.cos(a));
const yawDe = q => { const f = V(0, 0, 1).applyQuaternion(q); return Math.atan2(f.x, f.z); };
/** média gaussiana de uma lista de vetores numéricos (bordas repetidas) */
function gauss(L, s) {
  if (s < 0.3) return L.map(a => a.slice()); const r = Math.ceil(s * 2.6), K = []; let S = 0; for (let i = -r; i <= r; i++) { const k = Math.exp(-i * i / (2 * s * s)); K.push(k); S += k; }
  const n = L.length, d = L[0].length; return L.map((_, i) => { const o = new Array(d).fill(0); for (let j = -r; j <= r; j++) { const a = L[clamp(i + j, 0, n - 1)], k = K[j + r] / S; for (let c = 0; c < d; c++) o[c] += a[c] * k; } return o; });
}
/** segue o alvo com mola de 2ª ordem: atrasa ~2z/w segundos, passa um pouco e assenta */
function mola(L, w, z, dt) { // passos menores quando a mola é dura (mola < 1): com 2 passos ela explodia e a cabeça virava para trás
  const d = L[0].length, x = L[0].slice(), v = new Array(d).fill(0), sub = Math.max(2, Math.ceil(w * dt / .5)), h = dt / sub, O = [];
  for (let i = 0; i < L.length; i++) { for (let k = 0; k < sub; k++) for (let c = 0; c < d; c++) { const a = w * w * (L[i][c] - x[c]) - 2 * z * w * v[c]; v[c] += a * h; x[c] += v[c] * h; } O.push(x.slice()); } return O;
}
// [frequência (rad/s), amortecimento] por osso: quanto mais longe do tronco, mais atrasa
const MOLAS = [[/^spine_03/, 70, 0.9], [/^neck/, 52, 0.85], [/^head/, 44, 0.8], [/^clavicle/, 60, 0.9], [/^upperarm/, 44, 0.8], [/^lowerarm/, 28, 0.66], [/^hand/, 20, 0.6], [/^(index|middle|ring|pinky|thumb)/, 24, 0.7]];
const ruido = (t, s) => 0.5 * Math.sin(t * 1.31 + s * 2.1) + 0.3 * Math.sin(t * 2.17 + s * 4.7) + 0.2 * Math.sin(t * 3.41 + s * 1.3);

function ler(P, ns) {
  P.grupo.updateMatrixWorld(true); const w = n => P.ossos[n].getWorldPosition(V());
  return { gp: P.grupo.position.clone(), gq: P.grupo.quaternion.clone(), q: ns.map(n => P.ossos[n].quaternion.toArray()), pp: P.ossos.pelvis.position.toArray(),
    pe: ['l', 'r'].map(s => ({ a: w('foot_' + s), b: w('ball_' + s), k: w('calf_' + s), h: w('thigh_' + s), q: P.ossos['foot_' + s].getWorldQuaternion(Qn()) })),
    mao: ['l', 'r'].map(s => ({ p: w('hand_' + s), q: P.ossos['hand_' + s].getWorldQuaternion(Qn()) })) };
}
function por(P, ns, gp, gq, q, pp) { P.grupo.position.copy(gp); P.grupo.quaternion.copy(gq); ns.forEach((n, i) => P.ossos[n].quaternion.fromArray(q[i]).normalize()); P.ossos.pelvis.position.fromArray(pp); P.grupo.updateMatrixWorld(true); }
const quatMundo = (b, q) => { b.quaternion.copy(b.parent.getWorldQuaternion(Qn()).invert().multiply(q)); b.updateMatrixWorld(true); };

/** separa a cena onde o ator muda de lugar de repente (corte de câmera): cada pedaço é tratado sozinho */
function tratar(P, R, fps, k0) {
  const C = [0]; for (let i = 1; i < R.length; i++) if (R[i].gp.distanceTo(R[i - 1].gp) * fps > 14 || Math.abs(volta(yawDe(R[i].gq) - yawDe(R[i - 1].gq))) > 0.7) C.push(i); C.push(R.length);
  let T = null; const med = { pes: [[], []], preso: [[], []], est: [] }; for (let k = 0; k + 1 < C.length; k++) { const x = tratarPedaco(P, R.slice(C[k], C[k + 1]), fps, k0); for (const f of [0, 1]) { med.pes[f].push(...P.medida.pes[f]); med.preso[f].push(...P.medida.preso[f]); } med.est.push(...P.medida.est); if (T) { T.out.push(...x.out); } else T = x; } P.medida = med; T.cortes = new Set(C.slice(1, -1)); return T;
}
function tratarPedaco(P, R, fps, k0) {
  const o = { pernas: true, vida: 1, mola: 1, guia: 0.6, suave: 0.05, maosFirmes: false, contato: null, ...(P.fl || {}) }, N = R.length, dt = 1 / fps, ns = Object.keys(P.ossos), sc = P.grupo.scale.x, sem = o.semente ?? k0 * 1.9 + 0.7;
  // 1. corpo inteiro: posição e giro sem cantos
  const gp = gauss(R.map(r => r.gp.toArray()), o.suave * fps), yw = [yawDe(R[0].gq)]; for (let i = 1; i < N; i++) yw.push(yw[i - 1] + volta(yawDe(R[i].gq) - yawDe(R[i - 1].gq)));
  const incl = R.map((r, i) => Qn().setFromAxisAngle(UP, -yw[i]).multiply(r.gq)), ys = gauss(yw.map(a => [a]), o.suave * fps * 1.2).map(a => a[0]), gq = ys.map((a, i) => Qn().setFromAxisAngle(UP, a).multiply(incl[i]));
  // 2. ossos: alisar e atrasar em cadeia
  const q = R.map(() => new Array(ns.length)); ns.forEach((n, j) => {
    const L = R.map(r => r.q[j].slice()); for (let i = 1; i < N; i++) { let d = 0; for (let c = 0; c < 4; c++) d += L[i][c] * L[i - 1][c]; if (d < 0) for (let c = 0; c < 4; c++) L[i][c] *= -1; }
    let S = gauss(L, 0.03 * fps * (o.suave / 0.05)); const m = MOLAS.find(m => m[0].test(n)), braco = /^(clav|upperarm|lowerarm|hand|index|middle|ring|pinky|thumb)/.test(n);
    if (m && o.mola && !(o.maosFirmes && braco)) S = mola(S, m[1] / o.mola, m[2], dt); for (let i = 0; i < N; i++) q[i][j] = S[i]; });
  const pp = gauss(R.map(r => r.pp), 0.03 * fps);
  // 3. pés: alvo cru levado para o corpo alisado
  const D = [0, 1].map(f => R.map((r, i) => { const inv = r.gq.clone().invert(), T = p => p.clone().sub(r.gp).applyQuaternion(inv).applyQuaternion(gq[i]).add(V(...gp[i])), e = r.pe[f], g = gq[i].clone().multiply(inv), polo = e.k.clone().sub(e.h.clone().add(e.a).multiplyScalar(0.5)).applyQuaternion(g); return { a: T(e.a), b: T(e.b), q: g.multiply(e.q), polo: polo.addScaledVector(V(Math.sin(ys[i]), 0, Math.cos(ys[i])), 0.06), alt: (e.b.y - r.gp.y), v: 0 }; }));
  const parado = [true, true], cont = [[], []]; const vg = R.map((_, i) => { const a = gp[Math.max(0, i - 1)], b = gp[Math.min(N - 1, i + 1)]; return Math.hypot(b[0] - a[0], b[2] - a[2]) / (2 * dt); });
  for (let f = 0; f < 2; f++) { const al = D[f].map(d => d.alt), or = al.slice().sort((a, b) => a - b), mn = or[Math.floor(N * 0.04)]; parado[f] = or[N - 1] - or[0] < 0.03 * sc;
    const c = D[f].map((d, i) => { const a = D[f][Math.max(0, i - 1)].b, b = D[f][Math.min(N - 1, i + 1)].b, v = Math.hypot(b.x - a.x, b.z - a.z) / (2 * dt); return parado[f] || (d.alt < mn + 0.035 * sc && v < 0.35 + 0.5 * vg[i]) ? 1 : 0; }); cont[f] = c.map((_, i) => { let s = 0; for (let k = -2; k <= 2; k++) s += c[clamp(i + k, 0, N - 1)]; return s >= 3; }); }
  const pe = [[], []], no = [[], []], E = [0, 1].map(f => ({ fase: 'preso', b: D[f][0].b.clone(), y: 0, off: V(), oy: 0, ult: -99 })), ja = Math.round(0.35 * fps), estI = R.map((_, i) => { for (let j = Math.max(0, i - ja); j <= Math.min(N - 1, i + ja); j++) if (!cont[0][j] || !cont[1][j]) return false; return true; });
  for (let i = 0; i < N; i++) for (const f of i % 2 ? [1, 0] : [0, 1]) { const e = E[f], d = D[f][i], yd = ys[i]; let b, y;                 // y = giro do pé em relação ao mundo (guarda o yaw do corpo em que ele pisou)
    if (e.y0 === undefined) e.y0 = yd;
    if (e.fase === 'passo') { const u = (i - e.i0) / e.n, s = suave(u), j = Math.min(N - 1, e.i0 + e.n); if (u >= 1) { e.fase = 'preso'; e.b = D[f][j].b.clone(); e.y0 = ys[j]; e.ult = i; b = e.b; y = e.y0; } else { const z = D[f][j].b; b = e.b.clone().lerp(z, s); b.y += (0.045 + 0.10 * Math.min(0.5, e.b.distanceTo(z))) * sc * Math.sin(Math.PI * Math.pow(u, 0.8)); y = e.y0 + (ys[j] - e.y0) * s; } }
    else if (cont[f][i]) { if (e.fase !== 'preso') { e.b = d.b.clone().add(e.off); e.b.y = d.b.y; e.y0 = yd + e.oy; e.fase = 'preso'; e.ult = i; } const er = Math.hypot(e.b.x - d.b.x, e.b.z - d.b.z), ey = volta(yd - e.y0), out = E[1 - f], est = estI[i];
      if (est && (er > 0.085 * sc || Math.abs(ey) > 0.38 || (i - e.ult > fps * 0.9 && vg[i] < 0.02 && (er > 0.035 * sc || Math.abs(ey) > 0.16))) && out.fase !== 'passo' && i - out.ult > 2) { e.fase = 'passo'; e.i0 = i; e.n = Math.round(clamp(0.40 - 0.10 * vg[i] - 0.03 * Math.abs(ey), 0.24, 0.42) * fps); b = e.b; y = e.y0; }
      else if (!est && er > 0.20 * sc) { e.off = e.b.clone().sub(d.b); e.oy = volta(e.y0 - yd); e.fase = 'ar'; b = d.b.clone().add(e.off); y = yd + e.oy; }
      else { b = e.b.clone(); b.y = parado[f] ? d.b.y : e.b.y + (d.b.y - e.b.y) * 0.5; y = e.y0; e.off = e.b.clone().sub(d.b).setY(0); e.oy = volta(e.y0 - yd); } }
    else { e.fase = 'ar'; const k = Math.exp(-dt / 0.07); e.off.multiplyScalar(k); e.oy *= k; b = d.b.clone().add(e.off); y = yd + e.oy; }
    pe[f].push([...b.toArray(), y]); no[f].push(e.fase === 'preso' ? 1 : 0); }
  const pl = pe.map(L => gauss(L, 0.022 * fps));
  // 4. peso: o quadril vai para a perna de apoio antes de o outro pé sair do chão (a média olha para os dois lados do tempo)
  const peso = gauss(R.map((_, i) => { if (!estI[i]) return [0, 0]; const a = pl[0][i], b = pl[1][i], wa = no[0][i] ? 1 : 0.0, wb = no[1][i] ? 1 : 0.0, s = wa + wb || 1, mx = (a[0] * wa + b[0] * wb) / s - (a[0] + b[0]) / 2, mz = (a[2] * wa + b[2] * wb) / s - (a[2] + b[2]) / 2; return [mx * 0.42, mz * 0.42]; }), 0.11 * fps);
  const quieto = gauss(R.map((_, i) => [clamp(1 - vg[i] * 2.5) * (estI[i] ? 1 : 0.3)]), 0.2 * fps).map(a => a[0] * o.vida), desce = [], out = [];
  const montar = i => {
    const t = i * dt, k = quieto[i], ld = Math.min(N - 1, i + Math.round(0.26 * fps)), gu = clamp(ys[ld] - ys[i], -0.85, 0.85) * o.guia, lat = V(Math.cos(ys[i]), 0, -Math.sin(ys[i])), sw = 0.020 * sc * k * ruido(t * 0.8, sem);
    por(P, ns, V(...gp[i]), gq[i], q[i], pp[i]); const pv = P.ossos.pelvis, w = pv.getWorldPosition(V()).add(V(peso[i][0], -0.004 * k * (1 + ruido(t * 0.7, sem + 3)), peso[i][1])).addScaledVector(lat, o.pernas ? sw : 0); if (desce[i]) w.y -= desce[i][0]; pv.position.copy(pv.parent.worldToLocal(w)); P.grupo.updateMatrixWorld(true);
    const rl = o.pernas ? sw / sc * 1.6 : 0; if (rl) { P.girar('pelvis', [0, 0, 1], -rl); P.girar('spine_02', [0, 0, 1], rl * 1.5); }
    if (Math.abs(gu) > 1e-3) { P.girar('spine_02', [0, 1, 0], gu * 0.22); P.girar('neck_01', [0, 1, 0], gu * 0.34); P.girar('head', [0, 1, 0], gu * 0.44); }
    if (o.vida) { const r = Math.sin(t * 1.65 + sem), r2 = Math.max(0, r); P.girar('spine_03', [1, 0, 0], -0.016 * o.vida * r); if (!o.maosFirmes) { P.girar('clavicle_l', [0, 0, 1], 0.014 * o.vida * r2); P.girar('clavicle_r', [0, 0, 1], -0.014 * o.vida * r2); } P.girar('neck_01', [0, 1, 0], 0.030 * k * ruido(t * 0.9, sem + 5)); P.girar('head', [1, 0, 0], 0.020 * k * ruido(t * 1.1, sem + 8) + 0.010 * o.vida * r); }
    P.grupo.updateMatrixWorld(true); };
  const alvo = (i, f) => { const d = D[f][i], x = pl[f][i], dy = volta(x[3] - ys[i]), g = Qn().setFromAxisAngle(UP, dy); return { a: d.a.clone().sub(d.b).applyQuaternion(g).add(V(x[0], x[1], x[2])), q: g.clone().multiply(d.q), polo: d.polo.clone().applyQuaternion(Qn().setFromAxisAngle(UP, dy * 0.6)) }; };
  let comp = null; if (o.pernas) { por(P, ns, R[0].gp, R[0].gq, R[0].q, R[0].pp); comp = ['l', 'r'].map(s => P.pos('thigh_' + s).distanceTo(P.pos('calf_' + s)) + P.pos('calf_' + s).distanceTo(P.pos('foot_' + s)));
    const nec = []; for (let i = 0; i < N; i++) { montar(i); let m = 0; for (const f of [0, 1]) { const h = P.pos('thigh_' + 'lr'[f]), a = alvo(i, f).a, hz = Math.hypot(a.x - h.x, a.z - h.z), L = comp[f] * 0.992, mx = Math.sqrt(Math.max(0, L * L - hz * hz)); m = Math.max(m, h.y - a.y - mx); } nec.push([Math.min(m, 0.16 * sc)]); }
    const mxv = nec.map((_, i) => { let m = 0; for (let k = -5; k <= 5; k++) m = Math.max(m, nec[clamp(i + k, 0, N - 1)][0]); return [m]; }); desce.push(...gauss(mxv, 3)); }
  for (let i = 0; i < N; i++) { montar(i);
    if (o.pernas) for (const f of [0, 1]) { const s = 'lr'[f], x = alvo(i, f); P.ik('thigh_' + s, 'calf_' + s, 'foot_' + s, x.a, x.polo); quatMundo(P.ossos['foot_' + s], x.q); }
    if (o.contato) for (const f of [0, 1]) { const s = 'lr'[f], c = o.contato[s]; if (!c) continue; const m = R[i].mao[f], k = typeof c === 'function' ? c(i * dt) : 1; if (k <= 0) continue; const h = P.pos('hand_' + s), cot = P.pos('lowerarm_' + s), mei = P.pos('upperarm_' + s).add(h).multiplyScalar(0.5); P.ik('upperarm_' + s, 'lowerarm_' + s, 'hand_' + s, h.lerp(m.p, k), cot.sub(mei)); quatMundo(P.ossos['hand_' + s], P.ossos['hand_' + s].getWorldQuaternion(Qn()).slerp(m.q, k)); }
    out.push({ gp: P.grupo.position.clone(), gq: P.grupo.quaternion.clone(), q: ns.map(n => P.ossos[n].quaternion.clone()), pp: P.ossos.pelvis.position.clone() }); }
  P.medida = { pes: pl, preso: no, est: estI }; return { ns, out };
}
function aplicar(P, T, x) { const i = clamp(Math.floor(x), 0, T.out.length - 1), j = Math.min(T.out.length - 1, i + 1), k = T.cortes?.has(j) ? 0 : clamp(x - i), a = T.out[i], b = T.out[j]; P.grupo.position.lerpVectors(a.gp, b.gp, k); P.grupo.quaternion.slerpQuaternions(a.gq, b.gq, k); T.ns.forEach((n, c) => P.ossos[n].quaternion.slerpQuaternions(a.q[c], b.q[c], k)); P.ossos.pelvis.position.lerpVectors(a.pp, b.pp, k); P.grupo.updateMatrixWorld(true); }

export function fluir(atores, quadro, dur, { fps = 60 } = {}) {
  let T = null; const M = () => new THREE.Matrix4();
  const assar = async () => { const N = Math.round(dur * fps) + 1, R = atores.map(() => []); FLUIDO.assando = true; for (let i = 0; i < N; i++) { await quadro(i / fps); atores.forEach((P, k) => R[k].push(ler(P, Object.keys(P.ossos)))); } FLUIDO.assando = false; T = atores.map((P, k) => tratar(P, R[k], fps, k)); };
  return async t => { if (!T) await assar(); await quadro(t);
    atores.forEach((P, k) => { P.grupo.updateMatrixWorld(true); const pr = (P.presos || []).filter(q => !q.quando || q.quando(t)).map(({ obj, osso }) => { obj.updateMatrixWorld(true); return [obj, osso, P.ossos[osso].matrixWorld.clone().invert().multiply(obj.matrixWorld)]; }); aplicar(P, T[k], t * fps);
      for (const [ob, os, rel] of pr) { const m = P.ossos[os].matrixWorld.clone().multiply(rel); if (ob.parent) m.premultiply(ob.parent.matrixWorld.clone().invert()); m.decompose(ob.position, ob.quaternion, ob.scale); ob.updateMatrixWorld(true); } for (const f of P.depois || []) f(t); }); };
}

// ------------------------------------------------------------------------------------------------ capturas reais (CMU) como pose de base
/** yaw médio do quadril da captura (para virar o ator para +z) */
export function rumo(clip, t0 = 0, t1 = Math.min(clip.dur, t0 + 1)) { const x = V(); for (let i = 0; i <= 10; i++) { const t = t0 + (t1 - t0) * i / 10; x.add(clip.pos(t, 'lhipjoint', V()).sub(clip.pos(t, 'rhipjoint', V())).setY(0).normalize()); } return Math.atan2(-x.z, x.x); }
/** Ciclo de caminhada/corrida tirado da captura: acha dois instantes com a mesma pose e emenda. `passada` = metros (da captura) por ciclo, andando para +z. */
export function ciclo(clip, { min = 0.85, max = 1.5, de = 0.3, ate = clip.dur - 0.3, mescla = 0.18 } = {}) {
  const J = Object.keys(clip.J), rel = t => { const r = clip.pos(t, 'root', V()); return J.map(j => clip.pos(t, j, V()).sub(V(r.x, 0, r.z))); }, h = 1 / 30; let m = [1e9]; const C = []; for (let t = de; t <= ate; t += h) C.push(rel(t));
  for (let i = 0; i < C.length; i++) for (let j = i + Math.round(min / h); j < C.length && j <= i + Math.round(max / h); j++) { let s = 0; for (let k = 0; k < J.length; k++) s += C[i][k].distanceToSquared(C[j][k]); if (s < m[0]) m = [s, i, j]; }
  const a = de + m[1] * h, b = de + m[2] * h, Du = b - a, ra = clip.pos(a, 'root', V()), rb = clip.pos(b, 'root', V()), dx = rb.x - ra.x, dz = rb.z - ra.z, pas = Math.hypot(dx, dz), an = Math.atan2(dx, dz), c = Math.cos(-an), s = Math.sin(-an), gira = v => v.set(v.x * c + v.z * s, v.y, -v.x * s + v.z * c);
  return { fps: clip.fps, J: clip.J, dur: Du, passada: pas, erro: Math.sqrt(m[0] / J.length), pos(t, nome, alvo = V()) { const n = Math.floor(t / Du), u = t - n * Du, p = clip.pos(a + u, nome, alvo).sub(ra); gira(p); const k = u > Du - mescla ? suave((u - (Du - mescla)) / mescla) : 0; if (k) { const p2 = clip.pos(a + u - Du, nome, V()).sub(ra); gira(p2); p2.z += pas; p.lerp(p2, k); } p.y += ra.y; p.z += n * pas; return alvo.copy(p); } };
}
