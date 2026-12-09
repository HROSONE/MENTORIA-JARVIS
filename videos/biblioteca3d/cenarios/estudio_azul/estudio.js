// Estúdio azul-claro neutro com linhas em grade (chão e parede), névoa até o horizonte, luz clara de estúdio com sombra que segue o objeto.
// Nasceu na "Chave quebrada" e foi extraído para a biblioteca. Metros. Chão em y=0, parede de fundo em z = paredeZ.
import * as THREE from 'three';
import { canvasTex } from '../../../core/motor.js';

export const AZUL = 0x9fd0f7, AZUL_CHAO = 0xa9d6fa, AZUL_PAREDE = 0x98cbf5, LINHA = 0xffffff, AZUL_MARCA = 0x1d4f91;

/** material de grade (linha fina + linha grossa) num plano ('xz' chão, 'xy' parede, 'zy' lateral), com névoa */
export function gradeMat(cor, plano = 'xz', passo = [0.25, 1.0], forca = [0.4, 0.75], esp = [0.002, 0.006]) {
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
#include <colorspace_fragment>
#include <fog_fragment>
}`,
  });
}

/** reflexo de estúdio claro: céu em degradê azul-claro + caixas de luz brancas */
export function ambienteEstudio(renderer) {
  const sc = new THREE.Scene();
  const esf = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 24), new THREE.ShaderMaterial({ side: THREE.BackSide,
    vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'varying vec3 vP; void main(){ float h = normalize(vP).y; vec3 c = mix(vec3(0.42,0.6,0.78), vec3(0.75,0.87,0.98), smoothstep(-0.6, 0.05, h)); c = mix(c, vec3(1.0), smoothstep(0.35, 1.0, h) * 0.6); gl_FragColor = vec4(c, 1.0); }' }));
  sc.add(esf);
  for (const [p, w, h, i] of [[[0, 6, 4], 7, 3, 3.2], [[6, 2, 2], 3, 5, 2.2], [[-6, 3, -1], 3, 4, 1.6], [[0, 1.5, 7], 6, 1.2, 1.4]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(i, i, i), side: THREE.DoubleSide }));
    m.position.set(...p); m.lookAt(0, 0, 0); sc.add(m);
  }
  return new THREE.PMREMGenerator(renderer).fromScene(sc, 0.02).texture;
}

/** texto pintado no chão, legível por quem olha de +z para −z (topo do texto aponta para −z), centrado em (x, z) */
export function textoNoChao(texto, { x, z, alt = 0.5, cor = 'rgba(29,79,145,0.75)', larg = 2 * alt * Math.max(2, texto.length * 0.55), peso = 900, eixo = 'x' }) {
  const tex = canvasTex(1024, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = cor; g.font = `${peso} 170px Inter, Arial`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(texto, w / 2, h / 2 + 8); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(larg, alt * 1.6), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, fog: true }));
  m.matrixAutoUpdate = false;
  // eixo 'x': texto corre ao longo de +x, topo para −z (lido de +z). eixo 'z': corre ao longo de +z, topo para +x (lido de trás de quem voa para +x)
  if (eixo === 'x') m.matrix.makeBasis(new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 0, -1), new THREE.Vector3(0, 1, 0)); else m.matrix.makeBasis(new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0));
  m.matrix.setPosition(x, 0.003, z); m.matrixWorldNeedsUpdate = true;
  return m;
}

/**
 * Monta o estúdio na cena. `centroX`/`comprimento`: faixa de chão e parede (o objeto voa ao longo de x).
 * Devolve { sol, ajustarSol(centro, meia), macro(on), faixas(distancias) }.
 */
export function criarEstudio({ scene, renderer, centroX = 20, comprimento = 140, paredeZ = -8, nevoa = [10, 46] }) {
  scene.background = new THREE.Color(AZUL);
  scene.fog = new THREE.Fog(AZUL, nevoa[0], nevoa[1]);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(comprimento, 70), gradeMat(AZUL_CHAO, 'xz')); chao.rotation.x = -Math.PI / 2; chao.position.set(centroX, 0, 0); scene.add(chao);
  const pegaSombra = new THREE.Mesh(new THREE.PlaneGeometry(comprimento, 30), new THREE.ShadowMaterial({ opacity: 0.2, color: AZUL_MARCA }));
  pegaSombra.rotation.x = -Math.PI / 2; pegaSombra.position.set(centroX, 0.001, 0); pegaSombra.receiveShadow = true; scene.add(pegaSombra);
  const parede = new THREE.Mesh(new THREE.PlaneGeometry(comprimento, 40), gradeMat(AZUL_PAREDE, 'xy')); parede.position.set(centroX, 20, paredeZ); scene.add(parede);
  // papel milimetrado grande logo atrás da ação (só nos planos de perto): grade de 2 cm e 10 cm
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), gradeMat(0xb4dafa, 'xy', [0.02, 0.1], [0.34, 0.62], [0.0003, 0.0008])); fundo.position.set(0, 1.3, -0.9); fundo.visible = false; scene.add(fundo);
  scene.environment = ambienteEstudio(renderer); scene.environmentIntensity = 1.0;
  const sol = new THREE.DirectionalLight(0xffffff, 2.2); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0003; sol.shadow.normalBias = 0.004;
  scene.add(sol, sol.target);
  scene.add(new THREE.HemisphereLight(0xe8f4ff, 0x6d93b8, 0.9));
  const contra = new THREE.DirectionalLight(0xcfe6ff, 0.8); contra.position.set(-2, 2, -1); scene.add(contra);
  const faixasG = new THREE.Group(); scene.add(faixasG);
  const _c = new THREE.Vector3();
  function ajustarSol(centro, meia = 1.6) {
    sol.target.position.copy(centro); sol.position.copy(centro).add(_c.set(1.6, 3.6, 2.6).multiplyScalar(1));
    Object.assign(sol.shadow.camera, { left: -meia, right: meia, top: meia, bottom: -meia, near: 0.5, far: 10 }); sol.shadow.camera.updateProjectionMatrix();
    sol.target.updateMatrixWorld();
  }
  /** faixas de fita no chão a cada `passo` metros, com o número pintado ao lado (legível da câmera lateral) */
  function faixas(ate, passo = 5, z = 1.15) {
    for (let d = passo; d <= ate; d += passo) {
      const fita = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 1.5), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, fog: true }));
      fita.rotation.x = -Math.PI / 2; fita.position.set(d, 0.0025, -0.55); faixasG.add(fita);
      faixasG.add(textoNoChao(`${d} m`, { x: d + 0.75, z, alt: 0.5, larg: 1.2 }));
    }
  }
  return { sol, ajustarSol, faixas, fundo, parede, faixasG, macro(on) { fundo.visible = on; } };
}
