// A voz do Script Lab: o quadro onde se escreve a fala, os jeitos de falar e as cordas vocais se mexendo com o som de verdade
const Voz = (() => {
const JEITOS = { // dura: quanto estica o tempo; agudo: 1 é a voz normal; vida: quanto ela sobe e desce; solto: quanto a voz varia; pausa entre as frases, em segundos
  normal: { nome: 'Normal', dura: 1, agudo: 1, vida: 1.9, solto: .5, pausa: .28 },
  narrador: { nome: 'Narrador', dura: 1.12, agudo: .96, vida: 2.1, solto: .45, pausa: .5 },
  alegre: { nome: 'Alegre', dura: .9, agudo: 1.1, vida: 2.2, solto: .75, pausa: .18 },
  triste: { nome: 'Triste', dura: 1.3, agudo: .94, vida: 1.3, solto: .3, pausa: .7 },
  misterio: { nome: 'Mistério', dura: 1.28, agudo: .87, vida: 1.7, solto: .45, pausa: .75 },
  gigante: { nome: 'Gigante', dura: 1.15, agudo: .72, vida: 1.6, solto: .5, pausa: .45 },
  duende: { nome: 'Duende', dura: .95, agudo: 1.45, vida: 1.7, solto: .7, pausa: .2 } };
// cada frase num tom e num ritmo, senão todas saem iguais e a fala fica monótona
const BALANCO = [[1.2, 1], [-.4, .96], [.6, 1.04], [-1.2, 1.02], [1.6, .95], [0, 1.05], [-.8, .98]];
// voz mais grave: desce a nota (em semitons) e engrossa o timbre só um pouco; abaixo de .9 as palavras embaçam
const CORPO = { normal: { nome: 'Normal', desce: 0, grosso: 1 }, grave: { nome: 'Grave', desce: -6, grosso: .93 }, muito: { nome: 'Muito grave', desce: -7.5, grosso: .9 } };
const simples = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
// "triste: Ele foi embora." no começo da linha troca o jeito daquela linha
const le = (texto, padrao) => {
  const fs = [];
  for (const l of texto.split('\n')) {
    const m = l.match(/^\s*([\p{L}]+)\s*:\s*(.*)$/u), j = m && JEITOS[simples(m[1])] ? simples(m[1]) : padrao, t = (j !== padrao || (m && simples(m[1]) === padrao) ? m[2] : l).trim();
    for (const f of t.match(/[^.!?…]+[.!?…]*/g) || []) {
      let r = f.trim(); if (!/[\p{L}\p{N}]/u.test(r)) continue;
      while (r.length > 220) { let k = r.lastIndexOf(',', 220); if (k < 60) k = r.lastIndexOf(' ', 220); if (k < 1) k = 220; fs.push({ j, t: r.slice(0, k + 1).trim() }); r = r.slice(k + 1).trim(); }
      if (r) fs.push({ j, t: r.replace(/…/g, '.') });
    }
  }
  // frase curtinha sozinha sai ruim: junta com a vizinha do mesmo jeito
  return fs.reduce((o, f) => { const u = o[o.length - 1]; if (u && u.j === f.j && (u.t.length < 22 || f.t.length < 22) && u.t.length + f.t.length < 220) u.t += (/[.!?,;:]$/.test(u.t) ? ' ' : '. ') + f.t; else o.push(f); return o; }, []);
};
// altura e força do som a cada 10 milésimos: é isto que mexe as cordas vocais na tela
const escuta = (y, sr) => {
  const P = Math.round(sr / 100), J = Math.round(sr * .03), a = Math.floor(sr / 420), b = Math.floor(sr / 60), n = Math.max(0, Math.floor((y.length - J - b) / P)), hz = new Float32Array(n), forca = new Float32Array(n);
  let maior = 1e-6;
  for (let i = 0; i < n; i++) {
    const o = i * P; let e = 0; for (let k = 0; k < J; k += 2) e += y[o + k] ** 2; forca[i] = Math.sqrt(2 * e / J); maior = Math.max(maior, forca[i]);
    if (forca[i] < .008) continue;
    let melhor = 0, onde = 0; const cs = new Float32Array(b + 1);
    for (let d = a; d <= b; d++) { let c = 0, f = 0; for (let k = 0; k < J; k += 2) { c += y[o + k] * y[o + k + d]; f += y[o + k + d] ** 2; } c /= Math.sqrt(e * f) + 1e-9; cs[d] = c; if (c > melhor) { melhor = c; onde = d; } }
    if (melhor > .6) { for (let d = a + 1; d < onde; d++) if (cs[d] > melhor * .92 && cs[d] >= cs[d - 1] && cs[d] >= cs[d + 1]) { onde = d; break; } hz[i] = sr / onde; }
  }
  for (let i = 1; i < n - 1; i++) { const v = [hz[i - 1], hz[i], hz[i + 1]].sort((p, q) => p - q); hz[i] = hz[i] && v[1]; }
  for (let i = 0; i < n; i++) forca[i] /= maior;
  return { hz, forca };
};
// desenho: à esquerda as cordas vistas de cima, à direita a boca
const desenha = (cv, e) => {
  const w = cv.clientWidth, h = cv.clientHeight, q = Math.min(2, devicePixelRatio || 1); if (!w) return;
  if (cv.width !== Math.round(w * q)) { cv.width = Math.round(w * q); cv.height = Math.round(h * q); }
  const c = cv.getContext('2d'); c.setTransform(q, 0, 0, q, 0, 0); c.clearRect(0, 0, w, h);
  const R = Math.min(h * .44, w * .22), x = w * .27, y = h * .5, elipse = (X, Y, a, b, cor) => { c.fillStyle = cor; c.beginPath(); c.ellipse(X, Y, a, b, 0, 0, 7); c.fill(); };
  for (const [k, cor] of [[1, '#6d2430'], [.94, '#8a3340'], [.87, '#a34450'], [.8, '#8a3340']]) elipse(x, y, R * k, R * k * .97, cor);
  c.save(); c.beginPath(); c.ellipse(x, y, R * .74, R * .72, 0, 0, 7); c.clip(); c.fillStyle = '#1c060b'; c.fillRect(x - R, y - R, 2 * R, 2 * R);
  const topo = y - R * .74, pe = y + R * .74, fina = R * (.2 - .09 * e.agudo); // nota aguda: corda mais esticada e fina
  for (const s of [-1, 1]) {
    const borda = k => s * R * (e.respira * .42 * k + e.abre * .2 * Math.sin(Math.PI * k));       // respirando abre em V; falando abre no meio
    for (const [cor, larg] of [['#8f3a45', R], ['#b9565f', R * .42], ['#d98a8a', fina * 1.5], ['#f3d3c9', fina]]) {
      c.fillStyle = cor; c.beginPath(); for (let i = 0; i <= 20; i++) c.lineTo(x + borda(i / 20), topo + (pe - topo) * i / 20);
      for (let i = 20; i >= 0; i--) c.lineTo(x + borda(i / 20) + s * larg, topo + (pe - topo) * i / 20); c.fill();
    }
  }
  c.restore();
  const X = w * .74, L = R * (.78 - .12 * e.agudo), A = R * (.05 + .55 * e.boca);
  elipse(X, y, L * 1.16, A + R * .24, '#c4505c'); elipse(X, y, L, A, '#3a0d14');
  c.save(); c.beginPath(); c.ellipse(X, y, L, A, 0, 0, 7); c.clip(); elipse(X, y + A * 1.05 + R * .08, L * .62, A * .6 + R * .05, '#e0808a'); c.fillStyle = '#fffaf0'; c.fillRect(X - L * .72, y - A - 2, L * 1.44, Math.min(R * .15, A * .55) + 2); c.restore();
};
const PARADA = { abre: 0, respira: .55, agudo: .3, boca: 0 };

const monta = ({ $, cor, parar, liga, tk, baixa, app, NM }) => {
  const cx = $('#fala'), bF = $('#falar'), bG = $('#guardar'), diz = $('#vozdiz'), cv = $('#cordas'), jt = $('#jeitos'), W = {}; let jeito = 'normal', corpo = 'grave', n = 0, w, pronta, vez = 0, feito = null, no = null;
  jt.innerHTML = Object.entries(JEITOS).map(([k, v]) => `<button data-j="${k}" aria-pressed="${k === jeito}">${v.nome}</button>`).join('');
  const ct = $('#corpo'); try { const c = localStorage.getItem('voz-corpo'); if (Object.hasOwn(CORPO, c)) corpo = c; } catch { }
  ct.innerHTML = Object.entries(CORPO).map(([k, v]) => `<button data-c="${k}" aria-pressed="${k === corpo}">${v.nome}</button>`).join('');
  const quieta = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const pede = (m, t = []) => new Promise((ok, ruim) => { m.n = ++n; W[n] = { ok, ruim }; w.postMessage(m, t); });
  const abre = () => pronta ??= (async () => {
    const pega = async a => { const r = await fetch('voz/' + a); if (!r.ok) throw Error(a); return r; }, link = async a => URL.createObjectURL(new Blob([await (await pega(a)).text()], { type: 'text/javascript' }));
    const [cod, ort, es, ortWasm, esWasm, voz, dic, mapa, com] = await Promise.all([link('locutor.js'), link('ort.js'), link('espeak.js'), pega('ort.bin').then(r => r.arrayBuffer()), pega('espeak.bin').then(r => r.arrayBuffer()), pega('voz.bin').then(r => r.arrayBuffer()), pega('dicionario.bin').then(r => r.arrayBuffer()), pega('sons-da-fala.json').then(r => r.json()), pega('acentos.json').then(r => r.json())]);
    w = new Worker(cod, { type: 'module' }); const cai = x => { for (const k in W) { W[k].ruim(x); delete W[k]; } };
    w.onerror = e => cai(Error(e.message || 'voz')); w.onmessage = e => { const p = W[e.data.n]; if (!p) return; delete W[e.data.n]; e.data.erro ? p.ruim(Error(e.data.erro)) : p.ok(e.data.y); };
    await pede({ abre: { ort, es, ortWasm, esWasm, voz, dic, mapa, com } }, [ortWasm, esWasm, voz, dic]);
  })().catch(e => { pronta = null; w?.terminate(); w = null; throw e; });
  const SR = 22050;
  const faz = async () => {
    const chave = jeito + '|' + corpo + '|' + cx.value; if (feito?.chave === chave) return feito;
    const fs = le(cx.value, jeito); if (!fs.length) { diz.textContent = 'Escreve alguma coisa no quadro primeiro.'; cx.focus(); return null; }
    const nenhum = !/[à-ÿ]/i.test(cx.value.normalize('NFC'));                        // texto todo sem acento
    const cp = CORPO[corpo], eu = ++vez; bF.setAttribute('aria-busy', 'true'); diz.textContent = pronta ? 'Preparando a fala…' : 'Acordando a voz. Só demora na primeira vez.';
    try {
      await abre(); const ps = []; let t = 0;
      for (const [k, f] of fs.entries()) {
        if (eu !== vez) return null; diz.textContent = fs.length > 1 ? `Preparando a frase ${k + 1} de ${fs.length}…` : 'Preparando a fala…';
        const { dura, agudo, solto, pausa, vida } = JEITOS[f.j], fim = k === fs.length - 1 && k > 1, [tom, anda] = fim ? [-1.4, 1.08] : BALANCO[k % BALANCO.length], y = await pede({ texto: f.t, dura: dura * anda, agudo: agudo * (agudo < .8 ? 1 : cp.grosso), grave: agudo < .8 ? 0 : cp.desce,   // o gigante já é o mais grave de todos
          solto, nenhum, vida, tom: tom * Math.min(1, vida / 1.9) }); ps.push([t, y]); t += y.length + Math.round(pausa * SR);
      }
      if (eu !== vez) return null;
      const y = new Float32Array(t + SR / 5); for (const [a, p] of ps) y.set(p, a);
      let pico = 0; for (const v of y) pico = Math.max(pico, Math.abs(v)); if (pico) for (let i = 0; i < y.length; i++) y[i] *= .85 / pico;
      diz.textContent = ''; return feito = { chave, y, ...escuta(y, SR) };
    } finally { if (eu === vez) bF.removeAttribute('aria-busy'); }
  };
  const rotulo = on => { bF.textContent = on ? 'Parar' : 'Falar'; bF.setAttribute('aria-pressed', on); };
  const para = () => { if (bF.hasAttribute('aria-busy')) { vez++; bF.removeAttribute('aria-busy'); diz.textContent = 'Parei.'; } if (!no) return; const o = no; no = null; try { o.s.stop(); } catch { } cancelAnimationFrame(o.f); if (o.tecla) cor(o.tecla); rotulo(false); diz.textContent = ''; desenha(cv, PARADA); };
  bF.onclick = async () => {
    if (no || bF.hasAttribute('aria-busy')) { para(); return; } parar(); const ctx = liga();
    let r; try { r = await faz(); } catch { diz.textContent = 'Não consegui fazer a voz neste aparelho. Fecha outros aplicativos, atualiza o Android System WebView na Play Store e tenta de novo.'; return; } if (!r) return;
    parar(); const b = ctx.createBuffer(1, r.y.length, SR); b.copyToChannel(r.y, 0); const s = ctx.createBufferSource(); s.buffer = b; s.connect(ctx.destination);
    const eu = no = { s, f: 0, tecla: 0 }, ini = ctx.currentTime + .05; let fase = 0, antes = performance.now(), boca = 0, ag = .3, resp = .55, dito = 0; rotulo(true);
    s.onended = () => { if (no === eu) para(); }; s.start(ini);
    const passo = agora => {
      if (no !== eu) return; const i = Math.floor((ctx.currentTime - ini - (ctx.outputLatency || 0)) * 100), hz = r.hz[i] || 0, fo = r.forca[i] || 0, dt = Math.min(.05, (agora - antes) / 1000); antes = agora;
      fase += dt * hz / 50 * 2 * Math.PI;                                            // câmera lenta: 50 vezes mais devagar que a voz
      boca += (Math.min(1, fo * 1.3) - boca) * .45; resp += ((hz ? 0 : fo > .05 ? .3 : .55) - resp) * .35; if (hz) ag += (Math.min(1, Math.max(0, Math.log2(hz / 75) / 1.8)) - ag) * .2;
      desenha(cv, { abre: hz && !quieta ? Math.max(0, Math.sin(fase)) * (.4 + .6 * fo) : 0, respira: resp, agudo: ag, boca });
      const m = hz ? Math.round(69 + 12 * Math.log2(hz / 440)) : 0; if (m !== eu.tecla) { if (eu.tecla) cor(eu.tecla); if (m) cor(m, '#ff93a4'); eu.tecla = m; }
      if (hz && agora - dito > 220) { dito = agora; diz.textContent = `Nota ${NM[m % 12]}: as cordas batem ${Math.round(hz)} vezes por segundo`; }
      eu.f = requestAnimationFrame(passo);
    }; eu.f = requestAnimationFrame(passo);
  };
  bG.onclick = async () => {
    if (no) para(); try {
      const r = await faz(); if (!r) return; bG.disabled = true; diz.textContent = 'Criando o arquivo…';
      const o = new OfflineAudioContext(2, Math.ceil(r.y.length / SR * 48000), 48000), b = o.createBuffer(1, r.y.length, SR), s = o.createBufferSource(); b.copyToChannel(r.y, 0); s.buffer = b; s.connect(o.destination); s.start();
      const f = await (await tk()).mp3(await o.startRendering(), await (await fetch('lame.js')).text());
      await baixa.save({ filename: 'fala-' + (simples(cx.value).replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 30).replace(/-$/, '') || 'script-lab') + '.mp3', data: f }); diz.textContent = 'Áudio salvo. Ele fica na pasta Downloads, se tu não escolheu outra.';
    } catch (e) { diz.textContent = e?.code === 'declined' ? 'O áudio não foi salvo.' : 'Não consegui salvar o áudio. Tenta de novo.'; } finally { bG.disabled = false; }
  };
  ct.onclick = e => { const c = e.target.dataset?.c; if (!c) return; para(); corpo = c; try { localStorage.setItem('voz-corpo', c); } catch { } ct.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.c === c)); };
  jt.onclick = e => { const j = e.target.dataset?.j; if (!j) return; para(); jeito = j; jt.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.j === j)); };
  cx.addEventListener('input', () => { para(); try { localStorage.fala = cx.value; } catch { } }); try { if (localStorage.fala) cx.value = localStorage.fala; } catch { }
  if (app) { $('#colarfala').hidden = false; $('#colarfala').onclick = () => { const t = app.colar(); if (t) { cx.value = t; cx.dispatchEvent(new Event('input')); } else diz.textContent = 'Não tem nada copiado.'; }; }
  new ResizeObserver(() => { if (!no) desenha(cv, PARADA); }).observe(cv); Voz.para = para;
};
return { monta, le, escuta, JEITOS, para() { } };
})();
if (typeof module !== 'undefined') module.exports = Voz;
