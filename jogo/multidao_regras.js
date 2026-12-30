// MULTIDÃO, parte 1: onde os pedestres andam e como reagem. Só contas (sem three.js), para dar para testar com `node --test jogo/testes/multidao.test.mjs`.
//
// - criarMalha: transforma os ladrilhos de rua da cidade em uma malha de calçadas (nós nas esquinas e emendas) e faixas de pedestre.
// - Povo: mantém N pessoas em volta do jogador. Quem fica para trás reaparece adiante, sempre fora da vista.
//   Estados: andar · parado (celular, braços cruzados, conversa) · esperar (carro vindo na travessia) · desviar (carro em cima) · fugir · acuado · caido · levantar

export const LINHA = 4.2;                                                            // distância do meio da rua até a linha de caminhada (calçada vai de 3,5 a 6; os postes ficam em 4,85 e 5,35)
export const VEL = { andar: 1.25, apressado: 1.8, desviar: 4.4, fugir: 5.2 };
const DIRS = { N: [0, -1], S: [0, 1], E: [1, 0], W: [-1, 0] };
const CANTO = [[-1, -1], [1, -1], [1, 1], [-1, 1]];                                   // NW, NE, SE, SW
const LADO = { N: [0, 1], E: [1, 2], S: [3, 2], W: [0, 3] };                          // os dois cantos de cada lado do ladrilho
const lim = (v, a, b) => v < a ? a : v > b ? b : v, hyp = Math.hypot;
export const giro = (a, b, k) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + lim(d, -k, k); };
export function sorteio(s = 1) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

/** ruas: Set 'gx,gz'; liga(gx, gz, 'N'|'S'|'E'|'W'): há rua para aquele lado; livre(x, z): cabe uma pessoa ali.
 * extras: caminhos a mais (praça, parque): listas de pontos [x, z]; pontos repetidos se juntam e as pontas se ligam à calçada mais próxima */
export function criarMalha({ ruas, liga, tile = 12, livre = () => true, minimo = 24, extras = [] }) {
  const nos = [], por = new Map();
  const no = (gx, gz, c) => { const k = `${gx},${gz},${c}`; let n = por.get(k); if (!n) { n = { i: nos.length, x: gx * tile + CANTO[c][0] * LINHA, z: gz * tile + CANTO[c][1] * LINHA, viz: [] }; por.set(k, n); nos.push(n); } return n; };
  const une = (a, b, faixa) => {
    if (!faixa) { const d = hyp(b.x - a.x, b.z - a.z), q = Math.ceil(d / 0.8); for (let i = 0; i <= q; i++) if (!livre(a.x + (b.x - a.x) * i / q, a.z + (b.z - a.z) * i / q)) return; }
    a.viz.push({ n: b, faixa }); b.viz.push({ n: a, faixa });
  };
  for (const c of ruas) {
    const [gx, gz] = c.split(',').map(Number), l = Object.keys(DIRS).filter(d => liga(gx, gz, d)), esquina = l.length >= 3;
    for (const d in LADO) { const [p, q] = LADO[d], tem = l.includes(d); if (!tem || esquina) une(no(gx, gz, p), no(gx, gz, q), tem); }
    if (l.includes('N') && ruas.has(`${gx},${gz - 1}`)) { une(no(gx, gz, 0), no(gx, gz - 1, 3), false); une(no(gx, gz, 1), no(gx, gz - 1, 2), false); }
    if (l.includes('W') && ruas.has(`${gx - 1},${gz}`)) { une(no(gx, gz, 0), no(gx - 1, gz, 1), false); une(no(gx, gz, 3), no(gx - 1, gz, 2), false); }
  }
  const daRua = nos.length, solto = (x, z) => { const k = `${x.toFixed(1)};${z.toFixed(1)}`; let n = por.get(k); if (!n) { n = { i: nos.length, x, z, viz: [] }; por.set(k, n); nos.push(n); } return n; };
  for (const L of extras) {
    const P = L.map(q => solto(q[0], q[1])); for (let i = 1; i < P.length; i++) if (P[i] !== P[i - 1]) une(P[i - 1], P[i], false);
    if (P[0] !== P.at(-1)) for (const e of [P[0], P.at(-1)]) nos.slice(0, daRua).filter(n => hyp(n.x - e.x, n.z - e.z) < 7).sort((a, b) => hyp(a.x - e.x, a.z - e.z) - hyp(b.x - e.x, b.z - e.z)).slice(0, 2).forEach(n => une(e, n, false));
  }
  // pedaços soltos (uma calçada fechada por muro, por exemplo) prenderiam gente: ficam só os grandes
  const visto = new Set(), bons = [];
  for (const n of nos) { if (visto.has(n)) continue; const g = [n]; visto.add(n); for (let i = 0; i < g.length; i++) for (const v of g[i].viz) if (!visto.has(v.n)) { visto.add(v.n); g.push(v.n); } if (g.length >= minimo) bons.push(...g); }
  bons.forEach((n, i) => { n.i = i; }); return bons;
}

export class Povo {
  /** malha: nós de criarMalha; colidir(x, z, r) -> {x, z} empurra para fora das paredes; piso(x, z) -> altura do chão; tipos: quantos modelos existem */
  constructor({ malha, colidir = (x, z) => ({ x, z }), piso = () => 0.15, tipos = 1, semente = 7 }) {
    this.malha = malha; this.colidir = colidir; this.piso = piso; this.tipos = tipos; this.R = sorteio(semente); this.gente = []; this.raio = 60; this.tVaga = 0;
  }
  /** quantas pessoas, em que raio elas se concentram e até onde são desenhadas (além disso podem sumir mesmo de frente) */
  definir(quantos, raio, visao = raio) {
    this.raio = raio; this.visao = Math.max(raio, visao);
    while (this.gente.length > quantos) this.gente.pop();
    while (this.gente.length < quantos) this.gente.push(this._nova(this.gente.length));
  }
  _nova(id) {
    const R = this.R; return { id, tipo: id % this.tipos, x: 0, z: 0, y: 0.15, ry: 0, v: 0, ativo: false, estado: 'andar', t: 0, dur: 0, de: null, para: null, faixa: false, jx: 0, jz: 0, passo: 0.88 + R() * 0.3, calmo: R(), coragem: R(), distraido: R() < 0.22,
      gesto: null, olhar: 0, olharAlvo: 0, preso: 0, medo: null, medoEm: -1, reage: -1, dx: 0, dz: 0, morto: false, acertos: 0, tMorto: 0, tMedo: 0 };
  }
  _zera(n) { n.estado = 'andar'; n.t = 0; n.v = 0; n.gesto = null; n.olhar = n.olharAlvo = 0; n.preso = 0; n.medo = null; n.medoEm = n.reage = -1; n.morto = false; n.acertos = 0; n.tMorto = 0; n.tMedo = 0; n.cx = null; }
  _poe(n, x, z, dmin, dmax, vista, fora = []) {
    const R = this.R, M = this.malha; if (!M.length) return false;
    for (let k = 0; k < 40; k++) {
      const a = M[(R() * M.length) | 0], d = hyp(a.x - x, a.z - z); if (d > dmax + 8 || d < dmin - 8) continue;
      const v = a.viz[(R() * a.viz.length) | 0]; if (!v || v.faixa) continue;
      const u = R(), px = a.x + (v.n.x - a.x) * u, pz = a.z + (v.n.z - a.z) * u, D = hyp(px - x, pz - z);
      if (D < dmin || D > dmax || (vista && vista(px, pz))) continue;
      if (this.gente.some(o => o !== n && o.ativo && hyp(o.x - px, o.z - pz) < 1.4)) continue;
      this._zera(n); n.ativo = true; n.x = px; n.z = pz; n.y = this.piso(px, pz); this._rumo(n, a, v); n.ry = Math.atan2(v.n.x - px, v.n.z - pz);
      if (R() < 0.3) {
        this._para(n, 6 + R() * 16); const o = R() < 0.6 && fora.find(q => q !== n && !q._par && !(q.ativo && vista && vista(q.x, q.z)));
        if (o) {                                                                      // uma dupla conversando, de frente um para o outro
          const L = hyp(v.n.x - a.x, v.n.z - a.z), ux = (v.n.x - a.x) / L, uz = (v.n.z - a.z) / L; this._zera(o); o.ativo = o._par = true; o.x = px + ux * 1.15; o.z = pz + uz * 1.15; o.y = n.y; this._rumo(o, v.n, { n: a, faixa: false }); n.ry = Math.atan2(ux, uz); o.ry = n.ry + Math.PI;
          this._para(o, n.dur = 14 + R() * 20, 'conversa'); n.gesto = 'conversa';
        }
      }
      return true;
    }
    return false;
  }
  _rumo(n, de, viz) { n.de = de; n.para = viz.n; n.faixa = viz.faixa; const R = this.R; n.jx = (R() - 0.5) * 0.5; n.jz = (R() - 0.5) * 0.5; }
  _para(n, dur, gesto) { n.estado = 'parado'; n.t = 0; n.dur = dur; n.gesto = gesto || ['celular', 'bracos', 'parado', 'celular'][(this.R() * 4) | 0]; }

  /** barulho de perigo: tiro, explosão, monstro. raio em metros; forca 2 = ninguém fica parado */
  perigo(x, z, raio = 40, forca = 1) {
    for (const n of this.gente) {
      if (!n.ativo || n.morto || n.estado === 'levantar') continue; const d = hyp(n.x - x, n.z - z); if (d > raio) continue;
      n.medo = { x, z, raio, forca }; if (n.estado !== 'fugir' && n.estado !== 'acuado' && n.medoEm < 0) n.medoEm = 0.08 + this.R() * 0.35 + d / 120; else n.t = Math.min(n.t, 1);
    }
  }
  /** 1º acerto assusta, o 2º derruba (a mesma regra dos pedestres antigos). Devolve true se caiu */
  atingir(n, golpes = 1, x = n.x - Math.sin(n.ry), z = n.z - Math.cos(n.ry)) {
    if (n.morto) return false; n.acertos += golpes;
    if (n.acertos >= 2) { n.morto = true; n.tMorto = 0; n.estado = 'caido'; n.v = 0; n.medo = null; n.medoEm = n.reage = -1; this.perigo(n.x, n.z, 16, 1); return true; }
    n.medo = { x, z, raio: 30, forca: 2 }; n.medoEm = 0.12; return false;
  }
  _foge(n) {
    n.medoEm = -1; if (n.estado !== 'desviar') n.cx = null; const m = n.medo; if (!m) return; const d = hyp(n.x - m.x, n.z - m.z);
    if (m.forca < 2 && n.coragem < 0.2 && d > 5) { n.estado = 'acuado'; n.t = 0; n.dur = 3 + this.R() * 4; return; }
    n.estado = 'fugir'; n.t = 0; n.dur = 7 + this.R() * 6; n.gesto = null;
    if (n.de && n.para) { const f = (a) => hyp(a.x - m.x, a.z - m.z) - hyp(a.x - n.x, a.z - n.z) * 0.35; if (f(n.de) > f(n.para)) { const a = n.de; n.de = n.para; n.para = a; } }
  }
  _escolhe(n) {                                                                       // chegou ao nó: para onde agora?
    const a = n.para, V = a.viz; if (!V.length) return;
    if (n.estado === 'fugir' && n.medo) { let m = null, b = -1e9; for (const v of V) { const s = hyp(v.n.x - n.medo.x, v.n.z - n.medo.z) + this.R() * 4 - (v.n === n.de ? 5 : 0); if (s > b) { b = s; m = v; } } this._rumo(n, a, m); return; }
    const dx = a.x - n.de.x, dz = a.z - n.de.z, L = hyp(dx, dz) || 1; let soma = 0; const P = V.map(v => { const ex = v.n.x - a.x, ez = v.n.z - a.z, c = (ex * dx + ez * dz) / (L * (hyp(ex, ez) || 1)); const p = v.n === n.de ? (V.length === 1 ? 1 : 0.03) : v.faixa ? (c > 0.5 ? 1.1 : 0.45) : 0.7 + c; soma += Math.max(0.02, p); return Math.max(0.02, p); });
    let r = this.R() * soma, i = 0; while (i < V.length - 1 && (r -= P[i]) > 0) i++;
    this._rumo(n, a, V[i]);
    if (!n.faixa && this.R() < 0.05) this._para(n, 5 + this.R() * 14);
  }
  /** carros: [{ x, z, vx, vz, r }] só os que estão andando; devolve o mais urgente para quem está em (x, z) */
  _ameaca(x, z, carros, horizonte, folga) {
    let m = null, b = horizonte; for (const c of carros) { const s = hyp(c.vx, c.vz); if (s < 3) continue; const ux = c.vx / s, uz = c.vz / s, ex = x - c.x, ez = z - c.z, frente = ex * ux + ez * uz, lado = ex * uz - ez * ux, T = (frente - c.r * 0.6) / s; if (frente > -0.5 && T < b && Math.abs(lado) < c.r * 0.72 + folga) { b = T; m = { c, ux, uz, lado, s, T }; } }
    return m;
  }

  /** jogador: { x, z, vel } ou null; carros em movimento; vista(x, z): true se a câmera vê aquele ponto */
  passo(dt, { x, z, jogador = null, carros = [], obstaculos = [], vista = null }) {
    dt = Math.min(dt, 0.1); const G = this.gente, R = this.R, longe = this.raio + 14;
    // população: quem ficou longe reaparece adiante. Se quase todo mundo ficou longe (viagem rápida), enche em volta de uma vez
    this.tVaga -= dt; if (this.tVaga <= 0) {
      this.tVaga = 0.2; const fora = G.filter(n => !n.ativo || hyp(n.x - x, n.z - z) > longe);
      if (fora.length > G.length * 0.6) { for (const n of fora) if (!n._par && !this._poe(n, x, z, 5, this.raio, null, fora)) n.ativo = false; }
      else for (const n of fora) { const some = !n.ativo || !vista || hyp(n.x - x, n.z - z) > this.visao + 8 || !vista(n.x, n.z); if (some && !n._par && !this._poe(n, x, z, this.raio * 0.6, longe - 1, vista, fora)) n.ativo = false; }
      for (const n of fora) n._par = false;
    }
    for (const n of G) {
      if (!n.ativo) continue; n.t += dt; n.tMedo = Math.max(0, n.tMedo - dt); if (n.tMedo < 2) n.cx = null;
      if (n.estado === 'caido') { n.tMorto += dt; n.v = 0; n.olharAlvo = 0; if (n.tMorto > 30) { n.estado = 'levantar'; n.t = 0; } continue; }
      if (n.estado === 'levantar') { if (n.t > 1.6) { n.morto = false; n.acertos = 0; n.estado = 'andar'; n.t = 0; n.tMedo = 8; } continue; }
      if (n.medoEm >= 0 && (n.medoEm -= dt) < 0) this._foge(n);

      // carro vindo em cima: pula para o lado (com tempo de reação; os distraídos só percebem tarde)
      const am = carros.length ? this._ameaca(n.x, n.z, carros, n.distraido ? 0.55 : 1.7, 0.75) : null;
      if (am && n.estado !== 'desviar') { if (n.reage < 0) n.reage = 0.1 + n.calmo * 0.25; else if ((n.reage -= dt) <= 0) { n.reage = -1; n.estado = 'desviar'; n.t = 0; n.gesto = null; let s = Math.sign(am.lado) || 1; if (Math.abs(am.lado) < 0.5) { const p = this.colidir(n.x + am.uz * 2.4, n.z - am.ux * 2.4, 0.3), q = this.colidir(n.x - am.uz * 2.4, n.z + am.ux * 2.4, 0.3); s = hyp(p.x - n.x, p.z - n.z) >= hyp(q.x - n.x, q.z - n.z) ? 1 : -1; } n.dx = am.uz * s; n.dz = -am.ux * s; n.susto = am.s; n.cx = am.c.x; n.cz = am.c.z; } }
      else if (!am) n.reage = -1;

      let vx = 0, vz = 0, alvo = 0;
      if (n.estado === 'desviar') {
        alvo = VEL.desviar; vx = n.dx; vz = n.dz;
        if (n.t > 0.55 && !am) { if (n.susto > 9) { n.medo = { x: n.cx, z: n.cz, raio: 18, forca: 1.5 }; this._foge(n); if (n.estado === 'fugir') n.dur = 3 + R() * 2; } else { n.estado = 'andar'; n.tMedo = 5; } n.t = 0; }
      } else if (n.estado === 'acuado') { if (n.t > n.dur) { n.medo = n.medo && { ...n.medo, forca: 2 }; if (n.medo) this._foge(n); else n.estado = 'andar'; } }
      else if (n.estado === 'parado') { if (n.t > n.dur) { n.estado = 'andar'; n.t = 0; n.gesto = null; } }
      else {
        if (n.estado === 'fugir' && n.medo && n.t > n.dur && hyp(n.x - n.medo.x, n.z - n.medo.z) > Math.min(n.medo.raio * 0.7, 26)) { n.estado = 'andar'; n.medo = null; n.t = 0; n.tMedo = 12; }
        let ax = n.para.x + n.jx, az = n.para.z + n.jz, ex = ax - n.x, ez = az - n.z, d = hyp(ex, ez);
        if (d < 0.45 || (n.estado === 'fugir' && d < 1)) { this._escolhe(n); ax = n.para.x + n.jx; az = n.para.z + n.jz; ex = ax - n.x; ez = az - n.z; d = hyp(ex, ez) || 1; if (n.faixa && n.estado === 'andar') { n.estado = 'esperar'; n.t = 0; } }
        if (n.estado === 'esperar') {                                                 // olha a rua antes de atravessar
          const mx = (n.de.x + n.para.x) / 2, mz = (n.de.z + n.para.z) / 2; let vem = false; for (const c of carros) { const s = hyp(c.vx, c.vz); if (s < 1.5) continue; const px = mx - c.x, pz = mz - c.z, f = (px * c.vx + pz * c.vz) / s, l = Math.abs(px * c.vz - pz * c.vx) / s; if (f > -3 && f < s * 3.6 + 4 && l < 6) vem = true; }
          n.olharAlvo = Math.sin(n.t * 3.2) * 0.9; if (n.t > 0.9 && !vem || n.t > 12) { n.estado = 'andar'; n.t = 0; }
          n.ry = giro(n.ry, Math.atan2(ex, ez), dt * 4);
        } else if (n.estado !== 'parado') { vx = ex / d; vz = ez / d; alvo = n.estado === 'fugir' ? VEL.fugir * (0.85 + n.calmo * 0.25) : (n.faixa || n.tMedo > 0 ? VEL.apressado : VEL.andar) * n.passo; }
      }
      // não atravessa os outros, nem o jogador, nem carro parado: abre para o lado
      let sx = 0, sz = 0; const parado = n.estado === 'parado' || n.estado === 'acuado' || n.estado === 'esperar';
      for (const o of G) { if (o === n || !o.ativo || o.morto) continue; const ex = n.x - o.x, ez = n.z - o.z; if (ex > 1.1 || ex < -1.1 || ez > 1.1 || ez < -1.1) continue; const d = hyp(ex, ez) || 0.01; if (d < 1.05) { const k = (1.05 - d) * 1.5; sx += ex / d * k + vz * k * 0.8; sz += ez / d * k - vx * k * 0.8; } }
      if (jogador) { const ex = n.x - jogador.x, ez = n.z - jogador.z, d = hyp(ex, ez) || 0.01, rj = jogador.vel > 4 ? 1.7 : 1.1; if (d < rj) { const k = (rj - d) * 2.6; sx += ex / d * k + vz * k * 0.6; sz += ez / d * k - vx * k * 0.6; } }
      for (const c of obstaculos) { const ex = n.x - c.x, ez = n.z - c.z, rr = c.r + 0.45; if (Math.abs(ex) > rr || Math.abs(ez) > rr) continue; const d = hyp(ex, ez) || 0.01; if (d < rr) { const k = (rr - d) * 3 + 0.4; sx += ex / d * k + ez / d * k * 0.8; sz += ez / d * k - ex / d * k * 0.8; } }
      n.v += lim(alvo - n.v, -dt * 12, dt * (n.estado === 'andar' ? 4 : 11));
      let mx = vx * n.v + sx, mz = vz * n.v + sz; const m = hyp(mx, mz), max = Math.max(n.v, parado ? 1.2 : 1.8); if (m > max) { mx *= max / m; mz *= max / m; }
      const ax = n.x, az = n.z; if (m > 0.02) {
        let nx = n.x + mx * dt, nz = n.z + mz * dt; const naLinha = n.de && Math.abs((nx - n.de.x) * (n.para.z - n.de.z) - (nz - n.de.z) * (n.para.x - n.de.x)) < 0.45 * hyp(n.para.x - n.de.x, n.para.z - n.de.z);
        if (!naLinha || n.estado === 'desviar') { const c = this.colidir(nx, nz, 0.28); nx = c.x; nz = c.z; }
        if (!n.faixa && n.de && (n.estado === 'andar' || n.estado === 'parado')) {      // desviar de alguém não empurra ninguém para a pista
          const ex = n.para.x - n.de.x, ez = n.para.z - n.de.z, L = hyp(ex, ez) || 1, lado = ((nx - n.de.x) * ez - (nz - n.de.z) * ex) / L, sobra = Math.abs(lado) - 0.55; if (sobra > 0) { const k = Math.min(sobra, dt * 2.2) * Math.sign(lado); nx -= ez / L * k; nz += ex / L * k; }
        }
        n.x = nx; n.z = nz;
      }
      const andou = hyp(n.x - ax, n.z - az); n.anda = andou / dt;
      if (alvo > 0.5 && n.anda < alvo * 0.2) { n.preso += dt; if (n.preso > 1.6) { n.preso = 0; if (n.para.viz.length && n.de) { const a = n.de; n.de = n.para; n.para = a; } } } else n.preso = Math.max(0, n.preso - dt * 2);
      if (alvo > 0.1 && andou > 1e-4) n.ry = giro(n.ry, Math.atan2(n.x - ax, n.z - az), dt * (n.estado === 'andar' ? 5 : 12));
      n.y += lim(this.piso(n.x, n.z) - n.y, -dt * 1.6, dt * 1.6);

      // repara no jogador que passa perto (ou no carro que quase pegou)
      if (n.estado === 'andar' || n.estado === 'parado') {
        n.olharAlvo = 0; let ox = null, oz; if (n.tMedo > 2 && n.cx != null) { ox = n.cx; oz = n.cz; } else if (jogador && hyp(jogador.x - n.x, jogador.z - n.z) < 5.5) { ox = jogador.x; oz = jogador.z; }
        if (ox != null) { let a = Math.atan2(ox - n.x, oz - n.z) - n.ry; a = Math.atan2(Math.sin(a), Math.cos(a)); if (Math.abs(a) < 1.9) n.olharAlvo = lim(a, -1.15, 1.15); if (n.estado === 'parado' && Math.abs(a) > 0.9 && jogador && hyp(jogador.x - n.x, jogador.z - n.z) < 2.6) n.ry = giro(n.ry, n.ry + a, dt * 2); }
      } else if (n.estado !== 'esperar') n.olharAlvo = 0;
      n.olhar += lim(n.olharAlvo - n.olhar, -dt * 4, dt * 4);
    }
  }
  /** a pessoa mais próxima atravessada pelo segmento a→b ({x, y, z}); usado pelos tiros */
  noSegmento(a, b, folga = 0.32, desde = 0) {
    const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, h2 = dx * dx + dz * dz; if (h2 < 1e-6) return null; const L = Math.sqrt(h2 + dy * dy); let m = null, bT = 1 + 0.4 / L;
    for (const n of this.gente) { if (!n.ativo || n.morto) continue; const T = ((n.x - a.x) * dx + (n.z - a.z) * dz) / h2; if (T * L < desde || T >= bT) continue; const y = a.y + dy * T; if (hyp(a.x + dx * T - n.x, a.z + dz * T - n.z) < folga && y > n.y - 0.05 && y < n.y + (n.estado === 'acuado' ? 1.25 : 1.85)) { bT = T; m = n; } }
    return m;
  }
}
