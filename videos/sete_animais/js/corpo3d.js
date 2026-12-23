// CORPO EM RAIO X (3D em tempo real): pele de vidro de um personagem realista, 208 ossos e 13 órgãos do BodyParts3D
// (crédito obrigatório: BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 Japan).
// Desenha num canvas WebGL de fundo preto; os gráficos 2D somam esse canvas ('lighter') ao fundo e usam `tela(nome)` para pôr efeitos em cima.
import * as THREE from 'three';
import { ConvexGeometry } from 'three/addons/geometries/ConvexGeometry.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { criarLucasReal, URL_REAL } from '../../lucas_poder/js/lucasreal.js';
import { encaixarAnatomia } from '../../biblioteca3d/anatomia/anatomia.js';
import { W, H, clamp, lerp } from './base.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
let R3, cena, cam, ator, an, U, UO, UP, orgaos = {}, PT = {}, pronto = false, chaveQueda = -1;

const RUIDO = `
float h13(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z); }
vec2 pintas(vec3 p){ vec3 c = floor(p); float d = 9.0, id = 0.0;
  for (int x=-1;x<=1;x++) for (int y=-1;y<=1;y++) for (int z=-1;z<=1;z++) { vec3 g = c + vec3(x,y,z);
    vec3 o = g + 0.15 + 0.7*vec3(h13(g), h13(g+7.1), h13(g+13.7)); float q = length(p-o) / (0.55 + 0.6*h13(g+3.3)); if (q < d) { d = q; id = h13(g+21.0); } }
  return vec2(d, id); }`;

function vidro(uni, extra, op = {}) {
  const m = new THREE.MeshPhongMaterial({ transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.FrontSide, toneMapped: false });
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, uni);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vL; varying vec3 vM;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvL = position; vM = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vL; varying vec3 vM; uniform vec3 uCor; uniform float uRim, uBase, uPot, uT, uCinza, uFebre, uManchas, uHemat, uScan, uVerm, uAlt; ${RUIDO}`)
      .replace('#include <opaque_fragment>', `
      float ndv = clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0);
      float rim = pow(1.0 - ndv, uPot); vec3 cor = uCor * (rim * uRim + uBase * (0.35 + 0.65 * ndv)); ${extra}
      gl_FragColor = vec4(cor, 1.0);`);
  };
  return m;
}
const uni = o => ({ uCor: { value: new THREE.Color(0x3fa9ff) }, uRim: { value: 1 }, uBase: { value: 0 }, uPot: { value: 2 }, uT: { value: 0 }, uCinza: { value: 0 }, uFebre: { value: 0 },
  uManchas: { value: 0 }, uHemat: { value: 0 }, uScan: { value: -9 }, uVerm: { value: 0 }, uAlt: { value: 1.75 }, ...o });

// cor natural de cada órgão
const COR_ORG = { coracao: 0xd8323a, pulmao_d: 0xc9505a, pulmao_e: 0xc9505a, figado: 0x9c3b2c, estomago: 0xd98a72, pancreas: 0xd9a066, intestino_delgado: 0xd97f76, intestino_grosso: 0xb8685c,
  rim_d: 0xb8433c, rim_e: 0xb8433c, cerebro: 0xc9706c, olho_d: 0xf2f2f2, olho_e: 0xf2f2f2 };

export async function iniciarCorpo3d() {
  R3 = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  R3.setPixelRatio(1); R3.setSize(W, H, false); R3.setClearColor(0x000000, 1); R3.outputColorSpace = THREE.SRGBColorSpace;
  R3.toneMapping = THREE.ACESFilmicToneMapping; R3.toneMappingExposure = 1.05;
  cena = new THREE.Scene(); cam = new THREE.PerspectiveCamera(24, W / H, 0.05, 40);
  cena.add(new THREE.HemisphereLight(0xbfe0ff, 0x141c2c, 0.75));
  const k = new THREE.DirectionalLight(0xfff0e6, 1.7); k.position.set(-2, 3, 4); cena.add(k);
  const r = new THREE.DirectionalLight(0x58b4ff, 2.0); r.position.set(3, 1.5, -3); cena.add(r);
  ator = await criarLucasReal({ url: URL_REAL('vidro') }); cena.add(ator.grupo);
  an = await encaixarAnatomia(ator);
  U = uni({ uRim: { value: 0.95 }, uBase: { value: 0.035 }, uPot: { value: 2.1 } });
  UO = uni({ uCor: { value: new THREE.Color(0x8fc4ee) }, uRim: { value: 0.3 }, uBase: { value: 0.2 }, uPot: { value: 1.4 } });
  const mPele = vidro(U, `
      float y = vM.y / uAlt;
      cor += uCor * 0.9 * smoothstep(0.012, 0.0, abs(y - uScan)) ;
      if (uCinza > 0.0) { float mem = max(1.0 - y, abs(vM.x) * 1.9); float g = smoothstep(1.0 - uCinza - 0.05, 1.0 - uCinza + 0.05, mem); cor = mix(cor, vec3(0.42, 0.45, 0.52) * (rim * 0.9 + 0.22 * ndv), g);
        cor += vec3(1.0, 0.75, 0.3) * 0.5 * smoothstep(0.035, 0.0, abs(mem - (1.0 - uCinza))) * step(uCinza, 1.15); }
      if (uFebre > 0.0) { float o = 0.75 + 0.25 * sin(vM.y * 22.0 - uT * 5.0 + vn(vM * 9.0) * 5.0); cor += uFebre * o * mix(vec3(1.0, 0.42, 0.05), vec3(1.0, 0.07, 0.03), clamp(y, 0.0, 1.0)) * (0.16 * ndv + 0.7 * rim); }
      if (uManchas > 0.0) { vec2 q = pintas(vM * 42.0); float viva = step(q.y, uManchas * 0.62); cor += vec3(1.0, 0.10, 0.12) * 0.95 * viva * smoothstep(0.42, 0.22, q.x) * (0.35 + 0.65 * ndv); }
      if (uHemat > 0.0) { float n = vn(vM * 7.5 + 3.0) * 0.65 + vn(vM * 19.0) * 0.35; float b = smoothstep(0.66 - 0.17 * uHemat, 0.78 - 0.17 * uHemat, n);
        cor = mix(cor, mix(vec3(0.13, 0.015, 0.24), vec3(0.34, 0.02, 0.09), vn(vM * 30.0)) * (0.55 + 0.65 * ndv), b * 0.95); }
      cor += vec3(1.0, 0.05, 0.05) * uVerm * (0.10 * ndv + 0.6 * rim);`);
  const mOsso = vidro(UO, `cor += uCor * 0.8 * smoothstep(0.012, 0.0, abs(vM.y / uAlt - uScan)); cor = mix(cor, vec3(1.0, 0.18, 0.15) * (rim * 0.6 + 0.3), uVerm * 0.6);`, { prof: true });
  // passada de profundidade antes da cor: só a superfície da frente soma luz (sem ela as camadas empilham e estouram no branco)
  const soProf = () => new THREE.MeshBasicMaterial({ colorWrite: false, transparent: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }), mProf = soProf(), mProfP = soProf();
  for (const m of [...ator.malhas]) {
    if (m.name !== 'corpo') { m.visible = false; continue; }
    m.material = mPele; m.renderOrder = 5;
    const d = new THREE.SkinnedMesh(m.geometry, mProfP); d.bind(m.skeleton, m.bindMatrix); d.frustumCulled = false; d.renderOrder = 4; d.position.copy(m.position); d.quaternion.copy(m.quaternion); d.scale.copy(m.scale); m.parent.add(d);
  }
  for (const m of [...an.cat.osso, ...an.cat.dente, ...an.cat.cartilagem]) {
    m.material = mOsso; m.renderOrder = 3; m.frustumCulled = false; const d = new THREE.Mesh(m.geometry, mProf); d.renderOrder = 2; d.frustumCulled = false; m.add(d);
  }
  for (const [n, m] of Object.entries(an.cat.orgao)) {
    m.geometry = m.geometry.clone(); m.geometry.computeBoundingBox(); const c0 = m.geometry.boundingBox.getCenter(V()); m.geometry.translate(-c0.x, -c0.y, -c0.z);
    m.position.add(c0.multiply(m.scale).applyQuaternion(m.quaternion));
    m.material = new THREE.MeshPhysicalMaterial({ color: COR_ORG[n] ?? 0xcc7766, roughness: 0.42, clearcoat: 0.5, clearcoatRoughness: 0.3, emissive: COR_ORG[n] ?? 0xcc7766, emissiveIntensity: 0.05 });
    m.renderOrder = 1; m.frustumCulled = false; orgaos[n] = { m, s0: m.scale.clone(), cor: new THREE.Color(COR_ORG[n] ?? 0xcc7766) };
  }
  // pulmões: o modelo só tem a árvore de brônquios e vasos; o volume é o casco convexo dela, alisado, em vidro rosado
  UP = uni({ uCor: { value: new THREE.Color(0xff8f9c) }, uRim: { value: 0.7 }, uBase: { value: 0.10 }, uPot: { value: 1.5 } });
  const mPul = vidro(UP, '');
  for (const n of ['pulmao_d', 'pulmao_e']) {
    const o = orgaos[n], pos = o.m.geometry.attributes.position, pts = []; for (let i = 0; i < pos.count; i += 5) pts.push(V().fromBufferAttribute(pos, i));
    let g = new ConvexGeometry(pts); g.deleteAttribute('normal'); g = alisar(g, o.m.geometry); const v = new THREE.Mesh(g, mPul); v.renderOrder = 1.5; v.frustumCulled = false; v.scale.setScalar(1.03); o.m.add(v); o.vol = v;
  }
  // braços caídos ao lado do corpo, com folga
  posar(0); const topo = ator.pos('head').y + 0.20, pe = Math.min(ator.pos('ball_l').y, ator.pos('foot_l').y); ator.altCorpo = topo - pe; U.uAlt.value = UO.uAlt.value = topo;
  pronto = true;
}
/** casco → esfera deformada: para cada direção, o raio do casco suavizado (superfície lisa em vez de facetada) */
function alisar(casco) {
  casco.computeBoundingBox(); const c = casco.boundingBox.getCenter(V()), m = new THREE.Mesh(casco, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })), rc = new THREE.Raycaster();
  const NA = 40, NB = 28, rr = []; for (let j = 0; j <= NB; j++) for (let i = 0; i < NA; i++) { const th = Math.PI * j / NB, ph = 2 * Math.PI * i / NA, d = V(Math.sin(th) * Math.cos(ph), Math.cos(th), Math.sin(th) * Math.sin(ph));
    rc.set(c, d); const h = rc.intersectObject(m)[0]; rr.push(h ? h.distance : 0.01); }
  for (let k = 0; k < 3; k++) { const o = rr.slice(); for (let j = 0; j <= NB; j++) for (let i = 0; i < NA; i++) { const q = (a, b) => o[clamp(a, 0, NB) * NA + ((b % NA) + NA) % NA]; rr[j * NA + i] = (q(j, i) * 2 + q(j - 1, i) + q(j + 1, i) + q(j, i - 1) + q(j, i + 1)) / 6; } }
  const g = new THREE.SphereGeometry(1, NA, NB), p = g.attributes.position;
  for (let k = 0; k < p.count; k++) { const d = V().fromBufferAttribute(p, k).normalize(), j = Math.round(Math.acos(clamp(d.y, -1, 1)) / Math.PI * NB), i = Math.round(((Math.atan2(d.z, d.x) + 2 * Math.PI) % (2 * Math.PI)) / (2 * Math.PI) * NA) % NA;
    const v = d.multiplyScalar(rr[j * NA + i]).add(c); p.setXYZ(k, v.x, v.y, v.z); }
  let s = mergeVertices(g.deleteAttribute('normal').deleteAttribute('uv'), 1e-6); s.computeVertexNormals(); return s;
}
function posar(queda) {
  if (Math.abs(queda - chaveQueda) < 1e-3) return; chaveQueda = queda;
  ator.reset();
  for (const s of ['l', 'r']) {
    const sg = s === 'l' ? 1 : -1, om = ator.pos('upperarm_' + s), q = ator.pos('thigh_' + s);
    ator.ik('upperarm_' + s, 'lowerarm_' + s, 'hand_' + s, V(om.x + sg * lerp(0.17, 0.09, queda), q.y - lerp(0.02, 0.10, queda), om.z + lerp(0.06, 0.12, queda)), V(sg * 0.4, 0, -1));
  }
  if (queda) { ator.dobrar('neck_01', 22 * queda).dobrar('head', 20 * queda).dobrar('spine_01', 7 * queda).dobrar('spine_03', 9 * queda); }
  ator.grupo.updateMatrixWorld(true);
  const o = n => an.cat.orgao[n].getWorldPosition(V()), b = n => ator.pos(n), mix = (a, c, k) => a.clone().lerp(c, k);
  PT = { cerebro: o('cerebro'), coracao: o('coracao'), estomago: o('estomago'), figado: o('figado'), abdomen: o('intestino_delgado'), rinsE: o('rim_d'), rinsD: o('rim_e'), pulmaoE: o('pulmao_d'), pulmaoD: o('pulmao_e'),
    olho: mix(o('olho_d'), o('olho_e'), 0.5), pescoco: b('neck_01'), costas: b('spine_01').add(V(0, 0.02, 0)), quadril: b('pelvis'),
    maoD: mix(b('hand_l'), b('middle_01_l'), 0.7), maoE: mix(b('hand_r'), b('middle_01_r'), 0.7), cotoveloD: b('lowerarm_l'), cotoveloE: b('lowerarm_r'), ombroD: b('upperarm_l'), ombroE: b('upperarm_r'),
    joelhoD: b('calf_l'), joelhoE: b('calf_r'), peD: mix(b('foot_l'), b('ball_l'), 0.5), peE: mix(b('foot_r'), b('ball_r'), 0.5), coxaD: mix(b('thigh_l'), b('calf_l'), 0.5), coxaE: mix(b('thigh_r'), b('calf_r'), 0.5),
    canelaD: mix(b('calf_l'), b('foot_l'), 0.45), canelaE: mix(b('calf_r'), b('foot_r'), 0.45), bracoD: mix(b('upperarm_l'), b('lowerarm_l'), 0.5), bracoE: mix(b('upperarm_r'), b('lowerarm_r'), 0.5) };
  PT.cabeca = PT.cerebro.clone().add(V(0, -0.02, 0)); PT.boca = PT.olho.clone().add(V(0, -0.075, 0.015)); PT.nariz = PT.olho.clone().add(V(0, -0.048, 0.022));
  PT.centro = mix(PT.coracao, PT.quadril, 0.5);
}

/**
 * Renderiza e devolve { cv, tela(nome|Vector3) -> [x, y], px (pixels por metro no foco) }.
 * foco/foco2 + mira (0..1): câmera sai de um ponto e chega no outro; dist/dist2 em metros; lado: desloca o corpo na tela (-1..1).
 */
export function render3d({ t = 0, foco = 'centro', foco2 = null, mira = 0, dist = 4.6, dist2 = null, yaw = 0, pitch = 0, lado = 0, cor = null, pele = 1, osso = 1, org = 1, so = null, luz = {}, escala = {}, apaga = {}, cinza = 0, febre = 0, manchas = 0, hemat = 0, scan = -9, verm = 0, queda = 0, tremor = 0 } = {}) {
  posar(queda);
  const P = q => (typeof q === 'string' ? PT[q] : q).clone();
  const alvo = P(foco); if (foco2) alvo.lerp(P(foco2), mira); const d = dist2 == null ? dist : lerp(dist, dist2, mira);
  cam.position.set(alvo.x + Math.sin(yaw) * Math.cos(pitch) * d, alvo.y + Math.sin(pitch) * d, alvo.z + Math.cos(yaw) * Math.cos(pitch) * d);
  cam.lookAt(alvo); cam.clearViewOffset(); if (lado) cam.setViewOffset(W, H, -lado * W / 2, 0, W, H); cam.updateMatrixWorld(true);
  ator.grupo.position.set(tremor * Math.sin(t * 61) * 0.004, tremor * Math.cos(t * 47) * 0.002, 0);
  for (const u of [U, UO, UP]) { u.uT.value = t; u.uScan.value = scan; u.uVerm.value = verm; }
  U.uCor.value.set(cor ?? 0x3fa9ff); U.uRim.value = 0.75 * pele; U.uBase.value = 0.030 * pele; U.uCinza.value = cinza; U.uFebre.value = febre; U.uManchas.value = manchas; U.uHemat.value = hemat;
  const pl = luz.pulmao ?? 0, pa = apaga.pulmao ?? 0; UP.uCor.value.set(0xff8f9c).lerp(new THREE.Color(0x7d8796), pa); UP.uRim.value = (0.35 + 0.5 * pl) * org; UP.uBase.value = (0.04 + 0.14 * pl) * org;
  UO.uRim.value = 0.30 * osso; UO.uBase.value = 0.20 * osso;
  const vis = osso > 0.01; for (const m of [...an.cat.osso, ...an.cat.dente, ...an.cat.cartilagem]) m.visible = vis;
  for (const [n, o] of Object.entries(orgaos)) {
    const g = n.replace(/_(d|e|delgado|grosso)$/, ''), l = luz[n] ?? luz[g] ?? 0, a = apaga[n] ?? apaga[g] ?? 0, e = escala[n] ?? escala[g] ?? 1;
    o.m.visible = (so ? so.includes(n) || so.includes(g) : true) && org > 0.02; const f = org * (1 - 0.78 * a);
    o.m.material.color.copy(o.cor).lerp(new THREE.Color(0x9aa4b2), a).multiplyScalar(Math.min(1, f + l) * (1 - 0.35 * clamp(l))); o.m.material.emissive.copy(o.cor).lerp(new THREE.Color(0xff1c10), clamp(l * 1.6, 0, 1));   // acende em vermelho vivo, sem lavar para o branco
    o.m.material.emissiveIntensity = (0.05 + 0.42 * l) * (1 - a) * Math.min(1, org + l); o.m.scale.copy(o.s0).multiplyScalar(e);
  }
  R3.render(cena, cam);
  const tela = q => { const v = P(q).add(ator.grupo.position).project(cam); return [(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H]; };
  return { cv: R3.domElement, tela, px: H / (2 * Math.tan(cam.fov * Math.PI / 360) * d), PT };
}
/** soma o corpo renderizado ao canvas 2D (fundo já desenhado) */
export function somar(c, cv, alfa = 1) { c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = alfa; c.drawImage(cv, 0, 0, W, H); c.restore(); }
