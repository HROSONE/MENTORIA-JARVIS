// Objetos do Short dos ácaros (metros): termo-higrômetro digital HRYZ, balança de precisão, colchão em corte, travesseiro velho em corte,
// máquina de lavar de abertura frontal com visor "60 °C", capa antiácaro com zíper, varal ao sol.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex, normalDeAltura } from './motor.js';
import { mulberry32, clamp, lerp } from './util.js';

const mat = (cor, r = 0.5, m = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: r, metalness: m, ...extra });
const FONTE = '"DejaVu Sans", Arial, sans-serif';

/** escreve a marca HRYZ ANIMATION num contexto 2D */
function marca(g, x, y, tam = 40, cor = '#1f3c66') {
  g.save(); g.textAlign = 'center'; g.fillStyle = cor; g.font = `900 ${tam}px ${FONTE}`; g.fillText('HRYZ', x, y);
  g.font = `700 ${tam * 0.34}px ${FONTE}`; g.globalAlpha = 0.8; g.fillText('ANIMATION', x, y + tam * 0.45); g.restore();
}
/** visor de LCD (fundo cinza-esverdeado, dígitos escuros, fantasmas dos segmentos apagados) */
function lcd(g, x, y, w, h, linhas) {
  const gr = g.createLinearGradient(x, y, x, y + h); gr.addColorStop(0, '#c9d3c3'); gr.addColorStop(1, '#b4c0ae');
  g.fillStyle = gr; g.fillRect(x, y, w, h);
  g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 3; g.strokeRect(x + 1.5, y + 1.5, w - 3, h - 3);
  for (const l of linhas) {
    g.textAlign = l.al || 'right'; g.font = `${l.peso || 700} ${l.tam}px ${l.fonte || '"DejaVu Sans Mono", monospace'}`;
    if (l.fantasma) { g.fillStyle = 'rgba(40,50,40,0.08)'; g.fillText(l.fantasma, l.x, l.y); }
    g.fillStyle = l.cor || '#1c241c'; g.fillText(l.txt, l.x, l.y);
  }
}

// ------------------------------------------------------------------------------------------------ termo-higrômetro de mesa
export function criarHigrometro() {
  const G = new THREE.Group(); G.name = 'higrometro';
  const W = 0.11, H = 0.092, D = 0.026;
  const corpo = new THREE.Mesh(new RoundedBoxGeometry(W, H, D, 4, 0.008), mat(0xf2f2ee, 0.35)); corpo.position.y = H / 2 + 0.004; corpo.rotation.x = -0.12; corpo.castShadow = corpo.receiveShadow = true; G.add(corpo);
  const pe = new THREE.Mesh(new THREE.BoxGeometry(W * 0.8, 0.006, 0.05), mat(0xe6e6e0, 0.4)); pe.position.set(0, 0.003, -0.01); G.add(pe);
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 430; const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(W * 0.92, H * 0.92), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.25, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.0 }));
  tela.position.set(0, 0, D / 2 + 0.0005); corpo.add(tela);
  let ult = '';
  const H_ = {
    grupo: G, tela,
    /** temp (°C) e umid (%), luz = brilho de fundo do visor (0 apagado) */
    setar(temp, umid, luz = 0) {
      const k = temp.toFixed(1) + '|' + Math.round(umid);
      tela.material.emissiveIntensity = luz;
      if (k === ult) return; ult = k;
      g.fillStyle = '#f2f2ee'; g.fillRect(0, 0, 512, 430);
      marca(g, 256, 62, 50);
      lcd(g, 30, 92, 452, 318, [
        { txt: temp.toFixed(1).replace('.', ','), fantasma: '88,8', x: 380, y: 222, tam: 132 },
        { txt: '°C', x: 470, y: 160, tam: 44, al: 'right', fonte: FONTE },
        { txt: String(Math.round(umid)), fantasma: '88', x: 330, y: 382, tam: 132 },
        { txt: '%', x: 420, y: 382, tam: 70, al: 'left', fonte: FONTE },
        { txt: 'TEMP', x: 50, y: 136, tam: 24, al: 'left', fonte: FONTE, peso: 700, cor: '#3a463a' },
        { txt: 'UMIDADE', x: 50, y: 290, tam: 24, al: 'left', fonte: FONTE, peso: 700, cor: '#3a463a' },
      ]);
      g.fillStyle = '#1c241c'; g.fillRect(30, 246, 452, 3);
      tex.needsUpdate = true;
    },
  };
  H_.setar(24.0, 78);
  return H_;
}

// ------------------------------------------------------------------------------------------------ balança de precisão (de joalheiro), prato de inox, visor com gramas
export function criarBalanca() {
  const G = new THREE.Group(); G.name = 'balanca';
  const base = new THREE.Mesh(new RoundedBoxGeometry(0.15, 0.03, 0.2, 4, 0.01), mat(0x2a2d31, 0.35, 0.1)); base.position.y = 0.015; base.castShadow = base.receiveShadow = true; G.add(base);
  const prato = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.058, 0.004, 64), mat(0xd8dadc, 0.18, 1.0)); prato.position.set(0, 0.033, 0.03); prato.castShadow = prato.receiveShadow = true; G.add(prato);
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 192; const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const visor = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.045), new THREE.MeshStandardMaterial({ map: tex, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.6, roughness: 0.3 }));
  visor.rotation.x = -Math.PI / 2 + 0.0; visor.position.set(0, 0.0305, -0.062); G.add(visor);
  let ult = '';
  return {
    grupo: G, prato,
    setar(gramas) {
      const txt = gramas.toFixed(2).replace('.', ','); if (txt === ult) return; ult = txt;
      g.fillStyle = '#16191c'; g.fillRect(0, 0, 512, 192);
      g.fillStyle = '#0d1f14'; g.fillRect(150, 18, 344, 156);
      g.textAlign = 'right'; g.font = `700 112px "DejaVu Sans Mono", monospace`; g.fillStyle = 'rgba(120,255,170,0.07)'; g.fillText('888,88', 440, 140);
      g.fillStyle = '#7dffb0'; g.fillText(txt, 440, 140); g.font = `700 44px ${FONTE}`; g.fillText('g', 488, 140);
      g.save(); g.translate(76, 96); marca(g, 0, 0, 44, '#e9eef5'); g.restore();
      tex.needsUpdate = true;
    },
  };
}

/** montinho de poeira (fiapos cinzas, cabelo, pele) de ~1 g sobre o prato */
export function criarMontePoeira(raio = 0.035, alt = 0.02, n = 900, sem = 3) {
  const R = mulberry32(sem), geos = [];
  const fio = (pts, r) => geos.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 8, r, 3, false));
  for (let k = 0; k < n; k++) {
    const a = R() * 6.28, d = Math.sqrt(R()) * raio, h = alt * (1 - (d / raio) ** 2) * R();
    const p0 = new THREE.Vector3(Math.cos(a) * d, h, Math.sin(a) * d), pts = [p0];
    for (let s = 1; s < 5; s++) pts.push(pts[s - 1].clone().add(new THREE.Vector3((R() - 0.5) * 0.008, (R() - 0.5) * 0.004, (R() - 0.5) * 0.008)));
    fio(pts, 0.00018 + R() * 0.0002);
  }
  const g = new THREE.BufferGeometry();
  const all = geos.map(x => x.toNonIndexed()); let nv = 0; for (const x of all) nv += x.attributes.position.count;
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), cor = new Float32Array(nv * 3); let o = 0;
  for (const x of all) {
    pos.set(x.attributes.position.array, o * 3); nor.set(x.attributes.normal.array, o * 3);
    const v = R(), c = v < 0.08 ? [0.25, 0.32, 0.55] : v < 0.12 ? [0.6, 0.25, 0.25] : [0.36 + 0.2 * R(), 0.33 + 0.17 * R(), 0.30 + 0.14 * R()];
    for (let i = 0; i < x.attributes.position.count; i++) cor.set(c, (o + i) * 3);
    o += x.attributes.position.count;
  }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(cor, 3));
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9 })); m.castShadow = m.receiveShadow = true;
  // um miolo mais denso (para não ver através)
  const miolo = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x5e5850, roughness: 1 }));
  miolo.scale.set(raio * 0.8, alt * 0.75, raio * 0.8);
  const G = new THREE.Group(); G.add(m, miolo); return G;
}
