// a própria Garganta fala cada frase do treino: como ela sabe a hora de cada som, serve de régua
import {mem} from './diz.mjs';import {fala} from './boca.js';import fs from 'fs';
const p=+process.argv[2],M=mem('mem4'),L=JSON.parse(fs.readFileSync('fab/lista.json')).filter((_,i)=>i%4===p),o=[],b=[];let t=0;
for(const l of L){const r=fala(M,l.fon,{real:true,ritmo:1});const y=Float32Array.from(r.y);b.push(Buffer.from(y.buffer));o.push({...l,ini:t,n:y.length,F:r.F});t+=y.length}
fs.writeFileSync(`fab/g${p}.f32`,Buffer.concat(b));fs.writeFileSync(`fab/g${p}.json`,JSON.stringify(o));console.log(p,L.length,(t/22050).toFixed()+'s')
