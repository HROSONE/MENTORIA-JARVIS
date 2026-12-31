// A partir de capa3d/capa3d.png (o desenho com fundo transparente), grava em PASTA:
// frente.png (432, a frente do ícone), capa.png (1024, a capa inteira) e capa3d.webp (a capa da entrada do aplicativo)
const{chromium}=require('playwright'),fs=require('fs'),S=process.argv[2],u='data:image/png;base64,'+fs.readFileSync(__dirname+'/capa3d/capa3d.png').toString('base64');(async()=>{
const b=await chromium.launch(),g=await b.newPage(),fundo='background:radial-gradient(circle at 50% 38%,#2c8a6c,#12382f 62%)';
const f=async(html,t,arq,o)=>{await g.setViewportSize({width:t,height:t});await g.setContent('<style>body{margin:0;line-height:0;overflow:hidden}</style>'+html);await g.waitForTimeout(300);await g.screenshot({path:S+'/'+arq,...o})};
await f(`<img src="${u}" width=432>`,432,'frente.png',{omitBackground:true});
await f(`<div style="width:1024px;height:1024px;${fundo}"><img src="${u}" style="width:1536px;margin:-256px"></div>`,1024,'capa.png');
const w=await g.evaluate(async u=>{const i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas'),k=i.width;c.width=1000;c.height=861;c.getContext('2d').drawImage(i,k*.14,k*.2,k*.72,k*.62,0,0,1000,861);return c.toDataURL('image/webp',.86)},u);
fs.writeFileSync(S+'/capa3d.webp',Buffer.from(w.split(',')[1],'base64'));await b.close()})();
