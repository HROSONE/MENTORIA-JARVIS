// MORCEGO-VAMPIRO (Desmodus rotundus) procedural em Three.js, em metros (corpo ~8 cm, envergadura ~35 cm). Focinho para +z, cima +y.
// Pelo em camadas (shell fur), asas com ossos e membrana recalculadas por quadro: `posar({ bat, fecha, boca, lingua, cabeca })`.
import * as THREE from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

function esculpir(g, f) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = f(V().fromBufferAttribute(p, i)); p.setXYZ(i, v.x, v.y, v.z); } g.deleteAttribute('uv'); g.deleteAttribute('normal'); const h = mergeVertices(g, 1e-6); h.computeVertexNormals(); return h; }
/** pelo: N cascas ao longo da normal, com fios recortados por ruído em células */
function pelagem(geo, { comp = 0.006, n = 22, dens = 2600, cor = 0x4a3426, ponta = 0x8a6a50, ventre = 0x9a8570, mascara = '1.0' } = {}) {
  const g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const k = i / (n - 1), m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85 });
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, { uK: { value: k }, uC: { value: new THREE.Color(cor) }, uP: { value: new THREE.Color(ponta) }, uV: { value: new THREE.Color(ventre) } });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uK; varying vec3 vP; varying vec3 vNo;')
        .replace('#include <begin_vertex>', `vec3 transformed = position + (normalize(normal) + vec3(0.0, -0.25, -0.9) * uK) * uK * ${comp.toFixed(5)}; vP = position; vNo = normal;`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        uniform float uK; uniform vec3 uC, uP, uV; varying vec3 vP; varying vec3 vNo;
        float h3(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }`)
        .replace('#include <color_fragment>', `
        vec3 q = vP * ${dens.toFixed(1)}, c = floor(q); float r = h3(c), d = length(fract(q) - 0.5); float msk = ${mascara};
        if (uK > 0.0 && (r * msk < uK * 0.95 || d > 0.62 * (1.0 - uK * 0.75))) discard;
        diffuseColor.rgb = mix(mix(uC, uV, smoothstep(0.1, -0.7, vNo.y)), uP, uK * 0.7) * (0.35 + 0.75 * uK) * (0.8 + 0.4 * r);`);
    };
    const c = new THREE.Mesh(geo, m); c.castShadow = i === 0; c.receiveShadow = true; g.add(c);
  }
  return g;
}

export function criarMorcego() {
  const G = new THREE.Group(); G.name = 'morcego';
  const pele = new THREE.MeshPhysicalMaterial({ color: 0x8a5f55, roughness: 0.55, clearcoat: 0.15 }), escura = new THREE.MeshPhysicalMaterial({ color: 0x3a2a26, roughness: 0.6 });
  // corpo
  const gc = esculpir(new THREE.SphereGeometry(1, 48, 32), v => { const t = v.z; return V(v.x * 0.0175 * (1 + 0.12 * t), v.y * 0.0165 * (1 + 0.05 * t), v.z * 0.036); });
  G.add(pelagem(gc, { comp: 0.0060 }));
  // cabeça: crânio + focinho curto e achatado
  const cab = new THREE.Group(); cab.position.set(0, 0.006, 0.040); G.add(cab);
  const gh = esculpir(new THREE.SphereGeometry(1, 64, 48), v => { const f = clamp((v.z - 0.35) / 0.65), a = 1 - 0.42 * f; return V(v.x * 0.0125 * a, v.y * 0.0118 * (1 - 0.40 * f) - 0.0022 * f, v.z * 0.0135 + 0.0035 * f); });
  cab.add(new THREE.Mesh(gh, pele)); cab.add(pelagem(gh, { comp: 0.0030, dens: 3400, mascara: 'smoothstep(0.0100, 0.000, vP.z)' }));
  const elip = (m, rx, ry, rz, x, y, z, pai = cab) => { const o = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 18), m); o.scale.set(rx, ry, rz); o.position.set(x, y, z); o.castShadow = true; pai.add(o); return o; };
  // nariz em ferradura, com sulcos
  elip(pele, 0.0050, 0.0042, 0.0026, 0, 0.0008, 0.0163); const nar = new THREE.MeshPhysicalMaterial({ color: 0xa87468, roughness: 0.45 });
  for (const s of [-1, 1]) { elip(nar, 0.0019, 0.0030, 0.0018, s * 0.0026, 0.0014, 0.0180); elip(new THREE.MeshBasicMaterial({ color: 0x120707 }), 0.0007, 0.0010, 0.0006, s * 0.0013, 0.0004, 0.0196); }
  // boca que abre, dentes e língua
  const mand = new THREE.Group(); mand.position.set(0, -0.0042, 0.006); cab.add(mand); elip(pele, 0.0052, 0.0022, 0.0078, 0, -0.0012, 0.0052, mand);
  const interior = elip(new THREE.MeshStandardMaterial({ color: 0x3a0d10, roughness: 0.5 }), 0.0042, 0.0016, 0.0070, 0, 0.0004, 0.0052, mand);
  const dm = new THREE.MeshPhysicalMaterial({ color: 0xfff6e2, roughness: 0.25, clearcoat: 0.6 }); for (const s of [-1, 1]) { const d = new THREE.Mesh(new THREE.ConeGeometry(0.0008, 0.0036, 8), dm); d.position.set(s * 0.0013, -0.0042, 0.0172); d.rotation.x = Math.PI; cab.add(d); }
  const ling = elip(new THREE.MeshPhysicalMaterial({ color: 0xd8606a, roughness: 0.3, clearcoat: 0.7 }), 0.0020, 0.0009, 0.0060, 0, 0.0014, 0.0060, mand);
  // olhos
  for (const s of [-1, 1]) elip(new THREE.MeshPhysicalMaterial({ color: 0x070505, roughness: 0.05, clearcoat: 1 }), 0.0018, 0.0019, 0.0017, s * 0.0076, 0.0036, 0.0086);
  // orelhas pontudas em concha
  for (const s of [-1, 1]) {
    const g = new THREE.PlaneGeometry(1, 1, 16, 20), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const u = p.getX(i) * 2, v = p.getY(i) + 0.5, larg = 0.0066 * Math.pow(Math.sin(Math.PI * clamp(0.12 + 0.86 * v)), 0.7) * (1 - 0.35 * v); p.setXYZ(i, u * larg, v * 0.0185, -0.0055 * (1 - u * u) * (1 - 0.5 * v) + 0.002 * v * v); }
    g.computeVertexNormals(); const o = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: 0x9a6d60, roughness: 0.6, side: THREE.DoubleSide })); o.position.set(s * 0.0088, 0.0068, 0.0005); o.rotation.set(-0.12, s * 0.55, -s * 0.42); o.castShadow = true; cab.add(o);
  }
  // asas
  const mb = new THREE.MeshPhysicalMaterial({ color: 0x4a332c, roughness: 0.5, side: THREE.DoubleSide, sheen: 0.6, sheenColor: new THREE.Color(0x9a5a40), sheenRoughness: 0.5 });
  const NU = 14, NV = 10, asas = [1, -1].map(s => {
    const paineis = [0, 1, 2].map(() => { const g = new THREE.PlaneGeometry(1, 1, NU, NV); const m = new THREE.Mesh(g, mb); m.castShadow = true; m.frustumCulled = false; G.add(m); return g; });
    const ossos = Array.from({ length: 8 }, (_, i) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(i < 2 ? 0.0021 : 0.0008, i < 2 ? 0.0026 : 0.0012, 1, 8), i < 2 ? pele : escura); m.castShadow = true; m.frustumCulled = false; G.add(m); return m; });
    return { s, paineis, ossos };
  });
  const liga = (m, a, b) => { m.position.copy(a).add(b).multiplyScalar(0.5); m.scale.set(1, a.distanceTo(b), 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); };
  const A = {
    grupo: G, cabeca: cab,
    /** bat: ângulo da batida (rad, + = asa para cima); fecha 0 voando .. 1 pousado de quatro; boca/lingua 0..1; cabeca [x, y] inclina */
    posar({ bat = 0, fecha = 0, boca = 0, lingua = 0, inclina = 0, vira = 0 } = {}) {
      mand.rotation.x = 0.42 * boca; ling.position.z = 0.0060 + 0.0085 * lingua; ling.rotation.x = 0.25 * lingua; cab.rotation.set(inclina, vira, 0);
      for (const { s, paineis, ossos } of asas) {
        const ab = {   // aberta: pontos no plano, depois giram em torno do ombro (a ponta atrasa em relação à base)
          S: [0.012, 0.006, 0.018], E: [0.046, 0.006, -0.004], W: [0.090, 0.006, 0.034], D: [0.094, 0.010, 0.043], F3: [0.178, 0.004, 0.004], F4: [0.150, 0.004, -0.050], F5: [0.096, 0.004, -0.066], P: [0.012, -0.004, -0.040] };
        const fe = { S: [0.012, 0.004, 0.018], E: [0.027, 0.012, -0.004], W: [0.026, -0.020, 0.034], D: [0.024, -0.022, 0.045], F3: [0.036, 0.004, -0.030], F4: [0.033, 0.000, -0.036], F5: [0.029, -0.006, -0.038], P: [0.014, -0.014, -0.036] };
        const Q = {}; for (const k in ab) { const v = V(...ab[k]), d = v.x - 0.012, at = d > 0 ? bat - 0.55 * Math.cos(0) * 0 : 0, an = at * (0.72 + 0.28 * Math.min(1, d / 0.09)); const c = Math.cos(an), q = Math.sin(an); const w = V(0.012 + d * c, v.y + d * q, v.z - 0.012 * Math.abs(q) * d / 0.1); w.lerp(V(...fe[k]), fecha); w.x *= s; Q[k] = w; }
        const L = (a, b, k) => a.clone().lerp(b, k);
        const borda = [u => L(Q.W, Q.F3, u), u => L(Q.W, Q.F4, u), u => L(Q.W, Q.F5, u), u => L(Q.S, Q.P, u)];
        paineis.forEach((g, i) => { const p = g.attributes.position, sag = 0.010 * (1 - fecha) * -Math.sign(bat || 1) * Math.min(1, Math.abs(bat) + 0.3);
          for (let j = 0; j < p.count; j++) { const u0 = j % (NU + 1) / NU, v = Math.floor(j / (NU + 1)) / NV; const u = u0 * (1 - 0.24 * Math.sin(Math.PI * v) * u0 * u0 * (1 - 0.6 * fecha));
            const q = L(borda[i](u), borda[i + 1](u), v); if (i === 2) { const e = Q.E.clone().sub(L(Q.W, Q.S, 0.5)); q.addScaledVector(e, Math.pow(1 - u, 2) * 4 * v * (1 - v)); } q.y += sag * Math.sin(Math.PI * v) * u; p.setXYZ(j, q.x, q.y, q.z); }
          p.needsUpdate = true; g.computeVertexNormals(); });
        [[Q.S, Q.E], [Q.E, Q.W], [Q.W, Q.D], [Q.W, Q.F3], [Q.W, Q.F4], [Q.W, Q.F5], [Q.P, V(s * 0.006, 0, -0.026)], [Q.P, V(Q.P.x + s * 0.006, Q.P.y - 0.006, Q.P.z - 0.010)]].forEach(([a, b], i) => liga(ossos[i], a, b));
      }
      return A;
    },
  };
  A.posar(); return A;
}
