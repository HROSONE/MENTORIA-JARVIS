"""Monta a prévia do espaço: saída da Terra -> trajetória verdadeira -> chegada em Marte. uso: python3 monta_espaco.py pasta1 pasta2 pasta3 saida.mp4
Som em som_espaco.py."""
import sys, subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/sons'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from som_espaco import sonoriza
P, sai = sys.argv[1:4], sys.argv[4]; D, X = (5, 7, 4.5), .4; T1, T2 = D[0] - X, D[0] + D[1] - 2 * X; TOT = sum(D) - 2 * X; wv = os.path.splitext(sai)[0] + '_som.wav'; sonoriza(wv, TOT, T2 + .15); ent = [q for p in P for q in ('-framerate', '30', '-i', p + '/f%05d.jpg')]
f = ''.join(f'[{k}:v]setsar=1,format=yuv420p,settb=1/30[v{k}];' for k in range(3)) + f'[v0][v1]xfade=transition=fade:duration={X}:offset={T1}[a];[a][v2]xfade=transition=fade:duration={X}:offset={T2},format=yuv420p[v]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-i', wv, '-filter_complex', f, '-map', '[v]', '-map', '3:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sai], check=True); print('PRONTO', sai)
