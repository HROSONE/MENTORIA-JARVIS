// Short "O triângulo que não pode existir": a peça de tubo de aço da foto do dono (triângulo de Penrose de verdade).
// O truque físico (como nas esculturas reais, ex. East Perth 1999): as três barras andam em X, depois Y, depois Z;
// a ponta final P3 fica na MESMA linha de visão da ponta inicial P0, só que mais perto da câmera. Do "ponto mágico"
// elas se sobrepõem e o triângulo parece fechado. A barra de cima afina (perspectiva forçada) para P3 e P0 terem o mesmo tamanho na tela.
// Sem narração e sem texto: só a marca HRYZ ANIMATION (gravada na barra e no chão). Sem tremor de câmera.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { criarMotor, canvasTex } from '../../core/motor.js';
import { clamp, lerp, inv, suave, mulberry32 } from '../../core/util.js';

export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 1.0, near: 0.05, far: 200, fov: 13 });
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------------------------------------ linha do tempo
export const PLANOS = [
  { id: 'gancho', t0: 0, t1: 3 }, { id: 'premissa', t0: 3, t1: 8 },
  { id: 'curva', t0: 8, t1: 13.5 }, { id: 'tomba', t0: 13.5, t1: 18.5 }, { id: 'plana', t0: 18.5, t1: 23 },
  { id: 'revela', t0: 23, t1: 31 }, { id: 'loop', t0: 31, t1: 34 },
];
export const TOTAL = 34;
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];
export const T_X = [11.9, 16.9, 21.4];                 // os três "✗" (tentativas que falham)

// ------------------------------------------------------------------------------------------------ geometria do truque
const L = 1.0, W = 0.09;                                // distância entre os cantos e largura do tubo (m)
const P0 = V(-0.55, W / 2, -0.35), P1 = P0.clone().add(V(L, 0, 0)), P2 = P1.clone().add(V(0, L, 0)), P3 = P2.clone().add(V(0, 0, L));
const DIR = V(1, 1, 1).normalize();                     // P0 → P3 é exatamente esta direção
const D_CAM = 7.2;                                      // distância de P3 até o ponto mágico
const MAGICO = P3.clone().addScaledVector(DIR, D_CAM);
const OLHO = P3.clone().addScaledVector(DIR, 1.25);                 // onde a câmera-fantasma aparece na revelação (na mesma linha)
const S3 = MAGICO.distanceTo(P3) / MAGICO.distanceTo(P0); // quanto a ponta de perto afina (~0,81)
const CENTRO = P0.clone().add(P1).add(P2).multiplyScalar(1 / 3);
const ALVO_MAGICO = CENTRO.clone().add(V(0, 0.02, 0));

// ------------------------------------------------------------------------------------------------ estúdio azul em grade
function estudio() {
  const azul = new THREE.Color(0x1c4b96);
  scene.background = new THREE.Color(0x1a4690);
  scene.fog = new THREE.Fog(0x1a4690, 9, 26);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShaderMaterial({
    fog: true, lights: false,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { cor: { value: azul }, linha: { value: new THREE.Color(0x7fb2ff) }, sombra: { value: null } }]),
    vertexShader: `varying vec3 vP;
#include <fog_pars_vertex>
      void main(){ vP = (modelMatrix * vec4(position,1.0)).xyz; vec4 mvPosition = viewMatrix * vec4(vP,1.0); gl_Position = projectionMatrix * mvPosition;
#include <fog_vertex>
}`,
    fragmentShader: `uniform vec3 cor; uniform vec3 linha; varying vec3 vP;
#include <fog_pars_fragment>

      float grade(vec2 p, float passo, float esp){ vec2 g = abs(fract(p / passo - 0.5) - 0.5) * passo; vec2 w = fwidth(p) * 0.9 + esp; vec2 l = 1.0 - smoothstep(vec2(0.0), w, g); return max(l.x, l.y); }
      void main(){
        float fina = grade(vP.xz, 0.25, 0.002), grossa = grade(vP.xz, 1.0, 0.006);
        vec3 c = mix(cor, linha, fina * 0.35 + grossa * 0.6);
        c *= 0.82 + 0.25 * exp(-dot(vP.xz, vP.xz) * 0.08);                 // luz no centro do estúdio
        gl_FragColor = vec4(c, 1.0);
#include <fog_fragment>
}`,
  }));
  chao.rotation.x = -Math.PI / 2; scene.add(chao);
  // sombra da peça num plano à parte (só a sombra, por cima da grade)
  const pegaSombra = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.ShadowMaterial({ opacity: 0.42 }));
  pegaSombra.rotation.x = -Math.PI / 2; pegaSombra.position.y = 0.001; pegaSombra.receiveShadow = true; scene.add(pegaSombra);
  // parede do fundo em grade (dá o "estúdio"), longe
  const parede = new THREE.Mesh(new THREE.PlaneGeometry(80, 30), chao.material.clone());
  parede.material.uniforms.cor.value = new THREE.Color(0x163d7d);
  parede.material.vertexShader = chao.material.vertexShader;
  parede.material.fragmentShader = chao.material.fragmentShader.replace('grade(vP.xz, 0.25, 0.002), grossa = grade(vP.xz, 1.0, 0.006)', 'grade(vP.xy, 0.25, 0.002), grossa = grade(vP.xy, 1.0, 0.006)').replace('dot(vP.xz, vP.xz)', 'dot(vP.xy, vP.xy)');
  parede.position.set(0, 15, -9); scene.add(parede);
  const parede2 = parede.clone(); parede2.material = parede.material.clone(); parede2.material.fragmentShader = parede.material.fragmentShader.replace(/vP\.xy/g, 'vP.zy');
  parede2.rotation.y = Math.PI / 2; parede2.position.set(-9, 15, 0); scene.add(parede2);
  // carimbo HRYZ no chão (canto da grade)
  const tex = canvasTex(1024, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = 'rgba(160,200,255,0.55)'; g.font = '900 150px Inter, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('HRYZ ANIMATION', w / 2, h / 2); });
  carimbo = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 0.5), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }));
  carimbo.rotation.set(-Math.PI / 2, 0, Math.PI / 4); carimbo.position.set(0.95, 0.002, 0.95); scene.add(carimbo);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.9;
  const sol = new THREE.DirectionalLight(0xffffff, 2.4); sol.position.set(-2.2, 5.5, 2.8); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -2.5, right: 2.5, top: 2.5, bottom: -2.5, near: 0.5, far: 14 }); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.01;
  scene.add(sol, sol.target);
  scene.add(new THREE.HemisphereLight(0xcfe0ff, 0x1a3b75, 0.7));
}

// ------------------------------------------------------------------------------------------------ aço escovado (riscos de lixa ao longo da barra, manchas de solda nos cantos)
function texAco() {
  const r = mulberry32(5);
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#9da3aa'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const y = r() * h, x = r() * w, c = 130 + r() * 90 | 0; g.strokeStyle = `rgba(${c},${c + 4},${c + 10},${0.08 + r() * 0.18})`; g.lineWidth = 0.6 + r() * 1.4; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 40 + r() * 240, y + (r() - 0.5) * 1.5); g.stroke(); }
    for (let i = 0; i < 26; i++) { const x = r() * w, y = r() * h, s = 6 + r() * 26; g.fillStyle = `rgba(60,58,56,${0.06 + r() * 0.12})`; g.fillRect(x, y, s * 2.5, s * 0.6); }   // manchas escuras (lixa/solda)
  }, { repete: true });
}

// ------------------------------------------------------------------------------------------------ peça
let peca, braco3, curva, tampa3, gravacao, aco, carimbo;
function barra(comp, eixo) {
  const g = new RoundedBoxGeometry(eixo === 'x' ? comp : W, eixo === 'y' ? comp : W, eixo === 'z' ? comp : W, 3, 0.008);
  // uv ao longo do comprimento (os riscos acompanham a barra)
  const pos = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < pos.count; i++) { const a = eixo === 'x' ? pos.getX(i) : eixo === 'y' ? pos.getY(i) : pos.getZ(i); const b = eixo === 'x' ? pos.getY(i) + pos.getZ(i) : pos.getX(i) + pos.getZ(i); uv.setXY(i, a * 0.9, b * 2.5); }
  return g;
}
function construirPeca() {
  aco = new THREE.MeshStandardMaterial({ map: texAco(), color: 0xffffff, metalness: 0.92, roughness: 0.36, envMapIntensity: 1.1 });
  peca = new THREE.Group(); scene.add(peca);
  const a1 = new THREE.Mesh(barra(L + W, 'x'), aco); a1.position.copy(P0.clone().add(P1).multiplyScalar(0.5));
  const a2 = new THREE.Mesh(barra(L + W, 'y'), aco); a2.position.copy(P1.clone().add(P2).multiplyScalar(0.5));
  // braço 3: afina de 1 (em P2) até S3 (em P3) e gira em volta de P2 (para a tentativa "tomba")
  braco3 = new THREE.Group(); braco3.position.copy(P2); peca.add(braco3);
  const g3 = barra(L + W, 'z'); const p3 = g3.attributes.position;
  for (let i = 0; i < p3.count; i++) { const z = p3.getZ(i), k = clamp((z + L / 2) / L), s = lerp(1, S3, k); p3.setX(i, p3.getX(i) * s); p3.setY(i, p3.getY(i) * s); }
  g3.computeVertexNormals();
  const a3 = new THREE.Mesh(g3, aco); a3.position.set(0, 0, L / 2); braco3.add(a3);
  peca.add(a1, a2);
  peca.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  // a marca gravada a laser na face da frente da barra de baixo
  const tex = canvasTex(1024, 128, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = 'rgba(40,42,46,0.85)'; g.font = '800 74px Inter, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('HRYZ ANIMATION', w / 2, h / 2 + 4); });
  gravacao = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.062), new THREE.MeshStandardMaterial({ map: tex, transparent: true, depthWrite: false, metalness: 0.6, roughness: 0.6 }));
  gravacao.position.copy(a1.position).add(V(0.05, 0, W / 2 + 0.0015)); peca.add(gravacao);
  // tentativa 1: a barra de cima "curva" que desce e fecha de verdade em P0 (tubo de seção quadrada)
  const cv = new THREE.CubicBezierCurve3(P2.clone(), P2.clone().add(V(0, 0, 0.95)), P0.clone().add(V(-0.05, 0.25, 0.95)), P0.clone().add(V(-0.0, 0, 0)));
  curva = new THREE.Mesh(new THREE.TubeGeometry(cv, 90, W * 0.7, 4, false), aco); curva.visible = false; curva.castShadow = true;
  curva.geometry.rotateX(0); scene.add(curva);
  return { a1, a2, a3 };
}

// ------------------------------------------------------------------------------------------------ linha vermelha que caminha pela peça
let linha, cabeca, matLinha, curvaLinha, compLinha;
function caminhoPadrao(fora = W * 0.85) {
  const off = DIR.clone().multiplyScalar(fora);                       // um pouco à frente da barra (lado da câmera)
  return [P0, P1, P2, P3].map(p => p.clone().add(off));
}
function criarLinha() {
  matLinha = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, depthTest: true,
    uniforms: { u0: { value: 0 }, u1: { value: 0 }, cor: { value: new THREE.Color(1.0, 0.12, 0.08) } },
    vertexShader: 'varying float vU; void main(){ vU = uv.x; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform float u0, u1; uniform vec3 cor; varying float vU;
      void main(){ if (vU < u0 || vU > u1) discard; float k = smoothstep(u0, u0 + 0.12, vU); gl_FragColor = vec4(cor * (1.4 + 1.2 * smoothstep(u1 - 0.02, u1, vU)), 0.35 + 0.65 * k); }`,
  });
  linha = new THREE.Mesh(new THREE.BufferGeometry(), matLinha); linha.renderOrder = 5; scene.add(linha);
  cabeca = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 12), new THREE.MeshBasicMaterial({ color: 0xff3b2a })); scene.add(cabeca);
  const brilho = new THREE.Sprite(new THREE.SpriteMaterial({ map: canvasTex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,90,70,1)'); gr.addColorStop(1, 'rgba(255,40,30,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); }), blending: THREE.AdditiveBlending, depthWrite: false }));
  brilho.scale.setScalar(0.16); cabeca.add(brilho);
}
let caminhoAtual = '';
function definirCaminho(pts, chave) {
  if (chave === caminhoAtual) return; caminhoAtual = chave;
  curvaLinha = new THREE.CurvePath();
  for (let i = 0; i < pts.length - 1; i++) curvaLinha.add(new THREE.LineCurve3(pts[i], pts[i + 1]));
  linha.geometry.dispose(); linha.geometry = new THREE.TubeGeometry(curvaLinha, 240, 0.0085, 8, false);
  compLinha = curvaLinha.getLength();
}
/** mostra a linha de u0 a u1 (0..1 do caminho) e a cabeça em u1 */
function mostrarLinha(u0, u1, vis = true) {
  linha.visible = cabeca.visible = vis && u1 > 0.001;
  matLinha.uniforms.u0.value = u0; matLinha.uniforms.u1.value = u1;
  if (vis) cabeca.position.copy(curvaLinha.getPointAt(clamp(u1, 0, 1)));
}

// ------------------------------------------------------------------------------------------------ o "✗" (duas barras vermelhas na frente da câmera) e a câmera-fantasma da revelação
let xis, camFantasma, raio;
function criarXisEFantasma() {
  xis = new THREE.Group();
  const m = new THREE.MeshBasicMaterial({ color: 0xff2a1f, transparent: true, depthTest: false });
  for (const a of [Math.PI / 4, -Math.PI / 4]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.006, 0.001), m); b.rotation.z = a; xis.add(b); }
  xis.position.set(0, 0.02, -0.6); xis.renderOrder = 50; xis.visible = false; cam.add(xis);
  // câmera-fantasma (onde está o "olho" no ponto mágico) e o raio de visão tracejado até P0
  camFantasma = new THREE.Group();
  const corpo = new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.22, 0.2, 3, 0.03), new THREE.MeshStandardMaterial({ color: 0x1b1d22, metalness: 0.4, roughness: 0.4 }));
  const lente = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.085, 0.16, 32), new THREE.MeshStandardMaterial({ color: 0x0b0c0e, metalness: 0.6, roughness: 0.25 }));
  lente.rotation.x = Math.PI / 2; lente.position.z = -0.17;
  camFantasma.scale.setScalar(0.7); camFantasma.add(corpo, lente);
  const luz = new THREE.Mesh(new THREE.SphereGeometry(0.018, 12, 8), new THREE.MeshBasicMaterial({ color: 0xff2a1f })); luz.position.set(0.12, 0.08, -0.1); camFantasma.add(luz);
  camFantasma.position.copy(OLHO); camFantasma.lookAt(P0); camFantasma.rotateY(Math.PI); camFantasma.visible = false; scene.add(camFantasma);
  raio = new THREE.Group();
  const total = OLHO.distanceTo(P0), n = Math.floor(total / 0.09), mr = new THREE.MeshBasicMaterial({ color: 0xff3b2a, transparent: true });
  for (let i = 0; i < n; i++) {
    const d = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.05, 8), mr);
    d.position.copy(OLHO.clone().lerp(P0, (i + 0.5) / n)); d.quaternion.setFromUnitVectors(V(0, 1, 0), DIR); raio.add(d);
  }
  raio.visible = false; scene.add(raio);
  // marcadores nas duas pontas que se "encontram"
  for (const p of [P0, P3]) { const s = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.006, 8, 48), new THREE.MeshBasicMaterial({ color: 0xff3b2a, transparent: true })); s.position.copy(p); s.quaternion.setFromUnitVectors(V(0, 0, 1), DIR); s.visible = false; raio.add(s); }
}

export async function construir() {
  estudio(); construirPeca(); criarLinha(); criarXisEFantasma();
  window.__dbg = { scene, cam, peca, S3, MAGICO };
  return { total: TOTAL };
}

// ------------------------------------------------------------------------------------------------ câmera
const C_ORB = V(CENTRO.x, 0.45, CENTRO.z);
function orbitaEm(c, ang, afast = 1, sobe = 0) {                  // gira o ponto mágico em volta do eixo vertical que passa por c
  const rel = MAGICO.clone().sub(c).applyAxisAngle(V(0, 1, 0), ang).multiplyScalar(afast); rel.y += sobe;
  return c.clone().add(rel);
}
const C_PLANO = CENTRO.clone().addScaledVector(DIR, P3.clone().sub(CENTRO).dot(DIR));   // centro da peça achatada (plano por P3)
function orbita(ang, afast = 1, sobe = 0) {                     // gira o ponto mágico em volta do eixo vertical da peça
  const rel = MAGICO.clone().sub(C_ORB).applyAxisAngle(V(0, 1, 0), ang).multiplyScalar(afast); rel.y += sobe;
  return C_ORB.clone().add(rel);
}
function olhar(p, a, fov) { cam.position.copy(p); cam.lookAt(a); if (Math.abs(cam.fov - fov) > 1e-4) { cam.fov = fov; cam.updateProjectionMatrix(); } }

// ------------------------------------------------------------------------------------------------ estado por instante
const N_FLAT = new THREE.Matrix4();
function achatar(k) {                                           // k = 1 normal, k → 0 a peça vira uma folha perpendicular à linha de visão
  const n = DIR, s = 1 - k, m = new THREE.Matrix4().set(
    1 - s * n.x * n.x, -s * n.x * n.y, -s * n.x * n.z, 0,
    -s * n.y * n.x, 1 - s * n.y * n.y, -s * n.y * n.z, 0,
    -s * n.z * n.x, -s * n.z * n.y, 1 - s * n.z * n.z, 0, 0, 0, 0, 1);
  const t1 = new THREE.Matrix4().makeTranslation(-P3.x, -P3.y, -P3.z), t2 = new THREE.Matrix4().makeTranslation(P3.x, P3.y, P3.z);   // achata na direção da câmera, para cima (nada entra no chão)
  peca.matrixAutoUpdate = false; peca.matrix.copy(t2).multiply(m).multiply(t1); peca.matrixWorldNeedsUpdate = true;
}
export function atualizar(t) {
  const pl = plano(t);
  // reset
  achatar(1); braco3.rotation.set(0, 0, 0); braco3.visible = true; curva.visible = false;
  xis.visible = false; camFantasma.visible = false; raio.visible = false; carimbo.visible = pl.id !== 'revela';
  let u0 = 0, u1 = 0, visLinha = true;
  const padrao = caminhoPadrao();
  switch (pl.id) {
    case 'gancho': case 'loop': {
      definirCaminho(padrao.concat([padrao[0].clone().add(P1.clone().sub(P0).multiplyScalar(0.999))]), 'loopx');      // P0→P1→P2→P3 e de novo "P0"→P1 (parece contínuo)
      const k = pl.id === 'gancho' ? inv(0.15, 2.9, t) : inv(31.1, 33.9, t);
      u1 = suave(k) * 1.0; u0 = Math.max(0, u1 - 0.55);
      const f = pl.id === 'gancho' ? lerp(13.6, 12.6, suave(inv(0, 3, t))) : lerp(12.2, 13.6, suave(inv(31, 34, t)));
      const p = pl.id === 'loop' ? orbita(lerp(0.32, 0, suave(inv(31, 32.4, t))), lerp(1.12, 1, suave(inv(31, 32.4, t)))) : MAGICO;
      olhar(p, ALVO_MAGICO, f); break;
    }
    case 'premissa': {
      // do ponto mágico, a câmera só gira (sem sair do lugar) seguindo a cabeça da linha em close: a ilusão se mantém
      definirCaminho(padrao, 'padrao');
      u1 = lerp(0.02, 0.999, suave(inv(3.2, 7.6, t))); u0 = Math.max(0, u1 - 0.35);
      const ponta = curvaLinha.getPointAt(clamp(u1)); const alvo = ALVO_MAGICO.clone().lerp(ponta, suave(inv(3, 3.8, t)) * (1 - suave(inv(7.4, 8, t)) * 0.6));
      olhar(MAGICO, alvo, lerp(12.6, 8.2, suave(inv(3, 4, t)) * (1 - suave(inv(7.3, 8, t))))); break;
    }
    case 'curva': {
      // hipótese 1: a barra de cima é curva e desce para fechar de verdade → do ponto mágico já parece errado; de lado, escancarado
      const kc = suave(inv(8.4, 9.6, t)) * (1 - suave(inv(12.8, 13.4, t)));
      braco3.visible = kc < 0.5; curva.visible = kc >= 0.5;
      definirCaminho([padrao[0], padrao[1], padrao[2]].concat(curvaPts(W * 0.85)), 'curva');
      u1 = kc > 0.5 ? lerp(0, 1, suave(inv(9.6, 11.2, t))) : 0; u0 = 0; visLinha = kc > 0.5;
      const ang = lerp(0, 0.85, suave(inv(10.4, 11.6, t))) * (1 - suave(inv(12.6, 13.4, t)));
      olhar(orbitaEm(CENTRO, ang, lerp(1, 1.08, suave(inv(10.4, 11.6, t)))), ALVO_MAGICO.clone().lerp(CENTRO, ang / 0.85), 13.2);
      xis.visible = t > T_X[0] && t < T_X[0] + 0.85; break;
    }
    case 'tomba': {
      // hipótese 2: a barra de cima dobra no canto e desce até o chão → o triângulo deforma na frente da câmera
      const kt = suave(inv(14.0, 15.4, t)) * (1 - suave(inv(17.8, 18.4, t)));
      braco3.rotation.x = 0.62 * kt;
      definirCaminho(padrao, 'padrao');
      u1 = lerp(0, 1, suave(inv(15.0, 16.6, t))) * (t < 17.8 ? 1 : 0); u0 = 0;
      const fe = lerp(13.2, 9.5, suave(inv(15.2, 16.6, t))) * 1;
      olhar(orbita(lerp(0, -0.25, suave(inv(15.5, 16.8, t))) * (1 - suave(inv(17.8, 18.4, t)))), ALVO_MAGICO.clone().lerp(P2, 0.25 * suave(inv(15.2, 16.6, t))), lerp(fe, 13.2, suave(inv(17.6, 18.4, t))));
      xis.visible = t > T_X[1] && t < T_X[1] + 0.85; break;
    }
    case 'plana': {
      // hipótese 3: é só um desenho (a peça achatada como uma folha) → do ponto mágico igual; girando, é uma folha sem volume
      const kp = suave(inv(18.8, 19.6, t)) * (1 - suave(inv(22.3, 22.9, t)));
      achatar(lerp(1, 0.02, kp));
      visLinha = false;
      const ang = lerp(0, 0.95, suave(inv(19.7, 21.0, t))) * (1 - suave(inv(22.0, 22.9, t)));
      olhar(orbitaEm(C_PLANO, ang, 1.0), ALVO_MAGICO.clone().lerp(C_PLANO, ang / 0.95), 13.2);
      xis.visible = t > T_X[2] && t < T_X[2] + 0.85; break;
    }
    case 'revela': {
      // a resposta: a câmera sai do ponto mágico e orbita; a ponta de cima termina no ar, perto de onde estava o "olho";
      // um raio tracejado mostra que P0 e P3 estão na mesma linha de visão
      definirCaminho(padrao, 'padrao'); visLinha = false;
      // vista perpendicular à linha de visão, de cima e de trás: a linha P0 → P3 → olho fica exatamente na vertical da tela
      const meio = P0.clone().lerp(OLHO, 0.5);
      const c = V(1, -2, 1).normalize();                                     // c · DIR = 0 e a projeção de DIR vira o "para cima" da tela
      const pLado = meio.clone().addScaledVector(c, -5.2);
      const k = suave(inv(23.2, 26.4, t));
      const pCam = MAGICO.clone().lerp(pLado, k); pCam.addScaledVector(V(DIR.z, 0, -DIR.x).normalize(), Math.sin(k * Math.PI) * 2.2);   // sai em arco do ponto mágico
      const giro = lerp(-0.12, 0.22, suave(inv(26.2, 30.8, t)));            // gira devagar em volta da própria linha de visão (ela continua vertical)
      const pFinal = meio.clone().add(pCam.clone().sub(meio).applyAxisAngle(DIR, giro * k));
      olhar(pFinal, ALVO_MAGICO.clone().lerp(meio, k), lerp(13.2, 38, k));
      camFantasma.visible = t > 24.6; raio.visible = t > 25.6;
      const kr = clamp((t - 25.6) / 1.4);
      raio.children.forEach((d, i) => { if (d.geometry.type === 'TorusGeometry') { d.visible = t > 26.8; d.material.opacity = 0.6 + 0.4 * Math.sin(t * 7); } else d.visible = i / raio.children.length < kr; });
      break;
    }
  }
  mostrarLinha(u0, u1, visLinha);
  // o ✗ entra com um pequeno "pulo" de escala
  if (xis.visible) { const tx = T_X.find(x => t > x && t < x + 0.85) ?? t; const k = clamp((t - tx) / 0.12); xis.scale.setScalar(lerp(1.6, 1, k)); xis.children.forEach(b => (b.material.opacity = 1 - clamp((t - tx - 0.6) / 0.25))); }
}
function curvaPts(fora) {
  const cv = new THREE.CubicBezierCurve3(P2.clone(), P2.clone().add(V(0, 0, 0.95)), P0.clone().add(V(-0.05, 0.25, 0.95)), P0.clone());
  return cv.getSpacedPoints(30).slice(1).map(p => p.add(DIR.clone().multiplyScalar(fora * 0.9)));
}

export function efeitos(t) {
  let flash = 0;
  for (const x of T_X) if (t > x && t < x + 0.14) flash = Math.max(flash, 0.22 * (1 - (t - x) / 0.14));
  const corte = PLANOS.some(p => p.t0 > 0 && Math.abs(t - p.t0) < 0.06);
  return { flash, subs: corte ? 3 : 1 };
}
