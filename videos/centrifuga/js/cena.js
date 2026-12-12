// Short "Centrífuga: ontem e hoje" (sem narração, sem legenda). Um protagonista: o tubo de sangue.
// 1900: laboratório à luz de lampião, centrífuga de manivela (Whipple Museum nº 6688), mão em silhueta.
// Hoje: estúdio azul-claro com grade, centrífuga de bancada com tampa que trava, mão de luva azul.
// Final: os dois tubos lado a lado e um mergulho dentro do tubo (plasma, faixa branca, glóbulos vermelhos). Loop com o 1º quadro.
import * as THREE from 'three';
import { criarMotor, brilho } from '../../core/motor.js';
import { clamp, lerp, inv, suave, suave5, entra, sai } from '../../core/util.js';
import { criarEstudio, gradeMat, AZUL } from '../../biblioteca3d/cenarios/estudio_azul/estudio.js';
import { criarMao, segurar, PINCA_FIRME, PINCA_FINA, PINCA_ABERTA } from '../../biblioteca3d/objetos/mao_luva.js';
import { centrifugaManivela, centrifugaBancada, desenharVisor, MAT } from './centrifugas.js';
import { criarLab1900, MESA } from './lab1900.js';
import { criarMicro, Y_VERM, Y_BRANCA } from './celulas.js';
import { tuboVidro, tuboColeta } from './tubos.js';
import { PLANOS, TOTAL, plano, crankAng, crankVel, rotorAng, rotorRpm, timerSeg } from './tempo.js';
export { PLANOS, TOTAL, plano };

export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 1.0, near: 0.005, far: 400, fov: 32 });
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------------------------------------ materiais das mãos
const silhueta = new THREE.ShaderMaterial({
  uniforms: { base: { value: new THREE.Color(0x0b1220) }, borda: { value: new THREE.Color(0xffa860) } },
  vertexShader: 'varying vec3 vN; varying vec3 vV; void main(){ vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position,1.0); vV = -mv.xyz; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform vec3 base, borda; varying vec3 vN; varying vec3 vV; void main(){ float f = 1.0 - max(dot(normalize(vN), normalize(vV)), 0.0); float r = pow(f, 4.0); vec3 c = base + borda * r * 0.75; gl_FragColor = vec4(c, 1.0); }',
});
const luvaAzul = new THREE.MeshPhysicalMaterial({ color: 0x4f86e8, roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.4, sheen: 0.5, sheenColor: new THREE.Color(0xb8d4ff) });
const jaleco = new THREE.MeshStandardMaterial({ color: 0xf4f6f9, roughness: 0.85 });
function vestir(mao, tipo) {
  mao.grupo.traverse(o => {
    if (!o.isMesh) return;
    if (tipo === 'silhueta') o.material = silhueta;
    else o.material = o.geometry.type === 'CylinderGeometry' && o.position.y < -0.1 ? jaleco : o.geometry.type === 'TorusGeometry' ? jaleco : luvaAzul;
    o.castShadow = true;
  });
}
const PUNHO = { d: [0.98, 1.0, 1.0, 1.0], p: { abre: -0.25, gira: 1.0, dobra: 0.7 } };

// ------------------------------------------------------------------------------------------------ montagem
let G1900, GHOJE, GMICRO, GCOMP, lab, velha, nova, maoS, maoS2, maoL, micro, tuboSolto, tuboNovoSolto, comp = {}, env1900, envHoje, est;
function ambiente1900() {
  const sc = new THREE.Scene();
  sc.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide,
    vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'varying vec3 vP; void main(){ vec3 d = normalize(vP); float h = d.y; vec3 c = mix(vec3(0.03,0.02,0.015), vec3(0.16,0.1,0.06), smoothstep(-0.4, 0.6, h)); float l = pow(max(dot(d, normalize(vec3(-0.6,0.5,0.2))), 0.0), 18.0); c += vec3(1.0,0.62,0.3) * l * 3.0; gl_FragColor = vec4(c,1.0); }' })));
  const pm = new THREE.PMREMGenerator(renderer); const t = pm.fromScene(sc, 0.02).texture; pm.dispose(); return t;
}
function montar() {
  // --- 1900
  G1900 = new THREE.Group(); scene.add(G1900);
  lab = criarLab1900(); G1900.add(lab.grupo);
  velha = centrifugaManivela(); velha.grupo.position.set(0.02, MESA, 0.06); velha.grupo.rotation.y = -0.35; G1900.add(velha.grupo);
  const presilha = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.05, 0.02), MAT.ferro); presilha.position.set(0.02, MESA - 0.02, 0.15); G1900.add(presilha);
  tuboSolto = tuboVidro(); G1900.add(tuboSolto.grupo);
  G1900.add(new THREE.HemisphereLight(0x8a7a6a, 0x3a2412, 0.9));
  const lua = new THREE.DirectionalLight(0x8fa8d8, 0.55); lua.position.set(1.4, 2.2, 1.2); lua.target.position.set(0, MESA, 0); G1900.add(lua, lua.target);
  const preench = new THREE.PointLight(0xffc890, 2.4, 3.5, 1.3); preench.position.set(0.5, MESA + 0.5, 0.7); G1900.add(preench);
  maoS = criarMao('D'); vestir(maoS, 'silhueta'); G1900.add(maoS.grupo);
  maoS2 = criarMao('E'); vestir(maoS2, 'silhueta'); G1900.add(maoS2.grupo);
  env1900 = ambiente1900();
  // --- hoje (estúdio azul): tudo o que o estúdio cria vai para o grupo GHOJE
  GHOJE = new THREE.Group(); scene.add(GHOJE);
  const antes = new Set(scene.children);
  est = criarEstudio({ scene, renderer, centroX: 0, comprimento: 60, paredeZ: -3.2, nevoa: [4, 18] });
  envHoje = scene.environment;
  scene.children.filter(c => !antes.has(c)).forEach(c => GHOJE.add(c));
  const bancada = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.9, 0.75), new THREE.MeshPhysicalMaterial({ color: 0xfafcff, roughness: 0.25, clearcoat: 0.6 })); bancada.position.set(0, 0.45, 0); bancada.castShadow = bancada.receiveShadow = true; GHOJE.add(bancada);
  const tampoB = new THREE.Mesh(new THREE.BoxGeometry(1.54, 0.03, 0.79), new THREE.MeshStandardMaterial({ color: 0x2b3a4d, roughness: 0.4 })); tampoB.position.set(0, 0.915, 0); tampoB.receiveShadow = true; GHOJE.add(tampoB);
  nova = centrifugaBancada(); nova.grupo.position.set(0, 0.93, -0.02); GHOJE.add(nova.grupo);
  const estanteN = new THREE.Group(); estanteN.position.set(0.45, 0.93, 0.12); GHOJE.add(estanteN);
  const eb = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.05, 0.06), new THREE.MeshStandardMaterial({ color: 0x2e6fbf, roughness: 0.4 })); eb.position.y = 0.025; estanteN.add(eb);
  tuboNovoSolto = tuboColeta(); GHOJE.add(tuboNovoSolto.grupo);
  maoL = criarMao('D'); vestir(maoL, 'luva'); GHOJE.add(maoL.grupo);
  // --- comparação lado a lado (fundo dividido: madeira à esquerda, azul com grade à direita)
  GCOMP = new THREE.Group(); scene.add(GCOMP);
  const fundoMad = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.9), new THREE.MeshStandardMaterial({ map: MAT.madeira.map, color: 0x7a5236, roughness: 0.6 })); fundoMad.position.set(-0.25, 0.1, -0.35); GCOMP.add(fundoMad);
  const fundoAz = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.9), gradeMat(0xa9d6fa, 'xy', [0.02, 0.1], [0.34, 0.62], [0.0003, 0.0008])); fundoAz.position.set(0.25, 0.1, -0.35); GCOMP.add(fundoAz);
  comp.velho = tuboVidro(); comp.velho.grupo.position.set(-0.03, 0, 0); comp.velho.set(1); GCOMP.add(comp.velho.grupo);
  comp.novo = tuboColeta(); comp.novo.grupo.position.set(0.03, 0, 0); comp.novo.set(1); GCOMP.add(comp.novo.grupo);
  const kL = new THREE.SpotLight(0xffc890, 3, 2, 0.6, 0.6); kL.position.set(-0.4, 0.3, 0.5); kL.target.position.set(-0.03, 0.05, 0); GCOMP.add(kL, kL.target);
  const kR = new THREE.SpotLight(0xd8ecff, 3, 2, 0.6, 0.6); kR.position.set(0.4, 0.3, 0.5); kR.target.position.set(0.03, 0.05, 0); GCOMP.add(kR, kR.target);
  const contraC = new THREE.DirectionalLight(0xffffff, 1.5); contraC.position.set(0, 0.4, -1); GCOMP.add(contraC);
  GCOMP.add(new THREE.HemisphereLight(0xffffff, 0x404040, 0.6));
  // --- micro (dentro do tubo)
  micro = criarMicro(); GMICRO = micro.grupo; scene.add(GMICRO);
}

function era(nome) {
  G1900.visible = nome === '1900'; GHOJE.visible = nome === 'hoje'; GCOMP.visible = nome === 'comp'; GMICRO.visible = nome === 'micro';
  if (nome === '1900') { scene.background = new THREE.Color(0x24180e); scene.fog = new THREE.Fog(0x24180e, 3, 8); scene.environment = env1900; scene.environmentIntensity = 1.1; renderer.toneMappingExposure = 1.3; }
  if (nome !== '1900') renderer.toneMappingExposure = 1.0;
  if (nome === 'hoje') { scene.background = new THREE.Color(AZUL); scene.fog = new THREE.Fog(AZUL, 4, 18); scene.environment = envHoje; scene.environmentIntensity = 1.0; }
  if (nome === 'comp') { scene.background = new THREE.Color(0x111111); scene.fog = null; scene.environment = envHoje; scene.environmentIntensity = 0.9; }
  if (nome === 'micro') { scene.environment = envHoje; scene.environmentIntensity = 0.5; }
}
function esconderMaos() { [maoS, maoS2, maoL].forEach(m => m.grupo.visible = false); tuboSolto.grupo.visible = false; tuboNovoSolto.grupo.visible = false; }

// ------------------------------------------------------------------------------------------------ ajudas
function olhar(p, a, fov = 32) { cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(a); cam.fov = fov; cam.updateProjectionMatrix(); }
const mundoDe = (obj, v) => { obj.updateWorldMatrix(true, false); return v.clone().applyMatrix4(obj.matrixWorld); };
/** punho fechado no cabo da manivela (cabo no eixo x do mundo da centrífuga) */
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion();
function maoNaManivela(mao) {
  const P = velha.pegadaMundo();
  velha.grupo.updateWorldMatrix(true, false);
  const X = V(-1, 0, 0).transformDirection(velha.grupo.matrixWorld), Y = V(0, 0.35, -1).normalize().transformDirection(velha.grupo.matrixWorld);
  const Z = X.clone().cross(Y).normalize(); Y.copy(Z).cross(X).normalize();
  mao.grupo.visible = true; mao.pose(PUNHO);
  _m.makeBasis(X, Y, Z); _q.setFromRotationMatrix(_m); mao.grupo.quaternion.copy(_q);
  mao.grupo.position.copy(P).sub(V(0.0, 0.082, 0.026).applyQuaternion(_q)); mao.grupo.updateMatrixWorld(true);
}

// ------------------------------------------------------------------------------------------------ 1900
function poseVelha(t, sep) { const a = crankAng(t), b = clamp(crankVel(t) / 12) ; velha.pose(a, suave(b), sep); return { a, b }; }
function sep1900(t) { return clamp(inv(9.2, 13.6, t)) ** 0.8; }

function cenaGancho(t) {                                // P1: o tubo girando deitado, câmera presa ao rotor
  era('1900'); esconderMaos();
  const tt = 12.6 + t * 0.35;                           // usa o trecho de giro forte, mais lento (câmera acompanha)
  velha.pose(crankAng(tt) * 1.0, 1, lerp(0.35, 0.95, suave(inv(0, 2.4, t))));
  lab.atualizar({ minutos: 6, t: tt });
  const c = velha.cacambas[1];
  const P = mundoDe(c.tub, V(0, -0.055, 0)), cen = mundoDe(velha.cabeca, V());
  const rad = P.clone().sub(cen).setY(0).normalize(), tg = V(-rad.z, 0, rad.x);
  // de fora e de cima, olhando para o centro: o tubo deitado fica em pé no quadro (fundo vermelho perto, plasma subindo para o centro)
  const cp = P.clone().addScaledVector(rad, 0.085).addScaledVector(tg, -0.012).add(V(0, 0.085, 0));
  olhar(cp, P.clone().addScaledVector(rad, -0.03), 34);
}
function cenaGeral(u) {                                 // P2: grua desce do lampião até a bancada
  era('1900'); esconderMaos();
  poseVelha(0, 0); lab.atualizar({ minutos: 0, t: u });
  const k = suave5(inv(0, 2.5, u));
  olhar(V(lerp(-0.55, 0.32, k), MESA + lerp(0.72, 0.36, k), lerp(0.55, 0.78, k)), V(lerp(-0.4, 0.02, k), MESA + lerp(0.25, 0.12, k), lerp(-0.12, 0.04, k)), 34);
}
function cenaEncaixe(u) {                               // P3: a mão desce o tubo de vidro dentro do tubo de latão
  era('1900'); esconderMaos();
  velha.pose(0.4, 0, 0); lab.atualizar({ minutos: 1, t: u + 3 });
  const c = velha.cacambas[1];
  c.vidro.grupo.visible = u > 2.15;
  const boca = mundoDe(c.tub, V(0, 0.0, 0)), dentro = mundoDe(c.tub, V(0, -0.092 + 0.0015, 0));
  const k = suave(inv(0.2, 2.15, u));
  const base = dentro.clone().add(V(0, lerp(0.16, 0, k), 0));
  if (u <= 2.15) { tuboSolto.grupo.visible = true; tuboSolto.grupo.position.copy(base); tuboSolto.grupo.scale.setScalar(0.96); tuboSolto.grupo.rotation.set(0, 0, lerp(0.25, 0, k)); tuboSolto.set(0, u); }
  const topo = base.clone().add(V(0, 0.094, 0));
  if (u < 2.6) segurar(maoS2, topo, V(1, 0, 0.2).normalize(), V(0, 0, -1), u < 2.15 ? PINCA_FIRME : PINCA_ABERTA, PINCA_FIRME);
  const d = lerp(0.36, 0.27, suave(inv(0, 3, u)));
  olhar(boca.clone().add(V(0.12, 0.1, d)), boca.clone().add(V(0, -0.02, 0)), 30);
}
function cenaManivela(u) {                              // P4: a mão gira a manivela, cada vez mais rápido; os tubos deitam
  era('1900'); esconderMaos();
  const t = 8 + u; poseVelha(t, sep1900(t)); lab.atualizar({ minutos: 2 + u, t });
  maoNaManivela(maoS);
  const cen = mundoDe(velha.grupo, V(0.06, 0.13, 0)), ang = lerp(1.65, 0.95, suave(inv(0, 3, u)));
  const rr = lerp(0.62, 0.8, suave(inv(1.2, 3, u)));
  olhar(cen.clone().add(V(Math.sin(ang) * rr, lerp(-0.08, -0.03, u / 3), Math.cos(ang) * rr)), cen.clone().add(V(0, 0.03, 0)), lerp(40, 36, suave(inv(1.2, 3, u))));
}
function cenaRelogio(u) {                               // P5: o relógio corre (10 min em 3 s); recua até a manivela que não para
  era('1900'); esconderMaos();
  const t = 11 + u; poseVelha(t, sep1900(t)); lab.atualizar({ minutos: 5 + u * 3.3, t, chamaK: 1 - 0.15 * u / 3 });
  maoNaManivela(maoS);
  const R = mundoDe(lab.rel, V()), M = mundoDe(velha.grupo, V(0.09, 0.115, 0));
  const k = suave5(inv(0.9, 3, u));
  const alvo = R.clone().lerp(M, k), dist = lerp(0.11, 0.62, k);
  olhar(alvo.clone().add(V(lerp(0.0, 0.25, k), lerp(dist, 0.08, k), lerp(0.03, 0.5, k))), alvo, lerp(30, 34, k));
}

// ------------------------------------------------------------------------------------------------ hoje
function poseNova(t, extra = {}) {
  const rpm = rotorRpm(t), ang = rotorAng(t), b = suave(clamp(rpm / 1500));
  const s = clamp(inv(29.2, 32.4, t)) ** 0.8;
  nova.pose({ ang, bascula: b, sep: s, t, ...extra });
  return { rpm, ang };
}
const TAMPA = t => { // aberta até 21, fecha 21–21.6; abre 25.2–25.8; fecha 27.4–28; abre 32.6–33
  if (t < 21) return 1; if (t < 21.6) return 1 - suave(inv(21, 21.6, t)); if (t < 25.2) return 0; if (t < 25.8) return suave(inv(25.2, 25.8, t)); if (t < 27.4) return 1; if (t < 28) return 1 - suave(inv(27.4, 28, t)); if (t < 32.6) return 0; return suave(inv(32.6, 33, t));
};
function visor(t) {
  const rpm = rotorRpm(t);
  if (t > 23.2 && t < 25.6) desenharVisor({ alarme: true, pisca: Math.floor(t * 4) % 2 === 0 });
  else desenharVisor({ rpm, tempo: timerSeg(t), fim: t > 32.4 });
  const bip = t > 23.2 && t < 25.6 ? (Math.floor(t * 4) % 2 === 0 ? 1 : 0) : 0;
  nova.botoes[1].material.emissiveIntensity = bip * 1.5; nova.botoes[0].material.emissiveIntensity = rpm > 5 ? 0.8 : 0.1;
}
/** quantos tubos estão no rotor: cada caçamba tem 6; a caçamba 2 (oposta à 0) só ganha o 6º tubo na correção */
function ocupacao(t) {
  for (const c of nova.cacambas) c.ocupado.forEach(tb => tb.grupo.visible = true);
  if (t < 19.2) nova.cacambas[0].ocupado[5].grupo.visible = false;      // a mão coloca este tubo no plano 7
  if (t < 26.6) nova.cacambas[2].ocupado[5].grupo.visible = false;      // e o par dele só na correção
}
function cenaHojeGeral(u) {                             // P6: dolly lateral revelando a centrífuga
  era('hoje'); esconderMaos();
  const t = 14 + u; poseNova(t, { abre: TAMPA(t) }); visor(t); ocupacao(t);
  est.ajustarSol(V(0, 1, 0), 1.2);
  const k = suave(inv(0, 3, u));
  olhar(V(lerp(-1.75, -0.75, k), lerp(1.35, 1.5, k), lerp(1.05, 1.45, k)), V(lerp(-0.02, 0.03, k), lerp(1.06, 1.1, k), 0), 32);
}
function cenaCarga(u) {                                 // P7: de cima, a mão de luva põe o 6º tubo na caçamba
  era('hoje'); esconderMaos();
  const t = 17 + u; poseNova(t, { abre: 1 }); visor(t); ocupacao(t);
  est.ajustarSol(V(0, 1.1, 0), 0.8);
  const alvoTb = nova.cacambas[0].ocupado[5].grupo;
  const fim = mundoDe(alvoTb, V(0, 0.104, 0)), ini = V(0.45, 0.93 + 0.17, 0.12);
  const k = suave(inv(0.4, 2.2, u));
  if (u < 2.2) { tuboNovoSolto.grupo.visible = true; const p = ini.clone().lerp(fim, k).add(V(0, Math.sin(k * Math.PI) ** 0.7 * 0.3, 0)); tuboNovoSolto.grupo.position.copy(p).add(V(0, -0.104 * 0.92, 0)); tuboNovoSolto.grupo.scale.setScalar(0.92); tuboNovoSolto.set(0, u); segurar(maoL, p.clone().add(V(0, 0.012, 0)), V(0, 0, -1), V(1, 0, 0.35), PINCA_FIRME); }
  else if (u < 3.2) { const p = fim.clone().add(V(0.02 * suave(inv(2.2, 3.2, u)), 0.012 + 0.12 * suave(inv(2.3, 3.2, u)), 0.05 * suave(inv(2.3, 3.2, u)))); segurar(maoL, p, V(0, 0, -1), V(1, 0, 0.35), PINCA_ABERTA, PINCA_FIRME); }
  const cen = mundoDe(nova.rotor, V());
  const kd = suave(inv(0, 4, u));
  olhar(V(lerp(0.62, 0.48, kd), lerp(1.78, 1.66, kd), lerp(0.82, 0.62, kd)), V(lerp(0.17, 0.08, kd), 1.12, 0.03), 34);
}
function cenaDeseq(u) {                                 // P8: tampa trava, acelera, treme e para; visor pisca DESEQUILÍBRIO
  era('hoje'); esconderMaos();
  const t = 21 + u, rpm = rotorRpm(t), trem = clamp(inv(21.8, 23.0, t)) * (1 - clamp(inv(23.4, 24.6, t)));
  poseNova(t, { abre: TAMPA(t), tremor: 3.5 * trem }); visor(t); ocupacao(t);
  est.ajustarSol(V(0, 1.1, 0.2), 0.8);
  const vis = mundoDe(nova.visor, V());
  const k = suave(inv(2.0, 3.6, u)), sh = trem * 0.004;
  const largo = V(0.4, 1.55, 1.55), perto = vis.clone().add(V(0.03, 0.12, 0.6));
  const p = largo.clone().lerp(perto, k).add(V(Math.sin(t * 47) * sh, Math.cos(t * 39) * sh, 0));
  olhar(p, V(0, 1.12, 0.05).lerp(vis, k), lerp(34, 30, k));
}
function cenaCorrecao(u) {                              // P9: a mão põe o tubo que faltava na caçamba oposta
  era('hoje'); esconderMaos();
  const t = 25 + u; poseNova(t, { abre: TAMPA(t) }); visor(t); ocupacao(t);
  est.ajustarSol(V(0, 1.1, 0), 0.8);
  const alvoTb = nova.cacambas[2].ocupado[5].grupo;
  const fim = mundoDe(alvoTb, V(0, 0.104, 0)), ini = fim.clone().add(V(-0.12, 0.22, 0.18));
  const k = suave(inv(0.5, 1.6, u));
  if (u < 1.6) { tuboNovoSolto.grupo.visible = true; const p = ini.clone().lerp(fim, k); tuboNovoSolto.grupo.position.copy(p).add(V(0, -0.104 * 0.92, 0)); tuboNovoSolto.grupo.scale.setScalar(0.92); tuboNovoSolto.set(0, u); segurar(maoL, p.clone().add(V(0, 0.012, 0)), V(0, 0, -1), V(1, 0, 0.35), PINCA_FIRME); }
  else if (u < 2.4) { const p = fim.clone().add(V(0, 0.012 + 0.15 * suave(inv(1.7, 2.4, u)), 0.06 * suave(inv(1.7, 2.4, u)))); segurar(maoL, p, V(0, 0, -1), V(1, 0, 0.35), PINCA_ABERTA, PINCA_FIRME); }
  const cen = mundoDe(nova.rotor, V());
  olhar(cen.clone().add(V(-0.02, 0.5, 0.2)), cen.clone().add(V(-0.04, 0, 0)), 32);
}
function cenaGiro(u) {                                  // P10: o giro de hoje visto de cima: janela da tampa + marca inteira; no fim desce ao visor
  era('hoje'); esconderMaos();
  const t = 28 + u; poseNova(t, { abre: TAMPA(t) }); visor(t); ocupacao(t);
  est.ajustarSol(V(0, 1.1, 0), 0.8);
  const meio = mundoDe(nova.grupo, V(0, nova.H + 0.05, 0.1)), vis = mundoDe(nova.visor, V());
  const a = lerp(-0.32, 0.32, suave(inv(0, 3.8, u))), k = suave(inv(3.6, 5, u)), d = lerp(0.74, 0.66, suave(inv(0, 3.6, u)));
  const pCima = meio.clone().add(V(Math.sin(a) * d * 0.58, d * 0.81, Math.cos(a) * d * 0.58)), pVis = vis.clone().add(V(0.03, 0.12, 0.6));
  olhar(pCima.lerp(pVis, k), meio.clone().lerp(vis, k), 34);
}

// ------------------------------------------------------------------------------------------------ comparação e micro
function cenaComparar(u) {                              // P11: os dois tubos lado a lado, push-in no de hoje
  era('comp'); esconderMaos();
  comp.velho.set(1, u); comp.novo.set(1, u);
  comp.novo.grupo.rotation.y = lerp(Math.PI * 0.9, 0, suave(inv(1.0, 3.2, u)));   // primeiro a etiqueta com a marca, depois a janela com as camadas
  const k = suave(inv(1.2, 5, u));
  olhar(V(lerp(0, 0.03, k), lerp(0.055, 0.045, k), lerp(0.36, 0.12, k)), V(lerp(0, 0.03, k), lerp(0.05, 0.04, k), 0), 30);
}
function cenaMicro(u) {                                 // P12: desce pelo plasma, faixa branca e glóbulos vermelhos
  era('micro'); esconderMaos(); micro.animar(u);
  const y = lerp(62, -5, suave(inv(0.2, 5.6, u)) * 0.92 + inv(0.2, 5.6, u) * 0.08);
  micro.nevoa(scene, y);
  const a = u * 0.12;
  olhar(V(Math.sin(a) * 14, y, Math.cos(a) * 14 + 6), V(0, y - 18, 0), 50);
}

export function atualizar(t) {
  const pl = plano(t), u = t - pl.t0;
  switch (pl.id) {
    case 'gancho': cenaGancho(u); break;
    case 'geral': cenaGeral(u); break;
    case 'encaixe': cenaEncaixe(u); break;
    case 'manivela': cenaManivela(u); break;
    case 'relogio': cenaRelogio(u); break;
    case 'hoje': cenaHojeGeral(u); break;
    case 'carga': cenaCarga(u); break;
    case 'deseq': cenaDeseq(u); break;
    case 'correcao': cenaCorrecao(u); break;
    case 'giro': cenaGiro(u); break;
    case 'comparar': cenaComparar(u); break;
    case 'micro': cenaMicro(u); break;
    case 'fecho': cenaGancho(0); break;
  }
}
export function efeitos(t) {
  const pl = plano(t);
  const subs = ['gancho', 'relogio', 'giro', 'deseq', 'fecho'].includes(pl.id) ? 6 : pl.id === 'manivela' ? 4 : 2;
  let flash = 0;
  if (pl.id === 'micro') flash = Math.max(1 - clamp((t - pl.t0) / 0.5), clamp((t - (pl.t1 - 0.35)) / 0.35)) * 0.9;
  if (pl.id === 'fecho') flash = 1 - clamp((t - pl.t0) / 0.4);
  if (pl.id === 'hoje') flash = 0.8 * (1 - clamp((t - pl.t0) / 0.3));
  return { subs, flash };
}
export async function construir() { montar(); return { total: TOTAL }; }
