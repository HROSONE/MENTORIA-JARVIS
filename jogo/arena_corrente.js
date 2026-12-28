// ARENA HRYZ, a corrente branca do Ben: elos de verdade (um desenho só para todos), uma ponta de lança e o rastro do giro.
// Só desenho: quem decide dano e tempo é arena_regras.js. A corrente sai sempre da mão direita e nunca passa por dentro do corpo.
import * as THREE from 'three';
const lim = (v, a, b) => Math.max(a, Math.min(b, v)), V = () => new THREE.Vector3(), PASSO = .235, MAX = 520, N = 40, T2 = Math.PI * 2;
const suave = k => k * k * (3 - 2 * k), sai = k => 1 - (1 - k) ** 3;
/** elo: anel comprido (estádio), arame redondo; o comprimento fica no eixo z */
function elo() {
  const L = 14, R = 6, a = .098, m = .062, w = .034, P = [], NO = [], I = []; for (let i = 0; i < L; i++) { const g = i / L * T2, c = Math.cos(g), s = Math.sin(g), cx = c * a, cz = s * a + Math.sign(Math.round(s * 1e6)) * m; for (let j = 0; j < R; j++) { const h = j / R * T2, n = Math.cos(h), y = Math.sin(h); P.push(cx + c * n * w, y * w, cz + s * n * w); NO.push(c * n, y, s * n); } }
  for (let i = 0; i < L; i++) for (let j = 0; j < R; j++) { const p = i * R + j, q = ((i + 1) % L) * R + j, r = ((i + 1) % L) * R + (j + 1) % R, t = i * R + (j + 1) % R; I.push(p, t, q, q, t, r); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(NO, 3)); g.setIndex(I); return g;
}
export class Correntes {
  /** altura(x, z): chão; pbr: gráfico com relevo e metal */
  constructor(cena, altura, pbr) {
    this.cena = cena; this.alt = altura; this.E = new Map(); this.im = new THREE.InstancedMesh(elo(), undefined, MAX); this.pt = new THREE.InstancedMesh(new THREE.OctahedronGeometry(1, 0).scale(.13, .13, .34).translate(0, 0, .2).toNonIndexed(), undefined, 12); this.pt.geometry.computeVertexNormals(); this.material(pbr);
    for (const m of [this.im, this.pt]) { m.count = 0; m.frustumCulled = false; m.castShadow = false; m.renderOrder = 3; cena.add(m); }   // sem sombra: o mapa de sombras é fixo e ela ficaria parada no chão
    const mat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { a: { value: 0 }, k: { value: 0 }, n: { value: 1 }, l: { value: 1 }, c: { value: new THREE.Color(.82, .9, 1) } }, vertexShader: 'varying vec2 u; void main(){ u = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform float a, k, n, l; uniform vec3 c; varying vec2 u; void main(){ float r = length(u); float g = atan(u.y, u.x) - a + l * r, f = fract(g / 6.2832 * n); f = f < .001 ? 0. : f; float t = pow(f, 3.2); float b = smoothstep(.12, .5, r) * smoothstep(1., .93, r), z = .35 + .65 * smoothstep(.55, .95, r); gl_FragColor = vec4(c * t * b * z * k, 1.); }' });
    this.D = Array.from({ length: 4 }, () => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 48), mat()); m.frustumCulled = false; m.renderOrder = 16; m.visible = false; cena.add(m); return m; });
    this.P = Array.from({ length: N + 1 }, V); this.Q = Array.from({ length: N + 1 }, V); this.o = new THREE.Object3D(); this.m4 = new THREE.Matrix4(); this.x = V(); this.y = V(); this.z = V(); this.mao = V(); this.e1 = V(); this.e2 = V(); this.eixo = V(); this.c = V(); this.dir = V(); this.nE = this.nP = this.nD = 0;
  }
  material(pbr) { if (this.pbr === pbr) return; this.pbr = pbr; const c = new THREE.Color(.93, .95, 1); this.im.material = pbr ? new THREE.MeshStandardMaterial({ color: c, metalness: .35, roughness: .3, envMapIntensity: 1.5, emissive: c, emissiveIntensity: .16 }) : new THREE.MeshLambertMaterial({ color: c, emissive: c, emissiveIntensity: .22 }); const o = new THREE.Color(1, .78, .32); this.pt.material = pbr ? new THREE.MeshStandardMaterial({ color: o, metalness: .85, roughness: .25, envMapIntensity: 1.6, emissive: o, emissiveIntensity: .25 }) : new THREE.MeshLambertMaterial({ color: o, emissive: o, emissiveIntensity: .3 }); }
  _de(id) { let e = this.E.get(id); if (!e) this.E.set(id, e = { g: 0, k: 0, lance: null, fim: null }); return e; }
  /** começa um arremesso: forma 'cima' | 'reto' | 'gira' | 'viva' (passiva) | 'chicote' (ataque comum) */
  joga(h, forma, o, t) { this._de(h.id).lance = { forma, t0: t, ...o }; }
  /** o gancho soltou ou errou: a corrente recolhe de onde estava */
  recolhe(h, x, y, z, t, dur = .22) { this._de(h.id).lance = { forma: 'recolhe', t0: t, vai: 0, volta: dur, x, y, z }; }
  zera() { this.nE = this.nP = this.nD = 0; for (const d of this.D) d.visible = false; }
  fecha() { this.im.count = this.nE; this.pt.count = this.nP; this.im.instanceMatrix.needsUpdate = this.pt.instanceMatrix.needsUpdate = true; }
  some() { this.E.clear(); this.zera(); this.fecha(); }
  /** para onde o braço direito aponta (mundo); null = braço solto na animação */
  braco(h, t, dt) {
    const e = this._de(h.id), g = h.gancho, q = h.tormenta, L = e.lance; if (L && t - L.t0 > L.vai + L.volta) e.lance = null; const gira = h.vivo && !g && !q && !e.lance && (h.andando || h.mostra); e.k += ((gira ? 1 : 0) - e.k) * Math.min(1, dt * (gira ? 9 : 5)); e.g += dt * (q ? 17 : 19) * (q ? 1 : .35 + .65 * e.k); const d = this.dir, rx = h.rx, rz = h.rz, lx = -rz, lz = rx;   // (lx, lz) = lado direito dele
    if (q) return { dir: d.set(lx * .22 + Math.cos(e.g) * .16, 1, lz * .22 + Math.sin(e.g) * .16).normalize(), k: 1 };
    if (g) { const D = Math.hypot(g.x - h.x, g.z - h.z) || 1; return { dir: d.set((g.x - h.x) / D, g.voa ? .35 : .08, (g.z - h.z) / D).normalize(), k: 1 }; }
    if (e.lance) { const l = e.lance, k = lim((t - l.t0) / Math.max(.01, l.vai), 0, 1), ux = l.alvo ? l.alvo.x - h.x : l.ux ?? rx, uz = l.alvo ? l.alvo.z - h.z : l.uz ?? rz, D = Math.hypot(ux, uz) || 1, c = l.forma === 'cima' ? 1 - k : 0, s = l.forma === 'chicote' ? 1 - k : 0; return { dir: d.set(ux / D + lx * (.18 + s * 1.2), .05 + c * 2.4, uz / D + lz * (.18 + s * 1.2)).normalize(), k: l.forma === 'recolhe' ? .6 : 1 }; }
    if (e.k > .02) return { dir: d.set(lx * .92 + rx * .28 + Math.cos(e.g) * rx * .1, .14 + Math.sin(e.g) * .1, lz * .92 + rz * .28 + Math.cos(e.g) * rz * .1).normalize(), k: e.k }; return null;
  }
  /** coloca os elos ao longo dos pontos (n pontos de P), um sim um não virado de lado, e a ponta no fim */
  _fio(P, n, ponta = true) {
    const { x, y, z, m4 } = this; let resto = 0, vira = 0, ref = 0; for (let i = 0; i < n - 1; i++) { z.subVectors(P[i + 1], P[i]); const L = z.length(); if (L < 1e-5) continue; z.multiplyScalar(1 / L); ref = Math.abs(z.y) > .94 ? 1 : 0; y.set(ref, ref ? 0 : 1, 0); x.crossVectors(y, z).normalize(); y.crossVectors(z, x); let s = PASSO * .5 - resto; if (s < 0) s += PASSO; let u = s; for (; u <= L; u += PASSO) { if (this.nE >= MAX) return; const v = vira++ % 2; m4.makeBasis(v ? y : x, v ? x : y, z); if (v) { m4.elements[4] *= -1; m4.elements[5] *= -1; m4.elements[6] *= -1; } m4.setPosition(P[i].x + z.x * u, P[i].y + z.y * u, P[i].z + z.z * u); this.im.setMatrixAt(this.nE++, m4); } resto = (L - (u - PASSO)) - PASSO * .5; }
    if (ponta && this.nP < 12 && n > 1) { let i = n - 1; z.set(0, 0, 0); while (i > 0 && z.lengthSq() < 1e-5) z.subVectors(P[n - 1], P[--i]); if (z.lengthSq() < 1e-6) z.set(0, -1, 0); z.normalize(); y.set(Math.abs(z.y) > .94 ? 1 : 0, Math.abs(z.y) > .94 ? 0 : 1, 0); x.crossVectors(y, z).normalize(); y.crossVectors(z, x); m4.makeBasis(x, y, z).setPosition(P[n - 1]); this.pt.setMatrixAt(this.nP++, m4); }
  }
  _disco(c, e1, e2, raio, ang, k, n = 1, l = 0) { const d = this.D[this.nD++]; if (!d || k < .02) return; this.eixo.crossVectors(e1, e2).normalize(); this.m4.makeBasis(e1, e2, this.eixo); d.quaternion.setFromRotationMatrix(this.m4); d.position.copy(c); d.scale.setScalar(raio); const U = d.material.uniforms; U.a.value = ang; U.k.value = k; U.n.value = n; U.l.value = l; d.visible = true; }
  /** a = Ator (já animado neste quadro) */
  desenhar(h, a, t) {
    const e = this._de(h.id), M = a.maoD(this.mao), P = this.P, alt = this.alt, g = h.gancho, q = h.tormenta, rx = h.rx, rz = h.rz, lx = -rz, lz = rx, chao = alt(M.x, M.z); if (!h.vivo) { this._solta(M, lx, lz, rx, rz, 0, e); return; }
    if (q) { // tormenta: duas correntes opostas, saindo da mão erguida e descendo até a altura do peito
      const k = suave(lim((t - q.t0) * 4.5, 0, 1)) * (q.ate - t < .12 ? 1 : 1), R = q.b.raio * .97 * k; for (let v = 0; v < 2; v++) { for (let i = 0; i <= N; i++) { const s = i / N, w = e.g + v * Math.PI - s * 1.25, r = R * s, x = M.x + Math.cos(w) * r, z = M.z + Math.sin(w) * r; P[i].set(x, Math.max(alt(x, z) + .5, M.y + (chao + 1.15 - M.y) * suave(lim(s * 1.7, 0, 1)) + .16 * Math.sin(w * 2 + t * 3)), z); } this._fio(P, N + 1); }
      this.c.set(h.x, chao + 1.05, h.z); this._disco(this.c, this.e1.set(1, 0, 0), this.e2.set(0, 0, 1), q.b.raio, e.g, .7 * k, 2, 1.25); this.c.y = chao + 1.6; return; }
    if (g) { // gancho: a ponta voando; presa, dá voltas em volta do que pegou
      const D = Math.hypot(g.x - h.x, g.z - h.z) || .01, ux = (g.x - h.x) / D, uz = (g.z - h.z) / D, y0 = alt(g.x, g.z), Y = g.u ? 1.45 : g.em === 'torre' ? 2.3 : g.em === 'nucleo' ? 2 : 1.25; if (g.fase === 'vai') { const k = lim(1 - g.resta / g.b.alcance, 0, 1); for (let i = 0; i <= N; i++) { const s = i / N, o = .28 * Math.sin(s * 11 - t * 42) * Math.sin(Math.PI * s) * (1 - k * .5); P[i].set(M.x + (g.x - M.x) * s - uz * o, M.y + (y0 + 1.35 - M.y) * s + o * .5, M.z + (g.z - M.z) * s + ux * o); } this._fio(P, N + 1); return; }
      const R = (g.r || 0) + (g.u ? .32 : .16), enr = g.r ? suave(lim((t - (g.p0 ??= t)) * 6, 0, 1)) : 0, px = g.x - ux * (g.r ? R : 0), pz = g.z - uz * (g.r ? R : 0), folga = lim(((g.fio || D) - D) * .16, 0, .7) * (g.voa ? 0 : 1); for (let i = 0; i <= N; i++) { const s = i / N, x = M.x + (px - M.x) * s, z = M.z + (pz - M.z) * s; P[i].set(x, Math.max(alt(x, z) + .08, M.y + (y0 + Y - M.y) * s - folga * Math.sin(Math.PI * s)), z); } this._fio(P, N + 1, !enr);
      if (enr) { const a0 = Math.atan2(-uz, -ux), v = 2.2 * T2 * enr; for (let i = 0; i <= N; i++) { const s = i / N, w = a0 + v * s; P[i].set(g.x + Math.cos(w) * R, y0 + Y + .42 * s * enr, g.z + Math.sin(w) * R); } this._fio(P, N + 1); } return; }
    const l = e.lance; if (l) { const T = t - l.t0; if (T <= l.vai + l.volta) { this._lance(h, M, l, T, rx, rz); return; } }
    this._solta(M, lx, lz, rx, rz, e.k, e);
  }
  _lance(h, M, l, T, rx, rz) {
    const P = this.P, alt = this.alt, vai = T < l.vai, k = vai ? T / l.vai : 1, v = vai ? 0 : suave(lim((T - l.vai) / l.volta, 0, 1)); let ux = l.ux ?? rx, uz = l.uz ?? rz, D = l.D ?? 4; if (l.alvo) { const u = l.alvo, d = Math.hypot(u.x - h.x, u.z - h.z) || 1; if (u.vivo || !l.fx) { l.fx = u.x; l.fz = u.z; } ux = (l.fx - h.x) / (Math.hypot(l.fx - h.x, l.fz - h.z) || 1); uz = (l.fz - h.z) / (Math.hypot(l.fx - h.x, l.fz - h.z) || 1); D = Math.max(1, d - (u.r || 0) - .25); }
    const lx = -uz, lz = ux, t = l.t0 + T, chao = alt(h.x + ux * D, h.z + uz * D);
    if (l.forma === 'recolhe') { for (let i = 0; i <= N; i++) { const s = i / N * (1 - v), o = .4 * Math.sin(s * 9 - t * 30) * Math.sin(Math.PI * i / N) * (1 - v); P[i].set(M.x + (l.x - M.x) * s - uz * o, M.y + (l.y - M.y) * s + Math.abs(o) * .4, M.z + (l.z - M.z) * s + ux * o); } this._fio(P, N + 1); return; }
    for (let i = 0; i <= N; i++) {
      const s = i / N; let x, y, z; if (l.forma === 'cima') { // por cima da cabeça, como um chicote que desaba no chão
        const th = (1 - k ** 1.7) * 2.1 + .95 * Math.sin(Math.PI * lim(k * 1.05, 0, 1)) * s, r = s * D * (.5 + .5 * k) * (1 - v), q = k ** 3; const f = Math.cos(th) * r; y = M.y + Math.sin(th) * r - (M.y - chao - .1) * s ** 1.3 * q; x = M.x + (h.x + ux * D - M.x) * f / D; z = M.z + (h.z + uz * D - M.z) * f / D; if (f < 0) { x += lx * .55 * Math.min(1, -f); z += lz * .55 * Math.min(1, -f); } }
      else if (l.forma === 'gira') { const r = s * (vai ? sai(k) : 1 - v), a = s * 21 - t * 36, R = .72 * Math.sin(Math.PI * lim(s * .96 + .02, 0, 1)) ** .6 * (vai ? 1 : 1 - v), b = M.y + (chao + 1.25 - M.y) * lim(s * 2, 0, 1); x = M.x + (h.x + ux * D - M.x) * r + lx * Math.cos(a) * R; z = M.z + (h.z + uz * D - M.z) * r + lz * Math.cos(a) * R; y = Math.max(chao + .1, b + Math.sin(a) * R * .95); }
      else if (l.forma === 'chicote') { const w = (1 - k) ** 1.4 * -1.9 * (1 - .35 * s) - .5 * s * (1 - k), c = Math.cos(w), n = -Math.sin(w), r = s * D * (.45 + .55 * k) * (1 - v); x = M.x + (ux * c + lx * n) * r; z = M.z + (uz * c + lz * n) * r; y = M.y + (chao + 1.25 - M.y) * s; }
      else { const r = s * (vai ? sai(k) : 1 - v), o = .3 * Math.sin(s * 10 - t * 45) * Math.sin(Math.PI * s) * (vai ? 1 - k : v * .8); x = M.x + (h.x + ux * D - M.x) * r + lx * o; z = M.z + (h.z + uz * D - M.z) * r + lz * o; y = M.y + (chao + 1.25 - M.y) * r + o * .5; }
      P[i].set(x, Math.max(alt(x, z) + .07, y), z);
    }
    this._fio(P, N + 1);
  }
  /** na mão: parado, cai até o chão e descansa do lado de fora; correndo, gira ao lado do corpo (plano que não toca nele) */
  _solta(M, lx, lz, rx, rz, k, e) {
    const P = this.P, n = 24, alt = this.alt, e1 = this.e1.set(rx, 0, rz), e2 = this.e2.set(-lx * .34, .94, -lz * .34).normalize(), R = 1.22, y0 = alt(M.x, M.z) + .06, queda = Math.max(.15, M.y - y0), c = this.c.set(M.x + lx * .1, M.y, M.z + lz * .1); this.eixo.crossVectors(e1, e2);
    for (let i = 0; i <= n; i++) { const s = i / n, w = -e.g + s * .85, r = R * s, L = s * (queda + 1.5); let x, y, z; if (L < queda) { x = M.x + lx * .10 * (L / queda); z = M.z + lz * .10 * (L / queda); y = M.y - L; } else { const u = (L - queda) / 1.5, g = u * 5.6, q = .34 * (1 - u * .45); x = M.x + lx * (.10 + .34 + -Math.cos(g) * q * .98) + rx * Math.sin(g) * q; z = M.z + lz * (.10 + .34 + -Math.cos(g) * q * .98) + rz * Math.sin(g) * q; y = alt(x, z) + .06 + .015 * i % .03; }
      const gx = c.x + (e1.x * Math.cos(w) + e2.x * Math.sin(w)) * r, gy = c.y + e2.y * Math.sin(w) * r, gz = c.z + (e1.z * Math.cos(w) + e2.z * Math.sin(w)) * r, X = x + (gx - x) * k, Z = z + (gz - z) * k; P[i].set(X, Math.max(alt(X, Z) + .06, y + (gy - y) * k), Z); }
    this._fio(P, n + 1); if (k > .1) this._disco(c, e1, e2, R * 1.12, -e.g, .8 * k, -1, 0);
  }
}
