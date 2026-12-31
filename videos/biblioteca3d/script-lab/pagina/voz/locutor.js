// Roda separado da tela, pra ela não travar enquanto a voz é feita. Recebe as peças prontas e devolve o som.
let ort, ES, mod, sessao, mapa, dic, com;
// últimos acertos entre a pronúncia e o que a voz aprendeu
function acerta(s) {
  const T = '\u0303';
  return s.normalize('NFD').replace(/([iɪ])(?=[ˈˌ]?[aeouɐɛɔʊ])/g, '$1ʲ')            // "rio", "meia"
    .replace(new RegExp('o' + T + 'w(?=\\s)', 'g'), 'o' + T + 'ŋ')                      // "com ar"
    .replace(/eɪŋ(?=\s*[.,!?;:]|\s*$)/g, 'eɪm').replace(/ +/g, ' ').trim()            // "porém,"
    .replace(/(ˈ[^\s.,!?;:aeiouɐɛɪɔʊ]*a)[ʊw](?!\p{L}?ː)/gu, '$1ːʊ');                      // "causa", "alta": sem isto o "u" some e vira "casa", "ata"
}
// Dá vida à fala: aumenta a subida e a descida da voz (PSOLA: repete ou pula ciclos das cordas vocais, sem mudar o tempo nem o timbre)
function altura(y, sr) {                                             // altura da voz a cada 5 ms, 0 onde as cordas não batem
  const P = Math.round(sr / 200), J = Math.round(sr * .028), a = Math.floor(sr / 330), b = Math.floor(sr / 62), n = Math.max(0, Math.floor((y.length - J - b) / P)), h = new Float32Array(n), cs = new Float32Array(b + 1);
  for (let i = 0; i < n; i++) {
    const o = i * P; let e = 0, m = 0, onde = 0; for (let k = 0; k < J; k += 2) e += y[o + k] ** 2; if (e / J < 5e-5) continue;
    for (let d = a; d <= b; d++) { let c = 0, f = 0; for (let k = 0; k < J; k += 2) { const v = y[o + k + d]; c += y[o + k] * v; f += v * v; } cs[d] = c / Math.sqrt(e * f + 1e-12); if (cs[d] > m) { m = cs[d]; onde = d; } }
    if (m < .62) continue;
    for (let d = a + 1; d < onde; d++) if (cs[d] > m * .9 && cs[d] >= cs[d - 1] && cs[d] >= cs[d + 1]) { onde = d; break; }
    h[i] = sr / onde;
  }
  const v = [...h].filter(x => x).sort((p, q) => p - q), md = v[v.length >> 1] || 0;
  for (let i = 0; i < n; i++) if (h[i]) { const s = 12 * Math.log2(h[i] / md); if (s > 9) h[i] /= 2; else if (s < -9) h[i] = 0; }
  const r = h.slice(); for (let i = 2; i < n - 2; i++) if (h[i]) { const w = [h[i - 2], h[i - 1], h[i], h[i + 1], h[i + 2]].filter(x => x).sort((p, q) => p - q); r[i] = w[w.length >> 1]; }
  return { h: r, md, P };
}
function vive(y, sr, { vida = 1, tom = 0, grave = 0, pergunta = false }) {
  const { h, md, P } = altura(y, sr), n = h.length; if (!md) return y;
  const razao = new Float32Array(n).fill(1); let ult = 0; for (let i = 0; i < n; i++) if (h[i]) ult = i;
  // curva lisa da frase, atravessando os pedaços sem voz
  const s = new Float32Array(n); let ant = -1;
  for (let i = 0; i < n; i++) if (h[i]) { s[i] = 12 * Math.log2(h[i] / md); for (let k = ant + 1; k < i; k++) s[k] = ant < 0 ? s[i] : s[ant] + (s[i] - s[ant]) * (k - ant) / (i - ant); ant = i; }
  for (let k = ant + 1; k < n; k++) s[k] = s[ant];
  const L = 6, li = new Float32Array(n); for (let i = 0; i < n; i++) { let q = 0, w = 0; for (let k = Math.max(0, i - L); k <= Math.min(n - 1, i + L); k++) { const g = L + 1 - Math.abs(k - i); q += s[k] * g; w += g; } li[i] = q / w; }
  for (let i = 0; i < n; i++) {
    let alvo = li[i] * vida; if (pergunta) { const f = (i - ult + 60) / 60; if (f > 0 && f <= 1) alvo += 3 * f * f; }
    alvo = alvo > 0 ? 9 * Math.tanh(alvo / 9) : 6.5 * Math.tanh(alvo / 6.5);         // nunca guincha nem afunda
    let q = 2 ** (Math.max(-5, Math.min(7, alvo - li[i] + tom)) / 12 + grave / 12); const f = md * 2 ** (li[i] / 12) * q; if (f < 78) q *= (78 - 14 * Math.tanh((78 - f) / 14)) / f;   // abaixo disso a voz vira ronco
    razao[i] = q;
  }
  // marcas: um pico por ciclo; onde não há voz, passos fixos
  const N = y.length, em = t => Math.min(n - 1, Math.floor(t / P)), marcas = [], per = [], voz = []; let t = 0;
  const pico = (a, b) => { let m = a, v = -1; for (let k = Math.max(0, a | 0); k < Math.min(N, b); k++) if (y[k] * sinal > v) { v = y[k] * sinal; m = k; } return m; };
  let mx = 0, mn = 0; for (const v of y) { if (v > mx) mx = v; if (v < mn) mn = v; } const sinal = mx > -mn ? 1 : -1;
  let dentro = false;
  while (t < N) { const f = h[em(t)]; if (f) { const T = sr / f; t = dentro ? pico(t - T * .2, t + T * .2) : pico(t, t + T); if (marcas.length && t <= marcas[marcas.length - 1]) t = marcas[marcas.length - 1] + Math.round(T * .8); marcas.push(t); per.push(T); voz.push(1); t += T; dentro = true; } else { t = Math.round(t); marcas.push(t); per.push(sr * .005); voz.push(0); t += sr * .005; dentro = false; } }
  const z = new Float32Array(N), pe = new Float32Array(N); let u = marcas[0] || 0, k = 0;
  while (u < N) {
    while (k < marcas.length - 1 && Math.abs(marcas[k + 1] - u) <= Math.abs(marcas[k] - u)) k++;
    const m = Math.round(marcas[k]), T = Math.round(per[k]), c = Math.round(u);
    for (let i = -T; i <= T; i++) if (c + i >= 0 && c + i < N && m + i >= 0 && m + i < N) { const g = .5 + .5 * Math.cos(Math.PI * i / T); z[c + i] += y[m + i] * g; pe[c + i] += g; }
    u += voz[k] ? per[k] / razao[em(Math.min(N - 1, u))] : per[k];
  }
  for (let i = 0; i < N; i++) if (pe[i] > .3) z[i] /= Math.max(.6, pe[i]);
  return z;
}
const DIZ = { script: 'iscripti', lab: 'lébi', app: 'épi', ok: 'oquei', youtube: 'iutubi', short: 'chórti', shorts: 'chórtis', online: 'onláini', link: 'linqui', site: 'sáiti' };   // palavra de fora, do jeito que a gente fala
// no celular quase todo mundo esquece acento: "insonia" vira "insônia" antes de falar
const acentua = (t, nenhum) => t.replace(/\p{L}+/gu, p => { const k = p.toLowerCase(), c = Object.hasOwn(com[0], k) ? com[0][k] : nenhum && Object.hasOwn(com[1], k) ? com[1][k] : ''; return c || p; });
async function fala(t) {
  t = t.replace(/[\p{L}]+/gu, p => DIZ[p.toLowerCase()] || p);                         // texto -> sons da fala
  const e = await ES({ arguments: ['--path=/n', '--phonout', 'g', '-q', '-b', '1', '--ipa', '-v', 'pt-br', '--', t], print() {}, printErr() {}, locateFile: f => f,
    preRun: [m => { for (const [a, d] of dic) { let c = ''; for (const x of a.split('/').slice(0, -1)) { c += '/' + x; try { m.FS.mkdir(c); } catch { } } m.FS.writeFile('/' + a, d); } }],   // troca o dicionário antigo pelo novo
    instantiateWasm(i, ok) { WebAssembly.instantiate(mod, i).then(x => ok(x, mod)); return {}; } });
  return e.FS.readFile('g', { encoding: 'utf8' }).trim().replace(/\n/g, ' ');
}
async function grava({ texto, dura, agudo, solto, nenhum, vida, tom, grave }) {
  texto = acentua(texto.normalize('NFC'), nenhum);
  const p = [];
  for (const m of texto.matchAll(/([^.,!?;:]+)([.,!?;:]*)/g)) if (/[\p{L}\p{N}]/u.test(m[1])) p.push(await fala(m[1].trim()) + m[2].slice(0, 1));
  if (!p.length) return new Float32Array(0);
  const ids = [1, 0];
  for (const c of acerta(p.join(' '))) if (mapa[c]) ids.push(...mapa[c], 0);
  ids.push(2);
  const r = await sessao.run({ input: new ort.Tensor('int64', BigInt64Array.from(ids, BigInt), [1, ids.length]),
    input_lengths: new ort.Tensor('int64', BigInt64Array.from([BigInt(ids.length)]), [1]),
    scales: new ort.Tensor('float32', Float32Array.from([solto, dura * agudo, .333]), [3]) });
  const y = vive(r.output.data, 22050, { vida, tom, grave, pergunta: /\?\s*$/.test(texto) }), n = Math.floor(y.length / agudo), z = new Float32Array(n);   // mais agudo = tocar mais depressa uma fala feita mais devagar
  for (let i = 0; i < n; i++) { const q = i * agudo, k = Math.floor(q), f = q - k; z[i] = y[k] * (1 - f) + (y[k + 1] || 0) * f; }
  return z;
}
let fila = Promise.resolve();
onmessage = e => { fila = fila.then(async () => {
  const d = e.data;
  try {
    if (d.abre) {
      ort = await import(d.abre.ort); ES = (await import(d.abre.es)).default;
      ort.env.wasm.numThreads = 1; ort.env.wasm.wasmBinary = d.abre.ortWasm; mapa = d.abre.mapa; com = d.abre.com;
      { const b = d.abre.dic, n = new DataView(b).getUint32(0, true); let p = 4 + n; dic = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))).map(([a, t]) => ['n/espeak-ng-data/' + a, new Uint8Array(b, (p += t) - t, t)]); }
      [mod, sessao] = await Promise.all([WebAssembly.compile(d.abre.esWasm), ort.InferenceSession.create(new Uint8Array(d.abre.voz), { executionProviders: ['wasm'] })]);
      postMessage({ n: d.n });
    } else { const y = await grava(d); postMessage({ n: d.n, y }, [y.buffer]); }
  } catch (x) { postMessage({ n: d.n, erro: String(x && x.message || x) }); }
}); };
