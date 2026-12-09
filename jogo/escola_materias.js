// Sistema das Demais Matérias da Escola Hryz (Biologia, História e Filosofia):
// - Debates livres com Profa. Beatriz (Biologia), Prof. Eduardo (História) e Profa. Sofia (Filosofia)
// - Desafios escritos na folha (#modal-desafio-escola) avaliados via Gemini 2.5 Flash ou rubrica local
// - Atualiza a coluna direita da lousa 3D com ✅ e premia +200 pts por matéria aprovada

import { ConfigIA } from './ia_live.js';

const STORAGE_MATERIAS = 'hryz_escola_materias_v1';

function normTxt(s = '') {
  return String(s)
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9\/\-\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export const MATERIAS_ESCOLA = {
  biologia: {
    id: 'biologia',
    npcId: 'prof_biologia',
    nome: 'Biologia',
    icone: '🧬',
    corBadge: 'bio',
    professor: 'Profa. Beatriz Nogueira',
    pontos: 200,
    tema: 'DNA, Células e Sistema Imune',
    subtitulo: '2 questões dissertativas (média ≥ 6,0 · vale +200 pts)',
    abertura: 'Olá! Aqui na aula de Biologia exploramos DNA, mitocôndrias e como nossas células se defendem. Quer tirar dúvidas antes de responder o desafio?',
    questoes: [
      {
        id: 'q1',
        peso: 5.0,
        enunciado: 'Qual organela produz energia (ATP) através da respiração celular e quais pares de bases formam a dupla hélice do DNA (A-T / C-G)?',
        placeholder: 'Explique a organela do ATP e o pareamento das bases do DNA…',
        gabarito: 'A mitocôndria produz energia na forma de ATP durante a respiração celular. No DNA, a Adenina pareia com Timina (A-T) e a Citosina com Guanina (C-G).',
        gruposRubrica: [
          ['mitocondria', 'mitocondrias'],
          ['atp', 'energia', 'respiracao celular'],
          ['adenina', 'timina', 'a-t', 'a t', 'citosina', 'guanina', 'c-g', 'c g'],
        ],
      },
      {
        id: 'q2',
        peso: 5.0,
        enunciado: 'Como uma vacina protege o organismo contra vírus ou bactérias sem causar a doença grave? Explique o papel dos anticorpos e da memória imunológica.',
        placeholder: 'Explique como o sistema imune cria memória após a vacina…',
        gabarito: 'A vacina apresenta antígenos enfraquecidos/fragmentos ao sistema imune, estimulando anticorpos e células de memória (linfócitos) que respondem rápido numa infecção real.',
        gruposRubrica: [
          ['anticorpo', 'anticorpos', 'defesa', 'imune'],
          ['memoria', 'linfocito', 'linfocitos', 'celulas de memoria'],
          ['antigeno', 'fragmento', 'enfraquecid', 'treina', 'prepara', 'virus'],
        ],
      },
    ],
  },

  historia: {
    id: 'historia',
    npcId: 'prof_historia',
    nome: 'História',
    icone: '🏛️',
    corBadge: 'hist',
    professor: 'Prof. Eduardo Tavares',
    pontos: 200,
    tema: 'Prensa de Gutenberg e Revolução Científica',
    subtitulo: '2 questões dissertativas (média ≥ 6,0 · vale +200 pts)',
    abertura: 'Seja bem-vindo à aula de História! Hoje conectamos a invenção da imprensa à Revolução Científica que mudou o mundo. Pode perguntar o que quiser!',
    questoes: [
      {
        id: 'q1',
        peso: 5.0,
        enunciado: 'Por que a prensa de tipos móveis de Johannes Gutenberg (~1450) acelerou tanto o Renascimento e o acesso ao conhecimento na Europa?',
        placeholder: 'Explique o impacto da impressão rápida de livros…',
        gabarito: 'Barateou e multiplicou a produção de livros que antes eram copiados à mão, democratizando a leitura e espalhando ideias científicas e culturais rapidamente.',
        gruposRubrica: [
          ['livro', 'livros', 'copia', 'leitura'],
          ['rapido', 'espalh', 'difusao', 'acesso', 'democratiz', 'barat'],
        ],
      },
      {
        id: 'q2',
        peso: 5.0,
        enunciado: 'O que diferenciou a Revolução Científica (Galileu, Kepler, Newton) do conhecimento medieval baseado apenas na autoridade antiga?',
        placeholder: 'Explique a importância do método científico, observação e experimentos…',
        gabarito: 'A Revolução Científica passou a exigir o método científico: observação sistemática, experimentos testáveis e formulação matemática em vez de aceitar dogmas sem prova.',
        gruposRubrica: [
          ['metodo cientifico', 'observacao', 'experimento', 'testar', 'teste', 'prova'],
          ['matematica', 'evidencia', 'dogma', 'autoridade', 'ciencia'],
        ],
      },
    ],
  },

  filosofia: {
    id: 'filosofia',
    npcId: 'prof_filosofia',
    nome: 'Filosofia',
    icone: '🦉',
    corBadge: 'filo',
    professor: 'Profa. Sofia Vasconcelos',
    pontos: 200,
    tema: 'Ética, Sócrates e Dilemas da IA',
    subtitulo: '2 reflexões críticas (média ≥ 6,0 · vale +200 pts)',
    abertura: 'Que alegria receber você na Filosofia! Sócrates dizia "Só sei que nada sei" para começar a investigar de verdade. Qual dúvida ética ou existencial traz hoje?',
    questoes: [
      {
        id: 'q1',
        peso: 5.0,
        enunciado: 'Para que serve o Método Socrático (fazer perguntas contínuas) e o que Sócrates quis dizer com "Conhece-te a ti mesmo" e "Só sei que nada sei"?',
        placeholder: 'Explique por que questionar certezas leva à sabedoria…',
        gabarito: 'Reconhecer a própria ignorância abre espaço para investigar com espírito crítico, examinando contradições e autoconhecimento antes de aceitar opiniões prontas.',
        gruposRubrica: [
          ['ignorancia', 'nao saber', 'humildade', 'duvida', 'questionar', 'pergunta'],
          ['critico', 'pensar', 'autoconhecimento', 'verdade', 'sabedoria', 'examinar'],
        ],
      },
      {
        id: 'q2',
        peso: 5.0,
        enunciado: 'Em uma cidade futurista com carros autônomos e robôs de IA, quem deve ter responsabilidade ética pelas decisões e por que transparência e justiça importam?',
        placeholder: 'Argumente sobre ética, responsabilidade humana e decisões justas na IA…',
        gabarito: 'A responsabilidade final cabe aos humanos (criadores, operadores e sociedade), exigindo algoritmos transparentes, imparciais e orientados a preservar vidas e dignidade.',
        gruposRubrica: [
          ['responsabilidade', 'humano', 'humanos', 'criador', 'sociedade', 'etica', 'moral'],
          ['vida', 'justica', 'transparencia', 'dignidade', 'seguranca', 'bem'],
        ],
      },
    ],
  },
};

export class GerenciadorEscolaMaterias {
  constructor(opc = {}) {
    this.interiores = opc.interiores || null;
    this.toast = opc.toast || (() => {});
    this.darPontos = opc.darPontos || (() => {});
    this.onIniciarDebate = opc.onIniciarDebate || (() => {});
    this.onResultado = opc.onResultado || (() => {});

    this.estadoSalvo = this._carregar();
    this._materiaAtualId = 'biologia';
    this._avaliando = false;
    this._ultimoRes = null;

    this.elModal = document.getElementById('modal-desafio-escola');
    this._bindUI();
    this.interiores?.atualizarLousaEscola?.(null, null, this.statusLousa());
  }

  _carregar() {
    const padrao = { notas: {}, pontuou: {}, ultimasRespostas: {} };
    try {
      const raw = JSON.parse(localStorage.getItem(STORAGE_MATERIAS) || 'null');
      if (!raw || typeof raw !== 'object') return padrao;
      return {
        notas: raw.notas && typeof raw.notas === 'object' ? raw.notas : {},
        pontuou: raw.pontuou && typeof raw.pontuou === 'object' ? raw.pontuou : {},
        ultimasRespostas: raw.ultimasRespostas && typeof raw.ultimasRespostas === 'object' ? raw.ultimasRespostas : {},
      };
    } catch (_) {
      return padrao;
    }
  }

  _salvar() {
    try {
      localStorage.setItem(STORAGE_MATERIAS, JSON.stringify(this.estadoSalvo));
    } catch (_) {}
  }

  obterMateria(id) {
    return MATERIAS_ESCOLA[id] || MATERIAS_ESCOLA.biologia;
  }

  statusLousa() {
    return {
      biologia: Number(this.estadoSalvo.notas.biologia ?? 0) >= 6.0,
      historia: Number(this.estadoSalvo.notas.historia ?? 0) >= 6.0,
      filosofia: Number(this.estadoSalvo.notas.filosofia ?? 0) >= 6.0,
    };
  }

  iniciarDebate(id) {
    const mat = this.obterMateria(id);
    this._materiaAtualId = mat.id;
    this.fecharDesafio();
    this.onIniciarDebate(mat, mat.abertura);
  }

  abrirDesafio(id) {
    const mat = this.obterMateria(id || this._materiaAtualId);
    this._materiaAtualId = mat.id;
    if (!this.elModal) return;
    this._renderModal();
    this.elModal.classList.remove('oculto');
    const folha = this.elModal.querySelector('.folha-prova');
    if (folha) folha.scrollTop = 0;
  }

  fecharDesafio() {
    this.elModal?.classList.add('oculto');
  }

  async entregarDesafio(respostasExternas = null) {
    if (this._avaliando) return null;
    const mat = this.obterMateria(this._materiaAtualId);
    const respostas = respostasExternas || {};
    if (!respostasExternas) {
      for (const q of mat.questoes) {
        const el = document.getElementById(`mat-resp-${q.id}`);
        respostas[q.id] = (el?.value || '').trim();
      }
    }

    const preenchidas = mat.questoes.filter(q => (respostas[q.id] || '').trim().length >= 3).length;
    if (preenchidas === 0) {
      this.toast(`✏️ Escreva suas respostas de ${mat.nome} antes de entregar!`);
      return null;
    }

    this.estadoSalvo.ultimasRespostas[mat.id] = { ...respostas };
    this._salvar();

    this._avaliando = true;
    const btn = document.getElementById('mat-btn-entregar');
    if (btn) {
      btn.disabled = true;
      btn.textContent = `⏳ ${mat.professor.split(' ')[1] || 'Prof.'} corrigindo…`;
    }

    let resultado;
    try {
      resultado = await this._avaliar(mat, respostas);
    } finally {
      this._avaliando = false;
      if (btn) {
        btn.disabled = false;
        btn.textContent = '📤 Entregar Atividade';
      }
    }

    this._ultimoRes = resultado;
    const prev = Number(this.estadoSalvo.notas[mat.id] ?? 0);
    if (resultado.notaTotal > prev) {
      this.estadoSalvo.notas[mat.id] = resultado.notaTotal;
    }

    if (resultado.aprovado) {
      if (!this.estadoSalvo.pontuou[mat.id]) {
        this.estadoSalvo.pontuou[mat.id] = true;
        this.darPontos(mat.pontos);
        this.toast(`${mat.icone} ${mat.nome} aprovada! Nota ${resultado.notaTotal.toFixed(1)}/10 · +${mat.pontos} pts!`);
      } else {
        this.toast(`${mat.icone} ${mat.nome} aprovada com nota ${resultado.notaTotal.toFixed(1)}/10!`);
      }
    } else {
      this.toast(`📝 Nota ${resultado.notaTotal.toFixed(1)}/10 em ${mat.nome} — converse com ${mat.professor} e tente de novo!`);
    }

    this._salvar();
    this.interiores?.atualizarLousaEscola?.(null, null, this.statusLousa());
    this._atualizarBotoesBarra();
    this._renderModal();
    const folha = this.elModal?.querySelector('.folha-prova');
    if (folha) folha.scrollTop = 0;
    this.onResultado(mat, resultado);
    return resultado;
  }

  async _avaliar(mat, respostas) {
    if (ConfigIA.temChave()) {
      try {
        const res = await this._avaliarGemini(mat, respostas);
        if (res) return res;
      } catch (err) {
        console.warn(`[Escola ${mat.nome}] Fallback correção local:`, err?.message || err);
      }
    }
    return this._avaliarLocal(mat, respostas);
  }

  async _avaliarGemini(mat, respostas) {
    const cfg = ConfigIA.obter();
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 10000);
    const qTxt = mat.questoes.map((q, idx) => (
      `Questão ${idx + 1} (id="${q.id}", ${q.peso} pts): ${q.enunciado}\n` +
      `Referência: ${q.gabarito}\nAluno: "${respostas[q.id] || '(em branco)'}"`
    )).join('\n\n');
    const prompt =
      `Você é ${mat.professor} da Escola Hryz (${mat.nome}). Corrija de forma justa e didática:\n${qTxt}\n` +
      `Responda APENAS JSON válido: {"comentarioGeral":"...","itens":[{"id":"q1","nota":0.0,"ok":true,"feedback":"..."}]}`;
    try {
      const resp = await fetch(
        `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${encodeURIComponent(cfg.apiKey)}`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          signal: ctrl.signal,
          body: JSON.stringify({
            contents: [{ role: 'user', parts: [{ text: prompt }] }],
            generationConfig: { temperature: 0.2, responseMimeType: 'application/json' },
          }),
        }
      );
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      const parsed = JSON.parse(data?.candidates?.[0]?.content?.parts?.[0]?.text || '{}');
      if (!Array.isArray(parsed?.itens)) throw new Error('JSON sem itens');
      let soma = 0;
      const itens = mat.questoes.map(q => {
        const x = parsed.itens.find(i => i.id === q.id);
        const nota = Math.max(0, Math.min(q.peso, Number(x?.nota ?? 0)));
        soma += nota;
        return { id: q.id, nota: +nota.toFixed(1), max: q.peso, ok: nota >= q.peso * 0.6, feedback: x?.feedback || q.gabarito };
      });
      const notaTotal = Math.min(10, +soma.toFixed(1));
      return {
        materiaId: mat.id,
        notaTotal,
        aprovado: notaTotal >= 6.0,
        comentarioGeral: parsed.comentarioGeral || (notaTotal >= 6 ? 'Excelente resposta!' : 'Revise comigo no debate antes de tentar novamente.'),
        itens,
      };
    } finally {
      clearTimeout(timer);
    }
  }

  _avaliarLocal(mat, respostas) {
    let soma = 0;
    const itens = mat.questoes.map(q => {
      const bruto = (respostas[q.id] || '').trim();
      const norm = normTxt(bruto);
      if (!norm || norm.length < 8) {
        return { id: q.id, nota: 0, max: q.peso, ok: false, feedback: `Em branco ou muito curto. Referência: ${q.gabarito}` };
      }
      const grupos = q.gruposRubrica || [];
      let hits = 0;
      for (const g of grupos) {
        if (g.some(t => norm.includes(normTxt(t)))) hits++;
      }
      // Em Filosofia ou perguntas reflexivas com boa argumentação (>= 24 chars), garante pontuação mínima justa se tocou no tema
      let fator = grupos.length ? hits / grupos.length : 0;
      if (mat.id === 'filosofia' && norm.length >= 24 && hits >= 1) fator = Math.max(fator, 0.8);
      if (hits > 0 && norm.length >= 30 && fator < 1) fator = Math.min(1, fator + 0.12);
      const nota = +(q.peso * fator).toFixed(1);
      soma += nota;
      const ok = nota >= q.peso * 0.6;
      return {
        id: q.id,
        nota,
        max: q.peso,
        ok,
        feedback: ok ? 'Ótima explicação! Conceito dominado.' : `Desenvolva melhor os pontos-chave: ${q.gabarito}`,
      };
    });
    const notaTotal = Math.min(10, +soma.toFixed(1));
    const aprovado = notaTotal >= 6.0;
    return {
      materiaId: mat.id,
      notaTotal,
      aprovado,
      comentarioGeral: aprovado
        ? 'Parabéns! Excelente domínio e clareza na explicação!'
        : 'Ainda não alcançou 6,0. Debata os conceitos comigo no chat antes de refazer!',
      itens,
    };
  }

  responderPreview(npcId, pergunta) {
    const p = normTxt(pergunta);
    if (npcId === 'prof_biologia') {
      if (p.includes('dna') || p.includes('mitocondr') || p.includes('atp') || p.includes('celula')) {
        return 'As mitocôndrias são as usinas da célula, gerando ATP pela respiração celular! Já no DNA, Adenina liga sempre com Timina (A-T) e Citosina com Guanina (C-G).';
      }
      if (p.includes('vacin') || p.includes('imun') || p.includes('anticorpo') || p.includes('virus')) {
        return 'A vacina treina o sistema imunológico apresentando fragmentos seguros do invasor. Assim o corpo produz anticorpos e células de memória para barrar o vírus rápido no futuro!';
      }
      if (p.includes('rex') || p.includes('dino') || p.includes('selva')) {
        return 'Até o T. rex da Selva de Hryz segue a evolução e genética das células — e um sistema imune forte e ATP nos músculos são essenciais para sobreviver!';
      }
      return 'Sou a Profa. Beatriz! Aqui na Biologia podemos debater DNA, mitocôndrias/ATP, vacinas e genética — ou clique no desafio 🧬 para valer +200 pts!';
    }

    if (npcId === 'prof_historia') {
      if (p.includes('gutenberg') || p.includes('prensa') || p.includes('livro')) {
        return 'Antes de Gutenberg (~1450), livros eram copiados à mão durante meses! A prensa de tipos móveis barateou os livros, alfabetizou mais pessoas e espalhou descobertas por toda a Europa.';
      }
      if (p.includes('cientif') || p.includes('galileu') || p.includes('metodo') || p.includes('medieval') || p.includes('newton')) {
        return 'Na Revolução Científica, Galileu, Kepler e Newton trocaram dogmas aceitos sem questionamento pela observação, experimentos práticos e matemática testável!';
      }
      return 'Aqui é o Prof. Eduardo de História! Vamos falar sobre a prensa de Gutenberg, Revolução Científica ou qualquer período da humanidade — e você pode concluir meu desafio 🏛️ (+200 pts)!';
    }

    if (npcId === 'prof_filosofia') {
      if (p.includes('socrat') || p.includes('nada sei') || p.includes('conhece')) {
        return 'Sócrates dizia "Só sei que nada sei" porque reconhecer o que ignoramos é o primeiro passo para perguntar melhor, revisar preconceitos e praticar o autoconhecimento!';
      }
      if (p.includes('ia') || p.includes('robo') || p.includes('etic') || p.includes('carro') || p.includes('moral')) {
        return 'Na ética da Inteligência Artificial, algoritmos executam regras matemáticas, mas a responsabilidade moral é humana: precisamos de transparência, justiça e prioridade total à vida!';
      }
      return 'Sou a Profa. Sofia de Filosofia! Quer refletir sobre Sócrates, estoicismo ou dilemas éticos da IA e depois responder nosso desafio 🦉 (+200 pts)?';
    }
    return '';
  }

  _atualizarBotoesBarra() {
    const st = this.statusLousa();
    const labels = {
      biologia: '🧬 Biologia',
      historia: '🏛️ História',
      filosofia: '💭 Filosofia',
    };
    for (const id of ['biologia', 'historia', 'filosofia']) {
      const btn = document.getElementById(`esc-mat-${id}`);
      if (!btn) continue;
      btn.classList.toggle('ok', !!st[id]);
      btn.textContent = st[id] ? `✅ ${labels[id]}` : labels[id];
    }
  }

  _bindUI() {
    const fecharFisicaSeAberta = () => {
      const p = document.getElementById('hud-escola-fisica');
      if (p && !p.classList.contains('recolhido')) document.getElementById('esc-fisica-toggle')?.click();
    };
    document.getElementById('esc-mat-biologia')?.addEventListener('click', () => {
      fecharFisicaSeAberta();
      this.abrirDesafio('biologia');
    });
    document.getElementById('esc-mat-historia')?.addEventListener('click', () => {
      fecharFisicaSeAberta();
      this.abrirDesafio('historia');
    });
    document.getElementById('esc-mat-filosofia')?.addEventListener('click', () => {
      fecharFisicaSeAberta();
      this.abrirDesafio('filosofia');
    });
    document.getElementById('mat-btn-fechar')?.addEventListener('click', () => this.fecharDesafio());
    this.elModal?.addEventListener('click', e => {
      if (e.target === this.elModal) this.fecharDesafio();
    });
    document.getElementById('mat-btn-entregar')?.addEventListener('click', () => this.entregarDesafio());
    document.getElementById('mat-btn-debater')?.addEventListener('click', () => {
      this.iniciarDebate(this._materiaAtualId);
    });
    this._atualizarBotoesBarra();
  }

  _renderModal() {
    const mat = this.obterMateria(this._materiaAtualId);
    const res = this._ultimoRes?.materiaId === mat.id ? this._ultimoRes : null;
    const salvas = this.estadoSalvo.ultimasRespostas[mat.id] || {};

    const badgeEl = document.getElementById('mat-badge');
    const titEl = document.getElementById('mat-titulo');
    const subEl = document.getElementById('mat-subtitulo');
    const seloEl = document.getElementById('mat-selo-nota');
    const fbGeralEl = document.getElementById('mat-fb-geral');
    const qEl = document.getElementById('mat-questoes');

    if (badgeEl) badgeEl.textContent = `${mat.icone} ${mat.nome.toUpperCase()} · ESCOLA HRYZ`;
    if (titEl) titEl.textContent = `${mat.icone} ${mat.nome}: ${mat.tema}`;
    if (subEl) subEl.textContent = `${mat.professor} · ${mat.subtitulo}`;

    if (seloEl) {
      if (res) {
        seloEl.classList.remove('oculto');
        seloEl.classList.toggle('aprovado', res.aprovado);
        seloEl.innerHTML = `<strong>${res.notaTotal.toFixed(1)}</strong><span>/ 10 · ${res.aprovado ? 'APROVADO' : 'REVISAR'}</span>`;
      } else if (this.estadoSalvo.notas[mat.id] !== undefined) {
        const n = this.estadoSalvo.notas[mat.id];
        seloEl.classList.remove('oculto');
        seloEl.classList.toggle('aprovado', n >= 6.0);
        seloEl.innerHTML = `<strong>${n.toFixed(1)}</strong><span>/ 10 · ${n >= 6.0 ? 'APROVADO' : 'ANTERIOR'}</span>`;
      } else {
        seloEl.classList.add('oculto');
        seloEl.innerHTML = '';
      }
    }

    if (fbGeralEl) {
      if (res) {
        fbGeralEl.classList.remove('oculto');
        fbGeralEl.className = `prova-fb-geral ${res.aprovado ? 'ok' : 'err'}`;
        fbGeralEl.textContent = `${mat.professor.split(' ')[0]}: "${res.comentarioGeral}"`;
      } else {
        fbGeralEl.classList.add('oculto');
      }
    }

    if (qEl) {
      qEl.innerHTML = '';
      mat.questoes.forEach((q, idx) => {
        const card = document.createElement('div');
        card.className = 'folha-questao';

        const enun = document.createElement('div');
        enun.className = 'folha-enunciado';
        enun.innerHTML = `<b>${idx + 1}. (${q.peso.toFixed(1)} pts)</b> ${q.enunciado}`;

        const ta = document.createElement('textarea');
        ta.id = `mat-resp-${q.id}`;
        ta.className = 'folha-resposta';
        ta.rows = 3;
        ta.placeholder = q.placeholder || '';
        ta.value = salvas[q.id] || '';
        ta.addEventListener('input', () => {
          if (!this.estadoSalvo.ultimasRespostas[mat.id]) this.estadoSalvo.ultimasRespostas[mat.id] = {};
          this.estadoSalvo.ultimasRespostas[mat.id][q.id] = ta.value;
          this._salvar();
        });

        card.append(enun, ta);
        const itemRes = res?.itens?.find(x => x.id === q.id);
        if (itemRes) {
          const fb = document.createElement('div');
          fb.className = `questao-correcao ${itemRes.ok ? 'ok' : 'err'}`;
          fb.innerHTML = `<b>${itemRes.ok ? '✓' : '✕'} ${itemRes.nota.toFixed(1)} / ${q.peso.toFixed(1)} pts:</b> ${itemRes.feedback}`;
          card.appendChild(fb);
        }
        qEl.appendChild(card);
      });
    }
  }

  estado() {
    const st = this.statusLousa();
    return {
      biologia: { nota: this.estadoSalvo.notas.biologia ?? null, concluida: st.biologia },
      historia: { nota: this.estadoSalvo.notas.historia ?? null, concluida: st.historia },
      filosofia: { nota: this.estadoSalvo.notas.filosofia ?? null, concluida: st.filosofia },
      desafioAberto: !this.elModal?.classList.contains('oculto'),
      materiaAtualId: this._materiaAtualId,
    };
  }
}
