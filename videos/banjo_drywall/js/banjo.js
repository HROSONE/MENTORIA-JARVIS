// O "banjo" de inox (aplicador manual de fita para juntas de drywall), modelado pelo desenho do manual de um banjo de
// mercado (corpo em gota: tambor redondo atrás com o rolo de fita, compartimento de massa na frente, tampa lateral com
// dobradiça embaixo e trava em cima, parafuso de regulagem da massa, lâmina dosadora e lâmina de corte serrilhada na ponta,
// alça de madeira na tampa). A marca na tampa é a do canal.
// Frame local: +x = para a ponta (por onde a fita sai), +y = borda de cima do perfil, +z = lado da tampa (espessura da caixa).
// Origem = ponta, no ponto por onde a fita sai.
import * as THREE from 'three';
import { canvasTex } from '../../core/motor.js';
import { texFita } from './sala.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const rnd = (i) => ((Math.sin(i * 127.1 + 311.7) * 43758.5453) % 1 + 1) % 1;
export const H = 0.0375;                                  // meia espessura da caixa (fita de 5,2 cm + folga)
export const TAMBOR = { x: -0.40, y: 0.03, r: 0.11 };     // tambor de trás (rolo)
export const ROLO = { r: 0.094, miolo: 0.038, w: 0.052 };
const BASE_A = V(-0.40, -0.081), BASE_B = V(-0.004, -0.013);   // borda de baixo (reta, dobradiça da tampa)
export const yBase = x => BASE_A.y + (BASE_B.y - BASE_A.y) * (x - BASE_A.x) / (BASE_B.x - BASE_A.x);

const M = {
  inox: new THREE.MeshStandardMaterial({ color: 0xdfe4ea, roughness: 0.34, metalness: 0.45, envMapIntensity: 1.4 }),
  inoxEsc: new THREE.MeshStandardMaterial({ color: 0xd3d9df, roughness: 0.34, metalness: 0.35, envMapIntensity: 1.4 }),
  madeira: new THREE.MeshStandardMaterial({ roughness: 0.55, map: canvasTex(256, 64, (c, w, h) => { c.fillStyle = '#e2c393'; c.fillRect(0, 0, w, h); for (let i = 0; i < 30; i++) { c.strokeStyle = `rgba(150,100,55,${0.12 + 0.15 * rnd(i)})`; c.lineWidth = 1 + rnd(i) * 2; c.beginPath(); const y = rnd(i * 3) * h; c.moveTo(0, y); for (let x = 0; x <= w; x += 16) c.lineTo(x, y + Math.sin(x * 0.04 + i) * 3); c.stroke(); } }) }),
  borracha: new THREE.MeshStandardMaterial({ color: 0x17191c, roughness: 0.7 }),
  latao: new THREE.MeshStandardMaterial({ color: 0xc89a3c, roughness: 0.3, metalness: 1 }),
  massa: new THREE.MeshStandardMaterial({ color: 0xa99a7e, roughness: 0.72 }),
  aco: new THREE.MeshStandardMaterial({ color: 0xe8ecf0, roughness: 0.22, metalness: 0.55, envMapIntensity: 1.6 }),
};
// inox escovado: riscos finos ao longo do corpo
const texEscovado = canvasTex(1024, 512, (c, w, h) => {
  c.fillStyle = '#e4e8ec'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 1400; i++) { const y = rnd(i) * h, a = 0.05 + 0.08 * rnd(i * 3); c.fillStyle = rnd(i * 5) > 0.5 ? `rgba(255,255,255,${a})` : `rgba(60,70,80,${a})`; c.fillRect(rnd(i * 7) * w, y, 40 + rnd(i * 2) * 300, 1); }
  for (let i = 0; i < 18; i++) { c.fillStyle = `rgba(200,195,185,${0.25 + 0.3 * rnd(i * 9)})`; c.beginPath(); c.ellipse(rnd(i * 11) * w, rnd(i * 13) * h, 4 + rnd(i) * 14, 2 + rnd(i) * 6, rnd(i) * 3, 0, 7); c.fill(); }   // respingos de massa seca
});
M.inox.map = texEscovado;

/** contorno do perfil (pontos no plano xy local), em sentido anti-horário */
function contorno(n = 64) {
  const pts = [];
  const T = TAMBOR;
  // borda de baixo: da ponta até o pé do tambor
  pts.push(V(0.0, -0.011), BASE_B.clone());
  pts.push(V(-0.40, -0.081));
  // tambor: de baixo (−90°) dando a volta por trás até em cima (+90°)
  for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 - (i / n) * Math.PI; pts.push(V(T.x + Math.cos(a) * T.r, T.y + Math.sin(a) * T.r)); }
  // borda de cima: do topo do tambor descendo até a ponta (curva)
  const c = new THREE.QuadraticBezierCurve(new THREE.Vector2(T.x, T.y + T.r), new THREE.Vector2(-0.12, 0.10), new THREE.Vector2(-0.004, 0.012));
  for (let i = 1; i <= 24; i++) { const p = c.getPoint(i / 24); pts.push(V(p.x, p.y)); }
  pts.push(V(0.0, 0.011));
  return pts;
}
function forma(pts) { const s = new THREE.Shape(); s.moveTo(pts[0].x, pts[0].y); for (const p of pts.slice(1)) s.lineTo(p.x, p.y); return s; }

/** fita como tira que segue pontos (largura ao longo de `largura`); 2 camadas: papel e massa nas costas */
export function criarFita(pai, { n = 60, w = 0.052, massa = true } = {}) {
  const fazer = (mat) => {
    const pos = new Float32Array((n + 1) * 2 * 3), uv = new Float32Array((n + 1) * 2 * 2), idx = [];
    for (let i = 0; i < n; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx);
    const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; pai.add(m);
    return { m, pos, uv, geo };
  };
  const papel = fazer(new THREE.MeshStandardMaterial({ map: texFita(), roughness: 0.85, side: THREE.DoubleSide }));
  const camada = massa ? fazer(new THREE.MeshStandardMaterial({ map: canvasTex(64, 256, (c, w2, h2) => { c.fillStyle = '#c4beb1'; c.fillRect(0, 0, w2, h2); for (let i = 0; i < 300; i++) { c.fillStyle = `rgba(120,115,105,${0.1 + 0.15 * rnd(i)})`; c.fillRect(rnd(i * 3) * w2, rnd(i * 5) * h2, 2 + rnd(i) * 5, 1 + rnd(i * 2) * 3); } }, { repete: true }), roughness: 0.7, side: THREE.DoubleSide })) : null;
  const _t = V(), _n = V();
  return {
    papel: papel.m, camada: camada && camada.m,
    /** pts: Vector3[] (no frame do pai); `largura`: direção da largura; `costas`: lado onde fica a massa; comp: até onde desenhar; grossura 0..1 da massa */
    set(pts, largura, costas, { comp = Infinity, grossura = 1, corre = 0 } = {}) {
      const curva = new THREE.CatmullRomCurve3(pts, false, 'centripetal'), total = curva.getLength(), L = Math.min(total, comp);
      const vis = L > 0.002; papel.m.visible = vis; if (camada) camada.m.visible = vis && grossura > 0.02; if (!vis) return;
      for (let i = 0; i <= n; i++) {
        const u = (i / n) * L / total, p = curva.getPointAt(u);
        const v = ((i / n) * L - corre) / 0.5;
        papel.pos.set([p.x - largura.x * w / 2, p.y - largura.y * w / 2, p.z - largura.z * w / 2], i * 6); papel.pos.set([p.x + largura.x * w / 2, p.y + largura.y * w / 2, p.z + largura.z * w / 2], i * 6 + 3);
        papel.uv.set([0, v, 1, v], i * 4);
        if (camada) {
          const off = 0.0012 + 0.0016 * grossura, wm = w * (0.82 + 0.1 * grossura);
          const q = p.clone().addScaledVector(costas, off);
          camada.pos.set([q.x - largura.x * wm / 2, q.y - largura.y * wm / 2, q.z - largura.z * wm / 2], i * 6); camada.pos.set([q.x + largura.x * wm / 2, q.y + largura.y * wm / 2, q.z + largura.z * wm / 2], i * 6 + 3);
          camada.uv.set([0, v, 1, v], i * 4);
        }
      }
      for (const c of camada ? [papel, camada] : [papel]) { c.geo.attributes.position.needsUpdate = true; c.geo.attributes.uv.needsUpdate = true; c.geo.computeVertexNormals(); c.geo.computeBoundingSphere(); }
      void _t; void _n;
    },
  };
}

export function criarBanjo() {
  const g = new THREE.Group(); g.name = 'banjo';
  const pts = contorno();
  const P = {};
  // costas (placa do lado −z), parede em volta (aro) e tampa (lado +z, com dobradiça na borda de baixo)
  const costas = new THREE.Mesh(new THREE.ExtrudeGeometry(forma(pts), { depth: 0.0015, bevelEnabled: false, curveSegments: 4 }), M.inox);
  costas.position.z = -H - 0.0015; g.add(costas);
  // aro: faixa entre z = −H e z = +H seguindo o contorno
  {
    const n = pts.length, pos = [], uv = [], idx = [];
    let acc = 0;
    for (let i = 0; i < n; i++) { if (i) acc += pts[i].distanceTo(pts[i - 1]); pos.push(pts[i].x, pts[i].y, -H, pts[i].x, pts[i].y, H); uv.push(acc * 2, 0, acc * 2, 0.1); }
    for (let i = 0; i < n - 1; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
    const aro = new THREE.Mesh(geo, M.inox.clone()); aro.material.side = THREE.DoubleSide; g.add(aro); P.aro = aro; P.frisos = [];
    // frisos de reforço no tambor
    for (const z of [-H + 0.006, H - 0.006]) { const fr = new THREE.Mesh(new THREE.TorusGeometry(TAMBOR.r + 0.0012, 0.0016, 6, 64, Math.PI), M.inox); fr.position.set(TAMBOR.x, TAMBOR.y, z); fr.rotation.z = Math.PI / 2; g.add(fr); P.frisos.push(fr); }
  }
  // tampa: pivô na dobradiça (borda de baixo), gira em volta da reta BASE_A → BASE_B
  const dobra = new THREE.Group(); dobra.position.set(BASE_A.x, BASE_A.y, H); g.add(dobra);
  const eixoDobra = BASE_B.clone().sub(BASE_A).normalize();
  const tampaGeo = new THREE.ExtrudeGeometry(forma(pts), { depth: 0.0015, bevelEnabled: false, curveSegments: 4 }); tampaGeo.translate(-BASE_A.x, -BASE_A.y, 0);
  const matTampa = M.inox.clone();
  const tampa = new THREE.Mesh(tampaGeo, matTampa); dobra.add(tampa);
  // dobradiça (tubinho ao longo da borda de baixo)
  const dob = new THREE.Mesh(new THREE.CylinderGeometry(0.0035, 0.0035, BASE_B.distanceTo(BASE_A) * 0.9, 12), M.inoxEsc);
  dob.quaternion.setFromUnitVectors(V(0, 1, 0), eixoDobra); dob.position.copy(BASE_A.clone().lerp(BASE_B, 0.5)).setZ(H + 0.001); dob.position.y -= 0.003; g.add(dob);
  // marca do canal na tampa (placa gravada) — fica por cima (lado de fora)
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.048), new THREE.MeshStandardMaterial({ roughness: 0.45, metalness: 0.4, transparent: true, map: canvasTex(1024, 290, (c, w, h) => {
    c.clearRect(0, 0, w, h); c.fillStyle = '#1d4f91'; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, 40); c.fill();
    c.strokeStyle = '#e8edf3'; c.lineWidth = 8; c.beginPath(); c.roundRect(22, 22, w - 44, h - 44, 30); c.stroke();
    c.fillStyle = '#ffffff'; c.font = 'bold 118px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ ANIMATION', w / 2, h / 2 + 4, w - 110);
  }) }));
  placa.position.set(-0.2 - BASE_A.x, -0.03 - BASE_A.y, 0.0018); placa.rotation.z = Math.PI; dobra.add(placa);   // lê direito visto do lado do gesseiro
  // alça de madeira na tampa (pega em cima), com dois pés de inox
  const alca = new THREE.Group(); alca.position.set(-0.25 - BASE_A.x, 0.082 - BASE_A.y, 0.0015); dobra.add(alca);
  const pega = new THREE.Mesh(new THREE.CapsuleGeometry(0.0135, 0.11, 6, 16), M.madeira); pega.rotation.z = Math.PI / 2; pega.position.z = 0.038; alca.add(pega);
  for (const s of [-1, 1]) { const pe = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.022, 0.04), M.inoxEsc); pe.position.set(s * 0.075, 0, 0.02); alca.add(pe); }
  // trava da tampa (em cima, perto da ponta) e trava de trás
  const trava = new THREE.Group(); trava.position.set(-0.13, 0.086, H); g.add(trava);
  const tv1 = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.014, 0.008), M.inoxEsc); tv1.position.set(0, 0, 0.004); trava.add(tv1);
  const tv2 = new THREE.Mesh(new THREE.TorusGeometry(0.007, 0.0018, 6, 16, Math.PI), M.aco); tv2.position.set(0, -0.004, 0.009); tv2.rotation.z = Math.PI; trava.add(tv2);
  // ponta: bocal (canal por onde a fita passa), lâmina dosadora, parafuso de regulagem, lâmina de corte serrilhada
  const bocal = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.006, 2 * H + 0.003), M.inoxEsc); bocal.position.set(-0.016, 0.008, 0); g.add(bocal);
  const dosa = new THREE.Group(); dosa.position.set(-0.03, 0.0025, 0); g.add(dosa);        // lâmina dosadora (desce até quase encostar na fita)
  const dl = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.03, 2 * H - 0.004), M.aco); dl.position.y = 0.015; dl.rotation.z = -0.25; dosa.add(dl);
  const parafuso = new THREE.Group(); parafuso.position.set(-0.034, 0.03, 0); g.add(parafuso);
  const rosca = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.03, 10), M.aco); rosca.position.y = 0.006; parafuso.add(rosca);
  const botao = new THREE.Group(); botao.position.y = 0.024; parafuso.add(botao);
  const knob = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.008, 20), M.latao); botao.add(knob);
  for (let k = 0; k < 10; k++) { const r = new THREE.Mesh(new THREE.BoxGeometry(0.0025, 0.0085, 0.003), M.latao); const a = k / 10 * Math.PI * 2; r.position.set(Math.cos(a) * 0.0115, 0, Math.sin(a) * 0.0115); r.rotation.y = -a; botao.add(r); }
  const marcaBotao = new THREE.Mesh(new THREE.BoxGeometry(0.009, 0.0015, 0.002), M.borracha); marcaBotao.position.set(0.004, 0.0045, 0); botao.add(marcaBotao);
  // lâmina de corte: chapa serrilhada logo abaixo da saída da fita, um pouco para fora
  {
    const sh = new THREE.Shape(); const L = 2 * H + 0.006, dentes = 14;
    sh.moveTo(-0.02, 0); sh.lineTo(0.0, 0);
    for (let k = 0; k < dentes; k++) { const z0 = (k / dentes) * L, z1 = ((k + 0.5) / dentes) * L, z2 = ((k + 1) / dentes) * L; void z0; sh.lineTo(0.0, z1); sh.lineTo(0.009, (z1 + z2) / 2); sh.lineTo(0.0, z2); }
    sh.lineTo(-0.02, L); sh.lineTo(-0.02, 0);
    const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.0012, bevelEnabled: false });
    geo.applyMatrix4(new THREE.Matrix4().makeBasis(V(1, 0, 0), V(0, 0, 1), V(0, -1, 0))); geo.translate(0, -0.0038, -L / 2);
    const lam = new THREE.Mesh(geo, M.aco); g.add(lam); P.lam = lam;
  }
  // ---- por dentro: eixo, rolo de fita, massa no compartimento da frente
  const eixo = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 2 * H, 16), M.inoxEsc); eixo.rotation.x = Math.PI / 2; eixo.position.set(TAMBOR.x, TAMBOR.y, 0); g.add(eixo);
  const porca = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.008, 6), M.inoxEsc); porca.rotation.x = Math.PI / 2; porca.position.set(TAMBOR.x, TAMBOR.y, -H - 0.004); g.add(porca);
  const rolo = new THREE.Group(); rolo.position.set(TAMBOR.x, TAMBOR.y, 0); g.add(rolo);
  const ladoRolo = new THREE.MeshStandardMaterial({ roughness: 0.85, map: canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#ece4d2'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(120,100,70,0.25)'; for (let r = 52; r < 128; r += 2.2) { c.beginPath(); c.arc(128, 128, r, 0, 7); c.stroke(); } c.fillStyle = '#9a7348'; c.beginPath(); c.arc(128, 128, 52, 0, 7); c.fill(); c.fillStyle = '#2a2622'; c.beginPath(); c.arc(128, 128, 30, 0, 7); c.fill(); c.fillStyle = 'rgba(80,60,40,0.6)'; c.fillRect(124, 60, 8, 40); }) });
  const rFita = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, ROLO.w, 64, 1, true), new THREE.MeshStandardMaterial({ roughness: 0.85, map: texFita() }));
  rFita.rotation.x = Math.PI / 2; rolo.add(rFita);
  const faces = [];
  for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.CircleGeometry(1, 64), ladoRolo); f.position.z = s * ROLO.w / 2; if (s < 0) f.rotation.y = Math.PI; rolo.add(f); faces.push(f); }
  const massaG = new THREE.Mesh(new THREE.BufferGeometry(), M.massa); g.add(massaG);
  const fita = criarFita(g, { n: 50, massa: false });
  const fitaBorda = criarFita(g, { n: 50, w: 0.0035, massa: false });   // borda da fita (vista de lado, para o caminho aparecer no corte)
  const fitaFora = criarFita(g, { n: 30 });                // pedaço fora da ponta (no frame local), quando o banjo está solto
  // ---- montagem peça por peça: cada peça num grupo que chega de fora (direção local, distância)
  const emb = (objs, pai = g) => { const w = new THREE.Group(); pai.add(w); for (const o of objs) w.add(o); return w; };
  const PECAS = [
    { w: emb([costas]), d: V(0, 0, -1), dist: 0.34 },                 // 0 costas
    { w: emb([P.aro, ...P.frisos]), d: V(0, 0, -1), dist: 0.26 },     // 1 aro com os frisos do tambor
    { w: emb([eixo, porca]), d: V(0, 0, -1), dist: 0.24 },            // 2 eixo do rolo e porca
    { w: emb([bocal]), d: V(1, 0.3, 0), dist: 0.16 },                  // 3 bocal (fenda da fita)
    { w: emb([P.lam]), d: V(1, -0.4, 0), dist: 0.16 },                 // 4 lâmina de corte serrilhada
    { w: emb([dosa]), d: V(0, 1, 0), dist: 0.13 },                     // 5 lâmina dosadora
    { w: emb([parafuso]), d: V(0, 1, 0), dist: 0.15, gira: parafuso }, // 6 parafuso de regulagem (entra girando)
    { w: emb([rolo]), d: V(0, 0, 1), dist: 0.34 },                     // 7 rolo de fita
    { w: emb([dobra, dob]), d: V(0, 0, 1), dist: 0.3 },                // 8 tampa com a dobradiça
    { w: emb([trava]), d: V(0, 1, 0.3), dist: 0.1 },                   // 9 trava
    { w: emb([alca], dobra), d: V(0, 0, 1), dist: 0.16 },              // 10 alça de madeira
    { w: emb([placa], dobra), d: V(0, 0, 1), dist: 0.1 },              // 11 placa da marca
  ];
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });

  let raioRolo = ROLO.r, nivelAtual = -1, opMassa = 1, verBorda = false;
  const B = {
    grupo: g, dobra, tampa, rolo, botao, dosa, trava, fita, fitaFora, massa: massaG, pega, nPecas: PECAS.length,
    /** peça i chegando: q = 0 (fora, invisível) … 1 (no lugar) */
    peca(i, q) {
      const p = PECAS[i]; q = Math.max(0, Math.min(1, q)); p.w.visible = q > 0.001;
      const e = 1 - Math.pow(1 - q, 3); p.w.position.copy(p.d).normalize().multiplyScalar(p.dist * (1 - e));
      if (p.gira) p.gira.rotation.y = (1 - e) * Math.PI * 5;
    },
    montarTudo() { for (let i = 0; i < PECAS.length; i++) B.peca(i, 1); },
    /** massa meio transparente (para ver a fita atravessando por dentro) */
    /** corte ao meio (ilustração): a massa só na metade de trás, para a fita aparecer atravessando o compartimento */
    borda(on) { verBorda = on; fitaBorda.papel.visible = fita.papel.visible && on; },
    massaCorte(on) { massaG.scale.z = on ? 0.5 : 1; massaG.position.z = on ? (-H + 0.002) * 0.5 : 0; },
    massaVer(op) { if (op === opMassa) return; opMassa = op; M.massa.transparent = op < 1; M.massa.opacity = op; M.massa.depthWrite = op >= 1; M.massa.needsUpdate = true; },
    /** ponto da mão na alça (mundo) */
    pegaMundo() { g.updateMatrixWorld(true); return pega.getWorldPosition(V()); },
    /** tampa: 0 fechada … 1 aberta (≈ 150°) */
    abrir(k) { dobra.setRotationFromAxisAngle(eixoDobra, k * 2.9); },
    /** raio X: a tampa fica transparente */
    raioX(on) { matTampa.transparent = on; matTampa.opacity = on ? 0.16 : 1; matTampa.depthWrite = !on; matTampa.needsUpdate = true; placa.material.opacity = on ? 0.12 : 1; },
    /** quanto de fita já saiu (m): gira o rolo e diminui um tiquinho o raio */
    desenrolar(dist, raio = ROLO.r) { raioRolo = raio; rolo.scale.set(raio, raio, 1); rFita.scale.set(1, 1, 1); for (const f of faces) f.scale.set(1, 1, 1); rolo.rotation.z = dist / raio; },
    /** parafuso de regulagem: voltas (+ = abre, mais massa); a lâmina dosadora sobe */
    regular(voltas) { botao.rotation.y = voltas * Math.PI * 2; dosa.position.y = 0.0025 + 0.0012 * voltas; },
    /** nível da massa no compartimento (0..1) */
    nivel(k) {
      k = Math.max(0, Math.min(1, k)); if (Math.abs(k - nivelAtual) < 0.005) return; nivelAtual = k;
      massaG.visible = k > 0.01; if (!massaG.visible) return;
      const x0 = -0.31, x1 = -0.036, n = 20, top = [], bot = [];
      for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, yb = yBase(x) + 0.003, ytMax = Math.min(0.0, yb + 0.07); bot.push(new THREE.Vector2(x, yb)); top.push(new THREE.Vector2(x, yb + (ytMax - yb) * k + 0.004 * Math.sin(x * 90) * k)); }
      const sh = new THREE.Shape([...bot, ...top.reverse()]);
      massaG.geometry.dispose(); massaG.geometry = new THREE.ExtrudeGeometry(sh, { depth: 2 * H - 0.004, bevelEnabled: false }); massaG.geometry.translate(0, 0, -H + 0.002);
    },
    /** caminho da fita por dentro (local): sai do rolo por baixo, passa pela massa e sai na ponta; `alem` = pedaço para fora */
    caminhoDentro(alem = 0) {
      const C = V(TAMBOR.x, TAMBOR.y), T = V(-0.06, -0.008), d = T.distanceTo(C), r = raioRolo;
      const base = Math.atan2(T.y - C.y, T.x - C.x), off = Math.acos(Math.min(1, r / d));
      const a = base - off;                                   // ponto de tangência de baixo
      const p = [];
      for (let i = 4; i >= 0; i--) { const aa = a - i * 0.18; p.push(V(C.x + Math.cos(aa) * r, C.y + Math.sin(aa) * r, 0)); }
      p.push(V(-0.2, yBase(-0.2) + 0.03, 0), V(-0.06, -0.008, 0), V(-0.03, -0.0015, 0), V(0, 0, 0));
      if (alem > 0) { p.push(V(alem * 0.5, -0.002, 0), V(alem, -0.006, 0)); }
      return p;
    },
    /** fita por dentro + pedaço solto na ponta (frame local) */
    fitaLocal(alem = 0.15, grossura = 1, { comp = Infinity, corre = 0 } = {}) {
      const pts = B.caminhoDentro(0);
      fita.set(pts, V(0, 0, 1), V(0, -1, 0), { comp, corre });
      fitaBorda.set(pts.map(p => p.clone().setZ(0.0262)), V(0, 1, 0), V(0, 0, 1), { comp, corre });
      fitaBorda.papel.visible = fita.papel.visible && verBorda;
      if (comp !== Infinity) alem = 0;
      if (alem > 0.003) fitaFora.set([V(0, 0, 0), V(alem * 0.35, -0.0015, 0), V(alem * 0.7, -0.005, 0), V(alem, -0.011, 0)], V(0, 0, 1), V(0, -1, 0), { grossura, corre });
      else fitaFora.set([V(0, 0, 0), V(0.0005, 0, 0)], V(0, 0, 1), V(0, -1, 0));
    },
  };
  B.abrir(0); B.desenrolar(0); B.regular(0); B.nivel(0.7); B.montarTudo();
  return B;
}

/** coloca o banjo com a ponta em `ponta` (mundo), apontando para `dirX` e com a tampa virada para `tampaZ` */
export function posarBanjo(B, ponta, dirX, tampaZ = V(0, 1, 0)) {
  const X = dirX.clone().normalize(), Z = tampaZ.clone().addScaledVector(X, -tampaZ.dot(X)).normalize(), Y = Z.clone().cross(X).normalize();
  B.grupo.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
  B.grupo.position.copy(ponta);
  B.grupo.updateMatrixWorld(true);
}
