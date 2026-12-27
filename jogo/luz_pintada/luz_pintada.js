// LUZ PINTADA DA CIDADE: a sombra dos prédios e árvores e a claridade do céu vêm prontas de uma textura (ver assar.js e preparar.py).
// O celular não redesenha mais a cidade para fazer sombra, e até a qualidade Leve tem sombra. Só o que se mexe usa sombra calculada na hora.
import * as THREE from 'three';

export const REGIAO = { x: 5, z: -70, lado: 640 }, TAM = 4096;                       // quadrado da cidade coberto, em metros
export const SOL = { dia: [-75, 130, 60], noite: [55, 110, -65] };                   // direção do sol e da lua (a mesma da luz do jogo)

const branco = () => { const t = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); t.needsUpdate = true; return t; };
const preto = () => { const t = new THREE.DataTexture(new Uint8Array([0]), 1, 1, THREE.RedFormat); t.needsUpdate = true; return t; };
export const U = {                                                                    // os mesmos uniformes servem a todos os materiais
  tLpChao: { value: branco() }, tLpAlt: { value: preto() }, lpReg: { value: new THREE.Vector4(REGIAO.x, REGIAO.z, 1 / REGIAO.lado, 0) },
  lpDir: { value: new THREE.Vector2(SOL.dia[0] / SOL.dia[1], SOL.dia[2] / SOL.dia[1]) },
  lpMin: { value: 0 },                                                             // quanto do sol ainda chega na sombra (a qualidade Leve não tem a cor do céu, então a sombra dela é mais clara)
  lpCima: { value: new THREE.Color(0, 0, 0) }, lpLado: { value: new THREE.Color(0, 0, 0) }, lpBaixo: { value: new THREE.Color(0, 0, 0) },
};
/** cor média do céu vista por uma superfície virada para cima, para o lado e para baixo (o mesmo céu de criarAmbiente, já somado) */
function corDoCeu({ sol, zenite, horizonte, chao }) {
  const L = Math.hypot(...sol), S = sol.map(v => v / L), N = 1500, face = n => { const t = [0, 0, 0]; let w = 0;
    for (let i = 0; i < N; i++) { const y = 1 - 2 * (i + .5) / N, r = Math.sqrt(1 - y * y), f = i * 2.399963, d = [r * Math.cos(f), y, r * Math.sin(f)], c = d[0] * n[0] + d[1] * n[1] + d[2] * n[2]; if (c <= 0) continue; w += c;
      for (let k = 0; k < 3; k++) { let v; if (y >= 0) { const h = Math.pow(y, .55), s = Math.max(0, d[0] * S[0] + y * S[1] + d[2] * S[2]); v = horizonte[k] + (zenite[k] - horizonte[k]) * h + [1, .93, .8][k] * (Math.pow(s, 24) * .5 + Math.pow(s, 600) * 30); } else v = horizonte[k] * .75 + (chao[k] - horizonte[k] * .75) * Math.min(1, -y * 3); t[k] += v * c; } }
    return t.map(v => v / w); };
  const lados = [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]].map(face); return [face([0, 1, 0]), [0, 1, 2].map(k => lados.reduce((a, l) => a + l[k], 0) / 4), face([0, -1, 0])];
}
const ceus = new Map();
/** cor do céu usada pelos materiais simples nas qualidades Média e Alta; null apaga (na Leve a luz geral já é mais forte) */
export function definirCeu(cfg) { U.lpMin.value = cfg ? 0 : 0.6; if (!cfg) { for (const k of ['lpCima', 'lpLado', 'lpBaixo']) U[k].value.setRGB(0, 0, 0); return; } const id = JSON.stringify(cfg); if (!ceus.has(id)) ceus.set(id, corDoCeu(cfg)); const [a, b, c] = ceus.get(id); U.lpCima.value.setRGB(...a); U.lpLado.value.setRGB(...b); U.lpBaixo.value.setRGB(...c); }
/** o mesmo, com as cores já medidas numa foto do céu */
export function definirCeuCores(cima, lado, baixo) { U.lpMin.value = 0; U.lpCima.value.setRGB(...cima); U.lpLado.value.setRGB(...lado); U.lpBaixo.value.setRGB(...baixo); }
const VERT_DEF = 'varying vec3 vLpP; varying vec3 vLpN;';
const VERT = `
{ vec4 lpW = vec4(transformed, 1.0); vec3 lpN = objectNormal;
#ifdef USE_INSTANCING
  lpW = instanceMatrix * lpW; lpN = mat3(instanceMatrix) * lpN;
#endif
  vLpP = (modelMatrix * lpW).xyz; vLpN = mat3(modelMatrix) * lpN; }`;
const FRAG_DEF = `varying vec3 vLpP; varying vec3 vLpN; uniform sampler2D tLpChao, tLpAlt; uniform vec4 lpReg; uniform vec2 lpDir;
// x = quanto do sol chega, y = quanto do céu chega
vec2 luzPintada() {
  if (lpReg.w < 0.01) return vec2(1.0);
  vec3 p = vLpP; vec2 q = (p.xz - lpDir * p.y - lpReg.xy) * lpReg.z;
  if (min(q.x, q.y) < 0.002 || max(q.x, q.y) > 0.998) return vec2(1.0);
  vec2 r;
  if (p.y < 0.5 && vLpN.y > 0.3) r = texture2D(tLpChao, q).ra;
  else {
    p += normalize(vLpN) * 0.35; q = (p.xz - lpDir * p.y - lpReg.xy) * lpReg.z * 2048.0 - 0.5;
    vec2 i = floor(q), f = q - i; i = (i + 0.5) / 2048.0; float d = 1.0 / 2048.0, h = (p.y + 0.45) / 51.0;
    vec4 s = step(vec4(texture2D(tLpAlt, i).r, texture2D(tLpAlt, i + vec2(d, 0.0)).r, texture2D(tLpAlt, i + vec2(0.0, d)).r, texture2D(tLpAlt, i + vec2(d, d)).r), vec4(h));
    r = vec2(mix(mix(s.x, s.y, f.x), mix(s.z, s.w, f.x), f.y), 1.0);
  }
  return mix(vec2(1.0), vec2(r.x, 0.35 + 0.65 * r.y), lpReg.w);
}`;
const feitos = new WeakSet();
/** ensina o material a ler a luz pintada (Lambert, Phong ou Standard). ceu: soma também a cor do céu, no lugar do reflexo calculado do material realista */
export function pintar(mat, ceu = false) {
  ceu = ceu === true;
  if (!mat || feitos.has(mat) || !(mat.isMeshLambertMaterial || mat.isMeshPhongMaterial || mat.isMeshStandardMaterial)) return mat;
  feitos.add(mat); const antes = mat.onBeforeCompile, chave = mat.customProgramCacheKey.call(mat); mat.customProgramCacheKey = () => `luzpintada4${ceu ? 'c' : ''}|` + chave;
  mat.onBeforeCompile = (sh, r) => {
    antes?.call(mat, sh, r); Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_DEF).replace('#include <project_vertex>', '#include <project_vertex>' + VERT);
    const luzes = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n#if UNROLLED_LOOP_INDEX == 0\n directLight.color *= mix(lpMin, 1.0, lpLuz.x);\n#endif');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG_DEF + (ceu ? '\nuniform vec3 lpCima, lpLado, lpBaixo;' : '') + '\nuniform float lpMin;')
      .replace('#include <lights_fragment_begin>', 'vec2 lpLuz = luzPintada();\n' + luzes)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + (ceu ? ' { float lpY = normalize(vLpN).y; vec3 lpC = mix(lpLado, lpY > 0.0 ? lpCima : lpBaixo, lpY * lpY); reflectedLight.indirectDiffuse += (diffuseColor.rgb + 0.05) * lpC; }\n' : '') + ' reflectedLight.indirectDiffuse *= lpLuz.y;');
  };
  mat.needsUpdate = true; return mat;
}
/** pinta todos os materiais de um objeto, inclusive os guardados para outras qualidades */
export function pintarObjeto(obj) { obj?.traverse(m => { if (m.isMesh) for (const mt of [].concat(m.material || [], m.userData.matPbr || [], m.userData.matLeve || [])) pintar(mt); }); }

const AQUI = new URL('./', import.meta.url).href;
export class LuzPintada {
  constructor(renderer, ktx2) { this.r = renderer; this.ktx2 = ktx2; this.cache = {}; this.quer = null; this.tem = false; }
  async _carregar(q) {
    const chao = this.ktx2.loadAsync(AQUI + `chao_${q}.ktx2?v=2`), im = new Image(); im.src = AQUI + `altura_${q}.png?v=2`; await im.decode();
    const c = document.createElement('canvas'); c.width = c.height = 2048; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, 2048, 2048).data, h = new Uint8Array(2048 * 2048); for (let i = 0; i < h.length; i++) h[i] = d[i * 4];
    const alt = new THREE.DataTexture(h, 2048, 2048, THREE.RedFormat); alt.minFilter = alt.magFilter = THREE.NearestFilter; alt.needsUpdate = true; const t = await chao; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 2; return { t, alt };
  }
  /** troca entre dia e noite; a primeira vez baixa a textura (cerca de 1,2 MB). Se falhar, o jogo volta à sombra calculada */
  async definir(noite) {
    const q = noite ? 'noite' : 'dia'; if (this.quer === q) return this.tem; this.quer = q;
    try { const { t, alt } = await (this.cache[q] ??= this._carregar(q)); if (this.quer !== q) return this.tem; U.tLpChao.value = t; U.tLpAlt.value = alt; const s = SOL[q]; U.lpDir.value.set(s[0] / s[1], s[2] / s[1]); this.tem = true; }
    catch (e) { console.warn('luz pintada', e); this.tem = false; this.quer = null; delete this.cache[q]; }
    return this.tem;
  }
  /** força 0 desliga (Lua, Marte, interiores) */
  forca(f) { U.lpReg.value.w = this.tem ? f : 0; }
}
