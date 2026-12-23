// Diminui os GLB (posições em 16 bits, normais em 8 bits). Uso: node compactar.mjs a.glb b.glb  (precisa de @gltf-transform/core, functions e extensions em NODE_MODULES)
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const base = process.env.NODE_MODULES || './node_modules', req = createRequire(path.resolve(base, 'x.js')), imp = n => import(pathToFileURL(req.resolve(n)).href);
const { NodeIO } = await imp('@gltf-transform/core'), { quantize, weld, dedup, prune } = await imp('@gltf-transform/functions'), { ALL_EXTENSIONS } = await imp('@gltf-transform/extensions');
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
for (const f of process.argv.slice(2)) { const antes = fs.statSync(f).size, d = await io.read(f); await d.transform(dedup(), weld(), quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8 }), prune()); await io.write(f, d); console.log(path.basename(f), antes >> 10, '→', fs.statSync(f).size >> 10, 'KB'); }
