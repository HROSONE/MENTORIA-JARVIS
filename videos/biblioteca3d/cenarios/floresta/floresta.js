// FLORESTA ENCANTADA em Three.js (r160): carrega o que o Blender exportou (criar_floresta.py)
// e monta a cena com instâncias por blocos, vento nas folhas, água com reflexo, raios de sol e vaga-lumes.
//
//   import { carregarFloresta } from './floresta.js';
//   const f = await carregarFloresta({ base: './', cena: scene, renderer });
//   no laço: f.atualizar(dt, camera);   altura do chão: f.altura(x, z)
//
// Coordenadas do Three: y para cima. Instâncias no JSON: [x, y, z, giroY, escala].
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const PEQUENOS = /^(Capim|Flores|Samambaia|Cogumelos|Seixo|Laje)/;   // somem longe (névoa) e não fazem sombra
const SOMBRA = /^(CarvalhoAntigo|Carvalho|Arvoreta|Rocha|TroncoCaido|Toco)/;
const BLOCO = 30;                                                       // metros por bloco de instâncias

export async function carregarFloresta({ base = './', cena, renderer, sombras = true, raios = true, vagalumes = true, densidade = 1 } = {}) {
  const loader = new GLTFLoader();
  const [gCena, gPlantas, meta] = await Promise.all([
    loader.loadAsync(base + 'floresta_cena.glb'),
    loader.loadAsync(base + 'floresta_plantas.glb'),
    fetch(base + 'floresta_instancias.json').then((r) => r.json()),
  ]);
  const grupo = new THREE.Group(); grupo.name = 'Floresta'; cena.add(grupo);
  const tempo = { value: 0 };
  const sol = new THREE.Vector3(...meta.sol).normalize();

  // ---------------------------------------------------------------- materiais
  const ajustados = new Map();
  function ajustar(m) {
    if (ajustados.has(m)) return ajustados.get(m);
    const folha = m.name === 'Folhagem' || m.name === 'Planta';
    if (folha) {
      m.side = THREE.DoubleSide;
      if (m.name === 'Folhagem') { m.alphaTest = 0.5; m.transparent = false; }
      m.onBeforeCompile = (sh) => {
        sh.uniforms.uTempo = tempo;
        sh.vertexShader = 'uniform float uTempo;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
          float hh = max(0.0, position.y);
          float amp = min(0.12, 0.25 * hh * hh);
          vec3 ip = vec3(0.0);
          #ifdef USE_INSTANCING
            ip = instanceMatrix[3].xyz;
          #endif
          float ph = uTempo * 1.6 + ip.x * 0.21 + ip.z * 0.17 + position.y * 0.5;
          transformed.x += sin(ph) * amp + sin(ph * 2.7 + position.x * 3.0) * amp * 0.25;
          transformed.z += cos(ph * 0.83) * amp * 0.6;`);
        // o verso da folha usa a mesma normal da frente (copa iluminada por igual, como no Blender)
        sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>',
          THREE.ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', ''));
      };
      m.customProgramCacheKey = () => 'floresta-vento';
    }
    m.envMapIntensity = 0.6;
    ajustados.set(m, m); return m;
  }

  // ---------------------------------------------------------------- terreno, ponte e água
  let terreno = null, agua = null;
  gCena.scene.traverse((o) => {
    if (!o.isMesh) return;
    o.material = ajustar(o.material);
    o.receiveShadow = true; o.castShadow = o.material.name !== 'Solo';
    let r = o; while (r.parent && r.parent !== gCena.scene) r = r.parent; const raiz = r.name;
    if (raiz === 'Terreno') { terreno = o; o.castShadow = false; }
    if (raiz === 'Agua') agua = o;
  });
  grupo.add(gCena.scene);
  const extras = [];
  if (agua) extras.push(montarAgua(agua, tempo));

  // altura do chão por grade (o terreno é uma grade regular de 0,75 m)
  const alt = gradeDeAltura(terreno, meta.L);

  // ---------------------------------------------------------------- instâncias por blocos
  const protos = {};
  gPlantas.scene.traverse((o) => { if (o.parent === gPlantas.scene) protos[o.name] = o; });
  const blocos = [];                                            // { malha, centro, pequeno }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s3 = new THREE.Vector3(), p3 = new THREE.Vector3();
  for (const [nome, lista] of Object.entries(meta.instancias)) {
    const proto = protos[nome]; if (!proto) continue;
    const partes = []; proto.traverse((o) => { if (o.isMesh) partes.push(o); });
    const pequeno = PEQUENOS.test(nome), sombra = sombras && SOMBRA.test(nome);
    const porBloco = new Map();
    for (const it of lista) {
      if (pequeno && densidade < 1 && Math.random() > densidade) continue;
      const ch = Math.floor((it[0] + 90) / BLOCO) + ',' + Math.floor((it[2] + 90) / BLOCO);
      if (!porBloco.has(ch)) porBloco.set(ch, []); porBloco.get(ch).push(it);
    }
    for (const [ch, its] of porBloco) {
      for (const parte of partes) {
        const im = new THREE.InstancedMesh(parte.geometry, ajustar(parte.material), its.length);
        its.forEach((it, i) => {
          q.setFromEuler(e.set(0, it[3], 0)); s3.setScalar(it[4]); p3.set(it[0], it[1], it[2]);
          im.setMatrixAt(i, m4.compose(p3, q, s3));
        });
        im.castShadow = sombra; im.receiveShadow = true; im.name = nome;
        im.computeBoundingSphere(); grupo.add(im);
        const [bx, bz] = ch.split(',').map(Number);
        blocos.push({ malha: im, centro: new THREE.Vector3(-90 + (bx + 0.5) * BLOCO, 0, -90 + (bz + 0.5) * BLOCO), pequeno });
      }
    }
  }

  // ---------------------------------------------------------------- raios de sol e vaga-lumes
  if (raios) extras.push(criarRaios(meta, alt, sol, tempo, grupo));
  if (vagalumes) extras.push(criarVagalumes(meta, alt, tempo, grupo));

  const longePequeno = 52, longeArvore = 140;
  return {
    grupo, meta, sol, altura: alt,
    atualizar(dt, camera) {
      tempo.value += dt;
      for (const b of blocos) {
        const d = Math.hypot(b.centro.x - camera.position.x, b.centro.z - camera.position.z) - BLOCO * 0.71;
        b.malha.visible = d < (b.pequeno ? longePequeno : longeArvore);
      }
      for (const x of extras) x(dt, camera);
    },
  };
}

function gradeDeAltura(terreno, L) {
  const N = Math.round(L / 0.75) + 1, H = new Float32Array(N * N);
  if (terreno) {
    terreno.updateWorldMatrix(true, false);
    const pos = terreno.geometry.attributes.position, v = new THREE.Vector3();
    for (let k = 0; k < pos.count; k++) {
      v.fromBufferAttribute(pos, k).applyMatrix4(terreno.matrixWorld);
      const j = Math.round((v.x + L / 2) / 0.75), i = Math.round((-v.z + L / 2) / 0.75);
      if (i >= 0 && j >= 0 && i < N && j < N) H[i * N + j] = v.y;
    }
  }
  return (x, z) => {
    const fx = Math.min(N - 1.001, Math.max(0, (x + L / 2) / 0.75)), fy = Math.min(N - 1.001, Math.max(0, (-z + L / 2) / 0.75));
    const j = Math.floor(fx), i = Math.floor(fy), a = fx - j, b = fy - i;
    return H[i * N + j] * (1 - a) * (1 - b) + H[i * N + j + 1] * a * (1 - b) + H[(i + 1) * N + j] * (1 - a) * b + H[(i + 1) * N + j + 1] * a * b;
  };
}

function texturaRuido(n, escala, normal) {
  // ruído de valor periódico pintado num canvas (sem baixar imagem)
  const g = new Float32Array(escala * escala).map(() => Math.random());
  const val = (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const at = (a, b) => g[((b % escala + escala) % escala) * escala + ((a % escala + escala) % escala)];
    return (at(xi, yi) * (1 - sx) + at(xi + 1, yi) * sx) * (1 - sy) + (at(xi, yi + 1) * (1 - sx) + at(xi + 1, yi + 1) * sx) * sy;
  };
  const h = new Float32Array(n * n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let s = 0, amp = 1, f = escala / n;
    for (let o = 0; o < 3; o++) { s += amp * val(x * f * (1 << o), y * f * (1 << o)); amp *= 0.5; }
    h[y * n + x] = s / 1.75;
  }
  const dados = new Uint8Array(n * n * 4);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const k = (y * n + x) * 4;
    if (normal) {
      const dx = (h[y * n + (x + 1) % n] - h[y * n + (x - 1 + n) % n]) * 6, dy = (h[((y + 1) % n) * n + x] - h[((y - 1 + n) % n) * n + x]) * 6;
      const l = Math.hypot(dx, dy, 1);
      dados[k] = (-dx / l * 0.5 + 0.5) * 255; dados[k + 1] = (-dy / l * 0.5 + 0.5) * 255; dados[k + 2] = (1 / l * 0.5 + 0.5) * 255;
    } else { const v = Math.max(0, h[y * n + x] - 0.55) * 4 * 255; dados[k] = dados[k + 1] = dados[k + 2] = Math.min(255, v); }
    dados[k + 3] = 255;
  }
  const t = new THREE.DataTexture(dados, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true;
  t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  return t;
}

function montarAgua(agua, tempo) {
  const nrm = texturaRuido(128, 8, true); nrm.repeat.set(2, 2);
  const m = new THREE.MeshPhysicalMaterial({
    name: 'Agua', color: 0x2d3a2a, roughness: 0.04, metalness: 0, transmission: 0, transparent: true, opacity: 0.86,
    normalMap: nrm, normalScale: new THREE.Vector2(0.35, 0.35), envMapIntensity: 1.3, clearcoat: 1, clearcoatRoughness: 0.05,
  });
  agua.material = m; agua.receiveShadow = true; agua.castShadow = false;
  // espuma da cascata: a cor de vértice (branca só no degrau) somada por cima
  const esp = texturaRuido(128, 10, false); esp.repeat.set(1, 3);
  const espuma = new THREE.Mesh(agua.geometry, new THREE.MeshBasicMaterial({ color: 0xffffff, vertexColors: true, map: esp, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
  espuma.position.y = 0.02; agua.add(espuma);
  return () => { nrm.offset.set(0, -tempo.value * 0.05); esp.offset.set(0, -tempo.value * 0.6); };
}

function criarRaios(meta, alt, sol, tempo, grupo) {
  // fachos de luz: planos aditivos que giram em torno do próprio eixo para olhar a câmera
  const mat = new THREE.ShaderMaterial({
    uniforms: { uTempo: tempo, uCor: { value: new THREE.Color(1.0, 0.86, 0.6) } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform float uTempo; uniform vec3 uCor; varying vec2 vUv;
      void main(){ float lado = smoothstep(0.0,0.45,vUv.x)*smoothstep(1.0,0.55,vUv.x);
        float ao_longo = smoothstep(0.0,0.35,vUv.y)*smoothstep(1.0,0.7,vUv.y);
        float pulso = 0.75 + 0.25*sin(uTempo*0.4 + vUv.y*3.0);
        gl_FragColor = vec4(uCor * lado * ao_longo * pulso * 0.16, 1.0); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
  });
  const fachos = []; const pc = meta.ponte; const rnd = mulberry(7);
  for (let k = 0; k < 22; k++) {
    const x = pc[0] - 28 + rnd() * 40, z = pc[2] - 4 + rnd() * 44, y0 = alt(x, z);
    const comp = 22 + rnd() * 10, larg = 1.2 + rnd() * 2.8;
    const g = new THREE.PlaneGeometry(larg, comp); g.translate(0, comp / 2, 0);
    const f = new THREE.Mesh(g, mat); f.position.set(x, y0 - 1, z); grupo.add(f); fachos.push(f);
  }
  const eixo = sol.clone(), olho = new THREE.Vector3(), mt = new THREE.Matrix4(), xA = new THREE.Vector3(), zA = new THREE.Vector3();
  return (dt, camera) => {
    for (const f of fachos) {                                   // y do plano = direção do sol; gira para a câmera
      olho.subVectors(camera.position, f.position); xA.crossVectors(eixo, olho).normalize(); zA.crossVectors(xA, eixo).normalize();
      mt.makeBasis(xA, eixo, zA); f.quaternion.setFromRotationMatrix(mt);
    }
  };
}

function criarVagalumes(meta, alt, tempo, grupo) {
  const n = 160, pos = new Float32Array(n * 3), base = [], rnd = mulberry(3), pc = meta.ponte;
  for (let k = 0; k < n; k++) {
    const x = pc[0] - 30 + rnd() * 44, z = pc[2] - 6 + rnd() * 50;
    base.push([x, alt(x, z) + 0.4 + rnd() * 2.4, z, rnd() * 6.28]);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.ShaderMaterial({
    uniforms: { uTempo: tempo },
    vertexShader: `uniform float uTempo; varying float vBrilho;
      void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); gl_Position = projectionMatrix * mv;
        vBrilho = 0.4 + 0.6 * pow(0.5 + 0.5 * sin(uTempo * 2.0 + position.x * 3.1 + position.z * 1.7), 3.0);
        gl_PointSize = 70.0 * vBrilho / -mv.z; }`,
    fragmentShader: `varying float vBrilho; void main(){ float d = length(gl_PointCoord - 0.5);
        float a = smoothstep(0.5, 0.0, d); gl_FragColor = vec4(vec3(1.0, 0.85, 0.35) * a * vBrilho * 1.6, 1.0); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
  });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; grupo.add(pts);
  return () => {
    const t = tempo.value;
    base.forEach(([x, y, z, f], k) => {
      pos[k * 3] = x + Math.sin(t * 0.3 + f) * 0.8; pos[k * 3 + 1] = y + Math.sin(t * 0.5 + f * 2) * 0.35; pos[k * 3 + 2] = z + Math.cos(t * 0.27 + f) * 0.8;
    });
    g.attributes.position.needsUpdate = true;
  };
}

function mulberry(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
