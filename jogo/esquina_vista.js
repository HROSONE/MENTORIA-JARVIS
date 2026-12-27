// ESQUINA (visual de cinema): céu, fachadas acesas, asfalto molhado com reflexo de verdade e o acabamento da imagem (brilho, cor, tempo parado).
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

/** ruído que repete sem emenda: R grão fino, G manchas grandes, BA relevo */
export function texRuido(n = 256) {
  let sem = 11; const ale = () => (sem = (sem * 16807) % 2147483647) / 2147483647, f = t => t * t * (3 - 2 * t);
  const camada = L => { const h = new Float32Array(n * n); let tot = 0; for (const [c, k] of L) { tot += k; const g = Float32Array.from({ length: c * c }, ale); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * c, v = y / n * c, i = u | 0, j = v | 0, a = f(u - i), b = f(v - j), I = (i + 1) % c, J = (j + 1) % c; h[y * n + x] += k * ((g[j * c + i] * (1 - a) + g[j * c + I] * a) * (1 - b) + (g[J * c + i] * (1 - a) + g[J * c + I] * a) * b); } } return h.map(v => v / tot); };
  const A = camada([[64, 1], [128, 1]]), B = camada([[4, 3], [9, 2], [19, 1.2], [40, .5]]), C = camada([[24, 1], [48, 1], [96, .8]]), d = new Uint8Array(n * n * 4), H = (x, y) => C[((y + n) % n) * n + (x + n) % n];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = (y * n + x) * 4; d[i] = A[y * n + x] * 255; d[i + 1] = Math.max(0, Math.min(1, (B[y * n + x] - .5) * 2.2 + .5)) * 255; d[i + 2] = ((H(x - 1, y) - H(x + 1, y)) * 2 + .5) * 255; d[i + 3] = ((H(x, y - 1) - H(x, y + 1)) * 2 + .5) * 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}

const PASTA = './jogo/esquina/', imagem = async u => { const i = new Image(); i.src = PASTA + u; await i.decode(); return i; };
/** corta uma folha de quadros iguais e empilha numa textura em camadas (paredes, chão e salas) */
export function camadas(i, col, lin, T, repete) {
  const c = document.createElement('canvas'); c.width = c.height = T; const g = c.getContext('2d', { willReadFrequently: true }), w = i.width / col, h = i.height / lin, n = col * lin, d = new Uint8Array(T * T * 4 * n); g.imageSmoothingQuality = 'high';
  for (let k = 0; k < n; k++) { g.drawImage(i, (k % col) * w, Math.floor(k / col) * h, w, h, 0, 0, T, T); d.set(g.getImageData(0, 0, T, T).data, k * T * T * 4); }
  const t = new THREE.DataArrayTexture(d, T, T, n); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = repete ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = repete ? 8 : 2; t.needsUpdate = true; return t;
}
/** fotos usadas na rua: céu, seis materiais (cor e relevo) e doze salas atrás dos vidros. T: lado de cada material; TS: lado de cada sala */
export async function carregarFotos(U, { T, TS }) {
  const [ceu, c, r, s] = await Promise.all(['ceu.webp', ...(T ? ['materiais_cor.webp', 'materiais_relevo.webp', 'salas.webp'] : [])].map(imagem));
  const t = new THREE.Texture(ceu); t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.flipY = false; t.needsUpdate = true; U.tCeu = { value: t };
  if (T) { U.mC = { value: camadas(c, 1, 6, T, true) }; U.mR = { value: camadas(r, 1, 6, T, true) }; U.mS = { value: camadas(s, 4, 3, TS, false) }; } return U;
}
const FOTO = `precision highp sampler2DArray; uniform sampler2DArray mC, mR, mS;
  vec4 semRepetir(sampler2DArray t, vec2 p, float l, float k){ float i = floor(k), f = smoothstep(.25, .75, fract(k)); vec2 a = sin(vec2(3.0, 7.0) * i) * 7.3, b = sin(vec2(3.0, 7.0) * (i + 1.0)) * 7.3, dx = dFdx(p), dy = dFdy(p); return mix(textureGrad(t, vec3(p + a, l), dx, dy), textureGrad(t, vec3(p + b, l), dx, dy), f); }`;

// céu fotografado (o sol fica no fim da avenida, um pouco à esquerda)
const CEU = `
vec3 ceuCor(vec3 d, sampler2D t){ float u = atan(d.z, d.x) / 6.2831853 + .9790, e = asin(clamp(d.y, -1.0, 1.0)) * 57.29578, v = clamp((.5 - e / 180.0) / .51953, .002, .955); vec3 c = texture2D(t, vec2(u, v)).rgb; c *= c; c = min(c / (1.004 - c), vec3(22.0)); { float m = max(c.r, max(c.g, c.b)), lm = m < .7 ? m : .7 + (1.0 - exp(-(m - .7) * .55)) * 1.5; c *= lm / max(m, 1e-4); }
  float l = dot(c, vec3(.30, .55, .15)); c = mix(vec3(l), c, 1.10) * vec3(1.02, .99, 1.0); return c * mix(.55, 1.0, smoothstep(-6.0, 1.0, e)); }`;
export function criarCeu(U) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: { tCeu: U.tCeu },
    vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.0); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 d; uniform sampler2D tCeu; ${CEU} void main(){ gl_FragColor = vec4(ceuCor(normalize(d), tCeu), 1.0); }` }));
  m.frustumCulled = false; m.renderOrder = -10; return m;
}
export function criarAmbiente(renderer, ceu) {
  const c = new THREE.Scene(), k = ceu.clone(); k.scale.setScalar(.1); c.add(k);
  const chao = new THREE.Mesh(new THREE.CircleGeometry(60, 24), new THREE.MeshBasicMaterial({ color: 0x14171c })); chao.rotation.x = -Math.PI / 2; chao.position.y = -2; c.add(chao);
  for (const [x, z, l] of [[-16, -4, 26], [16, 4, 26]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(l, 3), new THREE.MeshBasicMaterial({ color: new THREE.Color(3.2, 1.9, .85), side: THREE.DoubleSide })); p.position.set(x, .6, z); p.lookAt(0, .6, z); c.add(p); }
  const pm = new THREE.PMREMGenerator(renderer), rt = pm.fromScene(c, .02, .1, 200), t = rt.texture; t.renderTarget = rt; pm.dispose(); return t;
}

/** fachada: parede com foto e relevo; atrás de cada vidro há uma sala com profundidade, acesa ou apagada; o vidro reflete o céu */
export function vestirFachada(mat, U) {
  const foto = !!U.mC;
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uT: U.uT, ru: U.ru, uEsp: U.uEsp }, foto ? { mC: U.mC, mR: U.mR, mS: U.mS } : {}); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMu; varying vec3 vNm;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvMu = (modelMatrix * vec4(position, 1.0)).xyz; vNm = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vMu; varying vec3 vNm; uniform sampler2D ru; uniform float uEsp; float vidroF, dist; vec3 luzF, tanF; vec2 uvP, cel; float camada, colF, estF; float hF(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
      ${foto ? FOTO : ''}`)
      .replace('#include <roughnessmap_fragment>', `vec2 cu = vMapUv * 8.0; colF = floor(cu.x); estF = floor(cu.y); cel = fract(cu); tanF = vec3(vNm.z, 0.0, -vNm.x); dist = distance(vMu, cameraPosition); luzF = texture2D(emissiveMap, vEmissiveMapUv).rgb; vidroF = smoothstep(.02, .22, max(luzF.r, max(luzF.g, luzF.b)));
        if (colF == 5.0) { float aw = estF == 0.0 || estF == 3.0 || estF == 4.0 || estF == 6.0 ? .405 : .275; vidroF = step(.09, cel.x) * step(cel.x, .912) * step(aw, cel.y) * step(cel.y, .85) * smoothstep(.006, .010, abs(cel.x - .355)) * smoothstep(.006, .010, abs(cel.x - .645)); } else if (colF == 6.0) vidroF *= step(.25, cel.x) * step(cel.x, .77) * step(.24, cel.y);
        float roughnessFactor = roughness;
        ${foto ? `if (dist < 75.0 && uEsp < .5 && vidroF < .99) { vec3 m = textureLod(map, vMapUv, 2.0).rgb; float s = dot(vMu, tanF), tij = estF == 2.0 ? smoothstep(.26, .44, (m.r - m.g) / (m.r + .01)) : 0.0; camada = estF == 2.0 && tij > .5 ? 0.0 : estF == 1.0 || estF == 5.0 || estF == 7.0 ? 2.0 : 1.0; uvP = vec2(s, -vMu.y) / (camada < .5 ? 2.0 : camada < 1.5 ? 2.4 : 3.2);
          vec3 c = pow(texture(mC, vec3(uvP, camada)).rgb, vec3(2.2)); float b = texture(mR, vec3(uvP, camada)).b; diffuseColor.rgb = mix(diffuseColor.rgb * mix(vec3(1.0), c / .30, camada < .5 ? 0.0 : .9), c * vec3(1.02, .86, .82) * (.55 + .45 * vColor), tij);
          float es = texture2D(ru, vec2(s * .30, vMu.y * .022)).g * .65 + texture2D(ru, vec2(s * .9, vMu.y * .05) + .3).g * .35, mn = texture2D(ru, vec2(s, vMu.y) * .035).g; diffuseColor.rgb *= mix(.80, 1.04, smoothstep(.22, .70, es)) * mix(.80, 1.08, mn) * mix(.58, 1.0, smoothstep(.1, 1.5 + mn * 2.0, vMu.y)); roughnessFactor = clamp(b * .55 + .38, .3, 1.0); }` : ''}
        diffuseColor.rgb *= mix(vec3(mix(.80, 1.0, smoothstep(0.0, 9.0, vMu.y))), vec3(.035), vidroF); roughnessFactor = mix(roughnessFactor, .045, vidroF);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        ${foto ? `if (dist < 75.0 && uEsp < .5) { vec2 n = vidroF > .99 ? vec2(0.0) : (texture(mR, vec3(uvP, camada)).rg * 2.0 - 1.0) * (camada < .5 ? 1.25 : 1.0); float perto = smoothstep(46.0, 10.0, dist), e = 1.3 / 2048.0; vec3 k = vec3(.3, .5, .2); float h = dot(texture2D(map, vMapUv).rgb, k), hx = dot(texture2D(map, vMapUv + vec2(e, 0.0)).rgb, k) - h, hy = dot(texture2D(map, vMapUv + vec2(0.0, e)).rgb, k) - h; n += clamp(vec2(-hx, hy) * 2.6, -.7, .7) * perto * (camada < .5 ? .25 : 1.0); n *= 1.0 - vidroF; n += (texture2D(ru, vMu.xy * .06 + vMu.zz * .06).ba - .5) * .012 * vidroF; normal = normalize((viewMatrix * vec4(vNm + tanF * n.x + vec3(0.0, n.y, 0.0), 0.0)).xyz); }` : ''}`)
      .replace('#include <emissivemap_fragment>', `
        { float s0 = vNm.x + vNm.z * 2.0; vec3 id = vec3(floor(dot(vMu, tanF) / 3.2 - cel.x + 100.5), floor((vMu.y - .15) / 3.2), s0 * 7.0 + 40.0 + floor(dot(vMu, vNm) * .5));
          float a = hF(id), b = hF(id + 17.0), g = hF(id + 41.0), terreo = 1.0 - step(3.35, vMu.y), loja = colF == 5.0 || colF == 6.0 ? 1.0 : 0.0; vec3 tom = mix(vec3(1.0, .70, .42), vec3(1.0, .86, .66), b); tom = mix(tom, vec3(.72, .88, 1.0), step(.90, b)); float liga = max(step(.46, a) * (.55 + .75 * b), terreo);
          ${foto ? `if (vidroF > .01) {
            // olhar para dentro: uma caixa de 3,2 m atrás do vidro; onde o raio bate diz qual ponto da foto da sala aparece
            vec3 V = normalize(vMu - cameraPosition), d = vec3(dot(V, tanF), V.y, max(.02, -dot(V, vNm))), p = vec3(cel.x, 1.0 - cel.y, 0.0) * 3.2, lm = vec3(d.x > 0.0 ? 3.2 - p.x : -p.x, d.y > 0.0 ? 3.2 - p.y : -p.y, 3.2) / (d + vec3(1e-4) * sign(d + 1e-6)); float salao = loja > .5 && (colF == 6.0 || estF != 2.0 && estF != 1.0 && estF != 7.0 && estF != 5.0) ? 1.0 : 0.0, t = salao > .5 ? min(lm.y, lm.z) : min(lm.x, min(lm.y, lm.z)); vec3 h = p + d * t; if (salao > .5) h.x = abs(mod(h.x + 3.2, 6.4) - 3.2); float k = 3.2 / (3.2 + h.z); vec2 q = .5 + (h.xy / 3.2 - .5) * k; if (loja < .5 && g > .5) q.x = 1.0 - q.x;
            float sala = colF == 6.0 ? 5.0 : colF == 5.0 ? (estF == 2.0 ? 0.0 : estF == 0.0 || estF == 3.0 ? 1.0 : estF == 1.0 || estF == 7.0 ? 2.0 : estF == 5.0 ? 4.0 : 3.0) : 6.0 + floor(fract(g * 7.0) * 5.99);
            vec3 c = pow(textureLod(mS, vec3(q.x, 1.0 - q.y, sala), log2(max(1.0, float(textureSize(mS, 0).x) * length(fwidth(vMu)) / 3.2 * k * .8))).rgb, vec3(2.2)); vec3 tn = loja > .5 ? vec3(1.0) : tom;
            float per = loja < .5 && fract(g * 13.0) > .60 ? step(mix(.25, .62, fract(b * 5.0)), 1.0 - cel.y) : 0.0; c = mix(c * tn, tn * .30 * (.82 + .18 * sin(cel.y * 190.0) * smoothstep(30.0, 8.0, dist)), per);
            float moldura = smoothstep(.0, .06, loja > .5 ? .9 : 1.0); totalEmissiveRadiance = c * liga * mix(1.25, 1.45, loja) * moldura + vec3(.010, .013, .020) * (1.0 - step(.05, liga)); }
          else totalEmissiveRadiance = luzF * luzF * loja * vec3(1.5, 1.35, 1.1);` : `totalEmissiveRadiance = luzF * liga * mix(tom * 1.5, vec3(1.25, .95, .66) * 1.6, terreo);`} }`);
  }; mat.customProgramCacheKey = () => 'fachada-cinema' + foto; return mat;
}

/** chão: asfalto molhado, faixas, calçada de lajes; o reflexo vem de uma segunda câmera debaixo do chão */
export function criarChao(U, { reflexo = true } = {}) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6, metalness: 0, envMapIntensity: .75 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMu; varying vec4 vRe; uniform mat4 mRe;').replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 w = modelMatrix * vec4(transformed, 1.0); vMu = w.xyz; vRe = mRe * w; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vMu; varying vec4 vRe; uniform sampler2D ru; uniform sampler2D tRe; uniform float uT; uniform float uChuva; uniform float uQueima; float poca; vec2 ond; float calc, gFoto = 1.0;
      ${U.mC ? FOTO : ''}
      float faixa(float x, float l){ float w = fwidth(x) * .8 + .004; return 1.0 - smoothstep(l - w, l + w, abs(x)); }`)
      .replace('#include <map_fragment>', `
      { vec2 p = vMu.xz; float g = texture2D(ru, p * .9).r, g2 = texture2D(ru, p * .23).r, mA = texture2D(ru, p * .031).g, mB = texture2D(ru, p * .011 + .4).g; calc = step(.08, vMu.y);
        vec3 asf = vec3(.050, .053, .060) * (.62 + .55 * g + .35 * g2) * (.75 + .5 * mB); vec2 rv = vec2(0.0);
        ${U.mC ? `{ float k = texture2D(ru, p * .043).g * 7.0; vec2 q = calc > .5 ? p / 2.4 : p / 2.7; float l = calc > .5 ? 5.0 : 4.0; vec3 c = pow(semRepetir(mC, q, l, k).rgb, vec3(2.2)); rv = semRepetir(mR, q, l, k).rg * 2.0 - 1.0; rv.y = -rv.y; gFoto = dot(c, vec3(.33)) / .30; asf = vec3(.056, .057, .062) * mix(.35, 1.0, gFoto) * (.72 + .55 * mB); }` : ''} float rem = smoothstep(.62, .64, texture2D(ru, floor(p * .17) * .137).r) * .0; asf *= 1.0 - rem;
        // pinturas gastas
        float gasto = smoothstep(.20, .62, g2 * .6 + mA * .5), tin = 0.0; bool av = abs(p.x) < 8.0 && (p.y > -14.6 || p.y < -39.4), rt = p.y < -20.0 && p.y > -34.0 && abs(p.x) > 13.4;
        if (av) { tin = max(faixa(abs(p.x) - .16, .06), max(faixa(abs(p.x) - 7.55, .06), faixa(abs(p.x) - 4.0, .06) * step(.5, fract(p.y / 7.0)))); }
        if (rt) tin = max(faixa(abs(p.y + 27.0) - .16, .06), 0.0);
        float zeb = step(.5, fract(p.x / 1.15)), zeb2 = step(.5, fract(p.y / 1.15));
        if (abs(p.x) < 7.7) tin = max(tin, zeb * (step(-19.2, p.y) * step(p.y, -15.8) + step(-38.2, p.y) * step(p.y, -34.8)));
        if (p.y < -20.3 && p.y > -33.7) tin = max(tin, zeb2 * (step(9.0, abs(p.x)) * step(abs(p.x), 12.4)));
        if (abs(p.x) < 7.6 && p.x > .3) tin = max(tin, step(-15.0, p.y) * step(p.y, -14.65)); if (p.x < -.3 && p.x > -7.6) tin = max(tin, step(-39.35, p.y) * step(p.y, -39.0));
        vec3 amar = (av && abs(abs(p.x) - .16) < .15) || (rt && abs(abs(p.y + 27.0) - .16) < .15) ? vec3(.62, .40, .06) : vec3(.62, .62, .60);
        asf = mix(asf, amar * mix(.7, 1.0, gFoto), clamp(tin, 0.0, 1.0) * mix(.22, .90, gasto) * smoothstep(.25, .75, gFoto + gasto * .3));
        // calçada
        vec2 q = p / vec2(1.2, 1.2); q.x += floor(q.y) * .5; vec2 fq = abs(fract(q) - .5); float junta = smoothstep(.485 - fwidth(q.x), .497, max(fq.x, fq.y)); float tl = texture2D(ru, floor(q) * .173 + .07).r;
        vec3 cal = vec3(.215, .205, .195) * (.70 + .45 * tl + .30 * g) * mix(.55, 1.0, gFoto) * (1.0 - .62 * junta) * (.8 + .35 * mB); vec3 b = mix(asf, cal, calc);
        poca = smoothstep(.50, .74, mA * .62 + mB * .45 + (g2 - .5) * .10 + (1.0 - calc) * .055 + smoothstep(6.4, 7.9, abs(p.x)) * step(abs(p.x), 8.0) * .16);
        ond = ((texture2D(ru, p * .35).ba - .5) * ${U.mC ? '.45' : '1.0'} + rv * 1.15) * mix(1.0, .06, poca);
        vec2 cg = p * 1.6, id = floor(cg); float hh = fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453), fa = fract(uT * .9 + hh), dg = length(fract(cg) - .5) ; ond += normalize(fract(cg) - .5 + 1e-4) * sin((dg - fa * .5) * 44.0) * exp(-abs(dg - fa * .5) * 26.0) * (1.0 - fa) * .34 * uChuva * (.35 + .65 * poca);
        float qm = smoothstep(6.5, .8, length((p - vec2(-12.2, -6.0)) * vec2(.8, .72)) + (mA - .5) * 3.0) * uQueima; b *= 1.0 - .72 * qm;
        diffuseColor.rgb = b * mix(1.0, .50, poca); }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(mix(.42, .60, calc), .05, poca);')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(normal + (viewMatrix * vec4(ond.x, 0.0, ond.y, 0.0)).xyz * .45);')
      .replace('#include <opaque_fragment>', `
      { vec3 V = normalize(vViewPosition); float cx = clamp(dot(normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz), V), 0.0, 1.0), F = .035 + .965 * pow(1.0 - cx, 5.0), rg = roughnessFactor, dd = length(vViewPosition);
        vec2 uv = vRe.xy / vRe.w + ond * vec2(.050, .110) / (1.0 + dd * .05); vec3 r = vec3(0.0); float ab = mix(.004, .072, smoothstep(.04, .55, rg)), lo = mix(.4, 3.4, smoothstep(.04, .55, rg)), pt = 0.0; float jt = texture2D(ru, gl_FragCoord.xy / 64.0).r - .5;
        for (int i = -3; i <= 3; i++) { float k = (float(i) + jt) / 3.0, w = 1.0 - .22 * abs(k) * 3.0 * .8; r += textureLod(tRe, uv + vec2(0.0, k * ab), lo).rgb * w; pt += w; } r = min(r / pt, vec3(9.0));
        float f = clamp(F * mix(.62, 1.0, poca) + mix(.085, .30, poca), 0.0, 1.0) * mix(1.0, .55, calc); outgoingLight = outgoingLight * (1.0 - f * .7) + r * f; }
      #include <opaque_fragment>`);
    if (!reflexo) s.fragmentShader = s.fragmentShader.replace(/textureLod\(tRe[^;]*;/, 'vec3(.0);');
  }; return m;
}

/** roupa e pele do herói: trama do tecido, dobras largas e poros, tudo por conta (o modelo não tem foto) */
export function vestirHeroi(m, U) {
  const pele = /pele|labio/.test(m.name), pano = /gi|calca|camiseta|faixa|munheq|cinto|bota|tenis|sapat/i.test(m.name); if (!pele && !pano) return; m.roughness = pele ? .56 : .88;
  m.onBeforeCompile = s => {
    s.uniforms.ru = U.ru; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOb = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vOb; uniform sampler2D ru; float altH(vec3 p){ vec2 a = vec2(p.x + p.z * .8, p.y); float trama = ${pele ? 'texture2D(ru, a * 9.0).r * .00035' : 'sin((a.x + a.y) * 1500.0) * .00016 + texture2D(ru, a * 5.0).r * .0011'}; float dobra = texture2D(ru, vec2(a.x * 1.5 + a.y * .5, a.y * .62)).g * ${pele ? '.0' : '.030'} + texture2D(ru, vec2(a.x * 3.4 - a.y * .9, a.y * 1.7) + .37).g * ${pele ? '.0018' : '.0105'}; return trama + dobra; }`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n{ float g = texture2D(ru, vec2(vOb.x + vOb.z * .8, vOb.y) * ${pele ? '1.6' : '2.4'}).g, h = texture2D(ru, vec2(vOb.x + vOb.z * .8, vOb.y) * 7.0).r; diffuseColor.rgb *= ${pele ? 'mix(vec3(.90, .80, .77), vec3(1.05, 1.0, .97), g) * (.98 + .04 * h)' : '(.72 + .36 * g) * (.88 + .24 * h)'}; roughnessFactor *= .9 + .2 * h; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n{ vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition); vec3 r1 = cross(sy, normal), r2 = cross(normal, sx); float det = dot(sx, r1), h = altH(vOb), hx = altH(vOb + dFdx(vOb)) - h, hy = altH(vOb + dFdy(vOb)) - h; vec3 gr = sign(det) * (hx * r1 + hy * r2) * smoothstep(14.0, 5.0, length(vViewPosition)); normal = normalize(abs(det) * normal - gr); }`);
  }; m.customProgramCacheKey = () => 'heroi' + pele;
}

/** câmera espelhada no chão */
export class Reflexo {
  constructor(tam, tipo) { this.rt = new THREE.WebGLRenderTarget(tam[0], tam[1], { type: tipo, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); this.cam = new THREE.PerspectiveCamera(); this.m = new THREE.Matrix4(); this.p = new THREE.Plane(); }
  render(r, cena, c, uEsp = null, camada = 0) {
    const k = this.cam, w = new THREE.Vector3().setFromMatrixPosition(c.matrixWorld), rot = new THREE.Matrix4().extractRotation(c.matrixWorld), al = new THREE.Vector3(0, 0, -1).applyMatrix4(rot).add(w), up = new THREE.Vector3(0, 1, 0).applyMatrix4(rot);
    k.position.set(w.x, -w.y, w.z); al.y *= -1; up.y *= -1; k.up.copy(up); k.lookAt(al); k.near = c.near; k.far = c.far; k.updateMatrixWorld(); k.projectionMatrix.copy(c.projectionMatrix); k.projectionMatrixInverse.copy(c.projectionMatrixInverse);
    this.m.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(k.projectionMatrix).multiply(k.matrixWorldInverse);
    // só o que está acima do chão entra no espelho
    const pl = this.p.set(new THREE.Vector3(0, 1, 0), -.02).applyMatrix4(k.matrixWorldInverse), cp = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), e = k.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(cp.x) + e[8]) / e[0], (Math.sign(cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); cp.multiplyScalar(2 / cp.dot(q)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w;
    k.layers.set(camada); if (uEsp) uEsp.value = 1; r.setRenderTarget(this.rt); r.clear(); r.render(cena, k); if (uEsp) uEsp.value = 0; r.setRenderTarget(null);
  }
  dispose() { this.rt.dispose(); }
}

const VQ = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }', passe = (f, u) => new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: VQ, fragmentShader: 'varying vec2 v;\n' + f, uniforms: u, depthTest: false, depthWrite: false }));
/** acabamento: brilho nas luzes, curva de cor de filme e o efeito do tempo parado */
export class Acabamento {
  constructor(r, tipo, amostras, ao = false) {
    this.r = r; this.cena = new THREE.WebGLRenderTarget(4, 4, { type: tipo, samples: amostras }); this.tipo = tipo; this.n = []; if (ao) { this.cena.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); this.ao = [0, 1].map(() => new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false })); this._ao(); } for (let i = 0; i < 6; i++) this.n.push(new THREE.WebGLRenderTarget(4, 4, { type: tipo, depthBuffer: false }));
    this.desce = passe('uniform sampler2D t; uniform vec2 p; uniform float lim; void main(){ vec3 c = (texture2D(t, v + p * vec2(-1.,-1.)).rgb + texture2D(t, v + p * vec2(1.,-1.)).rgb + texture2D(t, v + p * vec2(-1.,1.)).rgb + texture2D(t, v + p * vec2(1.,1.)).rgb) * .125 + texture2D(t, v).rgb * .5; if (lim > 0.0) { c = min(c, vec3(14.0)); float l = max(c.r, max(c.g, c.b)); c *= smoothstep(lim, lim * 2.6, l); } gl_FragColor = vec4(c, 1.0); }', { t: { value: null }, p: { value: new THREE.Vector2() }, lim: { value: 0 } });
    this.sobe = passe('uniform sampler2D t; uniform vec2 p; uniform float k; void main(){ vec3 c = texture2D(t, v).rgb * 4.0; c += (texture2D(t, v + p * vec2(-1.,0.)).rgb + texture2D(t, v + p * vec2(1.,0.)).rgb + texture2D(t, v + p * vec2(0.,-1.)).rgb + texture2D(t, v + p * vec2(0.,1.)).rgb) * 2.0; c += texture2D(t, v + p * vec2(-1.,-1.)).rgb + texture2D(t, v + p * vec2(1.,-1.)).rgb + texture2D(t, v + p * vec2(-1.,1.)).rgb + texture2D(t, v + p * vec2(1.,1.)).rgb; gl_FragColor = vec4(c / 16.0 * k, 1.0); }', { t: { value: null }, p: { value: new THREE.Vector2() }, k: { value: 1 } });
    Object.assign(this.sobe.material, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
    this.fim = passe(`uniform sampler2D t, b, tA; uniform float cA, par, onda, tempo, asp, luzG; uniform vec2 cen;
      vec3 aces(vec3 x){ x = mat3(.59719, .07600, .02840, .35458, .90834, .13383, .04823, .01566, .83777) * x; vec3 a = x * (x + .0245786) - .000090537, c = x * (.983729 * x + .4329510) + .238081; x = a / c; return clamp(mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602) * x, 0.0, 1.0); }
      void main(){ vec2 u = v, d = (v - cen) * vec2(asp, 1.0); float L = length(d), an = exp(-pow((L - onda * 1.9) * 9.0, 2.0)) * step(.001, onda) * (1.0 - onda); u -= normalize(d + 1e-5) * an * .045 / vec2(asp, 1.0);
        vec2 q = v - .5; float ca = (.0009 + an * .010 + par * .0012) * dot(q, q) * 4.0; vec3 c = vec3(texture2D(t, u + q * ca).r, texture2D(t, u).g, texture2D(t, u - q * ca).b); c *= mix(1.0, texture2D(tA, u).r, cA * (1.0 - smoothstep(.55, 2.2, max(c.r, max(c.g, c.b))))); vec3 bl = texture2D(b, u).rgb; c += bl * .21 + an * vec3(.10, .32, .55);
        float l = dot(c, vec3(.2126, .7152, .0722)), quente = clamp((c.r - c.b * 1.25) / (c.r + .05) * 1.7, 0.0, 1.0); vec3 fr = mix(vec3(l), c, .42) * vec3(.80, 1.0, 1.24); c = mix(c, mix(fr, c * 1.04, quente), par * .82);
        c = aces(c * luzG); c = pow(c, vec3(1.0 / 2.2)); c = mix(c, c * c * (3.0 - 2.0 * c), .22); c = mix(c, c * vec3(1.03, 1.0, .965) + vec3(0.0, .004, .014), .8);
        c *= 1.0 - dot(q, q) * (.42 + par * .35); float gr = fract(sin(dot(gl_FragCoord.xy + fract(tempo) * 61.0, vec2(12.9898, 78.233))) * 43758.5453) - .5; c += gr * .016; gl_FragColor = vec4(c, 1.0); }`,
      { t: { value: null }, b: { value: null }, tA: { value: null }, cA: { value: ao ? 1 : 0 }, par: { value: 0 }, onda: { value: 0 }, tempo: { value: 0 }, asp: { value: 1 }, luzG: { value: 1 }, cen: { value: new THREE.Vector2(.5, .45) } });
  }
  /** sombra onde as coisas se encostam (debaixo dos carros, nos cantos, atrás das pernas) */
  _ao() {
    this.pAo = passe(`uniform highp sampler2D z; uniform mat4 pI; uniform vec2 px; uniform float esc; vec3 onde(vec2 u){ vec4 p = pI * vec4(vec3(u, texture2D(z, u).r) * 2.0 - 1.0, 1.0); return p.xyz / p.w; }
      void main(){ vec3 p = onde(v); if (-p.z > 90.0) { gl_FragColor = vec4(1.0); return; } vec3 a = onde(v + vec2(px.x, 0.0)) - p, b = p - onde(v - vec2(px.x, 0.0)), c = onde(v + vec2(0.0, px.y)) - p, d = p - onde(v - vec2(0.0, px.y)); vec3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(c.z) < abs(d.z) ? c : d));
        vec2 g = mod(gl_FragCoord.xy, 4.0); float r0 = fract(dot(floor(g), vec2(.0625 * 7.0, .25 * 1.31)) + .031) * 6.2832, s = 0.0, R = .62; for (int i = 0; i < 12; i++) { float k = (float(i) + .5) / 12.0, an = r0 + k * 6.2832 * 3.6; vec2 o = vec2(cos(an), sin(an)) * k * R * esc / -p.z; o.x *= px.x / px.y; vec3 q = onde(v + o) - p; float l = length(q) + 1e-4; s += max(0.0, dot(n, q / l) - .10) * smoothstep(R * 1.6, R * .3, l); }
        float ao = clamp(1.0 - s / 12.0 * 2.5, 0.0, 1.0); gl_FragColor = vec4(vec3(mix(ao, 1.0, smoothstep(45.0, 90.0, -p.z))), 1.0); }`, { z: { value: null }, pI: { value: new THREE.Matrix4() }, px: { value: new THREE.Vector2() }, esc: { value: 1 } });
    this.pBo = passe('uniform sampler2D t; uniform vec2 px; void main(){ float s = 0.0; for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) s += texture2D(t, v + (vec2(float(x), float(y)) - 1.5) * px).r; gl_FragColor = vec4(vec3(s / 16.0), 1.0); }', { t: { value: null }, px: { value: new THREE.Vector2() } });
  }
  tamanho(w, h) { if (this.w === w && this.h === h) return; this.w = w; this.h = h; this.cena.setSize(w, h); this.ao?.forEach(t => t.setSize(w >> 1, h >> 1)); this.n.forEach((t, i) => t.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1)))); this.fim.material.uniforms.asp.value = w / h; }
  render(tela = null, cam = null) {
    const r = this.r, D = this.desce.material.uniforms, U = this.sobe.material.uniforms, N = this.n; let a = this.cena; const ac = r.autoClear; r.autoClear = false;
    if (this.ao && cam) { const u = this.pAo.material.uniforms, [A, B] = this.ao; u.z.value = this.cena.depthTexture; u.pI.value.copy(cam.projectionMatrixInverse); u.px.value.set(1 / A.width, 1 / A.height); u.esc.value = cam.projectionMatrix.elements[5] * .5; r.setRenderTarget(A); this.pAo.render(r); const b = this.pBo.material.uniforms; b.t.value = A.texture; b.px.value.copy(u.px.value); r.setRenderTarget(B); this.pBo.render(r); this.fim.material.uniforms.tA.value = B.texture; }
    for (let i = 0; i < N.length; i++) { D.t.value = a.texture; D.p.value.set(1 / a.width, 1 / a.height); D.lim.value = i ? 0 : .95; r.setRenderTarget(N[i]); this.desce.render(r); a = N[i]; }
    for (let i = N.length - 1; i > 0; i--) { U.t.value = N[i].texture; U.p.value.set(1 / N[i].width, 1 / N[i].height); U.k.value = i > 3 ? 1.05 : .92; r.setRenderTarget(N[i - 1]); this.sobe.render(r); }
    const F = this.fim.material.uniforms; F.t.value = this.cena.texture; F.b.value = N[0].texture; r.setRenderTarget(tela); this.fim.render(r); r.autoClear = ac;
  }
  dispose() { this.cena.depthTexture?.dispose(); this.cena.dispose(); this.ao?.forEach(t => t.dispose()); this.n.forEach(t => t.dispose()); for (const q of [this.desce, this.sobe, this.fim, this.pAo, this.pBo].filter(Boolean)) { q.material.dispose(); q.dispose(); } }
}
