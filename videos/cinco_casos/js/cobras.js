// Cobras que seguem qualquer curva: a malha reta do modelo é redesenhada quadro a quadro ao longo da coluna.
// naja(): naja-indiana (Naja naja) com capelo que abre e óculos nas costas; vibora(): víbora-de-russell (Daboia russelii), escaneamento CC0 repintado.
import { THREE, V, C, modelo, clamp, lerp, suave } from './util3d.js';
const RUIDO = `float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float nn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(hh(i), hh(i+vec2(1,0)), f.x), mix(hh(i+vec2(0,1)), hh(i+vec2(1,1)), f.x), f.y); }
float escama(vec2 q){ q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = fract(q) - 0.5; float d = abs(f.x) + abs(f.y) * 0.9; return smoothstep(0.62, 0.28, d); }`;
function material(tipo) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.42, clearcoat: 0.35, clearcoatRoughness: 0.35, metalness: 0, side: THREE.DoubleSide });
  const pinta = tipo === 'naja' ? `
    vec3 dorso = mix(vec3(0.30,0.20,0.09), vec3(0.46,0.33,0.16), nn(vec2(vS*60.0, a*3.0)));
    float faixa = smoothstep(0.55, 0.9, sin(vS * 260.0 + 1.2 * sin(a * 2.0)) * 0.5 + 0.5) * smoothstep(0.16, 0.24, vS); dorso = mix(dorso, vec3(0.62,0.50,0.30), faixa * 0.45);
    float baixo = smoothstep(-0.05, -0.45, cos(a)); vec3 ventre = vec3(0.80,0.71,0.50);
    ventre = mix(ventre, vec3(0.10,0.07,0.05), smoothstep(0.004, 0.0015, abs(vS - 0.155) - 0.010) + smoothstep(0.004, 0.0015, abs(vS - 0.20) - 0.008));
    vec3 c = mix(dorso, ventre, baixo);
    // óculos: dois anéis ligados por uma curva em U, no dorso do capelo
    vec2 q = vec2(vL.x, (vS - 0.128) * 56.65); float alto = step(0.0, cos(a));
    float an = min(abs(length(vec2(abs(q.x) - 1.05, q.y * 0.9)) - 0.42), 9.0); vec2 u = q - vec2(0.0, 0.05); float arco = (u.y > 0.0) ? abs(length(vec2(u.x, u.y * 0.75)) - 1.05) : 9.0; float ol = min(an, arco);
    float borda = smoothstep(0.42, 0.30, ol) * alto, claro = smoothstep(0.24, 0.15, ol) * alto; float miolo = smoothstep(0.36, 0.26, length(vec2(abs(q.x) - 1.05, q.y * 0.9))) * alto;
    c = mix(c, vec3(0.06,0.04,0.03), borda); c = mix(c, vec3(0.86,0.78,0.58), claro); c = mix(c, vec3(0.05,0.035,0.03), miolo);
    float cab = smoothstep(0.062, 0.045, vS); c = mix(c, vec3(0.36,0.25,0.12) * (0.8 + 0.4 * nn(vec2(a * 5.0, vS * 300.0))), cab * (1.0 - baixo * 0.8));`
  : `
    vec3 tx = texture2D(map, vMapUv).rgb; float l = clamp(dot(tx, vec3(0.4,0.45,0.15)) * 1.5, 0.0, 1.3); vec3 c = mix(vec3(0.50,0.34,0.17), vec3(0.66,0.50,0.28), nn(vec2(vS*50.0, a*3.0)));
    float corpo = smoothstep(0.055, 0.075, vS); float n = 30.0;
    for (int i = 0; i < 3; i++) { float d0 = i == 0 ? 0.0 : (i == 1 ? 1.25 : -1.25); vec2 q = vec2((fract(vS * n + (i == 0 ? 0.0 : 0.5)) - 0.5) / 0.40, (a - d0) / 0.50); float d = length(q) + 0.10 * (nn(vec2(vS * 220.0, a * 9.0)) - 0.5);
      c = mix(c, vec3(0.80,0.72,0.55), smoothstep(1.12, 1.02, d) * corpo); c = mix(c, vec3(0.05,0.03,0.02), smoothstep(1.02, 0.94, d) * corpo); c = mix(c, vec3(0.30,0.13,0.05), smoothstep(0.80, 0.66, d) * corpo); }
    c = mix(c, vec3(0.86,0.80,0.68), smoothstep(-0.55, -0.85, cos(a))); c *= mix(1.0, l * 1.5, 0.55);`;
  m.userData.uCap = { value: 1 };
  m.onBeforeCompile = s => {
    s.uniforms.uCap = m.userData.uCap;
    s.vertexShader = 'attribute float aS; attribute vec2 aL; varying float vS; varying vec2 vL; attribute vec2 aB; varying vec2 vB;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vS = aS; vL = aL; vB = aB;');
    s.fragmentShader = 'varying float vS; varying vec2 vL, vB; uniform float uCap, uEsc;\n' + RUIDO + '\n' + s.fragmentShader
      .replace('#include <map_fragment>', `float a = atan(vL.x, vL.y); ${pinta}\n c = mix(c, vec3(0.50,0.20,0.17), step(0.5, vB.x) * step(vB.x, 1.5) * smoothstep(0.1, 0.5, uCap)); c = mix(c, vec3(0.86,0.80,0.66), step(1.5, vB.x)); diffuseColor.rgb = pow(c, vec3(1.75));`)
      .replace('#include <normal_fragment_maps>', `{ float g = atan(vL.x, vL.y); vec2 q = vec2(g * ${tipo === 'naja' ? '3.4' : '3.8'}, vS * ${tipo === 'naja' ? '260.0' : '250.0'}); float e = escama(q); float vt = smoothstep(-0.30, -0.42, cos(g)); e = mix(e, smoothstep(0.0, 0.25, fract(vS * 190.0)), vt); float cb = smoothstep(0.045, 0.075, vS);  vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition); float bx = dFdx(e), by = dFdy(e); float lado = length(fwidth(q)); float k = mix(0.25, 1.0, cb) * step(vB.x, 0.5) * 0.55 * ${tipo === 'naja' ? '0.0011' : '0.0012'} * uEsc * smoothstep(0.9, 0.35, lado); vec3 r1 = cross(dy, normal), r2 = cross(normal, dx); float dt = dot(dx, r1); normal = normalize(abs(dt) * normal - sign(dt) * k * (bx * r1 + by * r2)); }`);
    s.uniforms.uEsc = m.userData.uEsc = m.userData.uEsc || { value: 1 };
  };
  m.customProgramCacheKey = () => 'cobra' + tipo; return m;
}
/** separa as ilhas soltas da malha (vértices soldados por posição): devolve o número da ilha de cada vértice e o tamanho dela */
function ilhas(g) { const p = g.attributes.position, m = new Map(), id = new Int32Array(p.count); let n = 0; for (let i = 0; i < p.count; i++) { const k = `${p.getX(i).toFixed(4)},${p.getY(i).toFixed(4)},${p.getZ(i).toFixed(4)}`; let v = m.get(k); if (v === undefined) m.set(k, v = n++); id[i] = v; } const pai = Int32Array.from({ length: n }, (_, i) => i), r = i => { while (pai[i] !== i) i = pai[i] = pai[pai[i]]; return i; }; const x = g.index.array; for (let i = 0; i < x.length; i += 3) { const a = r(id[x[i]]), b = r(id[x[i + 1]]); pai[a] = b; const c = r(id[x[i + 2]]); pai[r(b)] = c; } const o = new Int32Array(p.count), t = new Map(); for (let i = 0; i < p.count; i++) { o[i] = r(id[i]); t.set(o[i], (t.get(o[i]) || 0) + 1); } return { o, t }; }
/** junta as malhas de corpo em coordenadas próprias: z ao longo da cobra (focinho no maior z) */
async function base(tipo) {
  const o = await modelo(tipo === 'naja' ? 'naja_d' : 'vibora'); o.updateMatrixWorld(true); const L = []; let olhos = [];
  if (tipo === 'naja') {
    let sk = null; o.traverse(m => { if (m.isSkinnedMesh) { sk = sk || m; L.push(m); } });
    o.traverse(m => { if (m.isMesh && !m.isSkinnedMesh) { let b = m.parent; while (b && !b.isBone) b = b.parent; const i = sk.skeleton.bones.indexOf(b); // do olho para o espaço de repouso da malha
      const rep = new THREE.Matrix4().copy(sk.skeleton.boneInverses[i]).invert(), rel = b.matrixWorld.clone().invert().multiply(m.matrixWorld); const c = V().applyMatrix4(rel).applyMatrix4(rep); const r = V(0.258, 0, 0).applyMatrix4(rel).applyMatrix4(rep).distanceTo(c); olhos.push([c, r]); } });
  } else o.traverse(m => { if (m.isMesh) L.push(m); });
  const partes = L.map(m => { const g = new THREE.BufferGeometry(); g.setAttribute('position', m.geometry.attributes.position.clone()); g.setAttribute('normal', m.geometry.attributes.normal.clone()); if (m.geometry.attributes.uv) g.setAttribute('uv', m.geometry.attributes.uv.clone()); g.setIndex(m.geometry.index.clone()); if (tipo !== 'naja') { g.applyMatrix4(m.matrixWorld); } g.userData = { lingua: tipo === 'naja' && m.geometry.attributes.position.count < 2000 }; return { g, mapa: m.material.map }; });
  return { partes, olhos };
}
class Cobra {
  constructor(tipo, B, comp) {
    this.tipo = tipo; this.comp = comp; this.grupo = new THREE.Group(); this.capelo = 1; this.esp = tipo === 'naja' ? 0.72 : 1; this.mat = material(tipo);
    // eixo: na naja z já é o comprimento; na víbora o corpo está em x com a cabeça em -x
    const cx = (p, i) => tipo === 'naja' ? [p.getX(i), p.getY(i), p.getZ(i)] : [p.getZ(i), p.getY(i), -p.getX(i)];
    let z0 = 1e9, z1 = -1e9; for (const P of B.partes) { const p = P.g.attributes.position; if (P.g.userData.lingua) continue; for (let i = 0; i < p.count; i++) { const z = cx(p, i)[2]; if (z < z0) z0 = z; if (z > z1) z1 = z; } }
    this.z0 = z0; this.z1 = z1; this.k = comp / (z1 - z0); const N = 160, sx = new Float32Array(N + 1), sy = new Float32Array(N + 1), mi = new Float32Array(N + 1).fill(1e9), ma = new Float32Array(N + 1).fill(-1e9), li = new Float32Array(N + 1).fill(1e9), la = new Float32Array(N + 1).fill(-1e9);
    for (const P of B.partes) { if (P.g.userData.lingua) continue; const p = P.g.attributes.position; for (let i = 0; i < p.count; i++) { const [x, y, z] = cx(p, i), j = Math.round((z1 - z) / (z1 - z0) * N); mi[j] = Math.min(mi[j], y); ma[j] = Math.max(ma[j], y); li[j] = Math.min(li[j], x); la[j] = Math.max(la[j], x); } }
    for (let j = 0; j <= N; j++) { if (mi[j] > ma[j]) { sx[j] = sx[j - 1] || 0; sy[j] = sy[j - 1] || 0; continue; } sx[j] = (li[j] + la[j]) / 2; sy[j] = (mi[j] + ma[j]) / 2; }
    const lis = a => { const b = a.slice(); for (let j = 0; j <= N; j++) { let s = 0, n = 0; for (let q = -3; q <= 3; q++) if (j + q >= 0 && j + q <= N) { s += a[j + q]; n++; } b[j] = s / n; } return b; }; const X = lis(sx), Y = lis(sy); this.raio = j => (ma[j] - mi[j]) / 2 * this.k * this.esp;
    const eixo = z => { const u = clamp((z1 - z) / (z1 - z0)) * N, j = Math.min(N - 1, Math.floor(u)), f = u - j; return [lerp(X[j], X[j + 1], f), lerp(Y[j], Y[j + 1], f)]; }; this.eixo = eixo;
    this.pecas = B.partes.map(P => { const g = P.g, p = g.attributes.position, n = g.attributes.normal, q = p.count, L = new Float32Array(q * 6), aS = new Float32Array(q), aL = new Float32Array(q * 2);
      for (let i = 0; i < q; i++) { const [x, y, z] = cx(p, i), [nx, ny, nz] = cx(n, i), [ex, ey] = eixo(z); L.set([x - ex, y - ey, z, nx, ny, nz], i * 6); aS[i] = (z1 - z) / (z1 - z0); aL[i * 2] = x - ex; aL[i * 2 + 1] = y - ey; }
      const parte = new Uint8Array(q), aB = new Float32Array(q * 2); if (tipo === 'naja' && !g.userData.lingua && q > 60000) { const { o, t } = ilhas(g); const med = new Map(); for (let i = 0; i < q; i++) { const m = med.get(o[i]) || [0, -1e9, 1e9]; m[0]++; m[1] = Math.max(m[1], p.getY(i)); m[2] = Math.min(m[2], p.getZ(i)); med.set(o[i], m); } for (let i = 0; i < q; i++) { const m = med.get(o[i]); if (m[0] > 15000 && m[0] < 20000) { parte[i] = 1; if (n.getY(i) > 0.15 && p.getZ(i) > 0.3) aB[i * 2] = 1; } else if (m[0] < 100) { parte[i] = m[1] > 0.6 ? 2 : 3; aB[i * 2] = 2; } else if (p.getZ(i) > 0.3 && n.getY(i) < -0.2 && Math.abs(p.getX(i)) < 0.78 && p.getY(i) < 1.75) aB[i * 2] = 1; } } if (g.userData.lingua) parte.fill(4); g.setAttribute('aB', new THREE.BufferAttribute(aB, 2));
      g.setAttribute('aS', new THREE.BufferAttribute(aS, 1)); g.setAttribute('aL', new THREE.BufferAttribute(aL, 2)); let mt = this.mat; if (g.userData.lingua) mt = new THREE.MeshPhysicalMaterial({ color: 0x1c0a10, roughness: 0.35, side: THREE.DoubleSide }); else if (tipo !== 'naja') { this.mat.map = P.mapa; }
      const me = new THREE.Mesh(g, mt); me.castShadow = me.receiveShadow = true; me.frustumCulled = false; this.grupo.add(me); return { g, L, aS, q, parte, lingua: g.userData.lingua }; });
    this.olhos = B.olhos.map(([c, r]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r * this.k * 1.02, 24, 18), new THREE.MeshPhysicalMaterial({ color: 0x120a06, roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.03 })); m.userData.c = c; this.grupo.add(m); return m; });
  }
  /** pontos: V[] do focinho à cauda (qualquer espaçamento); cima(s, tangente) → vetor "costas"; capelo 0..1; lingua 0..1 */
  posar(pontos, { capelo = this.capelo, cima = null, lingua = 0.0, giro = 0, boca = 0 } = {}) {
    const cv = new THREE.CatmullRomCurve3(pontos, false, 'centripetal'); cv.arcLengthDivisions = 600; const comp = cv.getLength(), N = 260, F = [];
    let ant = null; for (let i = 0; i <= N; i++) { const s = i / N * this.comp, u = Math.min(1, s / comp), p = cv.getPointAt(u), t = cv.getTangentAt(u).negate(); if (s > comp) p.addScaledVector(t, -(s - comp)); // t aponta para o focinho
      let c = cima ? cima(i / N, t).clone() : V(0, 1, 0); c.addScaledVector(t, -c.dot(t)); if (c.lengthSq() < 0.02 && ant) { c.copy(ant).addScaledVector(t, -ant.dot(t)); } c.normalize(); if (ant && !cima) { const w = clamp(Math.hypot(t.x, t.z) * 2.2 - 0.2); const q = ant.clone().addScaledVector(t, -ant.dot(t)).normalize(); c.lerp(q, 1 - Math.max(0.06, w * 0.5)).normalize(); c.addScaledVector(t, -c.dot(t)).normalize(); } ant = c; if (giro) c = c.clone().applyAxisAngle(t, giro); F.push([p, t, c, V().crossVectors(c, t)]); }
    this.F = F; const { z0, z1, k, esp } = this, h = this.tipo === 'naja', K = this.tipo === 'naja' ? 1 : 1; const larg = s => { if (!h) return 1; const w = Math.exp(-Math.pow((s - 0.150) / 0.058, 2)); return lerp(1, lerp(0.34, 1.0, capelo), clamp(w * 1.2)); }, fino = s => h ? lerp(1, lerp(1, 0.72, capelo), clamp(Math.exp(-Math.pow((s - 0.150) / 0.055, 2)))) : 1;
    this.mat.userData.uCap.value = boca; if (this.mat.userData.uEsc) this.mat.userData.uEsc.value = 1; else this.mat.userData.uEsc = { value: 1 };
    for (const P of this.pecas) { const po = P.g.attributes.position.array, no = P.g.attributes.normal.array, L = P.L; for (let i = 0; i < P.q; i++) { const a = i * 6; let X0 = L[a], Y0 = L[a + 1], z = L[a + 2]; const pt = P.parte[i]; if (pt) { const f1 = 1 - boca; if (pt === 2) Y0 = lerp(Y0, 0.05, f1 * 0.75); else { if (pt === 4) z += lerp(-2.6, 0.4, lingua); if (pt === 4) { X0 *= 0.7; } const g = -0.50 * f1 * (pt === 4 ? 0.8 : 1), zz = z - 0.2, w = clamp(zz / 0.5), yy = Y0 + 0.25; const cg = Math.cos(g * w), sg = Math.sin(g * w); if (zz > 0) { Y0 = yy * cg - zz * sg - 0.25; z = 0.2 + yy * sg + zz * cg; } } } const s = (z1 - z) / (z1 - z0), u = clamp(s) * N, j = Math.min(N - 1, Math.floor(u)), f = u - j, A = F[j], B = F[j + 1], cab = 1 - clamp((s - 0.05) / 0.05), e = lerp(esp, 0.86, h ? cab : 0) * k, lx = X0 * e * larg(s), ly = Y0 * e * fino(s), fr = s < 0 ? -s * this.comp : 0;
      const px = lerp(A[0].x, B[0].x, f), py = lerp(A[0].y, B[0].y, f), pz = lerp(A[0].z, B[0].z, f), t = A[1], c = A[2], d = A[3], c2 = B[2], d2 = B[3]; const cX = lerp(c.x, c2.x, f), cY = lerp(c.y, c2.y, f), cZ = lerp(c.z, c2.z, f), dX = lerp(d.x, d2.x, f), dY = lerp(d.y, d2.y, f), dZ = lerp(d.z, d2.z, f);
      po[i * 3] = px + dX * lx + cX * ly + t.x * fr; po[i * 3 + 1] = py + dY * lx + cY * ly + t.y * fr; po[i * 3 + 2] = pz + dZ * lx + cZ * ly + t.z * fr; const nx = L[a + 3], ny = L[a + 4], nz = L[a + 5]; no[i * 3] = dX * nx + cX * ny + t.x * nz; no[i * 3 + 1] = dY * nx + cY * ny + t.y * nz; no[i * 3 + 2] = dZ * nx + cZ * ny + t.z * nz; }
      P.g.attributes.position.needsUpdate = P.g.attributes.normal.needsUpdate = true; }
    for (const m of this.olhos) { const c = m.userData.c, s = (z1 - c.z) / (z1 - z0), [ex, ey] = this.eixo(c.z), A = F[Math.round(clamp(s) * N)]; m.position.copy(A[0]).addScaledVector(A[3], (c.x - ex) * 0.86 * k).addScaledVector(A[2], (c.y - ey) * 0.86 * k); }
  }
}
const cache = {};
export async function cobra(tipo, comp) { const B = await base(tipo); return new Cobra(tipo, B, comp); }
export const naja = (comp = 1.52) => cobra('naja', comp), vibora = (comp = 1.1) => cobra('vibora', comp);
/** curva serpenteando no chão: cabeça em `p`, direção `ang`, avanço `d` (o corpo passa por onde a cabeça passou) */
export function rasteja({ comp = 1.52, x = 0, z = 0, ang = 0, d = 0, amp = 0.09, onda = 0.52, alt = 0.02, erguer = 0, n = 46, caminho = null } = {}) {
  const P = [], ca = Math.cos(ang), sa = Math.sin(ang); for (let i = 0; i <= n; i++) { const s = i / n * comp * 1.12, q = d - s, m = Math.min(1, 0.35 + s / 0.35); if (caminho) { const c = caminho(q); P.push(V(c.x, c.y + alt + erguer * Math.exp(-s * s / 0.012), c.z)); continue; } const l = Math.sin(q / onda * Math.PI * 2) * amp * m; P.push(V(x + ca * q - sa * l, alt + erguer * Math.exp(-s * s / 0.012), z + sa * q + ca * l)); } return P;
}
/** naja erguida: corpo enrolado no chão e a frente em pé. alt = altura da cabeça, olha para +z; t balança */
export function erguida({ comp = 1.52, alt = 0.42, t = 0, bote = 0, raio = 0.15 } = {}) {
  const P = [], bal = Math.sin(t * 1.1) * 0.025; const cab = V(bal, alt - bote * alt * 0.45, 0.13 + bote * 0.42);
  P.push(cab, V(bal * 0.9, cab.y + 0.030 - bote * 0.028, cab.z - 0.055), V(bal * 0.7, cab.y + 0.022 - bote * 0.02, cab.z - 0.10 - bote * 0.05), V(bal * 0.6, cab.y - 0.03, lerp(0.005, cab.z - 0.2, bote)), V(bal * 0.4, lerp(alt * 0.68, alt * 0.5, bote), lerp(0.0, 0.16, bote)), V(bal * 0.15, alt * 0.34, lerp(-0.02, 0.03, bote)), V(0, alt * 0.11, 0.0), V(0.02, 0.026, 0.06));
  let a = 1.1; for (let i = 0; i < 34; i++) { const r = raio * (1 + 0.012 * i); P.push(V(0.02 + Math.sin(a) * r * 0.9 - 0.03, 0.024 + (i > 24 ? 0.0 : 0), Math.cos(a) * r - 0.02)); a += 0.3; } return P;
}
