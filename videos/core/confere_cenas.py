"""CONFERE OS QUADROS PRONTOS de um vídeo por cenas: falta de quadro, cena escura, trecho parado e salto (coisa que pisca ou aparece do nada).
uso: confere_cenas.py linha.json pasta_dos_quadros [cena ...]       (quadros em pasta/<cena>/f00000.jpg)
luz: brilho médio de 0 a 255 (abaixo de 60 fica escuro no celular). parado: diferença mínima entre quadros seguidos (perto de 0 = congelado).
saltos: quadros em que algo muda e volta de repente; olhar esses quadros com zoom."""
import json, os, sys, numpy as np
from multiprocessing import Pool
from PIL import Image
C = json.load(open(sys.argv[1]))['cenas']; F = sys.argv[2]
def mede(c):
    n = C[c]['n']; I = []
    for i in range(n):
        p = f'{F}/{c}/f{i:05d}.jpg'
        if not os.path.exists(p): return f'{c} FALTA o quadro {i} de {n}'
        im = Image.open(p); im.draft('RGB', (270, 480)); I.append(np.asarray(im.resize((180, 320)).convert('L'), np.float32))
    if n < 3: return f'{c} curta demais ({n})'
    d = [np.abs(a - b).mean() for a, b in zip(I, I[1:])]; L = [a.mean() for a in I]; T = [np.abs(I[k - 1] + I[k + 1] - 2 * I[k]).mean() for k in range(1, n - 1)]; m = np.median(T); s = [k + 1 for k, t in enumerate(T) if t > 4 * m + 2]
    return f"{c} luz {min(L):.0f}-{max(L):.0f}{' ESCURA' if np.mean(L) < 60 else ''} parado {min(d):.2f}{' CONGELA' if min(d) < .05 else ''} saltos {s[:8]}"
if __name__ == '__main__':
    with Pool(2) as P: print('\n'.join(P.map(mede, sys.argv[3:] or list(C))))
