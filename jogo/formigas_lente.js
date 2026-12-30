// VIDA DE FORMIGA, lente macro: o que está na distância da formiga fica nítido e o resto desfoca, como em foto de bicho pequeno.
// Aproveita o acabamento da Esquina (brilho, sombra de contato, cor de cinema) e põe o desfoque antes dele.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { Acabamento } from './esquina_vista.js';
const VQ = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }', passe = (f, u) => new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: VQ, fragmentShader: 'varying vec2 v;\n' + f, uniforms: u, depthTest: false, depthWrite: false }));
const COC = `uniform highp sampler2D z; uniform vec2 pz; uniform vec3 foco; float dist(vec2 u) { float d = texture2D(z, u).r * 2.0 - 1.0; return pz.y / (d + pz.x); }
float coc(float d) { float c = (d - foco.x) / d; c = sign(c) * max(0.0, abs(c) - foco.z); return clamp(c * foco.y, -1.0, .62); }`;
export class Lente extends Acabamento {
  constructor(r, tipo, amostras, ao, amostrasFoco = 18) {
    super(r, tipo, amostras, ao); if (!this.cena.depthTexture) this.cena.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); const rt = () => new THREE.WebGLRenderTarget(4, 4, { type: tipo, depthBuffer: false }); this.meio = rt(); this.borrado = rt(); this.pronto = rt();
    const u = () => ({ t: { value: null }, z: { value: null }, pz: { value: new THREE.Vector2() }, foco: { value: new THREE.Vector3(10, 1.4, .1) }, px: { value: new THREE.Vector2() } });
    this.pMeio = passe(`uniform sampler2D t; uniform vec2 px; ${COC} void main(){ vec3 c = vec3(0.0); for (int i = 0; i < 4; i++) { vec2 o = vec2(i < 2 ? -.5 : .5, i == 0 || i == 2 ? -.5 : .5) * px; c += min(texture2D(t, v + o).rgb, vec3(9.0)); } gl_FragColor = vec4(c * .25, coc(dist(v)) * .5 + .5); }`, u());
    this.pBorra = passe(`uniform sampler2D t; uniform vec2 px; uniform float raio; void main(){ vec4 c0 = texture2D(t, v); float k0 = c0.a * 2.0 - 1.0; vec3 s = c0.rgb; float w = 1.0, perto = max(0.0, -k0), g0 = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) * 6.2832;
      for (int i = 0; i < ${amostrasFoco}; i++) { float r = sqrt((float(i) + .5) / ${amostrasFoco}.0), a = float(i) * 2.39996 + g0 * .12; vec4 c = texture2D(t, v + vec2(cos(a), sin(a)) * r * raio * px); float k = c.a * 2.0 - 1.0, al = k > k0 ? min(abs(k), max(abs(k0) * 1.6, max(0.0, -k))) : abs(k), q = smoothstep(r - .12, r + .12, al); s += c.rgb * q + s / w * (1.0 - q); w += 1.0; perto += k < 0.0 ? q * abs(k) * 1.4 : 0.0; }
      gl_FragColor = vec4(s / w, clamp(max(perto / ${amostrasFoco}.0 * 1.8, abs(k0)), 0.0, 1.0)); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, raio: { value: 10 } });
    this.pJunta = passe(`uniform sampler2D t, b; void main(){ vec4 n = texture2D(t, v), d = texture2D(b, v); gl_FragColor = vec4(mix(n.rgb, d.rgb, smoothstep(.05, .22, d.a)), 1.0); }`, { t: { value: null }, b: { value: null } });
  }
  tamanho(w, h) { if (this.w === w && this.h === h) return; super.tamanho(w, h); const a = Math.max(2, w >> 1), b = Math.max(2, h >> 1); this.meio.setSize(a, b); this.borrado.setSize(a, b); this.pronto.setSize(w, h); }
  /** foco = distância em cm; abertura = força do desfoque */
  render(tela, cam, foco = 10, abertura = 1.5) {
    const r = this.r, c = this.cena, U = this.pMeio.material.uniforms, B = this.pBorra.material.uniforms, J = this.pJunta.material.uniforms, m = cam.projectionMatrix.elements, ac = r.autoClear; r.autoClear = false;
    U.t.value = c.texture; U.z.value = c.depthTexture; U.pz.value.set(m[10], m[14]); U.foco.value.set(foco, abertura, .16); U.px.value.set(1 / c.width, 1 / c.height); r.setRenderTarget(this.meio); this.pMeio.render(r);
    B.t.value = this.meio.texture; B.px.value.set(1 / this.meio.width, 1 / this.meio.height); B.raio.value = this.meio.height * .021; r.setRenderTarget(this.borrado); this.pBorra.render(r);
    J.t.value = c.texture; J.b.value = this.borrado.texture; r.setRenderTarget(this.pronto); this.pJunta.render(r); r.autoClear = ac;
    this.cena = { texture: this.pronto.texture, width: c.width, height: c.height, depthTexture: c.depthTexture }; try { super.render(tela, cam); } finally { this.cena = c; }
  }
  dispose() { super.dispose(); for (const t of [this.meio, this.borrado, this.pronto]) t.dispose(); for (const q of [this.pMeio, this.pBorra, this.pJunta]) { q.material.dispose(); q.dispose(); } }
}
