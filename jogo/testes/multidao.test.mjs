// regras dos pedestres: node --test jogo/testes/multidao.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { criarMalha, Povo, LINHA } from '../multidao_regras.js';

const VX = [0, 6, 12], HZ = [0, 6, 12], ruas = new Set();                            // bairro de 2 x 2 quadras
for (const x of VX) for (let z = 0; z <= 12; z++) ruas.add(`${x},${z}`); for (const z of HZ) for (let x = 0; x <= 12; x++) ruas.add(`${x},${z}`);
const D = { N: [0, -1], S: [0, 1], E: [1, 0], W: [-1, 0] }, liga = (x, z, d) => ruas.has(`${x + D[d][0]},${z + D[d][1]}`);
const malha = criarMalha({ ruas, liga }), novo = (n = 50, raio = 70) => { const p = new Povo({ malha, tipos: 8, semente: 3 }); p.definir(n, raio); return p; };
const roda = (p, s, ctx = {}, cada) => { for (let i = 0; i < s * 30; i++) { p.passo(1 / 30, { x: 72, z: 72, ...ctx }); cada?.(i / 30); } }, dist = (n, x, z) => Math.hypot(n.x - x, n.z - z);
const naPista = n => {                                                               // asfalto de verdade: o lado sem rua de um T é calçada
  const gx = Math.round(n.x / 12), gz = Math.round(n.z / 12), x = n.x - gx * 12, z = n.z - gz * 12, B = 3.4; if (!ruas.has(`${gx},${gz}`)) return false;
  return Math.abs(x) < B && Math.abs(z) < B || Math.abs(x) < B && liga(gx, gz, z < 0 ? 'N' : 'S') || Math.abs(z) < B && liga(gx, gz, x < 0 ? 'W' : 'E');
};

test('malha: tudo ligado, faixa só em esquina', () => {
  assert.ok(malha.length > 100); let faixas = 0;
  for (const n of malha) { assert.ok(n.viz.length >= 1); for (const v of n.viz) { assert.ok(v.n.viz.some(q => q.n === n), 'ida e volta'); if (v.faixa) { faixas++; assert.ok(Math.abs(n.x / 12 - Math.round(n.x / 72) * 6) < 0.6 && Math.abs(n.z / 12 - Math.round(n.z / 72) * 6) < 0.6, 'faixa fora de esquina'); } } }
  assert.ok(faixas > 0);
});
test('malha: parede no caminho fecha aquela calçada', () => { const m = criarMalha({ ruas, liga, livre: (x, z) => !(Math.abs(x - LINHA) < 1 && z > 30 && z < 34) }); const cruza = m.some(n => n.viz.some(v => !v.faixa && Math.abs(n.x - LINHA) < 0.1 && Math.abs(v.n.x - LINHA) < 0.1 && Math.min(n.z, v.n.z) < 30 && Math.max(n.z, v.n.z) > 34)); assert.equal(cruza, false); });
test('50 pessoas andam, ficam na calçada e não se amontoam', () => {
  const p = novo(); let pista = 0, tot = 0, colados = 0; const ini = new Map(); roda(p, 1); for (const n of p.gente) ini.set(n.id, [n.x, n.z]);
  roda(p, 60, {}, () => { for (const n of p.gente) { tot++; if (naPista(n) && !n.faixa) pista++; for (const o of p.gente) if (o.id > n.id && dist(n, o.x, o.z) < 0.35) colados++; } });
  assert.equal(p.gente.filter(n => n.ativo).length, 50); assert.ok(p.gente.filter(n => dist(n, ...ini.get(n.id)) > 5).length > 30, 'quase ninguém andou'); assert.ok(pista / tot < 0.01, `na pista ${pista / tot}`); assert.ok(colados / tot < 0.01, `colados ${colados / tot}`);
});
test('tiro: quem está perto foge ou se abaixa, depois a rua se acalma', () => {
  const p = novo(); roda(p, 2); const perto = p.gente.filter(n => dist(n, 72, 72) < 38), d0 = perto.map(n => dist(n, 72, 72)); assert.ok(perto.length > 5); p.perigo(72, 72, 42, 1); roda(p, 1.2);
  assert.ok(perto.every(n => ['fugir', 'acuado'].includes(n.estado)), perto.map(n => n.estado).join()); roda(p, 4); const longe = perto.filter((n, i) => n.estado !== 'acuado' && dist(n, 72, 72) > d0[i] + 6).length; assert.ok(longe > perto.length * 0.6, `${longe} de ${perto.length} se afastaram`);
  roda(p, 40); assert.ok(!p.gente.some(n => n.estado === 'fugir' || n.estado === 'acuado'));
});
test('carro em cima: a maioria pula para o lado', () => {
  let salvos = 0, total = 0; for (let k = 0; k < 40; k++) {
    const p = new Povo({ malha, semente: k + 1 }); p.definir(1, 40); roda(p, 0.1); const n = p.gente[0]; n.estado = 'parado'; n.dur = 99; const x = n.x, z = n.z, car = { x: x + 0.2, z: z - 26, vx: 0, vz: 13, r: 2.2 }; let bateu = false;
    for (let i = 0; i < 110; i++) { car.z += 13 / 30; p.passo(1 / 30, { x: 72, z: 72, carros: [car] }); if (dist(n, car.x, car.z) < car.r * 0.72 + 0.35) bateu = true; } total++; if (!bateu) salvos++;
  } assert.ok(salvos / total > 0.6 && salvos / total < 1, `${salvos} de ${total}`);
});
test('dois acertos derrubam; levanta depois de 30 s', () => { const p = novo(1); roda(p, 1); const n = p.gente[0]; assert.equal(p.atingir(n, 1), false); assert.equal(p.atingir(n, 1), true); assert.equal(n.morto, true); const x = n.x; roda(p, 20); assert.equal(n.estado, 'caido'); assert.equal(n.x, x); roda(p, 13); assert.equal(n.morto, false); });
test('jogador viaja: a rua nova já tem gente, e fora do mapa some', () => { const p = novo(50, 40); roda(p, 1, { x: 20, z: 20 }); roda(p, 1, { x: 130, z: 130 }); assert.ok(p.gente.filter(n => n.ativo && dist(n, 130, 130) < 55).length > 35); roda(p, 1, { x: 5000, z: 0 }); assert.equal(p.gente.filter(n => n.ativo).length, 0); });
test('ninguém surge nem some na frente da câmera', () => {
  const p = new Povo({ malha, tipos: 8, semente: 3 }), pos = new Map(); p.definir(50, 42, 70); let x = 72, ruim = 0, troca = 0; const vista = (px, pz) => px > x && Math.hypot(px - x, pz - 72) < 70; roda(p, 1);
  for (let i = 0; i < 1800; i++) { x = 72 + Math.sin(i / 90) * 50; for (const n of p.gente) pos.set(n.id, [n.x, n.z, n.ativo]); p.passo(1 / 30, { x, z: 72, vista }); for (const n of p.gente) { const a = pos.get(n.id); if (n.ativo === a[2] && dist(n, a[0], a[1]) < 3) continue; troca++; if (n.ativo && vista(n.x, n.z) || a[2] && vista(a[0], a[1])) ruim++; } }
  assert.ok(troca > 20, `trocas ${troca}`); assert.equal(ruim, 0);
});
test('há duplas conversando, de frente um para o outro', () => { const p = novo(50, 42); roda(p, 1); const L = p.gente.filter(n => n.gesto === 'conversa'); assert.ok(L.length >= 4); for (const n of L) { const o = L.filter(q => q !== n).sort((a, b) => dist(n, a.x, a.z) - dist(n, b.x, b.z))[0]; assert.ok(dist(n, o.x, o.z) < 1.6); assert.ok(Math.cos(Math.atan2(o.x - n.x, o.z - n.z) - n.ry) > 0.8); } });
test('bala: acerta quem está na linha, não quem está atrás do ponto', () => { const p = novo(1); roda(p, 0.1); const n = p.gente[0], a = { x: n.x - 10, y: 1.5, z: n.z }; assert.equal(p.noSegmento(a, { x: n.x + 5, y: 1.4, z: n.z }), n); assert.equal(p.noSegmento(a, { x: n.x - 4, y: 1.5, z: n.z }), null); assert.equal(p.noSegmento(a, { x: n.x + 5, y: 1.4, z: n.z + 3 }), null); });
test('é leve: 50 pessoas custam menos de 1 ms por quadro', () => { const p = novo(); roda(p, 3); const t = performance.now(); roda(p, 20, { jogador: { x: 72, z: 72, vel: 1 } }); const ms = (performance.now() - t) / 600; console.log('   ms por quadro:', ms.toFixed(3)); assert.ok(ms < 1); });
test('olha para o jogador que chega perto, mesmo depois de um susto', () => { const p = novo(1); roda(p, 0.1); const n = p.gente[0]; n.cx = 500; n.cz = 500; n.tMedo = 5; n.estado = 'parado'; n.dur = 99; roda(p, 5, { jogador: { x: n.x + Math.sin(n.ry + 0.8) * 3, z: n.z + Math.cos(n.ry + 0.8) * 3, vel: 0 } }); assert.ok(n.olhar > 0.5, `olhar ${n.olhar}`); });
test('praça: o caminho extra se liga à calçada e enche de gente', () => { const v = Array.from({ length: 13 }, (_, i) => [36 + Math.cos((i % 12) / 6 * Math.PI) * 12, 36 + Math.sin((i % 12) / 6 * Math.PI) * 12]), m = criarMalha({ ruas, liga, extras: [v, [v[0], [60, 36], [66, 36]]] }); assert.equal(m.length, malha.length + 14); const p = new Povo({ malha: m, semente: 2 }); p.definir(30, 34); let n = 0; roda(p, 20, { x: 36, z: 36 }, () => { n = Math.max(n, p.gente.filter(q => q.ativo && dist(q, 36, 36) < 14).length); }); assert.ok(n >= 2, `${n} na praça`); });
