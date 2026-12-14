// Cérebro plástico do bandido (missão "Refém na Rotatória").
// Só lógica (sem Three.js nem DOM), para ser testado no Node.
//  - SENTIDOS: o que o jogador faz (fala com calma, fala da filha, ameaça, atira perto, chega correndo, fica em silêncio…);
//  - EMOÇÕES: confiança, medo, raiva, curiosidade e cansaço, de 0 a 1;
//  - PESOS: quanto cada sentido mexe em cada emoção. Começam com valores sensatos e MUDAM com a experiência
//    (plasticidade hebbiana: a ligação usada que produziu uma emoção forte fica mais forte) e voltam devagar ao normal (esquecer/perdoar);
//  - MEMÓRIAS: até 5 lembranças marcantes do jogador, que também se apagam com o tempo;
//  - fica salvo no aparelho (localStorage), então cada jogador acaba criando um bandido diferente.
// O Gemini Live continua sendo a voz: ele só recebe o estado em números entre colchetes (nunca palavras de emoção).

export { lim };
export const EMOCOES = ['confianca', 'medo', 'raiva', 'curiosidade', 'cansaco'];
const COD = { confianca: 'C', medo: 'M', raiva: 'R', curiosidade: 'Q', cansaco: 'K' };
export const REPOUSO = { confianca: 0.15, medo: 0.55, raiva: 0.45, curiosidade: 0.25, cansaco: 0 };

//                         confiança  medo   raiva  curiosidade  cansaço
export const PESOS_INICIAIS = {
  falou_calmo:          [ 0.10,     -0.08, -0.08,  0.04,        0    ],
  empatia:              [ 0.12,     -0.06, -0.10,  0.08,        0    ],
  falou_da_familia:     [ 0.16,     -0.04, -0.08,  0.12,        0.04 ],
  deu_garantia:         [ 0.14,     -0.12, -0.04,  0.04,        0    ],
  ofereceu_saida:       [ 0.14,     -0.08, -0.04,  0.10,        0    ],
  pediu_refem:          [ 0.06,      0.02,  0.02,  0.02,        0.02 ],
  ameacou:              [-0.25,      0.20,  0.28, -0.05,        0    ],
  xingou:               [-0.15,      0.05,  0.25, -0.05,        0    ],
  atirou_perto:         [-0.25,      0.45,  0.15, -0.10,        0    ],
  arma_na_mao:          [-0.05,      0.08,  0.04,  0,           0    ],   // contínuo (por segundo)
  chegou_perto_rapido:  [-0.10,      0.18,  0.10,  0,           0    ],
  silencio_longo:       [-0.02,      0.04,  0.03, -0.03,        0.02 ],   // contínuo (por segundo)
};
export const SENTIDOS = Object.keys(PESOS_INICIAIS);

// do texto da negociação (temas de avaliarFala) para os sentidos
export const TEMA_PARA_SENTIDO = { calma: 'falou_calmo', empatia: 'empatia', nome: 'empatia', oferta: 'empatia', familia: 'falou_da_familia', garantia: 'deu_garantia', saida: 'ofereceu_saida', pedido: 'pediu_refem' };

// lembranças: o que fica marcado e o texto curto que vai para o modelo
const MARCANTE = { atirou_perto: 'atirou-perto', ameacou: 'ameacou', xingou: 'xingou', falou_da_familia: 'falou-da-bia', deu_garantia: 'prometeu-ninguem-atira', ofereceu_saida: 'ofereceu-advogado', rendeu: 'me-rendi-antes', panico: 'perdi-a-cabeca' };

const TAXA_HEBB = 0.35;        // quanto um peso usado se fortalece
const LIMITE_PESO = 2.2;       // um peso pode crescer até 2,2× o inicial
const ESQUECE_EMO = 0.018;     // por segundo: emoções voltando ao repouso
const ESQUECE_PESO = 0.0015;   // por segundo: pesos voltando ao inicial
const CANSACO_POR_SEG = 0.0035;
// MÁGOA: confiança quebrada. Cada traição (ameaça, xingamento, tiro perto) deixa uma ferida que demora a fechar:
// enquanto ela existe, promessas valem menos, ele exige mais conversa para se render e uma nova traição dói em dobro.
export const FERE = { ameacou: 0.35, xingou: 0.2, atirou_perto: 0.5, chegou_perto_rapido: 0.08 };
const CURA_POR_FALA_BOA = 0.02;    // cada atitude boa fecha um pouco a ferida
const CURA_POR_SEG = 0.0012;       // e o tempo também, bem devagar
export const CHAVE = 'hryz_cerebro_bandido_v1';

const lim = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

/** configuração de um cérebro. A 1ª emoção é a de "confiar/gostar" (é a que a mágoa amortece). */
export const CFG_BANDIDO = {
  emocoes: EMOCOES, cod: COD, repouso: REPOUSO, pesos: PESOS_INICIAIS, marcante: MARCANTE, fere: FERE, chave: CHAVE,
  crescem: { cansaco: CANSACO_POR_SEG },          // emoções que só sobem com o tempo (não voltam ao repouso)
  aoCarregar(c, tem) {
    c.emo.cansaco = 0;
    if (tem('atirou-perto')) c.emo.medo = lim(c.emo.medo + 0.15);
    if (tem('ameacou') || tem('xingou')) c.emo.raiva = lim(c.emo.raiva + 0.1);
    if (tem('me-rendi-antes')) c.emo.confianca = lim(c.emo.confianca + 0.1);
  },
};

export class CerebroPlastico {
  constructor(armazem = null, cfg = CFG_BANDIDO) {
    this.armazem = armazem;          // objeto tipo localStorage (ou null: não salva)
    this.cfg = cfg;
    this.pesos = Object.fromEntries(Object.keys(cfg.pesos).map(s => [s, cfg.pesos[s].slice()]));
    this.emo = { ...cfg.repouso };
    this.memorias = [];              // [{ id, forca }]
    this.magoa = 0;                  // 0 a 1: confiança quebrada
    this.missoes = 0;
    this._acum = 0;
  }

  /** um estímulo de intensidade x (0..1, ou dt para os contínuos). Muda as emoções e fortalece a ligação usada. */
  perceber(sentido, x = 1) {
    const w = this.pesos[sentido]; if (!w || !(x > 0)) return;
    const { emocoes, pesos: P0, fere: FER, marcante } = this.cfg;
    const fere = FER[sentido] || 0;
    if (fere) this.magoa = lim(this.magoa + fere * x * (1 + this.magoa));          // traição em cima de mágoa dói mais
    else if (w[0] > 0 && x >= 0.5) this.magoa = lim(this.magoa - CURA_POR_FALA_BOA * x);
    emocoes.forEach((e, k) => {
      let d = w[k] * x;
      if (k === 0 && d > 0) d *= 1 - 0.7 * this.magoa;                              // magoado, ele acredita menos no que ouve
      if (!d) return;
      this.emo[e] = lim(this.emo[e] + d);
      // Hebb: a ligação que acabou de produzir uma emoção forte fica mais forte (no mesmo sentido em que já age)
      const w0 = P0[sentido][k], forca = d > 0 ? this.emo[e] : 1 - this.emo[e];
      const novo = w[k] + Math.sign(w0) * TAXA_HEBB * Math.abs(w0) * x * forca;
      w[k] = w0 > 0 ? Math.min(novo, w0 * LIMITE_PESO) : Math.max(novo, w0 * LIMITE_PESO);
    });
    if (marcante[sentido] && x >= 0.5) this.lembrar(marcante[sentido]);
  }

  lembrar(id, forca = 1) {
    const m = this.memorias.find(m => m.id === id);
    if (m) m.forca = Math.min(1.5, m.forca + forca * 0.5);
    else this.memorias.push({ id, forca });
    this.memorias.sort((a, b) => b.forca - a.forca);
    this.memorias.length = Math.min(this.memorias.length, 5);
  }

  /** esquecimento lento e cansaço do cerco (chamar algumas vezes por segundo) */
  atualizar(dt) {
    if (!(dt > 0)) return;
    const { emocoes, repouso, pesos: P0, crescem } = this.cfg;
    for (const e of emocoes) {
      if (crescem[e]) this.emo[e] = lim(this.emo[e] + crescem[e] * dt);
      else this.emo[e] += (repouso[e] - this.emo[e]) * Math.min(1, (this.cfg.esquece?.[e] ?? ESQUECE_EMO) * dt);
    }
    this.magoa = lim(this.magoa - CURA_POR_SEG * dt);
    for (const s in P0) this.pesos[s].forEach((v, k) => { this.pesos[s][k] = v + (P0[s][k] - v) * Math.min(1, ESQUECE_PESO * dt); });
    for (const m of this.memorias) m.forca -= 0.002 * dt;
    this.memorias = this.memorias.filter(m => m.forca > 0.15);
  }

  /** a intenção que as emoções sugerem (só muda o tom: não cria tiros nem mortes) */
  intencao() {
    const { confianca: c, medo: m, raiva: r, cansaco: k } = this.emo;
    if (this.magoa > 0.6 && c < 0.6) return 'desconfiar';
    if (c > 0.75 && r < 0.35) return 'render-se';
    if (r > 0.75) return 'atacar';
    if (m > 0.8 && c < 0.3) return 'fugir';
    if (c > 0.4 || k > 0.6) return 'negociar';
    return 'desconfiar';
  }

  /** quanto cada fala convence agora: raiva alta corta até 40%, confiança alta soma até 25% */
  fatorConvencimento() {
    const { confianca: c, raiva: r } = this.emo;
    const base = 1 + 0.25 * lim((c - 0.5) * 2) - 0.4 * lim((r - 0.5) * 2);
    return Math.max(0.3, base * (1 - 0.65 * this.magoa));                          // com mágoa, cada fala convence bem menos
  }
  /** falas a mais que ele exige antes de se render quando a confiança foi quebrada */
  rodadasExtras() { return Math.ceil(this.magoa * 5); }
  /** uma nova traição derruba mais a confiança */
  multQueda() { return 1 + this.magoa; }
  /** com medo muito alto, provocar o leva ao pânico mais cedo */
  limitePanico() { return this.emo.medo > 0.8 ? 15 : 5; }

  /** linha curta, só números e códigos, para ir entre colchetes ao modelo */
  resumoParaModelo() {
    const n = this.cfg.emocoes.map(e => this.cfg.cod[e] + Math.round(this.emo[e] * 100)).join(' ') + (this.magoa > 0.05 ? ' F' + Math.round(this.magoa * 100) : '');
    const lem = this.memorias.slice(0, 3).map(m => m.id).join(',');
    return `[${n}${lem ? ' lembra:' + lem : ''}]`;
  }

  // ------------------------------------------------------------------ memória no aparelho
  carregar() {
    try {
      const { emocoes, repouso, pesos: P0, chave } = this.cfg;
      const d = JSON.parse(this.armazem?.getItem(chave) || 'null');
      if (!d || d.v !== 1) return false;
      for (const s in P0) if (Array.isArray(d.pesos?.[s])) this.pesos[s] = P0[s].map((w0, k) => w0 + ((+d.pesos[s][k] || w0) - w0) * 0.5);
      for (const e of emocoes) if (typeof d.emo?.[e] === 'number') this.emo[e] = repouso[e] + (lim(d.emo[e]) - repouso[e]) * 0.3;
      this.magoa = lim(+d.magoa || 0) * 0.6;                                        // a ferida atravessa missões, mais fraca
      this.memorias = (d.memorias || []).filter(m => m && typeof m.id === 'string').map(m => ({ id: m.id, forca: (+m.forca || 0) * 0.6 })).filter(m => m.forca > 0.15).slice(0, 5);
      this.missoes = +d.missoes || 0;
      // o que ele lembra muda como ele começa
      const tem = id => this.memorias.some(m => m.id === id);
      this.cfg.aoCarregar?.(this, tem);
      return true;
    } catch { return false; }
  }
  salvar(desfecho = null) {
    if (desfecho && this.cfg.marcante[desfecho]) this.lembrar(this.cfg.marcante[desfecho], 1.2);
    try {
      this.armazem?.setItem(this.cfg.chave, JSON.stringify({ v: 1, pesos: this.pesos, emo: this.emo, magoa: this.magoa, memorias: this.memorias, missoes: this.missoes + 1 }));
      return true;
    } catch { return false; }
  }
  apagar() { try { this.armazem?.removeItem(this.cfg.chave); } catch { /* sem armazenamento: nada a apagar */ } }
}
