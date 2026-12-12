// Dentro do tubo depois de centrifugar, em micrômetros (1 unidade = 1 µm), numa coluna vertical.
// Plasma amarelo-palha em cima (só proteínas soltas), a faixa fina com glóbulos brancos (~12 µm) e plaquetas (~2–3 µm),
// e embaixo os glóbulos vermelhos (discos bicôncavos de ~7,5 µm × 2 µm) empilhados e apertados.
// Faixas em y: vermelhos y < Y_VERM; faixa branca Y_VERM..Y_BRANCA; plasma acima.
import * as THREE from 'three';
import { mulberry32 } from '../../core/util.js';

export const Y_VERM = 0, Y_BRANCA = 16;
const R = 34;                                                     // raio da coluna povoada

function discoBiconcavo() {
  // perfil clássico do glóbulo vermelho (Evans & Fung), raio 3,75 µm
  const pts = [], R0 = 3.75, n = 24;
  for (let i = 0; i <= n; i++) {
    const x = (i / n) * R0, r = x / R0, r2 = r * r;
    const h = 0.5 * R0 * Math.sqrt(Math.max(0, 1 - r2)) * (0.0518 + 2.0026 * r2 - 4.491 * r2 * r2);
    pts.push(new THREE.Vector2(x, Math.max(0.05, h)));
  }
  const cima = pts.slice(), baixo = pts.slice().reverse().map(p => new THREE.Vector2(p.x, -p.y));
  const perfil = [new THREE.Vector2(0, -cima[0].y)].concat(baixo.reverse().slice(1)).concat(cima.slice().reverse());
  // perfil fechado: do centro de baixo até a borda e de volta pelo topo até o centro
  const P = []; for (let i = 0; i <= n; i++) P.push(new THREE.Vector2(pts[i].x, -pts[i].y)); for (let i = n; i >= 0; i--) P.push(new THREE.Vector2(pts[i].x, pts[i].y));
  return new THREE.LatheGeometry(P, 28);
}

export function criarMicro() {
  const g = new THREE.Group(); g.name = 'micro';
  const rnd = mulberry32(77);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(), P = new THREE.Vector3();
  // glóbulos vermelhos: empilhados como moedas tortas, bem apertados
  const geoV = discoBiconcavo();
  const matV = new THREE.MeshPhysicalMaterial({ color: 0xb3121c, roughness: 0.42, clearcoat: 0.35, clearcoatRoughness: 0.4, sheen: 0.6, sheenColor: new THREE.Color(0xff6a5a), sheenRoughness: 0.5 });
  const NV = 2600, verm = new THREE.InstancedMesh(geoV, matV, NV);
  for (let i = 0; i < NV; i++) {
    const a = rnd() * Math.PI * 2, rr = Math.sqrt(rnd()) * R;
    P.set(Math.cos(a) * rr, Y_VERM - 1.6 - rnd() * 34, Math.sin(a) * rr);
    E.set((rnd() - 0.5) * 2.6, rnd() * 6.28, (rnd() - 0.5) * 2.6); Q.setFromEuler(E); const s = 0.9 + rnd() * 0.2; S.set(s, s, s);
    M4.compose(P, Q, S); verm.setMatrixAt(i, M4);
    const c = new THREE.Color(0xb3121c).offsetHSL((rnd() - 0.5) * 0.02, 0, (rnd() - 0.5) * 0.08); verm.setColorAt(i, c);
  }
  g.add(verm);
  // glóbulos brancos: esferas enrugadas, translúcidas, com núcleo lilás aparecendo
  const geoB = new THREE.IcosahedronGeometry(6, 5); { const p = geoB.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = 1 + 0.06 * Math.sin(v.x * 2.1) * Math.sin(v.y * 2.3) * Math.sin(v.z * 1.9) + 0.03 * Math.sin(v.x * 5 + v.y * 4); v.multiplyScalar(n); p.setXYZ(i, v.x, v.y, v.z); } geoB.computeVertexNormals(); }
  const matB = new THREE.MeshPhysicalMaterial({ color: 0xf1ece4, roughness: 0.55, transmission: 0, transparent: true, opacity: 0.82, sheen: 1, sheenColor: new THREE.Color(0xffffff), clearcoat: 0.3 });
  const matN = new THREE.MeshStandardMaterial({ color: 0x7a4fa8, roughness: 0.6 });
  const brancos = [];
  for (let i = 0; i < 22; i++) {
    const a = rnd() * Math.PI * 2, rr = Math.sqrt(rnd()) * (R - 4);
    const b = new THREE.Group(); b.position.set(Math.cos(a) * rr, Y_VERM + 5 + rnd() * (Y_BRANCA - 9), Math.sin(a) * rr); b.rotation.set(rnd() * 6, rnd() * 6, rnd() * 6);
    const s = 0.85 + rnd() * 0.35; b.scale.setScalar(s);
    b.add(new THREE.Mesh(geoB, matB));
    for (let k = 0; k < 3; k++) { const n = new THREE.Mesh(new THREE.SphereGeometry(2.0, 16, 12), matN); n.position.set(Math.cos(k * 2.1) * 2.0, Math.sin(k * 1.7) * 1.2, Math.sin(k * 2.1) * 1.6); n.scale.set(1, 0.8, 0.9); b.add(n); }
    g.add(b); brancos.push(b);
  }
  // plaquetas: discos pequenos e irregulares
  const geoP = new THREE.SphereGeometry(1.2, 12, 8); geoP.scale(1, 0.4, 0.8);
  const plaq = new THREE.InstancedMesh(geoP, new THREE.MeshStandardMaterial({ color: 0xd9b6c8, roughness: 0.6 }), 260);
  for (let i = 0; i < 260; i++) { const a = rnd() * Math.PI * 2, rr = Math.sqrt(rnd()) * R; P.set(Math.cos(a) * rr, Y_VERM + 1 + rnd() * (Y_BRANCA - 2), Math.sin(a) * rr); E.set(rnd() * 6, rnd() * 6, rnd() * 6); Q.setFromEuler(E); const s = 0.7 + rnd() * 0.8; S.set(s, s, s); M4.compose(P, Q, S); plaq.setMatrixAt(i, M4); }
  g.add(plaq);
  // proteínas soltas no plasma (pontinhos que brilham contra a luz)
  const geoQ = new THREE.IcosahedronGeometry(0.35, 1);
  const prot = new THREE.InstancedMesh(geoQ, new THREE.MeshStandardMaterial({ color: 0xffe7a0, roughness: 0.4, emissive: 0x6a4a10, emissiveIntensity: 0.3 }), 900);
  for (let i = 0; i < 900; i++) { const a = rnd() * Math.PI * 2, rr = Math.sqrt(rnd()) * R * 1.3; P.set(Math.cos(a) * rr, Y_BRANCA + 1 + rnd() * 90, Math.sin(a) * rr); E.set(rnd() * 6, rnd() * 6, rnd() * 6); Q.setFromEuler(E); const s = 0.5 + rnd() * 1.4; S.set(s, s, s); M4.compose(P, Q, S); prot.setMatrixAt(i, M4); }
  g.add(prot);
  // luz: vem de cima, filtrada pelo plasma (amarela) e um contra de lado
  const sol = new THREE.DirectionalLight(0xfff1c8, 2.4); sol.position.set(20, 80, 30); g.add(sol, sol.target);
  const contra = new THREE.DirectionalLight(0xffd0b0, 1.2); contra.position.set(-40, 10, -30); g.add(contra);
  const hemi = new THREE.HemisphereLight(0xfff0c0, 0x5a0808, 0.8); g.add(hemi);
  return {
    grupo: g, brancos, luzes: [sol, contra, hemi],
    /** névoa segue a camada onde a câmera está: amarela no plasma, leitosa na faixa branca, vermelho-escura embaixo */
    nevoa(scene, yCam) {
      const plasma = new THREE.Color(0xe8b85a), leite = new THREE.Color(0xe9e1d2), sangue = new THREE.Color(0x4a0508);
      const c = yCam > Y_BRANCA + 6 ? plasma : yCam > Y_VERM + 2 ? plasma.clone().lerp(leite, Math.min(1, (Y_BRANCA + 6 - yCam) / 8)) : leite.clone().lerp(sangue, Math.min(1, (Y_VERM + 2 - yCam) / 6));
      scene.background = c; scene.fog = new THREE.FogExp2(c, yCam > Y_BRANCA ? 0.012 : 0.028);
    },
    animar(t) { brancos.forEach((b, i) => { b.rotation.y = t * 0.15 + i; b.position.y += Math.sin(t * 0.7 + i) * 0.002; }); },
  };
}
