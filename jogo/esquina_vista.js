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

const CEU = `
vec3 ceuCor(vec3 d, sampler2D ru){
  float h = max(d.y, 0.0), lado = pow(max(0.0, dot(normalize(d.xz + 1e-4), normalize(vec2(-0.55, -1.0)))), 2.5);
  vec3 alto = vec3(0.105, 0.185, 0.335), meio = vec3(0.34, 0.45, 0.60), baixo = mix(vec3(0.50, 0.55, 0.62), vec3(1.05, 0.50, 0.24), lado);
  vec3 c = mix(baixo, meio, smoothstep(0.0, 0.24, h)); c = mix(c, alto, smoothstep(0.16, 0.85, h));
  vec2 p = d.xz / (h + 0.16); float n = texture2D(ru, p * 0.055).g * 0.62 + texture2D(ru, p * 0.17 + 0.3).g * 0.38, nu = smoothstep(0.46, 0.74, n) * smoothstep(0.015, 0.14, h);
  float borda = smoothstep(0.46, 0.58, n) - smoothstep(0.58, 0.8, n);
  c = mix(c, mix(vec3(0.25, 0.30, 0.40), vec3(0.78, 0.46, 0.34), lado * 0.8 + 0.1), nu * 0.72) + vec3(0.95, 0.42, 0.18) * borda * lado * 0.55;
  return c;
}`;
export function criarCeu(ruido) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: { ru: { value: ruido } },
    vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.0); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 d; uniform sampler2D ru; ${CEU} void main(){ gl_FragColor = vec4(ceuCor(normalize(d), ru), 1.0); }` }));
  m.frustumCulled = false; m.renderOrder = -10; return m;
}
export function criarAmbiente(renderer, ceu) {
  const c = new THREE.Scene(), k = ceu.clone(); k.scale.setScalar(.1); c.add(k);
  const chao = new THREE.Mesh(new THREE.CircleGeometry(60, 24), new THREE.MeshBasicMaterial({ color: 0x14171c })); chao.rotation.x = -Math.PI / 2; chao.position.y = -2; c.add(chao);
  for (const [x, z, l] of [[-16, -4, 26], [16, 4, 26]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(l, 3), new THREE.MeshBasicMaterial({ color: new THREE.Color(3.2, 1.9, .85), side: THREE.DoubleSide })); p.position.set(x, .6, z); p.lookAt(0, .6, z); c.add(p); }
  const pm = new THREE.PMREMGenerator(renderer), t = pm.fromScene(c, .02, .1, 200).texture; pm.dispose(); return t;
}

/** fachada: cada janela decide se está acesa e de que cor; o vidro reflete o céu */
export function vestirFachada(mat, U) {
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uT: U.uT }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMu; varying vec3 vNm;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvMu = (modelMatrix * vec4(position, 1.0)).xyz; vNm = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vMu; varying vec3 vNm; float vidroF; vec3 luzF; float hF(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }`)
      .replace('#include <roughnessmap_fragment>', `luzF = texture2D(emissiveMap, vEmissiveMapUv).rgb; vidroF = smoothstep(.02, .10, max(luzF.r, max(luzF.g, luzF.b))); float roughnessFactor = mix(roughness, .07, vidroF); diffuseColor.rgb *= mix(vec3(mix(.72, 1.0, smoothstep(0.0, 9.0, vMu.y))), vec3(.20, .23, .28), vidroF);`)
      .replace('#include <emissivemap_fragment>', `
        { float lado = dot(abs(vNm), vec3(1.0, 0.0, 0.0)) > .5 ? vMu.z : vMu.x, s0 = vNm.x + vNm.z * 2.0; vec3 cel = vec3(floor(lado / 3.2 + 100.0), floor((vMu.y - .15) / 3.2), s0 * 7.0 + 40.0);
          float a = hF(cel), b = hF(cel + 17.0), terreo = 1.0 - step(3.35, vMu.y); vec3 tom = mix(vec3(1.0, .60, .27), vec3(1.0, .80, .55), b); tom = mix(tom, vec3(.62, .82, 1.0), step(.90, b));
          float liga = mix(step(.50, a) * (.55 + .75 * b), 1.75, terreo); totalEmissiveRadiance = luzF * liga * mix(tom * 1.5, vec3(1.25, .95, .66), terreo); }`);
  }; mat.customProgramCacheKey = () => 'fachada-cinema'; return mat;
}

/** chão: asfalto molhado, faixas, calçada de lajes; o reflexo vem de uma segunda câmera debaixo do chão */
export function criarChao(U, { reflexo = true } = {}) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6, metalness: 0, envMapIntensity: .75 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMu; varying vec4 vRe; uniform mat4 mRe;').replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 w = modelMatrix * vec4(transformed, 1.0); vMu = w.xyz; vRe = mRe * w; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vMu; varying vec4 vRe; uniform sampler2D ru; uniform sampler2D tRe; uniform float uT; uniform float uChuva; uniform float uQueima; float poca; vec2 ond; float calc;
      float faixa(float x, float l){ float w = fwidth(x) * .8 + .004; return 1.0 - smoothstep(l - w, l + w, abs(x)); }`)
      .replace('#include <map_fragment>', `
      { vec2 p = vMu.xz; float g = texture2D(ru, p * .9).r, g2 = texture2D(ru, p * .23).r, mA = texture2D(ru, p * .031).g, mB = texture2D(ru, p * .011 + .4).g; calc = step(.08, vMu.y);
        vec3 asf = vec3(.050, .053, .060) * (.62 + .55 * g + .35 * g2) * (.75 + .5 * mB); float rem = smoothstep(.62, .64, texture2D(ru, floor(p * .17) * .137).r) * .0; asf *= 1.0 - rem;
        // pinturas gastas
        float gasto = smoothstep(.20, .62, g2 * .6 + mA * .5), tin = 0.0; bool av = abs(p.x) < 8.0 && (p.y > -14.6 || p.y < -39.4), rt = p.y < -20.0 && p.y > -34.0 && abs(p.x) > 13.4;
        if (av) { tin = max(faixa(abs(p.x) - .16, .06), max(faixa(abs(p.x) - 7.55, .06), faixa(abs(p.x) - 4.0, .06) * step(.5, fract(p.y / 7.0)))); }
        if (rt) tin = max(faixa(abs(p.y + 27.0) - .16, .06), 0.0);
        float zeb = step(.5, fract(p.x / 1.15)), zeb2 = step(.5, fract(p.y / 1.15));
        if (abs(p.x) < 7.7) tin = max(tin, zeb * (step(-19.2, p.y) * step(p.y, -15.8) + step(-38.2, p.y) * step(p.y, -34.8)));
        if (p.y < -20.3 && p.y > -33.7) tin = max(tin, zeb2 * (step(9.0, abs(p.x)) * step(abs(p.x), 12.4)));
        if (abs(p.x) < 7.6 && p.x > .3) tin = max(tin, step(-15.0, p.y) * step(p.y, -14.65)); if (p.x < -.3 && p.x > -7.6) tin = max(tin, step(-39.35, p.y) * step(p.y, -39.0));
        vec3 amar = (av && abs(abs(p.x) - .16) < .15) || (rt && abs(abs(p.y + 27.0) - .16) < .15) ? vec3(.62, .40, .06) : vec3(.62, .62, .60);
        asf = mix(asf, amar, clamp(tin, 0.0, 1.0) * mix(.28, .92, gasto));
        // calçada
        vec2 q = p / vec2(1.2, 1.2); q.x += floor(q.y) * .5; vec2 fq = abs(fract(q) - .5); float junta = smoothstep(.485 - fwidth(q.x), .497, max(fq.x, fq.y)); float tl = texture2D(ru, floor(q) * .173 + .07).r;
        vec3 cal = vec3(.215, .205, .195) * (.70 + .45 * tl + .30 * g) * (1.0 - .62 * junta) * (.8 + .35 * mB); vec3 b = mix(asf, cal, calc);
        poca = smoothstep(.50, .74, mA * .62 + mB * .45 + (g2 - .5) * .10 + (1.0 - calc) * .055 + smoothstep(6.4, 7.9, abs(p.x)) * step(abs(p.x), 8.0) * .16);
        ond = (texture2D(ru, p * .35).ba - .5) * mix(1.0, .10, poca);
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

/** câmera espelhada no chão */
export class Reflexo {
  constructor(tam, tipo) { this.rt = new THREE.WebGLRenderTarget(tam[0], tam[1], { type: tipo, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); this.cam = new THREE.PerspectiveCamera(); this.m = new THREE.Matrix4(); this.p = new THREE.Plane(); }
  render(r, cena, c) {
    const k = this.cam, w = new THREE.Vector3().setFromMatrixPosition(c.matrixWorld), rot = new THREE.Matrix4().extractRotation(c.matrixWorld), al = new THREE.Vector3(0, 0, -1).applyMatrix4(rot).add(w), up = new THREE.Vector3(0, 1, 0).applyMatrix4(rot);
    k.position.set(w.x, -w.y, w.z); al.y *= -1; up.y *= -1; k.up.copy(up); k.lookAt(al); k.near = c.near; k.far = c.far; k.updateMatrixWorld(); k.projectionMatrix.copy(c.projectionMatrix); k.projectionMatrixInverse.copy(c.projectionMatrixInverse);
    this.m.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(k.projectionMatrix).multiply(k.matrixWorldInverse);
    // só o que está acima do chão entra no espelho
    const pl = this.p.set(new THREE.Vector3(0, 1, 0), -.02).applyMatrix4(k.matrixWorldInverse), cp = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), e = k.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(cp.x) + e[8]) / e[0], (Math.sign(cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); cp.multiplyScalar(2 / cp.dot(q)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w;
    k.layers.set(0); r.setRenderTarget(this.rt); r.clear(); r.render(cena, k); r.setRenderTarget(null);
  }
  dispose() { this.rt.dispose(); }
}

const VQ = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }', passe = (f, u) => new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: VQ, fragmentShader: 'varying vec2 v;\n' + f, uniforms: u, depthTest: false, depthWrite: false }));
/** acabamento: brilho nas luzes, curva de cor de filme e o efeito do tempo parado */
export class Acabamento {
  constructor(r, tipo, amostras) {
    this.r = r; this.cena = new THREE.WebGLRenderTarget(4, 4, { type: tipo, samples: amostras }); this.tipo = tipo; this.n = []; for (let i = 0; i < 6; i++) this.n.push(new THREE.WebGLRenderTarget(4, 4, { type: tipo, depthBuffer: false }));
    this.desce = passe('uniform sampler2D t; uniform vec2 p; uniform float lim; void main(){ vec3 c = (texture2D(t, v + p * vec2(-1.,-1.)).rgb + texture2D(t, v + p * vec2(1.,-1.)).rgb + texture2D(t, v + p * vec2(-1.,1.)).rgb + texture2D(t, v + p * vec2(1.,1.)).rgb) * .125 + texture2D(t, v).rgb * .5; if (lim > 0.0) { c = min(c, vec3(14.0)); float l = max(c.r, max(c.g, c.b)); c *= smoothstep(lim, lim * 2.6, l); } gl_FragColor = vec4(c, 1.0); }', { t: { value: null }, p: { value: new THREE.Vector2() }, lim: { value: 0 } });
    this.sobe = passe('uniform sampler2D t; uniform vec2 p; uniform float k; void main(){ vec3 c = texture2D(t, v).rgb * 4.0; c += (texture2D(t, v + p * vec2(-1.,0.)).rgb + texture2D(t, v + p * vec2(1.,0.)).rgb + texture2D(t, v + p * vec2(0.,-1.)).rgb + texture2D(t, v + p * vec2(0.,1.)).rgb) * 2.0; c += texture2D(t, v + p * vec2(-1.,-1.)).rgb + texture2D(t, v + p * vec2(1.,-1.)).rgb + texture2D(t, v + p * vec2(-1.,1.)).rgb + texture2D(t, v + p * vec2(1.,1.)).rgb; gl_FragColor = vec4(c / 16.0 * k, 1.0); }', { t: { value: null }, p: { value: new THREE.Vector2() }, k: { value: 1 } });
    Object.assign(this.sobe.material, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
    this.fim = passe(`uniform sampler2D t, b; uniform float par, onda, tempo, asp, luzG; uniform vec2 cen;
      vec3 aces(vec3 x){ x = mat3(.59719, .07600, .02840, .35458, .90834, .13383, .04823, .01566, .83777) * x; vec3 a = x * (x + .0245786) - .000090537, c = x * (.983729 * x + .4329510) + .238081; x = a / c; return clamp(mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602) * x, 0.0, 1.0); }
      void main(){ vec2 u = v, d = (v - cen) * vec2(asp, 1.0); float L = length(d), an = exp(-pow((L - onda * 1.9) * 9.0, 2.0)) * step(.001, onda) * (1.0 - onda); u -= normalize(d + 1e-5) * an * .045 / vec2(asp, 1.0);
        vec2 q = v - .5; float ca = (.0009 + an * .010 + par * .0012) * dot(q, q) * 4.0; vec3 c = vec3(texture2D(t, u + q * ca).r, texture2D(t, u).g, texture2D(t, u - q * ca).b); vec3 bl = texture2D(b, u).rgb; c += bl * .34 + an * vec3(.10, .32, .55);
        float l = dot(c, vec3(.2126, .7152, .0722)), quente = clamp((c.r - c.b * 1.25) / (c.r + .05) * 1.7, 0.0, 1.0); vec3 fr = mix(vec3(l), c, .42) * vec3(.80, 1.0, 1.24); c = mix(c, mix(fr, c * 1.04, quente), par * .82);
        c = aces(c * luzG); c = pow(c, vec3(1.0 / 2.2)); c = mix(c, c * c * (3.0 - 2.0 * c), .22); c = mix(c, c * vec3(1.03, 1.0, .965) + vec3(0.0, .004, .014), .8);
        c *= 1.0 - dot(q, q) * (.42 + par * .35); float gr = fract(sin(dot(gl_FragCoord.xy + fract(tempo) * 61.0, vec2(12.9898, 78.233))) * 43758.5453) - .5; c += gr * .016; gl_FragColor = vec4(c, 1.0); }`,
      { t: { value: null }, b: { value: null }, par: { value: 0 }, onda: { value: 0 }, tempo: { value: 0 }, asp: { value: 1 }, luzG: { value: 1 }, cen: { value: new THREE.Vector2(.5, .45) } });
  }
  tamanho(w, h) { if (this.w === w && this.h === h) return; this.w = w; this.h = h; this.cena.setSize(w, h); this.n.forEach((t, i) => t.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1)))); this.fim.material.uniforms.asp.value = w / h; }
  render(tela = null) {
    const r = this.r, D = this.desce.material.uniforms, U = this.sobe.material.uniforms, N = this.n; let a = this.cena; const ac = r.autoClear; r.autoClear = false;
    for (let i = 0; i < N.length; i++) { D.t.value = a.texture; D.p.value.set(1 / a.width, 1 / a.height); D.lim.value = i ? 0 : .95; r.setRenderTarget(N[i]); this.desce.render(r); a = N[i]; }
    for (let i = N.length - 1; i > 0; i--) { U.t.value = N[i].texture; U.p.value.set(1 / N[i].width, 1 / N[i].height); U.k.value = i > 3 ? 1.05 : .92; r.setRenderTarget(N[i - 1]); this.sobe.render(r); }
    const F = this.fim.material.uniforms; F.t.value = this.cena.texture; F.b.value = N[0].texture; r.setRenderTarget(tela); this.fim.render(r); r.autoClear = ac;
  }
  dispose() { this.cena.dispose(); this.n.forEach(t => t.dispose()); for (const q of [this.desce, this.sobe, this.fim]) { q.material.dispose(); q.dispose(); } }
}
