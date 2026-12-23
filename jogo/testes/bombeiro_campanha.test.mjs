// Testes da vítima do Bombeiro (Dona Cida) e do progresso da campanha: node jogo/testes/bombeiro_campanha.test.mjs
import assert from 'node:assert/strict';
import { CerebroPlastico } from '../cerebro.js';
import { CFG_VITIMA, aplicarFalaVitima, querSeguir, resumoVitima, avaliarFalaVitima } from '../vitima.js';
import { ArmazemCampanha, CHAVE_CAMPANHA, FASES_CAMPANHA, criteriosPorTempo, faseCampanha } from '../campanha.js';

const memoria = () => { const m = new Map(); return { getItem: k => m.get(k) ?? null, setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k) }; };
let ok = 0; const t = (nome, f) => { f(); ok++; console.log('ok -', nome); };
const calmas = ['Calma, eu sou bombeiro. Eu vou tirar a senhora daqui.', 'Respira devagar, eu estou aqui com a senhora.', 'Qual o seu nome? Fica abaixada e cobre o nariz com a blusa.', 'Vem comigo, segura na minha mão. Vamos juntos.'];

t('vítima começa em pânico e não segue', () => {
  const c = new CerebroPlastico(null, CFG_VITIMA);
  assert.ok(c.emo.panico > 0.8 && !querSeguir(c));
});
t('uma ou duas falas calmas não bastam', () => {
  const c = new CerebroPlastico(null, CFG_VITIMA);
  aplicarFalaVitima(c, calmas[0]); aplicarFalaVitima(c, calmas[1]);
  assert.ok(!querSeguir(c));
});
t('falas calmas sem fogo perto fazem ela seguir', () => {
  const c = new CerebroPlastico(null, CFG_VITIMA);
  for (let i = 0; i < 12 && !querSeguir(c); i++) { aplicarFalaVitima(c, calmas[i % 4]); c.perceber('sem_fogo', 3.5); c.atualizar(3.5); }
  assert.ok(querSeguir(c), JSON.stringify(c.emo));
});
t('com fogo do lado dela, a calma sozinha não vence o pânico', () => {
  const c = new CerebroPlastico(null, CFG_VITIMA);
  for (let i = 0; i < 8; i++) { aplicarFalaVitima(c, calmas[i % 4]); for (let k = 0; k < 14; k++) { c.perceber('fogo_perto', 0.25); c.atualizar(0.25); } }
  assert.ok(!querSeguir(c) && c.emo.panico > 0.6, JSON.stringify(c.emo));
});
t('gritar aumenta o pânico e anula a frase', () => {
  const r = avaliarFalaVitima('ANDA LOGO, SAI DAÍ AGORA');
  assert.ok(r.sentidos.includes('gritou') && !r.sentidos.includes('tranquilizou'));
  const c = new CerebroPlastico(null, CFG_VITIMA); const p0 = c.emo.panico; c.emo.panico = 0.5;
  aplicarFalaVitima(c, 'ANDA LOGO, SAI DAÍ AGORA'); assert.ok(c.emo.panico > 0.5 && p0 > 0.5);
});
t('resumo para o Live usa só códigos e números', () => {
  const c = new CerebroPlastico(null, CFG_VITIMA);
  assert.match(resumoVitima(c, 'fogo-perto presa'), /^\[P\d+ C\d+ fogo-perto presa/);
});
t('campanha grava estrelas, recorde e critérios somados', () => {
  const m = memoria(), a = new ArmazemCampanha(m);
  let r = a.registrar('bombeiro', [true, false, false], 300);
  assert.equal(r.estrelas, 1); assert.ok(r.novoRecorde);
  r = a.registrar('bombeiro', [true, true, false], 350);
  assert.equal(r.estrelas, 2); assert.ok(!r.novoRecorde); assert.equal(r.melhorTempo, 300);
  r = a.registrar('bombeiro', [true, false, true], 200);
  assert.equal(a.fase('bombeiro').estrelas, 2, 'guarda o melhor resultado de uma partida');
  assert.deepEqual(a.fase('bombeiro').crit, [true, true, true]);
  assert.equal(a.fase('bombeiro').melhorTempo, 200);
  const b = new ArmazemCampanha(m); assert.equal(b.fase('bombeiro').vezes, 3);
  assert.ok(m.getItem(CHAVE_CAMPANHA));
});
t('etapas do astronauta somam estrelas uma a uma', () => {
  const a = new ArmazemCampanha(memoria());
  assert.ok(a.marcar('astronauta', 0)); assert.ok(!a.marcar('astronauta', 0)); a.marcar('astronauta', 2);
  assert.equal(a.fase('astronauta').estrelas, 2);
});
t('total ignora fases livres e sem armazenamento não quebra', () => {
  const a = new ArmazemCampanha(null); a.registrar('bombeiro', [true, true, true], 100);
  assert.equal(a.total(), 3); assert.equal(a.maximo(), FASES_CAMPANHA.filter(f => !f.livre).length * 3);
});
t('fases por tempo dão estrelas pelo relógio', () => {
  const f = { tempos: { prata: 300, ouro: 120 } };
  const c = criteriosPorTempo(f, 60); assert.deepEqual(c, [true, true, true]);
  assert.deepEqual(criteriosPorTempo(f, 1000), [true, false, false]);
  assert.deepEqual(criteriosPorTempo(faseCampanha('velocista'), 60), [true, false, false]);       // fases com módulo próprio mandam as estrelas delas
});
console.log(`\n${ok} testes passaram`);
