// Fundo da sala: a arte do que está escolhido (mapa, personagem, veículo ou lugar) em tela cheia (feita no Blender, ver jogo/sala/arte/), com zoom lento,
// paralaxe do mouse e partículas do lugar (poeira de Marte, vaga-lumes na selva, faíscas na pista…).
// Enquanto a arte cobre a tela, o jogo nem desenha a cidade 3D por trás: poupa bateria e esquenta menos o celular.

const CLIMAS = {
  cidade: { n: 26, cor: ['#ffe3a8', '#ffffff'], vx: .012, vy: -.006, r: [1, 3], brilho: .5 },
  pista: { n: 44, cor: ['#ffb14a', '#ff6a1a', '#fff0c2'], vx: -.24, vy: -.05, r: [.8, 2.2], rastro: 5, brilho: .9 },
  lua: { n: 60, cor: ['#ffffff', '#bcd4ff'], vx: 0, vy: 0, r: [.5, 1.6], pisca: 1, teto: .5, brilho: .9 },
  marte: { n: 54, cor: ['#ffc79a', '#ff9a62', '#ffe2c8'], vx: .11, vy: .008, r: [.8, 2.6], brilho: .5 },
  selva: { n: 34, cor: ['#e6ff8a', '#b6ff6a'], vx: .008, vy: -.012, r: [1.2, 2.8], pisca: .6, onda: .02, brilho: .95 },
  rodovia: { n: 40, cor: ['#7fdcff', '#2c9bff', '#ffffff'], vx: -.62, vy: 0, r: [.6, 1.7], rastro: 12, brilho: .8 },
  canteiro: { n: 40, cor: ['#ffd9a0', '#e9b877'], vx: .035, vy: -.014, r: [1, 3], brilho: .4 },
};

export class SalaFundo {
  constructor(pai) {
    this.el = document.createElement('div'); this.el.id = 'sala-fundo'; this.el.className = 'fora';
    this.el.innerHTML = '<div class="sf-tras"></div><div class="sf-mov"><div class="sf-arte"></div><div class="sf-arte"></div></div><canvas></canvas><div class="sf-sombra"></div>';
    pai.prepend(this.el);
    this.tras = this.el.firstChild; this.mov = this.tras.nextSibling; this.camadas = [...this.mov.children]; this.cv = this.el.querySelector('canvas'); this.q = this.cv.getContext('2d');
    this.atual = 0; this.id = null; this.pronto = false; this.visivel = false; this.raf = 0;
    this.calmo = matchMedia('(prefers-reduced-motion: reduce)');
    addEventListener('pointermove', e => { if (this.visivel && e.pointerType === 'mouse' && !this.calmo.matches) this.mov.style.transform = `translate(${(.5 - e.clientX / innerWidth) * 22}px, ${(.5 - e.clientY / innerHeight) * 14}px)`; });
    addEventListener('resize', () => { if (this.visivel) this._medir(); });
  }

  /** a arte cobre a tela inteira? (o jogo usa isto para não desenhar o 3D por trás) */
  get cobre() { return this.visivel && this.pronto; }

  mostrar(id, grande, pequena, clima) {
    if (!this.visivel) { this.visivel = true; this.el.classList.remove('fora'); this._medir(); this._ligar(); }
    if (this.id === id) return; this.id = id;
    const c = this.camadas[this.atual ^= 1], vez = this.vez = (this.vez || 0) + 1;
    const entra = url => { if (vez !== this.vez) return; c.style.backgroundImage = `url("${url}")`; if (c.classList.contains('on')) return; c.classList.add('on'); this.camadas[this.atual ^ 1].classList.remove('on'); setTimeout(() => { if (vez === this.vez) this.pronto = true; }, 750); };
    const carrega = url => { const i = new Image(); i.src = url; return i.decode().then(() => url); };
    c.classList.remove('on'); let cheia = false;
    carrega(grande).then(u => { cheia = true; entra(u); }).catch(() => { if (vez === this.vez && !c.classList.contains('on')) this.esconder(); });
    if (pequena) carrega(pequena).then(u => { if (vez === this.vez) this.tras.style.backgroundImage = `url("${u}")`; if (!cheia) entra(u); }).catch(() => {});     // a cartinha já serve de fundo enquanto a grande baixa
    if (this.nomeClima !== clima) { this.nomeClima = clima; this._semear(clima); }
  }

  esconder() { if (!this.visivel) return; this.visivel = this.pronto = false; this.id = null; this.camadas.forEach(c => c.classList.remove('on')); this.el.classList.add('fora'); cancelAnimationFrame(this.raf); }

  _medir() { const k = Math.min(1.5, devicePixelRatio || 1); this.w = innerWidth; this.h = innerHeight; this.cv.width = this.w * k; this.cv.height = this.h * k; this.q.setTransform(k, 0, 0, k, 0, 0); }
  _semear(id) { const c = this.clima = CLIMAS[id] || CLIMAS.cidade; this.p = Array.from({ length: c.n }, () => ({ x: Math.random(), y: Math.random() * (c.teto || 1), r: c.r[0] + Math.random() * (c.r[1] - c.r[0]), f: Math.random() * 6.28, v: .5 + Math.random(), c: c.cor[Math.floor(Math.random() * c.cor.length)] })); }
  _ligar() {
    if (this.calmo.matches) return; let ant = 0;
    const quadro = t => {
      this.raf = requestAnimationFrame(quadro); const dt = t - ant; if (dt < 30) return; ant = t; if (!this.p) return;      // 30 quadros por segundo bastam
      const { q, w, h, clima: c } = this, s = Math.min(.1, dt / 1000); q.clearRect(0, 0, w, h); q.globalCompositeOperation = 'lighter'; q.lineCap = 'round';
      for (const p of this.p) {
        p.x += c.vx * p.v * s; p.y += (c.vy * p.v + (c.onda ? Math.sin(t / 900 + p.f) * c.onda : 0)) * s;
        if (p.x < -.1) p.x = 1.1; else if (p.x > 1.1) p.x = -.1; if (p.y < -.05) p.y = (c.teto || 1) + .04; else if (p.y > 1.05) p.y = -.04;
        const a = c.brilho * (c.pisca ? .35 + .65 * Math.abs(Math.sin(t / 1000 * c.pisca + p.f)) : .75), x = p.x * w, y = p.y * h;
        q.fillStyle = q.strokeStyle = p.c;
        if (c.rastro) { q.globalAlpha = a * .7; q.lineWidth = p.r; q.beginPath(); q.moveTo(x, y); q.lineTo(x - Math.sign(c.vx) * p.r * c.rastro * p.v, y - c.vy * p.r * c.rastro * 3); q.stroke(); continue; }
        q.globalAlpha = a * .22; q.beginPath(); q.arc(x, y, p.r * 3, 0, 6.3); q.fill(); q.globalAlpha = a; q.beginPath(); q.arc(x, y, p.r, 0, 6.3); q.fill();
      }
      q.globalAlpha = 1;
    };
    this.raf = requestAnimationFrame(quadro);
  }
}
