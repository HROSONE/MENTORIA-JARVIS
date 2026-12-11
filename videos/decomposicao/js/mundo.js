// Mundo do Short "O que sobra de você": cemitério à noite, cova com o corte lateral da terra (vitrine de solo), caixão de mogno,
// retroescavadeira HRYZ ANIMATION baixando o caixão nas cintas, coroas de flores, lápides, ciprestes, lua, névoa e chuva.
// Coordenadas: chão em y = 0; a cova vai de x −1,25 a 1,25, z −0,95 a 0,20, fundo em y = −1,95. O corte (modo "corte") é o plano z = ZC.
import * as THREE from 'three';
import { clamp, lerp, mulberry32, suave } from './util.js';
import { glb, clonarGLB } from '../../core/motor.js';
import { texCorteSolo, texTerraRevolvida, texGrama, texMogno, texCetim, texGranito, tex } from './texturas.js';
import { preparar, Chuva } from './efeitos.js';
import { rosa } from './flores.js';
import { criar as criarRetro } from '../../biblioteca3d/veiculos/retroescavadeira/retroescavadeira.js';

export const COVA = { x0: -1.25, x1: 1.25, z0: -0.95, z1: 0.20, fundo: -1.95 };
export const ZC = -0.13;                                   // plano do corte
export const CX = { L: 2.05, W: 0.66, H: 0.46, T: 0.035, tampa: 0.17, zc: -0.42 };   // caixão (centro em z = zc)
export const Y_PISO = COVA.fundo + 0.06;                    // base do caixão quando pousa
export const corte = new THREE.Plane(new THREE.Vector3(0, 0, -1), ZC);   // mantém z ≤ ZC

const V = (x, y, z) => new THREE.Vector3(x, y, z);
function caixaGeo(w, h, d, x, y, z) { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); return g; }

/** material de solo com relevo; repete em metros */
function matSolo(t, { rep = [1, 1], rug = 0.95, bump = 0.02 } = {}) {
  const m = new THREE.MeshStandardMaterial({ map: t.map, bumpMap: t.bump, bumpScale: bump, roughness: rug, metalness: 0 });
  for (const k of ['map', 'bump']) if (t[k]) { t[k].wrapS = t[k].wrapT = THREE.RepeatWrapping; t[k].repeat.set(...rep); }
  return m;
}

export async function criarMundo(scene, renderer) {
  const W = new THREE.Group(); W.name = 'mundo'; scene.add(W);
  const rnd = mulberry32(404);
  const est = { modo: 'superficie', nivel: COVA.fundo, monte: 0, caixaoY: 0.6, eras: 0, tampaAfunda: 0 };

  // ------------------------------------------------------------------------------------------------ céu, lua, estrelas
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(150, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uLua: { value: V(-0.45, 0.42, -0.79).normalize() } },
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `varying vec3 vD; uniform vec3 uLua;
      float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,37.719))) * 43758.5453); }
      float n3(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
      void main(){ float y = vD.y; vec3 c = mix(vec3(0.020,0.028,0.045), vec3(0.006,0.008,0.016), smoothstep(0.0, 0.7, y));
        float d = max(dot(vD, uLua), 0.0); c += vec3(0.20,0.26,0.36) * pow(d, 18.0) * 0.6 + vec3(0.08,0.10,0.14) * pow(d, 4.0) * 0.5;
        float nuv = n3(vD * 6.0) * 0.6 + n3(vD * 13.0) * 0.4; c = mix(c, vec3(0.055,0.06,0.075) * (0.4 + 1.6 * pow(d, 6.0)), smoothstep(0.45, 0.8, nuv) * 0.85 * smoothstep(-0.05, 0.25, y));
        float est = step(0.9975, h(floor(vD * 420.0))) * smoothstep(0.1, 0.5, y) * (1.0 - smoothstep(0.45, 0.7, nuv));
        c += vec3(0.7,0.75,0.9) * est * 0.6; gl_FragColor = vec4(c, 1.0); }` }));
  ceu.renderOrder = -10; W.add(ceu);
  const lua = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex(256, 256, (g) => {
    const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); r.addColorStop(0, 'rgba(255,255,250,1)'); r.addColorStop(0.36, 'rgba(235,240,255,1)'); r.addColorStop(0.40, 'rgba(180,200,235,0.35)'); r.addColorStop(1, 'rgba(120,150,210,0)');
    g.fillStyle = r; g.fillRect(0, 0, 256, 256); const rr = mulberry32(8); for (let i = 0; i < 14; i++) { g.fillStyle = 'rgba(150,155,170,0.25)'; g.beginPath(); g.arc(100 + rr() * 56, 100 + rr() * 56, 4 + rr() * 12, 0, 6.28); g.fill(); }
  }), fog: false, depthWrite: false, transparent: true }));
  lua.position.copy(V(-0.45, 0.42, -0.79).normalize().multiplyScalar(120)); lua.scale.setScalar(16); W.add(lua);

  // ------------------------------------------------------------------------------------------------ luzes
  const hemi = new THREE.HemisphereLight(0x6d85b0, 0x120c08, 0.35); W.add(hemi);
  const luaL = new THREE.DirectionalLight(0xa8c0ff, 1.6); luaL.position.set(-9, 12, -10); luaL.castShadow = true;
  luaL.shadow.mapSize.set(2048, 2048); Object.assign(luaL.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 40 }); luaL.shadow.bias = -0.0004; luaL.shadow.normalBias = 0.02;
  W.add(luaL); W.add(luaL.target);
  // luz do corte (vitrine): fria, de frente-alto, só aparece no modo corte
  const chave = new THREE.SpotLight(0xb9ccff, 0, 20, 0.42, 0.8, 1.0); chave.position.set(1.6, -0.55, 5.0); chave.target.position.set(-0.15, -1.65, -0.45); chave.castShadow = true;
  chave.shadow.mapSize.set(2048, 2048); chave.shadow.bias = -0.0003; W.add(chave, chave.target);
  const quente = new THREE.PointLight(0xffa860, 0, 3.2, 1.6); quente.position.set(-0.5, -1.15, -0.2); W.add(quente);
  // lanternas do velório (postes antigos) e faróis da máquina
  const lanternas = [];
  for (const [x, z] of [[-2.6, 1.1], [2.9, -2.6]]) {
    const p = new THREE.Group(); const ferro = new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.5, metalness: 0.8 });
    p.add(new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 1.9, 10), ferro)).position.y = 0.95;
    const cx = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.28, 0.2), new THREE.MeshStandardMaterial({ color: 0xffc070, emissive: 0xffa040, emissiveIntensity: 2.2, roughness: 0.3 })); cx.position.y = 2.0; p.add(cx);
    p.add(new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.12, 4), ferro)).position.y = 2.2;
    const l = new THREE.PointLight(0xffa452, 3.2, 7.5, 1.7); l.position.y = 2.0; p.add(l); p.position.set(x, 0, z); W.add(p); lanternas.push(l);
  }

  // ------------------------------------------------------------------------------------------------ chão com a cova
  const tGr = texGrama(), mGrama = matSolo(tGr, { rep: [18, 18], rug: 0.9, bump: 0.03 });
  mGrama.color.setRGB(0.9, 0.95, 0.9); mGrama.envMapIntensity = 0.4;
  const plano = (x0, x1, z0, z1, buraco) => {
    const s = new THREE.Shape([V(x0, -z0), V(x1, -z0), V(x1, -z1), V(x0, -z1)].map(v => new THREE.Vector2(v.x, v.y)));
    if (buraco) s.holes.push(new THREE.Path([[buraco.x0, -buraco.z0], [buraco.x0, -buraco.z1], [buraco.x1, -buraco.z1], [buraco.x1, -buraco.z0]].map(([a, b]) => new THREE.Vector2(a, b))));
    const g = new THREE.ShapeGeometry(s); g.rotateX(-Math.PI / 2);
    const uv = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 40 + 0.5, p.getZ(i) / 40 + 0.5);
    const m = new THREE.Mesh(g, mGrama); m.receiveShadow = true; return m;
  };
  const chaoTras = plano(-40, 40, -40, ZC, { ...COVA, z1: ZC }); W.add(chaoTras);
  const chaoFrente = plano(-40, 40, ZC, 40, { ...COVA, z0: ZC }); W.add(chaoFrente);
  // paredes e fundo da cova
  const tCorte = texCorteSolo({ L: 8, H: 4.5 });
  const mParede = new THREE.MeshStandardMaterial({ map: tCorte.map, bumpMap: tCorte.bump, bumpScale: 0.03, roughness: 0.96 });
  const parede = (w, h, pos, rotY) => { const g = new THREE.PlaneGeometry(w, h); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, 0.3 + uv.getX(i) * w / 8, 1 - (1 - uv.getY(i)) * h / 4.5);
    const m = new THREE.Mesh(g, mParede); m.position.copy(pos); m.rotation.y = rotY; m.receiveShadow = true; return m; };
  const dCov = COVA.z1 - COVA.z0, prof = -COVA.fundo;
  const paredes = new THREE.Group(); W.add(paredes);
  paredes.add(parede(2.5, prof, V(0, COVA.fundo / 2, COVA.z0), 0));
  const pFrente = parede(2.5, prof, V(0, COVA.fundo / 2, COVA.z1), Math.PI); paredes.add(pFrente);
  const ladoE = parede(dCov, prof, V(COVA.x0, COVA.fundo / 2, (COVA.z0 + COVA.z1) / 2), Math.PI / 2), ladoD = parede(dCov, prof, V(COVA.x1, COVA.fundo / 2, (COVA.z0 + COVA.z1) / 2), -Math.PI / 2);
  paredes.add(ladoE, ladoD);
  const tRev = texTerraRevolvida();
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(2.5, dCov), new THREE.MeshStandardMaterial({ map: tRev.map, bumpMap: tRev.bump, bumpScale: 0.03, roughness: 1 }));
  fundo.rotation.x = -Math.PI / 2; fundo.position.set(0, COVA.fundo, (COVA.z0 + COVA.z1) / 2); fundo.receiveShadow = true; paredes.add(fundo);
  [ladoE, ladoD, fundo].forEach(m => { m.material = m.material.clone(); m.material.clippingPlanes = [corte]; m.material.clipShadows = true;; });
  // terra amontoada ao lado da cova (de onde a máquina tirou)
  const mTerra = new THREE.MeshStandardMaterial({ map: tRev.map, bumpMap: tRev.bump, bumpScale: 0.05, roughness: 1 });
  const monteLado = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), mTerra);
  { const p = monteLado.geometry.attributes.position; const r2 = mulberry32(2); for (let i = 0; i < p.count; i++) { const k = 1 + (r2() - 0.5) * 0.12; p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k); } monteLado.geometry.computeVertexNormals(); }
  monteLado.scale.set(1.5, 0.75, 0.9); monteLado.position.set(2.75, -0.05, -1.7); monteLado.castShadow = monteLado.receiveShadow = true; W.add(monteLado);
  // monte sobre a cova fechada (aparece quando a terra volta)
  const monteCova = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2), mTerra.clone());
  monteCova.material.clippingPlanes = [corte]; monteCova.material.clipShadows = true;; monteCova.scale.set(1.3, 0.001, 0.62); monteCova.position.set(0, 0, (COVA.z0 + COVA.z1) / 2); monteCova.receiveShadow = true; W.add(monteCova);

  // ------------------------------------------------------------------------------------------------ face do corte (vitrine)
  // mostra o solo intacto, a terra revolvida dentro da cova até o nível, a parede do caixão cortada e um buraco onde o caixão está aberto
  const uC = { uNivel: { value: COVA.fundo }, uMonte: { value: 0 }, uCx: { value: new THREE.Vector4(-CX.L / 2, 0, CX.L / 2, 0) }, uCxT: { value: CX.T }, uCxOn: { value: 1 },
    uRev: { value: tRev.map }, uMog: { value: null }, uEra: { value: 0 } };
  const mCorte = new THREE.MeshStandardMaterial({ map: tCorte.map, bumpMap: tCorte.bump, bumpScale: 0.035, roughness: 0.95, side: THREE.FrontSide });
  mCorte.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, uC);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPw;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvPw = (modelMatrix * vec4(transformed,1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vPw; uniform float uNivel, uMonte, uCxT, uCxOn, uEra; uniform vec4 uCx; uniform sampler2D uRev, uMog;`)
      .replace('#include <map_fragment>', `
vec3 cB = texture2D(map, vMapUv).rgb; bool cova = vPw.x > ${COVA.x0.toFixed(3)} && vPw.x < ${COVA.x1.toFixed(3)} && vPw.y > ${COVA.fundo.toFixed(3)};
float mt = uMonte * (1.0 - pow(vPw.x / 1.32, 2.0));
if (vPw.y > 0.0) { if (!(abs(vPw.x) < 1.32 && vPw.y < mt)) discard; }
vec4 cor = vec4(cB, 1.0);
if (cova) {
  bool dentroCx = uCxOn > 0.5 && vPw.x > uCx.x && vPw.x < uCx.z && vPw.y > uCx.y && vPw.y < uCx.w;
  bool miolo = dentroCx && vPw.x > uCx.x + uCxT && vPw.x < uCx.z - uCxT && vPw.y > uCx.y + uCxT && vPw.y < uCx.w - uCxT * 1.2;
  bool colchao = miolo && vPw.y < uCx.y + uCxT + 0.05 && uEra < 0.5;
  if (miolo && !colchao) discard;
  if (colchao) { cor.rgb = vec3(0.86, 0.84, 0.80) * (0.85 + 0.15 * sin(vPw.x * 90.0)); }
  else if (dentroCx) { cor.rgb = texture2D(uMog, vec2(vPw.x * 0.5, vPw.y * 2.0)).rgb * mix(1.0, 0.35, uEra); }
  else if (vPw.y < uNivel || vPw.y > 0.0) { cor.rgb = texture2D(uRev, vPw.xy * vec2(0.38, 0.45) + 0.5).rgb; }
  else discard;
}
diffuseColor *= cor;`);
  };
  const faceCorte = new THREE.Mesh(new THREE.PlaneGeometry(14, 5.0, 1, 1), mCorte);
  { const g = faceCorte.geometry; g.translate(0, -2.5 + 0.25, 0); const uv = g.attributes.uv, p = g.attributes.position;
    for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + 4) / 8, 1 + Math.min(0, p.getY(i)) / 4.5); }
  tCorte.map.wrapS = tCorte.bump.wrapS = THREE.RepeatWrapping;
  faceCorte.position.z = ZC; faceCorte.receiveShadow = true; W.add(faceCorte);

  // ------------------------------------------------------------------------------------------------ caixão de mogno com alças de latão
  const tMog = texMogno(); uC.uMog.value = tMog;
  const mMog = new THREE.MeshPhysicalMaterial({ map: tMog, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.12, metalness: 0 });
  const mLatao = new THREE.MeshStandardMaterial({ color: 0xc9a24a, roughness: 0.28, metalness: 1 });
  const mCetim = new THREE.MeshPhysicalMaterial({ map: texCetim(), roughness: 0.38, sheen: 1, sheenColor: new THREE.Color(0xfff6e6), sheenRoughness: 0.35 });
  const caixao = new THREE.Group(); caixao.name = 'caixao'; W.add(caixao);
  const { L, W: CW, H, T } = CX;
  const pecasCx = [];
  const addC = (geo, mat, pai = caixao) => { const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; pai.add(m); pecasCx.push(m); return m; };
  addC(caixaGeo(L, T, CW, 0, T / 2, 0), mMog);                                              // fundo
  addC(caixaGeo(L, H, T, 0, H / 2, -CW / 2 + T / 2), mMog); addC(caixaGeo(L, H, T, 0, H / 2, CW / 2 - T / 2), mMog);
  addC(caixaGeo(T, H, CW, -L / 2 + T / 2, H / 2, 0), mMog); addC(caixaGeo(T, H, CW, L / 2 - T / 2, H / 2, 0), mMog);
  addC(caixaGeo(L + 0.05, 0.05, CW + 0.05, 0, 0.025, 0), mMog);                                // rodapé
  addC(caixaGeo(L + 0.04, 0.035, CW + 0.04, 0, H - 0.02, 0), mMog);                           // friso
  // forro de cetim (paredes internas e colchão) e travesseiro
  const forro = new THREE.Group(); caixao.add(forro);
  addC(caixaGeo(L - 2 * T - 0.01, 0.05, CW - 2 * T - 0.01, 0, T + 0.025, 0), mCetim, forro);
  addC(caixaGeo(L - 2 * T, H - T - 0.03, 0.012, 0, (H + T) / 2, -(CW / 2 - T - 0.006)), mCetim, forro);   // só a parede de trás: a da frente é a que o corte abre
  for (const s of [-1, 1]) addC(caixaGeo(0.012, H - T - 0.03, CW - 2 * T, s * (L / 2 - T - 0.006), (H + T) / 2, 0), mCetim, forro);
  const trav = addC(new THREE.SphereGeometry(1, 24, 12), mCetim, forro); trav.scale.set(0.16, 0.06, 0.24); trav.position.set(-L / 2 + 0.24, T + 0.08, 0);
  // tampa (abaulada) com dobradiça na parede de trás
  const tampa = new THREE.Group(); tampa.position.set(0, H, -CW / 2); caixao.add(tampa);
  const perf = new THREE.Shape(); perf.moveTo(0, 0); perf.lineTo(CW + 0.03, 0); perf.lineTo(CW + 0.03, 0.05); perf.quadraticCurveTo(CW * 0.95, CX.tampa, CW / 2, CX.tampa); perf.quadraticCurveTo(CW * 0.05, CX.tampa, -0.0, 0.05); perf.closePath();
  const gT = new THREE.ExtrudeGeometry(perf, { depth: L + 0.04, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 2, curveSegments: 16 });
  gT.rotateY(-Math.PI / 2); gT.translate((L + 0.04) / 2, 0, -0.015);
  addC(gT, mMog, tampa);
  // alças de latão (3 por lado comprido) e cruz na tampa
  for (const s of [-1, 1]) for (const x of [-0.62, 0, 0.62]) {
    const a = addC(new THREE.TorusGeometry(0.06, 0.012, 8, 18, Math.PI), mLatao); a.rotation.x = s > 0 ? Math.PI / 2 : -Math.PI / 2; a.rotation.z = Math.PI; a.position.set(x, H * 0.55, s * (CW / 2 + 0.03));
    addC(caixaGeo(0.2, 0.02, 0.025, x, H * 0.55, s * (CW / 2 + 0.012)), mLatao);
  }
  const cruz = new THREE.Group(); tampa.add(cruz); cruz.position.set(-0.35, CX.tampa + 0.003, CW / 2);
  addC(caixaGeo(0.34, 0.012, 0.035, 0, 0, 0), mLatao, cruz); addC(caixaGeo(0.035, 0.012, 0.2, -0.06, 0, 0), mLatao, cruz);
  caixao.position.set(0, 0.6, CX.zc);
  const uCx = [mMog, mCetim, mLatao].map(m => { m.clippingPlanes = [corte]; m.clipShadows = true;; return preparar(m, { cor: 0x000000, escala: 9, borda: 0.05, velhoCor: 0x2a1c12 }); });

  // coroa de rosas vermelhas sobre a tampa (vai junto até o fundo)
  const mRosaV = new THREE.MeshStandardMaterial({ color: 0x8a0f16, roughness: 0.5, side: THREE.DoubleSide }), mFolha = new THREE.MeshStandardMaterial({ color: 0x1f3a1a, roughness: 0.6 });
  const arranjo = new THREE.Group(); tampa.add(arranjo); arranjo.position.set(0.15, CX.tampa + 0.01, CW / 2);
  for (let i = 0; i < 22; i++) { const a = rosa(mRosaV, 0.03 + rnd() * 0.01); a.position.set((rnd() - 0.5) * 0.55, rnd() * 0.04, (rnd() - 0.5) * 0.22); a.rotation.y = rnd() * 6; arranjo.add(a); }
  for (let i = 0; i < 26; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 4), mFolha); f.scale.set(1, 0.12, 0.42); f.position.set((rnd() - 0.5) * 0.7, 0.0, (rnd() - 0.5) * 0.3); f.rotation.y = rnd() * 6; arranjo.add(f); }
  [mRosaV, mFolha].forEach(m => { m.clippingPlanes = [corte]; m.clipShadows = true;; });
  const uRosaTampa = [preparar(mRosaV, { velhoCor: 0x1c0d08, escala: 30 }), preparar(mFolha, { velhoCor: 0x1c140a, escala: 30 })];

  // ------------------------------------------------------------------------------------------------ cintas e retroescavadeira
  const retro = criarRetro({ adesivo: ['HRYZ', 'ANIMATION'] });
  retro.grupo.rotation.y = Math.PI; retro.grupo.position.set(0.15, 0, -6.0); W.add(retro.grupo);
  retro.grupo.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  retro.farois?.(true);
  const trab = new THREE.SpotLight(0xfff0d8, 0, 16, 0.6, 0.6, 1.2); trab.position.set(1.2, 4.2, -2.6); trab.target.position.set(0, -1.2, -0.4); trab.castShadow = false; trab.shadow.mapSize.set(1024, 1024); W.add(trab, trab.target);
  const ferr = retro.ferr, cac = retro.cacambas[1];
  const ponta = () => cac.obj.localToWorld(V(0, -0.82, 0.48));
  // tabela de poses: (lança, braço) → ponta; escolhe a pose cuja ponta fica mais perto do alvo
  const poses = [];
  for (let a = -0.35; a <= 0.85; a += 0.03) for (let b = -1.4; b <= 1.2; b += 0.03) { ferr.definir(2, a); ferr.definir(3, b); retro.grupo.updateMatrixWorld(true); poses.push([a, b, ponta()]); }
  function poseRetro(alvo) { let mel = null, md = 1e9; for (const p of poses) { const d = p[2].distanceToSquared(alvo); if (d < md) { md = d; mel = p; } } ferr.definir(2, mel[0]); ferr.definir(3, mel[1]); retro.grupo.updateMatrixWorld(true); return ponta(); }
  const mCinta = new THREE.MeshStandardMaterial({ color: 0x2b2f36, roughness: 0.8 });
  const cintas = []; for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 6), i ? mCinta : new THREE.MeshStandardMaterial({ color: 0x777777, metalness: 0.9, roughness: 0.35 })); c.castShadow = true; W.add(c); cintas.push(c); }
  const barra = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.05, 0.06), new THREE.MeshStandardMaterial({ color: 0x5a5a5a, metalness: 0.9, roughness: 0.4 })); barra.castShadow = true; W.add(barra);
  const _a = V(), _b = V(), Y = V(0, 1, 0);
  function linha(m, a, b) { m.position.copy(a).add(b).multiplyScalar(0.5); const d = _b.copy(b).sub(a); m.scale.set(1, d.length(), 1); m.quaternion.setFromUnitVectors(Y, d.normalize()); }

  // ------------------------------------------------------------------------------------------------ cenário de cemitério
  const lapides = [];
  function lapide(x, z, tipo, s = 1, semente = 1, ang = 0) {
    const mat = new THREE.MeshStandardMaterial({ map: texGranito({ semente, musgo: 0.4 + 0.5 * (semente % 3) / 2 }), roughness: 0.85, bumpScale: 0.01 });
    const g = new THREE.Group(); let m;
    if (tipo === 0) { const sh = new THREE.Shape(); sh.moveTo(-0.3, 0); sh.lineTo(0.3, 0); sh.lineTo(0.3, 0.6); sh.absarc(0, 0.6, 0.3, 0, Math.PI, false); sh.lineTo(-0.3, 0);
      m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.12, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01, bevelSegments: 2 }), mat); m.geometry.translate(0, 0, -0.06); }
    else if (tipo === 1) { m = new THREE.Group(); m.add(new THREE.Mesh(caixaGeo(0.11, 1.05, 0.11, 0, 0.52, 0), mat), new THREE.Mesh(caixaGeo(0.5, 0.11, 0.11, 0, 0.72, 0), mat)); }
    else { m = new THREE.Mesh(caixaGeo(0.55, 0.85, 0.16, 0, 0.42, 0), mat); }
    m.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
    g.add(m); g.add(Object.assign(new THREE.Mesh(caixaGeo(0.75, 0.12, 0.32, 0, 0.06, 0), mat), { receiveShadow: true }));
    g.position.set(x, 0, z); g.scale.setScalar(s); g.rotation.set((semente % 5 - 2) * 0.03, ang, (semente % 7 - 3) * 0.025); W.add(g); lapides.push(g); return g;
  }
  const luzLapide = new THREE.SpotLight(0xa9bfff, 0, 9, 0.5, 0.8, 1.2); luzLapide.position.set(1.2, 2.6, 2.2); luzLapide.target.position.set(-1.85, 0.5, -0.38); W.add(luzLapide, luzLapide.target);
  // a lápide desta cova (na cabeceira, x −1,8) com nome fictício
  const lapCova = lapide(-1.85, -0.38, 2, 1.05, 11, Math.PI / 2);
  { const placa = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.5), new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.6, metalness: 0.6, color: 0xd8c59a,
      map: tex(420, 500, g => { g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, 420, 500); g.fillStyle = '#e0c891'; g.textAlign = 'center';
        g.font = '700 46px "DejaVu Serif", serif'; g.fillText('✝', 210, 80); g.font = '600 38px "DejaVu Serif", serif'; g.fillText('AQUI JAZ', 210, 160);
        g.font = '700 44px "DejaVu Serif", serif'; g.fillText('J. ALMEIDA', 210, 250); g.font = '500 34px "DejaVu Serif", serif'; g.fillText('1951 — 2024', 210, 330);
        g.font = 'italic 400 26px "DejaVu Serif", serif'; g.fillText('saudades eternas', 210, 410); }) }));
    placa.position.set(0, 0.52, 0.083); lapCova.children[0].add(placa); lapCova.userData.placa = placa; }
  const r3 = mulberry32(17);
  for (let fila = 0; fila < 5; fila++) for (let i = 0; i < 9; i++) {
    const x = -7 + i * 1.75 + (r3() - 0.5) * 0.4, z = -3.2 - fila * 2.6 + (r3() - 0.5) * 0.5; if (Math.abs(x) < 3.0 && fila === 0) continue;
    lapide(x, z, Math.floor(r3() * 3), 0.85 + r3() * 0.4, 1 + Math.floor(r3() * 40), (r3() - 0.5) * 0.2);
  }
  for (const [x, z] of [[-4.2, 0.6], [4.0, 1.6], [-5.5, 3.5], [5.6, -0.6]]) lapide(x, z, Math.floor(r3() * 3), 1, 1 + Math.floor(r3() * 40), (r3() - 0.5) * 0.3);
  // ciprestes
  try {
    const base = await glb('../biblioteca3d/cidade/natureza/arvore-cipreste.glb');
    for (const [x, z, s] of [[-4.8, -2.2, 1.5], [4.6, -4.2, 1.7], [-7.5, -9, 2.0], [7.8, -8, 1.9], [-2.5, -13, 2.2], [3.2, -15, 2.0], [-9, -4, 1.7]]) {
      const a = base.scene.clone(true); a.position.set(x, 0, z); a.scale.setScalar(s); a.traverse(o => { if (o.isMesh) { o.castShadow = true; o.material = o.material.clone(); o.material.color?.multiplyScalar(0.55); } }); W.add(a);
    }
  } catch (e) { console.warn('cipreste', e); }
  // coroas de flores em tripés ao redor da cova (brancas e vermelhas)
  const coroas = new THREE.Group(); W.add(coroas);
  const mRosaB = new THREE.MeshStandardMaterial({ color: 0xece6da, roughness: 0.6, side: THREE.DoubleSide }), mFita = new THREE.MeshStandardMaterial({ color: 0x5b1420, roughness: 0.45, side: THREE.DoubleSide });
  const mPau = new THREE.MeshStandardMaterial({ color: 0x2a2018, roughness: 0.8 });
  for (const [x, z, cor] of [[-2.2, 0.55, mRosaB], [1.85, 0.75, mRosaV], [-1.4, -1.55, mRosaV], [1.55, -1.6, mRosaB]]) {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = Math.atan2(-x, -z + 0.3) + Math.PI; coroas.add(g);
    for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.25, 5), mPau); p.position.set(s * 0.22, 0.6, 0.12); p.rotation.z = s * 0.15; g.add(p); }
    const pt = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.25, 5), mPau); pt.position.set(0, 0.6, -0.15); pt.rotation.x = -0.2; g.add(pt);
    const anel = new THREE.Group(); anel.position.set(0, 1.15, 0.05); g.add(anel);
    const n = 30; for (let i = 0; i < n; i++) { const a = i / n * 6.283; const r = rosa(cor, 0.04); r.position.set(Math.cos(a) * 0.32, Math.sin(a) * 0.32, 0); r.rotation.x = Math.PI / 2; anel.add(r);
      const f = new THREE.Mesh(new THREE.SphereGeometry(0.05, 6, 4), mFolha); f.scale.set(1, 0.4, 0.15); f.position.set(Math.cos(a + 0.1) * 0.38, Math.sin(a + 0.1) * 0.38, -0.02); f.rotation.z = a; anel.add(f); }
    const base = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.07, 8, 40), mFolha); base.position.z = -0.03; anel.add(base);
    const fita = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.55), mFita); fita.position.set(0.05, -0.32, 0.04); fita.rotation.z = 0.15; anel.add(fita);
    g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  }

  // névoa rasteira (planos com textura de fumaça) e chuva
  const mNevoa = new THREE.MeshBasicMaterial({ map: tex(512, 256, (g) => { const rr = mulberry32(4); for (let i = 0; i < 70; i++) { const x = rr() * 512, y = 128 + (rr() - 0.5) * 120, r = 30 + rr() * 80;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(200,210,230,0.16)'); gr.addColorStop(1, 'rgba(200,210,230,0)'); g.fillStyle = gr; g.fillRect(0, 0, 512, 256); } }),
    transparent: true, depthWrite: false, opacity: 0.55, color: 0x8ea0c0, fog: true });
  const nevoas = []; const r5 = mulberry32(12);
  for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(9, 1.6), mNevoa); m.position.set((r5() - 0.5) * 14, 0.45, -1.5 - r5() * 16); m.userData.v = 0.08 + r5() * 0.1; m.userData.x0 = m.position.x; W.add(m); nevoas.push(m); }
  const chuva = new Chuva(W, { n: 2600, caixa: [10, 7, 10], vel: 8.5, comp: 0.25, op: 0.28 }); chuva.obj.material.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, 1, 0), 0)];

  // ------------------------------------------------------------------------------------------------ terra que cai (torrões da caçamba)
  const NT = 420, mTorrao = new THREE.MeshStandardMaterial({ map: tRev.map, roughness: 1, color: 0xe8cdb0 });
  const torroes = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.06, 1), mTorrao, NT); torroes.castShadow = true; torroes.frustumCulled = false; W.add(torroes);
  const dadosT = Array.from({ length: NT }, () => ({ t: rnd(), x: (rnd() - 0.5) * 2.1, z: COVA.z0 + 0.1 + rnd() * (ZC - COVA.z0 - 0.15), s: 0.5 + rnd() * 1.4, r: rnd() * 6 }));
  const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _s = V(), _p = V();
  function cairTerra(prog, nivelAtual, origemY) {      // prog 0..1 da descarga
    let k = 0;
    for (const d of dadosT) {
      const t0 = d.t * 0.85, u = (prog - t0) / 0.18;
      if (prog <= 0 || u <= 0 || u >= 1) { _s.set(0, 0, 0); }
      else { const y = origemY - (origemY - nivelAtual) * u * u; _p.set(d.x * (0.4 + 0.6 * u), y, d.z); _s.setScalar(d.s); }
      _e.set(d.r + prog * 9, d.r * 2, 0); _q.setFromEuler(_e); _m.compose(_s.lengthSq() ? _p : V(0, -50, 0), _q, _s); torroes.setMatrixAt(k++, _m);
    }
    torroes.instanceMatrix.needsUpdate = true;
  }

  // ------------------------------------------------------------------------------------------------ raízes que entram com o tempo
  const mRaiz = new THREE.MeshStandardMaterial({ color: 0x6e5038, roughness: 0.9 }); mRaiz.clippingPlanes = [corte]; mRaiz.clipShadows = true;;
  const raizes = [];
  for (let i = 0; i < 9; i++) {
    const r = mulberry32(60 + i), x0 = -1.2 + r() * 2.4, pts = [V(x0, -0.05, ZC - 0.05 - r() * 0.6)];
    for (let k = 1; k < 8; k++) { const p = pts[k - 1]; pts.push(V(p.x + (r() - 0.5) * 0.25, p.y - 0.18 - r() * 0.1, Math.min(ZC - 0.03, Math.max(COVA.z0 + 0.05, p.z + (r() - 0.5) * 0.12)))); }
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.008 + r() * 0.01, 6, false);
    const m = new THREE.Mesh(g, mRaiz); m.castShadow = true; m.userData.n = g.index.count; g.setDrawRange(0, 0); W.add(m); raizes.push(m);
  }

  // ------------------------------------------------------------------------------------------------ atualizar
  const _alvo = V();
  function atualizar(t, o) {
    // o: { modo, caixaoY, cintas (0..1 visíveis), retroAlvo (Vector3|null), descarga (0..1), nivel, monte, s (história 0..1), chuva, eras (0..1 envelhecimento da superfície) }
    const corteOn = o.modo === 'corte';
    corte.constant = corteOn ? ZC : 100;
    faceCorte.visible = corteOn; chaoFrente.visible = !corteOn; pFrente.visible = !corteOn;
    chave.intensity = corteOn ? 26 : 0; hemi.intensity = corteOn ? 0.7 : 0.9; luaL.intensity = corteOn ? 1.6 : 3.2; trab.intensity = !corteOn && o.retro !== false ? 70 : 0;
    quente.intensity = o.quente ?? 0;
    caixao.position.y = o.caixaoY;
    uC.uCx.value.set(-CX.L / 2, o.caixaoY, CX.L / 2, o.caixaoY + CX.H + CX.tampa * 0.85 * (1 - o.tampaAfunda));
    uC.uNivel.value = o.nivel; uC.uMonte.value = o.monte; uC.uEra.value = o.eraCx ?? 0;
    monteCova.scale.y = Math.max(0.001, o.monte); monteCova.visible = o.monte > 0.01;
    // retro
    if (o.retroAlvo) { _alvo.copy(o.retroAlvo); const p = poseRetro(_alvo);
      const cv = o.cintas ?? 0; barra.visible = cv > 0; cintas.forEach(c => c.visible = cv > 0);
      if (cv > 0) {
        const topo = o.caixaoY + CX.H + CX.tampa;
        _a.set(0, topo + 0.55, CX.zc); linha(cintas[0], p, _a); barra.position.copy(_a); barra.position.y -= 0.02;
        const xs = [-0.72, 0.72], zs = [CX.zc - CW / 2 - 0.02, CX.zc + CW / 2 + 0.02];
        let i = 1; for (const x of xs) for (const z of zs) { linha(cintas[i++], V(x, topo + 0.53, CX.zc), V(x, o.caixaoY + 0.05, z)); }
      }
    } else { barra.visible = false; cintas.forEach(c => c.visible = false); }
    retro.grupo.visible = o.retro !== false;
    tampa.rotation.x = 0; tampa.position.y = H - o.tampaAfunda * 0.25;
    // história: madeira apodrece e cede, rosas murcham, raízes crescem, superfície envelhece
    const s = o.s ?? 0;
    uCx.forEach((u, i) => {   // madeira: escurece e vira terra; cetim: some; latão: oxida
      if (i === 1) { u.uVelho.value = clamp((s - 0.2) / 0.3) * 0.9; u.uD.value = clamp((s - 0.55) / 0.3); }
      else { u.uVelho.value = clamp((s - 0.30) / 0.45); u.uD.value = clamp((s - 0.74) / 0.18) * 0.5; }
    });
    for (const u of uRosaTampa) { u.uVelho.value = clamp((s - 0.02) / 0.12); u.uD.value = clamp((s - 0.12) / 0.18); }
    raizes.forEach((m, i) => { const k = clamp((s - 0.55 - i * 0.015) / 0.35); m.geometry.setDrawRange(0, Math.floor(m.userData.n * k / 3) * 3); m.visible = k > 0 && corteOn; });
    const eras = o.eras ?? 0;
    coroas.visible = eras < 0.05; lapides.forEach((l, i) => { if (l === lapCova) return; l.visible = eras < 0.6 || i % 3 === 0; });
    lapCova.rotation.z = eras * 0.08; lapCova.position.y = -eras * 0.18;
    lapCova.userData.placa.material.opacity = 1 - eras * 0.7; luzLapide.intensity = (o.luzLapide ?? 0) * 30;
    // névoa e chuva
    nevoas.forEach(m => { m.visible = !corteOn; m.position.x = m.userData.x0 + Math.sin(t * m.userData.v) * 0.8; m.lookAt(o.cam.position.x, m.position.y, o.cam.position.z); });
    chuva.obj.visible = o.chuva !== false; if (chuva.obj.visible) chuva.atualizar(t, o.cam.position, 0.7);
    cairTerra(o.descarga ?? 0, o.nivel, o.origemTerra ?? 0.9);
  }

  return { W, est, atualizar, pecasCx, caixao, tampa, forro, retro, ponta, poseRetro, luaL, chave, quente, lapCova, faceCorte, ceu, uC, lanternas, mRosaB, rosa, mFolha };
}
