import {fones,H} from './boca.js';import {SR} from './corda.js';import fs from 'fs';
for(const a of process.argv.slice(2)){const J=JSON.parse(fs.readFileSync(a));for(const f of J){f.fones=fones(f.sons.map(([c,x,y])=>[c,x*SR/H,y*SR/H]));for(let i=1;i<f.fones.length;i++)f.fones[i-1].fim=f.fones[i].ini;for(const p of f.fones)p.fim=Math.max(p.fim,p.ini+1)}fs.writeFileSync('p'+a,JSON.stringify(J))}
