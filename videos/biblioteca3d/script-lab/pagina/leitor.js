
// LEITOR: transforma o texto do script em notas. O piano.py do motor tem a mesma leitura, em Python. A bateria e os nomes dos instrumentos ficam no banda.js.
// Mudou uma regra aqui, muda lá também, e roda testes/compara.py.
if(typeof require!=='undefined'&&typeof Banda==='undefined')globalThis.Banda=require('./banda.js');
const Leitor=(()=>{
const FORCA={ppp:16,pp:30,p:45,mp:58,mf:72,f:92,ff:110,fff:122};
const LETRA={c:0,d:2,e:4,f:5,g:7,a:9,b:11},NOMES={do:0,re:2,mi:4,fa:5,sol:7,la:9,si:11};
const ACORDES={'':[0,4,7],m:[0,3,7],dim:[0,3,6],aug:[0,4,8],7:[0,4,7,10],maj7:[0,4,7,11],m7:[0,3,7,10],m7b5:[0,3,6,10],dim7:[0,3,6,9],sus2:[0,2,7],sus4:[0,5,7],add9:[0,4,7,14],madd9:[0,3,7,14],6:[0,4,7,9],m6:[0,3,7,9],9:[0,4,7,10,14],mmaj7:[0,3,7,11],5:[0,7,12],
 m9:[0,3,7,10,14],maj9:[0,4,7,11,14],'7sus4':[0,5,7,10]};
const APELIDO={M:'',maj:'',major:'',maior:'',min:'m','-':'m',minor:'m',menor:'m','°':'dim','º':'dim','+':'aug','7M':'maj7',M7:'maj7',Maj7:'maj7','Δ':'maj7','Δ7':'maj7',min7:'m7','-7':'m7','ø':'m7b5','ø7':'m7b5','m7(b5)':'m7b5','°7':'dim7','º7':'dim7',sus:'sus4',add2:'add9','2':'sus2','4':'sus4','m(maj7)':'mmaj7',mM7:'mmaj7',m7M:'mmaj7','7M9':'maj9',min9:'m9',min6:'m6','#5':'aug'};
const SALAS={seco:1,quarto:1,sala:1,salao:1,catedral:1},SONS={normal:1,abafado:1,brilhante:1};
const DESENHOS={bloco:1,rolado:1,arpejo:1,onda:1,balanco:1,pulsa:1,valsa:1,marcha:1};
const OPCAO={titulo:'titulo',title:'titulo','nome da musica':'titulo',andamento:'andamento',bpm:'andamento',tempo:'andamento',velocidade:'andamento',compasso:'compasso','formula de compasso':'compasso','time signature':'compasso',sala:'sala',ambiente:'sala',eco:'sala',reverb:'sala',som:'som',timbre:'som',pedal:'pedal',dura:'dura',duracao:'duracao',comeca:'comeca',repete:'repete',repeticoes:'repete',transpor:'transpor',humano:'humano',final:'final',volume:'volume'};
const IGNORA=new Set('tom tonalidade key escala emocao clima humor mood estilo genero style instrumento instrument dica dicas obs observacao observacoes nota notas autor autora compositor composer artista estrutura progressao formato legenda descricao'.split(' '));
const SO_GERAL={titulo:1,final:1,volume:1,humano:1},SO_PARTE={dura:1,comeca:1,repete:1};
const PALAVRA_TEMPO=[['prestissimo',180],['presto',165],['vivace',150],['allegretto',112],['allegro',132],['moderato',100],['moderad',100],['andante',80],['adagio',66],['largo',50],['lento',58],['lenta',58],['devagar',62],['rapid',140],['medi',95]];
const PALAVRA_FORCA=[['pianissimo','pp'],['fortissimo','ff'],['mezzo piano','mp'],['mezzo forte','mf'],['muito forte','ff'],['muito fra','pp'],['suave','p'],['piano','p'],['fra','p'],['leve','p'],['forte','f'],['medi','mf']];
const DUR_NOME={semibreve:4,minima:2,seminima:1,semicolcheia:.25,colcheia:.5,w:4,h:2,q:1,e:.5,s:.25};
const sa=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const RE_NOTA=/^(do|re|mi|fa|sol|la|si|[a-g])(##|bb|#|b)?(\d)?$/i;
const RE_FIM=/^(.*?)(?::([\d.\/]+))?(?:x(\d+))?(?:~([a-z]+)(?:\/(\d+))?)?([!']*)$/i;
const RE_PECA=/\[[^\]]*\]\S*|\([^)]*\)\S*|\S+/g;
const RE_PAUSA=/^(-+|_+|pausa|silencio|rest|r|z)$/i;
const RE_TITULO=/^(parte|secao|intro|introducao|verso|refrao|ponte|final|coda|desfecho|comeco|abertura|meio|fim|climax|tema|section|part|verse|chorus|bridge|ending|outro)\b/i;
const RE_PARTE=/^(parte|secao|intro|introducao|verso|refrao|ponte|section|part|verse|chorus|bridge|outro)\b/i;
const RE_MAO=/^(mao )?(direita|esquerda)( mao)?$|^(right|left)( hand)?$|^(rh|lh|md|me)$|^(melodia|melody|baixo|bass|acordes|chords|harmonia|acompanhamento|cifras?)$/;
const MAO={right:'direita','right hand':'direita',rh:'direita',md:'direita','mao direita':'direita',melody:'melodia',left:'esquerda','left hand':'esquerda',lh:'esquerda',me:'esquerda','mao esquerda':'esquerda',bass:'baixo',chords:'acordes'};

function nota(txt,oit){ // -> [midi, oitava] ou null
 const m=RE_NOTA.exec(sa(txt).replace(/^(do|re|mi|fa|sol|la|si|[a-g])(\d)(#|b)$/i,'$1$3$2'));if(!m)return null;
 const n=m[1].toLowerCase(),base=n in NOMES?NOMES[n]:LETRA[n],o=m[3]!==undefined?+m[3]:oit;
 const alt={'#':1,b:-1,'##':2,bb:-2}[(m[2]||'').toLowerCase()]||0;
 return[12*(o+1)+base+alt,o]}
function tipo(q){q=q.trim();if(q in ACORDES)return q;if(q in APELIDO)return APELIDO[q];const s=sa(q).replace(/[\s()]/g,'');if(s in ACORDES)return s;if(s in APELIDO)return APELIDO[s];return null}
function cifra(txt,oit){ // 'Am', 'Lám7', 'Am/E' -> notas ou null
 txt=txt.trim();const c=txt.indexOf('/',1),corpo=c>0?txt.slice(0,c):txt,baixo=c>0?txt.slice(c+1):'';
 let raiz=null,q=null,m=/^([A-G])(#|b)?(.*)$/.exec(corpo);
 if(m){q=tipo(m[3]);if(q!==null)raiz=LETRA[m[1].toLowerCase()]+({'#':1,b:-1}[m[2]]||0)}
 if(raiz===null){m=/^(do|re|mi|fa|sol|la|si)(#|b)?(.*)$/i.exec(sa(corpo));if(m){q=tipo(m[3]);if(q!==null)raiz=NOMES[m[1].toLowerCase()]+({'#':1,b:-1}[m[2]]||0)}}
 if(raiz===null)return null;
 let ns=ACORDES[q].map(i=>12*(oit+1)+raiz+i);
 if(baixo){const b=nota(baixo.trim(),oit);if(!b)return null;let x=b[0];while(x>=ns[0])x-=12;ns=[x,...ns]}
 return ns}
function desenho(ns,jeito,passos,dur){
 const q=1/passos,n=Math.max(1,Math.floor(dur*passos+1e-9)),esc=ns.length>3?ns:[...ns,ns[0]+12];let seq;
 const g=f=>Array.from({length:n},(_,i)=>f(i));
 if(jeito==='bloco')return[[0,dur,ns,0]];
 if(jeito==='rolado')return ns.map((x,i)=>[i/12,Math.max(.05,dur-i/12),[x],i]);
 if(jeito==='arpejo')seq=[...esc,...esc.slice(1,-1).reverse()];
 else if(jeito==='onda'){const r=ns[0],k=ns.length>2?ns[2]:r+7,t=ns.length>1?ns[1]:r+4;seq=[r,k,r+12,t+12,r+12,k]}
 else if(jeito==='balanco')seq=[esc[0],esc[2]??esc[1],esc[1],esc[2]??esc[1]];
 else if(jeito==='pulsa')return g(i=>[i*q,q,ns,i?0:6]);
 else if(jeito==='valsa')return g(i=>[i*q,q,i%3?ns.map(x=>x+12):[ns[0]],i%3?-10:4]);
 else return g(i=>[i*q,q,i%2?ns.map(x=>x+12):[ns[0]],i%2?-6:4]);
 return g(i=>[i*q,q,[seq[i%seq.length]],i?0:5])}
function fracao(t){const p=t.replace(/\.$/,'').split('/');if(p.length>2||p.some(x=>x===''||isNaN(x)))return null;const v=p.length>1?p[0]/p[1]:+p[0];return isFinite(v)&&v>0&&v<=256?v:null}

// ---- arruma o texto de uma linha de notas e quebra em pedaços
function pedacos(v){
 v=v.replace(/\s+sustenid[oa]\b/gi,'#').replace(/\s+bemol\b/gi,'b').replace(/\s+(maior|menor|major|minor)\b/gi,'$1').replace(/\((-+|pausa|sil[eê]ncio|rest)\)/gi,'$1').replace(/\|:|:\|/g,'|').replace(/→|->/g,' ')
  .replace(/([:=(\/]\s*\d+),(\d)/g,'$1.$2').replace(/[;]|,/g,' ')
  .replace(/[{<]([^}>]*)[}>]/g,'[$1]')
  .replace(/([\w#\])°+!'])\s*[:=]\s*(?=[\d.])/g,'$1:').replace(/([\w#\])]):\s+(?=[a-z]+\b)/gi,'$1:').replace(/\|+/g,' | ')
  .replace(/(\d)-(?=[A-Za-zÀ-ú])/g,'$1 ');
 let ps=v.match(RE_PECA)||[];
 // "C4 - D4 - E4": aqui o tracinho só separa
 const seg=[[]];for(const p of ps)p==='|'?seg.push(['|'],[]):seg[seg.length-1].push(p);
 ps=seg.flatMap(g=>g.filter(p=>p==='-').length>1&&g.filter(p=>p[0]!=='@').every((p,i)=>(p==='-')===(i%2===1))?g.filter(p=>p!=='-'):g);
 return ps.map(p=>p.replace(/([^.])[.]+$/,'$1')).filter(p=>p&&p!=='.')}
function limpa(p){ // deixa a peça no jeito do motor
 return p.replace(/^([^\s(\[]+)\((\d[\d.\/]*)\)/,'$1:$2').replace(/=/g,':').replace(/([\w#])_(?=\d)/,'$1:').replace(/×/g,'x')
  .replace(/^(\[[^\]]*\]\d?|\([^)]*\)\d?|[^:!'~]+)([!'^]+)(:.*)$/,(_,a,b,c)=>a+c+b.replace('^','!')).replace(/\^/g,'!')
  .replace(/:([a-zà-ú]+)(?=$|[!'~])/i,(t,w)=>{const d=DUR_NOME[sa(w).toLowerCase()];return d?':'+d:t})
  .replace(/:([\d.\/]+)(?:segundos?|seg|tempos?|batidas?|beats?|s|t|b)(?=$|[!'~])/i,':$1')
  .replace(/~(?=$|[!'])/,'').replace(/~([^\/!']+)/,(_,w)=>'~'+sa(w).toLowerCase())}
const NUM=/^\(?(\d+(?:\.\d+)?(?:\/\d+)?)\s*(?:tempos?|batidas?|beats?|t|b)?\)?$/i;
const forca=p=>{const m=/^\(?(?:@?(ppp|pp|p|mp|mf|ff|fff)|@(f))\)?$/.exec(p);return m?m[1]||m[2]:null};
// que tipo de peça é? 3 = com certeza música, 1 = pode ser, 0 = não é
function jeitao(p){if(p==='|'||p[0]==='@')return 1;if(NUM.test(p)||forca(p))return 1;const c=limpa(p),m=RE_FIM.exec(c);if(!m)return 0;const b=m[1];
 if(RE_PAUSA.test(sa(b)))return m[2]?3:1;
 if(b[0]==='['||b[0]==='('){const d=b.slice(1).replace(/[\])]\d?$/,'').split(/[\s+,\/-]+/).filter(Boolean);if(cifra(b.slice(1).replace(/\)\d?$|\]$/,''),3)&&/[A-G]/.test(b))return 3;return d.length&&d.every(x=>nota(x.split(':')[0],4))?3:0}
 if(nota(b,4))return/\d/.test(b)||m[2]?3:/^[a-g]$/.test(b)||/^(do|mi|si|la|re)$/.test(b)?.5:2;
 if(/^[A-G]/.test(b)&&cifra(b,3)||/\d$/.test(b)&&cifra(b.slice(0,-1),3)||/^(do|ré|re|mi|fá|fa|sol|lá|la|si)(#|b)?m?7?$/i.test(b)&&cifra(b,3))return 2;
 if(b.split(/[+\/]/).length>1&&b.split(/[+\/]/).every(x=>/\d/.test(x)&&nota(x,4)))return 3;
 if(/^([A-G][#b]?\d){2,}$/.test(b))return 3;
 return 0}
function musical(v){const ps=pedacos(v).filter(p=>p!=='|');if(!ps.length)return{n:0,r:0,f:0,s:0};const j=ps.map(jeitao);return{n:ps.length,r:j.filter(x=>x>=1).length/ps.length,f:j.filter(x=>x===3).length,s:j.filter(x=>x>=2).length}}

class Voz{
 constructor(nome){this.nome=nome;this.t=0;this.oit=null;this.dur=1;this.ev=[];this.forca=[[0,'mf',null,0]];this.b0=0;this.barras=[0];this.ult=null;this.deu=false;[this.inst,this.jeito]=Banda.instrumento(nome);this.modos=[]}
 padrao(){return this.inst!=='piano'?Banda.oitava(this.inst):/esquerda|baixo|grave|acompanhamento/.test(this.nome)?(this.nome==='baixo'||/grave/.test(this.nome)?2:3):4}
 barra(comp,av,l){if(Math.abs(this.t-this.b0)<1e-6)return;
  if(comp&&Math.abs(this.t-this.b0-comp)>1e-6)av(l,'compasso',`na linha "${this.nome}", um pedaço entre as barras | tem ${num(this.t-this.b0)} batidas e devia ter ${num(comp)}`);
  this.b0=this.t;this.barras.push(this.t)}
 ler(texto,comp,av,l){
  let ps=pedacos(texto),rep=1;
  const u=ps[ps.length-1],mr=u&&/^\(?(?:x(\d+)|(\d+)x)\)?$/i.exec(u);if(mr){rep=Math.min(16,+(mr[1]||mr[2]));ps.pop()}
  // linha só de acordes: "Am F C G" (letra sozinha também é acorde)
  const js=ps.filter(p=>p!=='|'&&p[0]!=='@').map(p=>RE_FIM.exec(limpa(p))?.[1]??p);
  const cif=/^(acordes|harmonia|cifras?)$/.test(this.nome)||(js.some(b=>/^[A-G](#|b)?(m|maj|min|dim|sus|add|°)/.test(b)&&cifra(b,3))&&js.every(b=>RE_PAUSA.test(b)||/^\d/.test(b)||(/^[A-G]/.test(b)&&cifra(b,3))));
  // nenhuma duração escrita: as notas dividem por igual o espaço entre as barras
  const conta=ps.map(p=>p==='|'?'|':p[0]==='@'||forca(p)||/^\(?(x\d+|\d+x)\)?$/i.test(p)?'':'n');
  const igual=comp&&!this.deu&&conta.includes('|')&&ps.every(p=>p==='|'||p[0]==='@'||!NUM.test(p)&&RE_FIM.exec(limpa(p))?.[2]===undefined);
  const nao=[];
  for(let r=0;r<rep;r++)ps.forEach((p,i)=>{if(igual&&(i===0||p==='|')){let c=0;for(let k=p==='|'?i+1:0;k<ps.length&&conta[k]!=='|';k++)c+=conta[k]==='n';if(p==='|')this.peca(p,comp,av,l,cif,nao);if(c)this.dur=comp/c;if(p==='|')return}this.peca(p,comp,av,l,cif,nao)});
  if(nao.length)av(l,'peca',`não entendi ${[...new Set(nao)].slice(0,4).map(x=>`"${x}"`).join(', ')}`)}
 peca(p,comp,av,l,cif,nao){
  if(p==='|')return this.barra(comp,av,l);
  if(p[0]==='@'){const s=sa(p.slice(1)).toLowerCase();
   if(Object.hasOwn(Banda.JEITO,s)){if(this.inst==='piano')av(l,'jeito',`"${p}" é jeito de tocar da banda; no piano não muda nada`);this.modos.push([this.t,Banda.JEITO[s]]);return}
   const m=/^\(?([pmf]+)\)?(?:[><]([pmf]+)(?::([\d.\/]+))?)?$/.exec(s);
   if(m&&m[1]in FORCA&&(!m[2]||m[2]in FORCA)){this.forca.push([this.t,m[1],m[2]||null,m[2]?fracao(m[3]||'4')||4:0]);return}
   const w=PALAVRA_FORCA.find(([k])=>s.replace(/[_-]/g,' ').startsWith(k));if(w)this.forca.push([this.t,w[1],null,0]);else nao.push(p);return}
  if(/^\(?(x\d+|\d+x)\)?$/i.test(p)){nao.push(p);return}
  const f=forca(p);if(f){this.forca.push([this.t,f,null,0]);return}
  const mn=NUM.exec(p);
  if(mn){const d=fracao(mn[1]);if(this.ult&&d){this.deu=true;const e=this.ult;this.t=e.t;this.ev.length=e.i;this.dur=d;this.ult=null;e.faz(d)}else nao.push(p);return}
  const c=limpa(p),m=RE_FIM.exec(c);if(!m||!m[1])return nao.push(p);
  let[,corpo,dur,vezes,jeito,passos,marca]=m,d=this.dur;
  if(dur!==undefined){this.deu=true;d=fracao(dur);if(d===null){nao.push(p);d=this.dur;if(!d)return}}
  if(RE_PAUSA.test(sa(corpo))){this.dur=d;const t=this.t,i=this.ev.length;this.t+=d;this.ult={t,i,faz:x=>{this.dur=x;this.t=t+x}};return}
  let ns=this.notas(corpo,cif),pulou=false;
  if(!ns){nao.push(p);pulou=true}
  this.dur=d;
  if(pulou){this.t+=d;this.ult=null;return}
  if(jeito){jeito=jeito.toLowerCase();if(!(jeito in DESENHOS)){nao.push('~'+jeito);jeito='bloco'}if(ns.length<2)jeito=null}
  const fora=ns.some(n=>n<21||n>108);if(fora){av(l,'fora',`"${p}" passa da ponta do piano; toquei a mesma nota mais pro meio`);ns=ns.map(n=>{while(n<21)n+=12;while(n>108)n-=12;return n})}
  else if(this.inst!=='piano'&&ns.some(n=>n!==Banda.cabe(this.inst,n)))av(l,'fora',`"${p}" passa do alcance (instrumento: ${this.inst}); toquei a mesma nota em outra oitava`);
  const extra=marca.includes('!')?14:0,curto=marca.includes("'"),t=this.t,i=this.ev.length;
  const faz=d=>{let tq;if(jeito)tq=desenho(ns,jeito,Math.min(16,Math.max(1,+(passos||(jeito==='valsa'||jeito==='marcha'||jeito==='pulsa'?1:2)))),d);
   else{const k=Math.min(64,Math.max(1,+(vezes||1)));tq=Array.from({length:k},(_,i)=>[d*i/k,d/k,ns,0])}
   for(const[q,dd,nn,peso]of tq)this.ev.push([t+q,dd,nn.map(n=>{while(n>108)n-=12;return n}),peso+extra,curto]);this.dur=d;this.t=t+d};
  faz(d);this.ult={t,i,faz}}
 notas(corpo,cif){
  const o=()=>this.oit??this.padrao(),lista=xs=>{const ns=[];for(const x of xs){const r=nota(x.replace(/:[\d.\/]*$/,''),o());if(!r)return null;this.oit=r[1];ns.push(r[0])}return ns.length?[...new Set(ns)]:null};
  if(corpo[0]==='('){const m=/^\((.*)\)(\d)?$/.exec(corpo);if(!m)return null;
   const k=m[2]!==undefined?+m[2]:this.oit??3,c=cifra(m[1],k);if(c&&!(/^\D+\d$/.test(m[1])&&nota(m[1],4)&&m[2]===undefined&&!cif&&tipoNota(m[1]))){this.oit=k;return c}
   return lista(m[1].split(/[\s+,\/-]+/).filter(Boolean))}
  if(corpo[0]==='['){const m=/^\[([^\]]*)\](\d)?$/.exec(corpo);if(!m)return null;const salva=this.oit,r=lista(m[1].split(/[\s+,\/-]+/).filter(Boolean));if(r)return r;this.oit=salva;const k=m[2]!==undefined?+m[2]:this.oit??3,c=cifra(m[1],k);if(c)this.oit=k;return c}
  if(cif){const c=cifra(corpo,3);if(c)return c}
  const n=nota(corpo,o());if(n){this.oit=n[1];return[n[0]]}
  if(/^([A-G][#b]?\d){2,}$/.test(corpo))return lista(corpo.match(/[A-G][#b]?\d/g));
  const s=corpo.split(/[+\/]/);if(s.length>1&&s.every(x=>/\d/.test(x)&&nota(x,4)))return lista(s);
  if(s.length>1&&corpo.includes('+')&&s.every(x=>nota(x,4)))return lista(s);
  let c=cifra(corpo,3);if(c)return c;
  if(/\d$/.test(corpo)){c=cifra(corpo.slice(0,-1),+corpo.slice(-1));if(c)return c}
  return null}
 vel(t){let a=this.forca[0];for(const f of this.forca)if(f[0]<=t+1e-9)a=f;let v=FORCA[a[1]];if(a[2])v+=(FORCA[a[2]]-v)*Math.min(1,(t-a[0])/a[3]);return v}
}
// '@p>f:8' -> marca de força pra linha da bateria
const marcaForca=(p,t)=>{const v=new Voz('x');v.t=t;v.peca(p,null,()=>{},0,false,[]);return v.forca.length>1?v.forca[v.forca.length-1]:null};
const tipoNota=x=>/[^679]$/.test(x); // (C4) é nota; (C7) é acorde
const num=x=>String(+x.toFixed(2)).replace('.',',');

function opcao(k,v,av,l){ // valor arrumado, ou null pra ignorar
 const s=sa(v).toLowerCase().replace(/[*`"“”]/g,'').trim(),n=/-?\d+(?:[.,]\d+)?/.exec(s),x=n?parseFloat(n[0].replace(',','.')):null,ruim=(e)=>{av(l,'opcao',`não entendi "${k}: ${v}"; ${e}`);return null};
 if(k==='titulo')return v.replace(/[*`"“”]/g,'').trim();
 if(k==='andamento'){const lim=q=>Math.min(300,Math.max(20,q)),m=/(\d+(?:\.\d+)?)\s*(?:bpm)?\s*(?:>|→|->|ate|para)\s*(\d+(?:\.\d+)?)/.exec(s);if(m)return lim(+m[1])+'>'+lim(+m[2]);const e=/=\s*(\d+)/.exec(s);if(e)return String(lim(+e[1]));if(x!==null&&x>0)return String(lim(x));const w=PALAVRA_TEMPO.find(([p])=>s.includes(p));return w?String(w[1]):ruim('põe um número, como andamento: 90')}
 if(k==='compasso'){if(/livre|free/.test(s))return'livre';const m=/(\d+)\s*\/\s*(\d+)/.exec(s);if(m){const c=m[1]*4/m[2];return c>0&&c<=16?String(c):null}return x>0&&x<=16?String(x):ruim('usa compasso: 4 ou compasso: 3')}
 if(k==='instrumento'){const q=Banda.instrumento(s)[0];if(q!=='piano')av(l,'opcao',`para tocar com ${q}, escreve "${q}:" no começo da linha das notas`);return null}
 const pal=s.split(/[\s,(]+/)[0];
 if(k==='sala'){if(pal in SALAS)return pal;const a=/igreja|catedral|church/.test(s)?'catedral':/salao|hall|grande|teatro|concerto/.test(s)?'salao':/quarto|pequen/.test(s)?'quarto':/sec|sem/.test(s)?'seco':/sala|room|medi/.test(s)?'sala':null;return a||ruim('as salas são: seco, quarto, sala, salao, catedral')}
 if(k==='som'){if(pal in SONS)return pal;const a=/abafad|suave|maci|doce|quente|escur/.test(s)?'abafado':/brilh|clar/.test(s)?'brilhante':/normal|piano|natural/.test(s)?'normal':null;return a||ruim('os sons são: normal, abafado, brilhante')}
 if(k==='pedal'){if(/^(sim|yes|on|compasso|ligado|com)/.test(s))return'sim';if(/^(nao|no|off|sem|desligado)/.test(s))return'nao';if(/^preso/.test(s))return'preso';const d=fracao(s);return d?String(d):ruim('usa pedal: sim ou pedal: nao')}
 if(k==='dura'||k==='comeca'){if(/compass|batid|tempo/.test(s))return null;const m=/(\d+):(\d\d)/.exec(s);const q=m?+m[1]*60+ +m[2]:x;return q!==null&&(q>0||k==='comeca'&&q>=0)&&q<=600?String(q):ruim('põe só os segundos, como dura: 8')}
 if(k==='repete')return x!==null?String(Math.min(16,Math.max(1,Math.round(x)))):null;
 if(k==='transpor')return x!==null&&Math.abs(x)<=36?String(Math.round(x)):null;
 if(k==='humano')return x!==null?String(Math.min(1,Math.max(0,x))):null;
 if(k==='final')return x!==null?String(Math.min(12,Math.max(0,x))):null;
 if(k==='volume')return x!==null&&x<=-8&&x>=-40?String(x):null;
 return null}

const nomeLimpo=s=>sa(s).toLowerCase().replace(/[*_`#>•\[\]]/g,' ').replace(/\([^)]*\)/g,' ').replace(/^\s*\d+[.)]\s*/,'').replace(/\s+/g,' ').trim();
const ehMao=d=>RE_MAO.test(d)||Banda.soInstrumento(d),musBoa=v=>{const m=musical(v);return m.s&&m.r>=.5};
function classifica(raw){
 let s=raw.replace(/[\u200b-\u200d\ufeff]/g,'').replace(/[\u00a0\t]/g,' ').replace(/♯/g,'#').replace(/♭/g,'b').replace(/[–—−]/g,'-').replace(/[’‘´]/g,"'").replace(/[¦║‖]/g,'|').replace(/`/g,'').replace(/\*\*|__/g,'').replace(/(^|\s)\/\/.*$/,'').trim();
 if(!s)return null;
 let cab=false,m;
 if(m=/^#{1,6}\s+(.*)$/.exec(s)){cab=true;s=m[1].trim()}
 else if(/\*\*/.test(raw)&&/^\s*\*\*[^*]+\*\*:?\s*$/.test(raw))cab=true;
 s=s.replace(/^>\s+/,'');
 if(m=/^(?:[-*•+]|\d+[.)])\s+(.*)$/.exec(s))if(/^\[/.test(m[1])||(/^([^:|\[\]@~]{1,40}):/.test(m[1])&&!nota(m[1].split(':')[0],4)))s=m[1];
 s=s.replace(/^\*(?=\S)|\*$/g,'').trim();
 if(m=/^\|?\s*((?:mao )?(?:direita|esquerda)|melodia|baixo|rh|lh|md|me)\s*\|(.*)$/i.exec(sa(s).length===s.length?sa(s).replace(/^(.*?)$/,'$1'):''))s=s.replace(/^\|?\s*([^|]+?)\s*\|/,'$1: ');
 if(!s)return null;
 if(m=/^\[([^\]]+)\]\s*(?:\([^)]*\)|-.*|x\d+|\d+x)?\s*:?$/i.exec(s)){
  const d=nomeLimpo(m[1].split(':')[0]);
  if(ehMao(d))return{k:'usa',nome:MAO[d]||d};
  const xs=m[1].split(/[\s,+]+/).filter(Boolean);
  if(!(xs.length>1&&xs.every(x=>/\d/.test(x)&&nota(x.split(':')[0],4)))){const q=/\(?(?:\bx(\d+)|\b(\d+)x)\)?\s*:?$/i.exec(s.replace(']',' '));return{k:'sec',nome:m[1].trim(),rep:q?Math.min(16,Math.max(1,+(q[1]||q[2]))):0}}}
 if((m=/^\[([^\]]+)\]\s*:?\s*(.+)$/.exec(s))&&ehMao(nomeLimpo(m[1]))){const d=nomeLimpo(m[1]);return{k:'voz',nome:MAO[d]||d,v:m[2]}}
 if((m=/^([DE]):\s+([^\d\s].*)$/.exec(s))&&musical(m[2]).r>=.5)return{k:'voz',nome:m[1]==='D'?'direita':'esquerda',v:m[2]};
 if((m=/^([^:|\[\]@~]{1,48}):(.*)$/.exec(s))){
  const nome=nomeLimpo(m[1]),v=m[2].trim();
  if(Banda.ehBateria(nome,v))return v?{k:'voz',nome,v,bat:true}:null;
  const eMus=!/^\s*$/.test(v)&&/^[\d.]/.test(v)&&musical(m[1]).r===1||/^\(/.test(m[1].trim());
  if(!eMus&&nome){
   const mus=v?musical(v):null,mao=ehMao(nome);
   if(!v)return mao?{k:'usa',nome:MAO[nome]||nome}:nome in OPCAO&&nome!=='final'||!(cab||RE_TITULO.test(nome))?null:{k:'cab',nome:m[1].replace(/[*#]/g,'').trim()};
   if((nome==='instrumento'||nome==='instrument')&&Banda.instrumento(v)[0]!=='piano'&&!sa(v).toLowerCase().includes('piano'))return{k:'op',nome:'instrumento',v};
   if(IGNORA.has(nome))return null;
   if(Banda.NAO_TEM.test(nome)&&musBoa(v))return{k:'nao_tem',nome,v};
   if(nome in OPCAO&&!(mus.f&&mus.r>.6))return{k:'op',nome:OPCAO[nome],v};
   if(/^(compasso|compassos|bar|bars|measure|c|comp|linha)\.? ?\d+( ?(-|a|e) ?\d+)?$/.test(nome))return mus.s?{k:'mus',v:'| '+v+' |'}:null;
   if(mus.s&&mus.r>=.5||mao&&mus.s){if(RE_PARTE.test(nome)&&!/direita|esquerda/.test(nome))return{k:'secmus',nome:m[1].trim(),v};return{k:'voz',nome:MAO[nome]||nome,v}}
   if(mao)return{k:'ruim',nome,v};
   return{k:'prosa'}}}
 const mu=musical(s);
 if(mu.r>=.6&&(mu.f||mu.s>=3&&mu.r===1))return{k:'mus',v:s};
 if(ehMao(nomeLimpo(s)))return{k:'usa',nome:MAO[nomeLimpo(s)]||nomeLimpo(s)};
 if(cab||RE_TITULO.test(nomeLimpo(s))&&s.split(/\s+/).length<=6)return{k:'cab',nome:s.replace(/[*#:]/g,'').trim()};
 return{k:'prosa',f:mu.f}}

function ler(texto){
 const avisos=[],visto={},av=(l,tipo,msg)=>{const c=tipo+'|'+l+'|'+(tipo==='compasso'?'':msg);if(visto[c])return;visto[c]=1;avisos.push({l,tipo,msg})};
 const linhas=texto.slice(0,200000).split(/\r\n|\r|\n/);
 // se veio com bloco de código, a música é o que está dentro dele
 let dentro=false;const cerca=linhas.map(x=>{if(/^\s*(```|~~~)/.test(x)){dentro=!dentro;return null}return dentro});
 let itens=linhas.map((x,i)=>{if(cerca[i]===null)return null;const c=classifica(x);return c&&{...c,l:i+1,dentro:cerca[i]}}).filter(Boolean);
 const ehNota=i=>i.k==='voz'||i.k==='mus'||i.k==='secmus'||i.k==='nao_tem';
 if(itens.some(i=>i.dentro&&ehNota(i)))itens=itens.filter(i=>i.dentro);
 // título solto ("Parte A:", "## Refrão"): vira parte quando vem nota depois
 const temSec=itens.some(i=>i.k==='sec');let titulo='';
 if(temSec)itens.forEach(i=>{if(i.k==='secmus'){i.k='voz';i.nome=nomeLimpo(i.nome)}});
 itens=itens.filter((it,i)=>{if(it.k!=='cab')return true;if(temSec)return false;
  let j=i+1;while(j<itens.length&&(itens[j].k==='op'||itens[j].k==='prosa'))j++;
  const p=itens[j];if(!p||!(ehNota(p)||p.k==='usa'))return false;
  if(!itens.slice(0,i).some(x=>x.k!=='prosa'&&x.k!=='cab')&&itens.slice(i+1,j).some(x=>x.k==='op')){titulo=titulo||it.nome;return false}
  it.k='sec';return true});
 const geral={andamento:'80',compasso:'4',sala:'sala',som:'normal',pedal:'sim',humano:'1',final:'4',volume:'-17',transpor:'0',titulo:''};
 const partes=[],sobra={};let at=null,usa=null;
 const nova=(nome,l)=>{const op={...geral};delete op.titulo;at={nome,op,vozes:{},linha:l};partes.push(at);usa=null};
 const voz=(nome,v,l,bat)=>{if(!at){nova('música',l);Object.assign(at.op,sobra)}
  if(bat){(at.vozes[nome]??=new Banda.Bateria(nome)).ler(v,at.op.compasso==='livre'?null:+at.op.compasso,av,l,marcaForca);return} // a mão que estava valendo continua
  const z=at.vozes[nome]??=new Voz(nome);z.ler(v,at.op.compasso==='livre'?null:+at.op.compasso,av,l);usa=nome};
 for(const it of itens){
  if(it.k==='sec'){nova(it.nome,it.l);if(it.rep)at.op.repete=String(it.rep)}
  else if(it.k==='secmus'){nova(it.nome,it.l);voz('direita',it.v,it.l)}
  else if(it.k==='op'){if(it.nome==='duracao'){if(!at)continue;it.nome='dura'}const v=opcao(it.nome,it.v,av,it.l);if(v===null)continue;
   if(it.nome in SO_GERAL)geral[it.nome]=v;else if(at)at.op[it.nome]=v;else if(it.nome in SO_PARTE)sobra[it.nome]=v;else geral[it.nome]=v}
  else if(it.k==='usa'){usa=it.nome}
  else if(it.k==='nao_tem'){av(it.l,'instrumento',`ainda não tenho "${it.nome}"; toquei no piano`);voz(it.nome,it.v,it.l)}
  else if(it.k==='voz')voz(it.nome,it.v,it.l,it.bat);
  else if(it.k==='mus')voz(usa||'direita',it.v,it.l);
  else if(it.k==='ruim')av(it.l,'linha',`não achei nenhuma nota na linha "${it.nome}"`);
  else if(it.k==='prosa'&&it.f>1)av(it.l,'linha','tem notas no meio de outras palavras; pulei esta linha')}
 if(!geral.titulo)geral.titulo=titulo;
 // parte vazia com nome de outra que já tocou = repete a outra
 const chave=p=>nomeLimpo(p.nome);
 let boas=[];for(const p of partes){if(Object.keys(p.vozes).length){boas.push(p);continue}const o=boas.find(q=>chave(q)===chave(p));if(o)boas.push({...o,linha:p.linha})}
 boas=boas.filter(p=>Object.values(p.vozes).some(v=>v.t>0));
 const feitas=new Set();for(const p of boas)if(!feitas.has(p.vozes)){feitas.add(p.vozes);alinha(p,av)}
 if(!boas.some(p=>Object.values(p.vozes).some(v=>v.ev.length)))boas=[];
 avisos.sort((a,b)=>a.l-b.l);
 return{geral,partes:boas,avisos}}

// as mãos andam juntas: se um pedaço ficou com batida a mais ou a menos, a barra | acerta as duas de novo
function alinha(p,av){
 const todas=Object.values(p.vozes),bat=todas.filter(v=>v.inst==='bateria'),vs=todas.filter(v=>v.inst!=='bateria'),comp=p.op.compasso==='livre'?null:+p.op.compasso;
 if(bat.length){if(vs.length)alinha({...p,vozes:Object.fromEntries(vs.map(v=>[v.nome,v]))},av);const L=Math.max(...todas.map(v=>v.t));bat.forEach(v=>v.enche(L));return} // a bateria se repete até a parte acabar
 const b=vs.map(v=>v.t-v.barras[v.barras.length-1]>1e-6?[...v.barras,v.t]:v.barras);
 if(vs.length>1&&comp&&b.every(x=>x.length===b[0].length&&x.length>2)){
  const ini=[0];for(let k=1;k<b[0].length;k++)ini.push(ini[k-1]+Math.max(...b.map(x=>x[k]-x[k-1])));
  vs.forEach((v,i)=>{const x=b[i],mov=t=>{let k=x.length-2;while(k>0&&t<x[k]-1e-6)k--;return ini[k]+t-x[k]};v.ev.forEach(e=>e[0]=mov(e[0]));v.forca.forEach(f=>f[0]=mov(f[0]));v.modos.forEach(f=>f[0]=mov(f[0]));v.t=ini[ini.length-1]})}
 const L=Math.max(...vs.map(v=>v.t));
 for(const v of vs)if(L-v.t>.01)av(p.linha,'curta',`em "${p.nome}", a linha "${v.nome}" acaba antes: tem ${num(v.t)} batidas e a maior tem ${num(L)}`)}

// ---- do papel pro relógio
function relogio(op,L){
 let[a,b]=op.andamento.split('>').map(Number);b=b||a;
 const f=Math.abs(a-b)<1e-6?x=>60*x/a:x=>60*L/(b-a)*Math.log(1+(b-a)*x/(L*a));
 if(op.dura){const k=op.dura/f(L);return[x=>k*f(x),+op.dura]}return[f,f(L)]}
function montar(geral,partes){
 let sem=7;const u=()=>{sem=(sem+0x6D2B79F5)|0;let t=Math.imul(sem^sem>>>15,1|sem);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},gau=s=>s*Math.sqrt(-2*Math.log(u()+1e-12))*Math.cos(2*Math.PI*u());
 const hum=+geral.humano,fin=+geral.final,toques=[],mapa=[];let agora=0;
 partes.forEach((pt,ip)=>{
  const op=pt.op,vs=Object.values(pt.vozes),L=Math.max(...vs.map(v=>v.t)),[seg,dur]=relogio(op,L),comp=op.compasso==='livre'?4:+op.compasso,ped=op.pedal,R=+(op.repete||1);
  for(let r=0;r<R;r++){
   if(op.comeca&&!r)agora=Math.max(agora,+op.comeca);const t0=agora;let tr=[0,L];
   if(ped!=='nao'&&ped!=='preso'){const q=ped==='sim'?comp:+ped;tr=[];for(let k=0;k*q<=L+1e-9&&k<5000;k++)tr.push(k*q);if(tr[tr.length-1]<L-1e-9)tr.push(L)}
   const sobe=tr.map(x=>t0+seg(x)),ultima=ip===partes.length-1&&r===R-1;if(ultima)sobe[sobe.length-1]+=fin;
   for(const v of vs)if(v.inst==='piano')for(const[t,d,ns,peso,curto]of v.ev){
    const ini=t0+seg(t),fim=t0+seg(Math.min(L,t+d));let solta=ini+(curto?Math.min(.18,.45*(fim-ini)):(fim-ini)*.97);
    if(ped!=='nao'&&!sobe.slice(0,-1).some(s=>s-1e-6<=solta&&solta<=s+.1))solta=(sobe.find(s=>s>solta)??sobe[sobe.length-1])+.02;
    if(ultima&&Math.abs(t+d-L)<1e-6&&!curto)solta=fim+fin;
    let forca=v.vel(t)+peso;const c=t/comp;if(Math.abs(c-Math.round(c))<1e-6)forca+=3*hum;
    const junto=gau(.005)*hum,o=[...ns].sort((a,b)=>a-b);
    o.forEach((n,k)=>{n+=+op.transpor;while(n<21)n+=12;while(n>108)n-=12;
     const f=forca+(o.length===1?0:k===o.length-1?4:-4)+gau(2.2)*hum,at=junto+(k*.006+Math.abs(gau(.002)))*hum*(o.length>1),i=Math.max(0,ini+at);
     toques.push({t:i,ate:Math.max(i+.08,fim),fim:Math.max(solta,i+.05),n,v:Math.min(127,Math.max(4,f)),som:op.som,sala:op.sala})})}
   mapa.push([pt.nome,t0,t0+dur]);agora=t0+dur}});
 toques.push(...Banda.montar(geral,partes,mapa,relogio));toques.sort((a,b)=>a.t-b.t);
 return{toques,mapa,dura:mapa.length?mapa[mapa.length-1][2]+fin:0}}
return{ler,montar}})();
if(typeof module!=='undefined')module.exports=Leitor;

