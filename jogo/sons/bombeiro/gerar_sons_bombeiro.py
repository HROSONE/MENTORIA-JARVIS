"""Sons da fase do Bombeiro (jogo/sons/bombeiro), feitos de gravações reais da BigSoundBank (licença livre, ver LISTA.md da biblioteca).
Uso:  python3 gerar_sons_bombeiro.py   (baixa os originais para ./raw e escreve os .ogg nesta pasta)
  fogo_laco          1341 Gasoline fire + 3322 Fire foley (laço de 15,5 s)
  agua_jato_laco     0204 Water flow 1 + 0703 Agricultural automatic watering (laço de 8 s)
  co2_laco           0227 Hiss of steam train 1 (chiado sob pressão, laço curto)
  vapor              0202 Water that burns (um chiado de água no fogo)
  faisca1, faisca2   0134 Electric shock (os dois estalos mais fortes)
  transformador_laco 0064 Electric transformer 1 (zumbido)
  estouro_eletrico   0086 Electric transformer 2
  alarme             0268 Fire alarm communities 1 (toque do chamado)
"""
import os, subprocess, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(AQUI, 'raw'), exist_ok=True)
for i in ['3322', '1341', '0703', '0204', '0227', '0202', '0134', '0064', '0086', '0268']:
    d = os.path.join(AQUI, 'raw', i + '.ogg')
    if not os.path.exists(d): urllib.request.urlretrieve(f'https://bigsoundbank.com/UPLOAD/ogg/{i}.ogg', d)
os.chdir(AQUI)
import numpy as np
SR=32000
def ler(f, a=0, d=None):
    cmd=['ffmpeg','-v','error','-ss',str(a)]+(['-t',str(d)] if d else [])+['-i','raw/'+f,'-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).copy()
def laco(x, xf=1.0):
    n=int(xf*SR); a=x[:n]; b=x[-n:]; t=np.linspace(0,1,n)
    meio=x[n:-n]; cauda=b*np.cos(t*np.pi/2)+a*np.sin(t*np.pi/2)
    return np.concatenate([meio,cauda])
def norm(x, pico=-3):
    return x/ (np.abs(x).max()+1e-9) * 10**(pico/20)
def fade(x, i=0.01, o=0.05):
    n1=int(i*SR); n2=int(o*SR); x=x.copy(); x[:n1]*=np.linspace(0,1,n1); x[-n2:]*=np.linspace(1,0,n2); return x
def salvar(nome, x):
    p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libvorbis','-q:a','3',nome+'.ogg'],input=x.astype(np.float32).tobytes())
    print(nome, round(len(x)/SR,2),'s')
# fogo: gasolina constante + estalos do fogo
f1=ler('1341.ogg',3,17); f2=ler('3322.ogg',0,17)
n=min(len(f1),len(f2)); f=norm(f1[:n])*0.8+norm(f2[:n])*0.6
salvar('fogo_laco', norm(laco(f,1.5),-4))
# jato d'água: fluxo forte + um pouco de chuveiro/irrigação
j1=ler('0204.ogg',1,9); j2=ler('0703.ogg',2,9); n=min(len(j1),len(j2))
j=norm(j1[:n])*0.85+norm(j2[:n])*0.35
salvar('agua_jato_laco', norm(laco(j,1.0),-4))
# CO2: chiado de vapor sob pressão, laço curto
c=ler('0227.ogg',0.05,2.2); salvar('co2_laco', norm(laco(c,0.6),-5))
# vapor: água chiando no fogo (um estouro)
v=ler('0202.ogg',0,2.6); salvar('vapor', norm(fade(v,0.005,0.4),-6))
# faíscas elétricas: dois estalos curtos
e=ler('0134.ogg',0,30.5)
env=np.array([np.sqrt((e[i:i+SR//20]**2).mean()) for i in range(0,len(e)-SR//20,SR//40)])
picos=[i for i in range(1,len(env)-1) if env[i]>env[i-1] and env[i]>=env[i+1] and env[i]>0.02]
picos=sorted(picos,key=lambda i:-env[i])[:6]; picos.sort()
print('picos', [round(p*0.025,2) for p in picos])
for k,p in enumerate(picos[:2]):
    a=max(0,int(p*SR/40)-int(0.03*SR)); salvar(f'faisca{k+1}', norm(fade(e[a:a+int(0.55*SR)],0.003,0.2),-3))
# zumbido do transformador
h=ler('0064.ogg',0.5,5); salvar('transformador_laco', norm(laco(h,0.8),-8))
# estouro elétrico (água no fogo elétrico)
z=ler('0086.ogg',0,2.5); salvar('estouro_eletrico', norm(fade(z,0.003,0.5),-3))
# alarme do quartel (chamada)
a=ler('0268.ogg',0,1.95); salvar('alarme', norm(fade(a,0.005,0.15),-4))
