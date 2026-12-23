// Autódromo: node jogo/testes/pistas.test.mjs — confere o desenho das pistas e corre provas inteiras sem tela.
import assert from 'node:assert';
import { PISTAS, construirPista, cruzamentos } from '../pistas.js';
import { Prova, piloto } from '../pista_fisica.js';
const DT = 1 / 60;
function correr(pt, quem) {
  const n = { caiu: 0, muro: 0, voou: 0, meuCaiu: 0, meuMuro: 0, obstaculo: 0 };
  const p = new Prova(pt, { ajuda: 0.6, ev: (t, c) => { if (t in n) n[t]++; if (c.id === 0) { if (t === 'caiu') n.meuCaiu++; if (t === 'muro') n.meuMuro++; } } });
  p.largou = true; let g = 0;
  while (!p.fim && p.tempo < 260) { p.passo(DT, quem(p)); g++; if (g % 60 === 0) for (const c of p.carros) assert(Number.isFinite(c.tot + c.d + c.v + c.y), 'NaN'); }
  return { pos: p.eu.pos, tempo: +p.tempo.toFixed(1), rivais: p.carros.slice(1).map(c => +(c.tot / pt.total).toFixed(2)), ...n };
}
const bom = p => ({ ...piloto(p.pt, p.eu, p.carros, 0.6, p.t), turbo: p.eu.turbo > 0.15 });
const medio = p => { const e = piloto(p.pt, p.eu, p.carros, 0.6, p.t); return { ...e, turbo: false, gas: e.gas && Math.sin(p.t * 1.3) > -0.8 }; };
const parado = () => ({ gas: true, freio: false, dir: 0, drift: false, turbo: false });
for (const def of PISTAS) {
  const pt = construirPista(def); assert.equal(cruzamentos(pt).length, 0, def.id + ' passa por dentro de si mesma');
  for (let i = 0; i < pt.N; i++) { const a = pt.U[i], b = pt.U[(i + 1) % pt.N]; assert(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 0.4, def.id + ' torce de repente em ' + i * pt.ds); }
  const r = { bom: correr(pt, bom), medio: correr(pt, medio), sem_volante: correr(pt, parado) };
  for (const [k, v] of Object.entries(r)) console.log(def.id, k, JSON.stringify(v));
  assert(r.bom.pos <= 2 && r.bom.meuCaiu === 0, def.id + ': quem corre bem tem que disputar a ponta'); assert(r.sem_volante.pos >= 3, def.id + ': não pode ganhar sem virar o volante');
}
console.log('pistas: testes passaram');
