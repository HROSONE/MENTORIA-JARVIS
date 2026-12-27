// VISUAL DE CINEMA NA CIDADE (o mesmo da Avenida HRYZ, ver esquina_vista.js): céu fotografado para cada hora, foto e relevo nas paredes e no chão,
// salas com fundo atrás dos vidros, chão molhado que reflete, folhas de verdade nas copas e acabamento de filme.
// Tudo é feito em cima dos materiais simples (Lambert), que já leem a luz pintada: o realista do Three custava metade do quadro no celular.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { texRuido, camadas, Acabamento, Reflexo } from './esquina_vista.js';
import { definirCeuCores } from './luz_pintada/luz_pintada.js';

/** T: lado das fotos; relevo, salas, espelho (fração da tela), acab: brilho e curva de filme, ao: sombra de contato */
export const NIVEIS = {
  // a Leve continua com o visual simples (nada daqui é baixado)
  medio: { T: 512, relevo: false, salas: 256, espelho: 0, acab: false, rapido: true },     // celular: a mesma cara com um terço das leituras de textura
  alto: { T: 1024, relevo: true, salas: 512, espelho: .4, acab: true, amostras: 2, rapido: true },
  ultra: { T: 1024, relevo: true, salas: 512, espelho: .75, acab: true, amostras: 4, ao: true },
};
const PI2 = Math.PI * 2, az = (x, z) => Math.atan2(z, x) / PI2;
/** sol: ponto da foto onde está o sol (fração da largura); az: para que lado ele deve ficar na cidade (o mesmo lado da luz do jogo) */
const CEUS = {
  dia: { url: './jogo/cidade_nova/ceu_dia.webp', sol: .5947, az: az(-75, 60) },
  tarde: { url: './jogo/esquina/ceu.webp', sol: .585, az: az(-75, 60) },
  chuva: { url: './jogo/cidade_nova/ceu_chuva.webp', sol: .4678, az: az(-75, 60) },
  noite: { url: './jogo/cidade_nova/ceu_noite.webp', sol: .5986, az: az(55, -65) },
};
const VMAX = .51953;                                                                // a foto guarda só o céu e um pouco abaixo do horizonte
const preto = (() => { const t = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); t.needsUpdate = true; return t; })();
const pilha1 = () => { const t = new THREE.DataArrayTexture(new Uint8Array([148, 148, 148, 255]), 1, 1, 1); t.needsUpdate = true; return t; };
/** uniformes repartidos por todos os materiais da cidade */
export const C = {
  ru: { value: null }, mC: { value: pilha1() }, mR: { value: pilha1() }, mS: { value: pilha1() }, tFolha: { value: preto }, tCeuR: { value: preto }, tRe: { value: preto }, mRe: { value: new THREE.Matrix4() },
  uRe: { value: 0 }, uEsp: { value: 0 }, uMolha: { value: 0 }, uNoite: { value: 0 }, uT: { value: 0 }, uChuva: { value: 0 }, uFoco: { value: 0 }, uTela: { value: new THREE.Vector2(1, 1) },     // folha entre a câmera e o personagem some
};
const imagem = async u => { const i = new Image(); i.src = u; await i.decode(); return i; };

const COMUM = `
varying vec3 vCi; varying vec3 vCn; uniform sampler2D ru, tCeuR; uniform float uMolha, uNoite, uEsp, uT, uChuva;
float cDist, cChao = 0.0, cVidro = 0.0, cPoca = 0.0, cFoto = 1.0, cRug = .6; vec2 cOnd = vec2(0.0);
vec3 ceuR(vec3 d, float lod){ float u = atan(d.z, d.x) / 6.2831853, e = asin(clamp(d.y, -1.0, 1.0)) * 57.29578; return textureLod(tCeuR, vec2(u, clamp((.5 - e / 180.0) / ${VMAX}, .01, .955)), lod).rgb; }`;
const FOTOS = `precision highp sampler2DArray; uniform sampler2DArray mC, mR, mS;
#ifdef RAPIDO
vec3 cor2(sampler2DArray t, vec3 q, vec2 dx, vec2 dy){ vec3 c = textureLod(t, q, .5 * log2(max(dot(dx, dx), dot(dy, dy)) * LADO2) - .9).rgb; return c * c; }
vec2 relv(vec3 q, vec2 dx, vec2 dy){ return textureLod(mR, q, .5 * log2(max(dot(dx, dx), dot(dy, dy)) * LADO2) - .7).rg; }
vec3 semRep(sampler2DArray t, vec2 p, float l, vec2 dx, vec2 dy, float k){ return textureLod(t, vec3(p, l), .5 * log2(max(dot(dx, dx), dot(dy, dy)) * LADO2) - .9).rgb; }
#else
vec2 relv(vec3 q, vec2 dx, vec2 dy){ return textureGrad(mR, q, dx, dy).rg; }
vec3 cor2(sampler2DArray t, vec3 q, vec2 dx, vec2 dy){ return pow(textureGrad(t, q, dx, dy).rgb, vec3(2.2)); }
vec3 semRep(sampler2DArray t, vec2 p, float l, vec2 dx, vec2 dy, float k){ float i = floor(k), f = smoothstep(.3, .7, fract(k)); vec2 a = sin(vec2(3.0, 7.0) * i) * 7.3, b = sin(vec2(3.0, 7.0) * (i + 1.0)) * 7.3; return mix(textureGrad(t, vec3(p + a, l), dx, dy).rgb, textureGrad(t, vec3(p + b, l), dx, dy).rgb, f); }
#endif`;
const VERT = '#include <common>\nvarying vec3 vCi; varying vec3 vCn;';
// a névoa tem a cor do pedaço de céu que está atrás: o fim da rua some no horizonte sem degrau
const NEVOA = `#ifdef USE_FOG
{ float fF = smoothstep(fogNear, fogFar, vFogDepth); vec3 fd = normalize(vCi - cameraPosition); fd.y = max(fd.y, .02); if (fF > .003) gl_FragColor.rgb = mix(gl_FragColor.rgb, NEVCOR, fF); }
#endif`;
/** no Three a névoa vem depois da curva de cor; aqui ela entra antes, para bater com o céu */
const comNevoa = f => f.replace('#include <tonemapping_fragment>', NEVOA.replace('NEVCOR', 'ceuR(normalize(fd), 3.0)') + '\n#include <tonemapping_fragment>').replace('#include <fog_fragment>', '');

function base(mat, chave, troca, rapido = false) {
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, C); s.vertexShader = s.vertexShader.replace('#include <common>', VERT).replace('#include <project_vertex>', `#include <project_vertex>
{ vec4 w = vec4(transformed, 1.0); vec3 n = objectNormal;
#ifdef USE_INSTANCING
  w = instanceMatrix * w; n = mat3(instanceMatrix) * n;
#endif
  vCi = (modelMatrix * w).xyz; vCn = normalize(mat3(modelMatrix) * n); }`);
    s.fragmentShader = comNevoa(troca(s.fragmentShader.replace('#include <common>', (rapido ? `#define RAPIDO\n#define LADO2 ${rapido}.0\n` : '') + '#include <common>\n' + COMUM)));
  };
  mat.customProgramCacheKey = () => `cine5-${rapido || ''}${chave}`; return mat;
}
const MANCHAS = `
#ifdef RAPIDO
 float macW = .6;
#else
 float macW = texture2D(ru, vec2((vCi.x + vCi.z) * .018, vCi.y * .032)).g;
#endif
 diffuseColor.rgb *= mix(.70, 1.0, smoothstep(0.0, 2.4, vCi.y)) * mix(.95, 1.06, smoothstep(2.5, 28.0, vCi.y)) * mix(.88, 1.06, macW);`;

/** fachadas dos prédios (atlas de videos/biblioteca3d/cidade_nova): foto e relevo na parede, sala atrás de cada vidro e o céu refletido no vidro */
export function vestirFachada(mat, N) {
  return base(mat, `fachada${N.relevo ? 1 : 0}${N.salas ? 1 : 0}`, f => f
    .replace('float cDist', `vec2 uvP, cel; float camada = 1.0, colF, estF, perto; vec3 luzF, tanF; float hF(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }\n${FOTOS}\nfloat cDist`)
    .replace('#include <color_fragment>', `#include <color_fragment>
    { vec2 cu = vMapUv * 8.0; colF = floor(cu.x); estF = floor(cu.y); cel = fract(cu); tanF = vec3(vCn.z, 0.0, -vCn.x); cDist = distance(vCi, cameraPosition); perto = uEsp > .5 ? 0.0 : smoothstep(80.0, 60.0, cDist); luzF = texture2D(emissiveMap, vEmissiveMapUv).rgb; cVidro = smoothstep(.02, .22, max(luzF.r, max(luzF.g, luzF.b)));
      if (colF == 5.0) { float aw = estF == 0.0 || estF == 3.0 || estF == 4.0 || estF == 6.0 ? .405 : .275; cVidro = step(.09, cel.x) * step(cel.x, .912) * step(aw, cel.y) * step(cel.y, .85) * smoothstep(.006, .010, abs(cel.x - .355)) * smoothstep(.006, .010, abs(cel.x - .645)); } else if (colF == 6.0) cVidro *= step(.25, cel.x) * step(cel.x, .77) * step(.24, cel.y);
      vec3 gx = dFdx(vCi), gy = dFdy(vCi); float s = dot(vCi, tanF);
      if (perto > 0.0 && cVidro < .99) { vec3 m = textureLod(map, vMapUv, 2.0).rgb; float tij = estF == 2.0 ? smoothstep(.26, .44, (m.r - m.g) / (m.r + .01)) : 0.0; camada = tij > .5 ? 0.0 : estF == 1.0 || estF == 5.0 || estF == 7.0 ? 2.0 : 1.0; float tm = camada < .5 ? 2.0 : camada < 1.5 ? 2.4 : 3.2; uvP = vec2(s, -vCi.y) / tm;
        vec3 c = cor2(mC, vec3(uvP, camada), vec2(dot(gx, tanF), -gx.y) / tm, vec2(dot(gy, tanF), -gy.y) / tm); vec3 v = mix(diffuseColor.rgb * mix(vec3(1.0), c / .30, camada < .5 ? 0.0 : .85), c * vec3(1.10, .92, .86) * (.55 + .45 * vColor), tij);
        
#ifdef RAPIDO
 float es = texture2D(ru, vec2(s * .30, vCi.y * .022)).g, mn = es;
#else
 float es = texture2D(ru, vec2(s * .30, vCi.y * .022)).g * .65 + texture2D(ru, vec2(s * .9, vCi.y * .05) + .3).g * .35, mn = texture2D(ru, vec2(s, vCi.y) * .035).g;
#endif
 v *= mix(.91, 1.03, smoothstep(.22, .70, es)) * mix(.84, 1.08, mn) * mix(.66, 1.0, smoothstep(.1, 1.5 + mn * 2.0, vCi.y)); diffuseColor.rgb = mix(diffuseColor.rgb, v, perto); }
      ${MANCHAS} diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.030, .034, .038), cVidro${N.salas ? '' : ' * .75'}); }`)
    .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
    ${N.relevo ? `if (perto > 0.0 && cVidro < .99) { vec3 gx = dFdx(vCi), gy = dFdy(vCi); float tm = camada < .5 ? 2.0 : camada < 1.5 ? 2.4 : 3.2; vec2 n = (relv(vec3(uvP, camada), vec2(dot(gx, tanF), -gx.y) / tm, vec2(dot(gy, tanF), -gy.y) / tm) * 2.0 - 1.0) * (camada < .5 ? 1.25 : 1.0); float pt = smoothstep(40.0, 10.0, cDist), e = 1.3 / 2048.0;
      if (pt > 0.0) { vec3 k = vec3(.3, .5, .2); float h = dot(texture2D(map, vMapUv).rgb, k), hx = dot(texture2D(map, vMapUv + vec2(e, 0.0)).rgb, k) - h, hy = dot(texture2D(map, vMapUv + vec2(0.0, e)).rgb, k) - h; n += clamp(vec2(-hx, hy) * 2.6, -.7, .7) * pt * (camada < .5 ? .25 : 1.0); } n *= (1.0 - cVidro) * perto; normal = normalize((viewMatrix * vec4(vCn + tanF * n.x + vec3(0.0, n.y, 0.0), 0.0)).xyz); }` : ''}`)
    .replace('#include <emissivemap_fragment>', `
    { float s0 = vCn.x + vCn.z * 2.0; vec3 id = vec3(floor(dot(vCi, tanF) / 3.2 - cel.x + 100.5), floor((vCi.y - .15) / 3.2), s0 * 7.0 + 40.0 + floor(dot(vCi, vCn) * .5)); float a = hF(id), b = hF(id + 17.0), g = hF(id + 41.0), terreo = 1.0 - step(3.35, vCi.y), loja = colF == 5.0 || colF == 6.0 ? 1.0 : 0.0;
      vec3 tom = mix(vec3(1.0, .70, .42), vec3(1.0, .86, .66), b); tom = mix(tom, vec3(.72, .88, 1.0), step(.90, b)); float liga = max(step(mix(.72, .44, uNoite), a) * (.55 + .75 * b), terreo), forca = mix(.42, 1.0, uNoite);
      ${N.salas ? `if (cVidro > .01 && cDist < 95.0) { vec3 V = normalize(vCi - cameraPosition), d = vec3(dot(V, tanF), V.y, max(.02, -dot(V, vCn))), p = vec3(cel.x, 1.0 - cel.y, 0.0) * 3.2, lm = vec3(d.x > 0.0 ? 3.2 - p.x : -p.x, d.y > 0.0 ? 3.2 - p.y : -p.y, 3.2) / (d + vec3(1e-4) * sign(d + 1e-6)); float salao = loja > .5 && (colF == 6.0 || estF != 2.0 && estF != 1.0 && estF != 7.0 && estF != 5.0) ? 1.0 : 0.0, t = salao > .5 ? min(lm.y, lm.z) : min(lm.x, min(lm.y, lm.z)); vec3 h = p + d * t; if (salao > .5) h.x = abs(mod(h.x + 3.2, 6.4) - 3.2); float k = 3.2 / (3.2 + h.z); vec2 q = .5 + (h.xy / 3.2 - .5) * k; if (loja < .5 && g > .5) q.x = 1.0 - q.x;
        float sala = colF == 6.0 ? 5.0 : colF == 5.0 ? (estF == 2.0 ? 0.0 : estF == 0.0 || estF == 3.0 ? 1.0 : estF == 1.0 || estF == 7.0 ? 2.0 : estF == 5.0 ? 4.0 : 3.0) : 6.0 + floor(fract(g * 7.0) * 5.99);
        vec3 c = pow(textureLod(mS, vec3(q.x, 1.0 - q.y, sala), log2(max(1.0, float(textureSize(mS, 0).x) * length(fwidth(vCi)) / 3.2 * k * .8))).rgb, vec3(2.2)); vec3 tn = loja > .5 ? vec3(1.0) : tom; c *= mix(1.0, .55, smoothstep(.45, .9, min(c.r, min(c.g, c.b)))); float per = loja < .5 && fract(g * 13.0) > .60 ? step(mix(.25, .62, fract(b * 5.0)), 1.0 - cel.y) : 0.0; c = mix(c * tn, tn * .15 * (.82 + .18 * sin(cel.y * 190.0) * smoothstep(30.0, 8.0, cDist)), per);
        totalEmissiveRadiance = (c * max(liga * mix(1.05, 1.15, loja) * forca, (1.0 - uNoite) * .16) + vec3(.008, .010, .016)) * cVidro; }
      else totalEmissiveRadiance = luzF * luzF * liga * forca * mix(tom, vec3(1.3, 1.15, .95), loja) * mix(.35, 1.2, max(uNoite, loja)) * cVidro;` : 'totalEmissiveRadiance = luzF * liga * forca * mix(tom, vec3(1.3, 1.1, .9), terreo) * mix(.25, 1.3, uNoite);'} }`)
    .replace('#include <opaque_fragment>', `
    if (cVidro > .01) { vec3 V = normalize(vCi - cameraPosition), Ng = normalize(vCn + (${N.rapido ? 'vec3(.5)' : 'texture2D(ru, vCi.xy * .05 + vCi.zz * .05).baa'} - .5) * .035), R = reflect(V, Ng); float cx = clamp(-dot(V, Ng), 0.0, 1.0), F = .05 + .95 * pow(1.0 - cx, 5.0); vec3 r = ceuR(R, 1.0) * mix(.16, 1.0, smoothstep(-.02, .38, R.y)); outgoingLight = mix(outgoingLight, r, clamp(F + mix(.34, .06, uNoite), 0.0, .92) * cVidro); }
    #include <opaque_fragment>`), N.rapido && N.T * N.T);
}

/** chão, calçada, muro, telhado, mobília e troncos; tipo 'asfalto' = pista; 'grama' = o gramado do fundo */
export function vestirSolido(mat, N, tipo = 'fosco') {
  const r = N.relevo, esp = N.espelho > 0;
  return base(mat, `solido${r ? 1 : 0}${esp ? 1 : 0}-${tipo}`, f => f
    .replace('float cDist', `uniform sampler2D tRe; uniform mat4 mRe; uniform float uRe; vec2 cRv = vec2(0.0); vec3 cT1, cT2; float perto;\n${FOTOS}\nfloat cDist`)
    .replace('#include <map_fragment>', tipo === 'fosco' || tipo === 'asfalto' ? 'vec3 mapV = texture2D(map, vMapUv).rgb;' : '')
    .replace('#include <color_fragment>', `
    #ifdef USE_COLOR
      diffuseColor.rgb *= vColor;
    #endif
    { cDist = distance(vCi, cameraPosition); perto = uEsp > .5 ? 0.0 : smoothstep(95.0, 70.0, cDist); vec3 an = abs(vCn), c0 = diffuseColor.rgb, gx = dFdx(vCi), gy = dFdy(vCi); float eixo = max(an.x, max(an.y, an.z)), g2 = .5, mA = .5, mB = .5; if (vCn.y > .85) { mA = texture2D(ru, vCi.xz * .031).g;
#ifdef RAPIDO
 mB = 1.0 - mA;
#else
 g2 = texture2D(ru, vCi.xz * .23).r; mB = texture2D(ru, vCi.xz * .011 + .4).g;
#endif
 } vec2 q, dx, dy; float l = -1.0, tm = 2.4, peso = .85;
      bool verde = c0.g > c0.r * 1.10 && c0.g > c0.b * 1.25, telha = c0.r > .36 && c0.r > c0.g * 1.9 && c0.r > c0.b * 2.2 && vCn.y > .3 && vCn.y < .985 && eixo < .985; cT1 = vec3(1.0, 0.0, 0.0); cT2 = vec3(0.0, 0.0, 1.0);
      if (vCn.y > .85 && ${tipo === 'grama' ? 'true' : 'vCi.y < .6'}) { cChao = 1.0; ${tipo === 'asfalto' ? 'l = 4.0; tm = 2.7;' : tipo === 'grama' ? 'l = 6.0; tm = 1.7;' : 'if (verde) { l = 6.0; tm = 1.7; } else if (vCi.y < .10) { l = 4.0; tm = 2.7; } else { l = 5.0; tm = 2.4; }'} q = vCi.xz / tm; dx = gx.xz / tm; dy = gy.xz / tm; }
      else if (telha) { l = 7.0; tm = 1.6; cT1 = normalize(cross(vec3(0.0, 1.0, 0.0), vCn)); cT2 = cross(cT1, vCn); }
      else if (eixo > .985 && !verde) { l = an.y > .9 ? 2.0 : 1.0; peso = .6; tm = 2.4; if (an.y < .9) { cT1 = normalize(cross(vec3(0.0, 1.0, 0.0), vCn)); cT2 = vec3(0.0, -1.0, 0.0); } }
      if (cChao < .5) { q = vec2(dot(vCi, cT1), dot(vCi, cT2)) / tm; dx = vec2(dot(gx, cT1), dot(gx, cT2)) / tm; dy = vec2(dot(gy, cT1), dot(gy, cT2)) / tm; }
      if (l >= 0.0 && perto > 0.0) { vec3 c; if (cChao > .5) { 
#ifdef RAPIDO
 float k = 0.0;
#else
 float k = texture2D(ru, vCi.xz * .043).g * 7.0;
#endif
 c = pow(semRep(mC, q, l, dx, dy, k), vec3(2.2)); ${r ? 'cRv = semRep(mR, q, l, dx, dy, k).rg * 2.0 - 1.0; cRv.y = -cRv.y;' : ''} } else { c = cor2(mC, vec3(q, l), dx, dy); ${r ? 'cRv = (relv(vec3(q, l), dx, dy) * 2.0 - 1.0) * peso;' : ''} }
        cFoto = mix(1.0, dot(c, vec3(.33)) / .30, perto); vec3 v = l == 7.0 ? c * vec3(1.35, .95, .80) * (.6 + 1.2 * dot(c0, vec3(.33))) : c0 * mix(vec3(1.0), c / .30, peso); if (l == 6.0) v = mix(vec3(dot(v, vec3(.3, .6, .1))), v, .72) * vec3(.98, .84, .70); diffuseColor.rgb = mix(c0, v, perto); cRv *= perto; }
      else if (l < 0.0) { float t = texture2D(ru, vec2(vCi.x + vCi.z, vCi.y) * .8).r; diffuseColor.rgb *= mix(.80, 1.14, t) * (verde ? .34 : 1.0); }
      if (cChao > .5) { float calc = step(.10, vCi.y), gasto = smoothstep(.20, .62, g2 * .6 + mA * .5); diffuseColor.rgb *= mix(.74, 1.16, mB * .6 + mA * .4);
        ${tipo === 'fosco' ? `if (l == 4.0) diffuseColor.rgb = mix(vec3(.055), c0 * .85, mix(.45, .95, gasto) * smoothstep(.2, .7, cFoto + gasto * .3));
        if (l == 5.0) { vec2 t = vCi.xz / .9, fw = max(abs(gx.xz), abs(gy.xz)) / .9; t.x += floor(t.y) * .5; vec2 fq = abs(fract(t) - .5); float w = max(fw.x, fw.y), ju = smoothstep(.485 - w, .497, max(fq.x, fq.y)) * smoothstep(.5, .12, w); diffuseColor.rgb *= (1.0 - .50 * ju) * mix(.82, 1.12, texture2D(ru, floor(t) * .173 + .07).r); }` : ''}
        float seco = l == 6.0 ? .25 : 1.0; cPoca = smoothstep(.50, .74, mA * .62 + mB * .45 + (g2 - .5) * .10 + (1.0 - calc) * .055 + (uMolha - 1.0) * .30) * step(.02, uMolha) * step(.5, seco); cRug = mix(mix(.42, .60, calc), .05, cPoca); diffuseColor.rgb *= mix(1.0, .62, uMolha * seco) * mix(1.0, .55, cPoca); cChao = seco;
        cOnd = uMolha < .02 ? cRv * .8 : ((texture2D(ru, vCi.xz * .35).ba - .5) * .45 + cRv * 1.15) * mix(1.0, .06, cPoca);
        if (uChuva > .01 && cDist < 22.0) { vec2 cg = vCi.xz * 1.6, id = floor(cg), d = fract(cg) - .5; float hh = fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453), fa = fract(uT * .9 + hh), dg = length(d); cOnd += normalize(d + 1e-4) * sin((dg - fa * .5) * 44.0) * exp(-abs(dg - fa * .5) * 26.0) * (1.0 - fa) * .34 * uChuva * (.35 + .65 * cPoca); } }
      else { ${MANCHAS} } }`)
    .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
    if (cChao > .0) normal = normalize(normal + (viewMatrix * vec4(cOnd.x, 0.0, cOnd.y, 0.0)).xyz * .5); ${r ? 'else if (perto > 0.0) normal = normalize(normal + (viewMatrix * vec4(cT1 * cRv.x - cT2 * cRv.y, 0.0)).xyz * .8);' : ''}`)
    .replace('#include <opaque_fragment>', `
    if (cChao > .5 && uMolha > .02) { vec3 V = normalize(vCi - cameraPosition), R = reflect(V, normalize(vec3(cOnd.x * .20, 1.0, cOnd.y * .20))); float cx = clamp(-V.y, 0.0, 1.0), F = .035 + .965 * pow(1.0 - cx, 5.0), calc = step(.10, vCi.y); vec3 rf;
      ${esp ? `if (uRe > .5) { vec4 pr = mRe * vec4(vCi, 1.0); vec2 uv = pr.xy / pr.w + cOnd * vec2(.050, .110) / (1.0 + cDist * .05); float sg = smoothstep(.04, .55, cRug), ab = mix(.004, .066, sg), lo = mix(.4, 3.0, sg), pt = 0.0, jt = texture2D(ru, gl_FragCoord.xy / 64.0).r - .5; rf = vec3(0.0); for (int i = -${N.rapido ? 1 : 2}; i <= ${N.rapido ? 1 : 2}; i++) { float k = (float(i) + jt) / float(${N.rapido ? 1 : 2}), w = 1.0 - .5 * abs(k); rf += textureLod(tRe, uv + vec2(0.0, k * ab), lo).rgb * w; pt += w; } rf = min(rf / pt, vec3(9.0)); } else ` : ''}rf = ceuR(vec3(R.x, max(R.y, .02), R.z), 3.0) * .7;
      float k = clamp(F * mix(.62, 1.0, cPoca) + mix(.07, .28, cPoca), 0.0, 1.0) * mix(1.0, .55, calc) * uMolha; outgoingLight = outgoingLight * (1.0 - k * .7) + rf * k; }
    #include <opaque_fragment>`), N.rapido && N.T * N.T);
}

const SOME = `{ float df = distance(vCi, cameraPosition), rf = length((gl_FragCoord.xy / uTela - .5) * vec2(uTela.x / uTela.y, 1.0)), lf = mix(3.0, max(3.0, uFoco), smoothstep(.50, .22, rf)); if (uEsp < .5 && df < lf * (.86 + .28 * fract(52.9829 * fract(dot(gl_FragCoord.xy, vec2(.06711, .00584)))))) discard; }`;
/** miolo da copa: encolhe para dentro das folhas e fica escuro, como a sombra lá dentro */
export function vestirCopa(mat) {
  base(mat, 'copa', f => f.replace('float cDist', 'uniform vec2 uTela; uniform float uFoco; float cDist').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= .30;' + SOME)); const a = mat.onBeforeCompile; mat.onBeforeCompile = (s, r) => { a(s, r); s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed -= normal * uv.x;'); }; return mat;
}
/** copas: cartões com tufos de folha; a luz atravessa a folha quando o sol está atrás dela */
export function materialFolhas(N) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, alphaTest: .42 }); m.name = 'folhas';
  return base(m, 'folhas', f => f
    .replace('float cDist', 'uniform sampler2D tFolha; varying vec2 vFu; uniform vec2 uTela; uniform float uFoco; float cDist')
    .replace('#include <color_fragment>', `
    ${SOME}
    { cDist = distance(vCi, cameraPosition); vec4 t = texture2D(tFolha, vFu); vec2 z = fwidth(vFu) * 1024.0; float mip = max(0.0, .5 * log2(max(dot(z, z) * .5, 1.0))); diffuseColor.a = t.a * (1.0 + mip * .22); vec3 cf = vColor; float lf = dot(cf, vec3(.3, .6, .1)); cf = mix(vec3(lf), cf, .80); if (vColor.g > vColor.r * 1.1 && vColor.g > vColor.b * 1.1) cf = cf * vec3(1.12, .82, .62); diffuseColor.rgb = cf * pow(t.rgb, vec3(2.2)) / .42 * mix(.80, 1.14, texture2D(ru, vCi.xz * .21).g); }`)
    .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize((viewMatrix * vec4(vCn, 0.0)).xyz); vec3 nonPerturbedNormal = normal;'));
}
const comUvFolha = m => { const a = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { a(s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vFu;').replace('#include <project_vertex>', '#include <project_vertex>\nvFu = uv;'); }; return m; };
export const criarFolhas = N => comUvFolha(materialFolhas(N));

const VQ = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const CEU_GLSL = `uniform sampler2D tA, tB; uniform float oA, oB, uMix, kA, kB; uniform vec3 tinA, tinB;
vec3 abre(vec3 c, float lim){ c *= c; c = min(c / (1.004 - c), vec3(22.0)); float m = max(c.r, max(c.g, c.b)), lm = m < lim ? m : lim + (1.0 - exp(-(m - lim) * .55)) * 1.5; return c * lm / max(m, 1e-4); }
vec3 ceuUV(float u, float w){ vec3 a = abre(texture2D(tA, vec2(u + oA, w)).rgb, 1.2) * kA * tinA; if (uMix > .001) a = mix(a, abre(texture2D(tB, vec2(u + oB, w)).rgb, .8) * kB * tinB, uMix); return a; }`;

/** dono do visual: carrega as fotos do nível, mistura os céus conforme a hora e desenha o quadro (espelho do chão, cena e acabamento) */
export class Cinema {
  constructor(renderer) {
    this.r = renderer; this.ceus = {}; this.nivel = null; this.pronto = false; this.k = {}; this.tipo = renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float') ? THREE.HalfFloatType : THREE.UnsignedByteType;
    C.ru.value = texRuido(); const u = this.uCeu = { tA: { value: preto }, tB: { value: preto }, oA: { value: 0 }, oB: { value: 0 }, uMix: { value: 0 }, kA: { value: 1 }, kB: { value: 1 }, tinA: { value: new THREE.Color(1, 1, 1) }, tinB: { value: new THREE.Color(1, 1, 1) } };
    this.rtCeu = new THREE.WebGLRenderTarget(1024, 256, { type: this.tipo, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping }); this.pinta = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: u, vertexShader: VQ, fragmentShader: `varying vec2 v; ${CEU_GLSL} void main(){ gl_FragColor = vec4(ceuUV(v.x, v.y), 1.0); }`, depthTest: false, depthWrite: false })); C.tCeuR.value = this.rtCeu.texture;
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { ...u, uEst: this.uEst = { value: 0 }, uNoite: C.uNoite }, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `varying vec3 d; uniform float uNoite, uEst; ${CEU_GLSL}
float estrelas(vec3 q){ vec3 a = abs(q); vec2 p = a.y > max(a.x, a.z) ? q.xz / a.y + 9.0 : a.x > a.z ? q.zy / a.x + 21.0 * sign(q.x) : q.xy / a.z + 47.0 * sign(q.z); p *= 46.0; vec2 i = floor(p), f = fract(p) - .5; float h = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453), k = fract(h * 91.7); vec2 o = (vec2(fract(h * 17.3), fract(h * 53.9)) - .5) * .7; float w = max(fwidth(p.x), fwidth(p.y)); w = min(w, .2); return step(.80, h) * (.15 + 1.9 * k * k * k * k) * smoothstep(w * 1.15, w * .2, length(f - o)); }
void main(){ vec3 q = normalize(d); float e = asin(clamp(q.y, -1.0, 1.0)) * 57.29578, w = clamp((.5 - e / 180.0) / ${VMAX}, .002, .955); vec2 dv = vec2(atan(q.z, q.x) / 6.2831853, w); gl_FragColor = vec4(ceuUV(dv.x, dv.y) * mix(.6, 1.0, smoothstep(-6.0, 1.0, e)) + (uEst > .5 ? vec3(.80, .90, 1.0) * estrelas(q) * smoothstep(4.0, 24.0, e) : vec3(0.0)), 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = -10; this.mesh.layers.enable(1); this.mesh.name = 'CeuCinema'; this.envs = new Map();
  }
  /** carrega as fotos do nível de gráfico (só troca o que mudou) */
  async preparar(id) {
    const N = NIVEIS[id] || NIVEIS.medio, P = './jogo/cidade_nova/'; if (this.nivel === N) return; const q = N.T > 512 ? '' : '_512', troca = (u, t) => { const v = u.value; u.value = t; if (v && v !== preto) v.dispose(); };
    if (this.lado !== N.T || this.comRelevo !== N.relevo) { const [c, r] = await Promise.all([imagem(`${P}mat_cor${q}.webp`), N.relevo ? imagem(`${P}mat_relevo${q}.webp`) : null]); troca(C.mC, camadas(c, 1, 8, N.T, true)); if (r) troca(C.mR, camadas(r, 1, 8, N.T, true)); this.lado = N.T; this.comRelevo = N.relevo; }
    if (N.salas && this.sala !== N.salas) { troca(C.mS, camadas(await imagem('./jogo/esquina/salas.webp'), 4, 3, N.salas, false)); this.sala = N.salas; }
    if (C.tFolha.value === preto) { const t = new THREE.Texture(await imagem(P + 'ramos.webp')); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 2; t.needsUpdate = true; C.tFolha.value = t; }
    this.nivel = N; this.acab?.dispose(); this.acab = N.acab ? new Acabamento(this.r, this.tipo, N.amostras, !!N.ao) : null; this.refl?.dispose(); this.refl = N.espelho ? new Reflexo([4, 4], this.tipo) : null; if (this.refl) { C.tRe.value = this.refl.rt.texture; C.mRe.value = this.refl.m; } C.uRe.value = 0; this.pronto = true;
  }
  async _ceu(n) {
    return this.ceus[n] ??= (async () => { const i = await imagem(CEUS[n].url), t = new THREE.Texture(i); t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.flipY = false; t.needsUpdate = true;
      // luz que esse céu joga em cima, dos lados e embaixo, e a cor do horizonte (para a névoa)
      const W = 96, H = 50, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0, W, H); const d = g.getImageData(0, 0, W, H).data, cima = [0, 0, 0], lado = [0, 0, 0], hz = [0, 0, 0]; let wc = 0, wl = 0, wh = 0;
      for (let y = 0; y < H; y++) { const e = (.5 - (y + .5) / H * VMAX) * Math.PI, ce = Math.cos(e), se = Math.sin(e); for (let x = 0; x < W; x++) for (let k = 0; k < 3; k++) { let v = d[(y * W + x) * 4 + k] / 255; v *= v; v = Math.min(v / (1.004 - v), 6); if (se > 0) { cima[k] += v * ce * se; lado[k] += v * ce * ce; if (!k) { wc += ce * se; wl += ce * ce; } } if (se > .01 && se < .10) { hz[k] += v; if (!k) wh++; } } }
      return { t, cima: cima.map(v => v / wc), lado: lado.map(v => v / wl), hz: hz.map(v => v / wh) }; })();
  }
  /** modo: 'dia' | 'chuva' | 'noite'; ouro 0..1 = fim de tarde por cima do dia. Devolve a cor da névoa e o ambiente dos materiais que brilham */
  async clima(modo, ouro = 0) {
    const pedido = this.pedido = `${modo}|${ouro.toFixed(2)}`, A = await this._ceu(modo), B = modo === 'dia' && ouro > .001 ? await this._ceu('tarde') : null; if (pedido !== this.pedido) return null;
    const u = this.uCeu, k = B ? THREE.MathUtils.smoothstep(ouro, .10, .62) : 0; u.tA.value = A.t; u.oA.value = CEUS[modo].sol - CEUS[modo].az; if (B) { u.tB.value = B.t; u.oB.value = CEUS.tarde.sol - CEUS.tarde.az; } u.uMix.value = k; u.kB.value = 1.25; u.kA.value = modo === 'noite' ? .42 : 1; u.tinA.value.setRGB(...(modo === 'noite' ? [.72, .90, 1.30] : [1, 1, 1])); u.tinB.value.setRGB(1.12, .93, .74); this.uEst.value = modo === 'noite' ? 1 : 0;
    const kA = u.kA.value, tA = u.tinA.value.toArray(), m = n => A[n].map((v, i) => v * kA * tA[i] * (1 - k) + (B ? B[n][i] * u.tinB.value.toArray()[i] : 0) * k * 1.25), cima = m('cima'), lado = m('lado'), hz = m('hz'); const f = modo === 'noite' ? 1.9 : 1; definirCeuCores(cima.map(v => v * f), lado.map(v => v * .80 * f), lado.map((v, i) => v * f * [.34, .31, .28][i]));
    C.uNoite.value = modo === 'noite' ? 1 : modo === 'chuva' ? .45 : k * .75; C.uMolha.value = modo === 'chuva' ? 1 : modo === 'noite' ? .72 : k * .80; C.uChuva.value = modo === 'chuva' ? 1 : 0;
    const r = this.r, alvo = r.getRenderTarget(); r.setRenderTarget(this.rtCeu); this.pinta.render(r); r.setRenderTarget(alvo); this.hz = hz; return { hz, env: this._ambiente(modo === 'dia' ? (k > .5 ? 'tarde' : 'dia') : modo) };
  }
  _ambiente(n) {
    if (this.envs.has(n)) return this.envs.get(n); const s = new THREE.Scene(), c = this.mesh.clone(); c.scale.setScalar(50); c.material = new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { t: { value: this.rtCeu.texture } }, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: `varying vec3 d; uniform sampler2D t; void main(){ vec3 q = normalize(d); float e = asin(clamp(q.y, -1.0, 1.0)) * 57.29578; vec3 c = textureLod(t, vec2(atan(q.z, q.x) / 6.2831853, clamp((.5 - e / 180.0) / ${VMAX}, .01, .95)), 1.0).rgb; gl_FragColor = vec4(mix(c, c * vec3(.20, .19, .18), smoothstep(0.0, -5.0, e)), 1.0); }` }); c.layers.set(0); s.add(c);
    const pm = new THREE.PMREMGenerator(this.r), rt = pm.fromScene(s, 0, .1, 200); pm.dispose(); c.material.dispose(); this.envs.set(n, rt.texture); return rt.texture;
  }
  /** um quadro da cidade */
  desenhar(cena, cam, dt, expo, foco = 0) {
    const r = this.r, N = this.nivel, v = this._v ??= new THREE.Vector2(); C.uT.value += dt; r.getDrawingBufferSize(v); const w = v.x, h = v.y; C.uTela.value.set(w, h); C.uFoco.value = foco < 14 ? foco : 0;
    if (this.refl && C.uMolha.value > .05) { const e = N.espelho, W = Math.max(64, Math.round(w * e)), H = Math.max(64, Math.round(h * e)), rt = this.refl.rt; if (rt.width !== W || rt.height !== H) rt.setSize(W, H); const sm = r.shadowMap, nu = sm.needsUpdate, au = sm.autoUpdate; sm.needsUpdate = false; sm.autoUpdate = false; C.uRe.value = 0; C.tRe.value = preto; this.luzes(cena); this.refl.render(r, cena, cam, C.uEsp, 1); C.tRe.value = rt.texture; sm.needsUpdate = nu; sm.autoUpdate = au; C.uRe.value = 1; } else C.uRe.value = 0;
    if (!this.acab) return r.render(cena, cam);
    const A = this.acab, F = A.fim.material.uniforms; A.tamanho(w, h); r.setRenderTarget(A.cena); r.clear(); r.render(cena, cam); F.tempo.value = C.uT.value % 10; F.luzG.value = expo; A.render(null, N.ao ? cam : null);
  }
  /** as luzes também precisam existir no espelho, senão o Three recompila tudo a cada quadro */
  luzes(cena) { const L = cena.children; if (this._nl === L.length) return; this._nl = L.length; this._vi ??= new WeakSet(); for (const f of L) if (!this._vi.has(f)) { this._vi.add(f); f.traverse(o => { if (o.isLight) o.layers.enable(1); }); } }
  /** cor da névoa para os materiais comuns: na tela direta ela já tem de vir com a curva de filme; no acabamento, crua */
  nevoa(alvo, expo) { const h = this.hz; if (this.acab) return alvo.setRGB(...h); return alvo.setRGB(...aces(h.map(v => v * expo / .6))); }
}
const mul = (m, v) => m.map(l => l[0] * v[0] + l[1] * v[1] + l[2] * v[2]);
/** a mesma curva ACES do Three, para uma cor só */
const aces = v => mul([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]], mul([[.59719, .35458, .04823], [.076, .90834, .01566], [.0284, .13383, .83777]], v).map(x => (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .432951) + .238081))).map(x => Math.min(1, Math.max(0, x)));
/** aparece no espelho do chão */
export const refletir = o => { o?.traverse?.(m => m.layers.enable(1)); return o; };
