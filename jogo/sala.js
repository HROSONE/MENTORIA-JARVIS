// Sala de entrada do Hryz City: o jogador escolhe personagem, veículo e local antes de começar.
// Na aba Mapas o fundo é a arte do mapa (sala_fundo.js); nas outras abas é o próprio mundo 3D, com a câmera girando
// em volta do personagem, ao lado do carro, no lugar escolhido. Só a interface mora aqui.
import { SalaFundo } from './sala_fundo.js';

const limpo = t => (t || '').replace(/^[^\p{L}\d]+/u, '');       // os cartões já têm imagem: tira o emoji do começo do nome

const ABAS = [
  { id: 'mapa', rotulo: 'Mapas', icone: '🗺️' },
  { id: 'pers', rotulo: 'Personagem', icone: '🧍' },
  { id: 'veic', rotulo: 'Veículo', icone: '🚗' },
  { id: 'local', rotulo: 'Local', icone: '📍' },
];

export class Sala {
  /**
   * opcoes: { pers: [{ id, nome, desc, img, icone }], veic: [...], local: [...] }
   * escolha: { pers, veic, local } (ids); ganchos: { aoMudar(escolha, campo), aoJogar(escolha), aoRever() }
   */
  constructor(opcoes, escolha, ganchos) {
    this.op = opcoes; this.escolha = { ...escolha }; this.g = ganchos; this.aba = 'mapa';
    this.el = document.getElementById('sala');
    this.elAbas = document.getElementById('sala-abas');
    this.elGrade = document.getElementById('sala-grade');
    this.elResumo = document.getElementById('sala-resumo');
    this.elJogar = document.getElementById('sala-jogar');
    this.fundo = new SalaFundo(this.el); { const d = document.createElement('div'); d.id = 'sala-dica'; d.textContent = 'Arraste para girar'; this.el.appendChild(d); }
    this.elGrade.addEventListener('wheel', e => { if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) { e.preventDefault(); this.elGrade.scrollLeft += e.deltaY; } }, { passive: false });
    this.elAbas.innerHTML = ABAS.map(a => `<button data-aba="${a.id}"><span>${a.icone}</span> ${a.rotulo}</button>`).join('');
    this.elAbas.addEventListener('click', e => { const b = e.target.closest('button[data-aba]'); if (b) this.mostrarAba(b.dataset.aba); });
    this.elGrade.addEventListener('click', e => {
      const c = e.target.closest('.sala-cartao'); if (!c) return;
      this.escolher(this.aba, c.dataset.id);
    });
    this.elJogar.addEventListener('click', () => this.g.aoJogar?.({ ...this.escolha }));
    document.getElementById('sala-rever').addEventListener('click', () => this.g.aoRever?.());
    document.getElementById('sala-tela').addEventListener('click', () => document.getElementById('btn-tela').click());   // mesmo botão Horizontal do jogo
    this._tecla = e => {
      if (!this.aberta) return;
      const ae = document.activeElement;
      if ((ae && ['INPUT', 'TEXTAREA', 'SELECT'].includes(ae.tagName)) || !document.getElementById('modal-config-ia')?.classList.contains('oculto')) return;
      if (e.code === 'Enter' || e.code === 'NumpadEnter') { e.preventDefault(); e.stopImmediatePropagation(); this.elJogar.click(); }
      else if (e.code === 'Tab') { e.preventDefault(); e.stopImmediatePropagation(); const i = ABAS.findIndex(a => a.id === this.aba); this.mostrarAba(ABAS[(i + (e.shiftKey ? ABAS.length - 1 : 1)) % ABAS.length].id); }
      else if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'KeyA', 'KeyD', 'KeyW', 'KeyS'].includes(e.code)) {
        e.preventDefault(); e.stopImmediatePropagation();
        const lista = this.op[this.aba], i = lista.findIndex(o => o.id === this.escolha[this.aba]);
        const passo = ['ArrowLeft', 'ArrowUp', 'KeyA', 'KeyW'].includes(e.code) ? -1 : 1;
        this.escolher(this.aba, lista[(i + passo + lista.length) % lista.length].id);
      } else e.stopImmediatePropagation();   // nenhuma outra tecla do jogo vale na sala
    };
    this.aberta = false;
  }

  abrir() {
    this.aberta = true;
    this.el.classList.remove('oculto');
    document.body.classList.add('em-cine', 'na-sala');
    addEventListener('keydown', this._tecla, true);
    this.mostrarAba(this.aba);
    this._resumo();
  }

  fechar() {
    this.aberta = false;
    this.el.classList.add('oculto'); this.fundo.esconder();
    document.body.classList.remove('em-cine', 'na-sala');
    removeEventListener('keydown', this._tecla, true);
  }

  mostrarAba(id) {
    this.aba = id;
    for (const b of this.elAbas.children) b.classList.toggle('ativa', b.dataset.aba === id);
    const atual = this.escolha[id];
    const lista = this._opcoesFiltradas(id);
    this.el.dataset.aba = id;
    this.elGrade.innerHTML = lista.map((o, i) => `
      <button class="sala-cartao${o.id === atual ? ' ativo' : ''}" data-id="${o.id}" style="--i:${Math.min(i, 9)}${o.cor ? `;--cor:${o.cor}` : ''}">
        <div class="sala-img">${o.img || o.id === 'nenhum' ? `<img src="${o.img || this._persAtual().img}" alt="" ${i > 7 ? 'loading="lazy"' : ''} onerror="this.remove()">` : ''}<span class="sala-icone">${o.icone || ''}</span></div>
        <div class="sala-rotulo"><div class="sala-nome">${limpo(o.nome)}</div>${id === 'pers' ? this._estrelas(o, 'sala-est') : (id === 'mapa' && o.fase ? this._estrelas({ id: o.fase }, 'sala-est') : '')}</div>
      </button>`).join('');
    this.elGrade.scrollLeft = 0; this._centralizar('auto');
    this._ambiente(); this._resumo();
  }

  _centralizar(behavior = 'smooth') { const c = this.elGrade.querySelector('.ativo'); if (c) this.elGrade.scrollTo({ left: c.offsetLeft - (this.elGrade.clientWidth - c.offsetWidth) / 2, behavior }); }

  /** arte em tela cheia do que está escolhido na aba; a pé, a do personagem; sem arte, aparece o mundo 3D */
  _ambiente() {
    const mapa = l => this.op.mapa.find(o => o.local === l), aPe = this.aba === 'veic' && this.escolha.veic === 'nenhum', atual = aPe ? this._persAtual() : this.op[this.aba].find(o => o.id === this.escolha[this.aba]);
    const o = atual || (this.aba === 'mapa' ? (mapa(this.escolha.local) || this.op.mapa[0]) : null), clima = this.aba === 'mapa' ? o?.id : mapa(this.escolha.local)?.id;
    this.el.style.setProperty('--cor', (this.aba === 'mapa' ? o : mapa(this.escolha.local))?.cor || '#38bdf8');
    this.el.dataset.arte = o?.fundo?.match(/\/(pers|veic|local)-/)?.[1] || 'mapa';      // retrato (pers, veic, local) mostra a arte inteira; mapa preenche a tela
    this.el.style.setProperty('--pos', o?.pos || this.op.mapa.find(m => m.fundo === o?.fundo)?.pos || '');
    const em3D = this.aberta && !!this.g.em3D?.(this.escolha, this.aba); this.el.classList.toggle('em-3d', em3D);      // personagem e veículo: o modelo de verdade rodando no palco
    if (em3D) this.fundo.esconder(); else if (o?.fundo && this.aberta) this.fundo.mostrar(o.fundo, o.fundo, o.img, clima || 'cidade'); else this.fundo.esconder();
  }

  ambiente() { if (this.aberta) this._ambiente(); }

  /** a arte cobre tudo: o jogo não precisa desenhar o 3D */
  get cobre() { return this.aberta && this.fundo.cobre; }

  /** estrelas da fase do personagem (vêm da campanha) */
  _estrelas(o, cls) { const n = this.g.estrelas?.(o.id); return n == null ? '' : `<div class="${cls}" aria-label="${n} de 3 estrelas">${[0, 1, 2].map(i => `<i class="${i < n ? 'on' : ''}">★</i>`).join('')}</div>`; }

  _mapaAtual() { return this.op.mapa?.find(o => o.id === this.escolha.mapa) || null; }

  _persAtual() {
    return this.op.pers.find(o => o.id === this.escolha.pers) || this.op.pers[0];
  }

  _opcoesFiltradas(campo) {
    const p = this._persAtual();
    if (campo === 'local') {
      if (p?.id === 'astronauta') {
        // Campanha em ordem: Terra (foguete) → Lua → Marte
        const ordem = ['foguete', 'lua', 'marte'];
        return this.op.local.filter(o => ordem.includes(o.id)).sort((a, b) => ordem.indexOf(a.id) - ordem.indexOf(b.id));
      }
      if (p?.apenasLua) return this.op.local.filter(o => o.id === 'lua');
      return this.op.local.filter(o => o.id !== 'lua' && o.id !== 'marte');
    }
    if (campo === 'veic') {
      if (p && p.permiteVeic === false) return this.op.veic.filter(o => o.id === 'nenhum');
      return this.op.veic.filter(o => !o.apenasMarte);
    }
    return this.op[campo];
  }

  escolher(campo, id) {
    const lista = this._opcoesFiltradas(campo);
    if (!lista.some(o => o.id === id)) return;
    const mudou = this.escolha[campo] !== id;
    this.escolha[campo] = id;
    if (campo === 'mapa') {                                    // o mapa já traz personagem e lugar; dá para trocar depois nas outras abas
      const m = this._mapaAtual(), antes = { ...this.escolha };
      if (m.pers && !(m.aceita || []).includes(this.escolha.pers)) { this.escolha.pers = m.pers; this.escolha.veic = this._persAtual()?.permiteVeic === false ? 'nenhum' : (this._persAtual()?.veicPadrao || 'nenhum'); }
      if (m.local) this.escolha.local = m.local;
      for (const c of this.elGrade.children) c.classList.toggle('ativo', c.dataset.id === id);
      this._centralizar(); this._ambiente(); this._resumo();
      if (!m.especial && (antes.pers !== this.escolha.pers || antes.local !== this.escolha.local)) this.g.aoMudar?.({ ...this.escolha }, antes.pers !== this.escolha.pers ? 'pers' : 'local');
      return;
    }
    this.escolha.mapa = null;
    if (campo === 'pers') {
      const p = this._persAtual();
      if (p?.localPadrao && this._opcoesFiltradas('local').some(o => o.id === p.localPadrao)) {
        this.escolha.local = p.localPadrao;
      } else if (p?.apenasLua) {
        this.escolha.local = 'lua';
      } else if (this.escolha.local === 'lua' || this.escolha.local === 'marte') {
        this.escolha.local = 'delegacia';
      }
      if (p?.permiteVeic === false) this.escolha.veic = 'nenhum';
      else if (p?.veicPadrao && this.op.veic.some(o => o.id === p.veicPadrao)) this.escolha.veic = p.veicPadrao;
    }
    if (!mudou && campo !== 'pers') return;
    for (const c of this.elGrade.children) c.classList.toggle('ativo', c.dataset.id === id);
    this._centralizar();
    this._ambiente();
    this._resumo();
    this.g.aoMudar?.({ ...this.escolha }, campo);
  }

  _resumo() {
    const nome = c => limpo(this.op[c].find(o => o.id === this.escolha[c])?.nome), p = this._persAtual(), mp = this._mapaAtual();
    const v = this.escolha.veic !== 'nenhum' ? nome('veic') : '', quem = `<div class="sr-onde"><b>${nome('pers')}</b><span>${nome('local')}</span>${v ? `<span>${v}</span>` : ''}</div>`;
    const lista = f => { const cr = this.g.criterios?.(f) || []; return cr.length ? `<ul>${cr.map(c => `<li class="${c.ok ? 'ok' : ''}">${c.texto}</li>`).join('')}</ul>` : ''; };
    const bloco = (t, sub, f, desc, tags = []) => `<div class="sr-fase">${t}</div>${sub ? `<div class="sr-sub">${sub}</div>` : ''}${f ? this._estrelas({ id: f }, 'sr-est') : ''}${tags.length ? `<div class="sr-tags">${tags.map(x => `<span>${x}</span>`).join('')}</div>` : ''}<p>${desc || ''}</p>${lista(f)}`;
    const fase = limpo(p?.fase);
    this.elResumo.innerHTML = this.aba === 'mapa' && mp ? bloco(mp.nome, '', mp.fase, mp.desc, mp.tags) + (mp.especial ? '' : quem)
      : this.aba === 'veic' ? bloco(v || 'A pé', '', null, v ? 'Você começa ao volante. Dá para trocar de veículo na cidade a qualquer hora.' : 'Você começa andando e pega qualquer veículo pelo caminho.') + quem
      : this.aba === 'local' ? bloco(nome('local'), '', null, this.op.local.find(o => o.id === this.escolha.local)?.desc) + quem
      : bloco(nome('pers'), fase, p?.id, p?.desc) + quem;
    this.elResumo.classList.remove('entra'); void this.elResumo.offsetWidth; this.elResumo.classList.add('entra');
  }

  ocupado(sim) { this.elJogar.disabled = !!sim; this.elJogar.textContent = sim ? 'Carregando…' : 'JOGAR'; }
}
