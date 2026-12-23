// A "bazuca" (aplicador automático de fita para juntas de drywall), modelada a partir das fotos e do manual da Ames:
// tubo principal de alumínio cheio de massa (pistão por dentro), tubo de controle azul que desliza (empurra = avança a fita,
// puxa = corta), cabeça com placas laterais de inox, roda de tração, roda vincadora, eixo com o rolo de fita, lâmina e
// a válvula de enchimento. Frame local: eixo +y vai do cabo (y = 0) até a ponta (y = PONTA); +z = lado de cima (rolo).
import * as THREE from 'three';
import { canvasTex } from '../../core/motor.js';
import { texFita } from './sala.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const PONTA = 1.475;                        // ponto da roda que encosta na parede
export const RODA = { y: 1.445, z: 0.0, r: 0.03 };
export const ROLO = { y: 1.315, z: 0.088, r: 0.062, w: 0.052 };

const M = {
  alu: new THREE.MeshPhysicalMaterial({ color: 0xc9ced4, roughness: 0.32, metalness: 0.9, clearcoat: 0.3 }),
  inox: new THREE.MeshStandardMaterial({ color: 0xf3f5f7, roughness: 0.3, metalness: 0.5, side: THREE.DoubleSide }),
  azul: new THREE.MeshPhysicalMaterial({ color: 0x2a62c9, roughness: 0.3, metalness: 0.75, clearcoat: 0.5 }),
  vermelho: new THREE.MeshStandardMaterial({ color: 0xd3262b, roughness: 0.4, metalness: 0.2 }),
  borracha: new THREE.MeshStandardMaterial({ color: 0x17191c, roughness: 0.7 }),
  aco: new THREE.MeshStandardMaterial({ color: 0xa3aab1, roughness: 0.32, metalness: 0.8 }),
  latao: new THREE.MeshStandardMaterial({ color: 0xc89a3c, roughness: 0.3, metalness: 1.0 }),
  papelao: new THREE.MeshStandardMaterial({ color: 0x9a7348, roughness: 0.85 }),
  massa: new THREE.MeshStandardMaterial({ color: 0xe3e0d8, roughness: 0.75 }),
};
const cil = (r1, r2, h, mat, seg = 32) => new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat);

/** fita como tira que segue pontos (no frame local da bazuca); largura no eixo x */
function criarTira(pai, n = 40) {
  const pos = new Float32Array((n + 1) * 2 * 3), uv = new Float32Array((n + 1) * 2 * 2), idx = [];
  for (let i = 0; i < n; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx);
  const mt = new THREE.MeshStandardMaterial({ map: texFita(), roughness: 0.85, side: THREE.DoubleSide });
  const m = new THREE.Mesh(geo, mt); m.castShadow = true; m.frustumCulled = false; pai.add(m);
  return {
    malha: m,
    /** pts: Vector3[] (local); comp: até que comprimento desenhar (m); w: largura */
    set(pts, comp = Infinity, w = ROLO.w) {
      const curva = new THREE.CatmullRomCurve3(pts, false, 'centripetal'), total = curva.getLength(), L = Math.min(total, comp);
      m.visible = L > 0.002; if (!m.visible) return;
      for (let i = 0; i <= n; i++) {
        const p = curva.getPointAt((i / n) * L / total);
        pos.set([p.x - w / 2, p.y, p.z], i * 6); pos.set([p.x + w / 2, p.y, p.z], i * 6 + 3);
        const v = (i / n) * L / 0.5; uv.set([0, v, 1, v], i * 4);
      }
      geo.attributes.position.needsUpdate = true; geo.attributes.uv.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
    },
  };
}

export function criarBazuca() {
  const g = new THREE.Group(); g.name = 'bazuca';
  // tubo principal (alumínio) com a etiqueta da marca
  const tubo = cil(0.026, 0.026, 1.22, M.alu, 40); tubo.position.y = 0.61 + 0.0; g.add(tubo);
  // etiqueta em volta do tubo: o texto corre ao longo do tubo (canvas: largura = volta, altura = comprimento, pixels quadrados)
  const etq = new THREE.Mesh(new THREE.CylinderGeometry(0.0263, 0.0263, 0.26, 48, 1, true), new THREE.MeshStandardMaterial({ roughness: 0.5, map: canvasTex(512, 816, (c, w, h) => {
    c.fillStyle = '#f4f6f9'; c.fillRect(0, 0, w, h); c.fillStyle = '#1d4f91'; c.fillRect(0, 0, w, 30); c.fillRect(0, h - 30, w, 30);
    c.font = 'bold 62px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (const u of [0.25, 0.75]) { c.save(); c.translate(w * u, h / 2); c.rotate(-Math.PI / 2); c.fillStyle = '#1d4f91'; c.fillText('HRYZ ANIMATION', 0, 2, 740); c.restore(); }
  }) }));
  etq.position.y = 0.86; g.add(etq);
  // tubo de controle (desliza) com punhos de borracha e o gatilho
  const ctrl = new THREE.Group(); g.add(ctrl);
  const manga = cil(0.032, 0.032, 0.56, M.azul, 40); manga.position.y = 0.33; ctrl.add(manga);
  for (const [y, h] of [[0.15, 0.16], [0.5, 0.12]]) { const p = cil(0.0345, 0.0345, h, M.borracha, 40); p.position.y = y; ctrl.add(p); for (let k = 0; k < 6; k++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.0347, 0.0018, 6, 40), M.borracha); r.rotation.x = Math.PI / 2; r.position.y = y - h / 2 + (k + 0.5) * h / 6; ctrl.add(r); } }
  const anel = new THREE.Mesh(new THREE.TorusGeometry(0.036, 0.005, 10, 40), M.vermelho); anel.rotation.x = Math.PI / 2; anel.position.y = 0.05; ctrl.add(anel);
  const tampaFim = cil(0.03, 0.03, 0.03, M.borracha); tampaFim.position.y = -0.005; g.add(tampaFim);
  const gat = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.05, 0.02), M.vermelho); gat.position.set(0, 0.22, 0.04); gat.rotation.x = -0.4; ctrl.add(gat);
  // cabeça: base, placas laterais de inox, caixa da massa, válvula de enchimento
  const cab = new THREE.Group(); g.add(cab);
  const base = cil(0.034, 0.03, 0.06, M.inox); base.position.y = 1.24; cab.add(base);
  for (const s of [-1, 1]) {
    const sh = new THREE.Shape(); sh.moveTo(1.22, -0.03); sh.lineTo(1.462, -0.03); sh.quadraticCurveTo(1.482, -0.005, 1.47, 0.02); sh.lineTo(1.40, 0.075); sh.quadraticCurveTo(1.33, 0.1, 1.26, 0.075); sh.lineTo(1.22, 0.04); sh.lineTo(1.22, -0.03);
    const furo = new THREE.Path(); furo.absarc(1.315, 0.035, 0.022, 0, Math.PI * 2, true); sh.holes.push(furo);   // janela que deixa ver o rolo
    const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.004, bevelEnabled: false, curveSegments: 12 });
    // ExtrudeGeometry: shape no plano XY, extrusão em Z → shape.x vira y local, shape.y vira z local, extrusão vira x local
    geo.applyMatrix4(new THREE.Matrix4().makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0))); const pl = new THREE.Mesh(geo, M.inox);
    pl.position.x = s > 0 ? 0.031 : -0.035; cab.add(pl);
    const parafuso = cil(0.006, 0.006, 0.006, M.aco, 16); parafuso.rotation.z = Math.PI / 2; parafuso.position.set(s * 0.036, ROLO.y, ROLO.z); cab.add(parafuso);
    const p2 = parafuso.clone(); p2.position.set(s * 0.036, RODA.y, RODA.z); cab.add(p2);
  }
  const caixa = new THREE.Mesh(new THREE.BoxGeometry(0.058, 0.12, 0.045), M.aco); caixa.position.set(0, 1.33, -0.004); cab.add(caixa);
  const valv = cil(0.014, 0.014, 0.03, M.latao, 20); valv.rotation.x = Math.PI / 2; valv.position.set(0, 1.27, -0.035); cab.add(valv);
  // roda de tração (dentada) e roda vincadora
  const roda = new THREE.Group(); roda.position.set(0, RODA.y, RODA.z); cab.add(roda);
  const rc = cil(RODA.r, RODA.r, 0.054, M.aco, 40); rc.rotation.z = Math.PI / 2; roda.add(rc);
  for (let k = 0; k < 24; k++) { const d = new THREE.Mesh(new THREE.BoxGeometry(0.054, 0.004, 0.003), M.aco); const a = k / 24 * Math.PI * 2; d.position.set(0, Math.sin(a) * RODA.r, Math.cos(a) * RODA.r); d.rotation.x = -a; roda.add(d); }
  const vinc = new THREE.Group(); cab.add(vinc);
  const disco = cil(0.034, 0.034, 0.0025, M.inox, 48); disco.rotation.z = Math.PI / 2; vinc.add(disco);
  for (const s of [-1, 1]) { const braco = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.09, 0.008), M.inox); braco.position.set(s * 0.004, -0.045, 0); vinc.add(braco); }
  // eixo e rolo de fita (miolo de papelão)
  const rolo = new THREE.Group(); rolo.position.set(0, ROLO.y, ROLO.z); cab.add(rolo);
  const eixo = cil(0.008, 0.008, 0.08, M.aco, 16); eixo.rotation.z = Math.PI / 2; cab.add(eixo); eixo.position.copy(rolo.position);
  const fitaRolo = new THREE.Mesh(new THREE.CylinderGeometry(ROLO.r, ROLO.r, ROLO.w, 48, 1, true), new THREE.MeshStandardMaterial({ map: canvasTex(512, 64, (c, w, h) => { c.fillStyle = '#efe7d6'; c.fillRect(0, 0, w, h); for (let i = 0; i < 60; i++) { c.fillStyle = `rgba(110,90,60,${0.05 + 0.06 * Math.random()})`; c.fillRect(Math.random() * w, 0, 1, h); } }), roughness: 0.85 }));
  fitaRolo.rotation.z = Math.PI / 2; rolo.add(fitaRolo);
  const lado = new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#ece4d2'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(120,100,70,0.25)'; for (let r = 40; r < 128; r += 2.5) { c.beginPath(); c.arc(128, 128, r, 0, 7); c.stroke(); } c.fillStyle = '#9a7348'; c.beginPath(); c.arc(128, 128, 40, 0, 7); c.fill(); c.fillStyle = '#2a2622'; c.beginPath(); c.arc(128, 128, 26, 0, 7); c.fill(); }), roughness: 0.85 });
  for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.CircleGeometry(ROLO.r, 48), lado); f.rotation.y = s * Math.PI / 2; f.position.x = s * ROLO.w / 2; rolo.add(f); }
  // lâmina (bloco de corte) na ponta, entre a roda e a parede
  const lam = new THREE.Group(); lam.position.set(0, 1.462, -0.022); cab.add(lam);
  const bloco = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.01, 0.01), M.vermelho); lam.add(bloco);
  const fio = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.001, 0.016), new THREE.MeshStandardMaterial({ color: 0xf0f3f6, roughness: 0.15, metalness: 1 })); fio.position.set(0, 0.006, 0.006); lam.add(fio);
  // massa por dentro (raio X): coluna entre o pistão e a cabeça
  const dentro = new THREE.Group(); g.add(dentro); dentro.visible = false;
  const coluna = cil(0.0235, 0.0235, 1, M.massa, 32); coluna.geometry.translate(0, 0.5, 0); dentro.add(coluna);
  const pistao = cil(0.024, 0.024, 0.02, M.vermelho, 32); dentro.add(pistao);
  // pingo de massa que sai na ponta
  const pingo = new THREE.Mesh(new THREE.SphereGeometry(0.02, 20, 12), M.massa); pingo.scale.set(1.9, 0.5, 0.7); pingo.position.set(0, PONTA - 0.004, -0.018); cab.add(pingo); pingo.visible = false;
  const tira = criarTira(g);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const matsTubo = [tubo.material, manga.material];

  const B = {
    grupo: g, cab, roda, vinc, rolo, lam, tira, ctrl, pingo, dentro,
    /** desliza o tubo de controle: + empurra (avança fita), − puxa (corta) */
    controle(d) { ctrl.position.y = d; },
    /** rodas girando pela distância andada (m) */
    rolar(dist) { roda.rotation.x = -dist / RODA.r; rolo.rotation.x = -dist / ROLO.r; },
    /** roda vincadora: 0 recolhida, 1 para fora */
    vincadora(k) { vinc.position.set(0, RODA.y - 0.012 + 0.04 * k, -0.016 - 0.006 * k); vinc.visible = k > 0.01; },
    /** lâmina atravessando a fita: k 0 → 1 */
    cortar(k) { lam.position.x = -0.03 + 0.06 * k; },
    /** raio X: tubo transparente, massa e pistão por dentro (nível 0 vazio … 1 cheio) */
    raioX(on, nivel = 0) {
      dentro.visible = on;
      for (const m of matsTubo) { m.transparent = on; m.opacity = on ? 0.22 : 1; m.depthWrite = !on; m.needsUpdate = true; }
      const yTopo = 1.22, yP = yTopo - (yTopo - 0.12) * nivel; pistao.position.y = yP - 0.01; coluna.position.y = yP; coluna.scale.y = Math.max(0.001, yTopo - yP);
    },
    /** caminho da fita (local): do rolo até a ponta, curvando sobre a roda; `alem` = pedaço de fita para fora da ponta (no ar) */
    caminhoFita(alem = 0) {
      const pts = [], r = ROLO.r;
      for (const a of [0.5, 0.95, 1.4]) pts.push(V(0, ROLO.y + Math.sin(a + 1.1) * r * 0.2 + 0.02 + (a - 0.5) * 0.01, ROLO.z + Math.cos(a) * r * 0.5 - 0.02));
      for (let k = 0; k <= 6; k++) { const a = (k / 6) * Math.PI / 2; pts.push(V(0, RODA.y + Math.sin(a) * (RODA.r + 0.002), RODA.z + Math.cos(a) * (RODA.r + 0.002))); }
      if (alem > 0) pts.push(V(0, PONTA + 0.002, -alem));
      return pts;
    },
  };
  B.vincadora(0); B.cortar(0);
  return B;
}

/** coloca a bazuca com a ponta da roda em `contato` (mundo), eixo `dir` (do cabo para a ponta) e `lado` (eixo x local, na parede) */
export function posarBazuca(B, contato, dir, lado = V(1, 0, 0)) {
  const Y = dir.clone().normalize(), X = lado.clone().addScaledVector(Y, -lado.dot(Y)).normalize(), Z = X.clone().cross(Y).normalize();
  B.grupo.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
  B.grupo.position.copy(contato).addScaledVector(Y, -PONTA);
  B.grupo.updateMatrixWorld(true);
}
/** direção do eixo para a ponta numa parede de normal `n` com a ponta na altura `h`: mãos ficam entre ~1,0 e 1,3 m */
export function eixoParaAltura(h, n = V(0, 0, 1), sobe = V(0, 1, 0)) {
  const s = Math.max(-0.55, Math.min(0.93, (h - 1.12) / 1.3)), c = Math.sqrt(1 - s * s);
  return sobe.clone().multiplyScalar(s).addScaledVector(n, -c).normalize();
}
