// Laboratório de 1900 (metros): bancada de madeira, parede de reboco com lambri, calendário "1900", lampião a querosene,
// relógio de bolso (ponteiros por tempo), frascos de vidro, estante de tubos, tinteiro e papéis. Tampo da bancada em y = MESA.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex, brilho } from '../../core/motor.js';
import { mulberry32 } from '../../core/util.js';
import { MAT } from './centrifugas.js';

export const MESA = 0.92;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

const reboco = canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#6d6a52'; c.fillRect(0, 0, w, h);
  const r = mulberry32(3); for (let i = 0; i < 4000; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '30,28,18' : '160,150,120'},${r() * 0.08})`; c.fillRect(r() * w, r() * h, 2 + r() * 8, 2 + r() * 8); }
  for (let i = 0; i < 30; i++) { c.fillStyle = `rgba(40,34,20,${0.04 + r() * 0.05})`; c.beginPath(); c.ellipse(r() * w, r() * h, 20 + r() * 60, 10 + r() * 40, r() * 3, 0, 7); c.fill(); }
}, { repete: true });
const calendario = canvasTex(512, 700, (c, w, h) => {
  c.fillStyle = '#efe4c8'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#7a1f16'; c.fillRect(0, 0, w, 120);
  c.fillStyle = '#f6ecd2'; c.font = '700 54px Georgia'; c.textAlign = 'center'; c.fillText('MARÇO', w / 2, 82);
  c.fillStyle = '#2a1d12'; c.font = '900 190px Georgia'; c.fillText('1900', w / 2, 320);
  c.font = '700 28px Georgia'; const dias = ['D', 'S', 'T', 'Q', 'Q', 'S', 'S']; dias.forEach((d, i) => c.fillText(d, 50 + i * 69, 400));
  c.font = '400 30px Georgia'; for (let k = 0; k < 31; k++) { const col = (k + 4) % 7, lin = Math.floor((k + 4) / 7); c.fillStyle = col === 0 ? '#7a1f16' : '#2a1d12'; c.fillText(String(k + 1), 50 + col * 69, 450 + lin * 50); }
  const r = mulberry32(9); for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(90,60,20,${r() * 0.06})`; c.fillRect(r() * w, r() * h, 3, 3); }
});
const mostrador = canvasTex(256, 256, (c, w, h) => {
  c.fillStyle = '#f3ecdc'; c.beginPath(); c.arc(128, 128, 126, 0, 7); c.fill();
  c.strokeStyle = '#2a1d12'; c.lineWidth = 3; c.beginPath(); c.arc(128, 128, 112, 0, 7); c.stroke();
  c.fillStyle = '#2a1d12'; c.font = '700 26px Georgia'; c.textAlign = 'center'; c.textBaseline = 'middle';
  ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach((n, i) => { const a = i / 12 * Math.PI * 2 - Math.PI / 2; c.fillText(n, 128 + Math.cos(a) * 92, 128 + Math.sin(a) * 92); });
  for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2; c.fillRect(128 + Math.cos(a) * 108 - 1, 128 + Math.sin(a) * 108 - 1, 2, 2); }
});
const rotulo = (txt, cor) => canvasTex(256, 128, (c, w, h) => { c.fillStyle = '#efe2c0'; c.fillRect(0, 0, w, h); c.strokeStyle = cor; c.lineWidth = 6; c.strokeRect(8, 8, w - 16, h - 16); c.fillStyle = '#2a1d12'; c.font = 'italic 700 40px Georgia'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, w / 2, h / 2); });

export function criarLab1900() {
  const g = new THREE.Group(); g.name = 'lab1900';
  // bancada
  const tampo = new THREE.Mesh(new RoundedBoxGeometry(1.8, 0.05, 0.9, 3, 0.01), MAT.madeira.clone()); tampo.material.map = MAT.madeira.map.clone(); tampo.material.map.repeat.set(2.5, 1); tampo.material.map.needsUpdate = true;
  tampo.position.set(0, MESA - 0.025, 0); tampo.receiveShadow = true; g.add(tampo);
  const saia = new THREE.Mesh(new THREE.BoxGeometry(1.76, 0.12, 0.86), MAT.madeira); saia.position.set(0, MESA - 0.11, 0); g.add(saia);
  // parede de reboco + lambri de madeira + rodameio
  const parede = new THREE.Mesh(new THREE.PlaneGeometry(4, 3), new THREE.MeshStandardMaterial({ map: reboco, roughness: 0.95 })); reboco.repeat.set(4, 3); parede.position.set(0, 1.5, -0.46); parede.receiveShadow = true; g.add(parede);
  const lambri = new THREE.Mesh(new THREE.BoxGeometry(4, 0.95, 0.03), MAT.madeira); lambri.position.set(0, 0.475, -0.445); g.add(lambri);
  const friso = new THREE.Mesh(new THREE.BoxGeometry(4, 0.03, 0.05), MAT.madeira); friso.position.set(0, 1.25, -0.44); g.add(friso);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.MeshStandardMaterial({ color: 0x2a1a10, roughness: 0.8 })); chao.rotation.x = -Math.PI / 2; g.add(chao);
  // calendário na parede
  const cal = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.355), new THREE.MeshStandardMaterial({ map: calendario, roughness: 0.9 })); cal.position.set(-0.38, 1.42, -0.455); cal.rotation.z = 0.02; g.add(cal);
  const prego = new THREE.Mesh(new THREE.SphereGeometry(0.004, 8, 6), MAT.ferro); prego.position.set(-0.38, 1.605, -0.45); g.add(prego);
  // prateleira com frascos
  const prat = new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.025, 0.16, 2, 0.005), MAT.madeira); prat.position.set(0.25, 1.42, -0.38); g.add(prat);
  const r = mulberry32(21);
  const frasco = (x, y, z, alt, raio, cor, txt) => {
    const f = new THREE.Group(); f.position.set(x, y, z); g.add(f);
    const corpo = new THREE.Mesh(new THREE.CylinderGeometry(raio, raio, alt, 24), new THREE.MeshPhysicalMaterial({ color: cor, roughness: 0.08, transparent: true, opacity: 0.55, clearcoat: 1, envMapIntensity: 1.5 })); corpo.position.y = alt / 2; f.add(corpo);
    const gargalo = new THREE.Mesh(new THREE.CylinderGeometry(raio * 0.4, raio * 0.75, alt * 0.25, 20), corpo.material); gargalo.position.y = alt * 1.1; f.add(gargalo);
    const rolha = new THREE.Mesh(new THREE.CylinderGeometry(raio * 0.38, raio * 0.33, alt * 0.12, 16), new THREE.MeshStandardMaterial({ color: 0x8a6440, roughness: 0.9 })); rolha.position.y = alt * 1.28; f.add(rolha);
    if (txt) { const et = new THREE.Mesh(new THREE.CylinderGeometry(raio * 1.01, raio * 1.01, alt * 0.38, 24, 1, true, -0.9, 1.8), new THREE.MeshStandardMaterial({ map: rotulo(txt, '#7a1f16'), roughness: 0.9 })); et.position.y = alt * 0.45; f.add(et); }
    return f;
  };
  frasco(-0.05, 1.433, -0.38, 0.13, 0.04, 0x8a4a14, 'Ác. Acético');
  frasco(0.1, 1.433, -0.38, 0.1, 0.032, 0x3b6a3a, 'Iodo');
  frasco(0.24, 1.433, -0.38, 0.15, 0.045, 0xd8e6ea, 'Água dest.');
  frasco(0.42, 1.433, -0.38, 0.11, 0.035, 0x5a2a6a, 'Violeta');
  frasco(0.58, 1.433, -0.38, 0.12, 0.04, 0x8a4a14, '');
  frasco(-0.62, MESA, -0.25, 0.16, 0.05, 0x8a4a14, 'Álcool');
  frasco(-0.5, MESA, -0.32, 0.11, 0.036, 0xd8e6ea, 'Sal');
  // estante de tubos de madeira com dois tubos
  const estante = new THREE.Group(); estante.position.set(0.3, MESA, -0.26); g.add(estante);
  const tabua = (y, d) => { const t = new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.012, d, 2, 0.003), MAT.madeira); t.position.y = y; estante.add(t); };
  tabua(0.006, 0.07); tabua(0.07, 0.05);
  for (const x of [-0.095, 0.095]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.08, 0.05), MAT.madeira); p.position.set(x, 0.04, 0); estante.add(p); }
  // tinteiro, caneta e papéis
  const tint = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.04, 20), new THREE.MeshPhysicalMaterial({ color: 0x111827, roughness: 0.05, clearcoat: 1 })); tint.position.set(-0.36, MESA + 0.02, 0.05); g.add(tint);
  const pena = new THREE.Mesh(new THREE.CylinderGeometry(0.002, 0.004, 0.17, 8), new THREE.MeshStandardMaterial({ color: 0x2a1d12, roughness: 0.5 })); pena.position.set(-0.32, MESA + 0.06, 0.06); pena.rotation.z = -0.6; g.add(pena);
  const papelTex = canvasTex(512, 700, (c, w, h) => { c.fillStyle = '#ebdfc0'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(40,30,20,0.6)'; c.lineWidth = 2; for (let y = 90; y < h - 40; y += 34) { c.beginPath(); c.moveTo(40, y); let x = 40; while (x < w - 60 - r() * 120) { c.lineTo(x, y + Math.sin(x * 0.3) * 3); x += 6; } c.stroke(); } });
  const papel = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.29), new THREE.MeshStandardMaterial({ map: papelTex, roughness: 0.95 })); papel.rotation.set(-Math.PI / 2, 0, 0.25); papel.position.set(-0.22, MESA + 0.001, 0.18); g.add(papel);
  // lampião a querosene: base de latão, reservatório, chaminé de vidro, chama e luz quente
  const lamp = new THREE.Group(); lamp.position.set(-0.42, MESA, -0.12); g.add(lamp);
  const perfil = [[0, 0], [0.07, 0], [0.072, 0.012], [0.04, 0.03], [0.03, 0.08], [0.06, 0.1], [0.065, 0.15], [0.045, 0.17], [0.03, 0.18], [0, 0.18]].map(([x, y]) => new THREE.Vector2(x, y));
  lamp.add(new THREE.Mesh(new THREE.LatheGeometry(perfil, 32), MAT.latao));
  const chamine = new THREE.Mesh(new THREE.LatheGeometry([[0.022, 0.18], [0.04, 0.23], [0.042, 0.26], [0.024, 0.32], [0.022, 0.42]].map(([x, y]) => new THREE.Vector2(x, y)), 32), new THREE.MeshPhysicalMaterial({ color: 0xfff3dc, roughness: 0.03, transparent: true, opacity: 0.2, side: THREE.DoubleSide, depthWrite: false, clearcoat: 1 }));
  chamine.renderOrder = 5; lamp.add(chamine);
  const chama = new THREE.Mesh(new THREE.SphereGeometry(0.012, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffd38a, toneMapped: false })); chama.scale.set(0.8, 2.0, 0.8); chama.position.y = 0.215; lamp.add(chama);
  const halo = brilho('255,190,110', 0.5, 0.9); halo.position.y = 0.22; lamp.add(halo);
  const luz = new THREE.PointLight(0xffb070, 3.0, 4, 1.4); luz.position.set(0, 0.25, 0.02); luz.castShadow = true; luz.shadow.mapSize.set(1024, 1024); luz.shadow.bias = -0.002; luz.shadow.radius = 4; lamp.add(luz);
  // relógio de bolso aberto sobre a bancada
  const rel = new THREE.Group(); rel.position.set(0.2, MESA + 0.006, 0.2); g.add(rel);
  const caixa = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.011, 40), MAT.latao); rel.add(caixa);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.023, 40), new THREE.MeshStandardMaterial({ map: mostrador, roughness: 0.5 })); face.rotation.x = -Math.PI / 2; face.position.y = 0.0057; rel.add(face);
  const tampaR = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.003, 40), MAT.latao); tampaR.geometry.translate(0, 0, -0.026); tampaR.position.set(0, 0.006, -0.026); tampaR.rotation.x = -1.9; rel.add(tampaR);
  const coroa = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.006, 12), MAT.latao); coroa.rotation.x = Math.PI / 2; coroa.position.set(0, 0, 0.029); rel.add(coroa);
  const argola = new THREE.Mesh(new THREE.TorusGeometry(0.007, 0.0015, 8, 20), MAT.latao); argola.position.set(0, 0, 0.037); argola.rotation.x = Math.PI / 2; rel.add(argola);
  const ponteiro = (comp, larg) => { const p = new THREE.Mesh(new THREE.BoxGeometry(larg, 0.0006, comp), new THREE.MeshStandardMaterial({ color: 0x111111 })); p.geometry.translate(0, 0, -comp / 2); p.position.y = 0.0062; rel.add(p); return p; };
  const pH = ponteiro(0.012, 0.0016), pM = ponteiro(0.018, 0.0011);
  // corrente do relógio
  for (let i = 0; i < 14; i++) { const e = new THREE.Mesh(new THREE.TorusGeometry(0.003, 0.0008, 6, 12), MAT.latao); e.position.set(Math.sin(i * 0.35) * 0.02, 0.0008, 0.045 + i * 0.0055); e.rotation.set(Math.PI / 2, 0, i % 2 ? Math.PI / 2 : 0); rel.add(e); }
  g.traverse(o => { if (o.isMesh && !o.material.transparent) { o.castShadow = o !== parede && o !== chao; o.receiveShadow = true; } });
  return {
    grupo: g, estante, luz, chama, halo, rel,
    /** minutos desde 9:00 (o ponteiro de minutos anda); brilho do lampião 0..1 */
    atualizar({ minutos = 0, t = 0, chamaK = 1 } = {}) {
      const h = 9 + minutos / 60; pM.rotation.y = -(minutos / 60) * Math.PI * 2; pH.rotation.y = -(h / 12) * Math.PI * 2;
      const tremula = 0.92 + 0.05 * Math.sin(t * 13) + 0.03 * Math.sin(t * 29.3);
      luz.intensity = 3.0 * tremula * chamaK; chama.scale.set(0.8, 2.0 * (0.9 + 0.1 * Math.sin(t * 17)) * chamaK, 0.8); halo.material.opacity = 0.9 * tremula * chamaK;
    },
  };
}
