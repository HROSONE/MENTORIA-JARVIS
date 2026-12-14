// Painel de teste dos cérebros (só aparece com ?cerebro no endereço).
const NOMES = { confianca: 'Confiança', medo: 'Medo', raiva: 'Raiva', curiosidade: 'Curiosidade', cansaco: 'Cansaço', afeto: 'Afeto', fome: 'Fome', alegria: 'Alegria' };
const CORES = { confianca: '#22c55e', afeto: '#22c55e', medo: '#a78bfa', raiva: '#ef4444', curiosidade: '#38bdf8', alegria: '#38bdf8', cansaco: '#94a3b8', fome: '#eab308' };

export const painelLigado = () => { try { return new URLSearchParams(location.search).has('cerebro'); } catch { return false; } };

/** desenha (ou remove, com cerebro = null) o painel de um cérebro */
export function desenharPainel(id, titulo, cerebro, extra = '', pos = 'right:10px;top:84px') {
  let el = globalThis.document?.getElementById(id);
  if (!cerebro) { el?.remove(); return; }
  if (!el) { el = document.createElement('div'); el.id = id; el.style.cssText = `position:fixed;${pos};z-index:60;` + 'background:rgba(8,12,24,.82);color:#e2e8f0;font:12px/1.35 system-ui,sans-serif;padding:8px 10px;border-radius:10px;min-width:180px;pointer-events:none'; document.body.appendChild(el); }
  const barra = (nome, v, cor) => `<div style="display:flex;align-items:center;gap:6px;margin-top:3px"><span style="width:76px">${nome}</span><span style="flex:1;height:7px;background:#1e293b;border-radius:4px;overflow:hidden"><span style="display:block;height:100%;width:${Math.round(v * 100)}%;background:${cor}"></span></span><span style="width:26px;text-align:right">${Math.round(v * 100)}</span></div>`;
  el.innerHTML = `<b>${titulo}</b>` + cerebro.cfg.emocoes.map(e => barra(NOMES[e] || e, cerebro.emo[e], CORES[e] || '#cbd5e1')).join('') + barra('Mágoa', cerebro.magoa, '#f97316')
    + `<div style="margin-top:4px">Intenção: <b>${cerebro.intencao()}</b>${extra}</div>`
    + `<div style="opacity:.8">Lembra: ${cerebro.memorias.map(m => m.id).join(', ') || '—'}${cerebro.missoes ? ` · ${cerebro.missoes}ª vez` : ''}</div>`;
}
