#!/usr/bin/env python3
"""câmera lenta sem travadinha: cria os quadros do meio seguindo o movimento (fluxo óptico) em vez de repetir quadro.
uso: python3 lento.py entrada.mp4 fator saida.mp4"""
import cv2, numpy as np, subprocess, sys, os
def plano(a, b, sift):
    """homografia que leva o quadro a ao b (parede, placa, mesa: uma superfície só); None se não achar"""
    ka, da = sift.detectAndCompute(a, None); kb, db = sift.detectAndCompute(b, None)
    if da is None or db is None or len(ka) < 12 or len(kb) < 12: return None
    m = [x[0] for x in cv2.BFMatcher().knnMatch(da, db, k=2) if len(x) == 2 and x[0].distance < .7 * x[1].distance]
    if len(m) < 12: return None
    H, ok = cv2.findHomography(np.float32([ka[x.queryIdx].pt for x in m]), np.float32([kb[x.trainIdx].pt for x in m]), cv2.USAC_MAGSAC, 1.0)
    return H if H is not None and ok.sum() >= 12 else None
def lento(ent, fa, sai, fluxo=False):   # fluxo=True: só o fluxo óptico, melhor em cena funda com câmera andando (borda de panela); o padrão move o plano inteiro (parede, placa, mão, tampa)
    cv2.setNumThreads(1); v = cv2.VideoCapture(ent); Q = []
    while True:
        ok, i = v.read()
        if not ok: break
        Q.append(i)
    h, w = Q[0].shape[:2]; P = [cv2.resize(cv2.cvtColor(q, cv2.COLOR_BGR2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA) for q in Q]; D = np.array([cv2.absdiff(cv2.resize(a, (96, 54)), cv2.resize(b, (96, 54))).mean() for a, b in zip(P, P[1:])]); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); sift = cv2.SIFT_create(1500)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); XY = np.stack([X, Y], 2).reshape(-1, 1, 2); E = np.diag([2., 2., 1.]); I = np.eye(3)
    n = int(round(len(Q) * fa)); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'fast', '-crf', '13', '-pix_fmt', 'yuv420p', sai + '.tmp.mp4'], stdin=subprocess.PIPE); ult = None
    def briga(a, b, lim): return cv2.dilate((cv2.resize(cv2.absdiff(a, b).max(2), (w // 4, h // 4), interpolation=cv2.INTER_AREA) > lim).astype(np.uint8), np.ones((9, 9), np.uint8))
    def junta(o, z, m):
        if not m.any(): return o
        m = cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (w, h)), (0, 0), 4)[..., None]; return (o * (1 - m) + z * m).astype(np.uint8)
    for k in range(n):
        x = min(k / fa, len(Q) - 1); i = min(int(x), len(Q) - 2); u = x - i; viz = np.median(D[max(0, i - 3):i + 4]); corte = D[i] > 12 and D[i] > 4 * viz
        if u < .06 or u > .94 or corte or D[i] < .02: o = Q[i + (u > .5)]
        else:
            if ult != i:
                f = [cv2.resize(dis.calc(a, b, None), (w, h)) * 2 for a, b in ((P[i], P[i + 1]), (P[i + 1], P[i]))]; ult = i; H = None if fluxo else plano(P[i], P[i + 1], sift)
                if H is not None: H = E @ H @ np.linalg.inv(E); H /= H[2, 2]; g = (cv2.perspectiveTransform(XY, H) - XY).reshape(h, w, 2)
                r = np.linalg.norm(f[0] - g, axis=2) if H is not None else np.linalg.norm(f[0] - np.median(f[0][::8, ::8].reshape(-1, 2), axis=0), axis=2)
                veloz = cv2.dilate((cv2.resize(r, (w // 4, h // 4), interpolation=cv2.INTER_AREA) > w * .008).astype(np.uint8), np.ones((9, 9), np.uint8))
            z = Q[i + (u > .5)]
            a = cv2.remap(Q[i], X - u * f[0][..., 0], Y - u * f[0][..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.remap(Q[i + 1], X - (1 - u) * f[1][..., 0], Y - (1 - u) * f[1][..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            # onde os dois lados discordam, ou a coisa passa rápido demais, vale o quadro real mais próximo: nada de fantasma nem borda ondulada
            m = briga(a, b, 14) if fluxo else briga(a, b, 14) | veloz; o = z if m.mean() > .22 else junta(cv2.addWeighted(a, 1 - u, b, u, 0), z, m)
            if H is not None:   # superfície plana (parede, placas): move inteira; o fluxo ondula a borda de desenho chapado
                a = cv2.warpPerspective(Q[i], I * (1 - u) + H * u, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.warpPerspective(Q[i + 1], (I * (1 - u) + H * u) @ np.linalg.inv(H), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                # quase no plano (relevo da placa, quina): um lado só, movido inteiro; com movimento próprio: o fluxo
                perto = cv2.erode((cv2.resize(r, (w // 4, h // 4), interpolation=cv2.INTER_AREA) < w * .005).astype(np.uint8), np.ones((5, 5), np.uint8)); c = w // 64; perto[:c] = perto[-c:] = 1; perto[:, :c] = perto[:, -c:] = 1; m = briga(a, b, 9)
                o = junta(cv2.addWeighted(a, 1 - u, b, u, 0), junta(o, a if u <= .5 else b, perto), m)
        p.stdin.write(o.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(sai + '.tmp.mp4', sai)
if __name__ == '__main__': lento(sys.argv[1], float(sys.argv[2]), sys.argv[3])
