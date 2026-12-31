// Roda separado da tela, pra ela não travar enquanto a voz é feita. Recebe as peças prontas e devolve o som.
let ort, ES, mod, sessao, mapa;
// A peça de pronúncia do aplicativo é de uma versão anterior à que ensinou a voz. Aqui uma vira a outra.
function acerta(s) {
  s = s.normalize('NFD');
  const T = '\u0303', V = 'aeiouɐɛɔɪʊ';
  s = s.replace(/æ/g, 'ɐ').replace(new RegExp('ɐ' + T + 'y', 'g'), 'ɐ' + T + 'j').replace(/y/g, 'ɪ').replace(/r/g, 'ɾ').replace(/ɾə/g, 'ɾ');
  s = s.replace(/lj/g, 'ʎ').replace(/owv/g, 'oʊv').replace(/ow(?=[\s.,!?;:]|$)/g, 'oʊ');
  s = s.replace(/eɪŋ(?=[ˈˌ]?[bpmtdszʃʒkɡfvln])/g, 'e' + T + 'ŋ');                    // "tempo", "gente"
  s = s.replace(/([iou])ŋ/g, '$1' + T + 'ŋ');                                       // vogal pelo nariz
  s = s.replace(/ŋ(?=[ˈˌ]?[tdszʃʒln])/g, 'n').replace(/ŋ(?=[ˈˌ]?[bpm])/g, 'm');
  s = s.replace(/eɪŋ(?=[\s.,!?;:]|$)/g, 'eɪn').replace(/eɪm(?=[ˈˌ]?[pb])/g, 'e' + T + 'm').replace(/([aeio])(?=(m[ˈˌ]?[pb])|ɲ)/g, (v, a) => a === 'o' ? 'o' + T : a);
  s = s.replace(new RegExp('mw([ˈˌ]?)i' + T + 'n(?=t)', 'g'), 'm$1u' + T + 'ɪ' + T).replace(new RegExp('o' + T + 'j', 'g'), 'o' + T + 'ɪ' + T);   // "muito", "aviões"
  s = s.replace(new RegExp(T + 'ŋ(?=\\s+[ˈˌ]?[tdszʃʒlnɾ])', 'g'), T + 'n').replace(new RegExp(T + 'ŋ(?=\\s+[ˈˌ]?[aeiouɐɛɔ]|\\s*[.,!?;:]|$)', 'g'), T + 'm');   // "um dia", "bom."
  s = s.replace(new RegExp('i(?=[ˈˌ]?[' + V.replace('i', '').replace('ɪ', '') + '])', 'g'), 'iʲ');
  return s.replace(/vosˌe/g, 'vosˈe').replace(/ +/g, ' ').trim();
}
const DIZ = { script: 'iscripti', lab: 'lébi', app: 'épi', ok: 'oquei', youtube: 'iutubi', short: 'chórti', shorts: 'chórtis', online: 'onláini', link: 'linqui', site: 'sáiti' };   // palavra de fora, do jeito que a gente fala
async function fala(t) {
  t = t.replace(/[\p{L}]+/gu, p => DIZ[p.toLowerCase()] || p);                         // texto -> sons da fala
  const e = await ES({ arguments: ['--phonout', 'g', '-q', '-b', '1', '--ipa', '-v', 'pt-br', '--', t], print() {}, printErr() {}, locateFile: f => f,
    instantiateWasm(i, ok) { WebAssembly.instantiate(mod, i).then(x => ok(x, mod)); return {}; } });
  return e.FS.readFile('g', { encoding: 'utf8' }).trim().replace(/\n/g, ' ');
}
async function grava({ texto, dura, agudo, solto }) {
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
      ort.env.wasm.numThreads = 1; ort.env.wasm.wasmBinary = d.abre.ortWasm; mapa = d.abre.mapa;
      [mod, sessao] = await Promise.all([WebAssembly.compile(d.abre.esWasm), ort.InferenceSession.create(new Uint8Array(d.abre.voz), { executionProviders: ['wasm'] })]);
      postMessage({ n: d.n });
    } else { const y = await grava(d); postMessage({ n: d.n, y }, [y.buffer]); }
  } catch (x) { postMessage({ n: d.n, erro: String(x && x.message || x) }); }
}); };
