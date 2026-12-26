// ARENA HRYZ, pinturas vivas do mapa: chão com grão fino e lajes nítidas, água com fundo e espuma, rocha com musgo, folhas com vento, fogo.
// Tudo é acrescentado aos materiais comuns do Three.js (onBeforeCompile), então vale igual no gráfico Leve (Lambert) e no Ultra (Standard).
import * as THREE from 'three';
/** níveis de gráfico: relevo e metal (pbr), quanto mato aparece, tamanho da sombra e nitidez (pontos da tela por ponto do desenho) */
export const NIVEIS = {
  leve: { rotulo: 'Leve', pbr: false, fino: 0, mato: .3, sombra: 1024, pr: .8, piso: .6 },
  medio: { rotulo: 'Médio', pbr: false, fino: 1, mato: .6, sombra: 2048, pr: 1.05, piso: .75 },
  alto: { rotulo: 'Alto', pbr: true, fino: 1, mato: 1, sombra: 2048, pr: 1.4, piso: .9 },
  ultra: { rotulo: 'Ultra', pbr: true, fino: 2, mato: 1, sombra: 4096, pr: 2, piso: 1.1 },
};
export const ORDEM = ['leve', 'medio', 'alto', 'ultra'];

/** junta quatro imagens cinza numa textura só (uma leitura no lugar de quatro) */
export function empacota(L, w, h, ajusta) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }), D = new Uint8Array(w * h * 4);
  L.forEach((i, k) => { if (!i) return; g.drawImage(i, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data; for (let p = k, q = i._canal || 0; p < D.length; p += 4, q += 4) D[p] = d[q]; }); ajusta?.(D); c.width = c.height = 1;
  const t = new THREE.DataTexture(D, w, h); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
/** sorteio suave que repete sem emenda: R tem 64 casas (detalhe), G tem 64 casas somadas em 3 tamanhos (nuvens) */
export function ruidos(n = 256, c = 64) {
  let sem = 11; const ale = () => (sem = (sem * 16807) % 2147483647) / 2147483647, f = t => t * t * (3 - 2 * t), D = new Uint8Array(n * n * 4), camada = c => { const g = Float32Array.from({ length: c * c }, ale); return (x, y) => { const u = x / n * c, v = y / n * c, i = u | 0, j = v | 0, a = f(u - i), b = f(v - j), I = (i + 1) % c, J = (j + 1) % c; return (g[j * c + i] * (1 - a) + g[j * c + I] * a) * (1 - b) + (g[J * c + i] * (1 - a) + g[J * c + I] * a) * b; }; }, A = camada(c), B = [camada(5), camada(11), camada(23)];
  for (let y = 0, p = 0; y < n; y++) for (let x = 0; x < n; x++, p += 4) { D[p] = A(x, y) * 255; D[p + 1] = (B[0](x, y) * .6 + B[1](x, y) * .28 + B[2](x, y) * .12) * 255; D[p + 3] = 255; }
  const t = new THREE.DataTexture(D, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
const RUIDO = `
uniform sampler2D ruido;
float _h(vec2 p){ return fract(sin(dot(p, vec2(12.99, 78.23))) * 437.585); }
float _vn(vec2 p){ return texture2D(ruido, p / 64.).r; }
float _nuvem(vec2 g, float t){ return mix(.70, 1., smoothstep(.36, .60, texture2D(ruido, g * .0011 + vec2(t * .00035, t * .0002)).g)); }
`;
const POS = ' vec4 _w = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n _w = instanceMatrix * _w;\n#endif\n vP = (modelMatrix * _w).xyz;';
const NOR = ' vec3 _n = objectNormal;\n#ifdef USE_INSTANCING\n _n = mat3(instanceMatrix) * _n;\n#endif\n vN = normalize(mat3(modelMatrix) * _n);';
const BUMP = ' { vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition); vec3 r1 = cross(sy, normal), r2 = cross(normal, sx); float dt = dot(sx, r1); vec3 gr = sign(dt) * (dFdx(_alto) * r1 + dFdy(_alto) * r2); normal = normalize(abs(dt) * normal - gr); }';
/** põe trechos de código no material; `id` separa os programas na memória da placa */
export function pinta(m, U, id, { nuvem = true, vtx = '', vnor = '', cor = '', norm = '', brilho = '', rug = '', cab = '', vcab = '' }) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); const V = 'varying vec3 vP; varying vec3 vN; uniform float uT;\n', x = (t, a, b) => { if (!t.includes(a)) throw new Error('trecho ' + a); return t.replace(a, a + '\n' + b); };
    const RUI = nuvem ? RUIDO : RUIDO.replace(/float _nuvem\(.*\n/, 'float _nuvem(vec2 g, float t){ return .94; }\n');
    s.vertexShader = V + RUI + vcab + '\n' + x(x(s.vertexShader, '#include <beginnormal_vertex>', vnor + NOR), '#include <begin_vertex>', vtx + POS);
    let f = x(s.fragmentShader, m.vertexColors ? '#include <color_fragment>' : '#include <map_fragment>', cor); if (norm) f = x(f, '#include <normal_fragment_maps>', norm); if (brilho) f = x(f, '#include <emissivemap_fragment>', brilho); if (rug && f.includes('#include <roughnessmap_fragment>')) f = x(f, '#include <roughnessmap_fragment>', rug); s.fragmentShader = V + RUI + cab + '\n' + f;
  }; m.customProgramCacheKey = () => id; return m;
}

// ------------------------------------------------------------------ chão
const CAB_CHAO = `uniform sampler2D masc, grao;
float _praca(vec2 q){ vec2 k = vec2(q.x + 32.4, 25.2 - q.y); return (k.x > 0. && k.y > 0.) ? 12. - length(k) : min(-20.4 - q.x, q.y - 13.2); }
float _fio(float d, float l, float w){ return 1. - smoothstep(l - w, l + w, abs(d)); }`;
const corChao = fino => `
 vec2 _g = vP.xz; vec4 _m = texture2D(masc, vMapUv); vec4 _a = texture2D(grao, _g / 3.1), _gr = _a;
 ${fino ? '_gr = .5 + (_a - .5) * .8 + (texture2D(grao, _g.yx / 8.7 + .37) - .5) * .7;' : ''}
 float _me = smoothstep(.84, .96, _m.b), _te = min(1., _m.b / .7) * (1. - _me), _da = _m.a * 6. - 3., _nu = _nuvem(_g, uT), _v1 = _vn(_g * .31), _v2 = ${fino ? '_vn(_g * 1.7 + 9.)' : '_gr.g'};
 float _ar = 1. - smoothstep(.2, 1.3, _da + (_v2 - .5) * .8); float _d = mix(mix(_gr.r, _gr.g, _te), _gr.a, _ar);
 vec3 _c = diffuseColor.rgb; _c *= mix(1. + (_d - .5) * 3.3, 1. + (_gr.b - .5) * .22, _me);
 _c = mix(_c, _c * mix(vec3(.80, .98, .70), vec3(1.22, 1.13, .82), _v1), (1. - _me) * (1. - _te) * .9); _c = mix(_c, _c * vec3(1.13, 1.0, .84), _te * .7);
 float _fw = clamp(fwidth(_m.r), .012, .25), _lj = smoothstep(.115 - _fw, .115 + _fw, _m.r), _bo = smoothstep(.115, .36, _m.r);
 float _mu = smoothstep(.50, .74, _v1 * .55 + _v2 * .45 + (_gr.r - .5) * .5);
 vec3 _p = mix(vec3(.262, .240, .208), vec3(.178, .186, .194), ${fino ? '_vn(_g * .12 + 3.)' : '_v1'}) * (.66 + .72 * _m.g) * (1. + (_gr.b - .5) * 3.0); _p = mix(_p, vec3(.115, .165, .045) * (1. + (_gr.r - .5) * 3.), _mu * .72 * (1.15 - _bo * .5));
 _p *= mix(.60, 1.10, _bo); _c *= 1. - .62 * smoothstep(.0, .10, _m.r) * (1. - _lj); _c = mix(_c, _p, _lj);
 _c *= mix(.46, 1., smoothstep(-.35, .75, _da)); float _alto = mix((_d - .5) * .10 * (1. - _me), _bo * .075 + (_gr.b - .5) * .05, _lj); vec3 _luz = vec3(0.);
 if (abs(_g.x) > 19. && _me > .3) {                                           // praça de metal das bases: juntas e linhas de luz desenhadas na hora, sempre nítidas
  float az = _g.x < 0. ? 1. : -1.; vec2 q = _g * az; float pr = _praca(q); vec2 r = q - vec2(-42., 29.); float dn = length(r), an = atan(r.y, r.x), w = clamp(fwidth(dn), .006, .12);
  if (pr > .5) { float nr = floor(clamp((dn - 4.6) / 4.2, 0., 9.)), ns = nr < 1.5 ? 12. : nr < 2.5 ? 16. : nr < 4.5 ? 24. : 32., aa = an / 6.28319 * ns, fa = fract(aa), sa = floor(aa), ja = min(fa, 1. - fa) * 6.28319 / ns * max(dn, 1.), jr = 2.1 - abs(mod(dn - 4.6, 4.2) - 2.1), j = min(ja, jr);
   float jt = 1. - smoothstep(.045 - w, .045 + w, j); _c *= .93 + .30 * _h(vec2(sa, nr) + 7.); _c *= 1. + .30 * smoothstep(.05, .085, j) * (1. - smoothstep(.085, .17, j)); _c *= 1. - .86 * jt; _alto -= .05 * (1. - smoothstep(.04, .09, j));
   float tr = smoothstep(.2, .2 + w * 3., abs(sin(an * 12.))); _luz += (_fio(dn - 8.8, .05, w) + _fio(dn - 17.2, .045, w)) * tr; }
  _luz += _fio(pr - .32, .06, w) * step(.35, mod(q.x + q.y, 4.)); _luz *= _g.x < 0. ? vec3(.12, .62, 1.3) : vec3(1.4, .20, .10); }
 diffuseColor.rgb = _c * _nu;`;
export function tintaChao(m, U, fino) {
  return pinta(m, U, 'arChao' + fino, { cab: CAB_CHAO, cor: corChao(fino),
    norm: fino > 0 ? BUMP : '', brilho: ' totalEmissiveRadiance = totalEmissiveRadiance * .8 + _luz;', rug: ' roughnessFactor = mix(mix(roughnessFactor, .93, .6 * (1. - _me)), .34, (1. - smoothstep(-.1, .5, _da)) * (1. - _me));' });
}

/** gráfico Leve: pinta o chão inteiro uma vez numa imagem (cor na raiz quadrada, luz das linhas no alfa); depois é uma leitura só por ponto */
export function assaChao(r, U, solo, luz, w = 2048) {
  const h = Math.round(w * 104 / 132 / 2) * 2, t = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }), c = new THREE.Scene(), g = new THREE.BufferGeometry(); t.texture.anisotropy = 4; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 2, 0, 0, 0, 2, 0]), 3));
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: { ...U, solo: { value: solo }, luzes: { value: luz } }, vertexShader: 'varying vec2 vMapUv; varying vec3 vP; void main(){ vMapUv = position.xy; vP = vec3(position.x * 132. - 66., 0., position.y * 104. - 52.); gl_Position = vec4(position.xy * 2. - 1., 0., 1.); }',
    fragmentShader: `uniform sampler2D solo, luzes; uniform float uT; varying vec2 vMapUv; varying vec3 vP;${RUIDO}${CAB_CHAO}\nvoid main(){ vec4 diffuseColor = texture2D(solo, vMapUv);\n${corChao(1).replace('_nu = _nuvem(_g, uT)', '_nu = 1.')}\n vec3 _q = texture2D(luzes, vMapUv).rgb * .8 + _luz; gl_FragColor = vec4(sqrt(clamp(diffuseColor.rgb, 0., 1.)), min(1., max(_q.r, _q.b))); }` });
  const q = new THREE.Mesh(g, m); q.frustumCulled = false; c.add(q); const a = r.getRenderTarget(); r.setRenderTarget(t); r.render(c, new THREE.Camera()); r.setRenderTarget(a); g.dispose(); m.dispose(); return t.texture;
}
export const tintaPronta = (m, U) => pinta(m, U, 'arPronto', { cor: ' diffuseColor.rgb *= diffuseColor.rgb; float _lz = diffuseColor.a; diffuseColor.a = 1.;', brilho: ' totalEmissiveRadiance += _lz * (vP.x - vP.z * .7 < 0. ? vec3(.12, .62, 1.3) : vec3(1.4, .20, .10));' });

// ------------------------------------------------------------------ rocha, folhas
export const tintaRocha = (m, U, fino) => pinta(m, U, 'arRocha' + fino, { nuvem: fino > 0, cab: 'uniform sampler2D grao;', cor: `
 vec3 _q = abs(vN); vec2 _u = _q.y > .62 ? vP.xz : _q.x > _q.z ? vP.zy : vP.xy; vec4 _gr = texture2D(grao, _u / 2.7); float _v = _vn(vP.xz * .55 + vP.y * .4), _w2 = ${fino ? '_vn(_u * 2.6)' : '_gr.g'};
 vec3 _c = mix(vec3(.335, .315, .285), vec3(.235, .240, .250), _v) * (1. + (_gr.b - .5) * 2.3) * (.80 + .4 * _w2); ${fino ? '_c *= 1. - .30 * smoothstep(.55, .9, _vn(vec2(_u.x * .9, _u.y * 5.5))) * (1. - smoothstep(.4, .8, _q.y));' : ''}
 float _mu = smoothstep(.30, .78, vN.y + (_gr.r - .5) * 1.0) * smoothstep(.30, .52, ${fino ? '_vn(vP.xz * .95)' : '_v'} * .75 + _w2 * .3); _c = mix(_c, mix(vec3(.105, .165, .035), vec3(.215, .265, .070), _w2) * (1. + (_gr.r - .5) * 3.2), _mu * .92);
 float _ch = smoothstep(-.15, 1.25, vP.y + (_w2 - .5) * .5); _c *= mix(vec3(.46, .42, .34), vec3(1.), _ch); float _alto = (_gr.b - .5) * .05 + _mu * .04; diffuseColor.rgb = _c * _nuvem(vP.xz, uT);`, norm: fino ? BUMP : '' });
/** folhas: sopro de vento, normais de moita redonda, miolo escuro e pontas claras, cada pé com o seu tom */
export const tintaFolha = (m, U, tipo, fino = 1) => pinta(m, U, 'arFolha' + tipo + (fino > 0), { nuvem: fino > 0, cab: 'uniform sampler2D grao; varying vec3 vL; varying float vS;', vcab: 'varying vec3 vL; varying float vS;\n',
  vnor: tipo === 'copa' ? ' objectNormal = normalize(mix(objectNormal, normalize(position - vec3(0., -.15, 0.)), .72));' : tipo === 'pinheiro' ? ' objectNormal = normalize(mix(objectNormal, normalize(vec3(position.x, .55, position.z)), .55));' : ' objectNormal = normalize(mix(objectNormal, vec3(0., 1., 0.), .75));',
  vtx: `
 vL = position; vec3 _o = vec3(0.);
#ifdef USE_INSTANCING
 _o = instanceMatrix[3].xyz;
#endif
 vS = fract(sin(dot(_o.xz, vec2(12.99, 78.23))) * 437.58); { float _k = max(0., position.y) * ${tipo === 'pinheiro' ? '.014' : tipo === 'copa' ? '.045' : '.10'}; transformed.x += _k * (sin(uT * 1.5 + _o.x * .4 + _o.z * .3) + .5 * sin(uT * 3.7 + position.x * 4. + _o.z)); transformed.z += _k * .7 * sin(uT * 1.9 + _o.z * .5 + position.z * 3.); }`,
  cor: tipo === 'mato' ? ' diffuseColor.rgb *= mix(vec3(.72, .84, .6), vec3(1.12, 1.05, .8), vS) * _nuvem(vP.xz, uT);' : `
 vec4 _gr = texture2D(grao, vL.xz * 1.15 + vL.y * .7 + vS); float _b = ${tipo === 'copa' ? 'smoothstep(-.05, .95, vL.y + (_gr.r - .5) * .9)' : 'smoothstep(.15, 1.05, length(vL.xz) * .8 + (_gr.r - .5) * .8 + .25)'}; float _l = dot(diffuseColor.rgb, vec3(.3, .6, .1));
 vec3 _e = ${tipo === 'copa' ? 'mix(vec3(.010, .034, .012), mix(vec3(.040, .112, .026), vec3(.086, .134, .022), vS), _b)' : 'mix(vec3(.006, .024, .014), mix(vec3(.022, .076, .032), vec3(.040, .092, .028), vS), _b)'}; diffuseColor.rgb = _e * clamp(.55 + _l * 5., .5, 1.5) * (1. + (_gr.g - .5) * 2.4) * _nuvem(vP.xz, uT);`,
  norm: ' normal = normalize(vNormal);' });   // o avesso da folha recebe a mesma luz: sem isto ele fica preto

// ------------------------------------------------------------------ água
export function agua(U, fino, sol) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, sol: { value: sol.clone().normalize() } }, vertexShader: 'varying vec3 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; vec4 p = viewMatrix * w; p.xyz -= normalize(p.xyz) * .45; gl_Position = projectionMatrix * p; }',
    fragmentShader: `uniform sampler2D masc, onda, grao; uniform float uT; uniform vec3 sol; varying vec3 vP;${RUIDO}
 void main(){ vec2 g = vP.xz; float da = texture2D(masc, vec2((g.x + 66.) / 132., (g.y + 52.) / 104.)).a * 6. - 3., d = -da; if (d < -.12) discard;
  vec2 z = ${fino ? 'vec2(_vn(g * .42 + uT * .10), _vn(g * .42 + 31. - uT * .08)) - .5' : 'vec2(0.)'}; vec2 a = texture2D(onda, (g + z * .9) / 6.3 + vec2(uT * .021, uT * .013)).xy - .5, b = texture2D(onda, (vec2(g.x * .8 - g.y * .6, g.x * .6 + g.y * .8) - z.yx) / 9.7 - vec2(uT * .015, uT * .019)).xy - .5; vec2 k2 = (a + b) * .9 + z * .16; vec3 n = normalize(vec3(k2.x, 1., k2.y)), v = normalize(cameraPosition - vP);
  float f = .04 + .96 * pow(1. - max(dot(n, v), 0.), 5.), pf = smoothstep(.0, 2.3, d); vec3 c = mix(vec3(.070, .290, .250), vec3(.008, .078, .108), pf) * ${fino ? '(.82 + .5 * _vn(g * .23 + uT * .05))' : '(1.07 + (a.x + b.y) * .5)'};
  ${fino ? 'float ca = 1. - abs(texture2D(onda, g / 2.6 + a * .35 + uT * .03).x + texture2D(onda, g / 3.4 - b * .3 - uT * .024).y - 1.) * 3.4; c += vec3(.10, .23, .18) * pow(max(ca, 0.), 5.) * (1. - pf) * smoothstep(.1, .5, d);' : ''}
  c = mix(c, vec3(.22, .42, .56), clamp(f * 2.2 + (n.x + n.z) * .27, 0., .7)); vec3 h = normalize(sol + v); float e = pow(max(dot(n, h), 0.), 420.) * ${fino ? 'smoothstep(.45, .8, _vn(g * 3.1 + uT * .5))' : '.5'}; c += vec3(1., .92, .75) * e * 1.6; ${fino ? 'c *= _nuvem(g, uT);' : ''}
  float r = _vn(g * 2.1 + uT * .25), r2 = ${fino ? '_vn(g * 6. - uT * .3)' : 'clamp(.5 + (a.x + b.x) * 1.4, 0., 1.)'}, es = smoothstep(.34, .06, d + (r - .5) * .30), on = smoothstep(.78, .95, sin(d * 7.5 - uT * 1.1 + r * 3.2)) * smoothstep(1.35, .35, d) * smoothstep(.35, .7, r); float k = clamp(es * (.45 + .75 * r2) + on * .42 * r2 * 1.6, 0., 1.);
  c = mix(c, vec3(.62, .72, .70), k); gl_FragColor = vec4(c, max(smoothstep(-.10, .22, d) * mix(.50, .90, pf), k * smoothstep(-.12, .04, d) * .92));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
 }` });
}

// ------------------------------------------------------------------ fogo das tochas
export function fogo(U, P) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 2, 0, -1, 2, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('onde', new THREE.InstancedBufferAttribute(new Float32Array(P.flatMap(p => [p.x, p.y, p.z, p.s || 1])), 4)); g.instanceCount = P.length;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U, vertexShader: 'attribute vec4 onde; varying vec2 u; varying float s; void main(){ u = position.xy; s = onde.x + onde.z * 3.; vec4 p = viewMatrix * vec4(onde.xyz, 1.); vec3 c = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz * vec3(1., 1., .25)); p.xyz += (vec3(1., 0., 0.) * position.x * .85 + c * (position.y * 1.05 - .35)) * onde.w; p.z += .4; gl_Position = projectionMatrix * p; }',
    fragmentShader: `uniform float uT; varying vec2 u; varying float s;${RUIDO}
 void main(){ float y = u.y * .5, n = _vn(vec2(u.x * 2.2 + s, u.y * 2.4 - uT * 3.6)) * .65 + _vn(vec2(u.x * 5. - s, u.y * 5. - uT * 6.)) * .35, x = u.x + (n - .5) * 1.1 * y; float l = mix(.40, .03, pow(y, .8)), k = smoothstep(l + .20, l - .10, abs(x)) * smoothstep(1., .45, y + (n - .5) * .7) * smoothstep(0., .16, y); float hal = .20 * exp(-dot(vec2(u.x, u.y - .7), vec2(u.x, u.y - .7)) * 3.6);
  vec3 c = mix(vec3(1.5, .22, .02), vec3(2.0, 1.25, .35), smoothstep(.35, 1., k * (1.25 - y))); gl_FragColor = vec4(c * k + vec3(1., .34, .08) * hal, 1.); }` })); m.frustumCulled = false; m.renderOrder = 12; return m;
}
