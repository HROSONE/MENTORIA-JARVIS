// O QUADRO DAS CONTAS: cada instrumento ao lado da conta que explica o som dele. A capa do aplicativo é outra: ../capa3d.
const Capa=(()=>{
const defs=`<defs>
<linearGradient id="mad" x1="0" x2="1"><stop offset="0" stop-color="#8f3f14"/><stop offset=".45" stop-color="#d98235"/><stop offset="1" stop-color="#9a4516"/></linearGradient>
<linearGradient id="lat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9a3"/><stop offset=".45" stop-color="#e6ab33"/><stop offset="1" stop-color="#a96f13"/></linearGradient>
<linearGradient id="cas" x1="0" x2="1"><stop offset="0" stop-color="#7d1528"/><stop offset=".35" stop-color="#cf3850"/><stop offset="1" stop-color="#7a1326"/></linearGradient>
<linearGradient id="pra" x1="0" x2="1"><stop offset="0" stop-color="#f7dc8b"/><stop offset=".5" stop-color="#d79f36"/><stop offset="1" stop-color="#f2cf73"/></linearGradient></defs>`;
// violino em pé; o cavalete fica em y=128 e a pestana em y=-150 (a corda tem 278 de comprimento)
const violino=`<g>
<path d="M0-4C32-4 55 14 55 44 55 60 49 68 45 77L51 84C38 88 33 104 43 117L55 121C67 134 73 150 73 168 73 205 38 220 0 220S-73 205-73 168C-73 150-67 134-55 121L-43 117C-33 104-38 88-51 84L-45 77C-49 68-55 60-55 44-55 14-32-4 0-4Z" fill="url(#mad)" stroke="#5d260a" stroke-width="3"/>
<path d="M0 4C28 4 47 19 47 44 47 58 42 66 37 75M37 123C55 137 65 150 65 168 65 198 34 212 0 212S-65 198-65 168C-65 150-55 137-37 123M-37 75C-42 66-47 58-47 44-47 19-28 4 0 4" fill="none" stroke="#5d260a" stroke-width="1.5" opacity=".7"/>
<g fill="none" stroke="#2a1006" stroke-width="4" stroke-linecap="round"><path d="M27 98C35 92 37 103 32 113S27 134 35 129"/><path d="M-27 98C-35 92-37 103-32 113S-27 134-35 129"/></g>
<path d="M-9-150H9L13 74H-13Z" fill="#20140f"/>
<path d="M-9-150H9L7-196C6-204-6-204-7-196Z" fill="#8f3f14"/><circle cy="-206" r="13" fill="#a14b19"/><path d="M5-206a5 5 0 1 0-5 5 9 9 0 0 0 9-9" fill="none" stroke="#4b1d07" stroke-width="2.5"/>
<g stroke="#20140f" stroke-width="6" stroke-linecap="round"><path d="M-9-186H-23M-9-168H-23M9-178H23M9-160H23"/></g>
<path d="M-14 144H14L9 206H-9Z" fill="#20140f"/><path d="M-22 131C-16 122 16 122 22 131L20 134H-20Z" fill="#f0d29b"/>
<g stroke="#f6eee0" stroke-width="1.5"><path d="M-6-150L-10 148M-2-150L-3.5 148M2-150L3.5 148M6-150L10 148"/></g></g>`;
// trompete deitado, a campana aponta pra direita
const trompete=`<g fill="none" stroke-linecap="round"><g stroke="#8a5a0e" stroke-width="17"><path d="M-150 0H60M-62 0H30a26 26 0 0 1 0 52H-62a26 26 0 0 1 0-52"/></g>
<g stroke="url(#lat)" stroke-width="12"><path d="M-150 0H60" stroke="#efbd4c"/><path d="M-62 0H30a26 26 0 0 1 0 52H-62a26 26 0 0 1 0-52" stroke="#efbd4c"/></g>
<path d="M54-8C100-9 122-22 142-50 150-30 150 30 142 50 122 22 100 9 54 8Z" fill="url(#lat)" stroke="#8a5a0e" stroke-width="3"/><path d="M142-50C134-26 134 26 142 50 150 30 150-30 142-50Z" fill="#7c4f0b"/>
<path d="M-176-8L-150-5V5L-176 8Z" fill="#f4d27a" stroke="#8a5a0e" stroke-width="3" stroke-linejoin="round"/>
<g fill="url(#pra)" stroke="#8a5a0e" stroke-width="3"><rect x="-46" y="-22" width="18" height="86" rx="5"/><rect x="-23" y="-22" width="18" height="86" rx="5"/><rect x="0" y="-22" width="18" height="86" rx="5"/></g>
<g stroke="#f4d27a" stroke-width="5"><path d="M-37-24V-40M-14-24V-32M9-24V-40"/></g><g stroke="#fff6da" stroke-width="7"><path d="M-43-42H-31M-20-34H-8M3-42H15"/></g></g>`;
const caixa=`<g><path d="M-92 0V70C-92 92 92 92 92 70V0Z" fill="url(#cas)"/><path d="M-94 66C-94 92 94 92 94 66V76C94 102-94 102-94 76Z" fill="#d9dde0"/><ellipse rx="94" ry="26" fill="#d9dde0"/><ellipse rx="84" ry="20" cy="-1" fill="#f7f1e2"/><path d="M-94 0C-94 34 94 34 94 0V8C94 42-94 42-94 8Z" fill="#aeb5ba"/>
<g stroke="#eef1f2" stroke-width="5" stroke-linecap="round"><path d="M-66 26V82M-24 35V91M24 35V91M66 26V82"/></g>
<g stroke-linecap="round"><path d="M-112-66L14-8" stroke="#8a4a1b" stroke-width="10"/><path d="M-112-66L14-8" stroke="#e3a865" stroke-width="6"/><path d="M118-74L-2-4" stroke="#8a4a1b" stroke-width="10"/><path d="M118-74L-2-4" stroke="#e3a865" stroke-width="6"/><circle cx="14" cy="-8" r="6" fill="#e3a865"/><circle cx="-2" cy="-4" r="6" fill="#e3a865"/></g></g>`;
const onda=(x0,x1,y,a,l)=>{let d='';for(let x=x0;x<=x1;x+=4)d+=(d?'L':'M')+x+' '+(y-a*Math.sin((x-x0)/l*2*Math.PI)).toFixed(1);return d};
const lam=(x,y,k,c)=>`<path transform="translate(${x} ${y}) scale(${k})" d="M1-20C6-23 8-18 9-14L16 0M10-11L1 0" fill="none" stroke="${c}" stroke-width="2.6" stroke-linecap="round"/>`;
const g=(t,x,y,q)=>`<g transform="translate(${x} ${y}) ${q||''}">${t}</g>`;
// a conta de cada um, conferida: corda 3/4 = quarta, 2/3 = quinta, 1/2 = oitava; 343/440 = 0,78 m; 60/104 = 0,577 s
const marca=(f,t,s)=>{const y=128-278*f;return`<path d="M-14 ${y}H-94" stroke-width="2" stroke-dasharray="5 5"/><text x="-100" y="${y+9}" text-anchor="end" stroke="none">${t} <tspan font-weight="700" fill="#ffd866">${s}</tspan></text>`};
const cena=`<svg id="capa" viewBox="0 0 720 560" role="img" aria-label="Quadro de laboratório com um violino, um trompete e uma caixa de bateria, cada um com a conta que explica o seu som">${defs}
<g font-family="Kalam,cursive" fill="#f3ead2" stroke-linecap="round" stroke-linejoin="round">
<text x="338" y="66" font-size="40" font-weight="700">f = 440 · 2<tspan dy="-18" font-size="24">(n − 69) ÷ 12</tspan></text>
<path d="M338 86C430 80 560 94 690 84" fill="none" stroke="#ffd866" stroke-width="4"/>
<g transform="translate(232 250) scale(1.13)"><g fill="none" stroke="#f3ead2" stroke-width="3" font-size="25"><path d="M-86 -150V128M-95-150H-77M-95 128H-77"/><g fill="#f3ead2">${marca(1,'1','Lá')}${marca(.75,'¾','Ré')}${marca(2/3,'⅔','Mi')}${marca(.5,'½','Lá')}</g></g>${violino}</g>
${g(trompete,474,190,'scale(.92)')}
<g fill="none" stroke="#8fd6c4" stroke-width="5"><path d="${onda(622,714,190,30,46)}"/></g><g fill="none" stroke="#f3ead2" stroke-width="3"><path d="M622 240H668M622 232V248M668 232V248"/></g>${lam(637,274,1,"#f3ead2")}
${lam(372,302,1,"#f3ead2")}<text x="398" y="302" font-size="27">= 343 ÷ 440 = <tspan font-weight="700" fill="#ffd866">0,78 m</tspan></text>
${g(caixa,512,424,'scale(.92)')}
<text x="372" y="548" font-size="27">60 ÷ 104 = <tspan font-weight="700" fill="#ffd866">0,577 s</tspan></text>
<g fill="none" stroke="#f3ead2" stroke-width="3">${[0,1,2,3].map(i=>`<circle cx="${614+i*27}" cy="539" r="8" ${i%2?'':'fill="#f3ead2"'}/>`).join('')}</g>
</g></svg>`;
return{cena,violino,trompete,caixa,defs}})();
if(typeof module!=='undefined')module.exports=Capa;
