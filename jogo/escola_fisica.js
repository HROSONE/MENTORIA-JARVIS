// Sistema de Física Real da Escola Hryz:
// - 3 Temas Progressivos: (1) Leis de Newton & Energia -> (2) Eletromagnetismo, Ondas & Relatividade -> (3) Mundo Quântico (Difícil)
// - Aula de Reforço aberta antes da prova: Prof. Henrique convida o jogador a debater o tema e responde qualquer pergunta
// - Prova escrita na folha (#modal-prova-fisica) com correção via Gemini (quando há chave API) + rubrica local de Física real

import { ConfigIA } from './ia_live.js';

const STORAGE_FISICA = 'hryz_escola_fisica_v1';

function normTxt(s = '') {
  return String(s)
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9²³\/\.\+\-\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export const TEMAS_FISICA = [
  {
    id: 'newton_energia',
    nivel: 1,
    dificuldade: 'Fundamental',
    pontos: 150,
    titulo: 'Leis de Newton, Movimento e Energia',
    falaAbertura:
      'Olha, esse vai ser o tema da nossa primeira prova: Leis de Newton, Movimento e Conservação de Energia! Vamos falar do assunto na aula de reforço antes de você escrever na folha? Pode me perguntar literalmente qualquer coisa!',
    formulasLousa: [
      '1ª Lei: ΣF = 0 (Inércia)',
      '2ª Lei: F = m · a',
      '3ª Lei: F_AB = −F_BA (Ação e Reação)',
      'Ec = ½·m·v²  |  Ep = m·g·h',
    ],
    resumoReforco: [
      '1ª Lei (Inércia): corpos tendem a manter velocidade constante (parados ou em MRU) se a força resultante for zero.',
      '2ª Lei (F = m·a): aceleração é proporcional à força resultante e inversamente proporcional à massa.',
      'Conservação da Energia Mecânica: energia cinética (movimento) e potencial gravitacional (altura) se convertem entre si.',
    ],
    perguntasRapidas: [
      'Me explica a 1ª e a 2ª Lei de Newton com exemplos',
      'Como funciona a conservação de energia?',
      'Me faz uma pergunta de aquecimento pra prova!',
    ],
    diagramaLousa: 'newton',
    questoes: [
      {
        id: 'q1',
        peso: 3.3,
        enunciado:
          'Quando um carro freia bruscamente, por que o passageiro sem cinto é projetado para frente? Explique usando a 1ª Lei de Newton (Inércia).',
        placeholder: 'Escreva sua resposta explicando o papel da inércia e do movimento do passageiro…',
        gruposRubrica: [
          ['inercia', '1a lei', 'primeira lei', 'newton'],
          ['movimento', 'continuar', 'manter', 'velocidade', 'tendencia', 'estado', 'frente'],
        ],
        gabarito:
          'Pela 1ª Lei de Newton (Inércia), todo corpo tende a manter seu estado de movimento. Quando o carro freia, uma força atua no carro para pará-lo, mas o passageiro sem cinto tende a continuar com a mesma velocidade que tinha antes, indo para frente.',
      },
      {
        id: 'q2',
        peso: 3.4,
        enunciado:
          'Um bloco de 5 kg recebe uma força resultante de 20 N em uma superfície sem atrito. Calcule a aceleração (em m/s²) usando F = m · a e explique o que aconteceria se a massa dobrasse (10 kg).',
        placeholder: 'Mostre o cálculo (a = F/m) e explique o efeito de dobrar a massa…',
        gruposRubrica: [
          ['4', '4m/s', '4 m/s', 'quatro', '20/5', '20 / 5'],
          ['metade', 'cai pela metade', '2 m/s', '2m/s', 'diminui', 'menor', 'inversamente', 'cai para 2', 'seria 2'],
        ],
        gabarito:
          'Usando F = m·a → a = F/m = 20 / 5 = 4 m/s². Como a aceleração é inversamente proporcional à massa, se a massa dobrasse para 10 kg com a mesma força de 20 N, a aceleração cairia pela metade (2 m/s²).',
      },
      {
        id: 'q3',
        peso: 3.3,
        enunciado:
          'Ao jogar uma bola verticalmente para cima, o que acontece com a energia cinética e com a energia potencial gravitacional durante a subida até o ponto mais alto?',
        placeholder: 'Explique como muda cada energia durante a subida e no ponto mais alto…',
        gruposRubrica: [
          ['cinetica'],
          ['diminui', 'cai', 'reduz', 'zera', 'zero', 'transforma', 'converte', 'perde'],
          ['potencial', 'altura', 'aumenta', 'sobe', 'maxima', 'conserva'],
        ],
        gabarito:
          'Durante a subida, a bola desacelera, então a energia cinética diminui (chegando a zero no ponto mais alto), enquanto ela ganha altura e essa energia se transforma em energia potencial gravitacional (conservação da energia mecânica).',
      },
    ],
  },
  {
    id: 'eletro_relatividade',
    nivel: 2,
    dificuldade: 'Intermediário',
    pontos: 250,
    titulo: 'Eletromagnetismo, Ondas e Relatividade',
    falaAbertura:
      'Mandou muito bem na primeira etapa! Olha, esse vai ser o novo tema da prova: Eletromagnetismo, Ondas e Relatividade Especial de Einstein. Vamos falar do assunto agora no reforço? Pode tirar qualquer dúvida comigo!',
    formulasLousa: [
      'Lei de Ohm: V = R · I',
      'Ondas: v = λ · f',
      'Lei de Faraday: ΔΦ_B → Corrente induzida',
      'Einstein: E = m · c²  |  Dilatação do Tempo',
    ],
    resumoReforco: [
      'Lei de Ohm (V = R·I): tensão divide pela resistência para dar a corrente; resistores limitam corrente e geram calor.',
      'Indução de Faraday: variar o fluxo magnético através de uma bobina gera corrente elétrica (princípio dos geradores).',
      'Relatividade Especial: a velocidade da luz c é constante; em altas velocidades o tempo dilata e massa equivale a energia (E = mc²).',
    ],
    perguntasRapidas: [
      'Como funciona a Lei de Ohm e a Lei de Faraday?',
      'Por que o tempo passa diferente perto da velocidade da luz?',
      'O que significa E = mc² na prática?',
    ],
    diagramaLousa: 'ondas',
    questoes: [
      {
        id: 'q1',
        peso: 3.3,
        enunciado:
          'Um resistor de 10 Ω é ligado a uma bateria de 20 V. Calcule a corrente elétrica I (em Ampères) usando V = R · I e explique o que a resistência elétrica faz no circuito.',
        placeholder: 'Calcule I = V / R e explique o papel físico da resistência…',
        gruposRubrica: [
          ['2', '2a', '2 a', 'dois', '20/10', '20 / 10'],
          ['dificulta', 'limita', 'oposicao', 'resiste', 'reduz', 'controla', 'passagem', 'corrente', 'eletrons', 'calor', 'joule'],
        ],
        gabarito:
          'Pela Lei de Ohm, I = V / R = 20 / 10 = 2 A. A resistência elétrica oferece oposição à passagem dos elétrons, limitando a corrente elétrica no circuito e convertendo parte da energia elétrica em calor (efeito Joule).',
      },
      {
        id: 'q2',
        peso: 3.3,
        enunciado:
          'Como um gerador produz eletricidade usando um ímã e uma bobina (Lei de Faraday)? E se a frequência f de uma onda dobrar mantendo a mesma velocidade v, o que acontece com o comprimento de onda λ?',
        placeholder: 'Explique a variação do fluxo magnético e a relação v = λ · f…',
        gruposRubrica: [
          ['variacao', 'movimento', 'mudanca', 'girar', 'fluxo', 'campo magnetico', 'ima', 'induz'],
          ['metade', 'cai pela metade', 'diminui', 'reduz', 'menor', 'inversamente', 'cai'],
        ],
        gabarito:
          'Pela Lei de Faraday, a variação do fluxo magnético através da bobina (movimentando o ímã ou girando a bobina) induz corrente elétrica. Na equação v = λ·f, mantendo v constante, se f dobra o comprimento de onda λ cai pela metade.',
      },
      {
        id: 'q3',
        peso: 3.4,
        enunciado:
          'Na Relatividade Especial de Einstein, o que acontece com a passagem do tempo em uma nave viajando muito perto da velocidade da luz em relação à Terra, e o que significa a equação E = m · c²?',
        placeholder: 'Fale sobre a dilatação temporal na nave e sobre a equivalência entre massa e energia…',
        gruposRubrica: [
          ['mais devagar', 'devagar', 'lento', 'lentamente', 'dilata', 'dilatacao', 'desacelera'],
          ['massa', 'energia', 'equivalente', 'equivalencia', 'convertida', 'transforma', 'enorme', 'muita'],
        ],
        gabarito:
          'O tempo passa mais devagar na nave em alta velocidade em relação a quem ficou na Terra (dilatação temporal), porque a velocidade da luz c é constante para todos os observadores. E = m·c² mostra que massa e energia são equivalentes: uma pequena massa equivale a uma enorme quantidade de energia.',
      },
    ],
  },
  {
    id: 'mundo_quantico',
    nivel: 3,
    dificuldade: 'DIFÍCIL · Desafio Final',
    pontos: 500,
    titulo: '⚛️ O Mundo Quântico',
    falaAbertura:
      'Chegamos à prova mais difícil da Escola Hryz! Olha, esse vai ser o tema: O Mundo Quântico — fótons, efeito fotoelétrico, dupla fenda, princípio da incerteza de Heisenberg, superposição e entrelaçamento. Vamos falar do assunto no reforço antes de você ir pra folha?',
    formulasLousa: [
      'Fóton: E = h · f',
      'de Broglie: λ = h / p',
      'Heisenberg: Δx · Δp ≥ ħ / 2',
      'Probabilidade: |ψ(x)|²  ·  Superposição & Entrelaçamento',
    ],
    resumoReforco: [
      'Quantização (E = h·f): a luz viaja em pacotes (fótons); só a frequência alta (como UV) dá energia individual para arrancar elétrons.',
      'Dupla Fenda: sem detector o elétron interfere como onda; com detector no caminho a função de onda colapsa e surgem duas faixas.',
      'Heisenberg (Δx·Δp ≥ ħ/2): impossível medir posição e momento exatos ao mesmo tempo — é uma lei intrínseca da natureza ondulatória.',
      'Superposição & Entrelaçamento: estados combinados antes da medição e partículas ligadas num único estado quântico correlacionado.',
    ],
    perguntasRapidas: [
      'Me explica o experimento da Dupla Fenda!',
      'O que é o Princípio da Incerteza de Heisenberg?',
      'Como funciona o entrelaçamento quântico e a superposição?',
    ],
    diagramaLousa: 'quantico',
    questoes: [
      {
        id: 'q1',
        peso: 2.5,
        enunciado:
          'No Efeito Fotoelétrico, por que aumentar apenas o brilho de uma luz vermelha (baixa frequência) não arranca elétrons de certos metais, enquanto uma luz ultravioleta fraca consegue? Explique usando fótons e E = h · f.',
        placeholder: 'Explique usando pacotes de energia (fótons) e a frequência da luz…',
        gruposRubrica: [
          ['foton', 'fotons', 'pacote', 'pacotes', 'quantum', 'quanta', 'energia'],
          ['frequencia', 'ultravioleta', 'uv', 'h', 'minima', 'suficiente', 'individual', 'cada'],
        ],
        gabarito:
          'A luz é formada por pacotes chamados fótons, cada um com energia E = h·f. Cada elétron absorve um fóton individual: na luz vermelha (baixa frequência), nenhum fóton sozinho tem energia suficiente, mesmo com brilho forte. Já na ultravioleta (alta frequência), cada fóton supera a energia mínima do metal.',
      },
      {
        id: 'q2',
        peso: 2.5,
        enunciado:
          'No Experimento da Dupla Fenda com elétrons disparados um por um, o que aparece na tela quando NÃO medimos por qual fenda cada elétron passa, e o que muda quando colocamos um detector na fenda?',
        placeholder: 'Compare o padrão na tela sem medição e com detector na fenda…',
        gruposRubrica: [
          ['interferencia', 'onda', 'ondas', 'franjas', 'listras', 'padrao'],
          ['particula', 'duas faixas', 'duas linhas', 'desaparece', 'destroi', 'colapso', 'colapsa', 'deixa de', 'some'],
        ],
        gabarito:
          'Sem medição, cada elétron passa em superposição pelos dois caminhos como onda de probabilidade e cria um padrão de interferência (várias franjas). Ao colocar um detector na fenda para observar o caminho, a função de onda colapsa/perde coerência, a interferência desaparece e ficam apenas duas faixas clássicas.',
      },
      {
        id: 'q3',
        peso: 2.5,
        enunciado:
          'O que afirma o Princípio da Incerteza de Heisenberg (Δx · Δp ≥ ħ/2)? Esse limite acontece por defeito dos nossos instrumentos ou é uma propriedade fundamental da natureza?',
        placeholder: 'Explique a relação entre posição (Δx) e momento (Δp) e a origem física desse limite…',
        gruposRubrica: [
          ['posicao', 'onde', 'lugar'],
          ['momento', 'velocidade', 'impulso', 'precisao', 'simultaneamente', 'ao mesmo tempo'],
          ['natureza', 'fundamental', 'propriedade', 'nao e defeito', 'nao e falha', 'intrinseco', 'onda', 'lei'],
        ],
        gabarito:
          'Afirma que não é possível determinar simultaneamente com precisão ilimitada a posição (Δx) e o momento/velocidade (Δp) de uma partícula quântica. Não é defeito ou imprecisão dos instrumentos, e sim uma lei fundamental da natureza devido ao caráter ondulatório da matéria.',
      },
      {
        id: 'q4',
        peso: 2.5,
        enunciado:
          'Explique o que é superposição quântica (como na analogia do Gato de Schrödinger) e o que significa duas partículas estarem quanticamente entrelaçadas.',
        placeholder: 'Defina superposição antes da medição e correlação instantânea no entrelaçamento…',
        gruposRubrica: [
          ['superposicao', 'combinacao', 'dois estados', 'varios estados', 'ao mesmo tempo', 'antes de medir', 'probabilidade'],
          ['entrelac', 'correlacionad', 'conectad', 'ligad', 'distancia', 'estado', 'medir uma', 'instantane'],
        ],
        gabarito:
          'Na superposição, antes de ser medido o sistema quântico existe numa combinação de estados possíveis descrita pela função de onda. No entrelaçamento, duas partículas formam um único sistema correlacionado: medir o estado de uma define imediatamente o estado da outra, mesmo a grandes distâncias.',
      },
    ],
  },
];

export class GerenciadorEscolaFisica {
  constructor(opc = {}) {
    this.interiores = opc.interiores || null;
    this.toast = opc.toast || (() => {});
    this.darPontos = opc.darPontos || (() => {});
    this.onIniciarReforco = opc.onIniciarReforco || (() => {});
    this.onPerguntaRapida = opc.onPerguntaRapida || (() => {});
    this.onResultadoProva = opc.onResultadoProva || (() => {});
    this.onMudarTema = opc.onMudarTema || (() => {});

    this.estadoSalvo = this._carregar();
    this._painelAberto = false;
    this._naEscola = false;
    this._corrigindo = false;
    this._ultimoResultado = null;

    // Cache DOM
    this.elPainel = document.getElementById('hud-escola-fisica');
    this.elModalProva = document.getElementById('modal-prova-fisica');

    this._bindUI();
    this.interiores?.atualizarLousaEscola?.(this.obterTemaAtual(), this.estadoSalvo);
    this._renderPainel();
  }

  _carregar() {
    const padrao = {
      temaDesbloqueado: 0,
      temaAtualIdx: 0,
      notas: {},
      pontuou: {},
      ultimasRespostas: {},
    };
    try {
      const raw = JSON.parse(localStorage.getItem(STORAGE_FISICA) || 'null');
      if (!raw || typeof raw !== 'object') return padrao;
      const maxIdx = TEMAS_FISICA.length - 1;
      const desb = Math.max(0, Math.min(maxIdx, Number(raw.temaDesbloqueado ?? 0) | 0));
      const atual = Math.max(0, Math.min(desb, Number(raw.temaAtualIdx ?? 0) | 0));
      return {
        temaDesbloqueado: desb,
        temaAtualIdx: atual,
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
      localStorage.setItem(STORAGE_FISICA, JSON.stringify(this.estadoSalvo));
    } catch (_) {}
  }

  obterTemaAtual() {
    return TEMAS_FISICA[this.estadoSalvo.temaAtualIdx] || TEMAS_FISICA[0];
  }

  selecionarTema(idx) {
    if (idx < 0 || idx >= TEMAS_FISICA.length) return false;
    if (idx > this.estadoSalvo.temaDesbloqueado) {
      const ant = TEMAS_FISICA[idx - 1];
      this.toast(`🔒 Passe na prova de "${ant.titulo}" (nota ≥ 6,0) para desbloquear este tema!`);
      return false;
    }
    this.estadoSalvo.temaAtualIdx = idx;
    this._ultimoResultado = null;
    this._salvar();
    const tema = this.obterTemaAtual();
    this.interiores?.atualizarLousaEscola?.(tema, this.estadoSalvo);
    this._renderPainel();
    this.onMudarTema(tema);
    return true;
  }

  definirNaEscola(ativo) {
    this._naEscola = !!ativo;
    if (!this._naEscola) {
      this.fecharFolhaProva();
    } else {
      this.interiores?.atualizarLousaEscola?.(this.obterTemaAtual(), this.estadoSalvo);
    }
    this._renderPainel();
  }

  abrirPainel() {
    this._painelAberto = true;
    this._renderPainel();
  }

  fecharPainel() {
    this._painelAberto = false;
    this._renderPainel();
  }

  iniciarReforco() {
    const tema = this.obterTemaAtual();
    this.onIniciarReforco(tema, tema.falaAbertura);
  }

  // ====================================================================================================
  // Folha de Prova (Modal Papel Pautado)
  // ====================================================================================================
  abrirFolhaProva() {
    if (!this.elModalProva) return;
    this._renderFolhaProva();
    this.elModalProva.classList.remove('oculto');
    const folhaEl = this.elModalProva.querySelector('.folha-prova');
    if (folhaEl) folhaEl.scrollTop = 0;
  }

  fecharFolhaProva() {
    this.elModalProva?.classList.add('oculto');
  }

  _lerRespostasDoDom(tema) {
    const out = {};
    for (const q of tema.questoes) {
      const el = document.getElementById(`prova-resp-${q.id}`);
      out[q.id] = (el?.value || '').trim();
    }
    return out;
  }

  async entregarProva(respostasExternas = null) {
    if (this._corrigindo) return null;
    const tema = this.obterTemaAtual();
    const respostas = respostasExternas || this._lerRespostasDoDom(tema);

    const preenchidas = tema.questoes.filter(q => (respostas[q.id] || '').trim().length >= 3).length;
    if (preenchidas === 0) {
      this.toast('✏️ Escreva suas respostas na folha antes de entregar para o Prof. Henrique!');
      return null;
    }

    // Salva rascunho escrito na folha
    this.estadoSalvo.ultimasRespostas[tema.id] = { ...respostas };
    this._salvar();

    this._corrigindo = true;
    const btnEntregar = document.getElementById('prova-btn-entregar');
    if (btnEntregar) {
      btnEntregar.disabled = true;
      btnEntregar.textContent = '⏳ Prof. Henrique corrigindo…';
    }

    let resultado;
    try {
      resultado = await this.avaliarProva(tema, respostas);
    } finally {
      this._corrigindo = false;
      if (btnEntregar) {
        btnEntregar.disabled = false;
        btnEntregar.textContent = '📤 Entregar Folha para Prof. Henrique';
      }
    }

    this._ultimoResultado = resultado;

    const notaPrev = Number(this.estadoSalvo.notas[tema.id] ?? 0);
    if (resultado.notaTotal > notaPrev) {
      this.estadoSalvo.notas[tema.id] = resultado.notaTotal;
    }

    let desbloqueouProximo = false;
    if (resultado.aprovado) {
      if (!this.estadoSalvo.pontuou[tema.id]) {
        this.estadoSalvo.pontuou[tema.id] = true;
        this.darPontos(tema.pontos);
        this.toast(`🎓 Aprovado! Nota ${resultado.notaTotal.toFixed(1)}/10 · +${tema.pontos} pts!`);
      } else {
        this.toast(`🎓 Aprovado na prova "${tema.titulo}" com nota ${resultado.notaTotal.toFixed(1)}/10!`);
      }
      if (this.estadoSalvo.temaAtualIdx < TEMAS_FISICA.length - 1 &&
          this.estadoSalvo.temaDesbloqueado <= this.estadoSalvo.temaAtualIdx) {
        this.estadoSalvo.temaDesbloqueado = this.estadoSalvo.temaAtualIdx + 1;
        desbloqueouProximo = true;
      }
    } else {
      this.toast(`📝 Nota ${resultado.notaTotal.toFixed(1)}/10 — faça a aula de reforço com o Prof. Henrique e tente novamente!`);
    }

    this._salvar();
    this.interiores?.atualizarLousaEscola?.(tema, this.estadoSalvo);
    this._renderPainel();
    this._renderFolhaProva();
    const folhaEl = this.elModalProva?.querySelector('.folha-prova');
    if (folhaEl) folhaEl.scrollTop = 0;
    this.onResultadoProva(tema, resultado, desbloqueouProximo);
    return resultado;
  }

  async avaliarProva(tema, respostas) {
    if (ConfigIA.temChave()) {
      try {
        const resGemini = await this._avaliarComGemini(tema, respostas);
        if (resGemini) return resGemini;
      } catch (err) {
        console.warn('[Escola Física] Fallback para correção local:', err?.message || err);
      }
    }
    return this._avaliarLocal(tema, respostas);
  }

  async _avaliarComGemini(tema, respostas) {
    const cfg = ConfigIA.obter();
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 10000);

    const questoesTxt = tema.questoes.map((q, idx) => (
      `Questão ${idx + 1} (id="${q.id}", vale ${q.peso} pontos):\n` +
      `Enunciado: ${q.enunciado}\n` +
      `Gabarito esperado: ${q.gabarito}\n` +
      `Resposta escrita pelo aluno: "${respostas[q.id] || '(em branco)'}"`
    )).join('\n\n');

    const prompt =
      `Você é o Professor Henrique Almeida, professor de Física da Escola Hryz.\n` +
      `Corrija a folha de prova do tema "${tema.titulo}" (${tema.dificuldade}).\n` +
      `Seja justo e didático: dê nota parcial se o aluno acertou parte do conceito físico, ` +
      `e nota alta/máxima quando explicou o fenômeno e/ou cálculo corretamente mesmo com palavras simples.\n\n` +
      `${questoesTxt}\n\n` +
      `Responda APENAS com JSON válido neste formato exato:\n` +
      `{"comentarioGeral":"...","itens":[{"id":"q1","nota":0.0,"ok":true,"feedback":"..."}]}`;

    try {
      const resp = await fetch(
        `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${encodeURIComponent(cfg.apiKey)}`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          signal: ctrl.signal,
          body: JSON.stringify({
            contents: [{ role: 'user', parts: [{ text: prompt }] }],
            generationConfig: {
              temperature: 0.2,
              responseMimeType: 'application/json',
            },
          }),
        }
      );
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      const raw = data?.candidates?.[0]?.content?.parts?.[0]?.text || '';
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed?.itens)) throw new Error('JSON sem itens');

      let soma = 0;
      const itens = tema.questoes.map(q => {
        const achado = parsed.itens.find(x => x.id === q.id);
        const nota = Math.max(0, Math.min(q.peso, Number(achado?.nota ?? 0)));
        soma += nota;
        return {
          id: q.id,
          nota: +nota.toFixed(1),
          max: q.peso,
          ok: nota >= q.peso * 0.6,
          feedback: achado?.feedback || q.gabarito,
        };
      });
      const notaTotal = Math.min(10, Math.round(soma * 10) / 10);
      return {
        temaId: tema.id,
        notaTotal,
        aprovado: notaTotal >= 6.0,
        viaGemini: true,
        comentarioGeral: parsed.comentarioGeral || (notaTotal >= 6 ? 'Excelente domínio de Física!' : 'Revise os pontos no reforço comigo.'),
        itens,
      };
    } finally {
      clearTimeout(timer);
    }
  }

  _avaliarLocal(tema, respostas) {
    let soma = 0;
    const itens = tema.questoes.map(q => {
      const textoBruto = (respostas[q.id] || '').trim();
      const norm = normTxt(textoBruto);

      if (!norm || norm.length < 8) {
        return {
          id: q.id,
          nota: 0,
          max: q.peso,
          ok: false,
          feedback: `Resposta insuficiente ou em branco. Gabarito: ${q.gabarito}`,
        };
      }

      const grupos = q.gruposRubrica || [];
      let acertos = 0;
      for (const grupo of grupos) {
        const bateu = grupo.some(termo => {
          const t = normTxt(termo);
          if (/^\d+$/.test(t)) {
            return new RegExp(`(^|\\s)${t}(\\s|m|a|kg|n|$)`).test(norm);
          }
          return norm.includes(t);
        });
        if (bateu) acertos++;
      }

      const fracao = grupos.length > 0 ? acertos / grupos.length : 0;
      // Bônus de clareza se explicou com frase completa e acertou parte dos conceitos
      const bonus = acertos > 0 && norm.length >= 35 ? 0.12 : 0;
      const fator = Math.min(1, fracao + (fracao >= 0.99 ? 0 : bonus));
      const nota = Math.round(q.peso * fator * 10) / 10;
      soma += nota;

      const ok = nota >= q.peso * 0.6;
      const feedback = ok
        ? (nota >= q.peso * 0.9 ? 'Correto! Conceito físico bem explicado.' : `Bom caminho! ${q.gabarito}`)
        : `Faltou desenvolver melhor os conceitos-chave. Dica: ${q.gabarito}`;

      return { id: q.id, nota, max: q.peso, ok, feedback };
    });

    const notaTotal = Math.min(10, Math.round(soma * 10) / 10);
    const aprovado = notaTotal >= 6.0;
    const comentarioGeral = aprovado
      ? (notaTotal >= 8.5
          ? 'Parabéns! Excelente raciocínio físico e domínio do conteúdo!'
          : 'Aprovado! Você compreendeu a base física do tema.')
      : 'Ainda não atingiu a média 6,0. Converse comigo na aula de reforço sobre as questões marcadas e refaça a folha!';

    return {
      temaId: tema.id,
      notaTotal,
      aprovado,
      viaGemini: false,
      comentarioGeral,
      itens,
    };
  }

  // ====================================================================================================
  // Resposta Pedagógica de Física Real no Modo Prévia (sem chave API configurada ainda)
  // ====================================================================================================
  responderReforcoPreview(pergunta, tema = this.obterTemaAtual()) {
    const p = normTxt(pergunta);

    if (p.includes('aquecimento') || p.includes('pergunta pra prova') || p.includes('simulado')) {
      const q = tema.questoes[0];
      return `Ótima ideia! Pergunta de aquecimento sobre ${tema.titulo}: "${q.enunciado}" Pense na lei física por trás e me diga o que você acha!`;
    }

    // Tema 3 — Mundo Quântico
    if (p.includes('dupla fenda') || p.includes('fenda') || p.includes('interferenc')) {
      return 'Na Dupla Fenda, quando lançamos elétrons um por um SEM medir o caminho, cada elétron se propaga como onda de probabilidade pelas duas fendas ao mesmo tempo e gera faixas de interferência! Mas ao colocar um detector na fenda para saber por onde passou, a função de onda colapsa e aparecem só duas linhas como partículas comuns.';
    }
    if (p.includes('heisenberg') || p.includes('incerteza')) {
      return 'O Princípio da Incerteza de Heisenberg (Δx · Δp ≥ ħ/2) diz que quanto mais você conhece a posição (Δx) de uma partícula quântica, menos preciso fica seu momento/velocidade (Δp) ao mesmo tempo. Isso NÃO é falha de aparelho: é uma lei fundamental porque partículas têm natureza ondulatória!';
    }
    if (p.includes('fotoeletr') || p.includes('foton') || p.includes('vermelha') || p.includes('ultravioleta')) {
      return 'No Efeito Fotoelétrico, Einstein mostrou que a luz vem em pacotes chamados fótons com energia E = h·f. Um elétron absorve um fóton por vez: luz vermelha tem baixa frequência, então mesmo bem forte cada fóton não tem energia suficiente; já o ultravioleta tem alta frequência e arranca o elétron na hora!';
    }
    if (p.includes('superpos') || p.includes('gato') || p.includes('schrodinger') || p.includes('entrelac')) {
      return 'Na Superposição, antes de medir, uma partícula quântica está numa combinação de estados possíveis (como na metáfora do Gato de Schrödinger). Já no Entrelaçamento Quântico, duas partículas compartilham um só estado: ao medir uma, você sabe instantaneamente o estado correlacionado da outra, a qualquer distância!';
    }
    if (p.includes('quantic') || p.includes('atomo') || p.includes('onda')) {
      return 'No Mundo Quântico, energia e matéria têm comportamento duplo de onda e partícula (λ = h/p) e pacotes discretos E = h·f. Quer que eu explique o Efeito Fotoelétrico, a Dupla Fenda, Heisenberg ou Entrelaçamento antes da prova?';
    }

    // Tema 2 — Eletromagnetismo & Relatividade
    if (p.includes('ohm') || p.includes('resistor') || p.includes('corrente') || p.includes('voltagem')) {
      return 'Pela Lei de Ohm (V = R · I), a corrente I é a tensão V dividida pela resistência R — por exemplo, 20 V em 10 Ω dá 2 Ampères! A resistência dificulta a passagem dos elétrons, controlando a corrente e transformando energia elétrica em calor.';
    }
    if (p.includes('faraday') || p.includes('gerador') || p.includes('ima') || p.includes('bobina')) {
      return 'Pela Lei de Faraday, não basta deixar um ímã parado perto de uma bobina: você precisa VARIAR o fluxo magnético (girando ou movendo o ímã) para induzir corrente elétrica! E nas ondas, v = λ · f: se a frequência dobra com a mesma velocidade, o comprimento de onda cai pela metade.';
    }
    if (p.includes('relativid') || p.includes('einstein') || p.includes('luz') || p.includes('mc2') || p.includes('tempo')) {
      return 'Na Relatividade Especial de Einstein, a velocidade da luz (c) é idêntica para todo mundo! Por isso, numa nave quase à velocidade da luz, o tempo passa mais devagar em relação à Terra (dilatação temporal). E E = m·c² revela que massa e energia são equivalentes: pouca massa guarda energia gigantesca!';
    }

    // Tema 1 — Newton & Energia
    if (p.includes('inercia') || p.includes('freia') || p.includes('1a lei') || p.includes('primeira') || p.includes('newton')) {
      return 'A 1ª Lei de Newton (Inércia) diz que todo corpo tende a continuar no seu estado de movimento ou repouso. Quando o carro freia, os freios param o carro, mas você sem cinto tende a seguir na mesma velocidade para frente! Já a 2ª Lei (F = m·a) diz que quanto maior a massa, menor a aceleração para a mesma força.';
    }
    if (p.includes('forca') || p.includes('aceler') || p.includes('massa') || p.includes('f=ma')) {
      return 'Na 2ª Lei de Newton (F = m · a), se você aplica 20 N em 5 kg, a aceleração é a = 20/5 = 4 m/s². Se dobrar a massa para 10 kg mantendo os mesmos 20 N, a aceleração cai pela metade (2 m/s²), pois aceleração e massa são inversamente proporcionais!';
    }
    if (p.includes('energia') || p.includes('cinetica') || p.includes('potencial') || p.includes('bola')) {
      return 'Na conservação da energia mecânica, ao jogar uma bola para cima ela vai freando — então a energia cinética diminui até zerar no topo — e toda essa energia vira energia potencial gravitacional (m·g·h), que volta a virar movimento na descida!';
    }

    return `Excelente pergunta sobre ${tema.titulo}! Lembre-se dos pilares deste tema: ${tema.formulasLousa.slice(0, 2).join(' · ')}. Se quiser, clique em uma das dúvidas rápidas ou coloque sua chave Gemini na engrenagem ⚙️ para debatermos com voz em tempo real!`;
  }

  // ====================================================================================================
  // Renderização UI (Painel da Escola + Modal Folha Pautada)
  // ====================================================================================================
  _bindUI() {
    document.querySelector('#hud-escola-fisica .del-topo')?.addEventListener('click', e => {
      if (e.target.closest('#esc-btn-prova-mini')) return;
      this._painelAberto = !this._painelAberto;
      this._renderPainel();
    });
    document.getElementById('esc-btn-prova-mini')?.addEventListener('click', e => {
      e.stopPropagation();
      this.fecharPainel();
      this.abrirFolhaProva();
    });
    document.getElementById('esc-btn-reforco')?.addEventListener('click', () => {
      this.fecharPainel();
      this.iniciarReforco();
    });
    document.getElementById('esc-btn-prova')?.addEventListener('click', () => {
      this.fecharPainel();
      this.abrirFolhaProva();
    });

    document.getElementById('prova-btn-fechar')?.addEventListener('click', () => this.fecharFolhaProva());
    this.elModalProva?.addEventListener('click', e => {
      if (e.target === this.elModalProva) this.fecharFolhaProva();
    });
    document.getElementById('prova-btn-entregar')?.addEventListener('click', () => this.entregarProva());
    document.getElementById('prova-btn-reforco')?.addEventListener('click', () => {
      this.fecharFolhaProva();
      this.iniciarReforco();
    });
    document.getElementById('prova-btn-proximo')?.addEventListener('click', () => {
      const prox = Math.min(TEMAS_FISICA.length - 1, this.estadoSalvo.temaAtualIdx + 1);
      this.fecharFolhaProva();
      this.selecionarTema(prox);
      this.iniciarReforco();
    });
  }

  _renderPainel() {
    if (!this.elPainel) return;
    this.elPainel.classList.toggle('oculto', !this._naEscola);
    if (!this._naEscola) return;

    this.elPainel.classList.toggle('recolhido', !this._painelAberto);
    const corpo = document.getElementById('esc-fisica-corpo');
    const toggleBtn = document.getElementById('esc-fisica-toggle');
    const labelEl = document.getElementById('esc-fisica-label');
    const tema = this.obterTemaAtual();
    if (labelEl) {
      labelEl.textContent = `🔬 Física · Tema ${tema.nivel}/3${tema.nivel === 3 ? ' ⚛️' : ''}`;
    }
    if (corpo) corpo.classList.toggle('oculto', !this._painelAberto);
    if (toggleBtn) toggleBtn.textContent = this._painelAberto ? '✕' : '▾';

    const abasEl = document.getElementById('esc-temas-abas');
    if (abasEl) {
      abasEl.innerHTML = '';
      TEMAS_FISICA.forEach((t, i) => {
        const bloq = i > this.estadoSalvo.temaDesbloqueado;
        const nota = this.estadoSalvo.notas[t.id];
        const passou = nota !== undefined && nota >= 6.0;
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `esc-tema-aba${i === this.estadoSalvo.temaAtualIdx ? ' ativa' : ''}${passou ? ' aprovado' : ''}${bloq ? ' bloqueado' : ''}`;
        btn.textContent = `${bloq ? '🔒 ' : (passou ? '✅ ' : '')}Tema ${t.nivel}${t.nivel === 3 ? ' ⚛️' : ''}`;
        btn.title = `${t.titulo} (${t.dificuldade})`;
        btn.onclick = () => this.selecionarTema(i);
        abasEl.appendChild(btn);
      });
    }

    const titEl = document.getElementById('esc-tema-titulo');
    const difEl = document.getElementById('esc-tema-dif');
    const resEl = document.getElementById('esc-tema-resumo');
    const pergsEl = document.getElementById('esc-tema-perguntas');
    const statusEl = document.getElementById('esc-tema-status');

    if (titEl) titEl.textContent = tema.titulo;
    if (difEl) {
      difEl.textContent = `Nível ${tema.nivel}/3 · ${tema.dificuldade} · +${tema.pontos} pts`;
      difEl.className = `esc-dif-badge${tema.nivel === 3 ? ' quantico' : ''}`;
    }
    if (resEl) {
      resEl.innerHTML = '';
      for (const r of tema.resumoReforco) {
        const li = document.createElement('li');
        li.textContent = r;
        resEl.appendChild(li);
      }
    }
    if (pergsEl) {
      pergsEl.innerHTML = '';
      for (const p of tema.perguntasRapidas) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'esc-perg-btn';
        b.textContent = `💬 ${p}`;
        b.onclick = () => {
          this.fecharPainel();
          this.onPerguntaRapida(p);
        };
        pergsEl.appendChild(b);
      }
    }
    if (statusEl) {
      const nota = this.estadoSalvo.notas[tema.id];
      if (nota !== undefined && nota >= 6.0) {
        statusEl.className = 'del-status-box ok';
        statusEl.textContent = `✅ Aprovado · Melhor nota: ${nota.toFixed(1)}/10`;
      } else if (nota !== undefined) {
        statusEl.className = 'del-status-box';
        statusEl.textContent = `📝 Última nota: ${nota.toFixed(1)}/10 (mín. 6,0) · Faça reforço e tente de novo!`;
      } else {
        statusEl.className = 'del-status-box';
        statusEl.textContent = '🎓 Debata no reforço com o Prof. Henrique e escreva a prova na folha.';
      }
    }
  }

  _renderFolhaProva() {
    const tema = this.obterTemaAtual();
    const res = this._ultimoResultado?.temaId === tema.id ? this._ultimoResultado : null;
    const salvas = this.estadoSalvo.ultimasRespostas[tema.id] || {};

    const badgeEl = document.getElementById('prova-tema-badge');
    const titEl = document.getElementById('prova-tema-titulo');
    const subEl = document.getElementById('prova-subtitulo');
    const seloEl = document.getElementById('prova-selo-nota');
    const questoesEl = document.getElementById('prova-questoes');
    const fbGeralEl = document.getElementById('prova-feedback-geral');
    const btnProx = document.getElementById('prova-btn-proximo');

    if (badgeEl) {
      badgeEl.textContent = `TEMA ${tema.nivel}/3 · ${tema.dificuldade.toUpperCase()}`;
      badgeEl.className = `prova-badge${tema.nivel === 3 ? ' quantico' : ''}`;
    }
    if (titEl) titEl.textContent = `Prova Escrita de Física: ${tema.titulo}`;
    if (subEl) subEl.textContent = `Prof. Henrique Almeida · ${tema.questoes.length} questões dissertativas (média 6,0 · vale +${tema.pontos} pts)`;

    if (seloEl) {
      if (res) {
        seloEl.classList.remove('oculto');
        seloEl.classList.toggle('aprovado', res.aprovado);
        seloEl.innerHTML = `<strong>${res.notaTotal.toFixed(1)}</strong><span>/ 10 · ${res.aprovado ? 'APROVADO' : 'REVISAR'}</span>`;
      } else {
        seloEl.classList.add('oculto');
      }
    }

    if (questoesEl) {
      questoesEl.innerHTML = '';
      tema.questoes.forEach((q, idx) => {
        const itemRes = res?.itens?.find(x => x.id === q.id);
        const box = document.createElement('div');
        box.className = 'folha-questao';

        const enun = document.createElement('div');
        enun.className = 'folha-enunciado';
        enun.innerHTML = `<b>${idx + 1}. (${q.peso.toFixed(1)} pts)</b> ${q.enunciado}`;

        const ta = document.createElement('textarea');
        ta.id = `prova-resp-${q.id}`;
        ta.className = 'folha-resposta';
        ta.rows = 3;
        ta.placeholder = q.placeholder;
        ta.value = salvas[q.id] || '';
        ta.addEventListener('input', () => {
          if (!this.estadoSalvo.ultimasRespostas[tema.id]) this.estadoSalvo.ultimasRespostas[tema.id] = {};
          this.estadoSalvo.ultimasRespostas[tema.id][q.id] = ta.value;
        });

        box.append(enun, ta);

        if (itemRes) {
          const corr = document.createElement('div');
          corr.className = `questao-correcao ${itemRes.ok ? 'ok' : 'err'}`;
          corr.innerHTML = `<b>${itemRes.ok ? '✓' : '✗'} ${itemRes.nota.toFixed(1)} / ${q.peso.toFixed(1)} pts:</b> ${itemRes.feedback}`;
          box.appendChild(corr);
        }

        questoesEl.appendChild(box);
      });
    }

    if (fbGeralEl) {
      if (res) {
        fbGeralEl.classList.remove('oculto');
        fbGeralEl.className = `prova-fb-geral ${res.aprovado ? 'ok' : 'err'}`;
        fbGeralEl.textContent = `👨‍🏫 Prof. Henrique: "${res.comentarioGeral}"`;
      } else {
        fbGeralEl.classList.add('oculto');
      }
    }

    if (btnProx) {
      const temProximoDesbloqueado =
        this.estadoSalvo.temaAtualIdx < TEMAS_FISICA.length - 1 &&
        this.estadoSalvo.temaDesbloqueado > this.estadoSalvo.temaAtualIdx;
      btnProx.classList.toggle('oculto', !temProximoDesbloqueado);
      if (temProximoDesbloqueado) {
        const proxTema = TEMAS_FISICA[this.estadoSalvo.temaAtualIdx + 1];
        btnProx.textContent = `🚀 Avançar para Tema ${proxTema.nivel}: ${proxTema.titulo}`;
      }
    }
  }

  estado() {
    const tema = this.obterTemaAtual();
    return {
      naEscola: this._naEscola,
      painelAberto: this._painelAberto,
      temaAtualIdx: this.estadoSalvo.temaAtualIdx,
      temaDesbloqueado: this.estadoSalvo.temaDesbloqueado,
      temaAtual: {
        id: tema.id,
        nivel: tema.nivel,
        titulo: tema.titulo,
        dificuldade: tema.dificuldade,
      },
      notas: { ...this.estadoSalvo.notas },
      provaAberta: !this.elModalProva?.classList.contains('oculto'),
      ultimoResultado: this._ultimoResultado,
    };
  }
}
