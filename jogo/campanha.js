// Campanha do Hryz City: estrelas (0 a 3) e recordes de cada fase, salvos no aparelho, e as duas telas:
//  - a Campanha (abre pela sala: todas as fases, estrelas, recorde e o que vale cada estrela, com "Jogar");
//  - o Resultado (aparece quando uma fase termina: estrelas da partida, critérios cumpridos, tempo e recorde).
// A parte de dados (ArmazemCampanha) não usa DOM e é testada no Node.
// (sem import de Three.js aqui: a parte de dados roda no Node)

/** fase do bombeiro: tempo para a 3ª estrela e o que vale cada estrela (usados também por bombeiro.js) */
export const TEMPO_OURO_BOMBEIRO = 7 * 60;
export const ESTRELAS_BOMBEIRO = [
  'Apagou os 3 incêndios e salvou a Dona Cida',
  'Nenhum local passou de 50% de dano',
  `Sem água no fogo elétrico e em menos de ${TEMPO_OURO_BOMBEIRO / 60} minutos`,
];

export const CHAVE_CAMPANHA = 'hryz_campanha_v1';

const minTxt = s => `${Math.round(s / 60)} min`;
/** fases da campanha, na ordem da tela. tempos: { prata, ouro } em segundos para as fases que só têm "terminar" */
export const FASES_CAMPANHA = [
  { id: 'bombeiro', pers: 'bombeiro', icone: '🚒', titulo: 'Emergência em Hryz', desc: 'Três chamados: caçamba, transformador e um mercadinho com uma pessoa presa.', criterios: ESTRELAS_BOMBEIRO },
  { id: 'policial', pers: 'policial', icone: '🚔', titulo: 'Resgate na Rotatória', desc: 'Um assaltante fez uma refém. Convença-o ou use a sniper.', criterios: ['Salvar a refém', 'Convencer o bandido, sem disparar', 'Convencer sem ameaçar, xingar nem atirar perto'] },
  { id: 'astronauta', pers: 'astronauta', icone: '🚀', titulo: 'Rumo a Marte', desc: 'Terra, Lua e Marte: terraforme o planeta e descubra o portão antigo.', criterios: ['Pousar em Marte', 'Terraformar Marte 100%', 'Voltar do lado escuro da Lua com o Musgão'] },
  { id: 'heroi', pers: 'kael', icone: '🦖', titulo: 'O Rei da Selva', desc: 'Luta contra o T. rex em 3 etapas: desvie, canse e ataque o ponto fraco.', novo: true, criterios: ['Vencer o Rei da Selva', 'Levar no máximo 4 golpes', 'Vencer em menos de 3 minutos'] },
  { id: 'velocista', pers: 'ciber_heroi', icone: '⚡', titulo: 'Grande Prêmio Supersônico', desc: 'Três provas na rodovia contra três rivais e o fantasma do seu recorde.', novo: true, criterios: ['Terminar as 3 provas', 'Vencer pelo menos 2 provas', 'Vencer as 3 provas'] },
  { id: 'operador', pers: 'operador', icone: '🏗️', titulo: 'HRYZ TOWER', desc: 'Cave, compacte e empilhe os andares. A torre fica na cidade.', novo: true, criterios: ['Erguer a HRYZ TOWER', 'Precisão de 80% ou mais nos andares', 'Terminar em menos de 6 minutos'] },
  { id: 'explorador', pers: 'jovem_a', icone: '🔎', titulo: 'Caçadores de Curiosidades', desc: 'Doze descobertas de ciência escondidas pela cidade. O radar esquenta perto delas.', novo: true, criterios: ['Encontrar 4 descobertas', 'Encontrar 8 descobertas', 'Completar o álbum com as 12'] },
  { id: 'pista', pers: 'pista', icone: '🏁', titulo: 'Autódromo HRYZ', desc: 'Protótipo de corrida em pistas com looping, saltos e parafuso.', novo: true, criterios: ['Vencer no Circuito da Praia', 'Vencer no Cânion Radical', 'Vencer no Anel de Órbita'] },
  { id: 'arena', pers: 'arena', icone: '⚔️', titulo: 'Arena HRYZ', desc: 'Heróis contra heróis em três caminhos: derrube as torres e o núcleo vermelho.', novo: true, criterios: ['Vencer uma partida', 'Vencer com 5 ou mais abates e ajudas', 'Vencer adversários no Difícil'] },
  { id: 'mare', pers: 'mare', icone: '🐠', titulo: 'Maré Viva', desc: 'Dois irmãos, um navio e um recife em silêncio.', novo: true, criterios: ['Terminar o capítulo do Cravo', 'Terminar o capítulo da Anil', 'Completar 5 lugares sem nenhum susto'] },
  { id: 'formigas', pers: 'formigas', icone: '🐜', titulo: 'Vida de Formiga', desc: 'Seis espécies, 24 missões, um quintal do tamanho de um mundo.', novo: true, criterios: ['Completar as 4 missões de uma formiga', 'Completar 3 espécies', 'Completar as 6 espécies'] },
  { id: 'cao', pers: 'caramelo', icone: '🐾', titulo: 'Vida de Cachorro', desc: 'Faro, matilha, a Luna e os filhotes.', livre: true },
];
for (const f of FASES_CAMPANHA) if (f.tempos && !f.criterios) f.criterios = ['Concluir a fase', `Concluir em menos de ${minTxt(f.tempos.prata)}`, `Concluir em menos de ${minTxt(f.tempos.ouro)}`];

/** fase da campanha a partir do id da fase em fases.js (velocista, heroi…) ou do personagem */
export function faseCampanha(id) { return FASES_CAMPANHA.find(f => f.id === id || f.pers === id) || null; }

/** estrelas das fases que só contam o tempo */
export function criteriosPorTempo(fase, tempo) {
  const t = fase.tempos; if (!t) return [true, false, false];
  return [true, tempo <= t.prata, tempo <= t.ouro];
}

export class ArmazemCampanha {
  constructor(armazem = null) { this.armazem = armazem; this.dados = { fases: {} }; this.carregar(); }
  carregar() {
    try { const d = JSON.parse(this.armazem?.getItem(CHAVE_CAMPANHA) || 'null'); if (d && d.fases) this.dados = d; } catch (_) { /* começa vazio */ }
    return this;
  }
  salvar() { try { this.armazem?.setItem(CHAVE_CAMPANHA, JSON.stringify(this.dados)); } catch (_) { /* sem armazenamento: fica só nesta partida */ } }
  fase(id) { return this.dados.fases[id] || { estrelas: 0, crit: [false, false, false], melhorTempo: null, vezes: 0 }; }
  /**
   * registra uma partida. criterios: [bool, bool, bool]; tempo em segundos (opcional).
   * devolve { estrelas, antes, novoRecorde, melhorTempo }
   */
  registrar(id, criterios, tempo = null) {
    const f = this.fase(id), estrelas = criterios.filter(Boolean).length, antes = f.estrelas;
    const novoRecorde = tempo != null && criterios[0] && (f.melhorTempo == null || tempo < f.melhorTempo);
    this.dados.fases[id] = {
      estrelas: Math.max(f.estrelas, estrelas),
      crit: [0, 1, 2].map(i => !!(f.crit?.[i] || criterios[i])),
      melhorTempo: novoRecorde ? Math.round(tempo) : f.melhorTempo,
      vezes: (f.vezes || 0) + 1,
      data: new Date().toISOString().slice(0, 10),
    };
    this.salvar();
    return { estrelas, antes, novoRecorde, melhorTempo: this.dados.fases[id].melhorTempo };
  }
  /** marca um critério (fases longas, como a do astronauta, que ganham estrelas por etapa). Devolve true se for novo. */
  marcar(id, i) {
    const f = this.fase(id); if (f.crit?.[i]) return false;
    const crit = [0, 1, 2].map(k => !!(f.crit?.[k] || k === i));
    this.dados.fases[id] = { ...f, crit, estrelas: Math.max(f.estrelas, crit.filter(Boolean).length), data: new Date().toISOString().slice(0, 10) };
    this.salvar(); return true;
  }
  total() { return FASES_CAMPANHA.filter(f => !f.livre).reduce((s, f) => s + this.fase(f.id).estrelas, 0); }
  maximo() { return FASES_CAMPANHA.filter(f => !f.livre).length * 3; }
}

// ----------------------------------------------------------------------------------------------- telas
const tempoTxt = s => s == null ? '—' : `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const estrelasHtml = (n, cls = '') => [0, 1, 2].map(i => `<span class="cp-est${i < n ? ' on' : ''} ${cls}" style="--i:${i}">★</span>`).join('');

const CSS = `
#cp-modal{position:fixed;inset:0;z-index:90;display:grid;place-items:center;padding:max(12px,env(safe-area-inset-top)) 12px max(12px,env(safe-area-inset-bottom));background:rgba(2,8,20,.62);backdrop-filter:blur(6px);font-family:system-ui,sans-serif;color:#e0f2fe}
#cp-modal.oculto{display:none}
.cp-caixa{width:min(980px,100%);max-height:100%;display:flex;flex-direction:column;border-radius:18px;background:linear-gradient(160deg,rgba(12,32,58,.97),rgba(6,16,32,.97));border:1px solid rgba(125,211,252,.35);box-shadow:0 20px 60px rgba(0,0,0,.5);overflow:hidden}
.cp-topo{display:flex;align-items:center;gap:12px;padding:14px 18px;border-bottom:1px solid rgba(125,211,252,.18)}
.cp-topo h2{margin:0;font-size:20px;font-weight:900;letter-spacing:.3px;color:#fff;flex:1}
.cp-total{font-weight:800;color:#facc15;font-size:15px;white-space:nowrap}
.cp-x{border:0;background:rgba(255,255,255,.08);color:#e0f2fe;width:36px;height:36px;border-radius:10px;font-size:18px;cursor:pointer}
.cp-grade{padding:14px;overflow-y:auto;display:grid;grid-auto-rows:max-content;align-content:start;min-height:0;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.cp-card{display:flex;flex-direction:column;border-radius:14px;background:rgba(255,255,255,.05);border:1px solid rgba(125,211,252,.18);overflow:hidden}
.cp-img{position:relative;aspect-ratio:16/9;background:radial-gradient(circle at 50% 40%,#1e3a5f,#0b1628);display:grid;place-items:center;font-size:42px}
.cp-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cp-img img+span{display:none}
.cp-novo{position:absolute;top:8px;left:8px;background:#38bdf8;color:#03263a;font-weight:900;font-size:11px;padding:3px 8px;border-radius:999px}
.cp-corpo{padding:10px 12px 12px;display:flex;flex-direction:column;gap:6px;flex:1}
.cp-nome{font-weight:900;font-size:15px;color:#fff}
.cp-desc{font-size:12px;color:#94a3b8;line-height:1.3}
.cp-linha{display:flex;align-items:center;justify-content:space-between;gap:8px}
.cp-est{font-size:22px;color:rgba(255,255,255,.16);line-height:1}
.cp-est.on{color:#facc15;text-shadow:0 0 10px rgba(250,204,21,.45)}
.cp-rec{font-size:12px;color:#bae6fd}
.cp-crit{list-style:none;margin:2px 0 0;padding:0;font-size:11.5px;color:#cbd5e1;display:flex;flex-direction:column;gap:2px}
.cp-crit li::before{content:'☆ ';color:#64748b}
.cp-crit li.ok::before{content:'★ ';color:#facc15}
.cp-jogar{margin-top:auto;border:0;border-radius:10px;padding:10px;font-weight:900;font-size:14px;cursor:pointer;background:linear-gradient(90deg,#38bdf8,#0ea5e9);color:#03263a}
.cp-livre{font-size:12px;color:#86efac}
.cp-res .cp-caixa{width:min(440px,100%)}
.cp-res-corpo{padding:18px 20px 20px;display:flex;flex-direction:column;align-items:center;gap:12px;text-align:center}
.cp-res-est{display:flex;gap:10px}
.cp-res-est .cp-est{font-size:54px;animation:cpPop .45s cubic-bezier(.2,1.6,.4,1) both;animation-delay:calc(.25s + var(--i) * .3s)}
@keyframes cpPop{from{transform:scale(0) rotate(-40deg);opacity:0}to{transform:none;opacity:1}}
.cp-res-crit{list-style:none;margin:0;padding:0;text-align:left;font-size:13.5px;display:flex;flex-direction:column;gap:6px;width:100%}
.cp-res-crit li{padding:7px 10px;border-radius:9px;background:rgba(255,255,255,.05)}
.cp-res-crit li.ok{background:rgba(250,204,21,.1);color:#fef9c3}
.cp-res-tempo{font-size:14px;color:#bae6fd}
.cp-res-botoes{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;width:100%}
.cp-res-botoes button{flex:1;min-width:120px;border:1px solid rgba(125,211,252,.35);border-radius:10px;padding:11px;font-weight:800;font-size:14px;cursor:pointer;background:rgba(255,255,255,.06);color:#e0f2fe}
.cp-res-botoes button.pri{background:linear-gradient(90deg,#38bdf8,#0ea5e9);color:#03263a;border:0}
@media (max-width:560px){.cp-grade{grid-template-columns:1fr 1fr;gap:8px;padding:10px}.cp-desc,.cp-crit{display:none}.cp-topo h2{font-size:17px}.cp-est{font-size:18px}}
`;

export class TelaCampanha {
  /** ganchos: { aoJogar(persId), img(persId) } */
  constructor(armazem, ganchos = {}) {
    this.dados = armazem; this.g = ganchos;
    if (!document.getElementById('css-campanha')) { const st = document.createElement('style'); st.id = 'css-campanha'; st.textContent = CSS; document.head.appendChild(st); }
    this.el = document.createElement('div'); this.el.id = 'cp-modal'; this.el.className = 'oculto'; document.body.appendChild(this.el);
    this.el.addEventListener('click', e => { if (e.target === this.el) this.fechar(); });
    this._tecla = e => { if (!this.aberta) return; if (e.code === 'Escape') { e.preventDefault(); this.fechar(); } e.stopImmediatePropagation(); };
    this.aberta = false;
  }
  _abrir(html, res = false) {
    this.el.innerHTML = html; this.el.classList.toggle('cp-res', res); this.el.classList.remove('oculto');
    if (!this.aberta) addEventListener('keydown', this._tecla, true);
    this.aberta = true;
  }
  fechar() {
    this.el.classList.add('oculto'); this.aberta = false; removeEventListener('keydown', this._tecla, true);
    const f = this._aoFechar; this._aoFechar = null; f?.();
  }

  abrir() {
    const d = this.dados;
    const cards = FASES_CAMPANHA.map(f => {
      const r = d.fase(f.id), img = this.g.img?.(f.pers);
      const crit = f.livre ? '' : `<ul class="cp-crit">${f.criterios.map((c, i) => `<li class="${r.crit?.[i] ? 'ok' : ''}">${c}</li>`).join('')}</ul>`;
      return `<div class="cp-card"><div class="cp-img">${img ? `<img src="${img}" alt="" loading="lazy" onerror="this.remove()">` : ''}<span>${f.icone}</span>${f.novo ? '<b class="cp-novo">NOVA</b>' : ''}</div>
        <div class="cp-corpo"><div class="cp-nome">${f.icone} ${f.titulo}</div><div class="cp-desc">${f.desc}</div>
        ${f.livre ? '<div class="cp-livre">Modo livre (sem estrelas, por enquanto)</div>' : `<div class="cp-linha"><span>${estrelasHtml(r.estrelas)}</span><span class="cp-rec">${r.melhorTempo != null ? `⏱ ${tempoTxt(r.melhorTempo)}` : (r.vezes ? '' : 'Nunca jogada')}</span></div>${crit}`}
        <button class="cp-jogar" data-pers="${f.pers}">Jogar ▶</button></div></div>`;
    }).join('');
    this._abrir(`<div class="cp-caixa"><div class="cp-topo"><h2>🗺️ Campanha Hryz</h2><span class="cp-total">★ ${d.total()} / ${d.maximo()}</span><button class="cp-x" title="Fechar (Esc)">✕</button></div><div class="cp-grade">${cards}</div></div>`);
    this.el.querySelector('.cp-x').onclick = () => this.fechar();
    for (const b of this.el.querySelectorAll('.cp-jogar')) b.onclick = () => { this.fechar(); this.g.aoJogar?.(b.dataset.pers); };
  }

  /** r: { id, estrelas, criterios:[{texto, ok}], tempo, novoRecorde, melhorTempo }; botoes: { deNovo, continuar } */
  resultado(r, botoes = {}) {
    const f = faseCampanha(r.id) || { titulo: 'Fase', icone: '🏆' };
    const frase = ['Fase concluída!', 'Bom trabalho!', 'Excelente!', 'Perfeito!'][r.estrelas] || 'Fase concluída!';
    this._abrir(`<div class="cp-caixa"><div class="cp-topo"><h2>${f.icone} ${f.titulo}</h2><button class="cp-x" title="Fechar">✕</button></div>
      <div class="cp-res-corpo"><div class="cp-res-est">${estrelasHtml(r.estrelas)}</div><div style="font-weight:900;font-size:20px;color:#fff">${frase}</div>
      <ul class="cp-res-crit">${r.criterios.map(c => `<li class="${c.ok ? 'ok' : ''}">${c.ok ? '★' : '☆'} ${c.texto}</li>`).join('')}</ul>
      ${r.tempo != null ? `<div class="cp-res-tempo">⏱ ${tempoTxt(r.tempo)}${r.novoRecorde ? ' · <b style="color:#facc15">novo recorde!</b>' : (r.melhorTempo != null ? ` · recorde ${tempoTxt(r.melhorTempo)}` : '')}</div>` : ''}
      <div class="cp-res-botoes">${botoes.deNovo ? '<button class="cp-b-denovo">↻ Jogar de novo</button>' : ''}<button class="cp-b-camp">🗺️ Campanha</button><button class="pri cp-b-cont">Continuar ▶</button></div></div></div>`, true);
    const fecharE = fn => () => { this._aoFechar = null; this.fechar(); fn?.(); };
    this._aoFechar = botoes.continuar || null;
    this.el.querySelector('.cp-x').onclick = () => this.fechar();
    this.el.querySelector('.cp-b-cont').onclick = () => this.fechar();
    this.el.querySelector('.cp-b-camp').onclick = fecharE(() => { botoes.continuar?.(); this.abrir(); });
    const dn = this.el.querySelector('.cp-b-denovo'); if (dn) dn.onclick = fecharE(botoes.deNovo);
  }
}
