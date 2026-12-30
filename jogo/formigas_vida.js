// VIDA DE FORMIGA, a simulação: a jogadora, as amigas, a trilha, os perigos e o andamento das missões. Só regras (roda no Node, sem three.js):
// a tela (formigas.js) lê este estado para desenhar e passa os comandos em `ctrl`.
import { V, lim, mix, sorte, Andarilho, Caminho, buscarRota } from './formigas_regras.js';
import { Mapa, CALCADA, VALA, ILHA, chaoLiso } from './formigas_mapa.js';
import { ESPECIES, MISSOES, Roteiro, tarefaLivre } from './formigas_missoes.js';
const N_AMIGAS = { leve: { ronda: 12, trilha: 22, exercito: 90 }, medio: { ronda: 24, trilha: 34, exercito: 170 }, alto: { ronda: 38, trilha: 48, exercito: 260 } };
const COMIDA = new Set(['fungo', 'semente', 'carne', 'farelo', 'acucar', 'mel']), PASSADA = 68, SAPATO = { c: 27, l: 10 };
const ITEM_DE = { folhas: 'folha', fungo: 'fungo', lixo: 'lixo', tampao: 'grao', sementes: 'semente', grilo: 'carne', acucar: 'acucar', bolo: 'farelo', chao_cozinha: 'farelo', farelos: 'farelo', mel: 'mel', pulgoes: 'mel', larvas: 'larva', larvas_ninho: 'larva', graos_fora: 'grao', restos_besouro: 'carne', restos_lagartixa: 'carne', madeira: 'serragem', presas: 'carne', feridas: 'amiga', flor: 'petala' };
const FEMININO = { folha: 'folha', fungo: 'fungo', lixo: 'lixo', grao: 'grão de terra', semente: 'semente', carne: 'pedaço', acucar: 'cristal de açúcar', farelo: 'farelo', mel: 'gota doce', larva: 'larva', serragem: 'serragem', amiga: 'amiga ferida', petala: 'pétala' };
export const NOME_ITEM = FEMININO;

/** gente andando pelo quintal. `pes` = altura e lugar de cada sola; a tela troca pelos pés do modelo quando ele está carregado */
export class Pessoa {
  constructor(id, rota, vel = 105, volta = false) { this.id = id; this.des = 0; this.rota = rota; this.vel = vel; this.volta = volta; this.s = 0; this.L = [0]; for (let i = 1; i < rota.length; i++) this.L.push(this.L[i - 1] + V.dist(rota[i - 1], rota[i])); this.tam = this.L[this.L.length - 1]; this.pes = [{ x: 0, y: 9, z: 0, chao: false }, { x: 0, y: 9, z: 0, chao: false }]; this.p = rota[0].slice(); this.ry = 0; this.clipe = 'Andar'; this.real = false; this.fim = false; this.passo(0); }
  em(s) { const R = this.rota, L = this.L; let i = 1; while (i < R.length - 1 && L[i] < s) i++; const k = lim((s - L[i - 1]) / (L[i] - L[i - 1]), 0, 1), a = R[i - 1], b = R[i]; return [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k), Math.atan2(b[0] - a[0], b[2] - a[2])]; }
  /** acerta o compasso para que o pé esquerdo pise justo na altura `s` da rota */
  pisaEm(s) { const c = 2 * PASSADA; this.des = ((PASSADA * .5 - s) % c + c) % c; }
  passo(dt) {
    if (this.vel) this.s += this.vel * dt; if (this.s > this.tam) { this.fim = true; this.s = this.tam; } const [x, y, z, r] = this.em(this.s); this.p = [x, y, z]; let d = (r - this.ry) % 6.2832; if (d > 3.1416) d -= 6.2832; if (d < -3.1416) d += 6.2832; this.ry += dt ? d * Math.min(1, dt * 6) : d; if (this.real) return;
    for (const k of [0, 1]) { const f = (this.s + this.des) / (2 * PASSADA) + k * .5, ph = f - Math.floor(f), base = this.s - ph * 2 * PASSADA, no = ph < .5, q = no ? 0 : (ph - .5) * 2, [fx, , fz] = this.em(lim(base + PASSADA * .5 + 2 * PASSADA * q, 0, this.tam)), l = k ? 9 : -9; Object.assign(this.pes[k], { x: fx + Math.cos(this.ry) * l, z: fz - Math.sin(this.ry) * l, y: no ? 0 : 11 * Math.sin(Math.PI * q) }); }
  }
}

export class Vida {
  /** missao: índice da missão, ou null para vida livre */
  constructor(esp, missao = null, { nivel = 'medio', semente = 7 } = {}) {
    this.esp = esp; this.E = ESPECIES[esp]; this.nivel = nivel; this.N = N_AMIGAS[nivel]; this.r = sorte(semente); this.mapa = new Mapa(esp); this.S = this.mapa.S; this.P = this.mapa.pontos; this.F = this.mapa.fontes; this.livre = missao === null; this.m = this.livre ? { id: 'livre', nome: 'Vida livre', passos: [tarefaLivre(esp, this.r)] } : MISSOES[esp][missao]; this.i = missao; this.rot = new Roteiro(this.m);
    this.t = 0; this.tp = 0; this.ev = []; this.msg = null; this.ctrl = { mx: 0, mz: 0, corre: false, agarra: false }; this.tamanho = this.E.tam; this._lugares();
    const c = this.m.comeca || 'largada', L = this.P[c]; this.eu = new Andarilho(this.S, L.p, [0, 0, 1]); this.eu.poe(L.p, [0, 0, 1]); this.modo = 'anda'; this.tm = 0; this.pernas = 0; this.carga = null; this.folego = 1; this.barriga = 1; this.clipe = 'parado'; this.fase = 0; this.vel = 0; this.achata = 1; this.forca = 0; this.cima = this.eu.n.slice();
    this.rastro = new Caminho(1.1, 1400); this.rastro.poe(this.eu.p, this.eu.n); this.trilha = new Caminho(1.1, 1600); this.marca = false; this.trilhaPronta = false; this.amigas = []; this.pessoas = []; this.gotas = []; this.vento = { t: 0, f: [0, 0, 0], aviso: 0, prox: 5 }; this.agua = -8; this.esponja = null; this.bichos = {}; this.aneis = null; this.graveto = null; this.ponte = 0; this.crianca = null; this.tPessoa = 1; this.tGota = 1; this.tEsp = 6; this.tCri = 120; this.entregues = 0; this.guia = { L: null, gen: null, alvo: null, t: 0 }; this.seguro = L.p.slice();
    this._ronda(); if (this.m.ponte) this._fazPonte(true); if (esp === 'correicao') this.chamar(24, true); this._entra();
  }
  get passo() { return this.rot.passo; }
  avisa(t, tipo = '') { this.msg = { t, tipo, ate: this.t + 3.4 }; }
  toca(n) { this.ev.push(n); }
  _cola(p) { return this.mapa._cola(p); }
  _lugares() {
    const P = this.P, F = this.F, r = this.r, M = this.mapa, em = (p, d0, d1, n, sobe = .4) => Array.from({ length: n }, (_, i) => { const a = i / n * 6.283 + r() * .5, d = mix(d0, d1, r()); return this._cola([p[0] + Math.cos(a) * d, p[1] + sobe, p[2] + Math.sin(a) * d]); }), chao = (x, z) => this._cola([x, M.altura(x, z) + .2, z]);
    if (M.ninho) { const [x, z] = M.ninho; F.fungo = em(P.jardim.p, 2, 6, 6); F.lixo = em(P.lixo.p, .6, 3, 6); F.tampao = [P.tampao]; F.larvas = Array.from({ length: 6 }, (_, i) => chao(x + Math.cos(i + .4) * (15 + i % 3 * 3), z + Math.sin(i + .4) * (15 + i % 3 * 3))); F.graos_fora = Array.from({ length: 7 }, (_, i) => chao(x + Math.cos(i * .9 + 2) * (18 + i % 2 * 5), z + Math.sin(i * .9 + 2) * (18 + i % 2 * 5))); P.depejo = chao(x - 30, z + 24); P.tenis = { p: [x + 17, chaoLiso(x + 17, z + 8) + 4, z + 8], n: [0, 1, 0] }; }
    P.baixada = chao(70, 70); F.presas = em([30, chaoLiso(30, -302) + .3, -302], 1, 6, 4); P.beira_mesa = this._cola([-342, 78.2, 22]); P.grilo = F.grilo[0]; F.restos_besouro = em(P.besouro.p, 3, 7, 5); F.restos_lagartixa = em(P.lagartixa.p, 3, 8, 5); F.flor = [P.flor]; F.flor[0].fixa = true;
    if (this.esp === 'tecela') { const c = M.casulo; F.juntas = [[-9, 2, 5], [3, 1, 12.5], [8, 5, -5]].map(q => this._cola(V.soma(c, q))); F.larvas_ninho = em(P.rainha.p, 1.5, 3.4, 4); }
    if (this.esp === 'carpinteira') { const { a, b } = M.toco; F.madeira = [.3, .42, .55, .66, .75].map(k => { const m = V.mix(a, b, k); return this._cola([m[0], m[1] - 5, m[2]]); }); F.feridas = [[168, 88], [206, 116], [160, 30]].map(q => chao(...q)); F.macas = [[-3, -7], [-8, 0], [-4, 8]].map(q => chao(P.casa.p[0] + q[0] - 8, P.casa.p[2] + q[1])); }
  }
  // ---------------------------------------------------------------------------------------------- passos da missão
  _entra() {
    const s = this.passo; if (!s) return; this.tp = 0; this.pegos = new Set(); this.fonte = s.de && this.F[s.de] || null; this.toques = {}; this.guia.L = null; this.guia.alvo = null; const M = this.mapa;
    if (s.t === 'trilha') { this.trilha.limpa(); this.trilhaPronta = false; this.marca = false; this.amigas = this.amigas.filter(a => a.modo !== 'trilha'); this.entregues = 0; }
    if (s.tampa && !this.tampao) { const p = this.P.tampao.p; this.tampao = this.S.poe({ t: 'bola', c: [p[0], p[1] + 2, p[2] - 1.5], ra: 3.1, mat: 'terra', oculto: true, tag: 'tampao' }); this.toca('tampao'); }
    if (s.monte) { M.monte = s.de === 'graos_fora' ? .8 : 1.4; this.toca('ninho'); }
    if (s.t === 'limpa') this.bichos[s.o] ||= { v: s.n, m: s.n };
    if (s.o === 'joaninha') this.bichos.joaninha = { v: s.n, m: s.n, p: this.F.pulgoes[2] };
    if (s.o === 'tenis') this._tenis(true); if (s.t === 'crianca') this.crianca = { t: 0, pulos: 0, f: 'vem' }; if (s.t === 'grupo') { const g = this.P[s.o]; this.graveto = { p: g.p.slice(), a: .4, chegou: false }; } if (s.t === 'grupo' || s.t === 'chama' && MISSOES[this.esp].some(m => m === this.m && m.passos.some(p => p.t === 'grupo'))) this.graveto ||= { p: this.P.graveto.p.slice(), a: .4, chegou: false };
    if (s.t === 'aneis') { const a = this.P.beirada.p, b = this.P.casa.p; this.aneis = Array.from({ length: 5 }, (_, i) => { const k = (i + .75) / 5; return { p: [mix(a[0], b[0], k) + Math.sin(i * 2.2) * 26, mix(a[1] - 40, b[1] + 46, k), mix(a[2] - 60, b[2] + 14, k)], ok: false }; }); }
    if (s.ajuda) for (const a of this.amigas) if (a.modo === 'ronda' && this.r() < .6) { a.modo = 'ajuda'; a.vai = true; }
    if (this.carga && s.item && this.carga.item !== s.item) this.carga = null;
    this.toca('passo');
  }
  _fecha(res) {
    if (!res) return; this.toca('soma'); if (res === 'mais') return; const a = this.m.passos[this.rot.i - 1]; if (a.tampa && this.tampao) { this.S.tira(this.tampao); this.tampao = null; this.toca('tampao'); } if (a.monte) { this.mapa.monte = 5; this.toca('ninho'); }
    if (a.ajuda) for (const q of this.amigas) if (q.modo === 'ajuda') { q.modo = 'ronda'; q.item = null; }
    if (res === 'fim') { if (this.livre) { this.livres = (this.livres || 0) + 1; this.toca('tarefa'); this.m = { id: 'livre', nome: 'Vida livre', passos: [tarefaLivre(this.esp, this.r)] }; this.rot = new Roteiro(this.m); this.avisa('Tarefa feita! Já tem outra esperando.', 'bom'); return this._entra(); } this.acabou = true; this.toca('fim'); return; }
    this.toca('avanca'); this._entra();
  }
  /** para onde a guia aponta agora */
  alvo() {
    const s = this.passo; if (!s || this.acabou) return null; const P = this.P, e = this.eu.p, pertoDe = L => { let m = 1e9, q = null; for (const x of L) if (!this.pegos.has(x)) { const d = V.dist(x.p, e); if (d < m) { m = d; q = x; } } return q; };
    if (s.t === 'vai') return P[s.a]; if (s.t === 'leva') { if (this.carga?.item === s.item) return s.para === 'juntas' ? pertoDe(this.F.juntas.filter(q => !(this.toques.j || []).includes(q))) : P[s.para]; return pertoDe(this.fonte); }
    if (s.t === 'trilha') return this.trilhaPronta ? null : this.marca ? P[s.ate] : P[s.de]; if (s.t === 'limpa') return P[s.o]; if (s.t === 'grupo') return this.modo === 'arrasta' ? P[s.ate] : this.graveto; if (s.t === 'morde') return s.o === 'tenis' ? { ...P.tenis, p: [P.tenis.p[0] - 6, P.tenis.p[1] - 3.6, P.tenis.p[2]] } : this.bichos.joaninha?.p; if (s.t === 'aperta') return pertoDe(this.F[s.de].filter(q => (this.toques[this.F[s.de].indexOf(q)] || 0) < s.golpes)); if (s.t === 'gota') return P.pia; if (s.t === 'ponte') return P.vala; if (s.t === 'jangada') return P[s.ate]; if (s.t === 'aneis') return this.eu.preso ? P.beirada : this.aneis.find(a => !a.ok); return null;
  }
  // ---------------------------------------------------------------------------------------------- comandos
  /** o que o botão Ação faz agora */
  verbo() {
    const s = this.passo, e = this.eu.p, R = 4.4 + this.tamanho; if (this.acabou) return null; if (this.modo === 'gota') return 'Escapar'; if (this.modo === 'sola') return 'Soltar'; if (this.modo === 'arrasta') return 'Largar'; if (this.modo !== 'anda') return null;
    if (s) {
      if (s.t === 'leva' && !this.carga && this.fonte.some(q => !this.pegos.has(q) && V.dist(q.p, e) < R + (s.de === 'tampao' ? 5 : 0))) return s.verbo; if (s.t === 'trilha' && this.trilhaPronta && !this.carga && V.dist(this.P[s.ate].p, e) < 12) return 'Pegar';
      if (s.t === 'limpa' && V.dist(this.P[s.o].p, e) < 13) return 'Morder'; if (s.t === 'grupo' && V.dist(this.graveto.p, e) < 11) return 'Segurar'; if (s.t === 'morde' && (s.o === 'tenis' ? V.dist(this.P.tenis.p, e) < 19 : V.dist(this.bichos.joaninha.p.p, e) < 11)) return this.esp === 'lavape' ? 'Ferroar' : 'Morder'; if (s.t === 'aperta' && this.F[s.de].some((q, i) => (this.toques[i] || 0) < s.golpes && V.dist(q.p, e) < R + 1.5)) return s.verbo; if (s.t === 'ponte' && V.dist(this.P.vala.p, e) < 16) return 'Fazer ponte';
    }
    if (this.carga) return 'Largar'; if (this._comida()) return 'Comer'; return null;
  }
  _comida() { const e = this.eu.p; for (const k of ['fungo', 'acucar', 'bolo', 'farelos', 'chao_cozinha', 'mel', 'grilo', 'sementes', 'pulgoes']) for (const q of this.F[k] || []) if (V.dist(q.p, e) < 4.2 + this.tamanho) return k; return null; }
  acao() {
    const v = this.verbo(), s = this.passo, e = this.eu.p; if (!v) return; this.trab = .45;
    if (this.modo === 'gota') { this.forca += .1; this.toca('gota'); if (this.forca >= 1) { this.modo = 'anda'; this.forca = 0; this.imune = 6; this.toca('ploc'); this.avisa('Ploc! Você furou a gota.', 'bom'); if (s?.t === 'gota') this._fecha(this.rot.soma()); } return; }
    if (this.modo === 'sola') return this._soltaSola(); if (this.modo === 'arrasta') { this.modo = 'anda'; return; }
    if (v === 'Comer') { this.barriga = Math.min(1.45, this.barriga + .15); this.folego = 1; this.toca('come'); return this.avisa('Nham! Fôlego cheio.', 'bom'); }
    if (v === 'Largar') { this.carga = null; this.toca('larga'); return; }
    if (s.t === 'leva') { let m = 1e9, q = null; for (const x of this.fonte) if (!this.pegos.has(x)) { const d = V.dist(x.p, e); if (d < m) { m = d; q = x; } } if (s.gasta !== 0 && s.de !== 'tampao' && s.de !== 'flor') this.pegos.add(q); if (this.pegos.size >= this.fonte.length) this.pegos.clear(); this.carga = { item: s.item }; this.toca('pega'); return; }
    if (s.t === 'trilha') { this.carga = { item: s.item }; this.toca('pega'); return; }
    if (s.t === 'limpa') { this.toca('morde'); this.bichos[s.o].v -= 1; return this._limpou(s); }
    if (s.t === 'grupo') { if (this._comigo() < s.com) return this.avisa(`É pesado demais! Chame ${s.com} amigas.`, 'ruim'); this.modo = 'arrasta'; this.toca('pega'); return; }
    if (s.t === 'morde') { this.toca('morde'); const k = this._fecha.bind(this); if (s.o === 'joaninha') { this.bichos.joaninha.v--; if (this.bichos.joaninha.v <= 0) this.toca('voa'); } const x = this.rot.soma(this.E.morde && s.o !== 'tenis' ? 2 : 1); if (x && x !== 'mais' && s.o === 'tenis') { this._tenis(false); this.crianca = { t: 0, f: 'foge' }; this.toca('ai'); } return k(x); }
    if (s.t === 'aperta') { if (s.com && this._comigo() < s.com) return this.avisa(`Sozinha não dá. Junte ${s.com} amigas perto de você.`, 'ruim'); const L = this.F[s.de], i = L.reduce((b, q, j) => (this.toques[j] || 0) < s.golpes && V.dist(q.p, e) < (b < 0 ? 1e9 : V.dist(L[b].p, e)) ? j : b, -1); this.toques[i] = (this.toques[i] || 0) + 1; this.toca('morde'); if (this.toques[i] >= s.golpes) this._fecha(this.rot.soma()); return; }
    if (s.t === 'ponte') { if (this._comigo() < 20) return this.avisa('Falta gente. Chame mais irmãs.', 'ruim'); this._fazPonte(); this._fecha(this.rot.soma()); }
  }
  pular() { if (this.modo === 'gota' || this.modo === 'sola') return this.acao(); if (this.modo !== 'anda' || !this.eu.preso) return; const n = this.eu.n, f = this.vel > 2 ? this.eu.f : [0, 0, 0]; this.eu.p = V.soma(this.eu.p, n, .5); const an = this.carga?.item === 'petala' && this.passo?.t === 'aneis' && this.aneis.find(x => !x.ok); if (an) { const u = V.un([an.p[0] - this.eu.p[0], 0, an.p[2] - this.eu.p[2]]); this.eu.p[1] += 2; this.eu.solta([u[0] * 105, 120, u[2] * 105]); } else this.eu.solta(V.soma(V.esc(n, n[1] > .3 ? 88 : 60), f, 30)); this.toca('pula'); }
  marcar() {
    if (this.modo !== 'anda') return; this.marca = !this.marca; this.toca(this.marca ? 'cheiro' : 'larga'); const s = this.passo;
    if (this.marca) { if (s?.t === 'trilha' && !this.trilhaPronta && V.dist(this.P[s.de].p, this.eu.p) > 22) { this.marca = false; return this.avisa('Comece a trilha na porta de casa.', 'ruim'); } this.trilha.limpa(); this.trilhaPronta = false; this.trilha.poe(this.eu.p, this.eu.n); this.avisa('Cheiro ligado: ande e deixe a trilha.', 'bom'); }
  }
  /** chama as amigas; na correição vem um pelotão por vez */
  chamar(n = this.E.porVez || 5, ja = false) {
    if (this.modo !== 'anda' && this.modo !== 'arrasta' || !ja && this.t < (this.tCh || 0)) return; this.tCh = this.t + .7; const max = Math.min(this.E.chama, this.N.exercito), tem = this.amigas.filter(a => a.modo === 'segue').length, q = Math.min(n, max - tem); if (q <= 0) return !ja && this.avisa('Todas já estão com você!'); this.toca('chama');
    const e = this.eu; for (let i = 0; i < q; i++) { const a = this.r() * 6.283, d = ja ? 4 + 14 * this.r() : 16 + 16 * this.r(), t = V.un(V.plano([Math.cos(a), .01, Math.sin(a)], e.n)), c = this._cola(V.soma(V.soma(e.p, t, d), e.n, .4)); this._nova({ p: c.p, n: c.n, modo: 'segue' }); }
  }
  _comigo(r = 46) { const e = this.eu.p; let q = 0; for (const a of this.amigas) if (a.modo === 'segue' && V.dist(a.p, e) < r) q++; return q; }
  // ---------------------------------------------------------------------------------------------- amigas
  _nova(o) { const r = this.r, a = { p: [0, 0, 0], n: [0, 1, 0], f: [1, 0, 0], modo: 'ronda', s: 0, lado: (r() - .5) * 3.2, tam: this.E.tam * mix(.78, 1.02, r()), tom: mix(.85, 1.15, r()), fase: r(), clipe: 'andar', item: null, t: r() * 4, vk: mix(.9, 1.12, r()), id: this.amigas.length, v: 0, ...o }; a.f = V.un(V.plano([r() - .5, r() - .5, r() - .5], a.n)); this.amigas.push(a); return a; }
  _ronda() { const P = this.P, L = this.mapa.ninho ? ['entrada', 'salao', 'jardim', 'bercario', 'rainha', 'largada', 'fora'] : ['casa', 'largada', 'fora', 'rainha']; for (let i = 0; i < this.N.ronda; i++) { const c = P[L[i % L.length]], a = this.r() * 6.283, d = 1 + 6 * this.r(), q = this._cola([c.p[0] + Math.cos(a) * d, c.p[1] + .5, c.p[2] + Math.sin(a) * d]); this._nova({ p: q.p, n: q.n, base: c.p }); } }
  /** passo barato: anda no plano da superfície e cola nela */
  _anda(a, alvo, vel, dt) {
    const S = this.S, u = V.sub(alvo, a.p), l = V.tam(u); let w = V.plano(u, a.n), k = V.tam(w); const mv = Math.min(vel * dt, l); if (l < .25 || k < 1e-4) { a.v = 0; return l; } w = V.esc(w, 1 / k); a.f = V.un(V.plano(V.mix(a.f, w, Math.min(1, dt * 9)), a.n)); if (!Number.isFinite(a.f[0])) a.f = w; if (l > 60) { a.p = alvo.slice(); } else a.p = V.soma(a.p, w, mv); const d = S.d(a.p[0], a.p[1], a.p[2]); if (Math.abs(d) < 4) { const n = S.normal(a.p[0], a.p[1], a.p[2]); a.p = V.soma(a.p, n, -d); a.n = V.un(V.mix(a.n, n, Math.min(1, dt * 14))); if (V.dot(a.n, n) < .2) a.n = n; } else { const c = this._cola(a.p); a.p = V.mix(a.p, c.p, .5); a.n = c.n; } a.v = mv / Math.max(dt, 1e-4); return l;
  }
  _amigas(dt) {
    const E = this.E, e = this.eu, R = this.rastro, s = this.passo, col = this.esp === 'correicao' ? 7 : 3; let i = 0, nt = 0; const ch = this.modo === 'jangada';
    for (const a of this.amigas) {
      a.t -= dt; let vel = E.vel * a.vk; a.clipe = a.item ? 'carregar' : 'andar'; if (a.queda) { a.queda.v -= 420 * dt; a.p[1] += a.queda.v * dt; if (a.t < -1) { a.queda = null; const c = this._cola(e.p); a.p = c.p; a.n = c.n; } continue; }
      if (a.achata) { a.achata -= dt; a.v = 0; if (a.achata <= 0) a.achata = 0; continue; }
      if (ch && a.modo === 'segue') { const g = i * 2.4, d = 1.2 + Math.sqrt(i) * 1.15; i++; a.p = V.mix(a.p, [e.p[0] + Math.cos(g) * d, e.p[1] - .1 + .12 * Math.sin(this.t * 2 + g), e.p[2] + Math.sin(g) * d], Math.min(1, dt * 5)); a.n = [0, 1, 0]; a.f = V.un([Math.cos(g + 2), 0, Math.sin(g + 2)]); a.clipe = 'agarrar'; a.v = 3; }
      else if (a.modo === 'segue') {
        if (s?.t === 'limpa' && V.dist(e.p, this.P[s.o].p) < 34) { const c = this.P[s.o].p, g = a.id * 2.4 + Math.sin(a.id) * .8, vai = a.item && a.t > 0, d = vai ? 26 + a.id % 9 * 3 : 2.5 + a.id % 7 * 1.3, l = this._anda(a, [c[0] + Math.cos(g) * d, c[1], c[2] + Math.sin(g) * d], vel * 1.4, dt); if (l < 2.5 && !vai) { a.clipe = 'trabalhar'; a.v = 6; if (a.t < 0 && !a.item) { a.item = 'carne'; a.t = 3.5; this.bichos[s.o].v -= .5; } else if (a.t < 0) { a.item = null; a.t = 1.2 + this.r() * 2; } } else if (a.t < 0) { a.item = null; a.t = 1.5; } i++; continue; }
        if (this.modo === 'arrasta' && i < 12) { const g = this.graveto, lad = i % 2 ? 1 : -1, d = (i >> 1) * 6 - 14, dir = [Math.cos(g.a), 0, Math.sin(g.a)], c = this._cola([g.p[0] + dir[0] * d - dir[2] * 3.2 * lad, g.p[1] + 1, g.p[2] + dir[2] * d + dir[0] * 3.2 * lad]); this._anda(a, c.p, vel * 2, dt); a.f = V.un(V.plano(V.sub(g.p, a.p), a.n)); a.clipe = 'agarrar'; a.v = this.vel; i++; continue; }
        if (this.ponte > 0 && this.ponte < 1) { a.clipe = 'agarrar'; i++; continue; }
        const lin = Math.floor(i / col), lat = (i % col - (col - 1) / 2) * 2.1 + a.lado * .25, q = R.em(R.fim - 3.6 - lin * 2.5 - Math.abs(a.lado) * .5); i++; if (!q) continue; const dir = V.un(V.cruz(q.n, q.f)), alvo = V.soma(q.p, dir, lat), l = V.dist(alvo, a.p); if (l > 1.2) this._anda(a, alvo, Math.min(this.E.corre * 2, vel * (l > 14 ? 2.6 : l > 5 ? 1.7 : 1.05)), dt); else { a.v = 0; a.clipe = a.item ? 'carregar' : 'parado'; }
      } else if (a.modo === 'trilha') {
        nt++; const T = this.trilha.tam; a.s += a.dir * vel * 1.55 * dt; if (a.s > T) { a.s = T; a.dir = -1; a.item = s?.t === 'trilha' ? s.item : a.item; } if (a.s < 0) { a.s = 0; if (a.item) { a.item = null; this.entregues++; if (s?.t === 'trilha') this._fecha(this.rot.soma()); } a.dir = 1; } const q = this.trilha.em(a.s); if (!q) { a.modo = 'ronda'; a.base = a.p; continue; } const dir = V.un(V.cruz(q.n, q.f)); this._anda(a, V.soma(q.p, dir, a.lado * .5 + a.dir * .8), vel * 2.2, dt); if (V.dist(a.p, q.p) < 4) a.f = V.un(V.plano(V.mix(a.f, V.esc(q.f, a.dir), .2), a.n));
      } else {                                                                                       // ronda e ajuda: idas e vindas perto da base
        const aj = a.modo === 'ajuda' && s?.ajuda; let b = a.base; if (!a.alvo || a.t < 0) { a.t = 2 + this.r() * 5; const g = this.r() * 6.283, d = 2 + 7 * this.r(); if (aj) { const F = this.fonte; a.vai = !a.vai; b = a.vai ? F[this.r() * F.length | 0].p : (this.P[s.para] || this.P.casa).p; if (V.dist(b, a.p) > 40) b = a.base; } a.alvo = this._cola([b[0] + Math.cos(g) * d, b[1] + .5, b[2] + Math.sin(g) * d]).p; a.para = this.r() < .3; if (aj) a.item = a.vai ? null : s.item; }
        if (a.para && !aj) { a.clipe = this.r() < .004 ? 'agitar' : a.id % 3 ? 'parado' : 'trabalhar'; a.v = 4; } else if (this._anda(a, a.alvo, vel * .55, dt) < 1) a.t = Math.min(a.t, .3);
      }
    }
    if (this.trilhaPronta && s?.t === 'trilha' || this.trilhaPronta && this.livre) { this.tNasce = (this.tNasce || 0) - dt; const q = Math.min(this.N.trilha, Math.ceil(this.trilha.tam / 5)); if (nt < q && this.tNasce < 0) { this.tNasce = .32; const c = this.trilha.em(0); this._nova({ p: c.p.slice(), n: c.n.slice(), modo: 'trilha', s: 0, dir: 1 }); } }
    for (const a of this.amigas) a.fase += a.v * dt / (.62 * a.tam) + (a.v ? 0 : dt * .4);
  }
  // ---------------------------------------------------------------------------------------------- mundo
  _fazPonte(ja = false) { const y = chaoLiso(30, VALA.z1 + 3), y2 = chaoLiso(30, ILHA - 2); this.solPonte = this.S.poe({ t: 'capsula', a: [30, y - .9, VALA.z1 + 6], b: [30, y2 - .9, ILHA - 4], ra: 1.7, rb: 1.7, mat: 'ponte', oculto: true, tag: 'ponte' }); this.ponte = ja ? 1 : .01; this.toca('ponte'); this.guia.L = null; }
  _tenis(ha) { if (this.solTenis) { this.S.tira(this.solTenis); this.solTenis = null; } if (ha) { const c = this.P.tenis.p; this.solTenis = this.S.poe({ t: 'caixa', c: [c[0], c[1] - .4, c[2]], h: [4.4, 3.4, 10.5], r: 2, mat: 'tenis', oculto: true, tag: 'tenis' }); } }
  _limpou(s) { const b = this.bichos[s.o]; b.v = Math.max(0, b.v); this._fecha(this.rot.poe(Math.floor(b.m - b.v))); }
  _perde() { let k = 0; for (let i = 0; i < 6; i++) if (this.pernas >> i & 1) k++; if (k < 4) { const L = [0, 1, 2, 3, 4, 5].filter(i => !(this.pernas >> i & 1)); this.pernas |= 1 << L[this.r() * L.length | 0]; k++; } return k; }
  _esmaga(pe, dir) {
    if (this.modo !== 'anda' || this.imune > 0) return; const s = this.passo, gruda = s?.t === 'sola' || this.livre && this.r() < .45; if (gruda) { this.modo = 'sola'; this.tm = 0; this.sola = pe; this.carga = null; this.toca('gruda'); this.avisa('Você grudou na sola! Aperte Soltar quando o pé encostar no chão.', 'ruim'); return; }
    this.modo = 'achatada'; this.tm = 1.7; this.achata = .22; this.carga = null; this.toca('esmaga'); const k = this._perde(); this.avisa(k > 1 ? `Ai! Você perdeu ${k} pernas, mas continua andando.` : 'Ai! Lá se foi uma perna. Você continua andando com cinco.', 'ruim');
  }
  _soltaSola() { const pe = this.sola; if (this.tm < 2.4) return this.avisa('Segure firme! Ainda está perto de onde você saiu.'); if (pe.y > 2.2) return this.avisa('Espere o pé encostar no chão!', 'ruim'); const c = this._cola([this.eu.p[0], Math.max(this.eu.p[1], .5), this.eu.p[2]]); this.modo = 'anda'; this.eu.poe(c.p, this.eu.f); this.imune = 5; this._perde(); this.rastro.limpa(); this.rastro.poe(this.eu.p, this.eu.n); this.toca('ploc'); this.avisa('Soltou! Onde será que você veio parar?', 'bom'); if (this.passo?.t === 'sola') this._fecha(this.rot.soma()); }
  _gente(dt) {
    const s = this.passo, quer = this.m.perigo === 'gente' || this.livre; this.tPessoa -= dt; if (quer && this.pessoas.length < 2 && this.tPessoa < 0 && (s?.t !== 'sola' || V.dist(this.eu.p, this.P.trilha_gente.p) < 40)) { const ids = ['homem', 'mae', 'velha', 'jovem_b', 'entregador'], r = this.r, x = s?.t === 'sola' ? lim(this.eu.p[0], -152, -128) + 9 : -140, ida = [[-196, 4, 72], [-150, 3.5, 84], [x, 3.4, 110], [x, 3.4, 250], [-100, 5, 302], [420, 5, 304 + 8 * r()], [640, 5, 306]]; if (this.livre && r() < .5) ida.reverse(); const gt = new Pessoa(ids[r() * ids.length | 0], ida, 96 + 18 * r()); if (s?.t === 'sola') gt.pisaEm(gt.L[2] + this.eu.p[2] + 4 - 110); this.pessoas.push(gt); this.tPessoa = s?.t === 'sola' ? 7 : 11 + 12 * r(); this.toca('passos'); }
    for (const p of this.pessoas) {
      p.passo(dt); for (const f of p.pes) { const no = f.y < 1.2; if (no && !f.chao) { const sn = Math.sin(p.ry), cs = Math.cos(p.ry), dentro = (q, folga) => { const dx = q[0] - f.x, dz = q[2] - f.z, a = dx * sn + dz * cs, l = dx * cs - dz * sn; return Math.abs(a) < SAPATO.c / 2 + folga && Math.abs(l) < SAPATO.l / 2 + folga && Math.abs(q[1] - p.p[1]) < 5; }; const d = Math.hypot(f.x - this.eu.p[0], f.z - this.eu.p[2]); if (d < 160) { this.treme = Math.max(this.treme || 0, 1 - d / 160); this.toca('pisada'); } if (dentro(this.eu.p, s?.t === 'sola' ? 13 : .5) && this.eu.preso) { f.dono = p; this._esmaga(f); } for (const a of this.amigas) if (dentro(a.p, .4)) a.achata = 1.5 + this.r(); } f.chao = no; }
    }
    this.pessoas = this.pessoas.filter(p => !p.fim || this.sola?.dono === p && this.modo === 'sola');
    if (this.crianca) this._crianca(dt); else if (this.livre && this.mapa.ninho) { this.tCri -= dt; if (this.tCri < 0) { this.tCri = 200; this.crianca = { t: 0, pulos: 0, f: 'vem' }; } }
  }
  _crianca(dt) {
    const c = this.crianca, s = this.passo; c.t += dt; if (c.f === 'vem') { const k = c.t < 2 ? 0 : Math.floor((c.t - 2) / 1.05); if (k > c.pulos && c.pulos < 3) { c.pulos++; this.mapa.monte = [5, 2.6, 1.3, .5][c.pulos]; this.toca('ninho'); this.toca('esmaga'); this.treme = 1; for (const a of this.amigas) if (a.modo === 'ronda' && V.dist(a.p, [this.mapa.ninho[0], this.mapa.base + 3, this.mapa.ninho[1]]) < 24) { const q = this._cola(a.p); a.p = q.p; a.n = q.n; a.achata = 1.2; } if (!this.eu.preso || this.eu.p[1] > this.mapa.base - 3) this.eu.encosta(9); } if (c.t > 5.6) { c.f = 'fica'; if (s?.t === 'crianca') { this.avisa('O formigueiro foi destruído! Salvem os filhotes!', 'ruim'); this._fecha(this.rot.soma()); } else { c.f = 'foge'; c.t = 0; this.avisa('Pisaram no formigueiro! As operárias já estão reconstruindo.', 'ruim'); this.reconstroi = 6; } } } else if (c.f === 'foge' && c.t > 4) this.crianca = null;
  }
  _gotas(dt) {
    const pia = this.P.pia.p, s = this.passo, B = [-396, 92.5, -155]; this.tGota -= dt; if (this.tGota < 0 && Math.hypot(this.eu.p[0] - B[0], this.eu.p[2] - B[2]) < 170 && this.eu.p[0] < -200) { this.tGota = 1.9; this.gotas.push({ p: [B[0], 113, B[2]], v: 0 }); }
    for (const g of this.gotas) { g.v -= 600 * dt; g.p[1] += g.v * dt; if (g.p[1] < B[1] + .5) { g.fim = true; const d = Math.hypot(this.eu.p[0] - B[0], this.eu.p[2] - B[2]); if (d < 120) this.toca('pinga'); if (this.modo === 'anda' && this.eu.p[1] > 85 && d < (s?.t === 'gota' ? 17 : 7) && !(this.imune > 0)) { this.modo = 'gota'; this.forca = 0; this.carga = null; this.toca('gruda'); this.avisa('Presa na gota! Aperte Ação bem rápido para furar a bolha.', 'ruim'); } } } this.gotas = this.gotas.filter(g => !g.fim);
  }
  _ventos(dt) {
    const v = this.vento, e = this.eu, alto = e.p[1] > 40 && e.p[0] > 55 && e.p[2] > 300 && e.preso && this.modo === 'anda' && (this.m.perigo === 'vento' || this.livre); v.f = [0, 0, 0]; if (v.t > 0) { v.t -= dt; if (alto && !this.ctrl.agarra) { this.escorrega = (this.escorrega || 0) + dt / this.E.vento; if (this.escorrega > .45) { this.escorrega = 0; e.p = V.soma(e.p, e.n, .8); e.solta([60, 20, -120]); v.t = 0; this.voando = 1.3; this.toca('voa'); this.avisa('O vento te levou! As amigas te ajudam a voltar.', 'ruim'); } } else this.escorrega = 0; }
    else if (v.aviso > 0) { v.aviso -= dt; if (v.aviso <= 0) { v.t = 1.5; v.prox = 7 + 6 * this.r(); this.toca('vento'); } } else if (alto) { v.prox -= dt; if (v.prox < 0) { v.aviso = 1.5; this.toca('aviso'); this.avisa('Lá vem vento! Segure o botão Agarrar.', 'ruim'); } }
    if (alto && !v.t) this.seguro = e.p.slice(); if (this.voando > 0) { this.voando -= dt; if (this.voando <= 0) { e.poe(this.seguro, e.f); this.rastro.limpa(); this.rastro.poe(e.p, e.n); } }
  }
  _esponja(dt) {
    const E = this.eu, naMesa = E.p[1] > 77 && E.p[1] < 90 && E.p[0] < -336 && E.p[2] > -8 && E.p[2] < 76; if (!this.esponja) { if ((this.m.perigo === 'esponja' || this.livre) && naMesa) { this.tEsp -= dt; if (this.tEsp < 0) { this.tEsp = 13 + 5 * this.r(); this.esponja = { t: 0, z: lim(E.p[2] + (this.r() - .5) * 26, 6, 62), dir: this.r() < .5 ? 1 : -1 }; this.toca('aviso'); this.avisa('A esponja vem aí! Saia da frente ou desça pela beirada.', 'ruim'); } } return; }
    const s = this.esponja; s.t += dt; const k = (s.t - 1.4) / 2.6; s.x = -400 + s.dir * mix(-84, 84, k); s.y = 81 + (k < 0 || k > 1 ? 14 * Math.min(1, Math.abs(k < 0 ? k : k - 1) * 3) : 0); if (k > 0 && k < 1 && naMesa && this.modo === 'anda' && E.preso && Math.abs(E.p[0] - s.x) < 9.6 && Math.abs(E.p[2] - s.z) < 7.6) { E.p = V.soma(E.p, [0, 1, 0], .8); E.solta([s.dir * 130, 70, (this.r() - .5) * 60]); this.carga = null; this.toca('esmaga'); this.avisa('A esponja te varreu da mesa! Sorte que formiga não se machuca caindo.', 'ruim'); } if (k > 1.5) this.esponja = null;
  }
  // ---------------------------------------------------------------------------------------------- jogadora
  /** ctrl.quer = direção desejada no mundo (já no plano da câmera), com tamanho 0 a 1; ctrl.cima = o "para cima" da câmera */
  atualizar(dt) {
    dt = Math.min(dt, .05); this.t += dt; this.tp += dt; if (this.imune > 0) this.imune -= dt; this.treme = Math.max(0, (this.treme || 0) - dt * 2.4); const e = this.eu, c = this.ctrl, s = this.passo, q = c.quer || [0, 0, 0], f = Math.min(1, V.tam(q)), E = this.E; let clipe = 'parado', vf = 0; if (this.trab > 0) this.trab -= dt;
    if (this.modo === 'anda') {
      const pesa = this.carga ? (this.carga.item === 'amiga' ? .72 : .86) / Math.sqrt(1 / E.forca) : 1, corre = c.corre && this.folego > .02 && f > .1, manca = 1 - .06 * this._semPernas(), planando = !e.preso && this.carga?.item === 'petala'; vf = c.agarra && e.preso ? 0 : f * (corre ? E.corre : E.vel) * pesa * manca; if (corre && e.preso) this.folego = Math.max(0, this.folego - dt / 14); else this.folego = Math.min(1, this.folego + dt / 7); this.barriga = Math.max(1, this.barriga - dt * .006);
      this.vel += (vf - this.vel) * Math.min(1, dt * 10); if (vf === 0 && this.vel < .3) this.vel = 0; e.vmax = planando ? 46 : 115; let ar = null; if (planando && s?.t === 'aneis') { const a = this.aneis.find(x => !x.ok); if (a) { const u = V.sub(a.p, e.p); ar = [lim(u[0] * 1.5, -95, 95), u[1] > -20 ? 390 : 0, lim(u[2] * 1.5, -95, 95)]; } } else if (this.voando > 0) ar = [90, 60, -120];
      const ev = e.passo(dt, f > .02 ? V.esc(V.un(q), e.preso ? this.vel : 10 * f) : [0, 0, 0], c.cima || e.ns, ar); if (ev === 'pousou') { this.toca('pousa'); this.rastro.poe(e.p, e.n) || (this.rastro.limpa(), this.rastro.poe(e.p, e.n)); if (e.queda > 90) this.avisa('Poft! Formiga é leve demais para se machucar numa queda.'); if (s?.t === 'aneis' && e.p[1] < this.P.beirada.p[1] - 40) { e.poe(this.P.beirada.p, [0, 0, -1]); this.aneis.forEach(a => { a.ok = false; }); this.rot.q = 0; this.avisa('O vento te trouxe de volta para o alto. Pule de novo!'); } }
      clipe = c.agarra && e.preso ? 'agarrar' : this.trab > 0 ? 'trabalhar' : !e.preso ? 'agitar' : this.vel > .5 ? this.carga ? 'carregar' : 'andar' : 'parado'; this.fase += e.preso && this.vel > .5 && !(this.trab > 0) ? this.vel * dt / (.62 * this.tamanho) : dt * (e.preso ? this.trab > 0 ? 2.4 : .5 : 2.2);
      if (e.preso && this.vel > 5) { this.tTr = (this.tTr || 0) + dt; this.pTr ||= e.p.slice(); if (this.tTr > .3) { if (V.dist(this.pTr, e.p) < this.vel * .3 * .16) this._destrava(q); this.tTr = 0; this.pTr = e.p.slice(); } } else { this.tTr = 0; this.pTr = null; }
      if (e.preso && !this.rastro.poe(e.p, e.n)) { this.rastro.limpa(); this.rastro.poe(e.p, e.n); }
      if (this.marca && e.preso && !this.trilha.poe(e.p, e.n, 14)) this.trilha.poe(e.p, e.n, 1e9);
    } else if (this.modo === 'achatada') { this.tm -= dt; this.vel = 0; this.achata = this.tm > .7 ? .22 : mix(1, .22, this.tm / .7); clipe = 'agitar'; this.fase += dt; if (this.tm <= 0) { this.modo = 'anda'; this.achata = 1; this.imune = 3; if (this._semPernas() >= 4) { const h = this.P.casa; e.poe(h.p, e.f); this.pernas = 0; this.rastro.limpa(); this.rastro.poe(e.p, e.n); this.toca('cura'); this.avisa('Suas amigas te carregaram para casa e cuidaram de você.', 'bom'); } } }
    else if (this.modo === 'sola') { this.tm += dt; const p = this.sola, d = p.dono, sn = Math.sin(d.ry), cs = Math.cos(d.ry); const pt = d.pontas?.[d.pes.indexOf(p)]; e.p = pt ? [pt[0], Math.max(pt[1], d.p[1] + .4), pt[2]] : [p.x + sn * 14.5, d.p[1] + p.y + 1.1, p.z + cs * 14.5]; e.n = V.un([sn, .45, cs]); e.ns = V.un(V.mix(e.ns, e.n, Math.min(1, dt * 8))); e.f = V.un(V.plano([0, 1, 0], e.n)); clipe = 'agarrar'; this.fase += dt; if (d.fim || Math.abs(e.p[0]) > 400) { p.y = 0; this.tm = 9; this._soltaSola(); } }
    else if (this.modo === 'gota') { this.forca = Math.max(0, this.forca - dt * .16); clipe = 'agitar'; this.fase += dt * 2; this.vel = 0; }
    else if (this.modo === 'arrasta') {
      const g = this.graveto, n = this._comigo(), v = lim(2 + n * .55, 0, 10) * f * Math.sqrt(E.forca); this.vel += (v - this.vel) * Math.min(1, dt * 5); if (n < (s?.com || 0)) this.vel = 0; if (f > .1) { const u = V.un([q[0], 0, q[2]]); g.p[0] += u[0] * this.vel * dt; g.p[2] += u[2] * this.vel * dt; g.p[1] = this.S.chao(g.p[0], 2, g.p[2]) > -99 ? this.mapa.altura(g.p[0], g.p[2]) : g.p[1]; let da = (Math.atan2(u[2], u[0]) - g.a) % 6.2832; if (da > 3.1416) da -= 6.2832; if (da < -3.1416) da += 6.2832; g.a += da * Math.min(1, dt * .9); }
      const c2 = this._cola([g.p[0] + Math.cos(g.a) * 19, g.p[1] + .8, g.p[2] + Math.sin(g.a) * 19]); e.p = V.mix(e.p, c2.p, Math.min(1, dt * 8)); e.n = c2.n; e.ns = V.un(V.mix(e.ns, e.n, Math.min(1, dt * 8))); e.f = V.un(V.plano([Math.cos(g.a), 0, Math.sin(g.a)], e.n)); this.rastro.poe(e.p, e.n) || this.rastro.limpa(); clipe = 'agarrar'; this.fase += this.vel * dt / 1.2; if (s?.t === 'grupo' && Math.hypot(g.p[0] - this.P[s.ate].p[0], g.p[2] - this.P[s.ate].p[2]) < 20) { this.modo = 'anda'; g.chegou = true; this._fecha(this.rot.soma()); }
    } else if (this.modo === 'jangada') { const y = this.agua + .5; this.vel = 13 * f; e.p[0] = lim(e.p[0] + q[0] * 10 * dt + Math.sin(this.t * .7) * 1.6 * dt, -150, 420); e.p[2] = lim(e.p[2] + q[2] * 10 * dt - 1.2 * dt, -240, 270); e.p[1] = y + .15 * Math.sin(this.t * 2.1); e.n = V.un([.05 * Math.sin(this.t * 1.7), 1, .05 * Math.cos(this.t * 1.3)]); e.ns = e.n; if (f > .1) e.f = V.un(V.plano(V.mix(e.f, V.un([q[0], 0, q[2]]), dt * 2), e.n)); clipe = 'agarrar'; this.fase += dt * .6; }
    // andamento do passo
    const p = e.p;
    if (s && !this.acabou) {
      if (s.t === 'vai' && this.modo === 'anda' && e.preso && V.dist(this.P[s.a].p, p) < (s.r || 9)) { if (s.com && this._comigo(70) < s.com) { if (!(this.msg?.ate > this.t)) this.avisa(`Chegue com pelo menos ${s.com} irmãs. Chame mais!`); } else this._fecha(this.rot.soma()); }
      else if (s.t === 'leva' && this.carga?.item === s.item && this.modo === 'anda') { const j = s.para === 'juntas' ? this.F.juntas.find(x => !(this.toques.j ||= []).includes(x) && V.dist(x.p, p) < 5) : null; if (j || s.para !== 'juntas' && V.dist(this.P[s.para].p, p) < (s.para === 'casa' ? 9 : 7.5)) { if (j) this.toques.j.push(j); if (!s.fica) this.carga = null; this.trab = .7; this.toca('entrega'); const x = this.rot.soma(); if (s.tampa && this.tampao) { this.tampao.ra = mix(3.1, 1.2, this.rot.q / s.n); this.toca('tampao'); } if (s.monte && x === 'mais') { this.mapa.monte = mix(this.mapa.monte, 5, .4); this.toca('ninho'); } this._fecha(x); } }
      else if (s.t === 'trilha') { if (this.marca && !this.trilhaPronta && V.dist(this.P[s.ate].p, p) < 10) { this.marca = false; this.trilha.poe(this.P[s.ate].p, e.n, 40); this.trilha.apara(); this.trilhaPronta = true; this.toca('trilha'); this.avisa('Trilha pronta! Olha a fila se formando.', 'bom'); } if (this.trilhaPronta && this.carga?.item === s.item && V.dist(this.P[s.de].p, p) < 10) { this.carga = null; this.toca('entrega'); this._fecha(this.rot.soma()); } }
      else if (s.t === 'chama') this._fecha(this.rot.poe(this._comigo(60))); else if (s.t === 'limpa') this._limpou(s);
      else if (s.t === 'jangada') { this.agua = Math.min(4.3, this.agua + dt * (this.agua < -1 ? 5 : 1.6)); if (this.modo === 'anda' && this.agua > p[1] - .4) { this.modo = 'jangada'; this.carga = null; this.toca('gruda'); this.avisa('Todas se agarram: vocês boiam!', 'bom'); } if (this.modo === 'jangada' && p[2] > CALCADA.z0 - 10 && this.agua > 3) { this.modo = 'anda'; const k = this._cola([p[0], 6, CALCADA.z0 + 5]); e.poe(k.p, [0, 0, 1]); this.rastro.limpa(); this.rastro.poe(e.p, e.n); for (const a of this.amigas) if (a.modo === 'segue') { const h = this._cola([k.p[0] + (this.r() - .5) * 20, 5.4, k.p[2] + 4 + this.r() * 9]); a.p = h.p; a.n = h.n; } this._fecha(this.rot.soma()); } }
      else if (s.t === 'aneis' && !e.preso) { const a = this.aneis.find(x => !x.ok); if (a && (V.dist(a.p, p) < 38 || p[1] < a.p[1] - 12)) { a.ok = true; this.toca('anel'); this._fecha(this.rot.soma()); } }
    }
    if (s?.t !== 'jangada' && this.agua > -8) this.agua = Math.max(-8, this.agua - dt * 1.4); if (this.ponte > 0 && this.ponte < 1) this.ponte = Math.min(1, this.ponte + dt * .5); if (this.reconstroi > 0) { this.reconstroi -= dt; if (this.reconstroi <= 0 && this.mapa.monte < 4.9) { this.mapa.monte = Math.min(5, this.mapa.monte + 1.5); this.toca('ninho'); this.reconstroi = 5; } }
    if (this.pernas && this.modo === 'anda' && V.dist(this.P.casa.p, p) < 11) { this.pernas = 0; this.toca('cura'); this.avisa('As amigas lamberam suas feridas. Você está novinha!', 'bom'); }
    if (this.livre && this.marca && this.trilha.tam > 700) this.marca = false; this.clipe = clipe; this._gente(dt); this._gotas(dt); this._ventos(dt); this._esponja(dt); this._amigas(dt); this._guia(dt);
  }
  /** presa num vãozinho entre duas superfícies: dá um passinho para fora, na direção que ela quer ir */
  _destrava(q) { const e = this.eu, S = this.S, u = V.un(q); let m = null, md = -1e9; for (const h of [1.2, 2.4, 3.6]) for (const k of [.8, 2, 3.2]) { const p = V.soma(V.soma(e.p, e.n, h), u, k), d = S.d(p[0], p[1], p[2]); if (d < .1 || S.raio(V.soma(e.p, e.n, .7), V.un(V.sub(p, e.p)), 2, .05) < .3) continue; const c = this._cola(p), a = V.dot(V.sub(c.p, e.p), u) - .25 * V.dist(c.p, e.p); if (V.dist(c.p, e.p) > .8 && a > md) { md = a; m = c; } } if (m) { e.p = m.p; e.encosta(2); } }
  _semPernas() { let k = 0; for (let i = 0; i < 6; i++) k += this.pernas >> i & 1; return k; }
  /** caminho pontilhado até o próximo objetivo, calculado aos poucos */
  _guia(dt) {
    const g = this.guia, a = this.alvo(); g.t -= dt; if (!a || !this.eu.preso || this.modo !== 'anda') { if (!a) { g.L = null; g.alvo = null; g.gen = null; } return; } const mudou = !g.alvo || V.dist(g.alvo, a.p) > 4; let longe = false; if (g.L && !mudou && g.t < 0) { g.t = .5; let m = 1e9; for (let i = 0; i < g.L.length; i += 2) m = Math.min(m, V.dist(g.L[i], this.eu.p)); longe = m > 16 || g.via && V.dist(g.via, this.eu.p) < 14; }
    if (mudou || longe) { g.alvo = a.p.slice(); g.via = null; g.vias = null; g.gen = buscarRota(this.S, this.eu.p, a.p, { fatia: 2500 }); if (mudou) g.L = null; g.t = 1; g.falhou = false; }
    if (g.gen) { const x = g.gen.next(); if (x.done) { g.gen = null; g.versao = (g.versao || 0) + 1; if (x.value) { g.L = x.value; g.falhou = false; } else {
      // longe demais para uma busca só: vai por etapas, pelo ponto conhecido mais perto do destino que der para alcançar
      const dt0 = V.dist(this.eu.p, a.p); g.vias ||= ['predio', 'meio_predio', 'terraco', 'perto_calcada', 'casa'].map(k => this.P[k]?.p).filter(p => p && V.dist(p, a.p) < dt0 - 30 && V.dist(p, this.eu.p) > 20).sort((p, q) => V.dist(p, a.p) - V.dist(q, a.p)); g.via = g.vias.shift() || null; if (g.via) g.gen = buscarRota(this.S, this.eu.p, g.via, { fatia: 2500 }); else { g.L = null; g.falhou = true; } } } }
  }
}
