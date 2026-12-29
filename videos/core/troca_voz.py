"""TROCA DE NARRAÇÃO SEM RENDERIZAR: o vídeo pronto (com legenda) acelera ou freia aos poucos para cada palavra cair na voz nova. Leva menos de 1 minuto.
uso: troca_voz.py linha_antiga.json linha_nova.json pronto.mp4 som_novo.wav saida.mp4      (vídeo 1080x1920 a 30; saída 1440x2560 a 60)"""
import json,subprocess,sys,numpy as np
A,B=(json.load(open(f)) for f in sys.argv[1:3]); VID,SOM,SAI=sys.argv[3:6]; ca,cb=A['cenas'],B['cenas']; fps=60
mapa=np.zeros(B['total']*2); pior=0
for c in cb:
    a,b=ca[c],cb[c]; an=[(0,0),(b['n'],a['n'])]; W=[(y[1],x[1],y[0]) for x,y in zip(a['w'],b['w'])]
    f=lambda t: np.interp(t,*zip(*sorted(an)))
    while True:
        e=[abs(np.interp(o,[p[1] for p in sorted(an)],[p[0] for p in sorted(an)])-n) for n,o,_ in W]; k=int(np.argmax(e))
        if e[k]<=2 or len(an)>5: break
        an.append(W[k][:2])
    pior=max(pior,max(e)); X=np.arange(b['n']*2)/2; Y=f(X); k=np.hanning(13); k/=k.sum(); d=Y-X*a['n']/b['n']; d=np.convolve(np.pad(d,6),k,'valid'); Y=np.maximum.accumulate(d+X*a['n']/b['n']); mapa[b['q0']*2:(b['q0']+b['n'])*2]=a['q0']+np.clip(Y,0,a['n']-1)
    print(c,'velocidade média %.2fx'%(a['n']/b['n']),'máx %.2fx'%(np.diff(Y).max()*2))
print('maior atraso de palavra: %.0f ms'%(pior/30*1000)); idx=np.floor(mapa+1e-6).astype(int)
W_,H_=1080,1920; L=subprocess.Popen(['ffmpeg','-v','error','-i',VID,'-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=subprocess.PIPE)
E=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{W_}x{H_}','-r','60','-i','-','-i',SOM,'-vf','scale=1440:2560:flags=lanczos,setsar=1','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',SAI],stdin=subprocess.PIPE)
n=W_*H_*3//2; at=-1; q=b''
for i in idx:
    while at<i: q=L.stdout.read(n); at+=1
    E.stdin.write(q)
E.stdin.close(); L.kill(); assert E.wait()==0; print('PRONTO',len(idx),'quadros a 60')
