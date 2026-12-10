// Motor de IA em Tempo Real (Gemini 4 Live Bidi WebSocket) + Áudio Espacial por Proximidade (raio 10 m -> 100%)
// Protocolo: wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent
// Áudio de entrada: PCM 16-bit LE mono 16 kHz · Áudio de saída: PCM 16-bit LE mono 24 kHz

export const RAIO_AUDIO_NPC = 10.0;
export const DIST_VOLUME_MAX = 1.8;

const STORAGE_KEY = 'hryz_gemini_live_cfg_v1';

export const MODELOS_GEMINI_LIVE = [
  { id: 'gemini-4-live', rotulo: 'Gemini 4 Live (Recomendado · Tempo Real)' },
  { id: 'gemini-3.8-live', rotulo: 'Gemini 3.8 Live' },
  { id: 'gemini-2.5-flash-native-audio-latest', rotulo: 'Gemini 2.5 Flash Native Audio' },
];

export const CONFIG_PADRAO = Object.freeze({
  apiKey: '',
  modelo: 'gemini-4-live',
  volumeMestre: 1.0,
  modoMic: 'toggle',       // 'toggle' (botão / tecla K) | 'auto' (escuta ao entrar em <= 10 m)
  debateAuto: true,        // policiais na Delegacia debatem ativamente quando o jogador está perto
  vozFallback: true,       // voz local (Web Speech) + legenda para prévia quando não há chave API
});

class GerenciadorConfigIA {
  constructor() {
    this._cfg = { ...CONFIG_PADRAO };
    this._ouvintes = new Set();
    this.carregar();
  }

  carregar() {
    try {
      const bruto = localStorage.getItem(STORAGE_KEY);
      if (bruto) {
        const parsed = JSON.parse(bruto);
        if (parsed && typeof parsed === 'object') {
          this._cfg = {
            ...CONFIG_PADRAO,
            ...parsed,
            apiKey: typeof parsed.apiKey === 'string' ? parsed.apiKey.trim() : '',
            modelo: (typeof parsed.modelo === 'string' && parsed.modelo.trim()) ? parsed.modelo.trim() : CONFIG_PADRAO.modelo,
            volumeMestre: Math.min(1, Math.max(0, Number(parsed.volumeMestre ?? CONFIG_PADRAO.volumeMestre))),
            modoMic: parsed.modoMic === 'auto' ? 'auto' : 'toggle',
            debateAuto: parsed.debateAuto !== false,
            vozFallback: parsed.vozFallback !== false,
          };
        }
      }
    } catch (_) {
      this._cfg = { ...CONFIG_PADRAO };
    }
    return this.obter();
  }

  obter() {
    return { ...this._cfg };
  }

  temChave() {
    return !!(this._cfg.apiKey && this._cfg.apiKey.trim().length > 8);
  }

  salvar(parcial = {}) {
    const prox = { ...this._cfg, ...parcial };
    if (typeof prox.apiKey === 'string') prox.apiKey = prox.apiKey.trim();
    if (typeof prox.modelo === 'string') prox.modelo = prox.modelo.trim() || CONFIG_PADRAO.modelo;
    prox.volumeMestre = Math.min(1, Math.max(0, Number(prox.volumeMestre ?? 1)));
    prox.modoMic = prox.modoMic === 'auto' ? 'auto' : 'toggle';
    prox.debateAuto = !!prox.debateAuto;
    prox.vozFallback = !!prox.vozFallback;
    this._cfg = prox;
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this._cfg));
    } catch (_) {}
    const snap = this.obter();
    for (const fn of this._ouvintes) {
      try { fn(snap); } catch (_) {}
    }
    return snap;
  }

  inscrever(fn) {
    this._ouvintes.add(fn);
    return () => this._ouvintes.delete(fn);
  }
}

export const ConfigIA = new GerenciadorConfigIA();

/**
 * Curva de atenuação espacial (0..1) por distância em metros:
 * - > 10 m: 0 (silencioso)
 * - 10 m: ~8% (dá para ouvir de longe baixinho)
 * - sobe suavemente até 100% (1.0) ao se aproximar (<= 1.8 m)
 */
export function calcularGanhoProximidade(dist, raioMax = RAIO_AUDIO_NPC, distPlena = DIST_VOLUME_MAX) {
  if (!Number.isFinite(dist) || dist < 0 || dist > raioMax) return 0;
  if (dist <= distPlena) return 1;
  const u = 1 - (dist - distPlena) / Math.max(0.01, raioMax - distPlena);
  return 0.08 + 0.92 * Math.pow(Math.max(0, Math.min(1, u)), 1.75);
}

/**
 * Pan estéreo [-0.85..+0.85] a partir do vetor horizontal até o NPC e do vetor "direita" da câmera.
 */
export function calcularPanEstereo(playerPos, npcPos, camRight) {
  if (!playerPos || !npcPos || !camRight) return 0;
  const dx = npcPos.x - playerPos.x;
  const dz = npcPos.z - playerPos.z;
  const dist = Math.hypot(dx, dz);
  if (dist < 0.15) return 0;
  const rx = camRight.x ?? 1;
  const rz = camRight.z ?? 0;
  const rLen = Math.hypot(rx, rz) || 1;
  const dot = (dx / dist) * (rx / rLen) + (dz / dist) * (rz / rLen);
  return Math.max(-0.85, Math.min(0.85, dot));
}

function base64ParaBytes(b64) {
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

function bytesParaBase64(bytes) {
  let bin = '';
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
  }
  return btoa(bin);
}

function normalizarModelo(modelo) {
  const m = (modelo || CONFIG_PADRAO.modelo).trim();
  return m.startsWith('models/') ? m : `models/${m}`;
}

export function montarUrlBidiGemini(apiKey) {
  return `wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key=${encodeURIComponent(apiKey)}`;
}

// ====================================================================================================
// Motor de Áudio Espacial WebAudio (um canal GainNode + StereoPanner + Analyser por NPC)
// ====================================================================================================
export class MotorAudioEspacial {
  constructor() {
    this.ctx = null;
    this.masterGain = null;
    this.canais = new Map();
    this.volumeMestre = ConfigIA.obter().volumeMestre;
    this.mudo = false;
  }

  _garantirCtx() {
    if (this.ctx) return this.ctx;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    this.ctx = new AC();
    this.masterGain = this.ctx.createGain();
    this.masterGain.gain.value = this.mudo ? 0 : this.volumeMestre;
    this.masterGain.connect(this.ctx.destination);
    return this.ctx;
  }

  async desbloquear() {
    const ctx = this._garantirCtx();
    if (!ctx) return false;
    if (ctx.state === 'suspended') {
      try { await ctx.resume(); } catch (_) {}
    }
    return ctx.state === 'running';
  }

  definirVolumeMestre(v) {
    this.volumeMestre = Math.min(1, Math.max(0, Number(v ?? 1)));
    if (this.ctx && this.masterGain) {
      this.masterGain.gain.setTargetAtTime(this.mudo ? 0 : this.volumeMestre, this.ctx.currentTime, 0.03);
    }
  }

  definirMudo(mudo) {
    this.mudo = !!mudo;
    if (this.ctx && this.masterGain) {
      this.masterGain.gain.setTargetAtTime(this.mudo ? 0 : this.volumeMestre, this.ctx.currentTime, 0.03);
    }
  }

  criarCanalNpc(id) {
    if (this.canais.has(id)) return this.canais.get(id);
    const ctx = this._garantirCtx();
    if (!ctx) return null;
    const analyser = ctx.createAnalyser();
    analyser.fftSize = 256;
    const gainNode = ctx.createGain();
    gainNode.gain.value = 0;
    const pannerNode = ctx.createStereoPanner();
    pannerNode.pan.value = 0;

    analyser.connect(gainNode);
    gainNode.connect(pannerNode);
    pannerNode.connect(this.masterGain);

    const ch = {
      id,
      analyser,
      gainNode,
      pannerNode,
      dadosBoca: new Uint8Array(analyser.fftSize),
      pcmQueueEndTime: 0,
      activeSources: new Set(),
      ganhoAtual: 0,
      panAtual: 0,
    };
    this.canais.set(id, ch);
    return ch;
  }

  atualizarEspacial(id, ganhoProx, pan = 0) {
    const ch = this.canais.get(id);
    if (!ch || !this.ctx) return;
    const g = Math.max(0, Math.min(1, ganhoProx));
    const p = Math.max(-0.85, Math.min(0.85, pan));
    ch.ganhoAtual = g;
    ch.panAtual = p;
    const now = this.ctx.currentTime;
    ch.gainNode.gain.setTargetAtTime(g, now, 0.04);
    ch.pannerNode.pan.setTargetAtTime(p, now, 0.04);
  }

  enfileirarPcm24k(id, base64Pcm) {
    if (!base64Pcm) return;
    const ctx = this._garantirCtx();
    if (!ctx) return;
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
    const ch = this.criarCanalNpc(id);
    if (!ch) return;

    const bytes = base64ParaBytes(base64Pcm);
    const numSamples = Math.floor(bytes.byteLength / 2);
    if (numSamples <= 0) return;

    const view = new DataView(bytes.buffer, bytes.byteOffset, numSamples * 2);
    const buf = ctx.createBuffer(1, numSamples, 24000);
    const chanData = buf.getChannelData(0);
    for (let i = 0; i < numSamples; i++) {
      chanData[i] = view.getInt16(i * 2, true) / 32768;
    }

    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.connect(ch.analyser);

    const inicio = Math.max(ctx.currentTime + 0.02, ch.pcmQueueEndTime);
    ch.pcmQueueEndTime = inicio + buf.duration;
    ch.activeSources.add(src);
    src.onended = () => {
      ch.activeSources.delete(src);
      if (ch.activeSources.size === 0 && this.ctx && ch.pcmQueueEndTime <= this.ctx.currentTime + 0.05) {
        ch.pcmQueueEndTime = 0;
      }
    };
    try {
      src.start(inicio);
    } catch (_) {
      ch.activeSources.delete(src);
    }
  }

  interromperNpc(id) {
    const ch = this.canais.get(id);
    if (!ch) return;
    for (const src of ch.activeSources) {
      try { src.stop(); } catch (_) {}
      try { src.disconnect(); } catch (_) {}
    }
    ch.activeSources.clear();
    ch.pcmQueueEndTime = 0;
  }

  estaFalando(id) {
    const ch = this.canais.get(id);
    if (!ch || !this.ctx) return false;
    return ch.activeSources.size > 0 || ch.pcmQueueEndTime > this.ctx.currentTime + 0.03;
  }

  medirNivelBoca(id) {
    const ch = this.canais.get(id);
    if (!ch || !this.estaFalando(id)) return 0;
    ch.analyser.getByteTimeDomainData(ch.dadosBoca);
    let soma = 0;
    for (let i = 0; i < ch.dadosBoca.length; i++) {
      const v = (ch.dadosBoca[i] - 128) / 128;
      soma += v * v;
    }
    const rms = Math.sqrt(soma / ch.dadosBoca.length);
    return Math.min(1, rms * 3.8);
  }
}

// ====================================================================================================
// Captador de Microfone -> PCM 16-bit LE mono 16 kHz (base64 chunks)
// ====================================================================================================
export class CaptadorMicrofone {
  constructor() {
    this.ativo = false;
    this.stream = null;
    this.ctx = null;
    this.source = null;
    this.proc = null;
    this.muteGain = null;
    this.onChunk = null;
    this.nivelAtual = 0;
    this._acum = [];
    this._acumLen = 0;
  }

  async iniciar(onChunk) {
    if (this.ativo) {
      this.onChunk = onChunk;
      return { ok: true };
    }
    if (!navigator.mediaDevices?.getUserMedia) {
      return { ok: false, erro: 'Seu navegador não suporta captura de microfone neste contexto.' };
    }
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
          channelCount: 1,
        },
      });
    } catch (err) {
      const msg = err?.name === 'NotAllowedError'
        ? 'Permissão de microfone negada. Libere o microfone no navegador ou use o chat de texto.'
        : 'Microfone indisponível neste dispositivo. Você pode conversar usando o chat de texto.';
      return { ok: false, erro: msg };
    }

    const AC = window.AudioContext || window.webkitAudioContext;
    this.ctx = new AC();
    if (this.ctx.state === 'suspended') {
      try { await this.ctx.resume(); } catch (_) {}
    }
    this.source = this.ctx.createMediaStreamSource(this.stream);
    this.proc = this.ctx.createScriptProcessor(2048, 1, 1);
    this.muteGain = this.ctx.createGain();
    this.muteGain.gain.value = 0;
    this.onChunk = onChunk;
    this.ativo = true;
    this._acum = [];
    this._acumLen = 0;

    const taxaEntrada = this.ctx.sampleRate || 48000;
    const taxaSaida = 16000;
    const razao = taxaEntrada / taxaSaida;

    this.proc.onaudioprocess = ev => {
      if (!this.ativo || !this.onChunk) return;
      const input = ev.inputBuffer.getChannelData(0);

      // Mede nível RMS para indicador visual do microfone
      let soma = 0;
      for (let i = 0; i < input.length; i += 4) soma += input[i] * input[i];
      this.nivelAtual = Math.min(1, Math.sqrt(soma / (input.length / 4)) * 4.5);

      // Downsample linear para 16 kHz Int16 LE
      const nOut = Math.floor(input.length / razao);
      const pcm = new Int16Array(nOut);
      for (let i = 0; i < nOut; i++) {
        const pos = i * razao;
        const idx0 = Math.floor(pos);
        const idx1 = Math.min(input.length - 1, idx0 + 1);
        const frac = pos - idx0;
        const sample = input[idx0] * (1 - frac) + input[idx1] * frac;
        const clamped = Math.max(-1, Math.min(1, sample));
        pcm[i] = clamped < 0 ? clamped * 0x8000 : clamped * 0x7fff;
      }

      const bytes = new Uint8Array(pcm.buffer);
      this._acum.push(bytes);
      this._acumLen += bytes.length;

      // Envia pacotes de ~2048 bytes (~64 ms em 16 kHz mono 16-bit)
      if (this._acumLen >= 2048) {
        const juntado = new Uint8Array(this._acumLen);
        let off = 0;
        for (const p of this._acum) {
          juntado.set(p, off);
          off += p.length;
        }
        this._acum = [];
        this._acumLen = 0;
        try {
          this.onChunk(bytesParaBase64(juntado), this.nivelAtual);
        } catch (_) {}
      }
    };

    this.source.connect(this.proc);
    this.proc.connect(this.muteGain);
    this.muteGain.connect(this.ctx.destination);
    return { ok: true };
  }

  parar() {
    this.ativo = false;
    this.nivelAtual = 0;
    this.onChunk = null;
    this._acum = [];
    this._acumLen = 0;
    try { this.proc?.disconnect(); } catch (_) {}
    try { this.source?.disconnect(); } catch (_) {}
    try { this.muteGain?.disconnect(); } catch (_) {}
    if (this.stream) {
      for (const tr of this.stream.getTracks()) {
        try { tr.stop(); } catch (_) {}
      }
    }
    if (this.ctx) {
      try { this.ctx.close(); } catch (_) {}
    }
    this.proc = null;
    this.source = null;
    this.muteGain = null;
    this.stream = null;
    this.ctx = null;
  }
}

// ====================================================================================================
// Reconhecimento de voz do próprio navegador (Web Speech API, pt-BR): é o que faz o NPC te "ouvir" quando não há chave do Gemini.
// Cada frase reconhecida chega como texto, igual a uma mensagem digitada.
// ====================================================================================================
export class ReconhecedorFala {
  constructor() {
    this.ativo = false;
    this.rec = null;
    this.nivelAtual = 0;
    this._falhas = 0;
  }

  static suportado() {
    return typeof window !== 'undefined' && !!(window.SpeechRecognition || window.webkitSpeechRecognition);
  }

  /** onTexto(frase) a cada frase final; onEstado(texto) para avisos (ex.: permissão negada) */
  iniciar(onTexto, onEstado) {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) return { ok: false, erro: 'Este navegador não tem reconhecimento de voz. Use o Chrome, o chat escrito ou configure a chave do Gemini em ⚙️.' };
    if (this.ativo) { this.onTexto = onTexto; return { ok: true }; }
    this.ativo = true; this.onTexto = onTexto; this.onEstado = onEstado; this._falhas = 0;
    const abrir = () => {
      if (!this.ativo) return;
      let rec;
      try { rec = new SR(); } catch (_) { this.ativo = false; return; }
      rec.lang = 'pt-BR'; rec.continuous = true; rec.interimResults = false; rec.maxAlternatives = 1;
      rec.onstart = () => { this.nivelAtual = 0.35; };
      rec.onresult = ev => {
        this._falhas = 0;
        for (let i = ev.resultIndex; i < ev.results.length; i++) {
          if (!ev.results[i].isFinal) continue;
          const t = (ev.results[i][0]?.transcript || '').trim();
          if (t) { this.nivelAtual = 1; try { this.onTexto?.(t); } catch (_) {} }
        }
      };
      rec.onerror = ev => {
        if (ev.error === 'not-allowed' || ev.error === 'service-not-allowed') {
          this.ativo = false;
          this.onEstado?.('Permissão de microfone negada. Libere o microfone no navegador ou use o chat escrito.');
        } else if (ev.error === 'network') {
          this._falhas++;
          if (this._falhas === 2) this.onEstado?.('O reconhecimento de voz do navegador precisa de internet. Se não funcionar, use o chat escrito.');
        }
      };
      // o Chrome encerra o reconhecimento sozinho depois de uns segundos de silêncio: reabre enquanto o microfone estiver ligado
      rec.onend = () => {
        this.nivelAtual = 0;
        if (this.ativo) setTimeout(abrir, Math.min(4000, 250 + this._falhas * 600));
      };
      this.rec = rec;
      try { rec.start(); } catch (_) { setTimeout(abrir, 800); }
    };
    abrir();
    return { ok: true };
  }

  parar() {
    this.ativo = false;
    this.nivelAtual = 0;
    this.onTexto = null;
    try { this.rec?.abort?.(); } catch (_) {}
    this.rec = null;
  }
}

// ====================================================================================================
// Sessão WebSocket Bidirecional Gemini 4 Live (1 sessão por NPC ativo)
// ====================================================================================================
export class SessaoGeminiLive {
  constructor(opc) {
    this.npcId = opc.npcId;
    this.apiKey = opc.apiKey;
    this.modelo = opc.modelo || CONFIG_PADRAO.modelo;
    this.voz = opc.voz || 'Charon';
    this.instrucao = opc.instrucao || '';
    this.motorAudio = opc.motorAudio;
    this.onPronta = opc.onPronta || (() => {});
    this.onTranscricaoSaida = opc.onTranscricaoSaida || (() => {});
    this.onTranscricaoEntrada = opc.onTranscricaoEntrada || (() => {});
    this.onFimTurno = opc.onFimTurno || (() => {});
    this.onInterrompido = opc.onInterrompido || (() => {});
    this.onErro = opc.onErro || (() => {});
    this.onStatus = opc.onStatus || (() => {});

    this.ws = null;
    this.pronta = false;
    this.encerrada = false;
    this.emTurno = false;
    this._handle = null;
    this._filaTextos = [];
    this._textoTurno = '';
    this._falhasSeguidas = 0;     // quedas sem nenhuma conexão boa no meio (zera quando a sessão fica pronta)
    this._proximaTentativa = 0;   // performance.now() a partir do qual pode tentar de novo
  }

  /**
   * Garante que a sessão está conectada ou conectando. Se a conexão caiu (rede do celular, tempo ocioso, erro do servidor),
   * reconecta com espera crescente (2,5 s, 5 s, 10 s, 20 s, 30 s). Sem isto a sessão ficava "morta" e o microfone parava de chegar ao NPC.
   * @returns {boolean} true se já está pronta
   */
  garantirConexao() {
    if (this.encerrada) return false;
    if (this.pronta && this.ws && this.ws.readyState === 1) return true;
    if (this.ws) return false;                                    // ainda conectando
    const agora = performance.now();
    if (agora < this._proximaTentativa) return false;
    this._proximaTentativa = agora + Math.min(30000, 2500 * Math.pow(2, this._falhasSeguidas));
    this._falhasSeguidas++;
    this.conectar();
    return false;
  }

  conectar() {
    if (this.encerrada || this.ws) return;
    if (!this.apiKey) {
      this.onErro('Chave de API Gemini não configurada.');
      return;
    }
    this.onStatus('conectando');
    let ws;
    try {
      ws = new WebSocket(montarUrlBidiGemini(this.apiKey));
    } catch (err) {
      this.onErro(err?.message || 'Falha ao abrir WebSocket.');
      return;
    }
    this.ws = ws;

    ws.onopen = () => {
      if (this.encerrada) { ws.close(); return; }
      const setupPayload = {
        setup: {
          model: normalizarModelo(this.modelo),
          generationConfig: {
            responseModalities: ['AUDIO'],
            speechConfig: {
              languageCode: 'pt-BR',
              voiceConfig: {
                prebuiltVoiceConfig: { voiceName: this.voz },
              },
            },
          },
          systemInstruction: {
            parts: [{ text: this.instrucao }],
          },
          inputAudioTranscription: {},
          outputAudioTranscription: {},
          contextWindowCompression: { slidingWindow: {} },
          sessionResumption: this._handle ? { handle: this._handle } : {},
        },
      };
      try {
        ws.send(JSON.stringify(setupPayload));
      } catch (err) {
        this.onErro(err?.message || 'Erro ao enviar setup.');
      }
    };

    ws.onmessage = async ev => {
      if (this.encerrada) return;
      let msg;
      try {
        const raw = typeof ev.data === 'string' ? ev.data : await ev.data.text();
        msg = JSON.parse(raw);
      } catch (_) {
        return;
      }

      if (msg.setupComplete !== undefined) {
        this.pronta = true;
        this._falhasSeguidas = 0; this._proximaTentativa = 0;
        this.onStatus('conectada');
        this.onPronta();
        while (this._filaTextos.length > 0 && this.pronta) {
          this.enviarTexto(this._filaTextos.shift());
        }
        return;
      }

      if (msg.sessionResumptionUpdate?.newHandle) {
        this._handle = msg.sessionResumptionUpdate.newHandle;
      }

      if (msg.goAway) {
        const motivo = msg.goAway.timeLeft || '';
        console.debug?.(`[GeminiLive ${this.npcId}] goAway ${motivo}, preparando reconexão…`);
        if (this._handle && !this.encerrada) {
          this.ws = null;
          this.pronta = false;
          try { ws.close(); } catch (_) {}
          setTimeout(() => { if (!this.encerrada) this.conectar(); }, 250);
        }
        return;
      }

      const sc = msg.serverContent;
      if (!sc) return;

      if (sc.interrupted) {
        this.motorAudio?.interromperNpc(this.npcId);
        this.emTurno = false;
        this._textoTurno = '';
        this.onInterrompido();
      }

      if (sc.inputTranscription?.text) {
        this.onTranscricaoEntrada(sc.inputTranscription.text);
      }

      const parts = sc.modelTurn?.parts;
      if (Array.isArray(parts)) {
        for (const part of parts) {
          const inline = part?.inlineData;
          if (inline?.data && (!inline.mimeType || inline.mimeType.startsWith('audio/'))) {
            this.emTurno = true;
            this.motorAudio?.enfileirarPcm24k(this.npcId, inline.data);
          }
        }
      }

      if (sc.outputTranscription?.text) {
        this.emTurno = true;
        this._textoTurno += sc.outputTranscription.text;
        this.onTranscricaoSaida(sc.outputTranscription.text, this._textoTurno);
      }

      if (sc.turnComplete) {
        const finalTxt = this._textoTurno.trim();
        this.emTurno = false;
        this._textoTurno = '';
        this.onFimTurno(finalTxt);
      }
    };

    ws.onerror = () => {
      if (!this.encerrada) {
        this.onStatus('erro');
        this.onErro('Erro na conexão Gemini Live. Verifique sua chave de API e o modelo.');
      }
    };

    ws.onclose = ev => {
      this.ws = null;
      this.pronta = false;
      this.emTurno = false;
      if (!this.encerrada) {
        this.onStatus('desconectada');
        if (ev.code && ev.code !== 1000) {
          const reason = ev.reason ? `: ${ev.reason}` : '';
          this.onErro(`Sessão encerrada (${ev.code}${reason})`);
        }
      }
    };
  }

  enviarAudio16k(base64Pcm) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN || !this.pronta) return false;
    try {
      this.ws.send(JSON.stringify({
        realtimeInput: {
          audio: {
            data: base64Pcm,
            mimeType: 'audio/pcm;rate=16000',
          },
        },
      }));
      return true;
    } catch (_) {
      return false;
    }
  }

  enviarTexto(texto) {
    if (!texto || !texto.trim()) return false;
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN || !this.pronta) {
      if (this._filaTextos.length < 4) this._filaTextos.push(texto);
      if (!this.ws && !this.encerrada) this.conectar();
      return false;
    }
    try {
      this.ws.send(JSON.stringify({
        realtimeInput: { text: texto.trim() },
      }));
      return true;
    } catch (_) {
      return false;
    }
  }

  atualizarSistema(novaInstrucao) {
    this.instrucao = novaInstrucao;
  }

  encerrar() {
    this.encerrada = true;
    this.pronta = false;
    this.emTurno = false;
    this._filaTextos = [];
    this.motorAudio?.interromperNpc(this.npcId);
    if (this.ws) {
      try { this.ws.close(1000, 'saiu do raio'); } catch (_) {}
      this.ws = null;
    }
    this.onStatus('desconectada');
  }
}

// ====================================================================================================
// Teste rápido de handshake WebSocket para o modal de Configurações (⚙️)
// ====================================================================================================
export function testarConexaoGeminiLive(apiKey, modelo = CONFIG_PADRAO.modelo) {
  const chave = (apiKey || '').trim();
  if (!chave) return Promise.resolve({ ok: false, erro: 'Informe sua chave de API do Gemini primeiro.' });

  return new Promise(resolve => {
    const t0 = performance.now();
    let concluido = false;
    let ws;
    const finalizar = res => {
      if (concluido) return;
      concluido = true;
      clearTimeout(timer);
      try { ws?.close(1000, 'teste concluido'); } catch (_) {}
      resolve(res);
    };

    const timer = setTimeout(() => {
      finalizar({ ok: false, erro: 'Tempo esgotado (8 s) ao conectar no Gemini Live.' });
    }, 8000);

    try {
      ws = new WebSocket(montarUrlBidiGemini(chave));
    } catch (err) {
      finalizar({ ok: false, erro: err?.message || 'Erro ao criar WebSocket.' });
      return;
    }

    ws.onopen = () => {
      ws.send(JSON.stringify({
        setup: {
          model: normalizarModelo(modelo),
          generationConfig: {
            responseModalities: ['AUDIO'],
            speechConfig: {
              languageCode: 'pt-BR',
              voiceConfig: { prebuiltVoiceConfig: { voiceName: 'Charon' } },
            },
          },
        },
      }));
    };

    ws.onmessage = async ev => {
      try {
        const raw = typeof ev.data === 'string' ? ev.data : await ev.data.text();
        const msg = JSON.parse(raw);
        if (msg.setupComplete !== undefined) {
          finalizar({ ok: true, modelo, ms: Math.round(performance.now() - t0) });
        } else if (msg.error) {
          finalizar({ ok: false, erro: msg.error.message || 'Modelo ou chave rejeitados.' });
        }
      } catch (_) {}
    };

    ws.onerror = () => {
      finalizar({ ok: false, erro: 'Falha de conexão WebSocket com o Gemini Live.' });
    };

    ws.onclose = ev => {
      if (!concluido) {
        finalizar({
          ok: false,
          erro: ev.reason ? `Recusado (${ev.code}): ${ev.reason}` : `Conexão fechada (${ev.code}). Confira a chave e o modelo.`,
        });
      }
    };
  });
}
