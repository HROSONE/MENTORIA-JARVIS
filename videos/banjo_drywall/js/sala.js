// Sala de drywall do Short "O banjo do drywall" (derivada da sala da bazuca): na parede do fundo as placas estão deitadas,
// então a junta é HORIZONTAL, a 1,22 m do chão; canto interno, teto, contrapiso, lona azul, janela com sol de fim de tarde;
// faixas de massa + fita de papel, balde de massa (sem bomba) e o cavalete com a tábua onde o banjo é carregado.
import * as THREE from 'three';
import { canvasTex } from '../../core/motor.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const TETO = 2.6;
export const PAREDE = { x0: -2.4, x1: 1.2 };          // parede do fundo (z = 0, de frente para +z); canto interno em x = 1.2
export const JUNTA1 = 0, JUNTA2 = -1.2, CANTO = 1.2;
export const JUNTA_Y = 1.22;                         // junta horizontal da parede do fundo

const rnd = (i) => ((Math.sin(i * 127.1 + 311.7) * 43758.5453) % 1 + 1) % 1;

/** papel cartão da placa: cinza-creme com fibras; `rebaixo` escurece as bordas verticais rebaixadas (onde entra a fita) */
function texPlaca(semente, base, { rebaixo = true, deitada = false } = {}) {
  return canvasTex(deitada ? 1024 : 512, deitada ? 512 : 1024, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const x = rnd(i + semente) * w, y = rnd(i * 1.7 + semente) * h, a = 0.03 + 0.05 * rnd(i * 2.3); g.fillStyle = rnd(i * 3.1) > 0.5 ? `rgba(255,255,255,${a})` : `rgba(60,50,40,${a})`; g.fillRect(x, y, 1 + rnd(i) * 3, 1 + rnd(i * 5) * 9); }
    if (rebaixo && deitada) for (const lado of [0, 1]) { const gr = g.createLinearGradient(0, lado ? h : 0, 0, lado ? h - 26 : 26); gr.addColorStop(0, 'rgba(70,60,50,0.16)'); gr.addColorStop(1, 'rgba(70,60,50,0)'); g.fillStyle = gr; g.fillRect(0, lado ? h - 26 : 0, w, 26); }
    if (rebaixo && !deitada) for (const lado of [0, 1]) { const gr = g.createLinearGradient(lado ? w : 0, 0, lado ? w - 26 : 26, 0); gr.addColorStop(0, 'rgba(70,60,50,0.16)'); gr.addColorStop(1, 'rgba(70,60,50,0)'); g.fillStyle = gr; g.fillRect(lado ? w - 26 : 0, 0, 26, h); }
    // risco de lápis do gesseiro e um carimbo de fábrica apagado
    g.strokeStyle = 'rgba(40,40,50,0.35)'; g.lineWidth = 2; g.beginPath(); const y0 = 300 + rnd(semente) * 400; g.moveTo(60 + rnd(semente + 1) * 200, y0); g.lineTo(140 + rnd(semente + 2) * 260, y0 + 4); g.stroke();
  });
}
/** contrapiso de cimento com poeira de gesso */
function texPiso() {
  return canvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#8d857b'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 9000; i++) { const a = 0.04 + 0.08 * rnd(i * 1.9); g.fillStyle = rnd(i * 2.7) > 0.55 ? `rgba(240,236,228,${a})` : `rgba(40,34,28,${a})`; const r = 1 + rnd(i * 3.3) * 3; g.beginPath(); g.arc(rnd(i) * w, rnd(i * 1.3) * h, r, 0, 7); g.fill(); }
    for (let i = 0; i < 40; i++) { const gr = g.createRadialGradient(rnd(i * 7) * w, rnd(i * 9) * h, 0, rnd(i * 7) * w, rnd(i * 9) * h, 40 + rnd(i) * 120); gr.addColorStop(0, 'rgba(235,230,220,0.22)'); gr.addColorStop(1, 'rgba(235,230,220,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }
  }, { repete: true });
}

/** massa de juntas (cinza-claro) com as bordas irregulares; repete na vertical */
export function texMassa() {
  return canvasTex(256, 512, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    for (let y = 0; y < h; y += 2) {
      const e1 = 18 + 14 * Math.sin(y * 0.05) + 10 * Math.sin(y * 0.13 + 1) + 6 * rnd(y), e2 = 18 + 14 * Math.sin(y * 0.047 + 2) + 10 * Math.sin(y * 0.11) + 6 * rnd(y + 9);
      g.fillStyle = '#b8b2a5'; g.fillRect(e1, y, w - e1 - e2, 2);
    }
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(150,145,135,${0.08 + 0.1 * rnd(i)})`; g.fillRect(30 + rnd(i * 3) * (w - 60), rnd(i * 5) * h, 2 + rnd(i) * 8, 1 + rnd(i * 2) * 3); }
  }, { repete: true });
}
/** fita de papel: branco-creme com o vinco do meio */
export function texFita() {
  return canvasTex(128, 512, (g, w, h) => {
    g.fillStyle = '#f6e7c6'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(120,100,70,${0.04 + 0.05 * rnd(i)})`; g.fillRect(rnd(i * 3) * w, rnd(i * 5) * h, 1, 2 + rnd(i) * 6); }
    g.fillStyle = 'rgba(120,100,70,0.28)'; g.fillRect(w / 2 - 1, 0, 2, h);
    for (let y = 0; y < h; y += 16) { g.fillStyle = 'rgba(120,100,70,0.12)'; g.fillRect(w / 2 - 6, y, 3, 2); g.fillRect(w / 2 + 4, y + 8, 3, 2); }
  }, { repete: true });
}
const TEX = {};
const tx = (k, f) => TEX[k] || (TEX[k] = f());

/** faixa na parede: massa por baixo e fita por cima, de `a` até `b` (mundo), na parede de normal `n` */
export function criarFaixa(pai, { n = V(0, 0, 1), larg = 0.052, largMassa = 0.085, fita = true } = {}) {
  const g = new THREE.Group(); pai.add(g);
  const mM = new THREE.MeshStandardMaterial({ map: tx('massa', texMassa).clone(), transparent: true, alphaTest: 0.4, roughness: 0.7 }); mM.map.needsUpdate = true;
  const mF = new THREE.MeshStandardMaterial({ map: tx('fita', texFita).clone(), roughness: 0.85 }); mF.map.needsUpdate = true;
  const geo = new THREE.PlaneGeometry(1, 1); geo.translate(0, 0.5, 0);
  const massa = new THREE.Mesh(geo, mM), papel = new THREE.Mesh(geo, mF); massa.receiveShadow = papel.receiveShadow = true;
  g.add(massa); if (fita) g.add(papel);
  const _q = new THREE.Quaternion(), _m = new THREE.Matrix4();
  return {
    grupo: g, massa, papel,
    /** de `a` (início) até `b` (fim), com a fita até `bFita` (pode ficar atrás da massa) */
    set(a, b, bFita = b, { abre = 1 } = {}) {
      const comp = a.distanceTo(b), compF = a.distanceTo(bFita);
      g.visible = comp > 0.002;
      const Y = b.clone().sub(a).normalize(); if (comp < 1e-5) Y.set(0, 1, 0);
      const X = Y.clone().cross(n).normalize(); _m.makeBasis(X, Y, n); _q.setFromRotationMatrix(_m);
      for (const [m, w, off, L] of [[massa, largMassa * abre, 0.0012, comp], [papel, larg, 0.0022, compF]]) {
        m.quaternion.copy(_q); m.position.copy(a).addScaledVector(n, off); m.scale.set(w, Math.max(1e-4, L), 1);
        m.material.map.repeat.set(1, Math.max(0.01, L / 0.5)); m.visible = L > 0.002;
      }
    },
  };
}

export function criarSala() {
  const g = new THREE.Group(); g.name = 'sala';
  // parede do fundo: placas deitadas em duas fileiras (junta horizontal em JUNTA_Y), emendas de topo desencontradas
  const placas = [[-2.4, 0, 0, JUNTA_Y, '#d9d5cc'], [0, 1.2, 0, JUNTA_Y, '#e7b7bd'], [-2.4, -1.2, JUNTA_Y, TETO, '#d3cfc5'], [-1.2, 1.2, JUNTA_Y, TETO, '#dcd8cf']];
  placas.forEach(([a, b, y0, y1, cor], i) => {
    const t = texPlaca(i * 13, cor, { deitada: true });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(b - a - 0.003, y1 - y0 - 0.003), new THREE.MeshStandardMaterial({ map: t, roughness: 0.92 }));
    m.position.set((a + b) / 2, (y0 + y1) / 2, 0); m.receiveShadow = true; g.add(m);
  });
  // frestas: a junta horizontal inteira e as emendas de topo
  const fresta = (w, h, x, y) => { const f = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: 0x3a342c })); f.position.set(x, y, -0.0005); g.add(f); };
  fresta(3.6, 0.004, -0.6, JUNTA_Y); fresta(0.004, JUNTA_Y, 0, JUNTA_Y / 2); fresta(0.004, TETO - JUNTA_Y, -1.2, (JUNTA_Y + TETO) / 2);
  // parede da direita (placas verdes resistentes à umidade): canto interno em x = 1.2
  for (let k = 0; k < 3; k++) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.2 - 0.003, TETO), new THREE.MeshStandardMaterial({ map: texPlaca(50 + k * 7, '#9fb79c'), roughness: 0.92 }));
    m.rotation.y = -Math.PI / 2; m.position.set(CANTO, TETO / 2, 0.6 + k * 1.2); m.receiveShadow = true; g.add(m);
  }
  // parede da esquerda com a janela (vão iluminado) — sol entra por ela
  const esq = new THREE.MeshStandardMaterial({ map: texPlaca(90, '#d6d2c9'), roughness: 0.92 });
  const pE = (w, h, z, y) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), esq); m.rotation.y = Math.PI / 2; m.position.set(PAREDE.x0, y, z); m.receiveShadow = true; g.add(m); };
  pE(1.0, TETO, 0.5, TETO / 2); pE(2.4, TETO, 3.0, TETO / 2); pE(1.2, 0.9, 1.6, 0.45); pE(1.2, 0.4, 1.6, TETO - 0.2);
  const vao = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.3), new THREE.MeshBasicMaterial({ color: 0xfff1d6 })); vao.rotation.y = Math.PI / 2; vao.position.set(PAREDE.x0 - 0.02, 1.55, 1.6); g.add(vao);
  // teto
  const teto = new THREE.Mesh(new THREE.PlaneGeometry(4, 5), new THREE.MeshStandardMaterial({ map: texPlaca(120, '#dedad2', { rebaixo: false }), roughness: 0.95 })); teto.rotation.x = Math.PI / 2; teto.position.set(-0.6, TETO, 2.4); g.add(teto);
  // lona azul de proteção no chão, com dobras
  const lona = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.9, 1, 1), new THREE.MeshStandardMaterial({ roughness: 0.6, map: canvasTex(1024, 640, (c, w, h) => {
    c.fillStyle = '#2f66c9'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) { const x = rnd(i * 5) * w, gr = c.createLinearGradient(x - 20, 0, x + 20, 0); gr.addColorStop(0, 'rgba(0,0,40,0)'); gr.addColorStop(0.5, `rgba(${rnd(i) > 0.5 ? '255,255,255,0.12' : '0,0,40,0.22'})`); gr.addColorStop(1, 'rgba(0,0,40,0)'); c.fillStyle = gr; c.save(); c.translate(x, h / 2); c.rotate((rnd(i * 3) - 0.5) * 0.6); c.fillRect(-20, -h, 40, 2 * h); c.restore(); }
    for (let i = 0; i < 90; i++) { c.fillStyle = `rgba(235,232,225,${0.3 + 0.4 * rnd(i * 7)})`; c.beginPath(); c.ellipse(rnd(i * 11) * w, rnd(i * 13) * h, 3 + rnd(i) * 14, 2 + rnd(i * 2) * 8, rnd(i * 3) * 3, 0, 7); c.fill(); }
    c.strokeStyle = 'rgba(240,240,255,0.5)'; c.lineWidth = 6; c.strokeRect(8, 8, w - 16, h - 16);
  }) }));
  lona.rotation.x = -Math.PI / 2; lona.rotation.z = 0.06; lona.position.set(-0.45, 0.004, 1.2); lona.receiveShadow = true; g.add(lona);
  // piso
  const tp = texPiso(); tp.repeat.set(3, 3);
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.MeshStandardMaterial({ map: tp, roughness: 0.95 })); piso.rotation.x = -Math.PI / 2; piso.position.set(-0.6, 0, 2.4); piso.receiveShadow = true; g.add(piso);
  // parafusos: a cada 30 cm nas linhas dos montantes (a cada 40 cm), afundados (ponto escuro)
  const pos = [];
  for (let x = PAREDE.x0 + 0.2; x < CANTO - 0.05; x += 0.4) for (const y of [0.12, 0.42, 0.72, 1.02, 1.19, 1.25, 1.5, 1.8, 2.1, 2.4]) pos.push([x + (Math.abs(x) < 0.05 || Math.abs(x + 1.2) < 0.05 ? 0.02 : 0), y, 0.0006]);
  const im = new THREE.InstancedMesh(new THREE.CircleGeometry(0.0045, 14), new THREE.MeshStandardMaterial({ color: 0x55504a, roughness: 0.5, metalness: 0.4 }), pos.length);
  const mm = new THREE.Matrix4(); pos.forEach((p, i) => { mm.makeTranslation(p[0], p[1], p[2]); im.setMatrixAt(i, mm); }); g.add(im);
  // luz: sol de fim de tarde entrando pela janela + luz do céu
  const sol = new THREE.DirectionalLight(0xffc27a, 4.2); sol.position.set(PAREDE.x0 - 3, 3.0, 2.2); sol.target.position.set(0, 1.0, 0.4); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  g.add(sol, sol.target);
  const hemi = new THREE.HemisphereLight(0xbcd3f0, 0x7d6a55, 0.8); g.add(hemi);
  const preench = new THREE.PointLight(0xfff4e6, 1.2, 8, 1.4); preench.position.set(-0.4, 2.3, 2.6); g.add(preench);
  return { grupo: g, sol, hemi };
}

/** balde de massa laranja com a marca, tampa tirada e a massa à mostra */
export function criarBalde() {
  const g = new THREE.Group();
  const laranja = new THREE.MeshStandardMaterial({ color: 0xe8742a, roughness: 0.55 });
  const corpo = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.14, 0.38, 48, 1, true), laranja); corpo.position.y = 0.19; corpo.material.side = THREE.DoubleSide; g.add(corpo);
  const fundo = new THREE.Mesh(new THREE.CircleGeometry(0.14, 40), laranja); fundo.rotation.x = -Math.PI / 2; fundo.position.y = 0.005; g.add(fundo);
  const borda = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.008, 10, 48), laranja); borda.rotation.x = Math.PI / 2; borda.position.y = 0.38; g.add(borda);
  for (const y of [0.3, 0.34]) { const a = new THREE.Mesh(new THREE.TorusGeometry(0.158, 0.004, 8, 48), laranja); a.rotation.x = Math.PI / 2; a.position.y = y; g.add(a); }
  const rot = new THREE.Mesh(new THREE.CylinderGeometry(0.1505, 0.1485, 0.13, 48, 1, true, -1.2, 2.4), new THREE.MeshStandardMaterial({ map: canvasTex(1024, 256, (c, w, h) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h); c.fillStyle = '#1d4f91'; c.fillRect(0, 0, w, 40); c.fillRect(0, h - 40, w, 40); c.fillStyle = '#e8742a'; c.font = 'bold 92px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('MASSA PARA JUNTAS', w / 2, 102, 980); c.fillStyle = '#1d4f91'; c.font = 'bold 60px Arial'; c.fillText('HRYZ ANIMATION', w / 2, 176, 900); }), roughness: 0.6 }));
  rot.position.y = 0.18; g.add(rot);
  // massa com marcas de espátula (onde já tiraram)
  const massa = new THREE.Mesh(new THREE.CircleGeometry(0.152, 40), new THREE.MeshStandardMaterial({ roughness: 0.8, map: canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#e3e0d8'; c.fillRect(0, 0, w, h); for (let i = 0; i < 14; i++) { c.strokeStyle = `rgba(150,145,135,${0.25 + 0.2 * rnd(i)})`; c.lineWidth = 3 + rnd(i * 3) * 4; c.beginPath(); const a = rnd(i * 7) * 6.3; c.arc(w / 2 + (rnd(i) - 0.5) * 80, h / 2 + (rnd(i * 2) - 0.5) * 80, 30 + rnd(i * 5) * 60, a, a + 1.2); c.stroke(); } }) }));
  massa.rotation.x = -Math.PI / 2; massa.position.y = 0.31; g.add(massa);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return { grupo: g, topoMassa: V(0, 0.31, 0) };
}

/** cavalete: tábua de pinus sobre dois cavaletes de metal; tampo em y = ALTURA_TABUA, centrado na origem, comprido em x */
export const ALTURA_TABUA = 0.78;
export function criarCavalete() {
  const g = new THREE.Group();
  const tabua = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.035, 0.32), new THREE.MeshStandardMaterial({ roughness: 0.7, map: canvasTex(1024, 256, (c, w, h) => {
    c.fillStyle = '#d6b483'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) { c.strokeStyle = `rgba(140,95,50,${0.08 + 0.12 * rnd(i)})`; c.lineWidth = 1 + rnd(i * 3) * 2; c.beginPath(); const y = rnd(i * 5) * h; c.moveTo(0, y); for (let x = 0; x <= w; x += 32) c.lineTo(x, y + Math.sin(x * 0.01 + i) * 6); c.stroke(); }
    for (let i = 0; i < 3; i++) { c.fillStyle = 'rgba(110,70,35,0.5)'; c.beginPath(); c.ellipse(rnd(i * 9) * w, rnd(i * 11) * h, 10, 6, 0, 0, 7); c.fill(); }
    for (let i = 0; i < 25; i++) { c.fillStyle = `rgba(235,232,225,${0.4 + 0.4 * rnd(i * 13)})`; c.beginPath(); c.ellipse(rnd(i * 17) * w, rnd(i * 19) * h, 3 + rnd(i) * 10, 2 + rnd(i * 2) * 5, rnd(i) * 3, 0, 7); c.fill(); }
  }) }));
  tabua.position.y = ALTURA_TABUA - 0.0175; g.add(tabua);
  const ferro = new THREE.MeshStandardMaterial({ color: 0x2f3338, roughness: 0.5, metalness: 0.6 });
  for (const x of [-0.55, 0.55]) {
    const viga = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.04, 0.36), ferro); viga.position.set(x, ALTURA_TABUA - 0.055, 0); g.add(viga);
    for (const sz of [-1, 1]) for (const sx of [-1, 1]) {
      const perna = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.78, 10), ferro);
      perna.position.set(x + sx * 0.12, (ALTURA_TABUA - 0.075) / 2, sz * 0.15); perna.rotation.z = -sx * 0.32; perna.rotation.x = sz * 0.05; g.add(perna);
    }
  }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return { grupo: g };
}
