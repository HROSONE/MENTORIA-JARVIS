#!/usr/bin/env python3
# Material REAL (NASA) → quadros a 24 qps em midia/f/<nome>/ e fotos em midia/foto/. Uso: python3 material.py <pasta com os downloads>
import os, sys, subprocess, concurrent.futures as cf
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None; N = sys.argv[1]; A = os.path.dirname(os.path.abspath(__file__)); F = A + '/midia/f/'; P = A + '/midia/foto/'; os.makedirs(F, exist_ok=True); os.makedirs(P, exist_ok=True)
# nome: (arquivo, início, duração, recorte 'w:h:x:y' ou None)
V = {'base': ('v/lan2.mp4', 13.0, 5.4, None), 'sobe': ('v/lan2.mp4', 23.2, 2.6, None), 'fogo': ('v/lan2.mp4', 43.6, 2.2, None), 'edl_capsula': ('v/edl.mp4', 34.5, 7.0, None), 'edl_fogo': ('v/edl.mp4', 50.2, 4.6, None), 'edl_paraq': ('v/edl.mp4', 68.5, 6.5, None), 'edl_cai': ('v/edl.mp4', 76.0, 9.0, None), 'edl_motor': ('v/edl.mp4', 117.6, 5.0, None), 'edl_poeira': ('v/edl.mp4', 124.8, 8.0, None), 'edl_longe': ('v/edl.mp4', 147, 6, None),
     'real_chao': ('pouso.mp4', 128, 6.0, '2262:1272:845:200'), 'real_perto': ('pouso.mp4', 166, 5.0, '2262:1272:845:200'), 'real_cabo': ('pouso.mp4', 176.4, 6.0, '1392:783:275:2230'), 'real_paraq': ('pouso.mp4', 13.0, 7.0, '1900:1069:1930:560'), 'esteira': ('v/est.mp4', 119.0, 5.6, None), 'esteira2': ('v/est.mp4', 66.2, 4.4, None)}
def vid(n):
    f, a, d, c = V[n]; o = F + n; os.makedirs(o, exist_ok=True); vf = (f'crop={c},' if c else '') + 'fps=24,scale=1920:1080:flags=lanczos' + (',unsharp=5:5:.5' if c else ''); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-i', N + '/' + f, '-t', str(d), '-vf', vf, '-q:v', '3', '-start_number', '0', o + '/f%05d.jpg'], check=True); return n, len(os.listdir(o))
# nome: (arquivo, recorte em fração x0,y0,x1,y1, largura máxima)
FT = {'curiosity': ('img/PIA22486.jpg', (0, 0, 1, 1), 5200), 'selfie1': ('v/PIA16239.jpg', (0, 0, 1, .62), 4200), 'selfie2': ('v/PIA22960.jpg', (0, 0, 1, 1), 5000), 'selfie3': ('v/PIA24173.jpg', (0, 0, 1, .75), 5000), 'postal': ('img/PIA26680.jpg', (0, 0, 1, 1), 3840), 'encosta': ('img/PIA26013.jpg', (0, 0, 1, 1), 5000), 'rastro': ('img/PIA26474.jpg', (0.10, 0, .88, 1), 4200), 'azul': ('v/PIA19400.jpg', (0, 0, 1, 1), 2688), 'terra_ceu': ('v/PIA17936.jpg', (0, 0, 1, 1), 3200), 'roda': ('v/PIA21486.jpg', (0, 0, 1, 1), 2892), 'noite': ('v/PIA26695.png', (0, 0, .82, 1), 2200), 'samfoto': ('v/PIA13792.jpg', (0, 0, 1, 1), 1920), 'mir': ('v/STS063-711-080.jpg', (0, 0, 1, 1), 4037), 'gemeas1': ('v/esc0016.jpg', (0, 0, 1, 1), 1920), 'gemeas2': ('v/esc0030.jpg', (0, 0, 1, 1), 1920), 'ng1': ('v/ng0001.jpg', (0, 0, 1, 1), 1920), 'ng2': ('v/ng0004.jpg', (0, 0, 1, 1), 1920), 'guindaste': ('v/PIA14839.jpg', (0, 0, 1, 1), 2500), 'deserto': ('img/PIA24663.jpg', (.30, .06, .66, .82), 5200), 'duna': ('img/PIA20284.jpg', (.0, .02, .36, .75), 5000), 'morro': ('img/PIA26367.jpg', (.05, .10, .95, .80), 3200), 'comida': ('v/comida.jpg', (0, 0, 1, 1), 4000)}
def foto(n):
    f, (a, b, c, d), w = FT[n]
    if not os.path.exists(N + '/' + f): return n, 'FALTA'
    i = Image.open(N + '/' + f); W, H = i.size; i = i.convert('RGB').crop((int(a * W), int(b * H), int(c * W), int(d * H))); 
    if i.width != w: i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)
    i.save(P + n + '.jpg', quality=92); return n, i.size
if __name__ == '__main__':
    so = sys.argv[2:]
    with cf.ThreadPoolExecutor(3) as x: [print(*r) for r in x.map(vid, [n for n in V if not so or n in so])]
    [print(*foto(n)) for n in FT if not so or n in so]
