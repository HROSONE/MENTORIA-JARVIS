// Peças do Short "A chave quebrou dentro" (todas procedurais, medidas reais; 1 unidade = 1 m, `mm()` para milímetros).
// fechadura com cilindro de pinos (corte em raio X), chave que quebra em duas, bucha que derrete e endurece, maçarico com chama,
// pinça, caixa de buchas e mão de luva com dedos articulados.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex } from '../../core/motor.js';
import { clamp, lerp, mulberry32 } from '../../core/util.js';

export const mm = x => x / 1000;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------------------------------------ materiais
export const MAT = {};
function materiais() {
  if (MAT.cromo) return;
  MAT.cromo = new THREE.MeshStandardMaterial({ color: 0xd8dde2, metalness: 1, roughness: 0.16 });
  MAT.cromoEsc = new THREE.MeshStandardMaterial({ color: 0xa9b0b8, metalness: 1, roughness: 0.3 });
  MAT.latao = new THREE.MeshStandardMaterial({ color: 0xe0b35a, metalness: 1, roughness: 0.28 });
  MAT.lataoQuebra = new THREE.MeshStandardMaterial({ color: 0xc89a48, metalness: 1, roughness: 0.62 });
  MAT.aco = new THREE.MeshStandardMaterial({ color: 0xc4c9cf, metalness: 1, roughness: 0.25 });
  MAT.mola = new THREE.MeshStandardMaterial({ color: 0x9aa3ad, metalness: 1, roughness: 0.35 });
  MAT.buraco = new THREE.MeshBasicMaterial({ color: 0x07080a });
  MAT.luva = new THREE.MeshPhysicalMaterial({ color: 0x1b1f2a, roughness: 0.42, metalness: 0, clearcoat: 0.6, clearcoatRoughness: 0.35, sheen: 0.3, sheenColor: new THREE.Color(0x5a6a8a) });
  MAT.manga = new THREE.MeshStandardMaterial({ color: 0x23344f, roughness: 0.95 });
  MAT.punho = new THREE.MeshStandardMaterial({ color: 0x182437, roughness: 0.9 });
  MAT.plastBucha = new THREE.MeshPhysicalMaterial({ color: 0xf0b000, roughness: 0.45, clearcoat: 0.3, sheen: 0.2, transmission: 0, emissive: 0xff5a00, emissiveIntensity: 0 });
  MAT.pretoFosco = new THREE.MeshStandardMaterial({ color: 0x151618, roughness: 0.55 });
  // raio X: carcaça e miolo de vidro azulado com contorno branco
  MAT.vidro = new THREE.MeshStandardMaterial({ color: 0xbfe2ff, transparent: true, opacity: 0.16, roughness: 0.2, metalness: 0, depthWrite: false, side: THREE.DoubleSide });
  MAT.vidroMiolo = new THREE.MeshStandardMaterial({ color: 0xffe2a8, transparent: true, opacity: 0.14, roughness: 0.2, metalness: 0, depthWrite: false, side: THREE.DoubleSide });
  MAT.contorno = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85 });
}

// ------------------------------------------------------------------------------------------------ a chave (perfil real de chave yale)
// X = profundidade a partir do ombro (0) até a ponta (30 mm); Y = altura no miolo (o centro do miolo é 0; o rasgo vai de -4,2 a 4,2)
export const PINOS = [5, 9, 13, 17, 21];                          // profundidade de cada pino (mm)
export const CORTES = [1.8, 0.4, 2.6, 1.0, 2.1];                   // altura do topo da chave em cada pino (mm)
export const LINHA_CORTE = 6.5;                                     // raio do miolo = linha de corte
export const QUEBRA = 1.2;                                          // onde a lâmina quebra (mm atrás do ombro)
export function topoChave(X) {
  if (X < 0 || X > 30) return -99;
  let t = 3.6;
  PINOS.forEach((p, i) => { t = Math.min(t, CORTES[i] + Math.max(0, Math.abs(X - p) - 0.35) * 1.1); });
  return Math.min(t, 3.6 - Math.max(0, X - 23) * 0.7);
}
const baseChave = X => (X < 27 ? -4 : lerp(-4, -2.8, (X - 27) / 3));
function formaLamina(a, b, irregA = false, irregB = false, sem = 1) {
  // contorno da lâmina entre as profundidades a..b (mm); bordas de quebra serrilhadas
  const r = mulberry32(sem), pts = [];
  const N = Math.max(4, Math.round((b - a) / 0.25));
  for (let i = 0; i <= N; i++) { const X = a + (b - a) * i / N; pts.push([X, topoChave(X)]); }       // topo, de a até b
  if (irregB) for (let k = 1; k < 7; k++) { const y = lerp(topoChave(b), baseChave(b), k / 7); pts.push([b + (r() - 0.5) * 0.5, y]); }
  for (let i = N; i >= 0; i--) { const X = a + (b - a) * i / N; pts.push([X, baseChave(X)]); }      // base, de b até a
  if (irregA) for (let k = 1; k < 7; k++) { const y = lerp(baseChave(a), topoChave(a), k / 7); pts.push([a + (r() - 0.5) * 0.5, y]); }
  const s = new THREE.Shape(); pts.forEach(([x, y], i) => (i ? s.lineTo(mm(x), mm(y)) : s.moveTo(mm(x), mm(y))));
  return s;
}
function extrudeLateral(shape, esp) {
  // forma no plano (X profundidade, Y altura) → lâmina com espessura em x, entrando em -z
  const g = new THREE.ExtrudeGeometry(shape, { depth: mm(esp), bevelEnabled: true, bevelThickness: mm(0.15), bevelSize: mm(0.12), bevelSegments: 1, curveSegments: 8 });
  g.translate(0, 0, -mm(esp) / 2); g.rotateY(Math.PI / 2);        // (X, Y, Z) → (Z, Y, -X): profundidade vira -z
  return g;
}
export function criarChave() {
  materiais();
  const grupo = new THREE.Group(); grupo.name = 'chave';
  // pedaço que fica preso (QUEBRA..30) e a cabeça (cabeça + pescoço + 0..QUEBRA)
  const toco = new THREE.Mesh(extrudeLateral(formaLamina(QUEBRA, 30, true, false, 3), 2.0), MAT.latao.clone()); toco.material.envMapIntensity = 0.45;   // dentro do buraco: menos reflexo
  const cabeca = new THREE.Group(); cabeca.name = 'cabeca';
  const lam0 = new THREE.Mesh(extrudeLateral(formaLamina(0, QUEBRA, false, true, 3), 2.0), MAT.latao);
  // pescoço e cabeça (do lado de fora, z > 0)
  const s = new THREE.Shape();                                       // pescoço (com ressalto do ombro)
  s.moveTo(mm(0.5), mm(-4.6)); s.lineTo(mm(-7), mm(-4.6)); s.lineTo(mm(-7), mm(4.8)); s.lineTo(mm(0.5), mm(4.8)); s.lineTo(mm(0.5), mm(4.1)); s.lineTo(mm(0), mm(4.1)); s.lineTo(mm(0), mm(-4.6));
  const sc = new THREE.Shape(); sc.absarc(mm(-17), 0, mm(12.5), 0, Math.PI * 2, false);   // cabeça redonda com furo
  const furo = new THREE.Path(); furo.absarc(mm(-24.5), 0, mm(2.6), 0, Math.PI * 2, true); sc.holes.push(furo);
  const ext = sh => { const gg = new THREE.ExtrudeGeometry(sh, { depth: mm(2.4), bevelEnabled: true, bevelThickness: mm(0.35), bevelSize: mm(0.35), bevelSegments: 2, curveSegments: 48 }); gg.translate(0, 0, -mm(2.4) / 2); gg.rotateY(Math.PI / 2); return gg; };
  const gCab = ext(sc); cabeca.add(new THREE.Mesh(ext(s), MAT.latao));
  const cab = new THREE.Mesh(gCab, MAT.latao);
  cabeca.add(lam0, cab);
  // a marca gravada nos dois lados da cabeça (texto sempre de frente para quem olha aquele lado)
  const tex = canvasTex(512, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = 'rgba(70,40,8,0.85)'; g.font = '900 120px Inter, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('HRYZ', w / 2, h / 2); });
  for (const lado of [1, -1]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(mm(15), mm(7.5)), new THREE.MeshStandardMaterial({ map: tex, transparent: true, metalness: 0.6, roughness: 0.5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
    p.rotation.y = lado * Math.PI / 2; p.position.set(lado * mm(1.56), 0, mm(13.2)); cabeca.add(p);
  }
  grupo.add(toco, cabeca);
  return { grupo, toco, cabeca };
}

// ------------------------------------------------------------------------------------------------ fechadura: espelho, maçaneta, cilindro (raio X)
export function criarFechadura() {
  materiais();
  const g = new THREE.Group(); g.name = 'fechadura';             // origem = centro da face do miolo; +z = para fora da porta
  const externo = new THREE.Group(), raioX = new THREE.Group(); g.add(externo, raioX);
  // espelho comprido com a maçaneta em cima
  const esp = new THREE.Mesh(new RoundedBoxGeometry(mm(52), mm(240), mm(6), 4, mm(3)), MAT.cromoEsc); esp.position.set(0, mm(78), -mm(9)); externo.add(esp);
  const rosa = new THREE.Mesh(new THREE.CylinderGeometry(mm(14.5), mm(16), mm(6), 64, 1, true), MAT.cromo); rosa.rotation.x = Math.PI / 2; rosa.position.z = -mm(3.2); externo.add(rosa);
  const tampaRosa = new THREE.Mesh(new THREE.RingGeometry(mm(6.5), mm(14.5), 64), MAT.cromo); tampaRosa.position.z = -mm(0.2); externo.add(tampaRosa);   // aro com furo (não tapa o rasgo)
  // face do miolo (latão) com o rasgo da chave vazado
  const face = new THREE.Shape(); face.absarc(0, 0, mm(6.4), 0, Math.PI * 2, false);
  const rasgo = new THREE.Path(); rasgo.moveTo(-mm(1.2), -mm(4.3)); rasgo.lineTo(mm(1.2), -mm(4.3)); rasgo.lineTo(mm(1.2), mm(1.5)); rasgo.lineTo(mm(0.6), mm(2.2)); rasgo.lineTo(mm(0.6), mm(4.3)); rasgo.lineTo(-mm(0.9), mm(4.3)); rasgo.lineTo(-mm(0.9), mm(0.4)); rasgo.lineTo(-mm(1.2), mm(0)); rasgo.lineTo(-mm(1.2), -mm(4.3));
  face.holes.push(rasgo);
  const gFace = new THREE.ExtrudeGeometry(face, { depth: mm(1.2), bevelEnabled: true, bevelThickness: mm(0.2), bevelSize: mm(0.2), bevelSegments: 2, curveSegments: 48 }); gFace.translate(0, 0, -mm(1.2));
  const miolo = new THREE.Mesh(gFace, MAT.latao); externo.add(miolo);
  const anel = new THREE.Mesh(new THREE.TorusGeometry(mm(6.9), mm(0.5), 12, 64), MAT.cromoEsc); externo.add(anel);
  const tunel = new THREE.Mesh(new THREE.BoxGeometry(mm(2.6), mm(8.8), mm(4.4)), new THREE.MeshBasicMaterial({ color: 0x07080a, side: THREE.BackSide })); tunel.position.z = -mm(3.3); externo.add(tunel);   // túnel escuro (oco: o pedaço de chave aparece dentro)
  // maçaneta de alavanca
  const roseta = new THREE.Mesh(new THREE.CylinderGeometry(mm(20), mm(22), mm(9), 64), MAT.cromo); roseta.rotation.x = Math.PI / 2; roseta.position.set(0, mm(150), -mm(1.5)); externo.add(roseta);
  const pesc = new THREE.Mesh(new THREE.CylinderGeometry(mm(8), mm(9), mm(40), 32), MAT.cromo); pesc.rotation.x = Math.PI / 2; pesc.position.set(0, mm(150), mm(20)); externo.add(pesc);
  const alav = new THREE.Mesh(new RoundedBoxGeometry(mm(125), mm(17), mm(13), 4, mm(6)), MAT.cromo); alav.position.set(-mm(58), mm(150), mm(40)); externo.add(alav);
  // marca gravada no espelho, embaixo do cilindro
  const tex = canvasTex(1024, 256, (c, w, h) => { c.clearRect(0, 0, w, h); c.fillStyle = 'rgba(40,48,60,0.9)'; c.font = '800 118px Inter, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ ANIMATION', w / 2, h / 2); });
  const marca = new THREE.Mesh(new THREE.PlaneGeometry(mm(44), mm(11)), new THREE.MeshStandardMaterial({ map: tex, transparent: true, metalness: 0.5, roughness: 0.5, depthWrite: false }));
  marca.position.set(0, -mm(28), -mm(5.9)); externo.add(marca);

  // ---- raio X: carcaça (cilindro + torre dos pinos) e miolo, de vidro com contorno
  const contorno = (geo, mat) => { const m = new THREE.Mesh(geo, mat); const l = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 25), MAT.contorno); m.add(l); return m; };
  const L = mm(32);
  const carc = contorno(new THREE.CylinderGeometry(mm(10), mm(10), L, 48, 1, true), MAT.vidro); carc.rotation.x = Math.PI / 2; carc.position.z = -L / 2; raioX.add(carc);
  const torre = contorno(new THREE.BoxGeometry(mm(7.5), mm(13), L), MAT.vidro); torre.position.set(0, mm(13), -L / 2); raioX.add(torre);
  const mioloX = contorno(new THREE.CylinderGeometry(mm(6.5), mm(6.5), L, 48), MAT.vidroMiolo); mioloX.rotation.x = Math.PI / 2; mioloX.position.z = -L / 2; raioX.add(mioloX);
  // linha de corte (onde o miolo encontra a carcaça), tracejada em vermelho
  const pc = []; for (let z = 0; z > -32; z -= 1.6) pc.push(V(mm(0), mm(LINHA_CORTE), mm(z)), V(0, mm(LINHA_CORTE), mm(z - 0.9)));
  const linhaCorte = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pc), new THREE.LineBasicMaterial({ color: 0xff3a2a, transparent: true, opacity: 0.9 }));
  linhaCorte.position.x = mm(3.8); raioX.add(linhaCorte);
  // pinos: inferior (latão, ponta cônica), superior (aço) e mola
  const pinos = PINOS.map((p, i) => {
    const comp = LINHA_CORTE - CORTES[i];
    const gi = new THREE.CylinderGeometry(mm(1.45), mm(1.45), mm(comp - 0.6), 24); gi.translate(0, mm(0.6 + (comp - 0.6) / 2), 0);
    const ponta = new THREE.ConeGeometry(mm(1.45), mm(0.6), 24); ponta.rotateX(Math.PI); ponta.translate(0, mm(0.3), 0);
    const inf = new THREE.Group(); inf.add(new THREE.Mesh(gi, MAT.latao), new THREE.Mesh(ponta, MAT.latao));
    const sup = new THREE.Mesh(new THREE.CylinderGeometry(mm(1.45), mm(1.45), mm(5.2), 24), MAT.aco);
    const pts = []; for (let k = 0; k <= 160; k++) { const a = k / 160 * Math.PI * 2 * 7; pts.push(V(Math.cos(a) * mm(1.2), k / 160, Math.sin(a) * mm(1.2))); }
    const molaG = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 320, mm(0.22), 6, false);
    const mola = new THREE.Mesh(molaG, MAT.mola);
    const gr = new THREE.Group(); gr.position.z = -mm(p); gr.add(inf, sup, mola); raioX.add(gr);
    return { inf, sup, mola, comp, p };
  });
  const TOPO_TORRE = 19.3;
  /** pinos apoiados no que estiver no rasgo: topo(X) = altura do topo da chave na profundidade X (mm), ou null sem nada */
  function posicionarPinos(topoEm) {
    pinos.forEach((pi, i) => {
      const repouso = CORTES[i] - 2.6;                                // sem chave, a mola empurra os pinos para baixo
      const t = topoEm(pi.p); const base = Math.max(repouso, t ?? -99);
      pi.inf.position.y = mm(base);
      const ySup = base + pi.comp; pi.sup.position.y = mm(ySup + 2.6);
      const y0 = ySup + 5.2; pi.mola.position.y = mm(y0); pi.mola.scale.y = mm(TOPO_TORRE - y0);
    });
  }
  posicionarPinos(() => null);
  // borda do rasgo no raio X
  const rasgoX = contorno(new THREE.BoxGeometry(mm(2.4), mm(8.6), L), new THREE.MeshBasicMaterial({ color: 0x2b4a6e, transparent: true, opacity: 0.12, depthWrite: false })); rasgoX.position.z = -L / 2; raioX.add(rasgoX);
  raioX.visible = false;
  return { grupo: g, externo, raioX, posicionarPinos, linhaCorte };
}

// ------------------------------------------------------------------------------------------------ bucha (a pecinha de encaixar parafuso), que derrete
// origem na ponta; o corpo vai para +z (para o lado da mão). derreter(k): 0 = nova, 1 = ponta mole e bojuda; quente(k): brilho; apertar(k): esmaga na face
export function criarBucha() {
  materiais();
  const g = new THREE.Group(); g.name = 'bucha';
  const mat = MAT.plastBucha.clone();
  const perfil = []; const C = 32;
  perfil.push(new THREE.Vector2(0.0001, 0));
  for (let i = 0; i <= 120; i++) {
    const z = i / 120 * 28; let r = 3.0;
    if (z < 1.2) r = lerp(2.2, 3.0, z / 1.2);
    else if (z < 24) r = 3.0 + 0.45 * Math.max(0, Math.sin((z - 1.2) / 2.4 * Math.PI * 2));      // anéis
    else r = 3.1;
    perfil.push(new THREE.Vector2(mm(r), mm(z)));
  }
  perfil.push(new THREE.Vector2(mm(5.2), mm(28)), new THREE.Vector2(mm(5.2), mm(30)), new THREE.Vector2(mm(2.2), mm(30)), new THREE.Vector2(mm(2.2), mm(29)));
  const geo = new THREE.LatheGeometry(perfil, C); geo.rotateX(Math.PI / 2);        // eixo do torno (y) → z
  const pos = geo.attributes.position, orig = pos.array.slice();
  const corpo = new THREE.Mesh(geo, mat); g.add(corpo);
  // aletas anti-giro
  for (const s of [1, -1]) { const a = new THREE.Mesh(new THREE.BoxGeometry(mm(1), mm(1.6), mm(10)), mat); a.position.set(s * mm(3.4), 0, mm(18)); g.add(a); }
  // gota de plástico mole na ponta
  const matQ = mat.clone();                                        // a parte mole brilha mais que o corpo
  const gota = new THREE.Mesh(new THREE.SphereGeometry(mm(3.4), 32, 20), matQ); gota.scale.setScalar(0.001); g.add(gota);
  const est = { derreter: 0, apertar: 0 };
  function aplicar() {
    const k = est.derreter, ap = est.apertar;
    for (let i = 0; i < pos.count; i++) {
      const x = orig[i * 3], y = orig[i * 3 + 1], z = orig[i * 3 + 2];
      const zm = z * 1000; const w = clamp(1 - zm / 9) * k;                   // quanto este ponto amoleceu (só os primeiros 9 mm)
      const inch = 1 + 0.55 * w * (1 + ap * 0.6);
      const nz = zm * (1 - 0.35 * w) + (1 - clamp(zm / 9)) * 9 * 0.35 * k;     // encolhe para trás
      pos.setXYZ(i, x * inch, y * inch - mm(2.2) * w * w * (1 - ap), mm(nz) * (1 - ap * 0.5 * (1 - clamp(zm / 9))));
    }
    pos.needsUpdate = true; geo.computeVertexNormals();
    const r = 4.3 * k * (1 + 0.45 * ap);
    gota.scale.set(Math.max(0.001, r / 3.4 * 1.05), Math.max(0.001, r / 3.4 * (1 - 0.15 * (1 - ap))), Math.max(0.001, (r / 3.4) * (0.9 - 0.65 * ap)));
    gota.position.set(0, -mm(2.2) * k * (1 - ap), mm(3.2) * k - mm(1.2) * ap);
  }
  /** temp 0..1: 1 = mole e brilhando (laranja), 0 = frio (amarelo opaco) */
  function quente(temp) {
    mat.color.setHex(0xf0b000).lerp(new THREE.Color(0xffa020), temp * 0.6);
    mat.emissiveIntensity = temp * 0.18; mat.roughness = lerp(0.5, 0.2, temp);
    matQ.color.setHex(0xf0b000).lerp(new THREE.Color(0xff7a00), temp);
    matQ.emissiveIntensity = temp * 0.6; matQ.roughness = lerp(0.5, 0.08, temp); matQ.clearcoat = lerp(0.2, 1, temp);
  }
  return { grupo: g, est, aplicar, quente, mat, matQ };
}

// ------------------------------------------------------------------------------------------------ plástico dentro do rasgo (raio X)
export function criarMassa(mat) {
  const g = new THREE.Group(); g.name = 'massa';
  const tampao = new THREE.Mesh(new THREE.BoxGeometry(mm(2.4), mm(8.4), mm(QUEBRA)), mat); tampao.position.z = -mm(QUEBRA / 2);
  const lingua = new THREE.Mesh(new THREE.BoxGeometry(mm(2.3), mm(0.7), mm(4.2)), mat); lingua.position.set(0, mm(3.95), -mm(QUEBRA + 2.1));
  const filmes = [1, -1].map(s => { const f = new THREE.Mesh(new THREE.BoxGeometry(mm(0.25), mm(7.4), mm(3.4)), mat); f.position.set(s * mm(1.12), -mm(0.4), -mm(QUEBRA + 1.6)); return f; });
  g.add(tampao, lingua, ...filmes);
  /** k 0..1 = quanto o plástico já entrou */
  function encher(k) {
    tampao.scale.set(1, clamp(k * 3), 1);
    const k2 = clamp((k - 0.3) / 0.7);
    lingua.scale.set(1, 1, Math.max(0.001, k2)); lingua.position.z = -mm(QUEBRA) - mm(4.2) * k2 / 2;
    filmes.forEach(f => { f.scale.set(1, clamp(k2 * 1.3), Math.max(0.001, k2)); f.position.z = -mm(QUEBRA) - mm(3.4) * k2 / 2; });
    g.visible = k > 0.001;
  }
  encher(0);
  return { grupo: g, encher };
}

// ------------------------------------------------------------------------------------------------ maçarico de cartucho, com adesivo
export function criarMacarico() {
  materiais();
  const g = new THREE.Group(); g.name = 'macarico';                 // base no chão (y = 0), bico apontando para +x
  const tinta = new THREE.MeshPhysicalMaterial({ color: 0xd8311f, roughness: 0.32, metalness: 0.3, clearcoat: 0.8 });
  const lata = new THREE.Mesh(new THREE.CylinderGeometry(mm(33), mm(33), mm(180), 64), tinta); lata.position.y = mm(90); g.add(lata);
  const ombro = new THREE.Mesh(new THREE.SphereGeometry(mm(33), 48, 16, 0, Math.PI * 2, 0, Math.PI / 2), tinta); ombro.scale.y = 0.35; ombro.position.y = mm(180); g.add(ombro);
  const aro = new THREE.Mesh(new THREE.CylinderGeometry(mm(33.5), mm(33.5), mm(4), 64), MAT.cromo); aro.position.y = mm(2); g.add(aro);
  // rótulo e adesivo (texto no lado +z, que é o lado filmado)
  // a faixa cobre 2,2 rad da lata (73 mm de largura x 140 mm de altura): a tela tem a mesma proporção para o texto não esticar
  const tex = canvasTex(534, 1024, (c, w, h) => {
    c.fillStyle = '#d8311f'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#ffffff'; c.font = '900 150px Inter, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ', w / 2, 170);
    c.font = '800 56px Inter, Arial'; c.fillText('ANIMATION', w / 2, 280);
    // adesivo amarelo de aviso
    c.save(); c.translate(w / 2, 640); c.rotate(-0.05);
    c.fillStyle = '#ffd21a'; c.strokeStyle = '#111'; c.lineWidth = 12; const rw = 470, rh = 330; c.beginPath(); c.roundRect(-rw / 2, -rh / 2, rw, rh, 28); c.fill(); c.stroke();
    c.fillStyle = '#111'; c.font = '900 84px Inter, Arial'; c.fillText('NÃO', 0, -95); c.fillText('TENTE', 0, 0); c.fillText('EM CASA', 0, 95); c.restore();
  });
  const rot = new THREE.Mesh(new THREE.CylinderGeometry(mm(33.3), mm(33.3), mm(140), 64, 1, true, -1.1, 2.2),
    new THREE.MeshPhysicalMaterial({ map: tex, roughness: 0.35, clearcoat: 0.6 }));
  rot.position.y = mm(95); g.add(rot);
  // cabeça do maçarico: corpo preto, gatilho, regulador e bico de latão horizontal
  const cab = new THREE.Mesh(new RoundedBoxGeometry(mm(62), mm(46), mm(34), 4, mm(8)), MAT.pretoFosco); cab.position.set(mm(6), mm(212), 0); g.add(cab);
  const gat = new THREE.Mesh(new RoundedBoxGeometry(mm(14), mm(22), mm(16), 3, mm(4)), new THREE.MeshStandardMaterial({ color: 0xff8a00, roughness: 0.5 })); gat.position.set(-mm(30), mm(206), 0); g.add(gat);
  const reg = new THREE.Mesh(new THREE.CylinderGeometry(mm(9), mm(9), mm(10), 24), MAT.pretoFosco); reg.rotation.x = Math.PI / 2; reg.position.set(mm(14), mm(222), mm(20)); g.add(reg);
  const tubo = new THREE.Mesh(new THREE.CylinderGeometry(mm(7.5), mm(8.5), mm(70), 32), MAT.latao); tubo.rotation.z = -Math.PI / 2; tubo.position.set(mm(72), mm(214), 0); g.add(tubo);
  const boca = new THREE.Mesh(new THREE.CylinderGeometry(mm(8.6), mm(8.6), mm(4), 32, 1, true), MAT.cromoEsc); boca.rotation.z = -Math.PI / 2; boca.position.set(mm(108), mm(214), 0); g.add(boca);
  const BICO = V(mm(110), mm(214), 0);
  // chama (cone interno brilhante + cone externo azul), aditiva
  const shader = (cor, cor2, alfa) => new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { t: { value: 0 }, k: { value: 0 }, cor: { value: new THREE.Color(cor) }, cor2: { value: new THREE.Color(cor2) }, alfa: { value: alfa } },
    vertexShader: 'varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv = uv; vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position,1.0); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
    fragmentShader: `uniform float t; uniform float k; uniform vec3 cor; uniform vec3 cor2; uniform float alfa; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ float borda = pow(abs(dot(vN, vV)), 1.4); float ao = vUv.y; float tremula = 0.85 + 0.15 * sin(t * 61.0 + vUv.y * 20.0) * sin(t * 37.0 + vUv.x * 30.0);
        vec3 c = mix(cor2, cor, ao); gl_FragColor = vec4(c * borda * tremula * alfa * k * smoothstep(0.0, 0.25, ao), 1.0); }`,
  });
  const chama = new THREE.Group(); chama.position.copy(BICO); g.add(chama);
  const interno = new THREE.Mesh(new THREE.ConeGeometry(mm(4.2), mm(26), 32, 1, true), shader(0xd8f4ff, 0x3a8cff, 1.6)); interno.rotation.z = -Math.PI / 2; interno.position.x = mm(13); chama.add(interno);
  const externo = new THREE.Mesh(new THREE.ConeGeometry(mm(8.5), mm(68), 32, 1, true), shader(0x9fc8ff, 0x2a50ff, 0.7)); externo.rotation.z = -Math.PI / 2; externo.position.x = mm(34); chama.add(externo);
  const luz = new THREE.PointLight(0x7ab0ff, 0, 0.6, 2); luz.position.x = mm(30); chama.add(luz);
  const luzQ = new THREE.PointLight(0xff8a30, 0, 0.3, 2); luzQ.position.x = mm(50); chama.add(luzQ);
  function acender(k, t, laranja = 0) {
    chama.visible = k > 0.001;
    for (const m of [interno, externo]) { m.material.uniforms.k.value = k; m.material.uniforms.t.value = t; }
    externo.scale.set(1, lerp(0.4, 1, k), 1); interno.scale.set(1, lerp(0.5, 1, k), 1);
    luz.intensity = k * 0.35; luzQ.intensity = laranja * 0.25;
  }
  acender(0, 0);
  return { grupo: g, acender, BICO, gatilho: gat };
}

// ------------------------------------------------------------------------------------------------ pinça
export function criarPinca() {
  materiais();
  const g = new THREE.Group(); g.name = 'pinca';                    // ponta na origem, cabo para +z
  const hastes = [1, -1].map(s => {
    const h = new THREE.Group();
    const b = new THREE.Mesh(new THREE.BoxGeometry(mm(0.9), mm(3.2), mm(96)), MAT.aco); b.position.z = mm(62); h.add(b);
    const pg = new THREE.CylinderGeometry(mm(0.5), mm(0.12), mm(14), 4); pg.rotateX(-Math.PI / 2); pg.scale(1, 2.6, 1);   // ponta afinando
    const p = new THREE.Mesh(pg, MAT.aco); p.position.z = mm(7); h.add(p);
    h.position.x = s * mm(1); g.add(h); return h;
  });
  function abrir(k) { hastes.forEach((h, i) => { const s = i ? -1 : 1; h.rotation.y = s * k * 0.06; h.position.x = s * mm(0.5 + 2.5 * k); }); }
  abrir(0.3);
  return { grupo: g, abrir };
}

// ------------------------------------------------------------------------------------------------ caixinha de buchas
export function criarCaixa() {
  materiais();
  const g = new THREE.Group(); g.name = 'caixa';
  const W = mm(120), D = mm(80), H = mm(34);
  const plast = new THREE.MeshPhysicalMaterial({ color: 0xe9f4ff, transparent: true, opacity: 0.35, roughness: 0.08, depthWrite: false, side: THREE.DoubleSide });
  const fundo = new THREE.Mesh(new THREE.BoxGeometry(W, mm(2), D), plast); fundo.position.y = mm(1); g.add(fundo);
  for (const [x, z, w, d] of [[0, D / 2, W, mm(2)], [0, -D / 2, W, mm(2)], [W / 2, 0, mm(2), D], [-W / 2, 0, mm(2), D]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(w, H, d), plast); p.position.set(x, H / 2, z); g.add(p); }
  const tampa = new THREE.Mesh(new THREE.BoxGeometry(W, mm(2), D), plast); tampa.position.set(0, H + D / 2 * 0.98, -D / 2 - mm(2)); tampa.rotation.x = -Math.PI / 2 * 0.98; g.add(tampa);
  const rot = canvasTex(512, 128, (c, w, h) => { c.fillStyle = '#1d4f91'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = '900 64px Inter, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ  Nº 6', w / 2, h / 2); });
  const et = new THREE.Mesh(new THREE.PlaneGeometry(mm(70), mm(17)), new THREE.MeshStandardMaterial({ map: rot, roughness: 0.6 })); et.position.set(0, H / 2, D / 2 + mm(1.2)); g.add(et);
  // buchas espalhadas dentro (cópias simples)
  const r = mulberry32(11), geo = new THREE.CylinderGeometry(mm(3.2), mm(3.2), mm(30), 12); geo.rotateX(Math.PI / 2);
  const inst = new THREE.InstancedMesh(geo, MAT.plastBucha, 34), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < 34; i++) {
    const camada = Math.floor(i / 14);
    e.set(0, r() * Math.PI, (r() - 0.5) * 0.3); q.setFromEuler(e);
    m.compose(V((r() - 0.5) * (W - mm(30)), mm(5 + camada * 6.5), (r() - 0.5) * (D - mm(25))), q, V(1, 1, 1)); inst.setMatrixAt(i, m);
  }
  g.add(inst);
  return { grupo: g, TOPO: H };
}

// ------------------------------------------------------------------------------------------------ mão de luva (direita ou esquerda) com dedos articulados
// local: pulso na origem, dedos para +y, palma virada para +z; polegar em +x na mão direita (−x na esquerda).
export function criarMao(lado = 'D') {
  materiais();
  const s = lado === 'D' ? 1 : -1;
  const g = new THREE.Group(); g.name = 'mao' + lado;
  const palma = new THREE.Mesh(new RoundedBoxGeometry(0.082, 0.09, 0.03, 4, 0.012), MAT.luva); palma.position.set(0, 0.047, 0); g.add(palma);
  const dorso = new THREE.Mesh(new THREE.SphereGeometry(0.043, 24, 16), MAT.luva); dorso.scale.set(0.95, 1.05, 0.42); dorso.position.set(0, 0.045, -0.002); g.add(dorso);
  const punho = new THREE.Mesh(new THREE.CylinderGeometry(0.033, 0.03, 0.07, 32), MAT.luva); punho.position.set(0, -0.025, 0); punho.scale.z = 0.72; g.add(punho);
  const manga = new THREE.Mesh(new THREE.CylinderGeometry(0.047, 0.05, 0.36, 32), MAT.manga); manga.position.set(0, -0.25, 0); manga.scale.z = 0.85; g.add(manga);
  const barra = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.008, 12, 32), MAT.punho); barra.rotation.x = Math.PI / 2; barra.scale.y = 0.85; barra.position.y = -0.072; g.add(barra);
  const dedos = [];
  const DED = [ // x da base, comprimentos das 3 falanges, raio
    [0.028, [0.042, 0.026, 0.021], 0.0092], [0.009, [0.047, 0.029, 0.022], 0.0095], [-0.01, [0.044, 0.027, 0.021], 0.0091], [-0.028, [0.035, 0.021, 0.018], 0.0083]];
  const falange = (len, r) => { const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 14), MAT.luva); m.position.y = len / 2; return m; };
  DED.forEach(([x, ls, r], i) => {
    let pai = g; const juntas = [];
    ls.forEach((len, k) => {
      const j = new THREE.Group(); j.position.set(k ? 0 : s * x, k ? ls[k - 1] : 0.09, 0); pai.add(j); j.add(falange(len, r * (1 - k * 0.07))); juntas.push(j); pai = j;
    });
    const ponta = new THREE.Object3D(); ponta.position.y = ls[2] + r * 0.6; pai.add(ponta);
    dedos.push({ juntas, ponta, abre: (i - 1.5) * 0.06 * s });
  });
  // polegar: base na lateral da palma, aponta para fora e para cima
  const pol = new THREE.Group(); pol.position.set(s * 0.036, 0.018, 0.008); g.add(pol);
  const pj = []; let pp = pol; const PL = [0.036, 0.03, 0.025];
  PL.forEach((len, k) => { const j = new THREE.Group(); j.position.y = k ? PL[k - 1] : 0; pp.add(j); j.add(falange(len, 0.0112 - k * 0.0008)); pj.push(j); pp = j; });
  const pPonta = new THREE.Object3D(); pPonta.position.y = PL[2] + 0.007; pp.add(pPonta);
  /** pose: d = curvatura 0..1 de cada dedo [indicador, médio, anelar, mínimo]; p = { abre, gira, dobra } do polegar */
  function pose({ d = [0.1, 0.1, 0.1, 0.1], p = { abre: 0.3, gira: 0.2, dobra: 0.1 }, d2 = null } = {}) {
    dedos.forEach((dd, i) => {
      const c = d[i]; const [a, b, cc] = d2 && d2[i] ? d2[i] : [c * 1.45, c * 1.7, c * 1.25];
      dd.juntas[0].rotation.set(a, 0, dd.abre * (1 - c)); dd.juntas[1].rotation.x = b; dd.juntas[2].rotation.x = cc;
    });
    pol.rotation.set(p.gira, 0, -s * (0.55 + p.abre)); pj[0].rotation.set(0, 0, 0); pj[0].rotation.x = p.dobra * 0.5; pj[1].rotation.x = p.dobra * 0.9; pj[2].rotation.x = p.dobra * 0.8;
    g.updateMatrixWorld(true);
  }
  pose();
  /** ponto de pinça (entre a ponta do polegar e a do indicador), em coordenadas locais da mão */
  function pinca() {
    g.updateMatrixWorld(true); const inv = g.matrixWorld.clone().invert();
    const a = dedos[0].ponta.getWorldPosition(V()).applyMatrix4(inv), b = pPonta.getWorldPosition(V()).applyMatrix4(inv);
    return { ponto: a.clone().lerp(b, 0.5), eixo: b.clone().sub(a).normalize(), indic: a, pol: b };
  }
  return { grupo: g, pose, pinca, dedos, polegar: pPonta };
}

// ------------------------------------------------------------------------------------------------ relógio de pulso (ponteiros que andam)
export function criarRelogio() {
  materiais();
  const g = new THREE.Group(); g.name = 'relogio';                   // mostrador para +z
  const caixa = new THREE.Mesh(new THREE.CylinderGeometry(mm(20), mm(20), mm(9), 48), MAT.cromo); caixa.rotation.x = Math.PI / 2; g.add(caixa);
  const tex = canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#f4f7fb'; c.beginPath(); c.arc(w / 2, h / 2, w / 2, 0, Math.PI * 2); c.fill();
    c.strokeStyle = '#1b2433'; for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2, r1 = i % 5 ? 228 : 205; c.lineWidth = i % 5 ? 4 : 12; c.beginPath(); c.moveTo(w / 2 + Math.sin(a) * r1, h / 2 - Math.cos(a) * r1); c.lineTo(w / 2 + Math.sin(a) * 244, h / 2 - Math.cos(a) * 244); c.stroke(); }
    c.fillStyle = '#1d4f91'; c.font = '900 52px Inter, Arial'; c.textAlign = 'center'; c.fillText('HRYZ', w / 2, h / 2 + 110);
  });
  const mostr = new THREE.Mesh(new THREE.CircleGeometry(mm(17), 48), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4 })); mostr.position.z = mm(4.6); g.add(mostr);
  const pont = (comp, larg, cor, z) => { const p = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(mm(larg), mm(comp), mm(0.5)), new THREE.MeshStandardMaterial({ color: cor, roughness: 0.4 })); m.position.y = mm(comp / 2 - 2); p.add(m); p.position.z = mm(z); g.add(p); return p; };
  const hora = pont(9, 1.8, 0x1b2433, 4.9), min = pont(14, 1.3, 0x1b2433, 5.2), seg = pont(15, 0.5, 0xe02020, 5.5);
  const pulseira = new THREE.Mesh(new THREE.TorusGeometry(mm(36), mm(4), 10, 48), new THREE.MeshStandardMaterial({ color: 0x20252d, roughness: 0.7 })); pulseira.scale.set(1, 1, 2.6); pulseira.rotation.y = Math.PI / 2; pulseira.position.z = -mm(41.5); g.add(pulseira);
  /** segundos desde 10:08:00 */
  function hora_(sg) { seg.rotation.z = -sg / 60 * Math.PI * 2; min.rotation.z = -(8 + sg / 60) / 60 * Math.PI * 2; hora.rotation.z = -(10 + (8 + sg / 60) / 60) / 12 * Math.PI * 2; }
  hora_(0);
  return { grupo: g, hora: hora_ };
}
