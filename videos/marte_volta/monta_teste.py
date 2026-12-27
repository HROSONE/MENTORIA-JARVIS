"""Monta o teste de 10 s: pouso real (NASA/JPL-Caltech) -> Henrizinho andando na foto real -> rosto no capacete. uso: python3 monta_teste.py pouso.mp4 vento.mp4 pastaA pastaB saida.mp4"""
import sys, subprocess, numpy as np, wave, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/sons'); from mesa import Mesa
pouso, vento, A, B, sai = sys.argv[1:]; C = "crop={}:{}:{}:{},scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv444p"
Z = "zoompan=z='1+{z}*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30,setsar=1"
R = [(159.6, 1.1, (2200, 1238, 874, 300), 'eq=saturation=1.12:contrast=1.08', .06), (175.4, 1.1, (1370, 770, 292, 1210), 'eq=saturation=.82:contrast=.93:brightness=-.02:gamma_r=1.03:gamma_b=.94', .05), (181.2, 1.2, (1744, 981, 1856, 480), 'eq=saturation=1.15:contrast=1.02:brightness=.02', .05)]
ent, f = [], []
for k, (t, d, c, e, z) in enumerate(R): ent += ['-ss', str(t), '-t', str(d + .2), '-i', pouso]; f.append(f"[{k}:v]{C.format(*c)},{e},{Z.format(z=z, n=int(d*30))},trim=0:{d},setpts=PTS-STARTPTS[r{k}]")
ent += ['-framerate', '30', '-i', A + '/f%05d.jpg', '-framerate', '30', '-i', B + '/f%05d.jpg']
f += ["[r0][r1][r2]concat=n=3:v=1[r]", "[r]format=yuv420p,settb=1/30[rr]", "[3:v]setsar=1,format=yuv420p,settb=1/30[a]", "[4:v]setsar=1,format=yuv420p,settb=1/30[b]", "[rr][a]xfade=transition=fade:duration=0.6:offset=2.8[x]", "[x][b]concat=n=2:v=1,format=yuv420p[v]"]
TOT, A0, B0 = 3.4 - .6 + 3.8 + 3.4, 2.8, 6.6; vz = os.path.splitext(sai)[0] + '_vento.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vento, '-ar', '48000', vz], check=True)
m = Mesa(TOT); m.por('0146', 0, db=11, ini=8, ate=3.5, lp=900, soltura=1.0, vel=.6); m.por('0146', 0, db=6, ini=20, ate=3.3, lp=3500, hp=300, soltura=.9)       # motores do pouso
m.por(vz, 2.6, db=-3, ini=5, ate=TOT, soltura=.8); m.por('0147', 2.6, db=-24, ini=3, ate=TOT, lp=1800, ataque=1.0, soltura=.8)                                               # vento REAL de Marte (graves) + sopro leve
for k, t in enumerate((.02, .58, 1.32, 1.98, 2.72, 3.38)): m.por('3216', A0 + t, db=-14 - (k == 0) * 8, ini=1.0 + k * .62, ate=A0 + t + .42, lp=1500, ataque=.02, soltura=.2)    # passos ouvidos por dentro do traje
m.por('2195', A0 + .4, db=-15, ini=4, ate=TOT, lp=2400, ataque=.6, soltura=.6)                                                                                              # respiração no capacete
wv = os.path.splitext(sai)[0] + '_som.wav'; m.finalizar(wv, media=-19)
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-i', wv, '-filter_complex', ';'.join(f), '-map', '[v]', '-map', '5:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sai], check=True); print('PRONTO', sai)
