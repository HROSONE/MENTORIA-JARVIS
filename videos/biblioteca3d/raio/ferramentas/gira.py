# fila única do filme: lê $S/lista.txt (cena:quadros por linha, pode crescer enquanto roda), prepara a próxima cena enquanto a atual desenha, pula o que já está pronto.
import os,subprocess,threading,time,queue,sys
S='/tmp/claude-0/s/667494073717/scratchpad'; P='/home/user/MENTORIA-JARVIS/videos/sete_dias_sem_dormir'; BL=S+'/bl/blender-4.2.3-linux-x64/blender'; LOG=open(S+'/gira.log','a',buffering=1); say=lambda *a: print(time.strftime('%H:%M:%S'),*a,file=LOG)
feitas=set(); prontas=queue.Queue(maxsize=1); vagas=queue.Queue(); [vagas.put(f'{S}/trad/g{k}') for k in (0,1)]
def conta(c): d=f'{S}/filme/{c}'; return len([x for x in os.listdir(d) if x.startswith('f') and 'tmp' not in x]) if os.path.isdir(d) else 0
def proxima():
    for l in open(S+'/lista.txt').read().split():
        c,n=l.split(':'); n=int(n)
        if l not in feitas and conta(c)<n: return l,c,n
def prepara():
    while True:
        x=proxima()
        if not x: time.sleep(5); continue
        l,c,n=x; feitas.add(l); d=vagas.get(); t=time.time(); say('prepara',c)
        r=subprocess.run([BL,'-b','--python',P+'/blender/leva.py','--',c,d,'0',str(n-1)],cwd=P,env={**os.environ,'CACHE':S+'/quarto/cache'},capture_output=True,text=True); q=[x for x in r.stdout.split('\n') if x.startswith('QUADROS')]
        if not q: say('ERRO ao montar',c,(r.stdout+r.stderr)[-900:]); vagas.put(d); continue
        r=subprocess.run(['python3','../biblioteca3d/raio/prepara.py',d],cwd=P,capture_output=True,text=True)
        if 'PRONTO' not in r.stdout: say('ERRO prepara',c,(r.stdout+r.stderr)[-600:]); vagas.put(d); continue
        say('montada',c,round(time.time()-t),'s'); prontas.put((c,n,d))
threading.Thread(target=prepara,daemon=True).start()
while True:
    c,n,d=prontas.get(); t=time.time(); o=f'{S}/filme/{c}'; os.makedirs(o,exist_ok=True); r=subprocess.run(['./raio3',d,o,'0',str(n-1),'1280','720','1'],cwd=S+'/hib',env={**os.environ,'MF':'3'},capture_output=True,text=True); say('DESENHADA' if conta(c)>=n else 'ERRO desenho',c,conta(c),'quadros',round(time.time()-t),'s',r.stderr[-300:]); vagas.put(d)
