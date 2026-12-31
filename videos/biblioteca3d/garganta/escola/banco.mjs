// junta tudo o que ele aprendeu num arquivo só
import {fones,lar,C,H,LM} from './boca.js';import {SR,N} from './corda.js';import fs from 'fs';
const info=[],bl=[];let tot=0;const f32=a=>{const b=fs.readFileSync(`an_${a}.f32`);return new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
for(const a of process.argv.slice(3))for(const f of JSON.parse(fs.readFileSync(a))){const D=f32(f.arq),F=f.fones;if(!F.length)continue;const i0=Math.max(0,Math.floor(F[0].ini)-4),i1=Math.min(D.length/C-1,Math.ceil(F[F.length-1].fim)),q=new Int8Array((i1-i0)*C);
 for(let i=i0;i<i1;i++){const o=(i-i0)*C,d=i*C;q[o]=D[d]?Math.max(1,Math.min(127,Math.round(276/4*0+48*Math.log2(D[d]/440)+276-126))):0;q[o+1]=Math.round(Math.max(0,Math.min(1,D[d+1]))*127);q[o+2]=Math.round(Math.max(-1,Math.min(1,(Math.log(D[d+2]+1e-7)+5)/5))*127);for(let j=0;j<N;j++)q[o+3+j]=Math.round(lar(D[d+3+j])/LM*127)}
 info.push({jeito:f.jeito,fones:F.map(p=>({s:p.s,p:p.p,forte:p.forte,a:tot+Math.max(0,Math.round(p.ini)-i0),b:tot+Math.max(1,Math.min(i1-i0,Math.round(p.fim)-i0))}))});bl.push(q);tot+=i1-i0}
fs.writeFileSync(process.argv[2]+'.bin',Buffer.concat(bl.map(b=>Buffer.from(b.buffer))));fs.writeFileSync(process.argv[2]+'.json',JSON.stringify(info));console.log('frases',info.length,'tempo',(tot*H/SR).toFixed(0)+'s','tamanho',(tot*C/1e6).toFixed(2)+' MB');
