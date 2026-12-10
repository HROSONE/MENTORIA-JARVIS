// Rosa procedural: camadas de pétalas em taça (torno) com borda ondulada, abertas de dentro para fora. Geometrias em cache por raio.
import * as THREE from 'three';
const cache = new Map();
function camada(abre, ondas, fase) {
  const pts = []; for (let i = 0; i <= 8; i++) { const k = i / 8; pts.push(new THREE.Vector2(Math.sin(k * (0.9 + abre)) * (0.35 + 0.65 * k), (1 - Math.cos(k * 1.4)) * 0.9 - k * abre * 0.35)); }
  const g = new THREE.LatheGeometry(pts, 28); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = p.getY(i), a = Math.atan2(z, x), r = Math.hypot(x, z);
    const onda = 1 + 0.18 * Math.cos(a * ondas + fase) * Math.min(1, r * 1.5); p.setXYZ(i, x * onda, y - 0.12 * r * Math.max(0, Math.cos(a * ondas + fase)), z * onda); }
  g.computeVertexNormals(); return g;
}
function geos() {
  if (cache.has('r')) return cache.get('r');
  const gs = [0.05, 0.25, 0.45, 0.7, 0.95].map((ab, i) => camada(ab, 3 + (i % 2), i * 1.3));
  cache.set('r', gs); return gs;
}
/** rosa com raio r (m); mat deve ser DoubleSide */
export function rosa(mat, r = 0.035, miolo = null) {
  const g = new THREE.Group(), gs = geos();
  gs.forEach((geo, i) => { const m = new THREE.Mesh(geo, mat); const k = 0.38 + i * 0.16; m.scale.set(r * k, r * (1.1 - i * 0.1), r * k); m.rotation.y = i * 1.7; m.position.y = -i * r * 0.05; g.add(m); });
  if (miolo) { const c = new THREE.Mesh(new THREE.SphereGeometry(r * 0.22, 8, 6), miolo); c.position.y = r * 0.55; c.scale.y = 1.4; g.add(c); }
  return g;
}
