// Mar aberto: fundo em degradê com o sol atravessando a superfície, raios de luz e neve marinha.
import * as THREE from 'three';
import { canvasTex } from '../../core/motor.js';
import { mulberry32 } from '../../core/util.js';

export const COR_NEVOA = new THREE.Color(0x0e4a7c);

export function criarOceano(scene) {
  const g = new THREE.Group(); scene.add(g);
  // céu da água
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(3000, 48, 24), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uSol: { value: new THREE.Vector3(0.25, 1, -0.35).normalize() } },
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); vec4 p = projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position = p.xyww; }`,
    fragmentShader: `uniform vec3 uSol; varying vec3 vD;
      void main(){ float y = vD.y;
        vec3 fundo = vec3(0.010,0.060,0.135), meio = vec3(0.055,0.290,0.490), topo = vec3(0.30,0.72,0.88);
        vec3 c = y < 0. ? mix(meio, fundo, smoothstep(0.,0.75,-y)) : mix(meio, topo, pow(smoothstep(0.,1.,y),1.4));
        float s = max(dot(vD,uSol),0.); c += vec3(0.85,0.97,1.0)*(pow(s,40.)*0.9 + pow(s,6.)*0.18);
        gl_FragColor = vec4(c,1.); }`,
  }));
  ceu.renderOrder = -10; ceu.frustumCulled = false; g.add(ceu);

  // raios de luz (faixas aditivas que sempre giram para a câmera em torno do eixo vertical)
  const texRaio = canvasTex(64, 512, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, w, 0);
    gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.globalCompositeOperation = 'destination-in';
    const gv = c.createLinearGradient(0, 0, 0, h); gv.addColorStop(0, 'rgba(0,0,0,1)'); gv.addColorStop(0.55, 'rgba(0,0,0,0.5)'); gv.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = gv; c.fillRect(0, 0, w, h);
  });
  const rnd = mulberry32(7), raios = [];
  for (let i = 0; i < 16; i++) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texRaio, color: 0xbfeaff, transparent: true, opacity: 0.05 + rnd() * 0.06, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    m.userData = { x: (rnd() - 0.5) * 700, z: -60 - rnd() * 500, w: 10 + rnd() * 40, f: rnd() * 6.28, inc: (rnd() - 0.5) * 0.25 };
    m.renderOrder = -5; g.add(m); raios.push(m);
  }

  // neve marinha: pontos derivando devagar, em uma caixa que acompanha o assunto
  const N = 9000, pos = new Float32Array(N * 3), base = new Float32Array(N * 3), tam = new Float32Array(N);
  const r2 = mulberry32(11);
  for (let i = 0; i < N; i++) { base[i * 3] = r2(); base[i * 3 + 1] = r2(); base[i * 3 + 2] = r2(); tam[i] = 0.04 + Math.pow(r2(), 3) * 0.22; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('tam', new THREE.BufferAttribute(tam, 1));
  const neve = new THREE.Points(geo, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uEsc: { value: 1712 }, uMult: { value: 1 }, uNev: { value: COR_NEVOA } },
    vertexShader: `attribute float tam; uniform float uEsc, uMult; varying float vF; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); gl_Position = projectionMatrix*mv; gl_PointSize = clamp(tam*uMult*uEsc/(-mv.z), 1.0, 28.0); vF = exp(-pow(0.0075*(-mv.z),2.)) * smoothstep(0.3, 2.0, -mv.z); }`,
    fragmentShader: `varying float vF; void main(){ vec2 d = gl_PointCoord-0.5; float a = smoothstep(0.5,0.0,length(d)); gl_FragColor = vec4(vec3(0.75,0.9,1.0)*a*0.55*vF, 1.); }`,
  }));
  neve.frustumCulled = false; g.add(neve);

  function atualizar(t, cam, centro, caixa = 120, mult = 1) {
    neve.material.uniforms.uMult.value = mult;
    for (const m of raios) {
      const u = m.userData, h = 900;
      m.scale.set(u.w * (1 + 0.25 * Math.sin(t * 0.6 + u.f)), h, 1);
      m.position.set(centro.x + u.x + Math.sin(t * 0.3 + u.f) * 12, centro.y + 120, centro.z + u.z);
      m.rotation.set(0, Math.atan2(cam.position.x - m.position.x, cam.position.z - m.position.z), u.inc);
      m.material.opacity = (0.05 + 0.04 * Math.sin(t * 0.8 + u.f * 3)) ;
    }
    // caixa de neve centrada na câmera; deriva lenta (sobe e vai de lado)
    const ox = cam.position.x - caixa / 2, oy = cam.position.y - caixa / 2, oz = cam.position.z - caixa / 2;
    for (let i = 0; i < N; i++) {
      const fx = (base[i * 3] * caixa + 0.35 * t + Math.sin(t * 0.4 + i) * 0.15 - ox) % caixa;
      const fy = (base[i * 3 + 1] * caixa + 0.25 * t - oy) % caixa;
      const fz = (base[i * 3 + 2] * caixa + Math.sin(t * 0.3 + i * 0.7) * 0.1 - oz) % caixa;
      pos[i * 3] = ox + (fx + caixa) % caixa; pos[i * 3 + 1] = oy + (fy + caixa) % caixa; pos[i * 3 + 2] = oz + (fz + caixa) % caixa;
    }
    geo.attributes.position.needsUpdate = true;
  }
  return { grupo: g, atualizar, neve };
}
