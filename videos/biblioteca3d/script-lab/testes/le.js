// lê os textos da entrada (JSON) com o leitor do aplicativo e devolve tudo o que ele entendeu
const L=require('../pagina/leitor.js'),ts=JSON.parse(require('fs').readFileSync(0,'utf8'));
const r=x=>Math.round(x*1e4)/1e4;
process.stdout.write(JSON.stringify(ts.map(t=>{const{geral,partes,avisos}=L.ler(t);
 const o={geral,partes:partes.map(p=>({nome:p.nome,op:p.op,vozes:Object.values(p.vozes).map(v=>({nome:v.nome,inst:v.inst,t:r(v.t),ev:v.ev.map(e=>[r(e[0]),r(e[1]),e[2],e[3],!!e[4]]).sort((a,b)=>a[0]-b[0]||a[2][0]-b[2][0]||a[3]-b[3]||a[1]-b[1]),forca:v.forca.map(f=>[r(f[0]),f[1],f[2]||null,r(f[3]||0)]),modos:v.modos.map(m=>[r(m[0]),m[1]])}))})),avisos:avisos.map(a=>[a.l,a.tipo,a.msg])};
 if(partes.length){const m=L.montar({...geral,humano:'0'},partes);o.mapa=m.mapa.map(x=>[x[0],r(x[1]),r(x[2])]);
  o.toques=m.toques.map(q=>[q.i||'piano',q.n,Math.round(q.t*1e3),Math.round(q.fim*1e3),Math.round(q.v*10)/10,q.jeito||'',!!q.liga]).sort((a,b)=>a[2]-b[2]||(a[0]<b[0]?-1:a[0]>b[0]?1:a[1]-b[1]||a[4]-b[4]||a[3]-b[3]))}
 return o})));
