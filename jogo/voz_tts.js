// Voz avançada para NPCs de história (teste com o bandido da missão do refém).
//
// O Gemini Live decide o texto E a voz juntos, e a gente quase não controla como a frase soa. Aqui são duas etapas:
//   1) um modelo de texto escreve a fala (curta, no personagem) e diz COMO ela deve soar: o "tom"
//      ("sussurrando, com a voz embargada", "gritando de raiva", "cansado, quase sem fôlego");
//   2) o Gemini TTS fala o texto seguindo essa direção de voz.
// O áudio entra no canal espacial do NPC (mesmo motor do Live): volume por distância, estéreo e boca mexendo no rosto.
//
// Custo: duas chamadas por fala (texto ~1 s + voz ~2-4 s), então responde mais devagar que o Live. Em troca, o tom
// de cada frase é decidido pelo texto (e pelo jogo: confiança, ameaça, rendição), não pela sorte do modelo.
//
// EXPERIMENTAL e DESLIGADO por padrão (a voz do bandido é a do Gemini Live). Liga com ?tts (ou `vozAvancada: true` na config).
// Se algo falhar (sem rede, modelo errado, limite de uso), quem chama usa a frase pronta + voz do navegador.
// A chave vai só no cabeçalho `x-goog-api-key`, nunca na URL.

import { ConfigIA } from './ia_live.js';

const API = 'https://generativelanguage.googleapis.com/v1beta';
const PADRAO = { texto: 'gemini-2.5-flash', tts: 'gemini-2.5-flash-preview-tts' };   // nomes mudam: se der 404, descobre sozinho pela lista da conta
const Q = new URLSearchParams(location.search);

const REGRA_SAIDA = `

FORMATO DA RESPOSTA (obrigatório): um JSON com dois campos.
- "fala": o que você diz em voz alta, em português do Brasil. Uma ou duas frases curtas. Sem emojis, sem aspas, sem rubricas, sem palavrões nem xingamentos (use "pô", "droga", "caramba"), e sem anunciar o que sente.
- "tom": como a frase deve SOAR, escrito em INGLÊS, em até 10 palavras, como direção de voz (exemplos: "whispering, voice breaking", "shouting in anger, raspy voice", "slow, exhausted, out of breath", "wary, swallowing between words"). Varie conforme o que você sente e o que está dizendo. Nunca escreva o tom dentro da "fala".`;

export class VozAvancada {
  constructor(motorAudio) {
    this.motor = motorAudio;
    this.modelos = {
      texto: Q.get('modelotexto') || ConfigIA.obter().modeloTexto || PADRAO.texto,
      tts: Q.get('modelotts') || ConfigIA.obter().modeloTts || PADRAO.tts,
    };
    this.cache = new Map();
    this.falhas = 0;            // seguidas: com 3, descansa um minuto e o jogo volta para a voz comum
    this.pausaAte = 0;
    this.descoberto = false;
    this.ultimoErro = '';
    this.stats = { texto: 0, tts: 0, cache: 0, ultimoTextoMs: 0, ultimoTtsMs: 0 };
  }

  get ligada() { return !Q.has('semtts') && (Q.has('tts') || ConfigIA.obter().vozAvancada === true); }
  disponivel() { return this.ligada && ConfigIA.temChave() && performance.now() >= this.pausaAte; }

  _falhou(e) {
    this.falhas++; this.ultimoErro = e?.status ? `HTTP ${e.status}` : (e?.name === 'AbortError' ? 'demorou demais' : (e?.message || 'erro'));
    if (this.falhas >= 3) { this.pausaAte = performance.now() + 60000; this.falhas = 0; }
  }
  _ok() { this.falhas = 0; this.ultimoErro = ''; }

  async _post(modelo, corpo, ms) {
    const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), ms);
    try {
      const r = await fetch(`${API}/models/${modelo}:generateContent`, {
        method: 'POST', signal: ctl.signal,
        headers: { 'Content-Type': 'application/json', 'x-goog-api-key': ConfigIA.obter().apiKey },
        body: JSON.stringify(corpo),
      });
      if (!r.ok) { const e = new Error(`HTTP ${r.status}`); e.status = r.status; throw e; }
      return await r.json();
    } finally { clearTimeout(tm); }
  }

  /** o nome do modelo mudou ou não existe na conta: procura na lista da própria conta o TTS e o modelo de texto mais novos */
  async descobrir() {
    if (this.descoberto) return false;
    this.descoberto = true;
    try {
      const r = await fetch(`${API}/models?pageSize=200`, { headers: { 'x-goog-api-key': ConfigIA.obter().apiKey } });
      if (!r.ok) return false;
      const j = await r.json();
      const nomes = (j.models || []).filter(m => (m.supportedGenerationMethods || []).includes('generateContent')).map(m => String(m.name).replace(/^models\//, ''));
      const versao = n => parseFloat((n.match(/gemini-(\d+(?:\.\d+)?)/) || [0, 0])[1]);
      const melhor = arr => arr.sort((a, b) => versao(b) - versao(a) || a.length - b.length)[0];
      const tts = nomes.filter(n => /tts/.test(n)), ttsRapido = tts.filter(n => /flash/.test(n));
      const texto = nomes.filter(n => /flash/.test(n) && !/tts|live|audio|image|embedding|thinking|robotics|computer|exp|lite/.test(n));
      const t = melhor(ttsRapido.length ? ttsRapido : tts), x = melhor(texto);
      let mudou = false;
      if (t && t !== this.modelos.tts) { this.modelos.tts = t; mudou = true; }
      if (x && x !== this.modelos.texto) { this.modelos.texto = x; mudou = true; }
      return mudou;
    } catch (_) { return false; }
  }

  async _chamar(tipo, montar, ms) {
    try { return await this._post(this.modelos[tipo], montar(), ms); }
    catch (e) {
      if ((e.status === 404 || e.status === 400) && !this.descoberto && await this.descobrir()) return await this._post(this.modelos[tipo], montar(), ms);
      throw e;
    }
  }

  /** escreve a fala do personagem e o tom dela. historico: [{role:'user'|'model', parts:[{text}]}] */
  async gerarFala({ instrucao, historico = [], usuario }) {
    const t0 = performance.now();
    const montar = (semPensar = true) => () => ({
      systemInstruction: { parts: [{ text: instrucao + REGRA_SAIDA }] },
      contents: [...historico, { role: 'user', parts: [{ text: usuario }] }],
      generationConfig: {
        temperature: 0.95, maxOutputTokens: 400, responseMimeType: 'application/json',
        responseSchema: { type: 'OBJECT', properties: { fala: { type: 'STRING' }, tom: { type: 'STRING' } }, required: ['fala', 'tom'] },
        ...(semPensar ? { thinkingConfig: { thinkingBudget: 0 } } : {}),    // sem "pensar": responde mais rápido
      },
    });
    let j;
    try {
      try { j = await this._chamar('texto', montar(true), 9000); }
      catch (e) { if (e.status === 400) j = await this._chamar('texto', montar(false), 9000); else throw e; }   // o modelo não aceita desligar o raciocínio
      const bruto = (j.candidates?.[0]?.content?.parts || []).map(p => p.text || '').join('').replace(/^```(?:json)?|```$/gm, '').trim();
      const o = JSON.parse(bruto);
      const fala = String(o.fala || '').replace(/\s+/g, ' ').trim().slice(0, 240);
      if (!fala) throw new Error('resposta vazia');
      this.stats.texto++; this.stats.ultimoTextoMs = Math.round(performance.now() - t0); this._ok();
      return { fala, tom: this._limparTom(o.tom) };
    } catch (e) { this._falhou(e); throw e; }
  }

  _limparTom(t) { return String(t || '').replace(/["“”:\n]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 120); }

  /** quanto tempo, em segundos, tem um áudio PCM 16 bits / 24 kHz / mono em base64 */
  static duracao(b64) { return (b64.length * 0.75) / 48000; }

  /**
   * Devolve o áudio em base64 (PCM 16 bits, 24 kHz, mono).
   * O texto que vai ao TTS é só a fala, com a direção de voz separada em inglês. Mesmo assim o TTS às vezes LÊ a direção
   * em voz alta ("diga que você está com raiva..."); o sinal é o áudio ser bem mais longo do que a fala pede. Nesse caso
   * refaz SEM direção de voz (só o texto), que nunca lê instrução.
   */
  async sintetizar(fala, { tom = '', voz = 'Fenrir' } = {}) {
    const chave = `${voz}|${tom}|${fala}`;
    if (this.cache.has(chave)) { this.stats.cache++; return this.cache.get(chave); }
    const t0 = performance.now(), dir = this._limparTom(tom);
    const prompt = comTom => comTom && dir
      ? `# DIRECTOR'S NOTES\nStyle: ${dir}\nAccent: Brazilian Portuguese\nPerform only the transcript. Never say these notes aloud.\n\n# TRANSCRIPT\n${fala}`
      : fala;
    const montar = (vozNome, comTom) => () => ({
      contents: [{ parts: [{ text: prompt(comTom) }] }],
      generationConfig: { responseModalities: ['AUDIO'], speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName: vozNome } } } },
    });
    const extrair = j => (j.candidates?.[0]?.content?.parts || []).find(p => p.inlineData?.data)?.inlineData || null;
    const longoDemais = b64 => VozAvancada.duracao(b64) > fala.length / 9 + 2;     // fala normal ≈ 12-16 caracteres por segundo; chorando/sussurrando ≈ 8
    try {
      let a = null, comTom = !!dir;
      for (let tent = 0; tent < 2 && !a; tent++) {            // o TTS às vezes devolve só texto/vazio: tenta de novo
        try {
          const r = extrair(await this._chamar('tts', montar(voz, comTom), 20000));
          if (r && comTom && longoDemais(r.data)) { this.stats.leuInstrucao = (this.stats.leuInstrucao || 0) + 1; comTom = false; continue; }   // leu a direção: refaz sem ela
          a = r;
        } catch (e) { if (tent === 1 || ![400, 500, 503].includes(e.status)) throw e; if (e.status === 400 && voz !== 'Fenrir') voz = 'Fenrir'; else comTom = false; }   // 400: talvez o nome da voz
      }
      if (!a) throw new Error('o TTS não devolveu áudio utilizável');
      if (longoDemais(a.data)) throw new Error('o TTS leu texto a mais');
      const taxa = +((a.mimeType || '').match(/rate=(\d+)/) || [])[1] || 24000;
      if (taxa !== 24000) throw new Error(`taxa de áudio inesperada (${taxa} Hz)`);
      this.stats.tts++; this.stats.ultimoTtsMs = Math.round(performance.now() - t0); this._ok();
      if (this.cache.size > 40) this.cache.delete(this.cache.keys().next().value);
      this.cache.set(chave, a.data);
      return a.data;
    } catch (e) { this._falhou(e); throw e; }
  }

  /** fala já pronta: sintetiza e toca no canal espacial do NPC */
  async falar(npcId, fala, opc = {}) {
    const b64 = await this.sintetizar(fala, opc);
    this.motor?.enfileirarPcm24k(npcId, b64);
    return b64;
  }
}
