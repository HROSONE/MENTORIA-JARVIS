// A BANDA no aplicativo: nomes dos instrumentos, leitura da bateria e lista de toques.
// É gêmeo do banda.py do motor. Mudou uma regra lá, muda aqui e roda testes/compara.py.
const Banda=(()=>{
const sa=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
// nome: [nota mais grave, mais aguda, oitava quando o texto não diz, lugar no palco, quanto demora pra calar]
const INST={violino:[55,100,4,-.22,.14],violinos:[55,89,4,-.38,.2],viola:[48,89,4,.16,.2],violoncelo:[36,79,3,.32,.2],contrabaixo:[28,62,2,.3,.16],harpa:[24,103,4,-.4,.9],
 flauta:[59,98,5,-.12,.1],oboe:[58,91,4,.1,.09],clarinete:[50,91,4,-.18,.09],fagote:[34,74,3,.18,.09],trompete:[52,86,4,.22,.1],trompa:[33,79,3,-.3,.13],trombone:[34,68,3,.34,.11],tuba:[28,64,2,.24,.12],
 sinos:[77,108,5,-.26,1.5],xilofone:[65,108,5,.2,.4],timpano:[38,58,2,.05,.5]};
const GRUPO={cordas:[[36,'contrabaixo'],[53,'violoncelo'],[65,'viola'],[999,'violinos']],metais:[[40,'tuba'],[53,'trombone'],[65,'trompa'],[999,'trompete']],madeiras:[[50,'fagote'],[62,'clarinete'],[74,'oboe'],[999,'flauta']]};
const NOME=[['contrabaixo|baixo acustico|double bass|contrabass|upright bass','contrabaixo'],['violoncelos?|cellos?|celos?','violoncelo'],['violinos|violins','violinos'],['violino|violin|fiddle','violino'],['violas?','viola'],['harpa|harp','harpa'],['flautas?|flutes?','flauta'],['oboes?','oboe'],
 ['clarinetes?|clarinetas?|clarinets?','clarinete'],['fagotes?|bassoons?','fagote'],['trompetes?|trumpets?|pistao','trompete'],['trompas?|french horns?|horns?','trompa'],['trombones?','trombone'],['tubas?','tuba'],['sinos?|sininhos?|glockenspiel|carrilhao','sinos'],
 ['xilofone|xylophone','xilofone'],['timpanos?|timpani','timpano'],['cordas|strings|orquestra de cordas','cordas'],['metais|brass','metais'],['madeiras|woodwinds?|sopros','madeiras']].map(([a,b])=>[new RegExp(`\\b(?:${a})\\b`,'g'),b]);
const JEITO={pizz:'pizz',pizzicato:'pizz',pizzicatto:'pizz',beliscado:'pizz',dedilhado:'pizz',trem:'trem',tremolo:'trem',tremulo:'trem',tremendo:'trem',arco:'longo',longo:'longo',ligado:'longo',legato:'longo',staccato:'curto',stacato:'curto',spiccato:'curto',curto:'curto'};
const NAO_TEM=/\b(sax\w*|guitarr?a\w*|violao|cavaquinho|ukulele|banjo|sanfona|acordeao|gaita|orgao|sintetizador|synth\w*|coral|coro|voz|vocal|choir|baixo eletrico|electric bass|guitar)\b/;
const tem=(re,s)=>{re.lastIndex=0;return re.test(s)};

function instrumento(nome){ // 'violinos pizzicato' -> ['violinos','pizz']; o que não é da banda -> ['piano',null]
 const n=sa(nome).toLowerCase();if(/\bpiano\b/.test(n))return['piano',null];
 const q=NOME.find(([a])=>tem(a,n));if(!q)return['piano',null];
 const j=n.split(/\W+/).find(p=>Object.hasOwn(JEITO,p));return[q[1],j?JEITO[j]:'longo']}
function soInstrumento(nome){ // 'violino 2' é instrumento; 'solo de violino' é nome de parte
 if(instrumento(nome)[0]==='piano')return false;let s=nome;for(const[a]of NOME)s=s.replace(a,' ');
 return s.split(/\s+/).filter(Boolean).every(p=>Object.hasOwn(JEITO,p)||/^(\d+|i{1,3}|solo|primeiro|segundo|grave|agudo)$/.test(p))}
const quem=(i,n)=>i in GRUPO?GRUPO[i].find(([t])=>n<t)[1]:i;
const alcance=i=>{if(i in GRUPO){const q=GRUPO[i].map(x=>INST[x[1]]);return[Math.min(...q.map(x=>x[0])),Math.max(...q.map(x=>x[1]))]}return i in INST?INST[i].slice(0,2):[21,108]};
const cabe=(i,n)=>{const[a,b]=alcance(i);while(n<a)n+=12;while(n>b)n-=12;return n};
const oitava=i=>({cordas:4,metais:3,madeiras:4})[i]||INST[i][2];

// ---- bateria
const FORCA={ppp:16,pp:30,p:45,mp:58,mf:72,f:92,ff:110,fff:122};
const PECA=[['chimbal-aberto','chimbal aberto|contratempo aberto|hi ?hat aberto|open hi ?hat|open hat'],['chimbal-pe','chimbal (?:com o |no |de )?pe|pedal hi ?hat'],['chimbal','chimbal(?: fechado)?|contratempo|hi ?hat|closed hi ?hat|hh|hat'],['tom-agudo','tom ?(?:agudo|alto|1)|high tom|hi tom'],
 ['tom-grave','tom ?(?:grave|baixo|2)|surdo|floor tom|low tom|tom|tons|toms'],['bumbo','bumbo|zabumba|kick|bass drum|bombo'],['caixa','caixa|snare|tarol'],['aro','aro|cross ?stick|rim ?shot|rim'],['prato','pratos?|crash|ataque|cymbal'],['conducao','conducao|prato (?:de )?conducao|ride'],['cupula','cupula|sino do prato|ride bell'],
 ['chocalho','chocalho|ganza|shaker|maracas?'],['pandeiro','pandeiro|pandeirola|meia ?lua|tambourine'],['triangulo-abafado','triangulo (?:abafado|fechado)|muted triangle'],['triangulo','triangulo(?: aberto)?|triangle'],['cowbell','cowbell|sineta|campana|agogo'],['claves','claves?|bloco|wood ?block|clique|click']].map(([p,r])=>[p,new RegExp(`^(?:${r})$`)]);
const PECAS=PECA.map(p=>p[0]);
const RE_KIT=/^(bateria|batera|drums?|drum ?kit|percussao|percussion|ritmo|batida|beat)( \d+)?$/;
const RITMO={
 rock:[4,{chimbal:'X.x.X.x.X.x.X.x.',caixa:'....X.......X...',bumbo:'X.......X.x.....'}],
 pop:[4,{chimbal:'X.x.X.x.X.x.X...','chimbal-aberto':'..............x.',caixa:'....X.......X...',bumbo:'X.....x.X.......'}],
 balada:[4,{chimbal:'x.o.x.o.x.o.x.o.',aro:'....x.......x...',bumbo:'x.......x.o.....'}],
 disco:[4,{chimbal:'x.o.x.o.x.o.x.o.','chimbal-aberto':'..x...x...x...x.',caixa:'....X.......X...',bumbo:'X...X...X...X...'}],
 funk:[4,{chimbal:'X.xxX.x.X.xxX.x.',caixa:'....X..o.o..X..o',bumbo:'X.x.......x..x..'}],
 samba:[4,{chocalho:'XoxxXoxxXoxxXoxx',caixa:'x.ox.o.xo.x.xo.x',bumbo:'x..oX..ox..oX..o','tom-grave':'....x.......X...'}],
 bossa:[4,{chimbal:'x.o.x.o.x.o.x.o.',aro:'x..x..x...x..x..',bumbo:'x..ox..ox..ox..o'}],
 baiao:[4,{'triangulo-abafado':'xo.oxo.oxo.oxo.o',triangulo:'..x...x...x...x.',bumbo:'X..x....X..x....',aro:'......x.......x.'}],
 marcha:[4,{caixa:'X.ooX.o.X.ooXoxo',bumbo:'X...x...X...x...',prato:'................'}],
 epico:[4,{'tom-grave':'X..x..x.X..x..x.','tom-agudo':'......x.......xx',bumbo:'X.......X.......'}],
 metronomo:[4,{claves:'X...x...x...x...'}],
 jazz:[3,{conducao:'x..X.xx..X.x','chimbal-pe':'...x.....x..',bumbo:'o..o..o..o..',caixa:'.....o......'}],
 valsa:[4,{bumbo:'X...........',aro:'....x...x...',chimbal:'x...o.o.o.o.'}],
 virada:[4,{caixa:'X.xxXxxx........','tom-agudo':'........XxXx....','tom-grave':'............XxXX',bumbo:'X...X...X...X...'}],
 pausa:[4,{}]};
const APELIDO={silencio:'pausa',waltz:'valsa',swing:'jazz','bossa nova':'bossa',bossanova:'bossa',forro:'baiao',xote:'baiao',ballad:'balada',march:'marcha',epic:'epico',fill:'virada',metronome:'metronomo',click:'metronomo',reggae:'balada',lenta:'balada',dance:'disco',eletronica:'disco'};
const PESO={x:0,X:20,O:20,'*':0,o:-26};
const peca=nome=>{const n=sa(nome).toLowerCase().replace(/[\s_-]+/g,' ').trim(),p=PECA.find(([,r])=>r.test(n));return p?p[0]:null};
const ehGrade=v=>{v=v.replace(/@\S+|\s*[x×]\d+\s*$|\b\d+x\s*$/g,'').trim();return!!v&&/^[xXoO.\-_*|\s]+$/.test(v)&&/[xXoO*]/.test(v)};
const ritmo=p=>{p=sa(p||'').toLowerCase().replace(/!+$/,'');if(Object.hasOwn(APELIDO,p))p=APELIDO[p];return Object.hasOwn(RITMO,p)?p:null};
const palavras=v=>sa(v).replace(/bossa nova/gi,'bossa').replace(/(chimbal|tom|triangulo)[ _](aberto|fechado|abafado|agudo|grave)/gi,'$1-$2').replace(/\|/g,' ').split(/[\s,;]+/).filter(Boolean).map(p=>p.replace(/['^]+$/,'')).filter(Boolean);
const ehBateria=(nome,v)=>peca(nome)?ehGrade(v)||!v.trim():RE_KIT.test(nome)&&(!v.trim()||ehGrade(v)||palavras(v).some(p=>ritmo(p)||peca(p.replace(/!+$/,'').split(':')[0].split('+')[0])));
const E=1e-6,dur=(t,d)=>{if(!t)return d;const m=/^(\d+)\/(\d+)$/.exec(t);if(m)return+m[2]?m[1]/m[2]:d;return/^(\d+\.?\d*|\.\d+)$/.test(t)?+t:d};

class Bateria{ // mais curta que a parte, a linha se repete até o fim da parte
 constructor(nome){this.nome=nome;this.inst='bateria';this.t=0;this.ev=[];this.forca=[[0,'mf',null,0]];this.modos=[];this.barras=[0];this.comp=4;this.volta=[]}
 vel(t){let a=this.forca[0];for(const f of this.forca)if(f[0]<=t+1e-9)a=f;let v=FORCA[a[1]];if(a[2])v+=(FORCA[a[2]]-v)*Math.min(1,(t-a[0])/a[3]);return v}
 bate(t,d,p,peso){this.ev.push([t,d,[PECAS.indexOf(p)],peso,false])}
 naVolta(t){return this.volta.length&&Math.abs(this.volta[this.volta.length-1]-t)<E}
 ler(texto,comp,av,l,forca){
  this.comp=comp||4;let rep=1,v=texto.trim();const m=/(?:^|\s)(?:[x×](\d+)|(\d+)x)\s*$/.exec(v),so=peca(this.nome);
  if(m&&(so||!ritmo(palavras(v)[0])||v.slice(0,m.index).split(/\s+/).filter(Boolean).length>1)){
   const q=v.slice(0,m.index).replace(/@\S+/g,'').split(/\s+/).filter(Boolean);
   if(so||!ritmo(q[q.length-1])){rep=Math.min(64,+(m[1]||m[2]));v=v.slice(0,m.index)}}
  for(let r=0;r<rep;r++)ehGrade(v)?this.grade(v,so||'bumbo',comp,av,l,forca):this.nomes(v,comp,av,l,forca)}
 grade(v,p,comp,av,l,forca){
  for(const bar of v.split('|')){const pal=bar.split(/\s+/).filter(Boolean),n=pal.reduce((a,x)=>a+(x[0]==='@'?0:x.length),0);if(!n)continue;
   const cb=comp&&v.includes('|'),passo=cb?comp/n:.25;
   if(cb&&![4,3,2,1,8,6].some(k=>Math.abs(comp*k-n)<E))av(l,'compasso',`na linha "${this.nome}", um compasso tem ${n} quadradinhos; dividi por igual (o normal é ${Math.floor(comp*4+E)})`);
   const t0=this.t;let k=0;
   for(const x of pal){if(x[0]==='@'){this.muda(x,forca,av,l);continue}
    for(const c of x){if(c in PESO){const q=p==='chimbal'&&/o/i.test(c)?'chimbal-aberto':p;this.bate(this.t,passo,q,c==='o'&&q!==p?0:PESO[c])}k++;this.t=t0+k*passo}}
   this.barras.push(this.t)}}
 muda(x,forca,av,l){const f=forca(x,this.t);f?this.forca.push(f):av(l,'peca',`não entendi "${x}"`)}
 nomes(v,comp,av,l,forca){ // 'rock x3 virada' ou 'bumbo:1 caixa+chimbal:.5'
  const ps=palavras(v),c=comp||4,nao=[];let D=1,i=0;
  while(i<ps.length){const p=ps[i++];if(p[0]==='@'){this.muda(p,forca,av,l);continue}
   const r=ritmo(p);
   if(r){let k=1;const m=i<ps.length&&/^(?:[x×](\d+)|(\d+)x)$/.exec(ps[i]);if(m){k=Math.min(64,Math.max(1,+(m[1]||m[2])));i++}
    const[por,linhas]=RITMO[r];
    for(let z=0;z<k;z++){if(this.naVolta(this.t)&&r!=='virada'&&r!=='pausa')this.bate(this.t,1,'prato',6);
     for(const[q,g]of Object.entries(linhas))for(let j=0;j<Math.floor(c*por+E);j++){const x=g[j%g.length];if(x in PESO)this.bate(this.t+j/por,1/por,q,PESO[x])}
     this.t+=c;this.barras.push(this.t);if(r==='virada')this.volta.push(this.t)}
    continue}
   const m=/^([^:]+?)(?::([\d.\/]+))?(?:x(\d+))?(!*)$/.exec(p),d=dur(m?.[2],D),corpo=m?m[1]:p;
   if(/^(-+|_+|pausa|silencio|\.+)$/.test(corpo)){D=d;this.t+=d;continue}
   const qs=corpo.split('+').map(peca);if(!qs.every(Boolean)||!(d>0&&d<=64)){nao.push(p);continue}
   D=d;const k=Math.min(64,Math.max(1,+(m[3]||1)));
   for(let j=0;j<k;j++)for(const q of qs)this.bate(this.t+d*j/k,d/k,q,m[4]?14:0);
   this.t+=d}
  if(nao.length)av(l,'peca','não entendi '+[...new Set(nao)].slice(0,4).map(x=>`"${x}"`).join(', ')+' na bateria')}
 enche(L){
  if(!this.t||this.t>=L-E)return;const x=this.t/this.comp,c=Math.abs(x-Math.round(x))<E?this.t:Math.ceil(x-E)*this.comp,ev=[...this.ev],fs=[...this.forca];
  for(let k=1;k*c<L-E;k++){if(this.naVolta(c))this.bate(k*c,1,'prato',6);
   for(const[t,d,n,p,z]of ev)if(t+k*c<L-E)this.ev.push([t+k*c,d,n,p,z]);
   if(fs.some(f=>f[0]>0))for(const f of fs.slice(fs.length>1&&fs[1][0]===0?1:0))this.forca.push([f[0]+k*c,f[1],f[2],f[3]])}
  this.t=L}
}

// ---- do papel pro relógio: usa as horas que o Leitor já marcou no mapa
function montar(geral,partes,mapa,relogio){
 let sem=23;const u=()=>{sem=(sem+0x6D2B79F5)|0;let t=Math.imul(sem^sem>>>15,1|sem);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},gau=s=>s*Math.sqrt(-2*Math.log(u()+1e-12))*Math.cos(2*Math.PI*u());
 const hum=+geral.humano,prende=(x,a,b)=>Math.min(b,Math.max(a,x)),toques=[];let k=0;
 partes.forEach((pt,ip)=>{const op=pt.op,vs=Object.values(pt.vozes),L=Math.max(...vs.map(v=>v.t)),[seg]=relogio(op,L),comp=op.compasso==='livre'?4:+op.compasso,R=+(op.repete||1);
  for(let r=0;r<R;r++){const t0=mapa[k++][1],ultima=ip===partes.length-1&&r===R-1;
   for(const v of vs){if(v.inst==='piano')continue;const evs=[...v.ev].sort((a,b)=>a[0]-b[0]);let ligou=false;
    evs.forEach(([t,d,ns,peso,curto],i)=>{let ini=t0+seg(t);const fim=t0+seg(Math.min(L,t+d));let f1=v.vel(t)+peso;const f2=v.vel(t+d*.9)+peso;
     if(v.inst==='bateria'){ini+=gau(.0025)*hum;for(const n of ns)toques.push({i:'bateria',n,v:prende(f1+gau(3)*hum,5,124),t:Math.max(0,ini),ate:fim,fim,sala:op.sala});return}
     if(Math.abs(t/comp-Math.round(t/comp))<E)f1+=2*hum;
     let j=v.jeito;for(const m of v.modos)if(m[0]<=t+1e-9)j=m[1];if(curto)j='curto';
     const px=evs[i+1],liga=!!(j==='longo'&&px&&Math.abs(px[0]-t-d)<E&&!px[4]&&(px[2].length!==ns.length||px[2].some(n=>!ns.includes(n)))&&ns.length===px[2].length&&fim-ini>.09);
     const solta=liga?fim:ini+(fim-ini)*(fim-ini>.6?.97:.92),resto=ultima&&Math.abs(t+d-L)<E&&!curto?Math.min(2.5,.45*+geral.final):0,solo=gau(.006)*hum;
     for(let n of[...ns].sort((a,b)=>a-b)){n=cabe(v.inst,n+ +op.transpor);const q=quem(v.inst,n),x=gau(2)*hum;
      const a=Math.max(0,ini+solo+Math.abs(gau(.003))*hum*(ns.length>1)),s=Math.max(solta,ini+.05);
      toques.push({i:q,n:cabe(q,n),v:prende(f1+x,6,125),v2:prende(f2+x,6,125),t:a,ate:Math.max(a+.08,fim),fim:s,jeito:j,liga,ligou,resto,sala:op.sala})}
     ligou=liga})}}});
 toques.sort((a,b)=>a.t-b.t);return toques}
return{INST,GRUPO,JEITO,NAO_TEM,PECAS,RITMO,instrumento,soInstrumento,quem,alcance,cabe,oitava,ehBateria,Bateria,montar}})();
if(typeof module!=='undefined')module.exports=Banda;
