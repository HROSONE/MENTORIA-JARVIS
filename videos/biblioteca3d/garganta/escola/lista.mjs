// escolhe as frases que, juntas, têm mais combinações de sons
import {sons} from './diz.mjs';import {fones} from './boca.js';import fs from 'fs';import path from 'path';
const D=process.argv[2],n=+process.argv[3],sai=process.argv[4];const A=fs.readdirSync(D,{recursive:true}).filter(f=>f.endsWith('.txt')).map(f=>path.join(D,f)).sort();const L=[];const [p,q]=[+process.argv[5],+process.argv[6]];
for(const [i,f] of A.entries()){if(i%q!==p)continue;const t=fs.readFileSync(f,'utf8').trim();if(/\d|[%$@#]/.test(t)||t.length<18||t.length>130)continue;L.push({arq:f.replace(/txt$/,'webm'),texto:t,fon:await sons(/[.!?]$/.test(t)?t:t+'.')})}
fs.writeFileSync(sai,JSON.stringify(L));console.log(p,L.length);process.exit(0)
