// Cenários das dicas (metros): lavanderia com máquina de lavar de abertura frontal (visor "60 °C" HRYZ, tambor girando com a fronha),
// zíper da capa antiácaro, varal ao sol.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex, normalDeAltura } from './motor.js';
import { mulberry32, clamp, lerp } from './util.js';
import { criarTravesseiro, texRugas, texPano, AZUL } from './quarto.js';

const mat = (cor, r = 0.5, m = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: r, metalness: m, ...extra });
const FONTE = '"DejaVu Sans", Arial, sans-serif';

function texAzulejo(cor = '#eef2f4', junta = '#c9d0d4', n = 6) {
  return canvasTex(512, 512, g => {
    g.fillStyle = junta; g.fillRect(0, 0, 512, 512); const s = 512 / n, R = mulberry32(3);
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = 0.97 + R() * 0.03; g.fillStyle = cor; g.globalAlpha = v; g.fillRect(i * s + 3, j * s + 3, s - 6, s - 6); g.globalAlpha = 1; const gr = g.createLinearGradient(i * s, j * s, i * s + s, j * s + s); gr.addColorStop(0, 'rgba(255,255,255,0.25)'); gr.addColorStop(1, 'rgba(0,0,0,0.04)'); g.fillStyle = gr; g.fillRect(i * s + 3, j * s + 3, s - 6, s - 6); }
  }, { repete: true });
}

// ------------------------------------------------------------------------------------------------ lavanderia
export function construirLavanderia(pai) {
  const G = new THREE.Group(); G.name = 'lavanderia'; pai.add(G);
  const az = texAzulejo('#cfdde6', '#9fb2bf'); az.repeat.set(4, 3);
  const parede = new THREE.Mesh(new THREE.PlaneGeometry(4, 3), new THREE.MeshStandardMaterial({ map: az, roughness: 0.25 })); parede.position.set(0, 1.5, -0.4); parede.receiveShadow = true; G.add(parede);
  const pz = texAzulejo('#d9d4cc', '#9c968c', 4); pz.repeat.set(6, 6);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshStandardMaterial({ map: pz, roughness: 0.4 })); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; G.add(chao);
  // máquina: 60 x 85 x 58 cm
  const MW = 0.6, MH = 0.85, MD = 0.58, cx = 0, cz = -0.4 + MD / 2 + 0.02;
  const branco = mat(0xf6f6f4, 0.28);
  const fr = cz + MD / 2;
  // caixa com a frente furada: fundo, laterais, tampa, rodapé e a frente (placa com furo redondo da porta)
  const peca = (w, h, dd, x, y, z) => { const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, dd, 3, Math.min(0.012, w / 3, h / 3, dd / 3)), branco); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; G.add(m); };
  peca(MW, MH, MD - 0.47, cx, MH / 2, cz - 0.235);
  peca(0.025, MH, MD, cx - MW / 2 + 0.0125, MH / 2, cz); peca(0.025, MH, MD, cx + MW / 2 - 0.0125, MH / 2, cz);
  peca(MW, 0.03, MD, cx, MH - 0.015, cz);
  const fFrente = new THREE.Shape(); fFrente.moveTo(-MW / 2, 0); fFrente.lineTo(MW / 2, 0); fFrente.lineTo(MW / 2, MH); fFrente.lineTo(-MW / 2, MH); fFrente.lineTo(-MW / 2, 0);
  const furoP = new THREE.Path(); furoP.absarc(0, 0.43, 0.178, 0, Math.PI * 2, true); fFrente.holes.push(furoP);
  const frente = new THREE.Mesh(new THREE.ExtrudeGeometry(fFrente, { depth: 0.02, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.004, bevelSegments: 2, curveSegments: 64 }), branco);
  frente.position.set(cx, 0, fr - 0.022); frente.castShadow = frente.receiveShadow = true; G.add(frente);
  const gaxeta = new THREE.Mesh(new THREE.CylinderGeometry(0.178, 0.185, 0.06, 64, 1, true), mat(0x3a3f45, 0.6)); gaxeta.rotation.x = Math.PI / 2; gaxeta.position.set(cx, 0.43, fr - 0.04); G.add(gaxeta);
  // painel com visor (60 °C) e marca
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 192; const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const painel = new THREE.Mesh(new THREE.PlaneGeometry(MW * 0.96, 0.115), new THREE.MeshStandardMaterial({ map: tex, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.35, roughness: 0.3 }));
  painel.position.set(cx, MH - 0.075, fr + 0.001); G.add(painel);
  const botao = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.032, 0.025, 40), mat(0xd9dcdf, 0.25, 0.8)); botao.rotation.x = Math.PI / 2; botao.position.set(cx - 0.2, MH - 0.075, fr + 0.012); G.add(botao);
  let ult = '';
  const visor = (temp, giro, k) => {
    const s = temp + '|' + giro + '|' + (k > 0.5 ? 1 : 0); if (s === ult) return; ult = s;
    g.fillStyle = '#e9ebec'; g.fillRect(0, 0, 1024, 192);
    g.fillStyle = '#20262b'; g.textAlign = 'left'; g.font = `900 64px ${FONTE}`; g.fillText('HRYZ', 600 - 20, 90); g.font = `700 24px ${FONTE}`; g.fillText('ANIMATION', 600 - 18, 124);
    g.fillStyle = '#0c1a24'; g.fillRect(250, 30, 300, 132);
    g.fillStyle = '#5fd0ff'; g.textAlign = 'right'; g.font = `700 92px "DejaVu Sans Mono", monospace`; g.fillText(String(temp), 470, 132);
    g.font = `700 40px ${FONTE}`; g.fillText('°C', 535, 90);
    g.font = `700 24px ${FONTE}`; g.fillText(giro + ' rpm', 535, 150);
    for (let i = 0; i < 5; i++) { g.fillStyle = i === 2 ? (k > 0.5 ? '#ff7a2e' : '#7a3a20') : '#9aa4ab'; g.beginPath(); g.arc(800 + i * 42, 96, 12, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = '#3a4248'; g.font = `600 18px ${FONTE}`; g.textAlign = 'center'; ['20°', '40°', '60°', '90°', 'ECO'].forEach((t, i) => g.fillText(t, 800 + i * 42, 140));
    tex.needsUpdate = true;
  };
  visor(60, 800, 1);
  // porta: aro, vidro e tambor
  const yD = 0.43, rD = 0.175;
  const aro = new THREE.Mesh(new THREE.TorusGeometry(rD + 0.025, 0.028, 20, 80), mat(0xdfe3e6, 0.2, 0.6)); aro.position.set(cx, yD, fr + 0.02); aro.castShadow = true; G.add(aro);
  const aroInt = new THREE.Mesh(new THREE.TorusGeometry(rD, 0.012, 12, 80), mat(0x2b3036, 0.4, 0.3)); aroInt.position.set(cx, yD, fr + 0.025); G.add(aroInt);
  const vidro = new THREE.Mesh(new THREE.SphereGeometry(rD * 1.6, 48, 16, 0, Math.PI * 2, 0, 0.66), new THREE.MeshPhysicalMaterial({ color: 0xdfe9f0, roughness: 0.02, metalness: 0, transparent: true, opacity: 0.07, side: THREE.FrontSide, depthWrite: false }));
  vidro.rotation.x = Math.PI / 2; vidro.position.set(cx, yD, fr - rD * 1.6 * Math.cos(0.66) + 0.03); vidro.renderOrder = 5; G.add(vidro);
  const furos = canvasTex(256, 256, gg => { gg.fillStyle = '#c9cdd1'; gg.fillRect(0, 0, 256, 256); gg.fillStyle = '#3a3e42'; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { gg.beginPath(); gg.arc(16 + i * 32 + (j % 2) * 16, 16 + j * 32, 5, 0, Math.PI * 2); gg.fill(); } }, { repete: true });
  furos.repeat.set(10, 3);
  const tambor = new THREE.Mesh(new THREE.CylinderGeometry(rD * 0.98, rD * 0.98, 0.40, 48, 1, true), new THREE.MeshStandardMaterial({ map: furos, roughness: 0.3, metalness: 0.9, side: THREE.BackSide }));
  tambor.rotation.x = Math.PI / 2; tambor.position.set(cx, yD, fr - 0.27); G.add(tambor);
  const fundoT = new THREE.Mesh(new THREE.CircleGeometry(rD * 0.98, 48), mat(0x7d838a, 0.35, 0.9)); fundoT.position.set(cx, yD, fr - 0.465); G.add(fundoT);
  // roupa (fronha e lençol azul) girando: bolos de pano
  const pano = new THREE.MeshStandardMaterial({ map: texPano(AZUL, 4), normalMap: texRugas(4, 60, 1.6), normalScale: new THREE.Vector2(1.4, 1.4), roughness: 0.9 });
  const roupas = [];
  for (let k = 0; k < 3; k++) {
    const gg = new THREE.SphereGeometry(0.075 + k * 0.01, 72, 48); const p = gg.attributes.position, R = mulberry32(k + 3);
    const f = [R() * 6, R() * 6, R() * 6];
    for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i); const n = 1 + 0.2 * Math.sin(v.x * 34 + f[0]) * Math.sin(v.y * 31 + f[1]) + 0.12 * Math.sin(v.z * 47 + f[2]) + 0.05 * Math.sin(v.x * 90 + v.y * 70 + f[2]); v.multiplyScalar(n); v.z *= 0.7; p.setXYZ(i, v.x, v.y, v.z); }
    gg.computeVertexNormals(); const m = new THREE.Mesh(gg, k === 2 ? new THREE.MeshStandardMaterial({ map: texPano(0xf2f2ee, 7), normalMap: pano.normalMap, roughness: 0.9 }) : pano); m.castShadow = true; G.add(m); roupas.push(m);
  }
  // água com espuma no fundo do tambor: segmento de círculo (corda reta = linha d'água) + bolhas de espuma na linha
  const yAg = -rD * 0.45, aAg = Math.acos(yAg / -rD);
  const fAg = new THREE.Shape(); fAg.moveTo(-Math.sin(aAg) * rD, yAg); fAg.absarc(0, 0, rD, Math.PI * 1.5 - aAg, Math.PI * 1.5 + aAg, false); fAg.lineTo(-Math.sin(aAg) * rD, yAg);
  const agua = new THREE.Mesh(new THREE.ShapeGeometry(fAg, 48), new THREE.MeshPhysicalMaterial({ color: 0x9fc3d8, roughness: 0.08, transparent: true, opacity: 0.5, depthWrite: false }));
  agua.position.set(cx, yD, fr - 0.06); G.add(agua);
  const espuma = new THREE.Group(); { const Rb = mulberry32(21), mb = new THREE.MeshStandardMaterial({ color: 0xf4f8fb, roughness: 0.35, transparent: true, opacity: 0.85 });
    for (let i = 0; i < 140; i++) { const x = (Rb() * 2 - 1) * Math.sin(aAg) * rD * 0.97, r = 0.003 + Rb() ** 2 * 0.009; const b = new THREE.Mesh(new THREE.SphereGeometry(r, 12, 8), mb); b.position.set(x, yAg + (Rb() - 0.3) * 0.012, -Rb() * 0.05); espuma.add(b); } }
  espuma.position.set(cx, yD, fr - 0.06); G.add(espuma);
  // luz de dia
  const sol = new THREE.DirectionalLight(0xfff1de, 1.5); sol.position.set(-2, 3, 2.5); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -1.5, right: 1.5, top: 1.5, bottom: -1.5 }); sol.shadow.bias = -0.0005; sol.shadow.radius = 6;
  const hemi = new THREE.HemisphereLight(0xe6f0ff, 0xb0a898, 0.4);
  G.add(sol, hemi);
  G.traverse(o => { if (o.isMesh && o.material.envMapIntensity !== undefined) o.material.envMapIntensity = 0.35; });
  return {
    g: G, yD, fr, cx,
    atualizar(t) {
      const w = t * 4.2;                                                                 // tambor girando
      tambor.rotation.y = w;
      roupas.forEach((m, k) => {                                                         // a roupa sobe com o tambor e cai (vai e volta)
        const a = -Math.PI / 2 + 1.25 * Math.sin(t * 2.6 + k * 2.1) + (k - 1) * 0.5, r = rD * 0.62;
        m.position.set(cx + Math.cos(a) * r, yD + Math.sin(a) * r, fr - 0.13 - k * 0.07); m.rotation.set(t * 1.7 + k, t * 2.3 + k * 2, t * 1.1);
      });
      espuma.rotation.z = Math.sin(t * 2) * 0.04; agua.rotation.z = Math.sin(t * 2 + 1) * 0.04;
      visor(60, 800, (t * 1.2) % 1);
    },
  };
}

// ------------------------------------------------------------------------------------------------ zíper da capa antiácaro
/** fecha de x = -L/2 a x = xs; os dentes ficam ao longo de uma curva (borda do travesseiro) dada por borda(x) → [z, y] */
export function criarZiper(borda, L = 0.62) {
  const G = new THREE.Group(); G.name = 'ziper';
  const N = 200, dente = new THREE.BoxGeometry(0.0045, 0.0028, 0.0055);
  const metal = mat(0xc9ced3, 0.32, 0.55);
  const cimaD = new THREE.InstancedMesh(dente, metal, N), baixoD = new THREE.InstancedMesh(dente, metal, N);
  const fita = mat(0x24406e, 0.8);
  const fitaC = new THREE.InstancedMesh(new THREE.BoxGeometry(L / N * 1.02, 0.0006, 0.011), fita, N), fitaB = new THREE.InstancedMesh(new THREE.BoxGeometry(L / N * 1.02, 0.0006, 0.011), fita, N);
  for (const m of [cimaD, baixoD, fitaC, fitaB]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; G.add(m); }
  const cursor = new THREE.Group();
  const corpoC = new THREE.Mesh(new RoundedBoxGeometry(0.022, 0.009, 0.016, 3, 0.003), mat(0xc9ced4, 0.28, 0.35)); cursor.add(corpoC);
  const puxador = new THREE.Mesh(new RoundedBoxGeometry(0.03, 0.003, 0.011, 2, 0.0013), mat(0xd6dbe0, 0.28, 0.35)); puxador.position.set(0.016, 0.006, 0.004); puxador.rotation.z = -0.25; cursor.add(puxador);
  const furo = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.004, 0.005), mat(0x2a2e33, 0.5, 0.5)); furo.position.set(0.024, 0.0076, 0.004); furo.rotation.z = -0.25; cursor.add(furo);
  cursor.traverse(o => { if (o.isMesh) o.castShadow = true; });
  G.add(cursor);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(1, 1, 1), P = new THREE.Vector3();
  return {
    grupo: G, cursor,
    fechar(xs) {
      for (let i = 0; i < N; i++) {
        const x = -L / 2 + (i + 0.5) / N * L, [z, y] = borda(x), fechado = x < xs;
        const ab = fechado ? 0 : clamp((x - xs) / 0.05) * 0.009 + 0.004;                  // a abertura cresce depois do cursor
        const lado = i % 2 ? 1 : -1;
        E.set(0, 0, 0); Q.setFromEuler(E);
        M.compose(P.set(x, y + 0.0012 + ab * 0.4, z + (fechado ? lado * 0.0012 : 0.0016) + ab), Q, S); cimaD.setMatrixAt(i, M);
        M.compose(P.set(x, y + 0.0012 + ab * 0.4, z + (fechado ? -lado * 0.0012 : -0.0016) - ab), Q, S); baixoD.setMatrixAt(i, M);
        M.compose(P.set(x, y + 0.0004, z + 0.0068 + ab), Q, S); fitaC.setMatrixAt(i, M);
        M.compose(P.set(x, y + 0.0004, z - 0.0068 - ab), Q, S); fitaB.setMatrixAt(i, M);
      }
      for (const m of [cimaD, baixoD, fitaC, fitaB]) m.instanceMatrix.needsUpdate = true;
      const [z, y] = borda(xs); cursor.position.set(xs, y + 0.004, z);
    },
  };
}

// ------------------------------------------------------------------------------------------------ varal ao sol
function texGrama() {
  const R = mulberry32(8);
  return canvasTex(512, 512, g => {
    g.fillStyle = '#5e8a3c'; g.fillRect(0, 0, 512, 512);
    for (let k = 0; k < 9000; k++) { const x = R() * 512, y = R() * 512; g.strokeStyle = `rgba(${R() < 0.5 ? '120,170,70' : '40,70,25'},${0.3 + R() * 0.4})`; g.lineWidth = 1 + R(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - 0.5) * 6, y - 6 - R() * 10); g.stroke(); }
  }, { repete: true });
}
export function construirVaral(pai) {
  const G = new THREE.Group(); G.name = 'varal'; pai.add(G);
  // céu (domo com degradê e sol)
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(60, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uSol: { value: new THREE.Vector3(0.45, 0.62, -0.64).normalize() } },
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 uSol; varying vec3 vD; void main(){ float h = clamp(vD.y, 0.0, 1.0); vec3 c = mix(vec3(0.78,0.88,0.97), vec3(0.30,0.56,0.90), pow(h, 0.6)); float s = max(dot(vD, uSol), 0.0); c += vec3(1.0,0.95,0.8) * (pow(s, 600.0) * 8.0 + pow(s, 12.0) * 0.35); gl_FragColor = vec4(c, 1.0); }',
  }));
  G.add(ceu);
  const gr = texGrama(); gr.repeat.set(30, 30);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: gr, roughness: 0.95 })); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; G.add(chao);
  // muro e casa ao fundo
  const muro = new THREE.Mesh(new THREE.BoxGeometry(14, 1.9, 0.2), mat(0xe9dfcf, 0.9)); muro.position.set(0, 0.95, -4); muro.receiveShadow = true; G.add(muro);
  const casa = new THREE.Mesh(new THREE.BoxGeometry(6, 3.2, 4), mat(0xf1e6d2, 0.9)); casa.position.set(-4.5, 1.6, -7); G.add(casa);
  const telhado = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 3.6, 1.4, 4, 1), mat(0xa4532f, 0.8)); telhado.rotation.y = Math.PI / 4; telhado.position.set(-4.5, 3.9, -7); telhado.scale.set(1.15, 1, 0.8); G.add(telhado);
  for (let k = 0; k < 5; k++) { const arv = new THREE.Mesh(new THREE.IcosahedronGeometry(1.1 + k * 0.1, 2), mat(0x3f6a2c, 0.9)); arv.position.set(2 + k * 1.6, 2.4 + (k % 2) * 0.4, -5.5 - (k % 3)); G.add(arv); }
  // postes e corda
  const madeira = mat(0x8a6a48, 0.8);
  for (const x of [-1.6, 1.6]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.045, 1.9, 16), madeira); p.position.set(x, 0.95, 0); p.castShadow = true; G.add(p); }
  const corda = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(-1.6, 1.82, 0), new THREE.Vector3(0, 1.74, 0), new THREE.Vector3(1.6, 1.82, 0)]), 64, 0.004, 8, false), mat(0xeeeeea, 0.7)); corda.castShadow = true; G.add(corda);
  // travesseiro pendurado (em pé, preso pela borda de cima com 2 prendedores)
  const trav = criarTravesseiro({ sem: 15 }); trav.grupo.rotation.set(Math.PI / 2, 0, 0); trav.grupo.position.set(0, 1.75 - 0.22, 0.0); G.add(trav.grupo);
  for (const x of [-0.24, 0.24]) {
    const pr = new THREE.Group();
    const a = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.075, 0.012), mat(0xc9a679, 0.7)); a.position.z = 0.008; const b = a.clone(); b.position.z = -0.008; const mola = new THREE.Mesh(new THREE.TorusGeometry(0.008, 0.0015, 6, 16), mat(0xcfd4d8, 0.3, 1)); mola.rotation.y = Math.PI / 2;
    pr.add(a, b, mola); pr.position.set(x, 1.75 - 0.01, 0); pr.traverse(o => { if (o.isMesh) o.castShadow = true; }); G.add(pr);
  }
  const sol = new THREE.DirectionalLight(0xfff0d8, 3.2); sol.position.set(4.5, 6.2, -6.4); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 1, far: 20 }); sol.shadow.bias = -0.0005;
  const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x6a7a40, 0.7);
  G.add(sol, hemi);
  return { g: G, trav, sol };
}
