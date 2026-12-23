// Salina à beira-mar: céu de sol a pino, chão de crosta de sal, montes de sal grosso que cintilam, tanques rasos espelhando o céu,
// diques de terra entre os tanques e o mar ao fundo (criarAgua do kit da cidade). Também a pá de mão, o pote rotulado e os cristais.
// Eixos: o mar fica em −z (atrás do cientista quando a câmera olha para −z); o sol vem de cima, um pouco de −z (contraluz nos cristais).
import * as THREE from 'three';
import { criarAgua, UT } from '../../biblioteca3d/cidade/detalhe.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const SOL = V(0.15, 0.82, -0.55).normalize();
export const SOL_DIA = SOL.clone(), SOL_POR = V(-0.32, 0.1, -0.94).normalize();
export const POR = { value: 0 };
export { UT };

// ruído em GLSL (valor 3D) usado pelo chão e pelos montes
const RUIDO = `
float h3(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float rn(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p){ float a = 0.5, s = 0.0; for (int k = 0; k < 4; k++) { s += a * rn(p); p *= 2.03; a *= 0.5; } return s; }`;

/** céu: gradiente azul, halo e disco do sol; embaixo do horizonte, mar escuro (é o que o visor da máscara reflete) */
function materialCeu(baixo = true) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uSol: { value: SOL }, uBaixo: { value: baixo ? 1 : 0 }, uPor: POR },
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_Position = p.xyww; }',
    fragmentShader: `uniform vec3 uSol; uniform float uBaixo; uniform float uPor; varying vec3 vD;
      void main(){ vec3 d = normalize(vD); float h = d.y;
        vec3 topo = vec3(0.16, 0.42, 0.86), hor = vec3(0.70, 0.86, 0.98);
        vec3 c = mix(hor, topo, pow(clamp(h, 0.0, 1.0), 0.55));
        vec3 topoP = vec3(0.22, 0.25, 0.48), horP = vec3(1.0, 0.56, 0.26);
        vec3 cp = mix(horP, topoP, pow(clamp(h, 0.0, 1.0), 0.45)); cp = mix(cp, vec3(0.98, 0.42, 0.36), smoothstep(0.25, 0.0, h) * (1.0 - smoothstep(0.0, 0.9, max(dot(d, uSol), 0.0))) * 0.4);
        c = mix(c, cp, uPor); hor = mix(hor, horP, uPor);
        float s = max(dot(d, uSol), 0.0); c += mix(vec3(1.0, 0.95, 0.85), vec3(1.0, 0.62, 0.3), uPor) * (pow(s, 12.0) * (0.35 + 0.6 * uPor) + pow(s, 900.0) * 30.0);
        if (h < 0.0) { vec3 mar = mix(mix(vec3(0.05, 0.36, 0.48), vec3(0.45, 0.28, 0.25), uPor), vec3(0.02, 0.16, 0.26), clamp(-h * 4.0, 0.0, 1.0));
          vec3 chao = vec3(0.80, 0.66, 0.46); c = mix(mix(hor, mar, smoothstep(0.0, 0.02, -h)), chao, uBaixo * smoothstep(0.08, 0.3, -h)); }
        gl_FragColor = vec4(c, 1.0); }`,
  });
}

/** material de sal: branco com leve creme, grãos pelo ruído e brilhos (cintilação) que dependem do ângulo de visão */
export function materialSal({ escala = 18, brilho = 1, cor = 0xe4ddd0 } = {}) {
  const m = new THREE.MeshStandardMaterial({ color: cor, roughness: 0.62, metalness: 0 });
  // (o sal fica um pouco abaixo do branco puro para não estourar ao sol)
  m.onBeforeCompile = sh => {
    sh.uniforms.uSol = { value: SOL }; sh.uniforms.uEsc = { value: escala }; sh.uniforms.uBrilho = { value: brilho };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; uniform vec3 uSol; uniform float uEsc, uBrilho;' + RUIDO)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float g = fbm(vWP * uEsc), g2 = rn(vWP * uEsc * 6.0);
        float cr = smoothstep(0.35, 0.05, abs(rn(vWP * uEsc * 3.0) - 0.5)); diffuseColor.rgb *= 0.80 + 0.22 * g + 0.10 * g2 - 0.10 * cr;
        diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.0, 0.95, 0.86), smoothstep(0.5, 0.8, fbm(vWP * 0.7)));
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.80, 0.68, 0.50), smoothstep(0.12, 0.0, vWP.y) * (0.55 + 0.35 * rn(vWP * 30.0)));   // pé do monte sujo de areia`)
      .replace('#include <emissivevector_fragment>', `#include <emissivevector_fragment>
        { vec3 vd = normalize(cameraPosition - vWP); vec3 cel = floor(vWP * uEsc * 9.0);
          float semente = h3(cel); vec3 nrm = normalize(vec3(h3(cel + 1.3), h3(cel + 7.1), h3(cel + 3.7)) * 2.0 - 1.0);
          float esp = pow(max(dot(reflect(-uSol, nrm), vd), 0.0), 30.0) * step(0.8, semente);
          totalEmissiveRadiance += vec3(1.0, 0.98, 0.94) * esp * 6.0 * uBrilho; }`);
  };
  return m;
}

/** areia de praia: dourada/bege com manchas mais claras (seca) e mais escuras (úmida, perto da água), grãos e marcas de vento */
export function materialAreia() {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.92, metalness: 0 });
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;' + RUIDO)
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec3 seca = vec3(0.74, 0.55, 0.32), dourada = vec3(0.64, 0.44, 0.23), umida = vec3(0.40, 0.29, 0.18), clara = vec3(0.84, 0.70, 0.48);
        float m1 = fbm(vWP * 0.35), m2 = fbm(vWP * 1.7 + 4.0), g = rn(vWP * 140.0), g2 = rn(vWP * 37.0);
        float onda = sin(vWP.x * 2.3 + vWP.z * 9.0 + m2 * 4.0) * 0.5 + 0.5;            // marcas do vento na areia
        vec3 c = mix(dourada, seca, smoothstep(0.35, 0.65, m1));
        c = mix(c, clara, smoothstep(0.6, 0.85, m2) * 0.6);
        float molhado = smoothstep(-14.0, -22.0, vWP.z) + smoothstep(0.62, 0.8, fbm(vWP * 0.12 + 9.0)) * 0.5;   // perto dos tanques e do mar
        c = mix(c, umida, clamp(molhado, 0.0, 0.85));
        c *= 0.9 + 0.12 * onda * (1.0 - molhado) + 0.1 * (g - 0.5) + 0.06 * (g2 - 0.5);
        float concha = step(0.985, rn(vWP * 22.0)); c = mix(c, vec3(0.95, 0.9, 0.82), concha * 0.7);   // pedacinhos de concha
        diffuseColor.rgb = c;`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(0.95, 0.55, clamp(smoothstep(-14.0, -22.0, vWP.z), 0.0, 1.0));');
  };
  return m;
}

/** monte de sal: cone com o topo arredondado e o pé deformado por ruído (feito em JS: a sombra fica certa) */
function monte(raio, altura, semente) {
  const g = new THREE.CylinderGeometry(0.02, raio, altura, 72, 24, false); g.translate(0, altura / 2, 0);
  const p = g.attributes.position, v = V();
  const n3 = (x, y, z) => Math.sin(x * 3.1 + semente) * Math.cos(z * 2.7 - semente * 1.7) * 0.5 + Math.sin((x + z) * 7.3 + y * 5.1 + semente * 3) * 0.25 + Math.sin(x * 17.0 - z * 13.0 + semente) * 0.08;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); const k = v.y / altura, r = Math.hypot(v.x, v.z);
    const yy = altura * (1 - Math.pow(1 - k, 1.0)) * (1 - 0.18 * k * k);            // topo levemente arredondado
    const d = 1 + 0.12 * n3(v.x / raio, k, v.z / raio) * (1 - k * 0.6);
    if (r > 1e-4) { v.x *= d; v.z *= d; }
    v.y = yy + 0.04 * altura * n3(v.z, 0, v.x);
    p.setXYZ(i, v.x, Math.max(0, v.y), v.z);
  }
  g.computeVertexNormals(); return g;
}

/** salina inteira. Devolve { grupo, ceuEnv(renderer) } */
export function criarSalina() {
  const g = new THREE.Group(); g.name = 'salina';
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), materialCeu(false)); ceu.renderOrder = -10; ceu.frustumCulled = false; g.add(ceu);
  // chão: crosta de sal (perto) que vira terra úmida nos diques
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(220, 220, 1, 1), materialAreia()); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; g.add(chao);
  const salM = materialSal({ escala: 22, brilho: 1.2 });
  // montes de sal: um grande perto (onde ele pega o sal) e uma fileira atrás
  const MONTES = [[0, 0, 1.6, 1.15, 1], [-3.4, -2.2, 1.9, 1.4, 2], [3.8, -3.0, 2.1, 1.6, 3], [-7.5, -6.5, 2.4, 1.9, 4], [8.0, -7.2, 2.6, 2.0, 5], [0.8, -9.5, 2.8, 2.1, 6], [-12, -12, 3, 2.3, 7], [13, -13, 3, 2.4, 8]];
  const montes = MONTES.map(([x, z, r, h, s]) => { const m = new THREE.Mesh(monte(r, h, s), salM); m.position.set(x, 0, z); m.castShadow = m.receiveShadow = true; g.add(m); return m; });
  // tanques rasos (espelho d'água rosado-claro) com diques de terra
  const tanqueM = new THREE.MeshStandardMaterial({ color: 0xe6c9c4, roughness: 0.04, metalness: 0.5 });
  const diqueM = new THREE.MeshStandardMaterial({ color: 0x8f7354, roughness: 0.95 });
  for (let i = -3; i <= 3; i++) for (let j = 0; j < 3; j++) {
    const x = i * 9.5, z = -18 - j * 9.5, t = new THREE.Mesh(new THREE.PlaneGeometry(8.6, 8.6), tanqueM); t.rotation.x = -Math.PI / 2; t.position.set(x, 0.02, z); t.receiveShadow = true; g.add(t);
    const d1 = new THREE.Mesh(new THREE.BoxGeometry(9.5, 0.18, 0.7), diqueM); d1.position.set(x, 0.09, z + 4.75); d1.receiveShadow = true; g.add(d1);
    const d2 = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.18, 9.5), diqueM); d2.position.set(x + 4.75, 0.09, z); d2.receiveShadow = true; g.add(d2);
  }
  // mar ao fundo
  const mar = criarAgua({ largura: 900, comprimento: 500, y: 0.01, centro: [0, -300], cor: '#0b5878', corRasa: '#48b6bf', onda: 0.35, vento: [0.3, 1] }); g.add(mar);
  // luz do sol e do céu
  const sol = new THREE.DirectionalLight(0xfff0d8, 2.6); sol.position.copy(SOL).multiplyScalar(30); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 70 }); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  g.add(sol, sol.target);
  const hemi = new THREE.HemisphereLight(0xa9cdf5, 0xa8814f, 0.8); g.add(hemi);
  return {
    grupo: g, sol, montes, monteGrande: montes[0],
    /** muda a hora: 0 = sol a pino, 1 = pôr do sol */
    hora(k) { POR.value = k; SOL.copy(SOL_DIA).lerp(SOL_POR, k).normalize(); sol.color.setRGB(1, 0.94 - 0.34 * k, 0.85 - 0.55 * k); sol.intensity = 2.6 - 0.6 * k; hemi.color.setRGB(0.66 + 0.3 * k, 0.8 - 0.25 * k, 0.96 - 0.4 * k); hemi.intensity = 0.8 - 0.25 * k; },
    /** ambiente para reflexos (céu + mar embaixo do horizonte) */
    ambiente(renderer) { const sc = new THREE.Scene(); sc.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 24), materialCeu(false))); const pm = new THREE.PMREMGenerator(renderer); const t = pm.fromScene(sc, 0.0).texture; pm.dispose(); return t; },
    /** sombra segue a câmera (caixa pequena = sombra nítida perto) */
    sombraEm(p) { sol.target.position.copy(p); sol.position.copy(p).addScaledVector(SOL, 30); sol.target.updateMatrixWorld(); },
  };
}

/** altura do monte grande (raio, altura) num ponto x,z: serve para pousar a pá e as mãos na superfície */
export function alturaMonte(x, z, raio = 1.6, altura = 1.15) { const r = Math.hypot(x, z) / raio; return r >= 1 ? 0 : altura * (1 - r) * (1 - 0.18 * (1 - r) * (1 - r)); }

// ------------------------------------------------------------------------------------------------ pá de mão (concha de metal + cabo)
const inox = new THREE.MeshStandardMaterial({ color: 0xd8dde2, roughness: 0.22, metalness: 1.0 });
const caboM = new THREE.MeshStandardMaterial({ color: 0x1d4f9a, roughness: 0.45 });
/** pá de mão: cabo ao longo de +y a partir da origem (a mão segura o cabo), concha em +y além do cabo, abertura para +z */
export function criarPa() {
  const g = new THREE.Group(); g.name = 'pa';
  const cabo = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.018, 0.13, 20), caboM); cabo.position.y = 0.0; g.add(cabo);
  const anel = new THREE.Mesh(new THREE.CylinderGeometry(0.019, 0.019, 0.012, 20), inox); anel.position.y = 0.07; g.add(anel);
  // concha: meio cilindro afinando na ponta
  const L = 0.17, R = 0.045, seg = 24, len = 16, pos = [], idx = [];
  for (let j = 0; j <= len; j++) { const v = j / len, y = 0.076 + v * L, r = R * (0.75 + 0.25 * Math.sin(Math.min(1, v * 1.6) * Math.PI / 2)) * (1 - 0.35 * Math.pow(v, 3));
    for (let i = 0; i <= seg; i++) { const a = Math.PI * (i / seg); pos.push(Math.cos(a) * r, y, -Math.sin(a) * r * 0.75 + r * 0.15 * (1 - v)); } }
  for (let j = 0; j < len; j++) for (let i = 0; i < seg; i++) { const a = j * (seg + 1) + i, b = a + seg + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const cg = new THREE.BufferGeometry(); cg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); cg.setIndex(idx); cg.computeVertexNormals();
  const concha = new THREE.Mesh(cg, new THREE.MeshStandardMaterial({ color: 0xc9ccd0, roughness: 0.42, metalness: 0.55, side: THREE.DoubleSide, envMapIntensity: 0.6 })); g.add(concha);
  // sal dentro da concha
  const carga = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), materialSal({ escala: 120, brilho: 1.4 }));
  carga.scale.set(R * 0.85, R * 0.55, R * 0.62); carga.rotation.x = Math.PI / 2; carga.position.set(0, 0.076 + L * 0.42, -R * 0.35); carga.scale.y = L * 0.38; g.add(carga);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return { grupo: g, carga, ponta: V(0, 0.076 + L, -R * 0.2), boca: V(0, 0.076 + L * 0.95, -R * 0.1) };
}

// ------------------------------------------------------------------------------------------------ pote de vidro com rótulo
function texturaRotulo() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d');
  x.fillStyle = '#f6f3ea'; x.fillRect(0, 0, 1024, 512);
  x.fillStyle = '#2b6fd6'; x.fillRect(0, 0, 1024, 70); x.fillRect(0, 442, 1024, 70);
  x.strokeStyle = '#1d3d73'; x.lineWidth = 6; x.strokeRect(24, 92, 976, 328);
  x.fillStyle = '#12284d'; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.font = 'bold 150px Arial, Helvetica, sans-serif'; x.fillText('SAL GROSSO', 512, 205, 940);
  x.font = 'bold 84px Arial, Helvetica, sans-serif'; x.fillStyle = '#2b6fd6'; x.fillText('HRYZ ANIMATION', 512, 340, 900);
  x.fillStyle = '#ffffff'; x.font = 'bold 40px Arial, Helvetica, sans-serif'; x.fillText('◆   ◆   ◆', 512, 36);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
/** pote de vidro (boca aberta, sem tampa) com rótulo em volta; a frente do rótulo olha para +z. set(n) = nível do sal (0..1) */
export function criarPote() {
  const g = new THREE.Group(); g.name = 'pote';
  const R = 0.055, H = 0.14;
  const vidro = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.04, metalness: 0, transmission: 0, transparent: true, opacity: 0.22, clearcoat: 1, clearcoatRoughness: 0.03, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 1.6 });
  const corpo = new THREE.Mesh(new THREE.CylinderGeometry(R, R, H, 64, 1, true), vidro); corpo.position.y = H / 2; corpo.renderOrder = 5; g.add(corpo);
  const fundo = new THREE.Mesh(new THREE.CylinderGeometry(R, R * 0.97, 0.008, 64), vidro); fundo.position.y = 0.004; g.add(fundo);
  const bocal = new THREE.Mesh(new THREE.TorusGeometry(R * 0.93, 0.006, 12, 64), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.45, clearcoat: 1 })); bocal.rotation.x = Math.PI / 2; bocal.position.y = H + 0.002; g.add(bocal);
  const rosca = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.95, R * 0.97, 0.016, 64, 1, true), vidro); rosca.position.y = H - 0.01; g.add(rosca);
  // rótulo: faixa de 60% da volta, centrada na frente (+z)
  const arco = Math.PI * 0.78;
  const rot = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.004, R * 1.004, H * 0.5, 64, 1, true, -arco / 2, arco), new THREE.MeshStandardMaterial({ map: texturaRotulo(), roughness: 0.55 }));
  rot.position.y = H * 0.48; g.add(rot);
  // sal dentro: cilindro com o topo irregular
  const salM = materialSal({ escala: 160, brilho: 1.6 });
  const salG = new THREE.CylinderGeometry(R * 0.94, R * 0.94, 1, 48, 1); salG.translate(0, 0.5, 0);
  const sal = new THREE.Mesh(salG, salM); sal.position.y = 0.008; g.add(sal);
  const topoG = new THREE.CircleGeometry(R * 0.94, 48, 0, Math.PI * 2); topoG.rotateX(-Math.PI / 2);
  { const p = topoG.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z) / R; p.setY(i, 0.012 * (1 - r * r) + 0.003 * Math.sin(x * 300) * Math.cos(z * 260)); } topoG.computeVertexNormals(); }
  const topo = new THREE.Mesh(topoG, salM); g.add(topo);
  g.traverse(o => { if (o.isMesh && o !== corpo) o.castShadow = true; });
  const set = n => { const h = Math.max(0.0005, n * (H - 0.03)); sal.scale.y = h; topo.position.y = 0.008 + h; sal.visible = topo.visible = n > 0.004; };
  set(0.15);
  return { grupo: g, set, R, H };
}

// ------------------------------------------------------------------------------------------------ cristais (partículas)
/** N cristais de sal (pedrinhas irregulares) num InstancedMesh; posicione com pos(i, x, y, z, giro) */
export function criarCristais(N = 260) {
  const geo = new THREE.BoxGeometry(1.5, 1.1, 1.25);
  const mat = new THREE.MeshPhysicalMaterial({ color: 0xf4f2ee, roughness: 0.28, metalness: 0, clearcoat: 0.8, clearcoatRoughness: 0.1, emissive: 0x9aa4b0, emissiveIntensity: 0.12, envMapIntensity: 1.4 });
  const im = new THREE.InstancedMesh(geo, mat, N); im.castShadow = true; im.frustumCulled = false;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = V(), p = V();
  const tam = Array.from({ length: N }, (_, i) => 0.0022 + 0.0028 * ((Math.sin(i * 12.9898) * 43758.5453) % 1 + 1) % 1);
  return {
    malha: im, N, tam,
    pos(i, x, y, z, giro = 0, esc = 1) { e.set(giro * 1.3 + i, giro * 0.7 + i * 2.1, giro * 1.1); q.setFromEuler(e); const k = tam[i] * esc; s.set(k, k, k); p.set(x, y, z); m.compose(p, q, s); im.setMatrixAt(i, m); },
    esconder(i) { m.makeScale(0, 0, 0); im.setMatrixAt(i, m); },
    fim() { im.instanceMatrix.needsUpdate = true; },
  };
}
