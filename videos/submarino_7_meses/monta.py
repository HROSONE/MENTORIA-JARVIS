#!/usr/bin/env python3
"""Junta os quadros dos planos (linha.json) e o som num MP4: monta.py pasta_dos_quadros som.wav saida.mp4 [ultimo_plano] [crf]. Confere se falta quadro."""
import sys, os, json, subprocess, tempfile
P, som, sai = sys.argv[1:4]; ult = sys.argv[4] if len(sys.argv) > 4 else None; crf = sys.argv[5] if len(sys.argv) > 5 else '17'; L = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/linha.json'))['cenas']; Q = []; falta = []
for c in L:
    for i in range(c['nq']): f = f"{P}/{c['n']}/f{i:05d}.jpg"; Q.append(f); os.path.exists(f) or falta.append((c['n'], i))
    if c['n'] == ult: break
if falta: sys.exit(f'faltam {len(falta)} quadros: {falta[:8]}')
t = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False); t.write('ffconcat version 1.0\n' + ''.join(f"file '{f}'\nduration {1/24:.8f}\n" for f in Q)); t.close(); D = len(Q) / 24
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-r', '24', '-i', t.name, '-i', som, '-t', f'{D:.4f}', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-r', '24', '-c:v', 'libx264', '-preset', 'faster', '-crf', crf, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', sai], check=True); os.unlink(t.name)
print('ok', sai, len(Q), 'quadros', f'{D:.2f} s', f'{os.path.getsize(sai) / 1e6:.1f} MB')
