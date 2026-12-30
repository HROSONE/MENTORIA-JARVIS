#!/usr/bin/env python3
"""câmera lenta sem travadinha: cria os quadros do meio seguindo o movimento (fluxo óptico) em vez de repetir quadro.
uso: python3 lento.py entrada.mp4 fator saida.mp4"""
import cv2, numpy as np, subprocess, sys, os
def lento(ent, fa, sai):
    cv2.setNumThreads(1); v = cv2.VideoCapture(ent); Q = []
    while True:
        ok, i = v.read()
        if not ok: break
        Q.append(i)
    h, w = Q[0].shape[:2]; P = [cv2.resize(cv2.cvtColor(q, cv2.COLOR_BGR2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA) for q in Q]; D = np.array([cv2.absdiff(cv2.resize(a, (96, 54)), cv2.resize(b, (96, 54))).mean() for a, b in zip(P, P[1:])]); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); n = int(round(len(Q) * fa)); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'fast', '-crf', '13', '-pix_fmt', 'yuv420p', sai + '.tmp.mp4'], stdin=subprocess.PIPE); ult = None
    for k in range(n):
        x = min(k / fa, len(Q) - 1); i = min(int(x), len(Q) - 2); u = x - i; viz = np.median(D[max(0, i - 3):i + 4]); corte = D[i] > 12 and D[i] > 4 * viz
        if u < .06 or u > .94 or corte or D[i] < .02: o = Q[i + (u > .5)]
        else:
            if ult != i: f = [cv2.resize(dis.calc(a, b, None), (w, h)) * 2 for a, b in ((P[i], P[i + 1]), (P[i + 1], P[i]))]; ult = i
            a = cv2.remap(Q[i], X - u * f[0][..., 0], Y - u * f[0][..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.remap(Q[i + 1], X - (1 - u) * f[1][..., 0], Y - (1 - u) * f[1][..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            o = cv2.addWeighted(a, 1 - u, b, u, 0)
            # onde os dois lados discordam (coisa caindo rápido) vale o quadro real mais próximo: nada de fantasma
            d = cv2.resize(cv2.absdiff(a, b).max(2), (w // 4, h // 4), interpolation=cv2.INTER_AREA); m = cv2.dilate((d > 14).astype(np.uint8), np.ones((9, 9), np.uint8)); z = Q[i + (u > .5)]
            if m.mean() > .22: o = z
            elif m.any(): m = cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (w, h)), (0, 0), 4)[..., None]; o = (o * (1 - m) + z * m).astype(np.uint8)
        p.stdin.write(o.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(sai + '.tmp.mp4', sai)
if __name__ == '__main__': lento(sys.argv[1], float(sys.argv[2]), sys.argv[3])
