// Roda separado da tela, pra ela não travar enquanto a voz é feita. Recebe as peças prontas e devolve o som.
let ort, ES, mod, sessao, mapa, dic, com;
// últimos acertos entre a pronúncia e o que a voz aprendeu
function acerta(s) {
  const T = '\u0303';
  return s.normalize('NFD').replace(/([iɪ])(?=[ˈˌ]?[aeouɐɛɔʊ])/g, '$1ʲ')            // "rio", "meia"
    .replace(new RegExp('o' + T + 'w(?=\\s)', 'g'), 'o' + T + 'ŋ')                      // "com ar"
    .replace(/eɪŋ(?=\s*[.,!?;:]|\s*$)/g, 'eɪm').replace(/ +/g, ' ').trim();           // "porém,"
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
async function grava({ texto, dura, agudo, solto, nenhum }) {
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
  const y = r.output.data, n = Math.floor(y.length / agudo), z = new Float32Array(n);   // mais agudo = tocar mais depressa uma fala feita mais devagar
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
