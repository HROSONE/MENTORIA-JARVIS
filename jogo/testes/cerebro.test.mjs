// Testes do cérebro plástico do bandido: node jogo/testes/cerebro.test.mjs
import assert from 'node:assert/strict';
import { CerebroPlastico, PESOS_INICIAIS, REPOUSO, CHAVE } from '../cerebro.js';
import { Negociacao } from '../negociacao.js';
import { CerebroMonstro } from '../cerebro_monstro.js';

const memoria = () => { const m = new Map(); return { getItem: k => m.get(k) ?? null, setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k) }; };
let ok = 0; const t = (nome, f) => { f(); ok++; console.log('ok -', nome); };

t('ligação usada fica mais forte', () => {
  const c = new CerebroPlastico();
  for (let i = 0; i < 5; i++) c.perceber('falou_da_familia', 1);
  assert.ok(c.pesos.falou_da_familia[0] > PESOS_INICIAIS.falou_da_familia[0] * 1.2);
  assert.ok(c.pesos.falou_da_familia[0] <= PESOS_INICIAIS.falou_da_familia[0] * 2.2 + 1e-9);
  assert.ok(c.emo.confianca > REPOUSO.confianca + 0.3);
});
t('ameaça sobe raiva e medo e marca lembrança', () => {
  const c = new CerebroPlastico(); c.perceber('ameacou', 1);
  assert.ok(c.emo.raiva > REPOUSO.raiva && c.emo.medo > REPOUSO.medo && c.emo.confianca < REPOUSO.confianca + 1e-9);
  assert.ok(c.memorias.some(m => m.id === 'ameacou'));
});
t('esquecimento volta ao repouso', () => {
  const c = new CerebroPlastico(); for (let i = 0; i < 4; i++) c.perceber('ameacou', 1);
  for (let i = 0; i < 2400; i++) c.atualizar(1);
  assert.ok(Math.abs(c.emo.raiva - REPOUSO.raiva) < 0.02);
  assert.ok(Math.abs(c.pesos.ameacou[2] - PESOS_INICIAIS.ameacou[2]) < 0.02);
  assert.equal(c.memorias.length, 0);
});
t('salvar e carregar lembra do jogador', () => {
  const arm = memoria(), a = new CerebroPlastico(arm);
  a.perceber('atirou_perto', 1); assert.ok(a.salvar('panico'));
  const b = new CerebroPlastico(arm); assert.ok(b.carregar());
  assert.ok(b.memorias.some(m => m.id === 'atirou-perto'));
  assert.ok(b.emo.medo > REPOUSO.medo);
  assert.equal(b.missoes, 1);
});
t('sem localStorage não quebra', () => {
  const quebrado = { getItem() { throw new Error('x'); }, setItem() { throw new Error('x'); }, removeItem() { throw new Error('x'); } };
  const c = new CerebroPlastico(quebrado); assert.equal(c.carregar(), false); assert.equal(c.salvar(), false); c.apagar();
  const n = new CerebroPlastico(null); assert.equal(n.carregar(), false); n.salvar();
  arm2: { const arm = memoria(); arm.setItem(CHAVE, '{lixo'); assert.equal(new CerebroPlastico(arm).carregar(), false); }
});
t('resumo curto, só números e códigos', () => {
  const c = new CerebroPlastico(); c.perceber('atirou_perto', 1); c.perceber('falou_da_familia', 1);
  const r = c.resumoParaModelo();
  assert.match(r, /^\[C\d+ M\d+ R\d+ Q\d+ K\d+( F\d+)?( lembra:[a-z,-]+)?\]$/);
  assert.ok(r.length < 80); assert.doesNotMatch(r, /medo|raiva|confian|nervos/i);
});
t('raiva corta o convencimento, missão ainda vencível só conversando', () => {
  const c = new CerebroPlastico(); for (let i = 0; i < 3; i++) c.perceber('ameacou', 1);
  assert.ok(c.fatorConvencimento() < 0.8 && c.fatorConvencimento() >= 0.3);
  const neg = new Negociacao(), cb = new CerebroPlastico(); let tempo = 0, fim = null;
  const falas = ['Calma Jorge, vamos conversar, estou ouvindo', 'Entendo seu medo, sei que deve ser difícil', 'Pensa na sua filha Bia, ela está te esperando', 'Ninguém vai atirar, eu garanto, minha palavra', 'Tem um advogado, a gente faz um acordo, vou te ajudar', 'Solta ela e abaixa a arma, por favor', 'O que você precisa? Me conta o que aconteceu', 'Jorge, ainda dá tempo, a Bia precisa de você', 'Eu prometo, ninguém sai ferido, se entrega'];
  for (const f of falas.concat(falas)) { tempo += 12; const r = neg.aplicar(f, tempo, { fator: cb.fatorConvencimento(), limitePanico: cb.limitePanico() }); for (const s of r.temas) cb.perceber({ calma: 'falou_calmo', familia: 'falou_da_familia', garantia: 'deu_garantia', saida: 'ofereceu_saida' }[s] || 'empatia', 1); cb.atualizar(12); if (r.evento) { fim = r.evento; break; } }
  assert.equal(fim, 'rendeu');
});
t('ameaçar duas vezes ainda leva ao pânico', () => {
  const neg = new Negociacao(), cb = new CerebroPlastico(); let ev = null;
  for (const f of ['Vou te matar seu idiota', 'Última chance, vou atirar', 'vou te pegar agora']) { const r = neg.aplicar(f, 5, { fator: cb.fatorConvencimento(), limitePanico: cb.limitePanico() }); cb.perceber('ameacou', 1); ev = ev || r.evento; }
  assert.equal(ev, 'panico');
});

// simula uma negociação inteira; devolve quantas falas levou até render (ou null)
const FALAS = ['Calma Jorge, vamos conversar, estou ouvindo', 'Entendo seu medo, sei que deve ser difícil', 'Pensa na sua filha Bia, ela está te esperando', 'Ninguém vai atirar, eu garanto, minha palavra', 'Tem um advogado, a gente faz um acordo, vou te ajudar', 'Solta ela e abaixa a arma, por favor', 'O que você precisa? Me conta o que aconteceu', 'Jorge, ainda dá tempo, a Bia precisa de você', 'Eu prometo, ninguém sai ferido, se entrega'];
const SENT = { calma: 'falou_calmo', familia: 'falou_da_familia', garantia: 'deu_garantia', saida: 'ofereceu_saida', pedido: 'pediu_refem' };
function negociar(cb, traicoes = []) {
  const neg = new Negociacao(); let tempo = 0;
  for (const tr of traicoes) { tempo += 8; const r = neg.aplicar(tr === 'tiro' ? 'ok' : 'Vou atirar, última chance', tempo, { fator: cb.fatorConvencimento(), limitePanico: cb.limitePanico(), multQueda: cb.multQueda(), rodadasExtras: cb.rodadasExtras() }); cb.perceber(tr === 'tiro' ? 'atirou_perto' : 'ameacou', 1); cb.atualizar(8); if (r.evento) return r.evento; }
  for (let i = 0; i < 60; i++) {
    tempo += 12; const r = neg.aplicar(FALAS[i % FALAS.length], tempo, { fator: cb.fatorConvencimento(), limitePanico: cb.limitePanico(), multQueda: cb.multQueda(), rodadasExtras: cb.rodadasExtras() });
    for (const s of new Set(r.temas.map(t => SENT[t] || 'empatia'))) cb.perceber(s, 1);
    cb.atualizar(12);
    if (r.evento === 'rendeu') return i + 1; if (r.evento) return r.evento;
  }
  return null;
}
t('confiança quebrada: bem mais difícil, mas ainda dá', () => {
  const limpo = negociar(new CerebroPlastico());
  const traido = negociar(new CerebroPlastico(), ['ameaca', 'tiro']);
  console.log('   falas até render: sem traição', limpo, '· depois de ameaça + tiro', traido);
  assert.equal(typeof limpo, 'number'); assert.equal(typeof traido, 'number');
  assert.ok(traido >= limpo * 1.8, 'traição deveria custar bem mais conversa');
});
t('mágoa cura devagar e atravessa missões', () => {
  const arm = memoria(), c = new CerebroPlastico(arm); c.perceber('atirou_perto', 1); const m0 = c.magoa;
  c.atualizar(60); assert.ok(c.magoa < m0 && c.magoa > m0 - 0.1);
  c.salvar(); const d = new CerebroPlastico(arm); d.carregar(); assert.ok(d.magoa > 0.2);
  assert.match(d.resumoParaModelo(), / F\d+/);
});
t('nova traição em cima de mágoa derruba mais', () => {
  const c = new CerebroPlastico(); c.perceber('ameacou', 1); assert.ok(c.multQueda() > 1.3);
  assert.ok(c.rodadasExtras() >= 2);
});

// ---------------------------------------------------------------- monstro
t('monstro: banana mata a fome e aproxima; fome volta com o tempo', () => {
  const c = new CerebroMonstro(); const longe = c.distanciaSeguir();
  c.perceber('deu_banana', 1); assert.ok(c.emo.fome < 0.05); assert.ok(c.distanciaSeguir() < longe);
  for (let i = 0; i < 200; i++) c.atualizar(1); assert.ok(c.emo.fome > 0.7); assert.equal(c.intencao(), 'com fome');
  assert.ok(c.fatorVelocidade() < 0.9);
});
t('monstro: tiro deixa mágoa, ele segue de mais longe e desconfia', () => {
  const c = new CerebroMonstro(); c.perceber('deu_banana', 1); c.perceber('carinho', 1); const d0 = c.distanciaSeguir();
  c.perceber('tiro_perto', 1); assert.ok(c.magoa > 0.3); assert.ok(c.distanciaSeguir() > d0 + 0.8); assert.equal(c.intencao(), 'desconfiado');
});
t('monstro: amizade dura mais que o resto e fica salva', () => {
  const arm = memoria(), c = new CerebroMonstro(arm); for (let i = 0; i < 3; i++) c.perceber('carinho', 1);
  const a0 = c.emo.afeto; for (let i = 0; i < 60; i++) c.atualizar(1);
  assert.ok(c.emo.afeto > a0 - 0.05 && c.emo.alegria < 0.6);
  c.salvar(); const d = new CerebroMonstro(arm); d.carregar(); assert.ok(d.memorias.some(m => m.id === 'carinho'));
  assert.equal(new CerebroMonstro(arm).cfg.chave, 'hryz_cerebro_monstro_v1');
});
console.log(`${ok} testes passaram`);
