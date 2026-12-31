// A página do Script Lab: capa, teclado, músicas de exemplo, instrumentos e o quadro onde se cola o script
(async()=>{
const D={m:await (await fetch('musicas/musicas.json')).json()},PB=await (await fetch('pedido-banda.txt')).text();
const $=(q,e=document)=>e.querySelector(q),NS='http://www.w3.org/2000/svg';
const esc=t=>t.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const app=window.Lab; // a ponte com o Android (salvar, copiar, colar); no navegador não existe
$('#contas').innerHTML=Capa.cena;
// ---------- teclado
const tec=$('#tec'),preta=n=>[1,3,6,8,10].includes(n%12),NM=['Dó','Dó sustenido','Ré','Ré sustenido','Mi','Fá','Fá sustenido','Sol','Sol sustenido','Lá','Lá sustenido','Si'];
let T={},larg=0,alt=0;
const faz=()=>{larg=tec.clientWidth;alt=tec.clientHeight;const lb=larg/52;let i=0,a='',b='';
 for(let n=21;n<109;n++){if(preta(n))b+=`<rect data-n="${n}" x="${(i*lb-lb*.3).toFixed(2)}" y="0" width="${(lb*.6).toFixed(2)}" height="${alt*.62}" rx="${Math.min(2,lb*.1)}" fill="#1a141c"/>`;
 else{a+=`<rect data-n="${n}" x="${(i*lb+.4).toFixed(2)}" y="0" width="${(lb-.8).toFixed(2)}" height="${alt-2}" rx="${Math.min(3,lb*.15)}" fill="#fbf8f4"/>`;i++}}
 tec.innerHTML=a+b;T={};tec.querySelectorAll('rect').forEach(r=>T[r.dataset.n]=r);
 };
const cor=(n,on)=>{const r=T[n];if(r)r.setAttribute('fill',on||(preta(+n)?'#1a141c':'#fbf8f4'))};
// ---------- som do teclado
let ctx;
const liga=()=>{ctx??=new (window.AudioContext||webkitAudioContext)();if(ctx.state!=='running')ctx.resume()};
const ZN=n=>n<48?'grave':n<72?'meio':'agudo';
const toca=async n=>{liga();$('#nota').textContent=`${NM[n%12]}, no ${ZN(n)}`;cor(n,n<48?'#8a6bd1':n<72?'#e2707c':'#f0b429');setTimeout(()=>cor(n),350);
 const m=Math.min(108,Math.max(21,21+3*Math.round((n-21)/3))),b=await (await tk()).abre(m,10),s=ctx.createBufferSource(),g=ctx.createGain();
 s.buffer=b;s.playbackRate.value=2**((n-m)/12);g.gain.value=.9;g.gain.setTargetAtTime(0,ctx.currentTime+1.4,.3);s.connect(g).connect(ctx.destination);s.start();s.stop(ctx.currentTime+4)};
let ult=null;const em=e=>{const r=tec.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;if(y<0||y>r.height)return null;let i=Math.floor(x/(larg/52));
 let ach=null;for(const n in T){const q=T[n],qx=+q.getAttribute('x'),qw=+q.getAttribute('width'),qh=+q.getAttribute('height');if(x>=qx-.4&&x<=qx+qw+.4&&y<=qh)if(preta(+n))return +n;else ach=+n}return ach};
const vai=e=>{const n=em(e);if(n!==null&&n!==ult){ult=n;toca(n)}};
tec.addEventListener('pointerdown',e=>{ult=null;try{tec.setPointerCapture(e.pointerId)}catch{}parar();vai(e)});
tec.addEventListener('pointermove',e=>{if(e.buttons)vai(e)});
tec.tabIndex=0;let cur=60;tec.addEventListener('keydown',e=>{const d={ArrowLeft:-1,ArrowRight:1,ArrowDown:-12,ArrowUp:12}[e.key];if(d||e.key===' '||e.key==='Enter'){e.preventDefault();cur=Math.min(108,Math.max(21,cur+(d||0)));toca(cur)}});
// ---------- musicas
const PL='<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 4.5v15a1 1 0 0 0 1.5.9l12-7.5a1 1 0 0 0 0-1.8l-12-7.5A1 1 0 0 0 7 4.5Z"/></svg>',PA='<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';
let at=null;const urls={},acesas=new Set();
const linha=b=>(b.id==='tocar'?$('#rolo'):b.closest('[data-bloco]'))?.querySelector('.rolo i');
const parar=()=>{Voz.para();if(!at)return;at.a.pause();cancelAnimationFrame(at.f);acesas.forEach(n=>cor(n));acesas.clear();at.b.querySelector('.ic,.pi').innerHTML=PL;at.b.setAttribute('aria-pressed','false');const i=linha(at.b);if(i)i.style.transform='';at=null;$('#para').hidden=true;$('#nota').textContent='Esquerda é grave, direita é agudo'};
const mus=async(id,b)=>{if(at&&at.b===b){parar();return}parar();liga();
 try{urls[id]??=URL.createObjectURL(new Blob([await busca('musicas/'+id+'.opus')],{type:'audio/ogg'}))}catch{$('#nota').textContent='Não consegui abrir esta música';return}
 parar();toque(new Audio(urls[id]),D.m[id],b,b.dataset.nome)};
const FC={piano:'#f3ead2',cordas:'#f0955c',sopros:'#ffd866',sinos:'#8fd6c4',bateria:'#ff93a4'},FN={piano:'Piano',cordas:'Cordas',sopros:'Sopros',sinos:'Sinos e tímpano',bateria:'Bateria'};
const FAM={};for(const[f,l]of Object.entries({cordas:'violino violinos viola violoncelo contrabaixo harpa',sopros:'flauta oboe clarinete fagote trompete trompa trombone tuba',sinos:'sinos xilofone timpano',bateria:'bateria'}))l.split(' ').forEach(i=>FAM[i]=f);
const toque=(a,M,b,nome)=>{const c=b.dataset.cor,cf={},i=linha(b),curto=!!i&&!i.closest('#hist'),eu=at={a,b,f:0};
 b.querySelector('.ic,.pi').innerHTML=PA;b.setAttribute('aria-pressed','true');$('#para').hidden=false;$('#nota').textContent='Tocando: '+nome;
 const passo=()=>{if(at!==eu)return;const t=a.currentTime,ag=new Set();for(const[n,x,y,f]of M.n)if(x<=t&&t<Math.max(y,x+.12)&&f!=='bateria'){ag.add(n);if(f)cf[n]=FC[f]}
  acesas.forEach(n=>{if(!ag.has(n)){cor(n);acesas.delete(n)}});ag.forEach(n=>{if(!acesas.has(n)){cor(n,cf[n]||c);acesas.add(n)}});
  if(i)i.style.transform=`translateX(${Math.min(1,t/(curto?M.l:M.d))*(i.parentNode.clientWidth-(curto?54:0))}px)`;eu.f=requestAnimationFrame(passo)};
 a.onended=()=>{if(at===eu)parar()};a.play().then(passo).catch(()=>{if(at===eu){parar();$('#nota').textContent='Não consegui tocar. Toca de novo no botão.'}})};
$('#para').onclick=parar;window.sair=()=>{vez++;parar()}; // o Android chama quando o aplicativo sai da tela
const rolo=(id,cores)=>{const M=D.m[id],L=cores?M.d:M.l,y=n=>(100-(n-21)/87*100);let f='';
 if(cores)f=M.p.map((p,k)=>{const fim=k<M.p.length-1?M.p[k+1][1]:M.d;return`<rect x="${p[1]}" y="0" width="${fim-p[1]}" height="102" fill="${cores[k]}"/>`}).join('');
 return`<div class="rolo"><svg viewBox="0 -1 ${L} 103" preserveAspectRatio="none" aria-hidden="true">${f}${M.n.map(([n,a,b])=>`<rect x="${a}" y="${y(n).toFixed(1)}" width="${Math.max(.18,Math.min(b-a,1.6)).toFixed(2)}" height="2.6" fill="var(--t)"/>`).join('')}</svg><i></i><em>agudo</em><em>grave</em></div>`};
// desenho da banda: cada família com a sua cor e a bateria numa faixa embaixo
const rolob=id=>{const M=D.m[id],L=M.l,tem=new Set(M.n.map(x=>x[3])),bat=tem.has('bateria'),H=bat?120:102;
 return`<div class="rolo cor"><svg viewBox="0 -1 ${L} ${H}" preserveAspectRatio="none" aria-hidden="true">${bat?`<rect x="0" y="104" width="${L}" height="16" fill="#0a1d18"/>`:''}${M.n.map(([n,a,b,f])=>f==='bateria'?`<rect x="${a}" y="${[106,110,114][n%3]}" width="${(L/260).toFixed(3)}" height="4" fill="${FC[f]}"/>`:`<rect x="${a}" y="${(100-(n-21)/87*100).toFixed(1)}" width="${Math.max(L/170,b-a).toFixed(2)}" height="2.6" fill="${FC[f]}"/>`).join('')}</svg><i></i><em>agudo</em><em>${bat?'bateria':'grave'}</em></div><div class="fam">${Object.keys(FN).filter(f=>tem.has(f)).map(f=>`<span style="--f:${FC[f]}">${FN[f]}</span>`).join('')}</div>`};
const BT=[
['Acorde','Acorde é um grupo de notas tocadas juntas. É o botão que mais pesa. Um tipo abre, o outro fecha.',['acorde-a','Maior','Aberto, tranquilo, feliz','#c2571b'],['acorde-b','Menor','Fechado, triste, sério','#2f5688']],
['Velocidade','Devagar dá tempo de sentir. Rápido faz o coração correr.',['veloc-a','Devagar','Calma, saudade','#3b6b7d'],['veloc-b','Rápido','Festa, pressa','#b5361c']],
['Altura','É onde a mão está no teclado. Embaixo pesa, em cima flutua.',['altura-a','Grave','Ameaça, coisa grande','#3c2a63'],['altura-b','Agudo','Caixinha de música, sonho','#a8486f']],
['Força','É o quanto o dedo bate na tecla.',['forca-a','Fraquinho','Segredo, carinho','#56707a'],['forca-b','Forte','Poder, raiva, drama','#8a1226']]];
$('#bot').innerHTML=BT.map(([t,x,...l])=>`<div><h3>${t}</h3><p>${x}</p><div class="par">${l.map(([id,n,d,c])=>`<button style="background:${c}" data-m="${id}" data-nome="${n}" data-cor="${c}" aria-pressed="false"><i class="ic">${PL}</i><strong>${n}</strong><span>${d}</span></button>`).join('')}</div></div>`).join('');
const EM=[
['1-tristeza','Tristeza','#2c5282','#fff',[18,42,25],['lenta','meio','fraca'],'menor','A melodia vai caindo aos poucos, como quem perde a força. Entre uma nota e outra sobra silêncio.','Tom menor, 50 a 70 de andamento, melodia que desce por graus vizinhos, baixo que desce junto, toque @p e som abafado. Atrasa o final (60 > 42).'],
['2-duvida','Dúvida','#1c6470','#fff',[38,60,30],['média','meio','fraca'],'sem resposta','A frase sobe no final, igual voz de quem pergunta. Depois ela para e ninguém responde.','Frase que sobe e estaciona numa nota de fora do acorde (sol sustenido em lá menor), pausa, baixo curtinho feito relógio. Termina no acorde de mi, sem voltar pro lá.'],
['3-misterio','Mistério','#472a78','#fff',[42,74,32],['média','agudo','fraca'],'menor','É uma valsa meio torta. Em cima, notas agudas soltas; embaixo, o som desce a escada um degrau por vez.','Compasso 3, menor, melodia aguda com vizinhas de meio tom (si, lá sustenido, si), baixo descendo de meio em meio tom, acordes que não são da família (Cm dentro de Em), sala grande.'],
['4-aventura','Aventura','#b93d16','#fff',[86,45,85],['rápida','tudo','forte'],'menor que vira maior','A mão esquerda corre sem parar, feito galope. A melodia salta pra cima e termina vencendo.','130 a 150 de andamento, baixo em grupos de 3+3+2 com acento, saltos pra cima, melodia dobrada em oitava na segunda volta. Fecha em maior.'],
['5-tensao','Medo','#7a0f24','#fff',[40,20,82],['acelera','grave e agudo','cresce'],'que briga','No grave bate um coração. Notas vizinhas tocam juntas e brigam. Tudo sobe, vem o susto, e fica o silêncio.','Notas graves curtas em par, choque de meio tom (dó sustenido com ré), nota aguda sozinha e longe, tudo subindo com @p>f e andamento 78 > 112. Depois do susto, pausa de verdade.'],
['6-calma','Calma','#a9d3e6','#12303f',[28,56,26],['lenta','meio','fraca'],'maior','A mão esquerda balança como uma rede. Nada tem pressa e nada bate forte.','Maior com 7ª e 9ª, 60 a 76 de andamento, mão esquerda indo e voltando no mesmo desenho, melodia de passos curtos, @mp pra baixo, som abafado.'],
['7-alegria','Alegria','#f5c62e','#33230a',[82,78,65],['rápida','agudo','média'],'maior','Notas curtinhas e agudas que pulam. Quase não dá pra ouvir sem balançar o pé.','Maior, 120 a 150 de andamento, notas curtas (com \'), sem pedal, baixo e acorde alternando, desenho que sobe, som brilhante, sala pequena.'],
['8-esperanca','Esperança','#f0a08c','#3d1416',[40,55,60],['média','sobe','cresce'],'menor que vira maior','Começa baixinho e sozinha. Sobe um degrau de cada vez até ficar cheia e aberta.','Começa em menor, vazio e @p, e cresce o tempo todo: mais notas no baixo, melodia uma oitava acima, @mf>f. Fecha em maior, com oitavas nas duas mãos.']];
const bpl=(id,nome,c)=>`<button class="play" data-m="${id}" data-nome="${nome}" data-cor="${c}" aria-pressed="false" aria-label="Tocar ${nome}"><span class="pi" style="display:contents">${PL}</span></button>`;
const forte={'6-calma':'#4aa3cc','7-alegria':'#e0a800','8-esperanca':'#e2705a'};
$('#emo').innerHTML=EM.map(([id,n,c,t,m,w,ac,pq,rec],k)=>`<article class="c" data-bloco style="--c:${c};--t:${t}"><div class="cab">${bpl(id,n,forte[id]||({'1-tristeza':'#4c86cc','2-duvida':'#2c98a8','3-misterio':'#8a5fd6'}[id]||c))}<div><h3>${k+1}. ${n}</h3><p>${esc(D.m[id].t)}</p></div></div>${rolo(id)}<p>${pq}</p>
<div class="met">${['Velocidade','Altura','Força'].map((r,k)=>`<div>${r}: <b>${w[k]}</b><div><s style="left:${m[k]}%"></s></div></div>`).join('')}<div>Acorde: <b>${ac}</b></div></div>
<details><summary>Notas pra quem compõe</summary><p>${rec}</p><button class="cop" data-t="${id}">Copiar as notas</button><pre tabindex="0">${esc(D.m[id].x)}</pre></details></article>`).join('');
const BA=[['12-banda-com-metais','Banda com metais','Bateria, contrabaixo, piano, trompete e trombone.'],['13-baiao-com-flauta','Baião com flauta','Zabumba, triângulo, flauta e contrabaixo.'],['11-orquestra','Orquestra de aventura','Cordas, metais, madeiras e tambores.'],['10-violino-e-piano','Violino e piano','Só os dois, bem devagar.']];
$('#ban').innerHTML=BA.map(([id,n,x])=>`<article class="c banda" data-bloco><div class="cab">${bpl(id,n,'#ffd866')}<div><h3>${n}</h3><p>${x}</p></div></div><div>${rolob(id)}</div><details><summary>Notas pra quem compõe</summary><div class="bts"><button class="cop" data-t="${id}">Copiar as notas</button><button class="cop" data-usa="${id}">Tocar no quadro</button></div><pre tabindex="0">${esc(D.m[id].x)}</pre></details></article>`).join('');
const IN=[['cordas',[['violino','Violino','A4:1 C5:1/2 D5:1/2 E5:2'],['violinos','Violinos (muitos)','A4:1 C5:1/2 D5:1/2 E5:2'],['viola','Viola','E4:1 G4:1/2 A4:1/2 C5:2'],['violoncelo','Violoncelo','A2:1 C3:1/2 D3:1/2 E3:2'],['contrabaixo','Contrabaixo','@pizz A1:1 C2:1 D2:1 E2:1'],['harpa','Harpa','(Am)3:2~arpejo/4 (C)4:2~arpejo/4']]],
 ['sopros',[['flauta','Flauta','A5:1 C6:1/2 B5:1/2 A5:2'],['oboe','Oboé','E5:1 D5:1/2 C5:1/2 A4:2'],['clarinete','Clarinete','E4:1/2 G4:1/2 A4:1 C5:2'],['fagote','Fagote','A2:1/2\' E3:1/2\' A3:1/2\' E3:1/2\' C3:2'],['trompete','Trompete','@f C5:1/2 C5:1/2 E5:1 G5:2'],['trompa','Trompa','@f C4:1 G4:1 E4:2'],['trombone','Trombone','@f C3:1 G3:1 E3:2'],['tuba','Tuba','@f C2:1 G2:1 C2:2']]],
 ['sinos',[['sinos','Sinos','E6:1/2 G6:1/2 C7:1 G6:2'],['xilofone','Xilofone','C6:1/4 E6:1/4 G6:1/2 E6:1/4 G6:1/4 C7:1/2 G6:2'],['timpano','Tímpano','@f C3:1 G2:1 @p>ff:2 C3:2x12']]],
 ['bateria',[['rock','Rock'],['samba','Samba'],['bossa','Bossa'],['baiao','Baião'],['funk','Funk'],['jazz','Jazz'],['disco','Disco'],['valsa','Valsa']].map(([a,b])=>[a,b,null])]];
$('#ins').innerHTML=IN.map(([f,l])=>`<h3>${f==='bateria'?'Ritmos da bateria':FN[f]}</h3><div style="--f:${FC[f]}">${l.map(([i,n,x])=>`<button data-i="${i}" data-nome="${n}" data-cor="${FC[f]}" data-x="${esc(x?`andamento: 84\nsala: sala\nfinal: 2\n${i}: ${x} |`:`andamento: ${i==='jazz'?132:i==='valsa'?120:104}\ncompasso: ${i==='valsa'?3:4}\nsala: quarto\nfinal: 1.5\nbateria: ${i} x2`)}" aria-pressed="false"><i class="ic">${PL}</i>${n}</button>`).join('')}</div>`).join('');
$('#ouve .ic').innerHTML=PL;
const feitos={};let vezI=0;
const instr=async b=>{if(at&&at.b===b){parar();return}parar();liga();const id=b.dataset.i,eu=++vezI;
 try{b.setAttribute('aria-busy','true');if(!feitos[id]){const r=Leitor.ler(b.dataset.x),m=Leitor.montar(r.geral,r.partes);feitos[id]={b:await (await tk()).grava(m.toques,m.dura,-17,+r.geral.final),M:{d:m.dura,l:m.dura,n:notas(m,m.dura)}}}
  if(eu===vezI){parar();toque(fonte(feitos[id].b),feitos[id].M,b,b.dataset.nome)}}catch{$('#nota').textContent='Não consegui tocar este som'}finally{b.removeAttribute('aria-busy')}};
const M9=D.m['9-trilha-que-muda'],C9=['#1c6470','#5b36a0','#8c1530','#c2511b'],N9=['Dúvida','Mistério','Medo','Vitória'];
$('#h9').innerHTML=`<div data-bloco><div class="linha">${bpl('9-trilha-que-muda','Trilha que muda','#e2707c').replace('class="play"','class="play" style="--t:#fff;--c:#241533"')}<p>Escuta e acompanha a linha: ela mostra onde a música está.</p></div>${rolo('9-trilha-que-muda',C9)}<div class="leg" style="grid-template-columns:${M9.p.map((p,k)=>(k<3?M9.p[k+1][1]:M9.d)-p[1]+'fr').join(' ')}">${M9.p.map((p,k)=>`<div><b>${N9[k]}</b><br>${Math.round(p[1])} s</div>`).join('')}</div></div>
<details style="margin-top:20px;--t:#fff"><summary>Notas pra quem compõe</summary><p>Um tema curto (lá, dó, si, mi) aparece nas quatro partes. O que muda é velocidade, altura, força e acorde. A opção "dura" encaixa cada parte no tempo exato da cena.</p><button class="cop" data-t="9-trilha-que-muda">Copiar as notas</button><pre tabindex="0">${esc(M9.x)}</pre></details>`;
const PE=['Trilha de aventura com bateria, trompete e violinos. Começa calma e no segundo 10 explode. 30 segundos.','Baião animado com flauta, triângulo e zabumba, pra vídeo de viagem. 25 segundos.','Suspense com violoncelo grave, violinos tremendo e um susto no final. 20 segundos.','Bossa calma com piano, contrabaixo e clarinete, pra fundo de conversa. 40 segundos.','Vitória com orquestra inteira, tímpano e trompas. 15 segundos.','Violino triste com piano, de dia de chuva, e um final de esperança. 30 segundos.'];
$('#ped').innerHTML=PE.map((p,k)=>`<div><p>${p}</p><button class="cop" data-p="${k}">Usar esta ideia</button></div>`).join('');
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.m)mus(b.dataset.m,b);if(b.dataset.i)instr(b);
 if(b.dataset.tipo){troca(b.dataset.tipo);return}if(b.dataset.usa){if(at)parar();cs.value=D.m[b.dataset.usa].x;guarda();le();desce('#script');return}
 if(b.dataset.p!==undefined){des.value=PE[b.dataset.p];troca('banda');desce('#teu');return}
 const t=b.dataset.pedido!==undefined?PEDIDO(des.value.trim()):b.dataset.corrige!==undefined?lido?.corrige??null:b.dataset.t?D.m[b.dataset.t].x:null;if(t===null)return;const o=b.dataset.o??=b.textContent;
 const ok=()=>{b.textContent='Copiado';setTimeout(()=>b.textContent=o,1600)},mao=()=>{const x=document.createElement('textarea');x.value=t;x.style.cssText='position:fixed;opacity:0';document.body.append(x);x.select();let r=false;try{r=document.execCommand('copy')}catch{}x.remove();if(r)ok();else{b.textContent='Segura no texto pra copiar';setTimeout(()=>b.textContent=o,2500)}};
 if(app){app.copiar(t);ok();return}
 (navigator.clipboard?.writeText(t)??Promise.reject()).then(ok,mao)});
// ---------- cola um script e o piano toca
const PEDIDOP=q=>`Cria uma música original de piano e me entrega como um script de notas. Um aplicativo vai ler o script e tocar, então segue o formato à risca.

A música que eu quero: ${q||'tu escolhe a emoção. Uns 30 segundos.'}

Responde só com um bloco de código com o script completo, sem explicação antes nem depois e sem comentários dentro. Inventa a melodia agora, sem copiar nenhuma música que já existe.

COMO ESCREVER
titulo: nome da música
andamento: batidas por minuto (60 é lento, 90 é médio, 140 é rápido)
compasso: 4 (ou 3)
som: normal, abafado ou brilhante
sala: seco, quarto, sala, salao ou catedral (do menor eco ao maior)

[nome da parte]
direita: notas da mão direita
esquerda: notas da mão esquerda

NOTAS
- Letra e oitava: C D E F G A B. C4 é o dó do meio. # é sustenido e b é bemol: F#4, Bb3.
- Depois dos dois pontos vem a duração em batidas: C4:2, C4:1, C4:1/2. Escreve a duração em todas as notas.
- Notas juntas: [C4 E4 G4]:2
- Acorde pelo nome, com a oitava e a duração: (Am)2:4 ou (G7)2:4
- O mesmo acorde uma nota por vez, 2 por batida: (Am)2:4~arpejo/2
- Silêncio de 1 batida: -:1
- Força, antes da nota: @pp @p @mp @mf @f @ff. Fica valendo até a próxima.
- Cada compasso fecha com |

REGRAS
- Em cada parte, direita e esquerda têm o mesmo número de compassos, cada mão numa linha só.
- Com compasso 4, as durações entre duas barras somam 4. Confere a soma de cada compasso antes de responder.
- Segundos de música = total de batidas x 60 / andamento. Escolhe o número de compassos pra bater com o tempo pedido.
- Direita quase sempre entre C4 e C6. Esquerda entre C2 e B3.
- Pra soar bem: uma ideia curta de melodia que volta mudada, notas longas misturadas com curtas, força mudando entre as partes, um final que descansa.

EXEMPLO DO FORMATO (não copia a música)
\`\`\`
${EXEMPLOP}
\`\`\``;
const EXEMPLOP=`titulo: Janela com chuva
andamento: 72
compasso: 4
som: abafado
sala: salao

[começo]
direita: @p E5:1 D5:1/2 C5:1/2 A4:2 | B4:1 C5:1/2 D5:1/2 E5:2 | F5:1 E5:1/2 D5:1/2 C5:2 | B4:3 -:1 |
esquerda: @pp (Am)2:4~arpejo/2 | (Em)2:4~arpejo/2 | (F)2:4~arpejo/2 | (E7)2:4~arpejo/2 |

[final]
direita: @mp A5:1 G5:1/2 E5:1/2 F5:2 | E5:1 D5:1/2 C5:1/2 B4:2 | @p [C5 E5]:4 |
esquerda: @p (F)2:4~arpejo/2 | (E7)2:4~arpejo/2 | (Am)2:4~rolado |`;
let tipo='banda';const EXEMPLO=()=>tipo==='piano'?EXEMPLOP:/```\n([\s\S]*?)```/.exec(PB)[1].trim();
const PEDIDO=q=>tipo==='piano'?PEDIDOP(q):PB.replace(/ESCREVE AQUI .*/,()=>q||'tu escolhe o estilo, a emoção e os instrumentos. Uns 30 segundos.');
const desce=q=>$(q).scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:q==='#script'?'center':'start'});
const troca=x=>{tipo=x==='piano'?'piano':'banda';document.querySelectorAll('[data-tipo]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.tipo===tipo));guarda();verPedido()};
const notas=(m,d)=>m.toques.filter(x=>x.t<d).map(x=>[x.n,+x.t.toFixed(2),+Math.min(x.fim,x.ate,d).toFixed(2),FAM[x.i]||'piano']);
const cs=$('#script'),des=$('#desejo'),bT=$('#tocar'),bS=$('#salvar'),est=$('#estado'),LIM=navigator.deviceMemory<4?180:300,num=x=>String(x).replace('.',',');
let lido=null,som=null,vez=0,TK=null,relg;
const busca=async a=>{const r=await fetch(a);if(!r.ok)throw Error(a);return r.arrayBuffer()};
const tk=()=>TK??=(async()=>Tocador(await (await fetch('sons/sons.json')).json(),a=>busca('sons/'+a+'.opus')))().catch(e=>{TK=null;throw e});
const guarda=()=>{try{localStorage.setItem('lab-script',cs.value);localStorage.setItem('lab-desejo',des.value);localStorage.setItem('lab-tipo',tipo)}catch{}};
try{cs.value=localStorage.getItem('lab-script')||'';des.value=localStorage.getItem('lab-desejo')||'';tipo=localStorage.getItem('lab-tipo')==='piano'?'piano':'banda'}catch{}
const tempo=s=>{s=Math.round(s);return s<60?`${s} segundos`:`${Math.floor(s/60)} min${s%60?` e ${s%60} s`:''}`};
const verPedido=()=>{$('#pedido').textContent=PEDIDO(des.value.trim())};
const CONTA=['compasso','curta'];
const le=()=>{const t=cs.value;if(lido?.t===t)return lido;lido={t,ok:false};$('#rolo').innerHTML='';$('#avisos').hidden=true;$('#limpar').hidden=!t.trim();
 if(!t.trim()){est.textContent='';return lido}
 if(t.includes('COMO ESCREVER')&&t.includes('A música que eu quero:')){est.textContent='Isto é o pedido, não a resposta. Manda ele pra IA e cola aqui o que ela responder.';return lido}
 let r,m;try{r=Leitor.ler(t);m=r.partes.length?Leitor.montar(r.geral,r.partes):null}catch(e){r=null}
 if(!m||!m.toques.length){est.textContent='Não achei nenhuma nota aqui. Copia o pedido do passo 1, manda pra IA e cola a resposta inteira.';return lido}
 const dura=Math.min(LIM,m.dura),nome=r.geral.titulo||'Tua música';
 Object.assign(lido,{ok:true,m,dura,nome,g:r.geral});
 D.m.script={t:nome,d:dura,l:Math.min(dura,m.mapa[m.mapa.length-1][2]+1),p:[],n:notas(m,dura)};
 est.textContent=`${nome}: ${D.m.script.n.length} notas, ${tempo(dura)}.${m.dura>LIM?' A música é maior, mas eu toco só os primeiros ${LIM/60} minutos.':''}`;
 $('#rolo').innerHTML=rolob('script');
 const nao=r.avisos.filter(a=>!CONTA.includes(a.tipo)),con=r.avisos.filter(a=>CONTA.includes(a.tipo)),li=t.split('\n');
 lido.corrige='O aplicativo de música leu o script, mas achou estes problemas. Corrige e me manda o script completo de novo, no mesmo formato, só o bloco de código:\n'+r.avisos.map(a=>`- linha ${a.l}: ${a.msg}${li[a.l-1]?.trim()?`\n  a linha é: ${li[a.l-1].trim().slice(0,160)}`:''}`).join('\n')+'\n\nO script era:\n```\n'+t.trim()+'\n```';
 if(r.avisos.length){$('#avisos').hidden=false;$('#avt').textContent=nao.length?'O resto toca, mas isto aqui eu não entendi':'Dá pra tocar, mas a conta das batidas não fecha';
  $('#avp').textContent=nao.length?'Se quiser arrumar, copia os avisos e cola na mesma conversa com a IA.':'Se soar fora de hora, copia os avisos e cola na mesma conversa com a IA.';
  const l=[...nao,...con];$('#avl').innerHTML=l.slice(0,6).map(a=>`<li><button data-l="${+a.l}">Linha ${+a.l}</button> <span>${esc(a.msg)}</span></li>`).join('')+(l.length>6?`<li>E mais ${l.length-6}.</li>`:'')}
 return lido};
const prepara=async x=>{if(som?.t===x.t)return som.b;const eu=++vez;est.textContent='Preparando o som…';bT.setAttribute('aria-busy','true');bS.disabled=true;
 await new Promise(r=>setTimeout(r,30));
 try{const b=await (await tk()).grava(x.m.toques,x.dura,+x.g.volume,+x.g.final,()=>eu===vez,p=>{if(eu===vez)est.textContent=`Preparando o som… ${Math.round(p*100)}%`});if(eu!==vez)return null;som={t:x.t,b};est.textContent=`${x.nome}: ${D.m.script.n.length} notas, ${tempo(x.dura)}.`;return b}
 finally{if(eu===vez){bT.removeAttribute('aria-busy');bS.disabled=false}}};
const fonte=b=>{let s=null,t0=0;const a={onended:null,get currentTime(){return s?Math.max(0,ctx.currentTime-t0-(ctx.outputLatency||0)):0},pause(){if(s){s.onended=null;try{s.stop()}catch{}s=null}},
 async play(){s=ctx.createBufferSource();s.buffer=b;s.connect(ctx.destination);s.onended=()=>a.onended?.();t0=ctx.currentTime+.05;s.start(t0)}};return a};
bT.onclick=async()=>{if(at&&at.b===bT){parar();return}
 if(bT.getAttribute('aria-busy')){vez++;bT.removeAttribute('aria-busy');bS.disabled=false;est.textContent='Parei.';return}
 parar();liga();lido=null;const x=le();if(!x.t.trim()){est.textContent='Cola o script no quadro primeiro.';cs.focus();return}if(!x.ok)return;
 try{const b=await prepara(x);if(b&&cs.value===x.t){parar();toque(fonte(b),D.m.script,bT,x.nome)}}catch(e){est.textContent='Não consegui montar o som neste aparelho. Tenta uma música mais curta.'}};
bS.onclick=async()=>{const x=le();if(!x.ok){if(!x.t.trim())est.textContent='Cola o script no quadro primeiro.';return}
 try{const b=await prepara(x);if(!b)return;bS.disabled=true;est.textContent='Criando o arquivo…';const f=await (await tk()).mp3(b,await (await fetch('lame.js')).text());
  await baixa.save({filename:(x.nome.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/gi,'-').replace(/^-+|-+$/g,'').toLowerCase().slice(0,50)||'musica')+'.mp3',data:f});est.textContent='Áudio salvo. Ele fica na pasta Downloads, se tu não escolheu outra.'}
 catch(e){est.textContent=e?.code==='declined'?'O áudio não foi salvo.':'Não consegui salvar o áudio. Tenta de novo.'}
 bS.disabled=false};
// no Android o arquivo vai pela ponte em pedaços; no navegador, pelo download comum
const baixa={async save({filename,data}){if(!app){const a=document.createElement('a');a.href=URL.createObjectURL(data);a.download=filename;a.click();return}
 const u=new Uint8Array(await data.arrayBuffer());app.comeca();for(let i=0;i<u.length;i+=196608){let s='';for(let k=i;k<Math.min(u.length,i+196608);k+=8192)s+=String.fromCharCode(...u.subarray(k,Math.min(u.length,i+196608,k+8192)));app.pedaco(btoa(s))}
 const r=await new Promise(ok=>{window.salvou=ok;app.salva(filename)});if(r!=='ok')throw{code:r}}};
bS.hidden=false;
Voz.monta({$,cor,parar,liga:()=>{liga();return ctx},tk,baixa,app,NM});
if(app){$('#colar').hidden=false;$('#colar').onclick=()=>{const t=app.colar();if(!t){est.textContent='Não tem nada copiado. Copia a resposta da IA primeiro.';return}if(at?.b===bT)parar();cs.value=t;cs.dispatchEvent(new Event('input'))}}
cs.addEventListener('input',()=>{if(at?.b===bT)parar();if(bT.getAttribute('aria-busy')){vez++;bT.removeAttribute('aria-busy');bS.disabled=false}guarda();clearTimeout(relg);relg=setTimeout(le,250)});
des.addEventListener('input',()=>{guarda();verPedido()});
$('#limpar').onclick=()=>{if(at?.b===bT)parar();cs.value='';guarda();le();cs.focus()};
$('#exemplo').onclick=()=>{if(at?.b===bT)parar();cs.value=EXEMPLO();guarda();le()};
$('#ir').onclick=()=>desce('#teu');
$('#avl').onclick=e=>{const l=+e.target.dataset?.l;if(!l)return;const p=cs.value.split('\n'),i=p.slice(0,l-1).join('\n').length+(l>1);cs.focus();cs.setSelectionRange(i,i+(p[l-1]||'').length);const h=parseFloat(getComputedStyle(cs).lineHeight)||22;cs.scrollTop=Math.max(0,(l-3)*h)};
troca(tipo);
faz();le();const obs=new ResizeObserver(()=>{if(tec.clientWidth!==larg||tec.clientHeight!==alt)faz()});obs.observe(tec);
})();
