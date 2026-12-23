// Gera cópias dos GLB do jogo com texturas KTX2 (formato de celular). Os originais ficam intactos para os vídeos e o Blender.
// uso: GT=<pasta com node_modules do @gltf-transform> KTX=<pasta do KTX-Software> node jogo/tex/comprimir.mjs <saida.json> <glb>...
import { createRequire } from 'node:module'; import { execFileSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
const req = createRequire(path.join(process.env.GT, 'x.js')); const { NodeIO } = req('@gltf-transform/core'); const { ALL_EXTENSIONS, KHRTextureBasisu } = req('@gltf-transform/extensions'); const { listTextureSlots } = req('@gltf-transform/functions');
const K = process.env.KTX, env = { ...process.env, LD_LIBRARY_PATH: K + '/lib' }, [, , saida, ...lista] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ktx-')), mapa = {};
for (const f of lista) {
  const doc = await io.read(f), tex = doc.getRoot().listTextures(); if (!tex.length) continue; let antes = 0, depois = 0, n = 0;
  for (const t of tex) {
    const slots = listTextureSlots(t), normal = slots.some(s => /normal/i.test(s)), cor = slots.some(s => /baseColor|emissive|sheenColor|specularColor|diffuse/i.test(s)), e = path.join(tmp, 'e'), p = path.join(tmp, 'p.png'), k = path.join(tmp, 'k.ktx2');
    fs.writeFileSync(e, t.getImage());
    // relevo em cinza ligado como mapa de normais (erro de exportação, dava pontos pretos): vira um mapa de normais de verdade
    const [w, h, a] = JSON.parse(execFileSync('python3', ['-c', `import sys\nfrom PIL import Image\nim=Image.open(sys.argv[1]); a=('A' in im.getbands() or 'transparency' in im.info); im=im.convert('RGBA' if a else 'RGB')\na=a and im.getextrema()[3][0]<255; im=im if a else im.convert('RGB')\nif sys.argv[4]=='1':\n import numpy as np\n x=np.asarray(im.convert('RGB')).astype(float)\n if abs(x[...,0]-x[...,2]).mean()<6:\n  h=x.mean(2)/255; dx=(np.roll(h,-1,1)-np.roll(h,1,1))*1.5; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*1.5; n=np.stack([-dx,dy,np.ones_like(h)],2); n/=np.linalg.norm(n,axis=2,keepdims=True); im=Image.fromarray(((n*.5+.5)*255).round().astype('uint8'))\nL=int(sys.argv[3])\np=lambda v:max(4,min(L,2**round(__import__('math').log2(v)+0.15)))\nW,H=p(im.width),p(im.height); im.resize((W,H),Image.LANCZOS).save(sys.argv[2]); print('[%d,%d,%d]'%(W,H,a))`, e, p, normal ? '1024' : '2048', normal ? '1' : '0']).toString());
    const modo = normal ? ['--encode', 'uastc', '--uastc_quality', '1', '--uastc_rdo_l', '1.5', '--zcmp', '12'] : ['--encode', 'etc1s', '--clevel', '2', '--qlevel', '215'];
    execFileSync(K + '/bin/toktx', ['--t2', '--genmipmap', '--assign_oetf', cor ? 'srgb' : 'linear', '--target_type', a ? 'RGBA' : 'RGB', ...modo, '--threads', '1', k, p], { env });
    antes += t.getImage().length; t.setImage(fs.readFileSync(k)).setMimeType('image/ktx2'); depois += t.getImage().length; n++;
  }
  doc.createExtension(KHRTextureBasisu).setRequired(true); const nome = f.replace(/^.*biblioteca3d\//, '').replace(/[/]/g, '_'), dest = path.join(path.dirname(saida), nome); await io.write(dest, doc); mapa[f.replace(/^.*videos\/biblioteca3d\//, '')] = nome;
  console.log(nome, n, 'texturas', Math.round(antes / 1024), '->', Math.round(depois / 1024), 'KB');
}
fs.writeFileSync(saida, JSON.stringify(mapa, null, 1));
