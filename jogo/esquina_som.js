// ESQUINA, som: a rua e a explosão tocam na velocidade do relógio. Parou o tempo, o som escorrega até o silêncio; voltou, toca de trás para frente.
const A = './jogo/sons/esquina/', DUR = 9.5, BUM = 4;
export class SomEsquina {
  constructor(g) { this.g = g; this.b = {}; }
  async carregar() {
    const c = this.c = this.g.ctxAudio?.(); if (!c) return; const le = async u => c.decodeAudioData(await (await fetch(u)).arrayBuffer()); const [ex, rua, ar, J] = await Promise.all([le(A + 'explosao.ogg'), le(A + 'rua.ogg'), le('./jogo/sons/arena/arena.ogg'), fetch('./jogo/sons/arena/arena.json').then(r => r.json())]);
    const tr = c.createBuffer(1, ex.length, ex.sampleRate), a = ex.getChannelData(0), t = tr.getChannelData(0); for (let i = 0; i < a.length; i++) t[i] = a[a.length - 1 - i]; Object.assign(this.b, { ex, tr, rua, ar }); this.J = J;
  }
  async ligar() { const c = this.c; if (!c || !this.b.rua) return; this.desligar(); this.vol = c.createGain(); this.vol.gain.value = this.g.mudo?.() ? 0 : .8; this.vol.connect(c.destination); this.f = c.createBiquadFilter(); this.f.type = 'lowpass'; this.f.frequency.value = 18000; this.gM = c.createGain(); this.f.connect(this.gM); this.gM.connect(this.vol); const r = this.rua = c.createBufferSource(); r.buffer = this.b.rua; r.loop = true; r.connect(this.f); r.start(); }
  desligar() { for (const k of ['rua', 'src']) { try { this[k]?.stop(); } catch (_) { /* já parou */ } this[k] = null; } this.vol?.disconnect(); this.vol = null; }
  _linha(rev, pos) { try { this.src?.stop(); } catch (_) { /* já parou */ } this.src = null; if (!this.vol || pos < 0 || pos >= DUR) return; const s = this.src = this.c.createBufferSource(); s.buffer = rev ? this.b.tr : this.b.ex; s.connect(this.f); s.start(0, rev ? DUR - pos : pos); this.rev = rev; }
  explodir() { this._linha(false, 0); }
  voltar() { this.toca('volta', .9); this._quer = true; }
  parar() { this.toca('volta', .9); } soltar(grande) { this.toca(grande ? 'explode' : 'corre', grande ? .8 : .6); }
  toca(n, v = .7) { const M = { salvo: 'cura', pega: 'escudo', vitoria: 'vitoria', aviso: 'morri' }, L = this.J?.[M[n] || n]; if (!L || !this.vol) return; const [t, d] = L[Math.floor(Math.random() * L.length)], s = this.c.createBufferSource(), g = this.c.createGain(); g.gain.value = v; s.buffer = this.b.ar; s.connect(g); g.connect(this.vol); s.start(0, t, d); }
  /** T: instante do mundo; esc: velocidade (0 parado, negativo voltando) */
  atualizar(T, esc) {
    if (!this.vol) return; const c = this.c.currentTime, v = Math.abs(esc); this.vol.gain.setTargetAtTime(this.g.mudo?.() ? 0 : .8, c, .05); this.rua?.playbackRate.setTargetAtTime(Math.max(.04, Math.min(1.6, v)), c, .04); this.f.frequency.setTargetAtTime(300 + 17700 * Math.min(1, v), c, .06); this.gM.gain.setTargetAtTime(Math.min(1, .05 + v * 1.4), c, .05);
    const p = T - BUM; if (esc < -.05) { if (!this.rev || !this.src) this._linha(true, p); } else if (this.rev && esc > .02) { this.rev = false; this._linha(false, p); } if (this.src) this.src.playbackRate.setTargetAtTime(Math.max(.0001, v), c, .03);
  }
}
