// Música de fundo do Hryz City: baixinha, uma faixa por clima, com troca suave. Só baixa a faixa quando ela vai tocar.
// Faixas de Kevin MacLeod (incompetech.com), licença CC BY 4.0: o crédito fica no menu do jogo e em sons/musica/CREDITOS.md.
export const FAIXAS = { cidade: 'Broken Reality', corrida: 'Voltaic', chefe: 'Volatile Reaction', tensao: 'Drums of the Deep' };
const GANHO = { mare_irmaos: 2.4, mare_perda: 2.6, mare_azul: 2, mare_abismo: 3, mare_encontro: 2.6, mare_correnteza: 2.4, mare_silencio: 2.8, mare_volta: 2.4 };   // trilha original da Maré Viva (biblioteca3d/sons/orquestra): conta a história, então toca mais presente
const CHAVE = 'hryz_musica_v1', TETO = 0.3;          // volume 100% no menu = 30% do arquivo: a música nunca cobre a voz nem os efeitos

export class Musica {
  constructor(armazem) {
    this.a = armazem; this.vol = 0.35; this.liberada = false; this.clima = null; this.el = {}; this.k = {};
    try { const v = parseFloat(armazem?.getItem(CHAVE)); if (Number.isFinite(v)) this.vol = Math.max(0, Math.min(1, v)); } catch (_) { /* padrão */ }
    const lib = () => { this.liberada = true; }; addEventListener('pointerdown', lib, { once: true }); addEventListener('keydown', lib, { once: true });   // o navegador só deixa tocar depois de um toque
    document.addEventListener('visibilitychange', () => { if (document.hidden) for (const e of Object.values(this.el)) e.pause(); });
  }
  definirVolume(v) { this.vol = Math.max(0, Math.min(1, v)); try { this.a?.setItem(CHAVE, String(this.vol)); } catch (_) { /* fica só nesta partida */ } }
  _faixa(id) { if (!this.el[id]) { const e = new Audio(`./jogo/sons/musica/${id}.m4a`); e.loop = true; e.preload = 'auto'; e.volume = 0; this.el[id] = e; this.k[id] = 0; } return this.el[id]; }
  /** um quadro: clima desejado (ou null), mudo e se alguém está falando (a música abaixa) */
  atualizar(dt, clima, mudo, conversa) {
    if (!this.liberada) return; const on = !mudo && this.vol > 0.01 && !document.hidden; this.clima = clima; if (on && clima) this._faixa(clima);
    const cheio = this.vol * TETO * (conversa ? 0.3 : 1);
    for (const id of Object.keys(this.el)) {
      const e = this.el[id], alvo = on && id === clima ? Math.min(1, cheio * (GANHO[id] || 1)) : 0, passo = dt * (alvo > this.k[id] ? 0.12 : 0.22); const d = alvo - this.k[id];
      this.k[id] = Math.abs(d) < passo ? alvo : this.k[id] + Math.sign(d) * passo; e.volume = this.k[id];
      if (this.k[id] > 0 && e.paused) e.play().catch(() => {}); else if (this.k[id] <= 0 && !e.paused) e.pause();
    }
  }
}
