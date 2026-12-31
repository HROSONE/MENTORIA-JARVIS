import {fones} from './boca.js';import fs from 'fs';const L=[0,1,2,3].flatMap(p=>JSON.parse(fs.readFileSync(`fab/l${p}.json`)));const N=+process.argv[2];
for(const l of L){const F=fones(l.fon);l.d=[];for(let i=1;i<F.length;i++)l.d.push(F[i-1].s+F[i].s,F[i-1].s+F[i].s+(F[i+1]?.s||'_'));l.n=F.length}
const c={},r=[];const R=new Set(L);while(r.length<N&&R.size){let m=null,mv=-1;for(const l of R){let v=0;for(const d of l.d)v+=1/(1+(c[d]||0))**1.5;v/=l.n+6;if(v>mv){mv=v;m=l}}R.delete(m);r.push(m);for(const d of m.d)c[d]=(c[d]||0)+1}
const to=new Set(L.flatMap(l=>l.d));console.log('frases',L.length,'escolhidas',r.length,'combinações cobertas',Object.keys(c).length,'de',to.size);for(const l of r)delete l.d;fs.writeFileSync('fab/lista.json',JSON.stringify(r));
