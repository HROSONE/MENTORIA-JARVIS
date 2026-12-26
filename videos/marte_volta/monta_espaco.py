"""Monta a prévia do espaço: saída da Terra -> trajetória verdadeira -> chegada em Marte. uso: python3 monta_espaco.py pasta1 pasta2 pasta3 saida.mp4
No espaço não há som: o que se ouve é o de dentro da nave (motor abafado pelo casco, zumbido dos aparelhos), com gravações reais."""
import sys, subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/sons'); from mesa import Mesa
P, sai = sys.argv[1:4], sys.argv[4]; D, X = (5, 7, 4.5), .4; T1, T2 = D[0] - X, D[0] + D[1] - 2 * X; TOT = sum(D) - 2 * X; m = Mesa(TOT)
m.por('2120', 0, db=-14, vel=.5, lp=900, ate=TOT, ataque=.5, soltura=.8, laco=True)                                   # zumbido da nave
m.por('0146', 2.45, db=6, ini=8, vel=.5, lp=260, ate=6.4, ataque=.25, soltura=1.6); m.por('0146', 2.45, db=-10, ini=8, vel=.8, lp=1100, hp=200, ate=5.4, ataque=.12, soltura=1.0)   # motores ligam, ouvidos pelo casco
m.por('0147', T1 + .3, db=-13, ini=3, vel=.6, lp=700, ate=T2 + .6, ataque=1.4, soltura=1.2); m.por('0146', T2 - .5, db=-7, ini=20, vel=.4, lp=180, ate=TOT, ataque=1.2, soltura=1.0)
wv = os.path.splitext(sai)[0] + '_som.wav'; m.finalizar(wv, media=-22); ent = [q for p in P for q in ('-framerate', '30', '-i', p + '/f%05d.jpg')]
f = ''.join(f'[{k}:v]setsar=1,format=yuv420p,settb=1/30[v{k}];' for k in range(3)) + f'[v0][v1]xfade=transition=fade:duration={X}:offset={T1}[a];[a][v2]xfade=transition=fade:duration={X}:offset={T2},format=yuv420p[v]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-i', wv, '-filter_complex', f, '-map', '[v]', '-map', '3:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sai], check=True); print('PRONTO', sai)
