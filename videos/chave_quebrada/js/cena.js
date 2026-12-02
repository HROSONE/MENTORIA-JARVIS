// Short "A chave quebrou dentro" (sem narração, sem legenda; só a marca e o adesivo de aviso).
// Estúdio azul claro com grade de linhas (pedido do dono). Uma porta de pé no estúdio, com espelho, maçaneta e cilindro de pinos.
// A chave gira para o lado errado e quebra; a pinça não pega; a bucha amolece no maçarico, entra no rasgo, envolve o pedaço
// quebrado (corte em raio X), endurece e sai puxando o pedaço. O último quadro é igual ao primeiro (loop). Sem tremor de câmera.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { criarMotor, canvasTex, texFumaca } from '../../core/motor.js';
import { clamp, lerp, inv, suave, mulberry32 } from '../../core/util.js';
import { materialPH } from '../../biblioteca3d/polyhaven/ph.js';
import { mm, MAT, topoChave, QUEBRA, criarChave, criarFechadura, criarBucha, criarMassa, criarMacarico, criarPinca, criarCaixa, criarMao, criarRelogio } from './objetos.js';

export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 1.0, near: 0.001, far: 60, fov: 30 });
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------------------------------------ linha do tempo
export const PLANOS = [
  { id: 'gancho', t0: 0, t1: 2.4 }, { id: 'quebra', t0: 2.4, t1: 6.8 }, { id: 'olha', t0: 6.8, t1: 8.4 },
  { id: 'pinca', t0: 8.4, t1: 11.2 }, { id: 'caixa', t0: 11.2, t1: 14 }, { id: 'fogo', t0: 14, t1: 19 },
  { id: 'insere', t0: 19, t1: 21.4 }, { id: 'raiox', t0: 21.4, t1: 25.4 }, { id: 'espera', t0: 25.4, t1: 28.2 },
  { id: 'puxa', t0: 28.2, t1: 31 }, { id: 'sai', t0: 31, t1: 34 },
  { id: 'banc', t0: 100, t1: 200 },                                // bancada de teste (fora do vídeo)
];
export const TOTAL = 34;
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];
export const T_QUEBRA = 5.4, T_ACENDE = 14.35, T_ENCOSTA = 20.25;

// ------------------------------------------------------------------------------------------------ lugares
const F = V(0, 1.0, 0.012);                                     // centro da face do miolo (a porta começa em z = 0)
const PED = V(0.42, 0, 0.28);                                   // pedestal com o maçarico e a caixa
const ALT_PED = 0.9;

// ------------------------------------------------------------------------------------------------ estúdio azul claro em grade
let fundoX;
const AZUL = 0x9fd0f7, AZUL_CHAO = 0xa9d6fa, LINHA = 0xffffff;
function gradeMat(cor, plano = 'xz', passo = [0.25, 1.0], forca = [0.4, 0.75], esp = [0.002, 0.006]) {
  return new THREE.ShaderMaterial({
    fog: true,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { cor: { value: new THREE.Color(cor) }, linha: { value: new THREE.Color(LINHA) } }]),
    vertexShader: `varying vec3 vP;
#include <fog_pars_vertex>
      void main(){ vP = (modelMatrix * vec4(position,1.0)).xyz; vec4 mvPosition = viewMatrix * vec4(vP,1.0); gl_Position = projectionMatrix * mvPosition;
#include <fog_vertex>
}`,
    fragmentShader: `uniform vec3 cor; uniform vec3 linha; varying vec3 vP;
#include <fog_pars_fragment>

      float grade(vec2 p, float passo, float e){ vec2 g = abs(fract(p / passo - 0.5) - 0.5) * passo; vec2 w = fwidth(p) * 0.9 + e; vec2 l = 1.0 - smoothstep(vec2(0.0), w, g); return max(l.x, l.y); }
      void main(){
        vec2 p = vP.${plano};
        float fina = grade(p, ${passo[0].toFixed(5)}, ${esp[0].toFixed(5)}), grossa = grade(p, ${passo[1].toFixed(5)}, ${esp[1].toFixed(5)});
        vec3 c = mix(cor, linha, fina * ${forca[0].toFixed(3)} + grossa * ${forca[1].toFixed(3)});
        gl_FragColor = vec4(c, 1.0);
#include <fog_fragment>
}`,
  });
}
function ambienteEstudio() {
  // reflexo de estúdio claro: céu em degradê azul claro + 3 caixas de luz brancas (o cromo e o latão ficam claros e limpos)
  const sc = new THREE.Scene();
  const esf = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 24), new THREE.ShaderMaterial({ side: THREE.BackSide,
    vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'varying vec3 vP; void main(){ float h = normalize(vP).y; vec3 c = mix(vec3(0.42,0.6,0.78), vec3(0.75,0.87,0.98), smoothstep(-0.6, 0.05, h)); c = mix(c, vec3(1.0), smoothstep(0.35, 1.0, h) * 0.6); gl_FragColor = vec4(c, 1.0); }' }));
  sc.add(esf);
  for (const [p, w, h, i] of [[[0, 6, 4], 7, 3, 3.2], [[6, 2, 2], 3, 5, 2.2], [[-6, 3, -1], 3, 4, 1.6], [[0, 1.5, 7], 6, 1.2, 1.4]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(i, i, i), side: THREE.DoubleSide }));
    m.position.set(...p); m.lookAt(0, 0, 0); sc.add(m);
  }
  const pm = new THREE.PMREMGenerator(renderer); return pm.fromScene(sc, 0.02).texture;
}
function estudio() {
  scene.background = new THREE.Color(AZUL);
  scene.fog = new THREE.Fog(AZUL, 6, 22);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), gradeMat(AZUL_CHAO, 'xz')); chao.rotation.x = -Math.PI / 2; scene.add(chao);
  const pegaSombra = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.ShadowMaterial({ opacity: 0.22, color: 0x1d4f91 }));
  pegaSombra.rotation.x = -Math.PI / 2; pegaSombra.position.y = 0.001; pegaSombra.receiveShadow = true; scene.add(pegaSombra);
  const parede = new THREE.Mesh(new THREE.PlaneGeometry(80, 30), gradeMat(0x98cbf5, 'xy')); parede.position.set(0, 15, -5); scene.add(parede);
  const parede2 = new THREE.Mesh(new THREE.PlaneGeometry(80, 30), gradeMat(0x98cbf5, 'zy')); parede2.rotation.y = Math.PI / 2; parede2.position.set(-6, 15, 0); scene.add(parede2);
  // fundo do raio X: papel milimetrado azul claro logo atrás da fechadura (só nos planos de raio X)
  fundoX = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.4), gradeMat(0xb8defb, 'zy', [0.001, 0.005], [0.35, 0.7], [0.00004, 0.00008]));
  fundoX.rotation.y = Math.PI / 2; fundoX.position.set(-0.03, F.y, F.z); fundoX.material.fog = false; fundoX.visible = false; scene.add(fundoX);
  // luz clara de estúdio
  scene.environment = ambienteEstudio(); scene.environmentIntensity = 1.0;
  const sol = new THREE.DirectionalLight(0xffffff, 2.2); sol.position.set(1.6, 3.6, 2.6); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -1.4, right: 1.4, top: 2.4, bottom: -0.2, near: 0.5, far: 9 }); sol.shadow.bias = -0.0003; sol.shadow.normalBias = 0.004;
  sol.target.position.set(0, 0.9, 0); scene.add(sol, sol.target);
  scene.add(new THREE.HemisphereLight(0xe8f4ff, 0x6d93b8, 0.9));
  const contra = new THREE.DirectionalLight(0xcfe6ff, 0.8); contra.position.set(-2, 2, -1); scene.add(contra);
}

// ------------------------------------------------------------------------------------------------ montagem
let porta, fech, chave, bucha, massa, mac, pinca, caixa, maoD, maoE, relogio, fumaca, pedestal, carimbo;
const puxado = new THREE.Group();                                 // tudo que sai junto no fim: toco da chave + plástico
function montar() {
  estudio();
  // porta de madeira em pé, com batente
  porta = new THREE.Group(); scene.add(porta);
  const madeira = materialPH('oak_veneer_01', { rep: [1, 2] });
  const folha = new THREE.Mesh(new RoundedBoxGeometry(0.82, 2.04, 0.04, 3, 0.004), madeira); folha.position.set(-0.34, 1.02, -0.02); folha.castShadow = folha.receiveShadow = true; porta.add(folha);
  const bat = madeira.clone(); bat.color = new THREE.Color(0xe9e2d6);
  for (const [w, h, x, y] of [[0.07, 2.12, -0.79, 1.06], [0.07, 2.12, 0.11, 1.06], [0.97, 0.07, -0.34, 2.085]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.11), bat); b.position.set(x, y, -0.02); b.castShadow = b.receiveShadow = true; porta.add(b); }
  // fechadura
  fech = criarFechadura(); fech.grupo.position.copy(F); scene.add(fech.grupo);
  fech.grupo.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  chave = criarChave(); fech.grupo.add(chave.grupo);
  fech.grupo.add(puxado); chave.grupo.remove(chave.toco); puxado.add(chave.toco);
  bucha = criarBucha(); fech.grupo.add(bucha.grupo);
  massa = criarMassa(bucha.matQ); puxado.add(massa.grupo);
  // pedestal branco com o maçarico e a caixa
  pedestal = new THREE.Mesh(new RoundedBoxGeometry(0.36, ALT_PED, 0.36, 4, 0.01), new THREE.MeshStandardMaterial({ color: 0xf6f9fc, roughness: 0.6 }));
  pedestal.position.set(PED.x, ALT_PED / 2, PED.z); pedestal.castShadow = pedestal.receiveShadow = true; scene.add(pedestal);
  mac = criarMacarico(); mac.grupo.position.set(PED.x - 0.08, ALT_PED, PED.z + 0.05); mac.grupo.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(mac.grupo);
  caixa = criarCaixa(); caixa.grupo.position.set(PED.x + 0.06, ALT_PED, PED.z - 0.08); caixa.grupo.rotation.y = -0.25; scene.add(caixa.grupo);
  pinca = criarPinca(); scene.add(pinca.grupo);
  maoD = criarMao('D'); maoE = criarMao('E'); scene.add(maoD.grupo, maoE.grupo);
  [maoD, maoE].forEach(m => m.grupo.traverse(o => { if (o.isMesh) o.castShadow = true; }));
  relogio = criarRelogio(); maoE.grupo.add(relogio.grupo);
  relogio.grupo.position.set(0, -0.03, -0.026); relogio.grupo.rotation.set(0, Math.PI, 0); relogio.grupo.scale.set(1, 1, 1);
  // fumacinha do plástico quente
  fumaca = new THREE.Group(); scene.add(fumaca);
  const r = mulberry32(4);
  for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texFumaca(), transparent: true, depthWrite: false, opacity: 0, color: 0xf0f4f8 })); s.userData = { fase: r(), lado: (r() - 0.5) }; fumaca.add(s); }
}

// ------------------------------------------------------------------------------------------------ mão segurando algo pela pinça (polegar + indicador)
const _m = new THREE.Matrix4();
function base(x, y) { const X = x.clone().normalize(), Y = y.clone().addScaledVector(X, -y.dot(X)).normalize(); return new THREE.Matrix4().makeBasis(X, Y, X.clone().cross(Y)); }
/** coloca a mão com o ponto de pinça em `pontoW`, o eixo indicador→polegar em `eixoW` e a palma virada o mais perto possível de `palmaW` */
function segurar(mao, pontoW, eixoW, palmaW, pose) {
  mao.grupo.visible = true;
  mao.grupo.position.set(0, 0, 0); mao.grupo.quaternion.identity(); mao.pose(pose);
  const pc = mao.pinca();
  const q = new THREE.Quaternion().setFromRotationMatrix(base(eixoW, palmaW).multiply(base(pc.eixo, V(0, 0, 1)).invert()));
  mao.grupo.quaternion.copy(q); mao.grupo.position.copy(pontoW).sub(pc.ponto.clone().applyQuaternion(q)); mao.grupo.updateMatrixWorld(true);
}
// poses achadas por busca (pontas do polegar e do indicador a 7 mm = diâmetro da bucha; a 3 mm = espessura da cabeça da chave)
const PINCA_FINA = { d: [0, 0.8, 0.85, 0.9], d2: [[0.5, 1.3, 0.91], null, null, null], p: { abre: -0.6, gira: 0.3, dobra: 0.15 } };
const PINCA_CHAVE = { d: [0, 0.8, 0.85, 0.9], d2: [[0.6, 1.1, 0.77], null, null, null], p: { abre: -0.6, gira: 0.6, dobra: 0 } };
const PINCA_ABERTA = { d: [0, 0.5, 0.55, 0.6], d2: [[0.3, 0.6, 0.4], null, null, null], p: { abre: -0.15, gira: 0.3, dobra: 0 } };

// ------------------------------------------------------------------------------------------------ câmera
function olhar(p, a, fov) {
  cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(a);
  const d = p.distanceTo(a); cam.near = Math.max(0.0005, d * 0.03); cam.far = Math.max(8, d * 400);
  if (fov) cam.fov = fov; cam.updateProjectionMatrix();
}
const W = (x, y, z) => F.clone().add(V(x, y, z));                 // ponto relativo à fechadura
// enquadramento do gancho = último quadro (loop)
const CAM_GANCHO = { p: W(-0.058, -0.028, 0.088), a: W(0.003, 0.0, 0.014), fov: 30 };

// ------------------------------------------------------------------------------------------------ estado por instante
function modoRaioX(on) {
  fech.raioX.visible = on; fundoX.visible = on;
  fech.externo.visible = !on; porta.visible = !on;
  scene.background.setHex(on ? 0xb8defb : AZUL);
}
/** bucha na fechadura, puxada `d` metros para fora (d = 0: ponta encostada na face) */
function buchaNaFechadura(d, k = { derreter: 1, apertar: 1 }) {
  bucha.grupo.visible = true; bucha.grupo.position.set(0, 0, d + mm(1.2) * (1 - k.apertar) * 0); bucha.grupo.rotation.set(0, 0, 0);
  Object.assign(bucha.est, k); bucha.aplicar();
  puxado.position.z = d;
}
function maoNaBucha(extra = V()) {
  // polegar em cima, indicador embaixo, dedos apontando para a porta, perto da aba da bucha
  const pt = bucha.grupo.localToWorld(V(0, 0, mm(24)));
  segurar(maoD, pt.add(extra), V(0, 1, 0), V(-0.6, 0, -1), PINCA_FINA);
}
function pinosPelaChave(desloc) {                                // desloc (m) = quanto a chave já saiu
  const dmm = desloc * 1000;
  fech.posicionarPinos(p => { const X = p + dmm; return X >= QUEBRA && X <= 30 ? topoChave(X) : null; });
}

export function atualizar(t) {
  const pl = plano(t);
  // reset
  modoRaioX(false);
  chave.grupo.visible = true; chave.cabeca.visible = true; chave.cabeca.position.set(0, 0, 0); chave.cabeca.rotation.set(0, 0, 0);
  fech.grupo.add(bucha.grupo); bucha.grupo.visible = false; bucha.est.derreter = 0; bucha.est.apertar = 0; bucha.aplicar(); bucha.quente(0);
  massa.encher(0); puxado.position.set(0, 0, 0);
  pinca.grupo.visible = false; maoD.grupo.visible = false; maoE.grupo.visible = false; relogio.grupo.visible = false;
  mac.acender(0, t); fumaca.visible = false;
  pinosPelaChave(0);

  switch (pl.id) {
    case 'gancho': case 'sai': {
      // a bucha sai do buraco trazendo o pedaço de chave grudado na ponta
      chave.cabeca.visible = false; massa.encher(1);
      const d = pl.id === 'gancho' ? lerp(mm(8), mm(22), suave(inv(0, 2.3, t))) : lerp(0, mm(8), suave(inv(31.4, 34, t)));
      buchaNaFechadura(d); bucha.quente(0); maoNaBucha();
      const k = pl.id === 'gancho' ? suave(inv(0, 2.4, t)) : 1 - suave(inv(31, 34, t)) * 0;
      const fim = pl.id === 'sai' ? suave(inv(31, 33.2, t)) : 1;
      const p = CAM_GANCHO.p.clone().add(V(-0.012, -0.004, 0.02).multiplyScalar(pl.id === 'gancho' ? k : (1 - fim) * 2));
      olhar(p, CAM_GANCHO.a, CAM_GANCHO.fov); break;
    }
    case 'quebra': {
      // a mão gira a chave para o lado errado, força, e a cabeça quebra
      const forca = suave(inv(3.2, 5.2, t)), tremor = t > 4.3 && t < T_QUEBRA ? Math.sin(t * 38) * 0.012 * inv(4.3, 5.3, t) : 0;
      let giro = -0.32 * forca + tremor, sai = 0;
      if (t >= T_QUEBRA) { giro = -0.32 - 0.25 * suave(inv(T_QUEBRA, T_QUEBRA + 0.12, t)); sai = mm(4) * suave(inv(T_QUEBRA, T_QUEBRA + 0.15, t)) + 0.05 * suave(inv(5.8, 6.7, t)); }
      chave.cabeca.rotation.z = giro; chave.cabeca.position.z = sai;
      const pt = chave.cabeca.localToWorld(V(0, mm(2), mm(16))), ex = V(1, 0, 0).applyQuaternion(chave.cabeca.getWorldQuaternion(new THREE.Quaternion()));
      segurar(maoD, pt, ex, V(0, -0.7, -1).applyAxisAngle(V(0, 0, 1), giro), PINCA_CHAVE);
      const k = suave(inv(2.4, 5.0, t));
      olhar(W(lerp(-0.2, -0.085, k), lerp(0.09, 0.03, k), lerp(0.42, 0.17, k)), W(lerp(0.03, 0.008, k), lerp(0.02, 0.0, k), 0.01), 30); break;
    }
    case 'olha': {
      // o pedaço ficou rente, lá dentro
      chave.cabeca.visible = false;
      const k = suave(inv(6.8, 8.4, t));
      olhar(W(lerp(0.022, 0.012, k), lerp(0.012, 0.006, k), lerp(0.06, 0.032, k)), W(0, 0.0005, 0), 30); break;
    }
    case 'pinca': {
      // a pinça tenta duas vezes e escorrega: não tem onde agarrar
      chave.cabeca.visible = false; pinca.grupo.visible = true;
      const tenta = (a) => { const ent = suave(inv(a, a + 0.55, t)), fecha = suave(inv(a + 0.6, a + 0.8, t)), sai = suave(inv(a + 0.85, a + 1.05, t)); return { prof: ent * (1 - sai), fecha: fecha * (1 - suave(inv(a + 1.1, a + 1.3, t))), sai }; };
      const e = t < 9.9 ? tenta(8.6) : tenta(9.95);
      const dir = V(0.35, 0.2, 1).normalize();
      pinca.grupo.position.copy(W(0, mm(1.5), mm(1.5) - mm(2.5) * e.prof + mm(10) * e.sai).addScaledVector(dir, mm(30) * (1 - e.prof)));
      pinca.grupo.lookAt(pinca.grupo.position.clone().add(dir));
      pinca.abrir(lerp(0.5, 0.05, e.fecha));
      const k = suave(inv(8.4, 11.2, t));
      olhar(W(lerp(-0.03, -0.022, k), lerp(0.02, 0.016, k), lerp(0.075, 0.06, k)), W(0.002, 0.001, 0), 30); break;
    }
    case 'caixa': {
      // de cima: a mão pega uma bucha da caixinha
      chave.cabeca.visible = false;
      scene.add(bucha.grupo); const topo = caixa.grupo.localToWorld(V(mm(10), mm(18), mm(5)));
      const sobe = suave(inv(12.3, 13.6, t)), chega = suave(inv(11.3, 12.2, t));
      const pt = topo.clone().add(V(0, 0.1 * sobe, 0.06 * sobe));
      bucha.grupo.visible = true; bucha.grupo.position.copy(pt.clone().add(V(0, 0, 0))); bucha.grupo.rotation.set(0, Math.PI / 2 - 0.25, 0);
      bucha.grupo.position.add(V(-mm(14), 0, 0).applyEuler(bucha.grupo.rotation));
      const ptMao = pt.clone().add(V(0, 0.12 * (1 - chega), 0));
      segurar(maoD, ptMao, V(0, 1, 0).cross(V(0, 0, 1).applyEuler(bucha.grupo.rotation)).normalize(), V(-1, -0.6, -0.3), chega < 1 ? PINCA_ABERTA : PINCA_FINA);
      bucha.grupo.visible = chega >= 0.999;                       // antes da mão chegar, a bucha é uma das que estão na caixa
      const k = suave(inv(11.2, 14, t));
      olhar(topo.clone().add(V(lerp(-0.04, 0.02, k), lerp(0.34, 0.3, k), lerp(0.24, 0.3, k))), topo.clone().add(V(0, 0.05 * k, 0.02 * k)), 30); break;
    }
    case 'fogo': {
      // o maçarico acende; a ponta da bucha amolece na chama
      chave.cabeca.visible = false;
      const kAc = clamp((t - T_ACENDE) / 0.25);
      mac.acender(kAc, t, t > T_ACENDE && t < T_ACENDE + 0.25 ? 1 : 0);
      mac.gatilho.position.y = mm(206) - mm(3) * (t > T_ACENDE - 0.15 ? 1 : 0);
      scene.add(bucha.grupo); const bico = mac.grupo.localToWorld(mac.BICO.clone());
      const entra = suave(inv(14.5, 15.3, t));
      const ponta = bico.clone().add(V(0.038, 0.0005, 0)).add(V(0.02, 0.05, -0.04).multiplyScalar(1 - entra));
      const eixo = V(0.3, 0.62, -0.72).normalize();                 // da ponta para a mão (para cima e para trás: a mão não tapa a câmera)
      bucha.grupo.visible = true; bucha.grupo.position.copy(ponta); bucha.grupo.lookAt(ponta.clone().add(eixo));
      const kd = suave(inv(15.2, 18.6, t)); bucha.est.derreter = kd; bucha.aplicar(); bucha.quente(kd);
      segurar(maoD, bucha.grupo.localToWorld(V(0, 0, mm(25))), V(0, 1, 0).cross(eixo).normalize().negate(), eixo.clone().negate(), PINCA_FINA);
      const k = suave(inv(15.6, 17.4, t));
      const alvoA = mac.grupo.localToWorld(V(mm(70), mm(150), 0));
      olhar(alvoA.clone().lerp(ponta, k).add(V(lerp(0.3, -0.01, k), lerp(0.12, 0.025, k), lerp(0.42, 0.085, k))), alvoA.clone().lerp(ponta, k).add(V(-mm(8) * k, 0, 0)), 30); break;
    }
    case 'insere': {
      // a ponta mole vai até o buraco e é apertada contra o pedaço quebrado
      chave.cabeca.visible = false;
      const vem = suave(inv(19.0, T_ENCOSTA, t)), ap = suave(inv(T_ENCOSTA, T_ENCOSTA + 0.6, t));
      buchaNaFechadura(mm(35) * (1 - vem) - mm(0.6) * ap, { derreter: 1, apertar: ap }); bucha.quente(1);
      bucha.grupo.position.x = mm(6) * (1 - vem); bucha.grupo.position.y = mm(10) * (1 - vem);
      massa.encher(ap * 0.25);
      maoNaBucha();
      const k = suave(inv(19, 21.4, t));
      olhar(CAM_GANCHO.p.clone().add(V(-0.015, 0.006, 0.03).multiplyScalar(1 - k)), CAM_GANCHO.a, 30); break;
    }
    case 'raiox': case 'puxa': {
      // corte em raio X: o plástico entra no rasgo e abraça a ponta quebrada; depois esfria e sai puxando
      chave.cabeca.visible = false; modoRaioX(true);
      const enche = pl.id === 'raiox' ? suave(inv(21.8, 24.6, t)) : 1;
      const d = pl.id === 'puxa' ? mm(34) * suave(inv(28.9, 30.9, t)) : 0;
      buchaNaFechadura(d - mm(0.6), { derreter: 1, apertar: 1 }); massa.encher(enche);
      bucha.quente(pl.id === 'raiox' ? 1 : lerp(0.25, 0, suave(inv(28.2, 28.8, t))));
      pinosPelaChave(d);
      const k = pl.id === 'raiox' ? suave(inv(21.4, 25.4, t)) : suave(inv(28.2, 31, t));
      const cz = pl.id === 'raiox' ? lerp(-0.009, -0.011, k) : lerp(-0.011, 0.0, k);
      olhar(W(lerp(0.145, 0.135, k), 0.0065, cz), W(0, 0.0065, cz), 30); break;
    }
    case 'banc': {
      const i = Math.floor(t - 100), vista = [V(0.25, 0.02, 0.05), V(0.02, 0.25, 0.08), V(-0.18, 0.05, 0.18), V(0.05, -0.2, 0.1), V(0, 0.02, 0.25), V(0.2, 0.1, -0.05)][i % 6];
      chave.cabeca.visible = i >= 6; massa.encher(1);
      if (i < 6) { buchaNaFechadura(mm(10)); maoNaBucha(); olhar(W(0, 0, 0.03).add(vista), W(0, 0, 0.03), 40); }
      else { const pt = chave.cabeca.localToWorld(V(0, mm(2), mm(16))); segurar(maoD, pt, V(1, 0, 0), V(0, -0.7, -1), PINCA_CHAVE); olhar(W(0, 0, 0.02).add(vista), W(0, 0, 0.02), 40); }
      break;
    }
    case 'espera': {
      // a mão segura firme; a fumaça some; o plástico perde o brilho; a outra mão, apoiada na porta, mostra o relógio correndo
      chave.cabeca.visible = false; massa.encher(1);
      buchaNaFechadura(-mm(0.6)); const temp = lerp(1, 0.25, suave(inv(25.4, 28.2, t))); bucha.quente(temp);
      maoNaBucha(); relogio.grupo.visible = true; relogio.hora(lerp(0, 120, suave(inv(26.6, 28.1, t))));
      maoE.grupo.visible = true; maoE.pose({ d: [0.08, 0.1, 0.12, 0.15], p: { abre: 0.25, gira: 0.1, dobra: 0.1 } });
      maoE.grupo.quaternion.setFromRotationMatrix(base(V(0.55, 1, 0), V(0, 0, -1)).multiply(base(V(0, 1, 0), V(0, 0, 1)).invert()));
      maoE.grupo.position.copy(W(-0.1, -0.13, 0.004)); maoE.grupo.updateMatrixWorld(true);
      fumaca.visible = true;
      const base0 = W(0, mm(4), mm(6));
      fumaca.children.forEach((s, i) => { const f = ((t * 0.5 + s.userData.fase) % 1); s.position.copy(base0).add(V(s.userData.lado * mm(8) + Math.sin(t * 2 + i) * mm(3) * f, f * 0.05, f * mm(10))); s.scale.setScalar(mm(8) + f * 0.025); s.material.opacity = 0.35 * Math.sin(f * Math.PI) * temp; });
      if (t < 26.6) { const k = suave(inv(25.4, 26.6, t)); olhar(W(lerp(-0.045, -0.04, k), lerp(0.03, 0.022, k), lerp(0.07, 0.06, k)), W(0.0, 0.002, 0.006), 30); }
      else { const k = suave(inv(26.6, 28.2, t)); const rw = relogio.grupo.getWorldPosition(V()); olhar(rw.clone().add(V(lerp(0.03, 0.02, k), lerp(0.05, 0.035, k), lerp(0.13, 0.1, k))), rw, 30); }
      break;
    }
  }
}

export function efeitos(t) {
  let flash = 0;
  if (t > T_QUEBRA && t < T_QUEBRA + 0.12) flash = 0.35 * (1 - (t - T_QUEBRA) / 0.12);
  if (t > T_ACENDE && t < T_ACENDE + 0.1) flash = Math.max(flash, 0.12 * (1 - (t - T_ACENDE) / 0.1));
  const corte = PLANOS.some(p => p.t0 > 0 && Math.abs(t - p.t0) < 0.06) || Math.abs(t - 26.6) < 0.06;
  return { flash, subs: corte ? 3 : 1 };
}

export async function construir() {
  montar();
  return { total: TOTAL };
}
