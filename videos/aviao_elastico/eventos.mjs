// Gera eventos.json (instantes dos voos e a rotação da hélice ao longo do tempo) para o sfx.py sincronizar o som com a simulação.
// Uso: node eventos.mjs > eventos.json
import { PLANOS, TOTAL, PRE, S_GANCHO, CORDOES, VOOS } from './js/voos.js';
const plano = id => PLANOS.find(p => p.id === id);
const voo = (k, id) => {
  const v = VOOS[k], t0 = plano(id).t0, a = v.amostras, passo = Math.round(0.01 / v.dt), rps = [];
  for (let i = 0; i < a.length; i += passo) rps.push(+a[i].rps.toFixed(2));
  return { k, plano: id, t0, solta: t0 + PRE, voltas: CORDOES[k].voltas, rps, rpsDt: 0.01, tChao: v.tChao, repouso: a.at(-1).t, xRepouso: +v.distancia.toFixed(2) };
};
console.log(JSON.stringify({ total: TOTAL, pre: PRE, sGancho: S_GANCHO, planos: PLANOS, voos: [voo(0, 'voo1'), voo(1, 'voo2'), voo(2, 'voo3')] }));
