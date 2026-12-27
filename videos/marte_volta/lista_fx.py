"""Vídeo para o dono julgar os efeitos um por um: cada efeito sozinho, numerado, em cima do pedaço da cena onde entra. uso: python3 lista_fx.py cena.mp4 pasta saida.mp4"""
import sys, os, glob, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
import som_espaco as E; from som_espaco import Mesa, filtro, SR
NOME = dict(space_ship_hum='Zumbido da nave', cinematic_tunnel_reverb_woosh='Whoosh grave com eco', futuristic_sweep_pass_by='Varrida futurista passando', futuristic_machine_starting='Máquina armando', movie_trailer_epic_impact='Impacto de trailer (motor liga)', space_rocket_full_power_turbine='Turbina de foguete', space_shuttle_rocket_ignition_start='Ignição do ônibus espacial', fast_rocket_whoosh='Whoosh de foguete rápido', spaceship_engine_whoosh_working='Motor da nave viajando', futuristic_zoom_move='Zoom futurista', high_tech_bleep='Bipes', slow_sweeping_swoosh='Swoosh lento', cinematic_drama_riser='Tensão subindo', big_cinematic_impact='Impacto grande (Marte)', cinematic_whoosh_deep_impact='Whoosh com impacto (Marte)', space_rocket_passing_by='Foguete passando', cinematic_whoosh_fast_transition='Whoosh rápido de transição', meteor_whoosh='Whoosh de meteoro', rocket_ignition_flames='Fogo do foguete')
cena, pasta, sai = sys.argv[1:4]; ev = []; por = Mesa.por
class Pega(Mesa):
    def por(s, som, t, db=0, **k): ev.append((som, t, db, k))
class Cala(Pega): pass
E.efeitos.__globals__['filtro'] = lambda a, **k: a; p = Pega(15.7); E.efeitos(p); E.efeitos.__globals__['filtro'] = filtro
g = {}
for som, t, db, k in ev: g.setdefault(os.path.basename(som)[:-4], []).append((som, t, db, k))
ordem = sorted(g, key=lambda n: g[n][0][1]); FT = glob.glob(E.AQ + '/../biblioteca3d/fontes/*swald*')[0]; tarefas = []
for i, n in enumerate(ordem, 1):
    m = Mesa(15.7); us = g[n] if n == 'high_tech_bleep' else g[n][:1]
    for som, t, db, k in us: por(m, som, t, db, **k)
    a = m.mix; a = filtro(a, hp=38) * .62 + filtro(a, hp=420, lp=9000) * 2.1; q = 2400; e = np.sqrt((a[:len(a) // q * q].reshape(-1, q, 2) ** 2).mean((1, 2))); on = np.where(e > e.max() * .03)[0]
    ini = max(0, on[0] * .05 - .25); fim = min(15.65, on[-1] * .05 + .3); fim = min(fim, ini + 4.5); s = a[int(ini * SR):int(fim * SR)]; s = s * min(.8 / abs(s).max(), .11 / np.sqrt((s ** 2).mean())); f = int(.12 * SR); s[-f:] *= np.linspace(1, 0, f)[:, None]
    w = f'{pasta}/{i:02d}.f32'; s.astype(np.float32).tofile(w); T = ' e '.join(f'{x[1] + .3:.0f}s' if 0 else f'{x[1]:.1f}s'.replace('.', ',') for x in (us[:1] if n == 'high_tech_bleep' else g[n]))
    print(i, NOME[n], '| entra em', T, '| dura', round(fim - ini, 1), flush=True); tarefas.append((i, NOME[n], T, ini, fim, w))
def faz(x):
    i, nome, T, ini, fim, w = x; d = fim - ini; z = f"drawtext=fontfile={FT}:"
    vf = f"scale=1280:720,drawbox=x=0:y=ih-128:w=iw:h=128:color=black@0.62:t=fill,{z}text='{i}':x=40:y=h-116:fontsize=92:fontcolor=white,{z}text='{nome}':x=170:y=h-112:fontsize=42:fontcolor=0xBFE3FF,{z}text='entra em {T} da cena':x=170:y=h-54:fontsize=28:fontcolor=0xDDDDDD,tpad=stop_mode=clone:stop_duration=0.5"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ini:.3f}', '-t', f'{d:.3f}', '-i', cena, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', w, '-map', '0:v', '-map', '1:a', '-vf', vf, '-af', 'apad', '-t', f'{d + .5:.3f}', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', f'{pasta}/{i:02d}.mp4'], check=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(faz, tarefas))
open(f'{pasta}/l.txt', 'w').write(''.join(f"file '{pasta}/{x[0]:02d}.mp4'\n" for x in tarefas)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{pasta}/l.txt', '-c', 'copy', '-movflags', '+faststart', sai], check=True)
