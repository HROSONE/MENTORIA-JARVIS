// Menu do jogo: um botão só no canto. Junta o que antes ficava espalhado numa barra (câmera, clima, gráficos, som, IA, controles) e a Garagem.
// Os botões antigos são os mesmos elementos, mudados de lugar: os atalhos do teclado e o código que mexe neles continuam valendo.
const ROT = {
  'btn-sala': 'Trocar de fase', 'btn-campanha-menu': 'Campanha', 'btn-mapa-menu': 'Mapa', 'btn-ajuda': 'Controles',
  'btn-tela': 'Tela cheia', 'btn-qualidade': 'Gráficos', 'btn-economia': 'Ritmo', 'btn-noite': 'Dia e noite', 'btn-chuva': 'Chuva', 'btn-som': 'Som', 'btn-config-ia': 'Conversa por IA',
};
export class MenuJogo {
  /** g: { aoAbrir(), aoFechar(), mapa(), campanha(), garagem, musica, economia: { get, set }, hora: { texto(), mudar() }, aplicar() } */
  constructor(g) {
    this.g = g; this.aberto = false; const $ = id => document.getElementById(id), dir = $('hud-dir');
    const b = this.btn = document.createElement('button'); b.id = 'btn-menu'; b.type = 'button'; b.className = 'btn-hud'; b.title = 'Menu (Esc)'; b.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg><span>Menu</span>'; dir.appendChild(b); b.onclick = () => this.alternar();
    const cam = $('btn-cam'); cam.classList.remove('hud-sec'); cam.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M3 8.5A1.5 1.5 0 0 1 4.5 7H7l1.6-2.2h6.8L17 7h2.500A1.500 1.500 0 0 1 21 8.500v9A1.500 1.500 0 0 1 19.500 19h-15A1.500 1.500 0 0 1 3 17.500z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12.800" r="3.600" fill="none" stroke="currentColor" stroke-width="2"/></svg>';
    const m = this.el = document.createElement('div'); m.id = 'menu-jogo'; m.className = 'oculto';
    m.innerHTML = `<div class="me-caixa"><header><h2>Pausado</h2><nav><button type="button" data-aba="jogo" class="ativa">Jogo</button><button type="button" data-aba="garagem">Garagem</button></nav><button type="button" class="me-x" aria-label="Voltar ao jogo">Voltar ao jogo</button></header>
      <section data-sec="jogo"><div class="me-ir"><label>Ir para</label></div><div class="me-grade" data-g="1"></div><h4>Imagem e som</h4><div class="me-grade" data-g="2"></div><label class="me-vol">Música <input type="range" min="0" max="100" step="5"><output></output></label><small class="me-cred">Músicas de Kevin MacLeod (incompetech.com), licença CC BY 4.0</small></section>
      <section data-sec="garagem" class="oculto"></section></div>`; document.body.appendChild(m);
    const novo = (id, f) => { const e = document.createElement('button'); e.id = id; e.type = 'button'; e.className = 'btn-hud'; e.onclick = f; return e; };
    const g1 = m.querySelector('[data-g="1"]'), g2 = m.querySelector('[data-g="2"]');
    const add = (pai, e) => { e.classList.remove('hud-sec'); e.dataset.rot = ROT[e.id] || ''; pai.appendChild(e); };
    m.querySelector('.me-ir').appendChild($('select-teleporte'));
    [$('btn-sala'), novo('btn-campanha-menu', () => { this.fechar(); g.campanha(); }), novo('btn-mapa-menu', () => { this.fechar(); g.mapa(); }), $('btn-ajuda')].forEach(e => add(g1, e));
    [$('btn-tela'), $('btn-qualidade'), novo('btn-economia', () => { g.economia.set(!g.economia.get()); this.atualizar(); }), $('btn-noite'), $('btn-chuva'), $('btn-som'), $('btn-config-ia')].forEach(e => add(g2, e));
    $('btn-sala').innerHTML = 'Personagens'; $('btn-campanha-menu').textContent = 'Estrelas'; $('btn-mapa-menu').textContent = 'Abrir'; $('btn-ajuda').textContent = 'Ver'; $('btn-chuva').textContent = 'Chuva'; $('btn-tela').textContent = 'Horizontal';
    $('btn-hud-mais')?.remove();
    const vol = m.querySelector('input[type=range]'), out = m.querySelector('output'); const pv = () => { out.textContent = vol.value === '0' ? 'desligada' : `${vol.value}%`; }; vol.value = Math.round(g.musica.vol * 100); pv(); vol.oninput = () => { g.musica.definirVolume(vol.value / 100); pv(); };
    m.addEventListener('click', e => {
      if (e.target === m || e.target.closest('.me-x')) return this.fechar();
      const a = e.target.closest('[data-aba]'); if (a) return this.aba(a.dataset.aba);
      const it = e.target.closest('.ga-item'); if (it) { g.garagem.escolher(it.dataset.tipo, it.dataset.id); return this.aba('garagem'); }
      if (e.target.closest('#btn-sala, #btn-ajuda, #btn-config-ia')) this.fechar(); else if (e.target.closest('.btn-hud')) setTimeout(() => { this.atualizar(); g.aplicar(); }, 0);
    });
    $('select-teleporte').addEventListener('change', () => this.fechar());
    addEventListener('keydown', e => { if (!this.aberto) return; if (e.code === 'Escape') { e.preventDefault(); this.fechar(); } if (e.target.tagName !== 'INPUT') e.stopImmediatePropagation(); }, true);
  }
  aba(id) { this.el.querySelectorAll('[data-aba]').forEach(b => b.classList.toggle('ativa', b.dataset.aba === id)); this.el.querySelectorAll('[data-sec]').forEach(s => s.classList.toggle('oculto', s.dataset.sec !== id)); if (id === 'garagem') this.el.querySelector('[data-sec="garagem"]').innerHTML = this.g.garagem.html(); }
  atualizar() { document.getElementById('btn-economia').textContent = this.g.economia.get() ? '30 quadros (frio)' : '60 quadros'; document.getElementById('btn-noite').textContent = this.g.hora.texto(); const c = document.getElementById('btn-chuva'); c.textContent = c.classList.contains('ativo') ? 'Chovendo' : 'Sem chuva'; const s = document.getElementById('btn-som'); s.dataset.t = s.textContent.includes('🔇') ? 'Mudo' : 'Ligado'; const i = document.getElementById('btn-config-ia'); i.dataset.t = i.classList.contains('chave-ok') ? 'Pronta' : 'Configurar'; }
  alternar() { if (this.aberto) this.fechar(); else this.abrir(); }
  abrir() { if (this.aberto) return; this.aberto = true; this.atualizar(); this.aba('jogo'); this.el.classList.remove('oculto'); document.body.classList.add('menu-aberto'); this.g.aoAbrir(); }
  fechar() { if (!this.aberto) return; this.aberto = false; this.el.classList.add('oculto'); document.body.classList.remove('menu-aberto'); this.g.aoFechar(); }
}
