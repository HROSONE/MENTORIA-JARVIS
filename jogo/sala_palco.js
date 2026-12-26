// PALCO DA SALA: o personagem ou o veículo escolhido, em 3D de verdade, rodando num pedestal com a marca (arraste para girar).
// O fundo é a arte do lugar escolhido, desfocada. A cidade não é desenhada: só o modelo e o pedestal, então é leve no celular.
import * as THREE from 'three';
import { Giro } from './giro.js';

const LUGAR = 3000;                                                                 // longe da cidade: a luz pintada das ruas não alcança o palco
const tampo = cor => {                                                              // tampo do pedestal: metal escuro, marca em volta, aro de luz e a sombra do modelo no meio
  const T = 1024, c = document.createElement('canvas'); c.width = c.height = T; const g = c.getContext('2d'), m = T / 2; g.translate(m, m);
  let q = g.createRadialGradient(0, 0, 0, 0, 0, m); q.addColorStop(0, '#0b1119'); q.addColorStop(.55, '#1d2836'); q.addColorStop(1, '#2b3a4c'); g.fillStyle = q; g.beginPath(); g.arc(0, 0, m, 0, 7); g.fill();
  g.strokeStyle = 'rgba(160,200,235,.13)'; g.lineWidth = 2; for (let k = 0; k < 24; k++) { const a = k * Math.PI / 12; g.beginPath(); g.moveTo(Math.cos(a) * m * .46, Math.sin(a) * m * .46); g.lineTo(Math.cos(a) * m * .70, Math.sin(a) * m * .70); g.stroke(); }
  for (const [r, w, a] of [[.72, 3, .5], [.92, 3, .5], [.46, 2, .35]]) { g.globalAlpha = a; g.strokeStyle = cor; g.lineWidth = w; g.beginPath(); g.arc(0, 0, m * r, 0, 7); g.stroke(); } g.globalAlpha = 1;
  g.fillStyle = '#e8f3ff'; g.font = `900 ${T * .062}px system-ui, Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; const L = [...'HRYZ ANIMATION  •  '.repeat(3)];
  L.forEach((l, k) => { g.save(); g.rotate(-k / L.length * 2 * Math.PI); g.translate(0, m * .82); g.fillText(l, 0, 0); g.restore(); });
  q = g.createRadialGradient(0, 0, 0, 0, 0, m * .5); q.addColorStop(0, 'rgba(0,0,0,.75)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.beginPath(); g.arc(0, 0, m * .5, 0, 7); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};

export class SalaPalco {
  constructor(tela) {
    this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(30, 1, .1, 200); this.giro = new Giro(0).ligar(tela, () => this.ativo); this.ativo = false; this.modelo = null; this.cor = '';
    const raiz = this.raiz = new THREE.Group(); raiz.position.set(LUGAR, 0, LUGAR); this.scene.add(raiz); this.vaga = new THREE.Group(); raiz.add(this.vaga);
    this.ceu = new THREE.HemisphereLight(0xdcebff, 0x39424f, 1.5); const luz = (cor, f, x, y, z) => { const l = new THREE.DirectionalLight(cor, f); l.position.set(x, y, z); l.target = raiz; raiz.add(l); return l; };
    raiz.add(this.ceu); luz(0xfff1dc, 2.5, 3.2, 4.6, 5); luz(0x9fc8ff, .9, -5, 2.5, 3); this.contra = luz(0xffffff, 2.6, -2.5, 4, -5);
    this.disco = new THREE.Group(); raiz.add(this.disco); this.matTampo = new THREE.MeshBasicMaterial({ toneMapped: false }); this.matAro = new THREE.MeshBasicMaterial({ toneMapped: false });
    const topo = new THREE.Mesh(new THREE.CircleGeometry(1, 72), this.matTampo); topo.rotation.x = -Math.PI / 2; const corpo = new THREE.Mesh(new THREE.CylinderGeometry(1, 1.07, .09, 72, 1, true), new THREE.MeshStandardMaterial({ color: 0x18222e, roughness: .45, metalness: .5 })); corpo.position.y = -.046;
    const aro = new THREE.Mesh(new THREE.TorusGeometry(1.03, .008, 8, 96), this.matAro); aro.rotation.x = Math.PI / 2; aro.position.y = -.035; this.disco.add(topo, corpo, aro);
  }

  /** alvo: { obj, id, larg (raio no chão), alt (altura), meio [x, z] do modelo, frente } */
  mostrar(alvo, cor = '#38bdf8') {
    if (!alvo?.obj) { this.ativo = false; this.modelo = null; return; } const novo = this.modelo?.obj !== alvo.obj || this.modelo.id !== alvo.id; this.modelo = alvo; this.ativo = true; if (novo) this.giro.zera(alvo.frente ?? -.35);
    if (novo) { this.chapas = []; alvo.obj.traverse(m => { if (m.isMesh && (m.name === 'sombraChao' || m.parent?.name === 'sombraChao' || (m.geometry?.type === 'PlaneGeometry' && m.material?.transparent && Math.abs(m.rotation.x + Math.PI / 2) < .01 && m.position.y < .1))) this.chapas.push(m); }); }      // sombra falsa do chão: o pedestal já tem a dele (só ela: os vidros também são chapas transparentes)
    this.r = Math.max(.62, alvo.larg * (alvo.meio ? 1.03 : 1.12)); this.disco.scale.set(this.r, Math.max(1, this.r * .55), this.r);
    if (this.cor !== cor) { this.cor = cor; this.matTampo.map?.dispose(); this.matTampo.map = tampo(cor); this.matTampo.needsUpdate = true; this.matAro.color.set(cor); this.contra.color.set(cor).lerp(new THREE.Color('#fff'), .45); }
  }
  esconder() { this.ativo = false; }

  /** arte do lugar, bem desfocada (reduzida a 20 pontos) e escurecida nas beiras */
  fundo(url) {
    if (this.url === url) return; this.url = url; const i = new Image(); i.src = url;
    i.decode().then(() => { if (this.url !== url) return; const a = document.createElement('canvas'); a.width = 20; a.height = 11; const ga = a.getContext('2d'); ga.imageSmoothingQuality = 'high'; ga.drawImage(i, 0, 0, 20, 11); const c = document.createElement('canvas'); c.width = 640; c.height = 360; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(a, 0, 0, 640, 360); g.fillStyle = 'rgba(8,18,34,.12)'; g.fillRect(0, 0, 640, 360);
      const q = g.createRadialGradient(400, 170, 60, 360, 180, 400); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(2,8,18,.55)'); g.fillStyle = q; g.fillRect(0, 0, 640, 360); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; this.scene.background?.dispose?.(); this.scene.background = t; }).catch(() => {});
  }

  /** espaço livre da tela (0 a 1) entre o topo e a fila de cartões, medido de tempos em tempos: muda com a aba, o aparelho e a rotação */
  _vao(deitado) {
    if (this.nVao-- > 0 && this.vao) return this.vao; this.nVao = 20; const c = id => { const r = document.getElementById(id)?.getBoundingClientRect(); return r?.height ? r : null; }, f = c(deitado ? 'sala-grade' : 'sala-resumo'), a = c('sala-abas');      // em pé, o nome e o texto ficam embaixo: o modelo cabe entre as abas e eles
    const y0 = deitado ? .10 : (a ? a.bottom / innerHeight : .13) + .05, y1 = Math.max(y0 + .22, Math.min(.97, (f ? f.top / innerHeight : .7) - .015)); return this.vao = { y0, y1 };
  }

  /** desenha o modelo emprestado do mundo: entra no pedestal só durante este quadro e volta para onde estava */
  desenhar(renderer, ambiente) {
    const m = this.modelo; if (!m) return; const o = m.obj, a = this.giro.ang, pai = o.parent, p = o.position.clone(), q = o.quaternion.clone(), v = o.visible, L = innerWidth / innerHeight, deitado = L > 1;
    // o meio do modelo fica no meio do pedestal
    this.disco.rotation.y = a; const [mx, mz] = m.meio || [0, 0], sa = Math.sin(a), ca = Math.cos(a); o.position.set(-(mx * ca + mz * sa), 0, -(mz * ca - mx * sa)); o.rotation.set(0, a, 0); o.visible = true; o.parent = this.vaga; this.vaga.children[0] = o; o.matrixWorldNeedsUpdate = true;
    const c = this.camera, H = m.alt, R = this.r, fv = deitado ? 27 : 32, tg = Math.tan(fv * Math.PI / 360), vao = this._vao(deitado), cheio = (vao.y1 - vao.y0) * .92, D = Math.max((H + R * .55) / 2 / tg / cheio, R * 1.08 / (tg * L) / (deitado ? .58 : .94)) + R * .45;
    c.fov = fv; c.aspect = L; c.near = Math.max(.05, D - R * 4); c.far = D + R * 8 + 20; const y = H * .5; c.position.set(LUGAR, y + D * .17, LUGAR + D); c.lookAt(LUGAR, y - R * .10, LUGAR); c.setViewOffset(innerWidth, innerHeight, deitado ? -innerWidth * .17 : 0, innerHeight * (.5 - (vao.y0 + vao.y1) / 2), innerWidth, innerHeight);      // tamanho real da tela: com outro, a câmera perde a proporção e o modelo estica c.updateMatrixWorld();
    const fu = this.scene.background; if (fu) { const k = L / (16 / 9); fu.repeat.set(Math.min(1, k), Math.min(1, 1 / k)); fu.offset.set((1 - fu.repeat.x) * .6, (1 - fu.repeat.y) / 2); }      // cobre a tela sem esticar
    this.scene.environment = ambiente || null; this.ceu.intensity = ambiente ? .7 : 1.9; const e = renderer.toneMappingExposure, s = renderer.shadowMap.autoUpdate; renderer.toneMappingExposure = 1.12; renderer.shadowMap.autoUpdate = false;
    const ch = this.chapas.filter(x => x.visible); ch.forEach(x => x.visible = false);
    try { renderer.render(this.scene, c); } finally { ch.forEach(x => x.visible = true); this.vaga.children.length = 0; o.parent = pai; o.position.copy(p); o.quaternion.copy(q); o.visible = v; o.matrixWorldNeedsUpdate = true; renderer.toneMappingExposure = e; renderer.shadowMap.autoUpdate = s; }
  }
}
