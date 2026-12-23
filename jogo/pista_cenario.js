// CENÁRIO do Autódromo HRYZ: transforma a pista amostrada (pistas.js) em malha e monta o mundo em volta (praia, cânion, órbita).
// Tudo com poucas chamadas de desenho (instâncias e malhas únicas) para rodar no celular.
import * as THREE from 'three';
import { chao } from './pista_fisica.js';

const v3 = a => new THREE.Vector3(a[0], a[1], a[2]);
const rnd = (() => { let s = 7; return () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; })();
const ruido = (x, z) => Math.sin(x * .021 + 1.3) * Math.cos(z * .018 - .7) * .5 + Math.sin(x * .057 + z * .043) * .3 + Math.sin(x * .13 - z * .11) * .12;
export function tela(w, h, f, opc = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = opc.repete === false ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
export const TEMAS = {
  praia: { ceu: ['#1668d8', '#6fc0f5', '#e4f5ff'], sol: 0xfff0d0, solI: 2.6, hemi: [0xcfeaff, 0xa7b98a, 1.35], neblina: [0xcfeaf9, 260, 1500], pista: '#566173', borda: ['#e8332b', '#ffffff'], risco: '#ffffff', muro: ['#0ea5e9', '#ffffff'], casco: 0x24506f, chaoY: 0, dirSol: [.5, .75, .35] },
  canion: { ceu: ['#2a7fd0', '#9fd0ea', '#ffe3bd'], sol: 0xffe2b0, solI: 2.9, hemi: [0xe4f0ff, 0xd08a55, 1.25], neblina: [0xf6d9b6, 260, 1400], pista: '#6a5f6c', borda: ['#ff8a1f', '#fff3d6'], risco: '#ffe08a', muro: ['#f97316', '#fff7e6'], casco: 0x6b3a2a, chaoY: 0, dirSol: [-.55, .6, .4] },
  orbita: { ceu: ['#160f4a', '#4a2ea8', '#27b4d8'], sol: 0xffffff, solI: 2.5, hemi: [0xc9d4ff, 0x6a5cff, 1.7], neblina: [0x4a3fb0, 500, 2600], pista: '#5a60b4', borda: ['#22e3ff', '#ff4fd8'], risco: '#22e3ff', muro: ['#ff4fd8', '#22e3ff'], casco: 0x5a62d0, chaoY: -400, dirSol: [.4, .7, -.5] },
};

/** quadro local (posição, frente, cima, esquerda) em (s, d, h) */
export function quadro(pt, s, d = 0, h = 0, out = {}) {
  const q0 = ((s % pt.total) + pt.total) % pt.total / pt.ds, i = Math.floor(q0) % pt.N, j = (i + 1) % pt.N, q = q0 - Math.floor(q0);
  const mix = (k, o) => { const a = pt[k][i], b = pt[k][j]; return (o || new THREE.Vector3()).set(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q); };
  out.T = mix('T', out.T).normalize(); out.U = mix('U', out.U); out.U.addScaledVector(out.T, -out.U.dot(out.T)).normalize(); out.L = (out.L || new THREE.Vector3()).crossVectors(out.U, out.T);
  out.p = mix('P', out.p).addScaledVector(out.L, d).addScaledVector(out.U, h); return out;
}
const matriz = (q, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().makeBasis(q.L, q.U, q.T).setPosition(q.p).scale(new THREE.Vector3(sx, sy, sz));

export function montarCenario(pt, renderer, { leve = false } = {}) {
  const tema = TEMAS[pt.def.tema], g = new THREE.Group(), anim = [], W = pt.W, N = pt.N, lixo = [];
  const add = o => { g.add(o); o.traverse?.(m => { if (m.geometry) lixo.push(m.geometry); for (const mt of [].concat(m.material || [])) { lixo.push(mt); if (mt.map) lixo.push(mt.map); } }); return o; };
  const inst = (geo, mat, lista, cores) => { if (!lista.length) return null; const m = new THREE.InstancedMesh(geo, mat, lista.length); lista.forEach((x, i) => { m.setMatrixAt(i, x); if (cores) m.setColorAt(i, new THREE.Color(cores[i])); }); m.instanceMatrix.needsUpdate = true; m.frustumCulled = false; return add(m); };
  const orb = pt.def.tema === 'orbita';

  // ---------------------------------------------------------------- pista: piso, muros e casco
  const texPiso = tela(512, 512, (c, w, h) => {
    c.fillStyle = tema.pista; c.fillRect(0, 0, w, h);
    for (let k = 0; k < 5200; k++) { const v = Math.random(); c.fillStyle = v > .5 ? 'rgba(255,255,255,.045)' : 'rgba(0,0,0,.08)'; c.fillRect(Math.random() * w, Math.random() * h, 2, 2 + Math.random() * 5); }
    for (const x of [.33, .67]) { const gr = c.createLinearGradient((x - .1) * w, 0, (x + .1) * w, 0); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(.5, 'rgba(0,0,0,.16)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = gr; c.fillRect((x - .1) * w, 0, .2 * w, h); }
    if (orb) { c.strokeStyle = 'rgba(120,170,255,.28)'; c.lineWidth = 2; for (let k = 0; k <= 8; k++) { c.beginPath(); c.moveTo(0, k * h / 8); c.lineTo(w, k * h / 8); c.stroke(); } }
    const b = w * .055; for (const x of [0, w - b]) for (let k = 0; k < 8; k++) { c.fillStyle = tema.borda[k % 2]; c.fillRect(x, k * h / 8, b, h / 8); }
    c.fillStyle = tema.risco; c.fillRect(w * .068, 0, w * .012, h); c.fillRect(w * .92, 0, w * .012, h); for (const x of [.36, .64]) c.fillRect((x - .006) * w, h * .1, w * .012, h * .36);
  });
  const texMuro = tela(1024, 64, (c, w, h) => {
    c.fillStyle = tema.muro[0]; c.fillRect(0, 0, w, h); c.fillStyle = tema.muro[1]; for (let k = 0; k < 6; k++) { c.beginPath(); const x = 560 + k * 78; c.moveTo(x, h); c.lineTo(x + 34, 0); c.lineTo(x + 70, 0); c.lineTo(x + 36, h); c.fill(); }
    c.fillStyle = '#fff'; c.font = '900 44px Arial Black, Arial, sans-serif'; c.textBaseline = 'middle'; c.textAlign = 'center'; c.fillText('HRYZ ANIMATION', 275, h / 2 + 3, 500);
  });
  const faixas = {
    piso: { sec: [[-W / 2, 0], [W / 2, 0]], v: 24, u: [0, 1] },
  };
  /** varre uma seção (d, h) pela pista. uvS: metros por repetição ao longo */
  const varrer = (sec, us, uvS, espelha = false) => {
    const pos = [], uv = [], nor = [], idx = [], K = sec.length;
    for (let i = 0; i <= N; i++) { const a = i % N, P = pt.P[a], U = pt.U[a], L = pt.L[a]; for (let k = 0; k < K; k++) { const [d, h] = sec[k]; pos.push(P[0] + L[0] * d + U[0] * h, P[1] + L[1] * d + U[1] * h, P[2] + L[2] * d + U[2] * h); const lon = i * pt.ds / uvS; uv.push(...(us ? [us[k], lon] : [espelha ? -lon : lon, k % 2])); } }
    for (let i = 0; i < N; i++) { if (pt.vazio[i]) continue; for (let k = 0; k < K - 1; k++) { if (!us && k % 2) continue; const a = i * K + k, b = a + 1, c = a + K, d = c + 1; idx.push(a, c, b, b, c, d); } }
    const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); ge.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); ge.setIndex(idx); ge.computeVertexNormals(); return ge;
  };
  add(new THREE.Mesh(varrer(faixas.piso.sec, [0, 1], 24), new THREE.MeshLambertMaterial({ map: texPiso, side: THREE.DoubleSide, emissive: orb ? 0x555577 : 0, emissiveMap: orb ? texPiso : null })));
  const matMuro = new THREE.MeshLambertMaterial({ map: texMuro, side: THREE.DoubleSide, emissive: orb ? 0x777777 : 0x111111, emissiveMap: texMuro });
  add(new THREE.Mesh(varrer([[W / 2, 0], [W / 2, 1.0]], null, 26), matMuro)); add(new THREE.Mesh(varrer([[-W / 2, 0], [-W / 2, 1.0]], null, 26, true), matMuro));
  const F = W / 2 + .5; add(new THREE.Mesh(varrer([[W / 2, 1], [F, 1], [F, -.4], [W * .3, -1.5], [-W * .3, -1.5], [-F, -.4], [-F, 1], [-W / 2, 1]], [0, 0, 0, 0, 0, 0, 0, 0], 30), new THREE.MeshLambertMaterial({ color: tema.casco, side: THREE.DoubleSide, flatShading: true, emissive: orb ? 0x1c1c66 : 0 })));
  // filetes acesos por fora
  for (const sg of [1, -1]) add(new THREE.Mesh(varrer([[sg * (F + .02), .95], [sg * (F + .02), .62]], [0, 1], 30), new THREE.MeshBasicMaterial({ color: tema.borda[sg > 0 ? 0 : orb ? 1 : 0], side: THREE.DoubleSide })));

  // ---------------------------------------------------------------- largada: quadriculado, pórtico e arquibancadas
  const q = {}; quadro(pt, 1.5, 0, .03, q);
  const lin = new THREE.Mesh(new THREE.PlaneGeometry(W * .88, 3).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ map: tela(256, 64, (c, w, h) => { for (let i = 0; i < 16; i++) for (let j = 0; j < 4; j++) { c.fillStyle = (i + j) % 2 ? '#fff' : '#111'; c.fillRect(i * 16, j * 16, 16, 16); } }) })); lin.matrixAutoUpdate = false; lin.matrix.copy(matriz(q)); add(lin);
  const portico = (s, texto, cor) => {
    const G2 = new THREE.Group(), m = new THREE.MeshLambertMaterial({ color: 0x17324d }), al = 9;
    for (const sg of [1, -1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(.8, al + 2, .8), m); c.position.set(sg * (W / 2 + 1), al / 2 - 1, 0); G2.add(c); }
    const tx = tela(1024, 128, (c, w, h) => { c.fillStyle = cor; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = '900 84px Arial Black, Arial, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(texto, w / 2, h / 2 + 4, w - 40); }), mt = new THREE.MeshBasicMaterial({ map: tx });
    for (const r of [0, Math.PI]) { const pl = new THREE.Mesh(new THREE.PlaneGeometry(W + 2.8, 2.2), mt); pl.position.set(0, al, r ? -.42 : .42); pl.rotation.y = r; G2.add(pl); }
    const cx = new THREE.Mesh(new THREE.BoxGeometry(W + 2.8, 2.2, .8), m); cx.position.y = al; G2.add(cx); G2.matrixAutoUpdate = false; G2.matrix.copy(matriz(quadro(pt, s))); add(G2);
  };
  portico(2, 'HRYZ ANIMATION', '#0284c7');
  const degraus = [], gente = [], coresG = [], PAL = ['#0ea5e9', '#facc15', '#ef4444', '#ffffff', '#22c55e', '#f97316', '#a855f7'];
  for (const sg of [1, -1]) for (let b = 0; b < 3; b++) for (let k = 0; k < 5; k++) {
    const s = 14 + b * 30, dd = sg * (W / 2 + 4.5 + k * 1.5); quadro(pt, s, dd, -1 + k * .5, q); degraus.push(matriz(q, 1.5, 2 + k, 26));
    for (let n = 0; n < (leve ? 9 : 17); n++) { quadro(pt, s - 12 + n * (leve ? 2.8 : 1.45) + rnd() * .5, dd, k + .55, q); if (rnd() < .84) { gente.push(matriz(q, .5, .95 + rnd() * .25, .42)); coresG.push(PAL[Math.floor(rnd() * PAL.length)]); } }
  }
  const caixa = new THREE.BoxGeometry(1, 1, 1); inst(caixa, new THREE.MeshLambertMaterial({ color: 0xb8c8d6 }), degraus);
  const pessoa = new THREE.CapsuleGeometry(.5, .6, 2, 6); const pub = inst(pessoa, new THREE.MeshLambertMaterial({ color: 0xffffff }), gente, coresG);
  if (pub) anim.push(t => { pub.position.y = Math.abs(Math.sin(t * 5)) * .12; });

  // ---------------------------------------------------------------- pilares e placas de curva
  const pil = [], placas = [];
  if (!orb) for (let i = 0; i < N; i += Math.round(27 / pt.ds)) {
    const P = pt.P[i], Uy = pt.U[i][1]; if (pt.vazio[i] || Uy < .8) continue; let livre = true;
    for (let j = 0; j < N && livre; j += 4) if (Math.abs(i - j) > 12 && P[1] - pt.P[j][1] > 4 && Math.hypot(P[0] - pt.P[j][0], P[2] - pt.P[j][2]) < W * .75) livre = false;
    if (livre) pil.push(new THREE.Matrix4().makeTranslation(P[0], (P[1] - 41.4) / 2, P[2]).scale(new THREE.Vector3(1, P[1] + 38.6, 1)));
  }
  inst(new THREE.CylinderGeometry(1.1, 1.5, 1, 8), new THREE.MeshLambertMaterial({ color: pt.def.tema === 'praia' ? 0xd7e3ea : 0xb98a63 }), pil);
  for (let s = 0; s < pt.total; s += 13) { const c = chao(pt, s); if (c.cola || c.vazio || Math.abs(c.k) < .0085 || c.uy < .8) continue; const sg = -Math.sign(c.k); quadro(pt, s, sg * (W / 2 + .7), 2.1, q); const m = new THREE.Matrix4().makeBasis(q.T, q.U.clone().multiplyScalar(sg), q.L.clone().multiplyScalar(-sg)).setPosition(q.p); placas.push(m.scale(new THREE.Vector3(2.6, 1.7, 1))); }
  inst(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, map: tela(128, 80, (c, w, h) => { c.fillStyle = '#ffd11a'; c.fillRect(0, 0, w, h); c.fillStyle = '#0b1a2b'; for (const x of [14, 62]) { c.beginPath(); c.moveTo(x, 10); c.lineTo(x + 26, 10); c.lineTo(x + 52, h / 2); c.lineTo(x + 26, h - 10); c.lineTo(x, h - 10); c.lineTo(x + 26, h / 2); c.fill(); } }) }), placas);

  // ---------------------------------------------------------------- turbos no chão, raios e obstáculos
  const texT = tela(128, 256, (c, w, h) => { c.fillStyle = '#063a5c'; c.fillRect(0, 0, w, h); for (let k = 0; k < 4; k++) { c.fillStyle = k % 2 ? '#facc15' : '#38e1ff'; c.beginPath(); const y = k * 64; c.moveTo(8, y + 44); c.lineTo(w / 2, y + 4); c.lineTo(w - 8, y + 44); c.lineTo(w - 8, y + 62); c.lineTo(w / 2, y + 22); c.lineTo(8, y + 62); c.fill(); } }); anim.push(t => { texT.offset.y = -t * 1.6; });
  inst(new THREE.PlaneGeometry(5.6, 11).rotateX(-Math.PI / 2).rotateY(Math.PI), new THREE.MeshBasicMaterial({ map: texT }), (pt.def.turbos || []).map(([s, d]) => matriz(quadro(pt, s + 4, d, .05))));
  const formaRaio = new THREE.Shape([[.12, 1], [-.5, -.12], [-.06, -.12], [-.14, -1], [.5, .2], [.05, .2]].map(a => new THREE.Vector2(a[0] * .85, a[1] * .85)));
  const raios = { n: 0 }; const geoR = new THREE.ExtrudeGeometry(formaRaio, { depth: .22, bevelEnabled: false }).translate(0, 0, -.11);
  const criarRaios = lista => { raios.lista = lista; raios.m = inst(geoR, new THREE.MeshLambertMaterial({ color: 0xffd11a, emissive: 0xb87f00 }), lista.map(() => new THREE.Matrix4())); raios.q = lista.map(r => quadro(pt, r.s, r.d, 1.15)); };
  const _m = new THREE.Matrix4(), _r = new THREE.Matrix4(); const atualizarRaios = t => { if (!raios.m) return; raios.lista.forEach((r, i) => { const k = r.some > 0 ? 0 : 1; _m.makeBasis(raios.q[i].L, raios.q[i].U, raios.q[i].T).setPosition(raios.q[i].p).multiply(_r.makeRotationY(t * 3 + i)).scale(new THREE.Vector3(k, k, k)); raios.m.setMatrixAt(i, _m); }); raios.m.instanceMatrix.needsUpdate = true; };
  const obst = []; const criarObst = lista => { for (const o of lista) {
    const G2 = new THREE.Group(); G2.matrixAutoUpdate = false; G2.matrix.copy(matriz(quadro(pt, o.s)));
    if (o.tipo === 'bola') {
      const m = new THREE.MeshLambertMaterial({ color: 0x9a4a22 }); for (const sg of [1, -1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(1, 16, 1), m); c.position.set(sg * (W / 2 + 1.3), 6.5, 0); G2.add(c); } const v = new THREE.Mesh(new THREE.BoxGeometry(W + 3.6, 1.1, 1.1), m); v.position.y = 14.4; G2.add(v);
      const piv = new THREE.Group(); piv.position.y = 14; const cabo = new THREE.Mesh(new THREE.CylinderGeometry(.13, .13, 10.6, 6), new THREE.MeshLambertMaterial({ color: 0x30343c })); cabo.position.y = -5.3; piv.add(cabo);
      const bola = new THREE.Mesh(new THREE.SphereGeometry(1.9, 18, 12), new THREE.MeshPhongMaterial({ map: tela(128, 64, (c, w, h) => { c.fillStyle = '#ffcf1f'; c.fillRect(0, 0, w, h); c.fillStyle = '#17191f'; for (let k = 0; k < 4; k++) c.fillRect(k * 32, 0, 16, h); }), shininess: 60 })); bola.position.y = -11.9; piv.add(bola); G2.add(piv); obst.push({ o, m: piv, tipo: 'bola' });
    } else { const b = new THREE.Mesh(new THREE.BoxGeometry(4.2, 2.1, 1.6), new THREE.MeshLambertMaterial({ map: tela(256, 128, (c, w, h) => { c.fillStyle = '#ff4fd8'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; for (let k = 0; k < 5; k++) { c.beginPath(); c.moveTo(k * 60, h); c.lineTo(k * 60 + 40, 0); c.lineTo(k * 60 + 62, 0); c.lineTo(k * 60 + 22, h); c.fill(); } }), emissive: 0x551040 })); b.position.y = 1.15; G2.add(b); obst.push({ o, m: b, tipo: 'bloco' }); }
    add(G2);
  } };
  const atualizarObst = () => { for (const x of obst) if (x.tipo === 'bola') x.m.rotation.z = Math.asin(Math.max(-1, Math.min(1, x.o.d / 11.9))); else x.m.position.x = x.o.d; };

  // ---------------------------------------------------------------- céu
  const dirSol = new THREE.Vector3(...tema.dirSol).normalize();
  const matCeu = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { a: { value: new THREE.Color(tema.ceu[0]) }, b: { value: new THREE.Color(tema.ceu[1]) }, c: { value: new THREE.Color(tema.ceu[2]) }, s: { value: dirSol }, orb: { value: orb ? 1 : 0 } },
    vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }',
    fragmentShader: 'uniform vec3 a,b,c,s; uniform float orb; varying vec3 d; void main(){ vec3 n = normalize(d); float h = n.y; vec3 k = h > 0. ? mix(c, mix(b, a, smoothstep(.12, .75, h)), smoothstep(-.02, .24, h)) : mix(c, b, orb * smoothstep(0., -.5, h)); float q = max(dot(n, s), 0.); k += vec3(1., .93, .78) * (pow(q, 900.) * 1.6 + pow(q, 18.) * .22); if (orb > .5) { float f = sin(n.x * 5. + sin(n.y * 7. + n.z * 3.) * 1.4) * .5 + .5; k += vec3(.75, .15, .65) * f * f * .32 * smoothstep(-.4, .5, h); k += vec3(.0, .35, .5) * (1. - f) * .18; } gl_FragColor = vec4(k, 1.);\n#include <colorspace_fragment>\n }' });
  const ceu = add(new THREE.Mesh(new THREE.SphereGeometry(10, 24, 16), matCeu)); ceu.frustumCulled = false; ceu.renderOrder = -10; ceu.onBeforeRender = () => {};
  const hemi = new THREE.HemisphereLight(tema.hemi[0], tema.hemi[1], tema.hemi[2]), sol = new THREE.DirectionalLight(tema.sol, tema.solI); sol.position.copy(dirSol); g.add(hemi, sol, sol.target);

  // ---------------------------------------------------------------- mundo de cada tema
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of pt.P) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[2]); z1 = Math.max(z1, p[2]); }
  const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, amostras = pt.P.filter((_, i) => i % 5 === 0), vaz = pt.P.filter((_, i) => pt.vazio[i] && i % 4 === 0);
  const perto = (x, z, l = amostras) => { let m = 1e9; for (const p of l) { const d = (p[0] - x) ** 2 + (p[2] - z) ** 2; if (d < m) m = d; } return Math.sqrt(m); };
  const terreno = (mar, seg, alt, cor) => {
    const sx = x1 - x0 + mar * 2, sz = z1 - z0 + mar * 2, ge = new THREE.PlaneGeometry(sx, sz, seg, seg).rotateX(-Math.PI / 2), p = ge.attributes.position, cs = [], c = new THREE.Color();
    for (let i = 0; i < p.count; i++) { const x = p.getX(i) + cx, z = p.getZ(i) + cz, d = perto(x, z), h = alt(x, z, d); p.setXYZ(i, x, h, z); cor(c, x, z, h, d); cs.push(c.r, c.g, c.b); }
    ge.setAttribute('color', new THREE.Float32BufferAttribute(cs, 3)); ge.computeVertexNormals(); return add(new THREE.Mesh(ge, new THREE.MeshLambertMaterial({ vertexColors: true })));
  };
  const espalha = (n, dmin, dmax, mar) => { const r = []; for (let k = 0; k < n * 14 && r.length < n; k++) { const x = x0 - mar + rnd() * (x1 - x0 + 2 * mar), z = z0 - mar + rnd() * (z1 - z0 + 2 * mar), d = perto(x, z); if (d > dmin && d < dmax) r.push([x, z, d]); } return r; };
  const T4 = (x, y, z, r, s, sy = s) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), r), new THREE.Vector3(s, sy, s));
  if (pt.def.tema === 'praia') {
    const H = (x, z, d) => { const k = 1 - THREE.MathUtils.smoothstep(d + ruido(x * 1.6, z * 1.6) * 26, 55, 115); return -4 + k * 6.4 + k * ruido(x, z) * 1.3; };
    terreno(170, leve ? 80 : 120, H, (c, x, z, h, d) => { const gr = THREE.MathUtils.smoothstep(h + ruido(x * 3, z * 3) * .7, 1.3, 2.3); c.setRGB(.93, .82, .58).lerp(new THREE.Color().setRGB(.27 + ruido(x * 4, z * 4) * .06, .60 + ruido(x * 2.2, z * 2.5) * .08, .22), gr); if (h < .2) c.lerp(new THREE.Color(0.62, 0.72, 0.62), .6); c.convertSRGBToLinear(); });
    const tm = tela(256, 256, (c, w, h) => { c.fillStyle = '#12a7c9'; c.fillRect(0, 0, w, h); for (let k = 0; k < 90; k++) { c.strokeStyle = k % 3 ? 'rgba(255,255,255,.10)' : 'rgba(0,70,120,.12)'; c.lineWidth = 1 + Math.random() * 3; c.beginPath(); const y = Math.random() * h, x = Math.random() * w; c.moveTo(x, y); c.quadraticCurveTo(x + 24, y - 7, x + 50, y); c.stroke(); } }); tm.repeat.set(110, 110); anim.push(t => { tm.offset.set(t * .012, t * .02); });
    const mar = add(new THREE.Mesh(new THREE.PlaneGeometry(5200, 5200).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ map: tm }))); mar.position.set(cx, 0, cz);
    const palm = espalha(leve ? 90 : 170, 15, 78, 90).filter(a => H(...a) > .9), tr = [], fo = [];
    for (const [x, z, d] of palm) { const s = .8 + rnd() * .55, y = H(x, z, d) - .2, r = rnd() * 6.3; tr.push(T4(x, y, z, r, s)); fo.push(T4(x, y, z, r, s)); }
    const tc = new THREE.CylinderGeometry(.2, .36, 8, 6, 4).translate(0, 4, 0), pp = tc.attributes.position; for (let i = 0; i < pp.count; i++) pp.setX(i, pp.getX(i) + (pp.getY(i) / 8) ** 2 * 1.3); tc.computeVertexNormals(); inst(tc, new THREE.MeshLambertMaterial({ color: 0x9c7446 }), tr);
    const fp = [], fi = []; for (let k = 0; k < 9; k++) { const a = k / 9 * 6.283, b0 = fp.length / 3; for (let j = 0; j <= 4; j++) { const q2 = j / 4, r = q2 * 3.9, y = 8.1 + Math.sin(q2 * 2.4) * 1.0 - q2 * q2 * 2.3, w2 = .62 * Math.sin(Math.PI * Math.min(1, q2 * .85 + .15)); fp.push(1.3 + Math.cos(a) * r - Math.sin(a) * w2, y - .22, Math.sin(a) * r + Math.cos(a) * w2, 1.3 + Math.cos(a) * r, y, Math.sin(a) * r, 1.3 + Math.cos(a) * r + Math.sin(a) * w2, y - .22, Math.sin(a) * r - Math.cos(a) * w2); if (j) for (const e of [0, 1]) { const o = b0 + (j - 1) * 3 + e; fi.push(o, o + 1, o + 3, o + 1, o + 4, o + 3); } } }
    const gf = new THREE.BufferGeometry(); gf.setAttribute('position', new THREE.Float32BufferAttribute(fp, 3)); gf.setIndex(fi); gf.computeVertexNormals(); inst(gf, new THREE.MeshLambertMaterial({ color: 0x3f9d3a, side: THREE.DoubleSide }), fo);
    const ilhas = []; for (let k = 0; k < 7; k++) { const a = k * .9 + .3, r = 1000 + (k % 3) * 160; ilhas.push(new THREE.Matrix4().makeTranslation(cx + Math.cos(a) * r, -14, cz + Math.sin(a) * r).scale(new THREE.Vector3(170 + (k % 2) * 90, 95 + (k % 3) * 45, 150))); } inst(new THREE.IcosahedronGeometry(1, 2), new THREE.MeshLambertMaterial({ color: 0x5f9f6b, flatShading: true }), ilhas);
    baloes(5, 60);
  } else if (pt.def.tema === 'canion') {
    const H = (x, z, d) => { const v = perto(x, z, vaz); return 2.5 + ruido(x, z) * 3.2 + THREE.MathUtils.smoothstep(d, 70, 260) * (12 + ruido(x * .7, z * .7) * 16) - (1 - THREE.MathUtils.smoothstep(v, 26, 48)) * 42; };
    terreno(330, leve ? 90 : 130, H, (c, x, z, h) => { const f = (Math.sin(h * 1.15 + ruido(x, z)) * .5 + .5) * (h < -2 || h > 9 ? 1 : .25); c.setRGB(.87, .56, .33).lerp(new THREE.Color(.70, .33, .20), f).offsetHSL(0, 0, ruido(x * 4, z * 4) * .03).convertSRGBToLinear(); });
    const chaoL = add(new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: 0xc9834f }))); chaoL.position.set(cx, -39, cz);
    const ms = new THREE.CylinderGeometry(.72, 1, 1, 11, 9), mp = ms.attributes.position, mc = [], c = new THREE.Color(); for (let i = 0; i < mp.count; i++) { const y = mp.getY(i), a = Math.atan2(mp.getZ(i), mp.getX(i)), k = 1 + Math.sin(a * 3 + y * 5) * .07 + (Math.round((y + .5) * 9) % 2 ? .045 : 0); mp.setX(i, mp.getX(i) * k); mp.setZ(i, mp.getZ(i) * k); c.set(Math.round((y + .5) * 9) % 2 ? '#c4592f' : '#e39a5e'); mc.push(c.r, c.g, c.b); } ms.setAttribute('color', new THREE.Float32BufferAttribute(mc, 3)); const mes = ms.toNonIndexed(); mes.computeVertexNormals();
    const L1 = espalha(16, 48, 190, 200).map(([x, z, d]) => { const r = Math.min(d - 20, 20 + rnd() * 24), h = 34 + rnd() * 62; return new THREE.Matrix4().compose(new THREE.Vector3(x, h / 2 - 8, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), rnd() * 6), new THREE.Vector3(r, h, r)); });
    for (let k = 0; k < 14; k++) { const a = k / 14 * 6.283, r = 780 + (k % 3) * 130; L1.push(new THREE.Matrix4().makeTranslation(cx + Math.cos(a) * r, 40, cz + Math.sin(a) * r).scale(new THREE.Vector3(95 + (k % 4) * 30, 150 + (k % 5) * 34, 95))); } inst(mes, new THREE.MeshLambertMaterial({ vertexColors: true }), L1);
    const ca = []; const cg = []; for (const [x, z, d] of espalha(leve ? 50 : 110, 14, 80, 60)) if (H(x, z, d) > 0) { const s = .8 + rnd() * .8, r = rnd() * 6, m = T4(x, H(x, z, d) - .2, z, r, s); ca.push(m); cg.push(m.clone().multiply(new THREE.Matrix4().makeTranslation(.95, 1.7, 0).scale(new THREE.Vector3(.62, .5, .62))), m.clone().multiply(new THREE.Matrix4().makeTranslation(-.85, 2.2, 0).scale(new THREE.Vector3(.55, .42, .55)))); } inst(new THREE.CapsuleGeometry(.42, 3.4, 3, 7).translate(0, 2, 0), new THREE.MeshLambertMaterial({ color: 0x4d8b3c }), [...ca, ...cg]);
    baloes(5, 80);
  } else {
    const np = leve ? 700 : 1500, ps = []; for (let i = 0; i < np; i++) { const u = rnd() * 2 - 1, a = rnd() * 6.283, r = Math.sqrt(1 - u * u) * 2200; ps.push(cx + Math.cos(a) * r, u * 2200, cz + Math.sin(a) * r); } const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(ps, 3)); add(new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, fog: false })));
    const planeta = add(new THREE.Mesh(new THREE.SphereGeometry(900, 48, 32), new THREE.MeshLambertMaterial({ fog: false, emissive: 0x0a2a55, map: tela(1024, 512, (c, w, h) => { c.fillStyle = '#1577cf'; c.fillRect(0, 0, w, h); for (let k = 0; k < 46; k++) { c.fillStyle = ['#3fae5a', '#7cc36a', '#d9c07a'][k % 3]; c.beginPath(); const x = Math.random() * w, y = h * (.12 + Math.random() * .76); for (let j = 0; j < 12; j++) { const a = j / 12 * 6.283, r = 16 + Math.random() * 46; c.lineTo(x + Math.cos(a) * r * 1.5, y + Math.sin(a) * r); } c.fill(); } for (let k = 0; k < 240; k++) { c.fillStyle = 'rgba(255,255,255,.22)'; c.beginPath(); c.ellipse(Math.random() * w, Math.random() * h, 20 + Math.random() * 60, 4 + Math.random() * 9, 0, 0, 7); c.fill(); } }) }))); planeta.position.set(cx + 250, -1120, cz + 300); anim.push(t => { planeta.rotation.y = t * .01; });
    const anel = add(new THREE.Mesh(new THREE.RingGeometry(150, 235, 64), new THREE.MeshBasicMaterial({ color: 0xffb8ea, transparent: true, opacity: .55, side: THREE.DoubleSide, fog: false }))); anel.position.set(cx - 900, 420, cz + 1100); anel.rotation.set(1.15, .3, 0); const lua = add(new THREE.Mesh(new THREE.SphereGeometry(110, 32, 20), new THREE.MeshLambertMaterial({ color: 0xffc27a, emissive: 0x5a2a10, fog: false }))); lua.position.copy(anel.position);
    const ast = espalha(leve ? 40 : 80, 40, 260, 200).map(([x, z]) => new THREE.Matrix4().compose(new THREE.Vector3(x, -50 + rnd() * 170, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rnd() * 6, rnd() * 6, 0)), new THREE.Vector3(3 + rnd() * 9, 3 + rnd() * 7, 3 + rnd() * 9))); inst(new THREE.IcosahedronGeometry(1, 0), new THREE.MeshLambertMaterial({ color: 0xa99be0, flatShading: true }), ast);
    // anéis de luz por onde a pista passa
    const an = []; for (let s = 170; s < pt.total; s += 120) { const c = chao(pt, s); if (!c.vazio) an.push(matriz(quadro(pt, s, 0, 2))); } inst(new THREE.TorusGeometry(W * .78, .28, 6, 36), new THREE.MeshBasicMaterial({ color: 0x5ef0ff }), an);
  }
  function baloes(n, alt) {
    const cores = ['#0ea5e9', '#ef4444', '#facc15', '#22c55e', '#f97316'];
    for (let k = 0; k < n; k++) { const G2 = new THREE.Group(), tx = tela(512, 256, (c, w, h) => { for (let j = 0; j < 16; j++) { c.fillStyle = j % 2 ? '#ffffff' : cores[k % 5]; c.fillRect(j * 32, 0, 32, h); } c.fillStyle = '#06263a'; c.fillRect(0, 104, w, 52); c.fillStyle = '#fff'; c.font = '900 38px Arial Black, Arial, sans-serif'; c.textAlign = 'center'; for (const x of [128, 384]) c.fillText('HRYZ', x, 144); });
      const b = new THREE.Mesh(new THREE.SphereGeometry(9, 24, 16), new THREE.MeshLambertMaterial({ map: tx })); b.scale.y = 1.15; const ces = new THREE.Mesh(new THREE.BoxGeometry(3, 2.4, 3), new THREE.MeshLambertMaterial({ color: 0x8a5a33 })); ces.position.y = -15; G2.add(b, ces); const a = k / n * 6.283 + .4, r = 150 + (k % 2) * 90; G2.position.set(cx + Math.cos(a) * r, alt + (k % 3) * 18, cz + Math.sin(a) * r); add(G2); const y = G2.position.y; anim.push(t => { G2.position.y = y + Math.sin(t * .4 + k) * 4; G2.rotation.y = t * .08 + k; }); }
  }
  if (!orb) { // nuvens de bolotas
    const nu = []; for (let k = 0; k < 16; k++) { const a = k / 16 * 6.283, r = 650 + (k % 4) * 170, y = 210 + (k % 5) * 38; for (let j = 0; j < 5; j++) nu.push(new THREE.Matrix4().makeTranslation(cx + Math.cos(a) * r + (j - 2) * 38, y + (j % 2) * 9, cz + Math.sin(a) * r + (j % 3) * 14).scale(new THREE.Vector3(36 - Math.abs(j - 2) * 8, 17 - Math.abs(j - 2) * 3, 27))); } inst(new THREE.IcosahedronGeometry(1, 2), new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0x9db4c8, fog: false }), nu);
  }
  // reflexo do céu na lataria
  const envC = new THREE.Scene(); envC.add(new THREE.Mesh(ceu.geometry, matCeu)); const pisoE = new THREE.Mesh(new THREE.CircleGeometry(9, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: tema.casco })); pisoE.position.y = -1.6; envC.add(pisoE);
  const pm = new THREE.PMREMGenerator(renderer), env = pm.fromScene(envC, .02, .1, 100); pm.dispose();
  return { grupo: g, tema, env: env.texture, criarRaios, criarObst, sol,
    trocarListas(r, o) { raios.lista = r; obst.forEach((x, i) => { x.o = o[i]; }); },
    atualizar(t, cam) { ceu.position.copy(cam.position); for (const f of anim) f(t); atualizarRaios(t); atualizarObst(); },
    descartar() { for (const x of lixo) x.dispose?.(); env.dispose(); } };
}
