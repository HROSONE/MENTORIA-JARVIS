import ES from 'espeak-ng';import fs from 'fs';
const D='pv/lib/python3.13/site-packages/piper_tts/espeak-ng-data/',P='/n/espeak-ng-data';
const arq=['phontab','phonindex','phondata','intonations','pt_dict','lang/roa/pt-BR','lang/roa/pt'];
export async function cru(t){let er='';const e=await ES({arguments:['--path=/n','--phonout','g','-q','-b','1','--ipa','-v','pt-br',t],print(x){er+=x},printErr(x){er+=x},
 preRun:[m=>{const F=m.FS;
  const mk=p=>{let a='';for(const x of p.split('/').filter(Boolean)){a+='/'+x;try{F.mkdir(a)}catch{}}};mk(P+'/lang/roa');for(const a of arq)F.writeFile(P+'/'+a,fs.readFileSync(D+a));}]});
 try{return e.FS.readFile('g',{encoding:'utf8'}).trim().replace(/\n/g,' ')}catch{return 'ERRO '+er}}
