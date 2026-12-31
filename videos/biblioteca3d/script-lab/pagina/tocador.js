// Toca a lista de notas que o leitor.js monta. Mesmas contas do piano.py e do banda.py, com sons mais leves.
// Tocador(sons,busca).grava(toques,dura) -> AudioBuffer pronto (volume acertado); .mp3(buffer) -> Blob
// As notas são postas gravação por gravação: abre uma, usa em todas as notas dela e solta. Assim cabe na memória do celular.
const Tocador=(sons,busca)=>{
const SR=48000,P=sons.piano,CAM=P.usa,VEL=[14,40,56,76,100,120],SALAS={seco:null,quarto:[.45,-15],sala:[1.1,-12.5],salao:[2.1,-10.5],catedral:[4.2,-8.5]};
const interp=(x,xs,ys)=>{if(x<=xs[0])return ys[0];for(let i=1;i<xs.length;i++)if(x<=xs[i])return ys[i-1]+(ys[i]-ys[i-1])*(x-xs[i-1])/(xs[i]-xs[i-1]);return ys[ys.length-1]};
const prende=(x,a,b)=>Math.min(b,Math.max(a,x)),dB=x=>10**(x/20);
const abafador=n=>n>=90?1.6:interp(n,[21,45,60,89],[.2,.12,.08,.05]);
const perto=n=>Math.min(108,Math.max(21,21+3*Math.round((n-21)/3)));
const camada=(v,troca)=>{const o=[...CAM].sort((a,b)=>Math.abs(VEL[P.camadas.indexOf(a)]-v)-Math.abs(VEL[P.camadas.indexOf(b)]-v));return o[troca&&Math.abs(VEL[P.camadas.indexOf(o[1])]-v)<30?1:0]};
const nivelDe=(n,v)=>interp(v,VEL,P.camadas.map(c=>interp(n,P.notas,P.alvo[c])));
const respira=()=>new Promise(r=>setTimeout(r,0));
let off0;const decodifica=async arq=>(off0??=new OfflineAudioContext(1,1,SR)).decodeAudioData(await busca(arq));
const guardadas=new Map();
const abre=async(m,c)=>{const k=m+'_'+c;if(!guardadas.has(k)){if(guardadas.size>=16)guardadas.delete(guardadas.keys().next().value);guardadas.set(k,decodifica('piano/'+k))}return guardadas.get(k)};
const canais=b=>[b.getChannelData(0),b.numberOfChannels>1?b.getChannelData(1):b.getChannelData(0)];

// eco da sala: chiado que morre, o agudo antes do grave
const ecos={};
const eco=(ctx,sala)=>{if(ecos[sala])return ecos[sala];const rt=SALAS[sala][0],n=Math.floor(SR*rt*1.25),ir=ctx.createBuffer(2,n,SR);let sem=11;const u=()=>{sem=(sem+0x6D2B79F5)|0;let t=Math.imul(sem^sem>>>15,1|sem);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 for(let ch=0;ch<2;ch++){const o=ir.getChannelData(ch),r=new Float32Array(n);for(let i=0;i<n;i++)r[i]=u()+u()+u()-1.5;
  for(const[fc,k]of[[120,1.1],[300,1.1],[700,1],[1600,.9],[3500,.65],[8000,.4]]){
   const w=2*Math.PI*fc/SR,al=Math.sin(w)/2.4,a0=1+al,b0=al/a0,a1=-2*Math.cos(w)/a0,a2=(1-al)/a0,cai=10**(-3/(rt*k*SR)),g=1/Math.sqrt(fc/700);let x1=0,x2=0,y1=0,y2=0,e=1;
   for(let i=0;i<n;i++){const x=r[i],y=b0*(x-x2)-a1*y1-a2*y2;x2=x1;x1=x;y2=y1;y1=y;o[i]+=y*e*g;e*=cai}}
  const pre=Math.floor(SR*Math.min(.028,.008+.008*rt));let mx=0;for(let i=0;i<n;i++){o[i]*=Math.min(1,Math.max(0,i-pre)/(SR*.015));mx=Math.max(mx,Math.abs(o[i]))}
  for(let q=0;q<7;q++)o[Math.floor(SR*(.006+.045*Math.min(1,rt)*u()))]+=(u()<.5?-1:1)*.8*mx*(1-q/9);
  let s=0;for(let i=0;i<n;i++)s+=o[i]*o[i];s=1/Math.sqrt(s);for(let i=0;i<n;i++)o[i]*=s}
 return ecos[sala]=ir};
const filtro=(ctx,t,f,q,g)=>{const b=ctx.createBiquadFilter();b.type=t;b.frequency.value=f;if(q!==undefined)b.Q.value=q;if(g!==undefined)b.gain.value=g;return b};
const liga=(...x)=>{for(let i=1;i<x.length;i++)x[i-1].connect(x[i]);return x[x.length-1]};
const som=(ctx,jeito,sala,saida)=>{const ent=ctx.createGain();let fim=ent;
 if(jeito==='abafado'){ent.gain.value=1.35;fim=liga(ent,filtro(ctx,'lowpass',2100,-5),filtro(ctx,'peaking',260,.6,1.9))}
 if(jeito==='brilhante')fim=liga(ent,filtro(ctx,'highshelf',2600,undefined,5),filtro(ctx,'peaking',250,.7,-2));
 fim.connect(saida);
 if(SALAS[sala]){const c=ctx.createConvolver();c.normalize=false;c.buffer=eco(ctx,sala);const g=ctx.createGain();g.gain.value=dB(SALAS[sala][1]);liga(fim,filtro(ctx,'highpass',170,-3),filtro(ctx,'lowpass',7000,-3),c,g,saida)}
 return ent};

// ---------- uma nota
const afina=(x,p0,r,n)=>{n=Math.max(0,Math.min(n,Math.floor((x.length-3-p0)/r)));const y=new Float32Array(n); // toca a gravação r vezes mais rápido, a partir de p0
 if(Math.abs(r-1)<1e-5){y.set(x.subarray(p0,p0+n));return y}
 for(let i=0;i<n;i++){const f=p0+i*r,j=f|0,u=f-j,x0=j?x[j-1]:0,x1=x[j],x2=x[j+1],x3=x[j+2],c1=(x2-x0)/2,c2=x0-2.5*x1+2*x2-x3/2,c3=(x3-x0)/2+1.5*(x1-x2);y[i]=((c3*u+c2)*u+c1)*u+x1}
 return y};
const firme=(cs,atq)=>{ // volume mais parado na nota longa: sem isso a emenda vira degrau
 const B=480,W=34,n=Math.floor(cs[0].length/B),p=new Float64Array(n),e=new Float64Array(n),w=Array.from({length:W},(_,i)=>.5-.5*Math.cos(2*Math.PI*(i+1)/(W+1)));const sw=w.reduce((a,b)=>a+b);
 for(let j=0;j<n;j++){let s=0;for(let i=j*B;i<(j+1)*B;i++)s+=cs[0][i]**2+cs[1][i]**2;p[j]=s/B}
 const q=i=>p[i<0?-i:i>=n?2*n-2-i:i]||0;for(let j=0;j<n;j++){let s=0;for(let k=0;k<W;k++)s+=w[k]*q(j+k-W/2);e[j]=Math.sqrt(s/sw)+1e-9}
 const a=Math.floor((atq+.12)*100);let s=0,m=0;for(let i=a;i<Math.min(n,a+120);i++){s+=e[i]**2;m++}const alvo=Math.sqrt(s/Math.max(1,m));
 const g=e.map((x,j)=>1+(prende(alvo/x,.3,3.5)**.9-1)*prende((j-atq*100)/20,0,1));
 return cs.map(x=>{const y=new Float32Array(x.length);for(let i=0;i<x.length;i++){const f=prende((i-B/2)/B,0,n-1),j=Math.min(n-2,f|0),u=f-j;y[i]=x[i]*(g[j]*(1-u)+g[j+1]*u)}return y})};
const estica=(x,e,n)=>{ // nota mais comprida que a gravação: volta num ponto em que a onda é parecida
 const a=Math.floor(e.a*SR),b=Math.floor(e.b*SR),X=Math.min(Math.floor(e.x*SR),x.length-b,b-a);if(n<=b+X||X<100)return x;
 const y=new Float32Array(n),V=b-a,par=Math.max(0,e.par),em=new Float32Array(X);
 for(let i=0;i<X;i++){const w=i/(X-1),g=1/Math.sqrt(w*w+(1-w)**2+2*par*w*(1-w));em[i]=(x[b+i]*(1-w)+x[a+i]*w)*g}
 y.set(x.subarray(0,b));for(let i=b;i<n;i++){const k=(i-b)%V;y[i]=k<X?em[k]:x[a+k]}return y};
const FORTE=[[16,30,45,58,72,92,110,122],[-17,-12.5,-8.5,-5,-2,1.5,4,5.5]],BATE=[[10,16,30,45,58,72,92,110,124],[-28,-24,-17,-12,-8,-4.5,-1,1.5,3]],SECAO=['violinos','viola','violoncelo'];
const PECA_DB={bumbo:0,caixa:-2,aro:-8,chimbal:-14,'chimbal-aberto':-13,'chimbal-pe':-15,'tom-agudo':-2,'tom-grave':-1,prato:-8,conducao:-14,cupula:-13,chocalho:-15,pandeiro:-14,triangulo:-19,'triangulo-abafado':-20,cowbell:-14,claves:-14};
const MENOS={catedral:'salao',salao:'sala',sala:'quarto'};
const palco=(lado,onde)=>{const a=(onde+1)*Math.PI/4;return[Math.cos(a)*10**(-lado/40)*Math.SQRT2,Math.sin(a)*10**(lado/40)*Math.SQRT2]};

// cada nota vira uma ou duas tarefas {arq,a,z,grupo,faz(canais)->[esq,dir]}
const tarefaPiano=t=>{const m=perto(t.n),c=camada(t.v,t.alt),r=2**((t.n-m+(P.afina[m]||0)/100)/12),g=dB(nivelDe(t.n,t.v)-P.nivel[m+'_'+c]);
 let tau=abafador(t.n),solta=t.fim;if(t.denovo<t.fim){solta=t.denovo;tau=.05}solta=Math.max(solta,t.t+.02);
 const n=Math.floor((solta-t.t+9*tau)*SR),k=Math.floor((solta-t.t)*SR),q=Math.exp(-1/(tau*SR));
 return{arq:`piano/${m}_${c}`,a:Math.floor(t.t*SR),n,grupo:t.som+'|'+t.sala,faz:cs=>cs.map(x=>{const y=afina(x,0,r,n),N=y.length;let e=g;for(let i=0;i<N;i++){if(i>k)e*=q;y[i]*=N-i<256?e*(N-i)/256:e}return y})}};
const tarefasBanda=(t,vez)=>{
 const I=sons.instrumentos[t.i],[,,,onde,cala]=Banda.INST[t.i],dur=t.fim-t.t;let j=t.jeito;
 if('toque'in I)j='toque';else if(!(j in I))j='longo';else if(j==='longo'&&dur<.15&&!t.liga&&!t.ligou)j='curto';
 const D=I[j],longa=j==='longo'||j==='trem';let cam=[[t.v>=62?2:1,1]];
 if(longa&&SECAO.includes(t.i)){let w=prende((t.v-42)/55,0,1);w=w*w*(3-2*w);cam=[[1,Math.cos(w*Math.PI/2)],[2,Math.sin(w*Math.PI/2)]]}
 return cam.filter(c=>c[1]>=.03).map(([c,peso])=>{
  let e=null,nota=1e9;for(const s of D.sons){const d=Math.abs(s.n-t.n)+(s.c===c?0:2.5)+(s.r!==vez%2?.001:0);if(d<nota-1e-9){nota=d;e=s}}
  const arq=`${t.i}/${j}_${String(e.n).padStart(3,'0')}_${e.c}${'ab'[e.r]}`,r=2**((t.n-e.n-e.cent/100)/12),g=dB(-18-e.nivel+(D.vol||0)+interp(t.v,...FORTE))*peso,lr=palco(D.lado,onde),grupo='normal|'+t.sala;
  if(longa){const atq=e.atq/r,pula=t.ligou?atq+.1:dur<.35?atq*.5:0,antes=t.ligou?.02:Math.min(.09,(atq-pula)*.6),sai=t.liga?.05:cala+(t.resto||0),m=Math.floor((dur+antes+sai)*SR),p0=Math.floor(pula*r*SR);
   const cresce=Math.abs(t.v2-t.v)>1?(interp(t.v2,...FORTE)-interp(t.v,...FORTE))/20*Math.LN10:0;
   return{arq,a:Math.floor((t.t-antes)*SR),n:m,grupo,firme:e.atq,faz:cs=>cs.map((x,ch)=>{const y=afina(estica(x,e,p0+Math.floor(m*r)+40),p0,r,m),M=y.length,k=Math.min(Math.floor((t.ligou?.05:pula?.012:.002)*SR),M>>1),s=Math.min(Math.floor(sai*SR),M),G=g*lr[ch];
    for(let i=0;i<M;i++){let v=G;if(i<k){const w=Math.sin(i/k*Math.PI/2);v*=t.ligou?w:w*w}if(i>=M-s){const w=Math.cos((i-M+s)/s*Math.PI/2);v*=t.liga?w:w*w*w}if(cresce)v*=Math.exp(cresce*i/M);y[i]*=v}return y})}}
  const corta=j==='toque'?Math.floor((dur+(t.resto||0))*SR):Infinity,n=corta<Infinity?corta+Math.floor(6*cala*SR):SR*8,q=Math.exp(-1/(cala*SR));
  return{arq,a:Math.floor((t.t-Math.min(.03,e.atq*.5))*SR),n,grupo,faz:cs=>cs.map((x,ch)=>{const y=afina(x,0,r,n),M=y.length;let v=g*lr[ch];for(let i=0;i<M;i++){if(i>corta)v*=q;y[i]*=M-i<480?v*(M-i)/480:v}return y})}})};
const tarefaBateria=(t,vez,fecha)=>{const p=Banda.PECAS[t.n],d=sons.bateria[p],C=Math.max(...d.map(e=>e.c)),c=p==='chocalho'?1+vez%2:prende(Math.round(interp(t.v,[20,112],[1,C])),1,C),es=d.filter(e=>e.c===c),e=es[vez%es.length],g=dB(PECA_DB[p]-10-e.nivel+interp(t.v,...BATE)),k=fecha===undefined?Infinity:Math.floor((fecha-t.t)*SR);
 return{arq:`bateria/${p}_${c}${'abcd'[e.r]}`,a:Math.floor(t.t*SR),n:Math.min(SR*8,k+2400),grupo:'normal|'+(MENOS[t.sala]||t.sala),faz:cs=>cs.map(x=>{const y=afina(x,0,1,Math.min(x.length,k+2400)),M=y.length;for(let i=0;i<M;i++)y[i]*=i>k?g*((M-i)/(M-k))**2:g;return y})}};

const tarefas=(toques,dura)=>{
 const prox={},antes={},vez={},ts=[],chim=toques.filter(t=>t.i==='bateria'&&Banda.PECAS[t.n].startsWith('chimbal')).map(t=>t.t);
 for(let i=toques.length-1;i>=0;i--){const t=toques[i];if(t.i)continue;t.denovo=prox[t.n];prox[t.n]=t.t}
 for(const t of toques){if(t.t>=dura)continue;
  if(!t.i){const u=antes[t.n]||[-9,false];t.alt=t.t-u[0]<.5&&!u[1];antes[t.n]=[t.t,t.alt];ts.push(tarefaPiano(t));continue}
  const k=t.i+t.n,v=vez[k]=(vez[k]??-1)+1;
  if(t.i==='bateria')ts.push(tarefaBateria(t,v,Banda.PECAS[t.n]==='chimbal-aberto'?chim.find(x=>x>t.t+.03):undefined));else ts.push(...tarefasBanda(t,v))}
 return ts};

const grava=async(toques,dura,volume=-17,final=4,segue=()=>true,conta=()=>{})=>{
 const N=Math.ceil(dura*SR),grupos={},arqs=new Map(),ts=tarefas(toques,dura);let hora=Date.now(),feitas=0;const pausa=async()=>{if(Date.now()-hora>40){conta(feitas/ts.length);await respira();hora=Date.now()}return segue()};
 for(const t of ts){const g=grupos[t.grupo]??={som:t.grupo.split('|')[0],sala:t.grupo.split('|')[1],a:N,z:0};g.a=Math.min(g.a,Math.max(0,t.a));g.z=Math.max(g.z,Math.min(N,t.a+t.n+2));arqs.has(t.arq)?arqs.get(t.arq).push(t):arqs.set(t.arq,[t])}
 const ctx=new OfflineAudioContext(2,N,SR),saida=filtro(ctx,'highpass',28,0);saida.connect(ctx.destination);
 for(const g of Object.values(grupos)){g.z=Math.max(g.z,g.a+1);g.buf=ctx.createBuffer(2,g.z-g.a,SR);g.c=[g.buf.getChannelData(0),g.buf.getChannelData(1)]}
 const fila=[...arqs],ABRE=4,abrindo=[];let i=0;const puxa=()=>{while(abrindo.length<ABRE&&i<fila.length){const[arq,l]=fila[i++],p=decodifica(arq);p.catch(()=>{});abrindo.push([p,l])}};
 for(puxa();abrindo.length;puxa()){const[p,l]=abrindo.shift(),cs=canais(await p);let cf=null;
  for(const t of l){const ys=t.faz(t.firme!==undefined?cf??=firme(cs,t.firme):cs),g=grupos[t.grupo];feitas++;
   for(let ch=0;ch<2;ch++){const y=ys[ch],o=g.c[ch],d=t.a-g.a,m=Math.min(y.length,o.length-d);for(let i=Math.max(0,-d);i<m;i++)o[d+i]+=y[i]}
   if(!await pausa())return null}}
 for(const g of Object.values(grupos)){const s=ctx.createBufferSource();s.buffer=g.buf;s.connect(som(ctx,g.som,g.sala,saida));s.start(g.a/SR);g.c=null}
 conta(1);const out=await ctx.startRendering(),L=out.getChannelData(0),R=out.getChannelData(1);await respira();if(!segue())return null;
 let pico=0;for(let i=0;i<N;i++){const m=(L[i]+R[i])/2,l=(L[i]-R[i])*.4;L[i]=m+l;R[i]=m-l;pico=Math.max(pico,Math.abs(L[i]),Math.abs(R[i]))} // abre um pouco menos: bom no celular
 if(pico>1e-5){const teto=dB(-1.5),g=Math.min(dB(volume-mede(L,R)),teto/pico*dB(3));await respira();segura(L,R,g,teto)}
 const m=Math.min(N,Math.floor(SR*Math.min(1.5,Math.max(.05,final/2))));for(let i=0;i<m;i++){const w=(Math.cos(Math.PI*i/m)+1)/2;L[N-m+i]*=w;R[N-m+i]*=w}
 return out};

// volume como o ouvido sente (a mesma conta do YouTube)
const mede=(L,R)=>{const q=(f0,Q,G,alta)=>{const K=Math.tan(Math.PI*f0/SR);if(alta){const a0=1+K/Q+K*K;return[1,-2,1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0]}
  const Vh=10**(G/20),Vb=Vh**.4996667741545416,a0=1+K/Q+K*K;return[(Vh+Vb*K/Q+K*K)/a0,2*(K*K-Vh)/a0,(Vh-Vb*K/Q+K*K)/a0,2*(K*K-1)/a0,(1-K/Q+K*K)/a0]};
 const A=q(1681.974450955533,.7071752369554196,3.999843853973347),B=q(38.13547087602444,.5003270373238773,0,1),P=Math.floor(SR*.1),n=Math.floor(L.length/P),e=new Float64Array(n);
 for(const x of[L,R]){let a=0,b=0,c=0,d=0;for(let j=0;j<n;j++){let s=0;for(let i=j*P;i<(j+1)*P;i++){const v=x[i],y=A[0]*v+a;a=A[1]*v-A[3]*y+b;b=A[2]*v-A[4]*y;const z=B[0]*y+c;c=B[1]*y-B[3]*z+d;d=B[2]*y-B[4]*z;s+=z*z}e[j]+=s/P}}
 const bl=[];for(let j=0;j+4<=n;j++)bl.push((e[j]+e[j+1]+e[j+2]+e[j+3])/4);if(!bl.length)bl.push(e.reduce((a,b)=>a+b,0)/Math.max(1,n));
 const db=x=>-.691+10*Math.log10(x+1e-12),md=x=>x.reduce((a,b)=>a+b,0)/x.length;let g=bl.filter(x=>db(x)>-70);if(!g.length)return-70;const c=db(md(g))-10;g=g.filter(x=>db(x)>c);return db(md(g))};
// segura só o pico que passaria do teto, sem estalo
const segura=(L,R,g,teto)=>{const N=L.length,B=48,m=Math.ceil(N/B),gb=new Float32Array(m).fill(1);
 for(let i=0;i<N;i++){L[i]*=g;R[i]*=g;const p=Math.max(Math.abs(L[i]),Math.abs(R[i]));if(p>teto){const k=i/B|0;gb[k]=Math.min(gb[k],teto/p)}}
 if(!gb.some(x=>x<1))return;const s=new Float32Array(m),k=Math.exp(-B/(SR*.12));let a=1;
 for(let i=0;i<m;i++){let x=1;for(let j=Math.max(0,i-7);j<=Math.min(m-1,i+7);j++)x=Math.min(x,gb[j]);a=Math.min(x,1-(1-a)*k);s[i]=a}
 const l=s.map((_,i)=>{let x=0,w=0;for(let j=-4;j<=4;j++){const h=1+Math.cos(Math.PI*j/5);x+=h*s[Math.min(m-1,Math.max(0,i+j))];w+=h}return x/w});
 for(let i=0;i<N;i++){const p=(i-B/2)/B,j=Math.max(0,Math.min(m-1,Math.floor(p))),f=Math.max(0,Math.min(1,p-j)),h=l[j]*(1-f)+l[Math.min(m-1,j+1)]*f;L[i]*=h;R[i]*=h}
 for(let i=0;i<N;i++){L[i]=Math.max(-teto,Math.min(teto,L[i]));R[i]=Math.max(-teto,Math.min(teto,R[i]))}};

const mp3=(buf,lame)=>new Promise((ok,ruim)=>{
 const cod=lame+`;onmessage=e=>{const[L,R]=e.data,x=new lamejs.Mp3Encoder(2,${SR},192),o=[],B=1152,q=a=>{const r=new Int16Array(a.length);for(let i=0;i<a.length;i++)r[i]=Math.max(-32768,Math.min(32767,Math.round(a[i]*32767)));return r};for(let i=0;i<L.length;i+=B){const b=x.encodeBuffer(q(L.subarray(i,i+B)),q(R.subarray(i,i+B)));if(b.length)o.push(new Uint8Array(b))}const f=x.flush();if(f.length)o.push(new Uint8Array(f));postMessage(new Blob(o,{type:'audio/mpeg'}))}`;
 const u=URL.createObjectURL(new Blob([cod],{type:'text/javascript'})),w=new Worker(u);w.onmessage=e=>{w.terminate();URL.revokeObjectURL(u);ok(e.data)};w.onerror=e=>{w.terminate();URL.revokeObjectURL(u);ruim(new Error(e.message))};
 const L=buf.getChannelData(0).slice(),R=buf.getChannelData(1).slice();w.postMessage([L,R],[L.buffer,R.buffer])});
return{grava,mp3,abre,perto,tarefas}};
