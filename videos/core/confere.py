#!/usr/bin/env python3
"""Conferência de defeitos em cenas prontas, sempre ampliadas (num quadro inteiro reduzido a mão torta passa).
  folha : python3 confere.py folha  PASTA_DAS_CENAS saida.jpg b05 b06 b13          6 quadros grandes por cena (3 cenas por imagem)
  zoom  : python3 confere.py zoom   PASTA_DAS_CENAS saida.jpg b22:54:.5:.5:.6 ...  cena:quadro:x:y:largura (frações do quadro)
As cenas são PASTA/<nome>.mp4. Precisa de opencv e numpy."""
import cv2, sys, numpy as np
def quadro(v, k): v.set(1, k); return v.read()[1]
def folha(P, sai, C):
    R = []
    for c in C:
        v = cv2.VideoCapture(f'{P}/{c}.mp4'); n = int(v.get(7)); L = []
        for u in (.08, .24, .40, .56, .72, .92):
            k = int(u * (n - 1)); i = cv2.resize(quadro(v, k), (850, 478), interpolation=cv2.INTER_AREA); cv2.putText(i, f'{c} {k}/{n}', (8, 30), 0, .9, (0, 0, 255), 2); L.append(i)
        R += [np.hstack(L[:3]), np.hstack(L[3:])]
    cv2.imwrite(sai, np.vstack(R), [1, 88])
def zoom(P, sai, C):
    L = []
    for x in C:
        c, k, cx, cy, lg = x.split(':'); i = quadro(cv2.VideoCapture(f'{P}/{c}.mp4'), int(k)); h, w = i.shape[:2]; lw = int(float(lg) * w); lh = lw * 9 // 16
        a = min(max(0, int(float(cx) * w - lw / 2)), w - lw); b = min(max(0, int(float(cy) * h - lh / 2)), h - lh); i = cv2.resize(i[b:b + lh, a:a + lw], (960, 540), interpolation=cv2.INTER_CUBIC); cv2.putText(i, f'{c} {k}', (8, 30), 0, .9, (0, 0, 255), 2); L.append(i)
    L += [np.zeros((540, 960, 3), np.uint8)] * (-len(L) % 3); cv2.imwrite(sai, np.vstack([np.hstack(L[j:j + 3]) for j in range(0, len(L), 3)]), [1, 90])
if __name__ == '__main__': {'folha': folha, 'zoom': zoom}[sys.argv[1]](sys.argv[2], sys.argv[3], sys.argv[4:])
