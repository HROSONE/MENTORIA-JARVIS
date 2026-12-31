// lê as músicas de exemplo e devolve o que a página desenha: {nome:{t,d,l,p,n:[[nota,começo,fim,grupo]],x}}
const fs=require('fs'),L=require('./pagina/leitor.js'),o={};
const G={};for(const[f,l]of Object.entries({cordas:'violino violinos viola violoncelo contrabaixo harpa',sopros:'flauta oboe clarinete fagote trompete trompa trombone tuba',sinos:'sinos xilofone timpano',bateria:'bateria'}))l.split(' ').forEach(i=>G[i]=f);
for(const a of process.argv.slice(2)){const x=fs.readFileSync(a,'utf8').trim(),{geral,partes}=L.ler(x),m=L.montar(geral,partes),r=v=>+v.toFixed(2);
 o[a.split('/').pop().slice(0,-4)]={t:geral.titulo,d:r(m.dura),l:r(m.mapa[m.mapa.length-1][2]+1),p:m.mapa.map(q=>[q[0],r(q[1]),r(q[2])]),n:m.toques.map(q=>[q.n,r(q.t),r(Math.min(q.fim,q.ate)),G[q.i]||'piano']),x}}
process.stdout.write(JSON.stringify(o));
