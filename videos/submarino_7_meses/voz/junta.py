# junta os blocos da narração, encurta pausas e grava voz.wav + palavras.json + tempos por fala
import sys,json,re,difflib,subprocess,unicodedata,wave,numpy as np
D='/tmp/claude-0/s/667494073717/scratchpad/eleven/'; V='/home/user/MENTORIA-JARVIS/videos/submarino_7_meses/'
F=json.load(open(V+'falas.json')); B=json.load(open(D+'blocos.json')); SR=48000
src=open(D+'../tts/monta_voz.py').read(); ns={'re':re,'unicodedata':unicodedata}; exec(src[src.index('def n(t)'):src.index("if '--so-junta'")],ns); n=ns['n']
DENTRO,ENTRE,PARTE=.24,.30,.55     # silêncio máximo: no meio da fala, entre falas, troca de parte
out=[np.zeros(int(.05*SR),np.float32)]; T=.05; P=[]; L=[]
for k,b in enumerate(B):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+f'nar/b{k}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    x*=.072/np.sqrt((x[np.abs(x)>.01]**2).mean()); W=json.load(open(D+f'nar/b{k}.json'))
    # palavra do roteiro -> palavra ouvida
    R=[(w,i) for i in b for w in n(F[i]['fala'])]; O=[(w,j) for j,z in enumerate(W) for w in n(z[0])]
    ini={}
    for t,p,q,u,v in difflib.SequenceMatcher(None,[r[0] for r in R],[o[0] for o in O],autojunk=False).get_opcodes():
        for d in range(q-p):
            i=R[p+d][1]; j=O[min(u+d,len(O)-1)][1]; ini.setdefault(i,j)
    ini_t={W[j][1]:i for i,j in ini.items()}
    q=int(.01*SR); e=np.sqrt((x[:len(x)//q*q].reshape(-1,q)**2).mean(1)); e=np.convolve(e,np.ones(3)/3,'same'); s=e<.0045
    keep=np.ones(len(x),bool); j=0
    while j<len(s):
        if s[j]:
            a=j
            while j<len(s) and s[j]: j+=1
            dur=(j-a)*.01; t=j*.01; lim=DENTRO
            f=[i for z,i in ini_t.items() if abs(z-t)<.16]
            if f: lim=max(ENTRE,min(.5,F[f[0]]['antes'])) if F[f[0]]['parte']==F[f[0]-1]['parte'] else PARTE
            if a==0: lim=.02
            if j==len(s): lim=.10
            if dur>lim:                       # guarda 45% no fim da palavra e o resto antes da próxima
                a1=a+int(lim*.45/.01); b1=j-int(lim*.55/.01); keep[a1*q:b1*q]=False
        else: j+=1
    # emendas suaves
    c=np.where(np.diff(keep.astype(int))==-1)[0]; y=x.copy(); f=int(.004*SR)
    for z in c: y[z-f:z+1]*=np.linspace(1,0,f+1)
    for z in np.where(np.diff(keep.astype(int))==1)[0]: y[z+1:z+1+f]*=np.linspace(0,1,f)
    m=np.cumsum(keep)/SR; y=y[keep]
    if k: g=(PARTE if F[b[0]]['parte']!=F[b[0]-1]['parte'] else ENTRE)-.12; out.append(np.zeros(int(g*SR),np.float32)); T+=int(g*SR)/SR
    tt=lambda t: round(T+float(m[min(len(m)-1,int(t*SR))]),3)
    w0=len(P); P+=[(w,tt(a),tt(z)) for w,a,z in W]
    for i in b: L.append((i,P[w0+ini[i]][1]))
    out.append(y); T+=len(y)/SR
x=np.concatenate(out); x=np.tanh(x*1.1)
w=wave.open(D+'voz.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767*.97).astype('<i2').tobytes()); w.close()
L=[(i,round(a,3),round(L[k+1][1] if k+1<len(L) else len(x)/SR,3)) for k,(i,a) in enumerate(L)]
json.dump({'dur':round(len(x)/SR,3),'P':P,'L':L},open(V+'palavras.json','w'),ensure_ascii=False)
bad=[l for l in L if l[2]-l[1]<.4]; print('TOTAL',round(len(x)/SR,1),'s =',f'{int(len(x)/SR//60)}:{len(x)/SR%60:04.1f}','falas',len(L),'curtas demais',bad)
