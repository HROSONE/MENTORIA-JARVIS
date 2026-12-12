// As duas centrífugas do Short (metros).
// 1900: centrífuga de manivela como a peça nº 6688 do Whipple Museum (c. 1900): base de madeira, manivela com cabo de madeira,
//       engrenagem que multiplica o giro, travessa no topo com dois tubos de latão (os tubos de vidro vão dentro) que basculam para fora.
// Hoje: centrífuga de bancada branca com tampa que trava, janela na tampa, visor, rotor basculante de 4 caçambas × 6 tubos.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex } from '../../core/motor.js';
import { tuboVidro, tuboColeta } from './tubos.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const madeiraTex = canvasTex(512, 256, (c, w, h) => {
  c.fillStyle = '#5a3418'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 160; i++) { const y = Math.random() * h; c.strokeStyle = `rgba(${30 + Math.random() * 40},${12 + Math.random() * 20},4,${0.25 + Math.random() * 0.35})`; c.lineWidth = 0.6 + Math.random() * 2.2;
    c.beginPath(); c.moveTo(0, y); for (let x = 0; x <= w; x += 16) c.lineTo(x, y + Math.sin(x * 0.02 + i) * 3 + Math.sin(x * 0.11 + i * 3) * 1.2); c.stroke(); }
}, { repete: true });
export const MAT = {
  madeira: new THREE.MeshStandardMaterial({ map: madeiraTex, roughness: 0.42, metalness: 0, color: 0xc89a78 }),
  cabo: new THREE.MeshStandardMaterial({ map: madeiraTex, roughness: 0.35, color: 0x8a5a38 }),
  ferro: new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: 0.32, metalness: 0.65 }),
  latao: new THREE.MeshStandardMaterial({ color: 0xc8963c, roughness: 0.22, metalness: 1.0 }),
  bronze: new THREE.MeshStandardMaterial({ color: 0xa8643a, roughness: 0.3, metalness: 1.0 }),
  friso: new THREE.MeshStandardMaterial({ color: 0xd4a94a, roughness: 0.3, metalness: 1.0 }),
};

/** engrenagem de dentes retos (extrusão), raio r, espessura e, n dentes; eixo = z local */
function engrenagem(r, e, n, mat, raios = 0) {
  const s = new THREE.Shape(), d = r * 0.09;
  for (let i = 0; i < n * 4; i++) { const a = (i / (n * 4)) * Math.PI * 2, k = i % 4, rr = k === 1 || k === 2 ? r + d : r - d * 0.3; i ? s.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : s.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); }
  if (raios) {                                            // furos entre os raios
    for (let i = 0; i < raios; i++) { const h = new THREE.Path(), a0 = (i / raios) * Math.PI * 2 + 0.22, a1 = ((i + 1) / raios) * Math.PI * 2 - 0.22, ri = r * 0.3, re = r * 0.78;
      h.absarc(0, 0, re, a0, a1, false); h.lineTo(Math.cos(a1) * ri, Math.sin(a1) * ri); h.absarc(0, 0, ri, a1, a0, true); s.holes.push(h); }
  }
  const g = new THREE.ExtrudeGeometry(s, { depth: e, bevelEnabled: true, bevelThickness: e * 0.15, bevelSize: e * 0.12, bevelSegments: 2, curveSegments: 6 }); g.translate(0, 0, -e / 2);
  return new THREE.Mesh(g, mat);
}

// ================================================================================================== centrífuga de manivela (1900)
export function centrifugaManivela() {
  const g = new THREE.Group(); g.name = 'manivela1900';
  // base de madeira com moldura
  const base = new THREE.Mesh(new RoundedBoxGeometry(0.24, 0.026, 0.15, 3, 0.006), MAT.madeira); base.position.y = 0.013; g.add(base);
  const base2 = new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.012, 0.11, 3, 0.004), MAT.madeira); base2.position.y = 0.031; g.add(base2);
  // armação de ferro fundido preto com friso dourado: pé em arco + coluna
  const pe = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.018, 32), MAT.ferro); pe.position.y = 0.046; g.add(pe);
  const coluna = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.016, 0.15, 24), MAT.ferro); coluna.position.y = 0.13; g.add(coluna);
  for (const y of [0.058, 0.2]) { const anel = new THREE.Mesh(new THREE.TorusGeometry(y < 0.1 ? 0.03 : 0.0125, 0.0018, 8, 32), MAT.friso); anel.rotation.x = Math.PI / 2; anel.position.y = y; g.add(anel); }
  // braço lateral que segura o eixo da manivela
  const braco = new THREE.Mesh(new RoundedBoxGeometry(0.075, 0.016, 0.018, 2, 0.005), MAT.ferro); braco.position.set(0.035, 0.115, 0); g.add(braco);
  const mancal = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.03, 24), MAT.ferro); mancal.rotation.z = Math.PI / 2; mancal.position.set(0.07, 0.115, 0); g.add(mancal);
  // roda grande (latão) no eixo da manivela: eixo x
  const roda = new THREE.Group(); roda.position.set(0.058, 0.115, 0); g.add(roda);
  const rodaG = engrenagem(0.052, 0.006, 48, MAT.latao, 5); rodaG.rotation.y = Math.PI / 2; roda.add(rodaG);
  const cubo = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.014, 20), MAT.latao); cubo.rotation.z = Math.PI / 2; roda.add(cubo);
  // manivela: braço de ferro + cabo de madeira torneado
  const manivela = new THREE.Group(); manivela.position.set(0.09, 0.115, 0); g.add(manivela);
  const eixoM = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.04, 12), MAT.ferro); eixoM.rotation.z = Math.PI / 2; eixoM.position.x = -0.012; manivela.add(eixoM);
  const bracoM = new THREE.Mesh(new RoundedBoxGeometry(0.008, 0.075, 0.012, 2, 0.003), MAT.ferro); bracoM.position.set(0.006, 0.0, 0); bracoM.geometry.translate(0, 0.0325, 0); manivela.add(bracoM);
  const pinoM = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.016, 10), MAT.ferro); pinoM.rotation.z = Math.PI / 2; pinoM.position.set(0.014, 0.065, 0); manivela.add(pinoM);
  const perfilCabo = [[0, 0], [0.0075, 0], [0.0085, 0.008], [0.0075, 0.02], [0.0095, 0.034], [0.0085, 0.045], [0.004, 0.05], [0, 0.05]].map(([x, y]) => new THREE.Vector2(x, y));
  const cabo = new THREE.Mesh(new THREE.LatheGeometry(perfilCabo, 24), MAT.cabo); cabo.rotation.z = -Math.PI / 2; cabo.position.set(0.02, 0.065, 0); manivela.add(cabo);
  const PEGADA = V(0.045, 0.065, 0);                      // centro do cabo, no referencial da manivela
  // pinhão e eixo vertical (o giro sobe pela coluna)
  const pinhao = engrenagem(0.011, 0.012, 10, MAT.latao); pinhao.rotation.x = Math.PI / 2; pinhao.position.set(0.0, 0.168, 0); g.add(pinhao);
  const eixoV = new THREE.Mesh(new THREE.CylinderGeometry(0.0035, 0.0035, 0.05, 12), MAT.latao); eixoV.position.y = 0.215; g.add(eixoV);
  // cabeça giratória: travessa de latão com dois garfos e dois tubos de latão basculantes
  const cabeca = new THREE.Group(); cabeca.position.y = 0.236; g.add(cabeca);
  const travessa = new THREE.Mesh(new RoundedBoxGeometry(0.17, 0.008, 0.014, 2, 0.003), MAT.latao); cabeca.add(travessa);
  const porca = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.012, 6), MAT.latao); porca.position.y = 0.007; cabeca.add(porca);
  const cacambas = [];
  for (const lado of [-1, 1]) {
    const garfo = new THREE.Group(); garfo.position.set(lado * 0.085, 0, 0); cabeca.add(garfo);
    for (const z of [-0.0115, 0.0115]) { const o = new THREE.Mesh(new RoundedBoxGeometry(0.008, 0.02, 0.003, 2, 0.001), MAT.latao); o.position.set(0, -0.006, z); garfo.add(o); }
    const pivo = new THREE.Group(); pivo.position.y = -0.012; garfo.add(pivo);      // gira em torno de z: o fundo vai para fora
    const tub = new THREE.Group(); tub.position.y = 0; pivo.add(tub);
    // tubo de latão aberto em janela (gaiola): anel de cima, anel de baixo, 3 barras e o copinho do fundo, com punho de cobre
    const RL = 0.0095, HL = 0.092;
    for (const y of [-0.004, -HL + 0.004]) { const a = new THREE.Mesh(new THREE.TorusGeometry(RL, 0.0018, 8, 28), MAT.latao); a.rotation.x = Math.PI / 2; a.position.y = y; tub.add(a); }
    const punho = new THREE.Mesh(new THREE.CylinderGeometry(RL + 0.0012, RL + 0.0012, 0.012, 28, 1, true), MAT.bronze); punho.position.y = -0.008; tub.add(punho);
    for (let i = 0; i < 3; i++) { const a = (i / 3) * Math.PI * 2 + (lado > 0 ? 0.5 : 2.2); const b = new THREE.Mesh(new THREE.BoxGeometry(0.0028, HL, 0.0022), MAT.latao); b.position.set(Math.cos(a) * RL, -HL / 2, Math.sin(a) * RL); b.rotation.y = -a; tub.add(b); }
    const copo = new THREE.Mesh(new THREE.SphereGeometry(RL + 0.0008, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), MAT.latao); copo.position.y = -HL + 0.004; tub.add(copo);
    for (const z of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.002, 0.002, 0.006, 8), MAT.latao); p.rotation.x = Math.PI / 2; p.position.set(0, 0, z * (RL + 0.002)); tub.add(p); }
    const vidro = tuboVidro(); vidro.grupo.position.y = -HL + 0.0015; vidro.grupo.scale.setScalar(0.96); tub.add(vidro.grupo);
    cacambas.push({ lado, pivo, vidro, tub });
  }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return {
    grupo: g, roda, manivela, cabeca, cacambas, PEGADA,
    /** ang = ângulo da manivela (rad); a cabeça gira RAZAO vezes mais rápido; bascula 0..1 (tubos de pé → deitados) */
    pose(ang, bascula, sep = 0) {
      manivela.rotation.x = -ang; roda.rotation.x = -ang;
      pinhao.rotation.z = ang * 4.8; cabeca.rotation.y = ang * 4.8;
      for (const c of cacambas) { c.pivo.rotation.z = c.lado * bascula * 1.45; c.vidro.set(sep, ang * 0.4); }
    },
    pegadaMundo() { manivela.updateWorldMatrix(true, false); return PEGADA.clone().applyMatrix4(manivela.matrixWorld); },
  };
}
export const RAZAO_MANIVELA = 4.8;

// ================================================================================================== centrífuga de bancada (hoje)
const visorTex = (() => { const c = document.createElement('canvas'); c.width = 512; c.height = 192; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return { c, t }; })();
export function desenharVisor({ rpm = 0, tempo = 600, alarme = false, pisca = true, fim = false } = {}) {
  const g = visorTex.c.getContext('2d'), w = 512, h = 192;
  g.fillStyle = alarme ? '#2a0606' : '#06141f'; g.fillRect(0, 0, w, h);
  const cor = alarme ? '#ff4a3a' : fim ? '#7dffb0' : '#8fe3ff';
  g.textBaseline = 'middle'; g.fillStyle = cor;
  if (alarme) {
    if (pisca) { g.font = '900 54px Arial'; g.textAlign = 'center'; g.fillText('DESEQUILÍBRIO', w / 2, 78); g.font = '700 30px Arial'; g.fillText('⚠  CARGA SEM PAR', w / 2, 140); }
  } else {
    g.textAlign = 'left'; g.font = '700 26px Arial'; g.globalAlpha = 0.65; g.fillText('RPM', 22, 36); g.fillText('TEMPO', 300, 36); g.globalAlpha = 1;
    g.font = '900 78px "Courier New", monospace'; g.fillText(String(Math.round(rpm)).padStart(4, ' '), 10, 112);
    const mm = Math.floor(tempo / 60), ss = Math.floor(tempo % 60); g.fillText(`${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`, 282, 112);
    g.font = '700 24px Arial'; g.globalAlpha = 0.7; g.fillText(fim ? 'PRONTO' : rpm > 5 ? '▶ GIRANDO' : '■ PARADO', 22, 166); g.fillText('HRYZ ANIMATION', 300, 166); g.globalAlpha = 1;
  }
  visorTex.t.needsUpdate = true;
}

export function centrifugaBancada() {
  const g = new THREE.Group(); g.name = 'bancada';
  const branco = new THREE.MeshPhysicalMaterial({ color: 0xf4f6f8, roughness: 0.32, clearcoat: 0.5, clearcoatRoughness: 0.25 });
  const cinza = new THREE.MeshStandardMaterial({ color: 0x9aa4ae, roughness: 0.5 });
  const escuro = new THREE.MeshStandardMaterial({ color: 0x23282e, roughness: 0.45 });
  const inox = new THREE.MeshStandardMaterial({ color: 0xc9cdd2, roughness: 0.22, metalness: 1.0 });
  const azul = new THREE.MeshStandardMaterial({ color: 0x1d4f91, roughness: 0.4 });
  const W = 0.46, H = 0.3, D = 0.52;
  // corpo: retângulo arredondado extrudado com o furo da cuba (sem o furo, o tampo do corpo tapava o rotor)
  const formaCorpo = new THREE.Shape(); { const bs = 0.012, w = W / 2 - bs, d = D / 2 - bs, r = 0.035;
    formaCorpo.moveTo(-w + r, -d); formaCorpo.lineTo(w - r, -d); formaCorpo.quadraticCurveTo(w, -d, w, -d + r); formaCorpo.lineTo(w, d - r); formaCorpo.quadraticCurveTo(w, d, w - r, d);
    formaCorpo.lineTo(-w + r, d); formaCorpo.quadraticCurveTo(-w, d, -w, d - r); formaCorpo.lineTo(-w, -d + r); formaCorpo.quadraticCurveTo(-w, -d, -w + r, -d); }
  const furoC = new THREE.Path(); furoC.absarc(0, -0.025, 0.19, 0, Math.PI * 2, true); formaCorpo.holes.push(furoC);
  const cg = new THREE.ExtrudeGeometry(formaCorpo, { depth: H - 0.024, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 4, curveSegments: 32 });
  cg.rotateX(-Math.PI / 2); cg.translate(0, 0.024, 0);
  const corpo = new THREE.Mesh(cg, branco); g.add(corpo);
  const pes = new THREE.Mesh(new RoundedBoxGeometry(W - 0.03, 0.014, D - 0.03, 2, 0.006), escuro); pes.position.y = 0.007; g.add(pes);
  const faixa = new THREE.Mesh(new RoundedBoxGeometry(W + 0.002, 0.012, D + 0.002, 3, 0.005), azul); faixa.position.y = 0.06; g.add(faixa);
  // painel frontal inclinado com visor e botões
  const painel = new THREE.Group(); painel.position.set(0, H * 0.62, D / 2 - 0.005); painel.rotation.x = -0.22; g.add(painel);
  const placa = new THREE.Mesh(new RoundedBoxGeometry(0.36, 0.11, 0.02, 3, 0.008), escuro); painel.add(placa);
  const visor = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.064), new THREE.MeshBasicMaterial({ map: visorTex.t, toneMapped: false })); visor.position.set(-0.06, 0.008, 0.0105); painel.add(visor);
  const botoes = [];
  [[0.075, 0.022, 0x3ddc84], [0.125, 0.022, 0xff5a4a], [0.075, -0.026, 0xdfe6ee], [0.125, -0.026, 0xdfe6ee]].forEach(([x, y, c]) => {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.008, 24), new THREE.MeshStandardMaterial({ color: c, roughness: 0.35, emissive: c, emissiveIntensity: 0.0 })); b.rotation.x = Math.PI / 2; b.position.set(x, y, 0.012); painel.add(b); botoes.push(b);
  });
  // tampa articulada atrás, com janela redonda e a marca
  const dobradica = new THREE.Group(); dobradica.position.set(0, H + 0.012, -D / 2 + 0.03); g.add(dobradica);
  const tampa = new THREE.Group(); dobradica.add(tampa);
  const formaTampa = new THREE.Shape(); { const w = W - 0.02, d = D - 0.05, r = 0.04; formaTampa.moveTo(-w / 2 + r, 0); formaTampa.lineTo(w / 2 - r, 0); formaTampa.quadraticCurveTo(w / 2, 0, w / 2, r); formaTampa.lineTo(w / 2, d - r); formaTampa.quadraticCurveTo(w / 2, d, w / 2 - r, d); formaTampa.lineTo(-w / 2 + r, d); formaTampa.quadraticCurveTo(-w / 2, d, -w / 2, d - r); formaTampa.lineTo(-w / 2, r); formaTampa.quadraticCurveTo(-w / 2, 0, -w / 2 + r, 0); }
  const furo = new THREE.Path(); furo.absarc(0, 0.255, 0.085, 0, Math.PI * 2, true); formaTampa.holes.push(furo);
  const tg = new THREE.ExtrudeGeometry(formaTampa, { depth: 0.03, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 3, curveSegments: 24 }); tg.rotateX(Math.PI / 2); tg.translate(0, 0.03, 0);
  const tampaM = new THREE.Mesh(tg, branco); tampa.add(tampaM);
  const janela = new THREE.Mesh(new THREE.CylinderGeometry(0.087, 0.087, 0.006, 48), new THREE.MeshPhysicalMaterial({ color: 0x9fb8cc, roughness: 0.05, transparent: true, opacity: 0.28, depthWrite: false, clearcoat: 1, envMapIntensity: 2 }));
  janela.position.set(0, 0.022, 0.255); janela.renderOrder = 4; tampa.add(janela);
  const aro = new THREE.Mesh(new THREE.TorusGeometry(0.088, 0.006, 10, 48), cinza); aro.rotation.x = Math.PI / 2; aro.position.copy(janela.position).add(V(0, 0.012, 0)); tampa.add(aro);
  const marca = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.032), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, map: canvasTex(1024, 128, (c, w, h) => { c.fillStyle = '#1d4f91'; c.font = '900 92px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ ANIMATION', w / 2, h / 2 + 4); }) }));
  marca.rotation.x = -Math.PI / 2; marca.position.set(0, 0.039, D - 0.05 - 0.045); tampa.add(marca);
  const puxador = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.012, 0.02, 2, 0.005), cinza); puxador.position.set(0, 0.02, D - 0.05 + 0.006); tampa.add(puxador);
  // cuba de inox e rotor basculante
  const cuba = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.18, 0.2, 48, 1, true), inox); cuba.material = inox.clone(); cuba.material.side = THREE.BackSide; cuba.position.set(0, H + 0.012 - 0.1, 0.025); g.add(cuba);
  const fundoC = new THREE.Mesh(new THREE.CircleGeometry(0.18, 48), inox); fundoC.rotation.x = -Math.PI / 2; fundoC.position.set(0, H + 0.012 - 0.2, 0.025); g.add(fundoC);
  const borda = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.008, 10, 48), cinza); borda.rotation.x = Math.PI / 2; borda.position.set(0, H + 0.01, 0.025); g.add(borda);
  const topoAro = new THREE.Mesh(new THREE.RingGeometry(0.19, 0.215, 48), branco); topoAro.rotation.x = -Math.PI / 2; topoAro.position.set(0, H + 0.0125, 0.025); g.add(topoAro);
  const rotor = new THREE.Group(); rotor.position.set(0, H + 0.012 - 0.07, 0.025); g.add(rotor);
  const cuboR = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.05, 32), inox); rotor.add(cuboR);
  const tampinha = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.02, 6), azul); tampinha.position.y = 0.033; rotor.add(tampinha);
  const cacambas = [], tubos = [];
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2;
    const braco = new THREE.Group(); braco.rotation.y = a; rotor.add(braco);
    const haste = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.02, 0.03, 2, 0.006), inox); haste.position.x = 0.07; braco.add(haste);
    for (const z of [-0.042, 0.042]) { const garfo = new THREE.Mesh(new RoundedBoxGeometry(0.03, 0.018, 0.008, 2, 0.003), inox); garfo.position.set(0.12, 0, z); braco.add(garfo); }
    const pivo = new THREE.Group(); pivo.position.set(0.125, 0.0, 0); braco.add(pivo);   // gira em torno de z: o fundo da caçamba vai para fora (+x)
    const cac = new THREE.Group(); pivo.add(cac);
    const balde = new THREE.Mesh(new RoundedBoxGeometry(0.052, 0.085, 0.076, 3, 0.01), new THREE.MeshStandardMaterial({ color: 0x2e6fbf, roughness: 0.35, metalness: 0.3 })); balde.position.y = -0.03; cac.add(balde);
    const grade = new THREE.Mesh(new RoundedBoxGeometry(0.054, 0.006, 0.078, 2, 0.003), inox); grade.position.y = 0.014; cac.add(grade);
    const ocupado = [];
    for (let k = 0; k < 6; k++) {
      const tb = tuboColeta(); tb.grupo.scale.setScalar(0.92); tb.grupo.position.set(((k % 2) - 0.5) * 0.024, -0.062, (Math.floor(k / 2) - 1) * 0.024); cac.add(tb.grupo);
      tubos.push({ ...tb, cac: i, k }); ocupado.push(tb);
    }
    cacambas.push({ pivo, cac, ocupado });
  }
  g.traverse(o => { if (o.isMesh && o !== janela) { o.castShadow = true; o.receiveShadow = true; } });
  return {
    grupo: g, tampa, dobradica, rotor, cacambas, tubos, botoes, painel, visor, W, H, D,
    /** abre 0..1 (tampa fechada → aberta 100°); ang do rotor; bascula 0..1 */
    pose({ abre = 0, ang = 0, bascula = 0, sep = 0, tremor = 0, t = 0 } = {}) {
      dobradica.rotation.x = -abre * 1.75;
      rotor.rotation.y = ang;
      for (const c of cacambas) c.pivo.rotation.z = bascula * 1.5;
      for (const tb of tubos) tb.set(sep, ang * 0.2);
      corpo.position.x = Math.sin(t * 61) * 0.0018 * tremor; corpo.position.z = Math.cos(t * 53) * 0.0012 * tremor;
      [faixa, painel, dobradica, pes].forEach(o => { o.userData.x0 ??= o.position.x; o.position.x = o.userData.x0 + corpo.position.x; });
    },
    visorTex: visorTex.t,
  };
}
