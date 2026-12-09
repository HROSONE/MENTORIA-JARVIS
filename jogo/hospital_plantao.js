// Sistema do Plantão de Emergência do Hospital Hryz (Dr. Gabriel Costa):
// - 3 casos médicos reais com sinais vitais no Monitor ECG 3D: Hipoglicemia, Anafilaxia e Parada Cardiorrespiratória
// - Conduta errada explica o risco clínico sem encerrar o caso para o jogador aprender e escolher o procedimento correto
// - Check-up completo (❤️ Curar 100%) recupera a vida do jogador na hora

const STORAGE_HOSPITAL = 'hryz_hospital_plantao_v1';

function normTxt(s = '') {
  return String(s)
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

export const CASOS_HOSPITAL = [
  {
    id: 'hipoglicemia',
    nivel: 1,
    gravidade: 'Urgência',
    pontos: 150,
    titulo: 'Corredor com Hipoglicemia na Avenida',
    paciente: 'Lucas R. · 24 anos',
    resumo: 'Chegou da corrida na avenida com tremor, suor frio, confusão mental e glicemia capilar de 46 mg/dL.',
    sinaisCriticos: { bpm: 112, spo2: 98, pa: '104/68', detalhe: 'Glicemia 46 mg/dL · Suor frio' },
    sinaisEstavel: { bpm: 74, spo2: 99, pa: '118/76', detalhe: 'Glicemia 96 mg/dL · Estável' },
    correta: 'glicose',
    opcoes: [
      {
        id: 'glicose',
        texto: '💧 Administrar glicose (oral/IV) e monitorar glicemia',
        correta: true,
        feedback: 'Conduta perfeita! Na hipoglicemia (< 70 mg/dL), repor glicose imediatamente protege o cérebro e normaliza os sinais vitais.',
      },
      {
        id: 'insulina',
        texto: '💉 Aplicar insulina rápida na veia',
        correta: false,
        feedback: '⚠️ Risco grave! Insulina reduz ainda mais a glicose no sangue — com 46 mg/dL isso causaria coma hipoglicêmico!',
      },
      {
        id: 'aguardar',
        texto: '⏳ Apenas aguardar 40 min sem reposição',
        correta: false,
        feedback: '⚠️ Perigoso! O cérebro depende de glicose contínua; esperar com 46 mg/dL aumenta o risco de convulsão.',
      },
    ],
    perguntasRapidas: [
      'Dr., por que insulina pioraria hipoglicemia?',
      'Como identificar choque anafilático rápido?',
    ],
  },
  {
    id: 'anafilaxia',
    nivel: 2,
    gravidade: 'Grave',
    pontos: 250,
    titulo: 'Reação Alérgica Grave (Anafilaxia)',
    paciente: 'Mariana S. · 31 anos',
    resumo: 'Após ferroada no parque, apresenta inchaço nos lábios, chiado intenso para respirar, placas vermelhas e pressão caindo.',
    sinaisCriticos: { bpm: 138, spo2: 88, pa: '78/48', detalhe: 'Edema labial · Chiado intenso' },
    sinaisEstavel: { bpm: 78, spo2: 98, pa: '116/74', detalhe: 'Via aérea livre · Estável' },
    correta: 'adrenalina',
    opcoes: [
      {
        id: 'adrenalina',
        texto: '💉 Adrenalina IM imediata (coxa) + oxigênio',
        correta: true,
        feedback: 'Excelente! Epinefrina (adrenalina) intramuscular na coxa reverte o fechamento das vias aéreas e eleva a pressão em minutos.',
      },
      {
        id: 'pomada',
        texto: '🧴 Passar apenas pomada calmante na pele',
        correta: false,
        feedback: '⚠️ Insuficiente! Pomada tópica não abre brônquios nem corrige choque anafilático com SpO₂ 88% e pressão 78/48.',
      },
      {
        id: 'gelo',
        texto: '🧊 Aplicar gelo e liberar paciente para casa',
        correta: false,
        feedback: '⚠️ Alto risco! Anafilaxia pode fechar a glote em minutos sem adrenalina e oxigenação assistida.',
      },
    ],
    perguntasRapidas: [
      'Por que a adrenalina é a 1ª escolha na anafilaxia?',
      'O que fazer primeiro em parada cardíaca?',
    ],
  },
  {
    id: 'parada_rcp',
    nivel: 3,
    gravidade: 'Crítico',
    pontos: 350,
    titulo: 'Parada Cardiorrespiratória no Estádio',
    paciente: 'Carlos M. · 52 anos',
    resumo: 'Desmaiou na arquibancada do estádio sem responder e sem pulso palpável. Monitor acusa Fibrilação Ventricular.',
    sinaisCriticos: { bpm: 176, spo2: 82, pa: 'Sem pulso', detalhe: 'Fibrilação Ventricular · Inconsciente' },
    sinaisEstavel: { bpm: 72, spo2: 98, pa: '120/78', detalhe: 'Ritmo sinusal restaurado · Estável' },
    correta: 'rcp_dea',
    opcoes: [
      {
        id: 'rcp_dea',
        texto: '⚡ Iniciar RCP (100–120/min) + choque com DEA imediato',
        correta: true,
        feedback: 'Salvou uma vida! Compressões torácicas contínuas mantêm perfusão cerebral enquanto o DEA reverte a Fibrilação Ventricular.',
      },
      {
        id: 'agua',
        texto: '🥤 Tentar dar água para o paciente engolir',
        correta: false,
        feedback: '⚠️ Nunca dê líquidos a alguém inconsciente! Além de causar engasgo/aspiração, cada minuto sem RCP reduz ~10% a chance de sobrevida.',
      },
      {
        id: 'esperar_ecg',
        texto: '🛏️ Deitar de lado e esperar 15 min sem compressões',
        correta: false,
        feedback: '⚠️ Conduta fatal! Sem pulso e em Fibrilação Ventricular, o coração precisa de RCP + desfibrilação imediata.',
      },
    ],
    perguntasRapidas: [
      'Qual a frequência certa das compressões na RCP?',
      'Dr., posso fazer meu check-up e curar minha vida?',
    ],
  },
];

export class GerenciadorHospitalPlantao {
  constructor(opc = {}) {
    this.interiores = opc.interiores || null;
    this.toast = opc.toast || (() => {});
    this.darPontos = opc.darPontos || (() => {});
    this.curarJogador = opc.curarJogador || (() => {});
    this.onIniciarConsulta = opc.onIniciarConsulta || (() => {});
    this.onPerguntaRapida = opc.onPerguntaRapida || (() => {});
    this.onCasoResolvido = opc.onCasoResolvido || (() => {});

    this.estadoSalvo = this._carregar();
    this._painelAberto = false;
    this._noHospital = false;
    this._ultimoFeedback = null;

    this.elPainel = document.getElementById('hud-hospital-plantao');
    this._bindUI();
    this.interiores?.atualizarMonitorHospital?.(this.obterCasoAtivo(), this.estadoSalvo);
    this._renderPainel();
  }

  _carregar() {
    const padrao = {
      casoAtivoId: CASOS_HOSPITAL[0].id,
      resolvidos: {},
      pontuou: {},
    };
    try {
      const raw = JSON.parse(localStorage.getItem(STORAGE_HOSPITAL) || 'null');
      if (!raw || typeof raw !== 'object') return padrao;
      return {
        casoAtivoId: CASOS_HOSPITAL.some(c => c.id === raw.casoAtivoId) ? raw.casoAtivoId : CASOS_HOSPITAL[0].id,
        resolvidos: raw.resolvidos && typeof raw.resolvidos === 'object' ? raw.resolvidos : {},
        pontuou: raw.pontuou && typeof raw.pontuou === 'object' ? raw.pontuou : {},
      };
    } catch (_) {
      return padrao;
    }
  }

  _salvar() {
    try {
      localStorage.setItem(STORAGE_HOSPITAL, JSON.stringify(this.estadoSalvo));
    } catch (_) {}
  }

  obterCasoAtivo() {
    return CASOS_HOSPITAL.find(c => c.id === this.estadoSalvo.casoAtivoId) || CASOS_HOSPITAL[0];
  }

  selecionarCaso(id) {
    if (!CASOS_HOSPITAL.some(c => c.id === id)) return false;
    this.estadoSalvo.casoAtivoId = id;
    this._ultimoFeedback = null;
    this._salvar();
    this.interiores?.atualizarMonitorHospital?.(this.obterCasoAtivo(), this.estadoSalvo);
    this._renderPainel();
    return true;
  }

  definirNoHospital(ativo) {
    this._noHospital = !!ativo;
    if (!this._noHospital) this._painelAberto = false;
    else this.interiores?.atualizarMonitorHospital?.(this.obterCasoAtivo(), this.estadoSalvo);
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

  fazerCheckupJogador() {
    this.curarJogador();
    this.toast('❤️ Check-up completo no Hospital Hryz! Vida restaurada para 100%.');
    this.onCasoResolvido(this.obterCasoAtivo(), { checkup: true });
  }

  iniciarConsulta() {
    const caso = this.obterCasoAtivo();
    this.fecharPainel();
    const resolvido = !!this.estadoSalvo.resolvidos[caso.id];
    const fala = resolvido
      ? `Aqui no Hospital Hryz está tudo sob controle com "${caso.titulo}"! Quer revisar condutas de emergência ou fazer seu check-up completo?`
      : `Bem-vindo ao plantão! Temos uma emergência ativa: "${caso.titulo}" (${caso.sinaisCriticos.detalhe}). Pode me perguntar o que quiser antes de escolher a conduta na maca!`;
    this.onIniciarConsulta(caso, fala);
  }

  aplicarConduta(casoId, opcaoId) {
    const caso = CASOS_HOSPITAL.find(c => c.id === casoId) || this.obterCasoAtivo();
    const op = caso.opcoes.find(o => o.id === opcaoId);
    if (!caso || !op) return { ok: false };

    if (!op.correta) {
      this._ultimoFeedback = { casoId: caso.id, ok: false, texto: op.feedback };
      this.toast(op.feedback);
      this._renderPainel();
      return { ok: false, feedback: op.feedback };
    }

    this.estadoSalvo.resolvidos[caso.id] = op.id;
    let pontosGanhos = 0;
    if (!this.estadoSalvo.pontuou[caso.id]) {
      this.estadoSalvo.pontuou[caso.id] = true;
      pontosGanhos = caso.pontos;
      this.darPontos(caso.pontos);
    }
    this.curarJogador();
    this._ultimoFeedback = { casoId: caso.id, ok: true, texto: op.feedback };
    this._salvar();

    this.toast(
      pontosGanhos > 0
        ? `🏥 Paciente estabilizado! +${pontosGanhos} pts · Vida 100%!`
        : `🏥 "${caso.titulo}" estabilizado! Vida restaurada.`
    );

    if (window.innerWidth <= 900 || window.innerHeight <= 540 || document.body.classList.contains('modo-touch')) {
      this._painelAberto = false;
    }

    this.interiores?.atualizarMonitorHospital?.(caso, this.estadoSalvo);
    this._renderPainel();
    this.onCasoResolvido(caso, { ok: true, opcao: op, pontosGanhos });
    return { ok: true, feedback: op.feedback, pontosGanhos };
  }

  reabrirCaso(casoId) {
    const caso = CASOS_HOSPITAL.find(c => c.id === casoId) || this.obterCasoAtivo();
    if (!caso) return;
    delete this.estadoSalvo.resolvidos[caso.id];
    this._ultimoFeedback = null;
    this._salvar();
    this.interiores?.atualizarMonitorHospital?.(caso, this.estadoSalvo);
    this._renderPainel();
  }

  responderConsultaPreview(pergunta) {
    const p = normTxt(pergunta);
    const caso = this.obterCasoAtivo();

    if (p.includes('insulina') || p.includes('hipoglic') || p.includes('glicose') || p.includes('acucar')) {
      return 'Na hipoglicemia (46 mg/dL), já falta açúcar no sangue! Dar insulina derrubaria ainda mais a glicemia causando coma — a conduta certa é repor glicose (oral se consciente ou IV) imediatamente e monitorar.';
    }
    if (p.includes('anafil') || p.includes('adrenalin') || p.includes('epinefrin') || p.includes('alerg') || p.includes('chiado') || p.includes('glote')) {
      return 'Na anafilaxia com inchaço e chiado, a adrenalina (epinefrina) intramuscular na lateral da coxa é a 1ª escolha absoluta: ela contrai vasos, sobe a pressão e abre os brônquios muito mais rápido que qualquer antialérgico ou pomada.';
    }
    if (p.includes('parada') || p.includes('rcp') || p.includes('dea') || p.includes('desfibr') || p.includes('compress') || p.includes('fibril')) {
      return 'Em parada cardiorrespiratória por Fibrilação Ventricular, faça compressões torácicas fortes no centro do peito a 100–120/min (profundidade 5–6 cm) sem interrupção e aplique o DEA assim que chegar. Nunca dê água a alguém desacordado!';
    }
    if (p.includes('check') || p.includes('curar') || p.includes('vida') || p.includes('machuc') || p.includes('ferid')) {
      return 'Sempre que tomar dano de tiro, queda ou do T. rex lá fora, pode passar aqui comigo ou clicar no ❤️ lá no topo do prontuário que eu restauro 100% da sua vida na hora!';
    }
    if (p.includes('pressao') || p.includes('spo2') || p.includes('oxigen') || p.includes('sinais')) {
      return `Olha o Monitor ECG na parede: no caso "${caso.titulo}", observamos ${caso.sinaisCriticos.bpm} BPM, SpO₂ ${caso.sinaisCriticos.spo2}% e PA ${caso.sinaisCriticos.pa} (${caso.sinaisCriticos.detalhe}).`;
    }
    return `Aqui é o Dr. Gabriel! No momento avaliamos "${caso.titulo}" (${caso.sinaisCriticos.detalhe}). Pode perguntar sobre hipoglicemia, anafilaxia, RCP/DEA ou pedir seu check-up de vida!`;
  }

  _bindUI() {
    document.querySelector('#hud-hospital-plantao .del-topo')?.addEventListener('click', e => {
      if (e.target.closest('#hosp-btn-curar-mini')) return;
      this._painelAberto = !this._painelAberto;
      this._renderPainel();
    });
    document.getElementById('hosp-btn-curar-mini')?.addEventListener('click', e => {
      e.stopPropagation();
      this.fazerCheckupJogador();
    });
    document.getElementById('hosp-btn-curar')?.addEventListener('click', () => {
      this.fecharPainel();
      this.fazerCheckupJogador();
    });
    document.getElementById('hosp-btn-consulta')?.addEventListener('click', () => {
      this.iniciarConsulta();
    });
  }

  _renderPainel() {
    if (!this.elPainel) return;
    this.elPainel.classList.toggle('oculto', !this._noHospital);
    if (!this._noHospital) return;

    this.elPainel.classList.toggle('recolhido', !this._painelAberto);
    const corpo = document.getElementById('hosp-plantao-corpo');
    const toggleBtn = document.getElementById('hosp-plantao-toggle');
    const labelEl = document.getElementById('hosp-plantao-label');
    const abertos = CASOS_HOSPITAL.filter(c => !this.estadoSalvo.resolvidos[c.id]).length;

    if (labelEl) {
      labelEl.textContent = this._painelAberto
        ? '🏥 PLANTÃO · HOSPITAL HRYZ'
        : `🏥 Plantão (${abertos} aberto${abertos === 1 ? '' : 's'})`;
    }
    if (corpo) corpo.classList.toggle('oculto', !this._painelAberto);
    if (toggleBtn) toggleBtn.textContent = this._painelAberto ? '✕' : '▾';

    const abasEl = document.getElementById('hosp-casos-abas');
    if (abasEl) {
      abasEl.innerHTML = '';
      CASOS_HOSPITAL.forEach(c => {
        const res = !!this.estadoSalvo.resolvidos[c.id];
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `del-caso-aba${c.id === this.estadoSalvo.casoAtivoId ? ' ativa' : ''}${res ? ' fechado' : ''}`;
        btn.textContent = `${res ? '✅' : '🚨'} Caso #${c.nivel}`;
        btn.title = c.titulo;
        btn.onclick = () => this.selecionarCaso(c.id);
        abasEl.appendChild(btn);
      });
    }

    const caso = this.obterCasoAtivo();
    const resolvido = !!this.estadoSalvo.resolvidos[caso.id];
    const sig = resolvido ? caso.sinaisEstavel : caso.sinaisCriticos;

    const sinaisEl = document.getElementById('hosp-caso-sinais');
    const titEl = document.getElementById('hosp-caso-titulo');
    const resEl = document.getElementById('hosp-caso-resumo');
    const statusEl = document.getElementById('hosp-caso-status');
    const opsEl = document.getElementById('hosp-caso-opcoes');
    const pergsEl = document.getElementById('hosp-caso-perguntas');

    if (sinaisEl) {
      sinaisEl.textContent = `❤️ ${sig.bpm} BPM · 🫧 SpO₂ ${sig.spo2}% · 🩸 PA ${sig.pa}`;
      sinaisEl.className = `hosp-sinais-badge${resolvido ? ' estavel' : ''}`;
    }
    if (titEl) titEl.textContent = `${caso.titulo} (${caso.gravidade} · +${caso.pontos} pts)`;
    if (resEl) resEl.textContent = `${caso.paciente} — ${caso.resumo}`;

    if (statusEl) {
      statusEl.innerHTML = '';
      if (resolvido) {
        statusEl.className = 'del-status-box ok';
        const txt = document.createElement('span');
        txt.textContent = `✅ Estabilizado: ${sig.detalhe}`;
        const reb = document.createElement('button');
        reb.type = 'button';
        reb.className = 'del-reabrir-btn';
        reb.textContent = '↺ Reabrir';
        reb.onclick = () => this.reabrirCaso(caso.id);
        statusEl.append(txt, reb);
      } else if (this._ultimoFeedback?.casoId === caso.id && !this._ultimoFeedback.ok) {
        statusEl.className = 'del-status-box';
        statusEl.textContent = this._ultimoFeedback.texto;
      } else {
        statusEl.className = 'del-status-box';
        statusEl.textContent = `🚨 ${sig.detalhe} — debata com Dr. Gabriel ou escolha a conduta:`;
      }
    }

    if (opsEl) {
      opsEl.innerHTML = '';
      for (const o of caso.opcoes) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'del-prop-btn';
        b.textContent = o.texto;
        b.onclick = () => this.aplicarConduta(caso.id, o.id);
        opsEl.appendChild(b);
      }
    }

    if (pergsEl) {
      pergsEl.innerHTML = '';
      for (const p of caso.perguntasRapidas) {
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
  }

  estado() {
    const caso = this.obterCasoAtivo();
    return {
      noHospital: this._noHospital,
      painelAberto: this._painelAberto,
      casoAtivoId: this.estadoSalvo.casoAtivoId,
      casoAtivoTitulo: caso.titulo,
      resolvidos: Object.keys(this.estadoSalvo.resolvidos),
      totalCasos: CASOS_HOSPITAL.length,
    };
  }
}
