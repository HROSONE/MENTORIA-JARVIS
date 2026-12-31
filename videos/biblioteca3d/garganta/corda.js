// GARGANTA, parte 1: as cordas vocais e o tubo da boca. Tudo é conta: nenhuma gravação toca aqui.
// Cordas: duas dobras que abrem e fecham. `abre` = quanto do ciclo ficam abertas, `encosta` = se fecham de todo.
// Tubo: garganta e boca em fatias; cada fatia devolve parte da onda (coeficientes k, entre -1 e 1). Mudar as fatias muda a letra.
export const SR = 22050, N = 24, BRILHO = [450, 1800];
const BA = Math.exp(-2 * Math.PI * BRILHO[0] / SR), BB = Math.exp(-2 * Math.PI * BRILHO[1] / SR), BG = (1 - BB) / (1 - BA);
export class Garganta {
  constructor(semente = 1) { this.f = 0; this.b = new Float64Array(N + 1); this.r = semente; this.o = 0; this.x1 = 0; this.jt = 0; this.sh = 0; this.l1 = 0; this.z1 = 0; this.z2 = 0; }
  acaso() { this.r = (this.r * 1664525 + 1013904223) >>> 0; return this.r / 2147483648 - 1; }
  // uma volta das cordas: devolve a abertura (0 fechada, 1 toda aberta) na posição f do ciclo
  static abertura(f, abre) { const sobe = abre * .64; return f < sobe ? .5 - .5 * Math.cos(Math.PI * f / sobe) : f < abre ? Math.cos(Math.PI / 2 * (f - sobe) / (abre - sobe)) : 0; }
  // k: fatias do tubo; hz: nota; voz e sopro: força das cordas e do ar; abre; incl: quanto a voz é macia (0 a 1)
  passo(k, hz, voz, sopro, abre, incl) {
    let e = 0, ab = 0; const ar = this.acaso();
    if (voz > 0) {
      const dt = hz * (1 + this.jt) / SR, fecha = (abre - abre * .64) / (Math.PI / 2);
      this.f += dt; if (this.f >= 1) { this.f -= 1; this.jt = this.acaso() * .005; this.sh = 1 + this.acaso() * .035; }
      const f = this.f, sobe = abre * .64; ab = Garganta.abertura(f, abre);
      let d = f < sobe ? .5 * Math.PI / sobe * Math.sin(Math.PI * f / sobe) * fecha : f < abre ? -Math.sin(Math.PI / 2 * (f - sobe) / (abre - sobe)) : 0;   // o empurrão no tubo é a mudança do sopro
      const u = (f - abre) / dt; if (u >= 0 && u < 1) d -= (1 - u) * (1 - u) / 2; else if (u < 0 && u > -1) d += (1 + u) * (1 + u) / 2;                       // a batida cai entre duas amostras: arredonda
      this.l1 += (d - this.l1) * (1 - incl); const br = (this.l1 - BA * this.z1 + BB * this.z2) ; this.z1 = this.l1; this.z2 = br; e = br * BG * voz * Math.sqrt(SR / hz) * this.sh;   // a batida seca das cordas dá o brilho
      const alto = ar - this.x1; this.x1 = ar; this.o = this.o * .97 + alto * sopro * (.3 + .9 * ab);          // o ar escapa junto com a abertura
    } else { this.o = this.o * .97 + ar * 1.73 * sopro; this.f = 0; this.l1 = 0; }
    e += this.o;
    const b = this.b; let f = e;                                                                          // a onda anda pelo tubo e volta
    for (let i = N - 1; i >= 0; i--) { f -= k[i] * b[i]; b[i + 1] = b[i] + k[i] * f; } b[0] = f; this.ab = ab;
    return f;
  }
}
