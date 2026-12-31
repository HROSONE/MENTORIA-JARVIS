// node fala.mjs "Texto para falar." saida.wav
// Precisa de ffmpeg, de `npm i espeak-ng@1.0.2` nesta pasta e de `pip install piper-tts` (só pelo dicionário de português do eSpeak).
// ESPEAK_DADOS = pasta espeak-ng-data que vem dentro do piper-tts
import ES from 'espeak-ng';import fs from 'fs';import path from 'path';import { execFileSync } from 'child_process';import { fileURLToPath } from 'url';
import { abre, fala } from './boca.js';import { SR } from './corda.js';
const A = path.dirname(fileURLToPath(import.meta.url)), D = process.env.ESPEAK_DADOS, le = n => { const b = fs.readFileSync(path.join(A, n)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
if (!D || !process.argv[3]) { console.log('uso: ESPEAK_DADOS=pasta node fala.mjs "Texto." saida.wav'); process.exit(1); }
const P = '/n/espeak-ng-data', arq = ['phontab', 'phonindex', 'phondata', 'intonations', 'pt_dict', 'lang/roa/pt-BR', 'lang/roa/pt'];
const cru = async t => { const e = await ES({ arguments: ['--path=/n', '--phonout', 'g', '-q', '-b', '1', '--ipa', '-v', 'pt-br', '--', t], print() {}, printErr() {}, preRun: [m => { let a = ''; for (const x of (P + '/lang/roa').split('/').filter(Boolean)) { a += '/' + x; try { m.FS.mkdir(a); } catch { } } for (const f of arq) m.FS.writeFile(P + '/' + f, fs.readFileSync(path.join(D, f))); }] }); return e.FS.readFile('g', { encoding: 'utf8' }).trim().replace(/\n/g, ' '); };
const s = execFileSync('ffmpeg', ['-v', 'error', '-i', path.join(A, 'batidas.opus'), '-f', 's16le', '-ar', String(SR), '-ac', '1', '-'], { maxBuffer: 1e9 });
const M = abre({ info: JSON.parse(fs.readFileSync(path.join(A, 'memoria.json'))), q: new Int8Array(le('memoria.bin')), bat: new Int32Array(le('batidas.i32')), som: new Int16Array(s.buffer.slice(s.byteOffset, s.byteOffset + (s.length & ~1))) });
const ps = []; for (const f of process.argv[2].match(/[^.!?]+[.!?]*/g) || []) { const q = []; for (const x of f.match(/[^.!?,;:]+[.!?,;:]*/g) || []) { const m = x.match(/^(.*?)([.!?,;:]*)\s*$/s); if (m[1].trim()) q.push(await cru(m[1].trim()) + (m[2][0] || '')); } if (q.length) ps.push(fala(M, q.join(' '), { sorte: ps.length + 1 }).y); }
const o = Int16Array.from(ps.flatMap(y => [...y]), v => v * 32000), w = Buffer.alloc(44); w.write('RIFF'); w.writeUInt32LE(36 + o.byteLength, 4); w.write('WAVEfmt ', 8); w.writeUInt32LE(16, 16); w.writeUInt16LE(1, 20); w.writeUInt16LE(1, 22); w.writeUInt32LE(SR, 24); w.writeUInt32LE(SR * 2, 28); w.writeUInt16LE(2, 32); w.writeUInt16LE(16, 34); w.write('data', 36); w.writeUInt32LE(o.byteLength, 40);
fs.writeFileSync(process.argv[3], Buffer.concat([w, Buffer.from(o.buffer)])); console.log(process.argv[3], (o.length / SR).toFixed(1) + 's'); process.exit(0);
