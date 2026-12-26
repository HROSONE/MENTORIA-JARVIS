// GIRO DE VITRINE: o modelo roda devagar sozinho; o dedo (ou o mouse) roda na mão, com embalo, e depois ele volta a rodar.
// Usado na escolha de personagem e carro (sala_palco.js) e na escolha de herói da arena.
export class Giro {
  /** frente = ângulo em que o modelo olha para a câmera; vel = rad/s do giro sozinho */
  constructor(frente = 0, vel = .55) { this.frente = this.ang = frente; this.auto = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : vel; this.v = this.auto; this.id = null; this.espera = 0; }
  /** começa de frente, parado um instante, para o modelo ser visto antes de rodar */
  zera(frente = this.frente) { this.frente = this.ang = frente; this.v = 0; this.espera = 1.1; }
  /** el recebe o toque; vale() diz se o toque é da vitrine */
  ligar(el, vale) {
    el.addEventListener('pointerdown', e => { if (this.id != null || !vale(e)) return; this.id = e.pointerId; this.x = e.clientX; this.v = 0; this.passo = 0; });
    addEventListener('pointermove', e => { if (e.pointerId !== this.id) return; const d = (e.clientX - this.x) * 2 * Math.PI / Math.max(320, Math.min(innerWidth, 1100) * .62); this.x = e.clientX; this.ang += d; this.passo += d; });
    const solta = e => { if (e.pointerId === this.id) { this.id = null; this.espera = 1.4; } }; addEventListener('pointerup', solta); addEventListener('pointercancel', solta); return this;
  }
  atualizar(dt) {
    if (this.id != null) { this.v += (Math.max(-9, Math.min(9, this.passo / Math.max(dt, .008))) - this.v) * Math.min(1, dt * 14); this.passo = 0; return this.ang; }
    if (this.espera > 0) this.espera -= dt; const alvo = this.espera > 0 ? 0 : this.auto; this.v += (alvo - this.v) * Math.min(1, dt * (Math.abs(this.v) > this.auto ? 2.4 : 1.6)); return this.ang += this.v * dt;
  }
}
