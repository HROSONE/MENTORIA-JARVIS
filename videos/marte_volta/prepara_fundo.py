"""Panorama real de Marte (NASA/JPL-Caltech/ASU/MSSS, PIA24663) -> fundo do chão 3D: recorta 8192 px de largura, tampa os buracos pretos com areia da própria foto e abre um céu liso acima do topo.
uso: python3 -I prepara_fundo.py PIA24663.jpg midia/   -> marte_chao.jpg (8192x4096: linha 0 = topo da foto) e marte_ceu.jpg (reflexo e luz)"""
import sys, numpy as np, cv2
X0, L = 8604, 8192                      # azimute zero (centro) = x 12700 da foto; 64,625 px por grau; horizonte em y = 640
a = cv2.imread(sys.argv[1])[:4096 + 0, X0:X0 + L].copy()
preto = (a.max(2) < 6).astype(np.uint8); preto = cv2.dilate(preto, np.ones((25, 25)))
if preto.any():
    are = cv2.imread(sys.argv[1])[2300:3500, 12200:13900]; h, w = are.shape[:2]; t = np.vstack([np.hstack([are, are[:, ::-1]]), np.hstack([are[::-1], are[::-1, ::-1]])]); t = np.tile(t, (a.shape[0] // (2 * h) + 1, a.shape[1] // (2 * w) + 1, 1))[:a.shape[0], :a.shape[1]]
    k = cv2.GaussianBlur(preto.astype(np.float32), (0, 0), 12)[..., None]; a = (a * (1 - k) + t * k).astype(np.uint8)
print('preto', preto.mean()); cv2.imwrite(sys.argv[2] + '/marte_chao.jpg', a, [cv2.IMWRITE_JPEG_QUALITY, 93])
i = cv2.imread(sys.argv[1], cv2.IMREAD_REDUCED_COLOR_8); H = np.zeros((1024, 2048, 3), np.float32); g = cv2.resize(i, (2048, int(i.shape[0] * 2048 / i.shape[1]))).astype(np.float32); y0 = 512 - int(640 * 2048 / 23265); topo = cv2.GaussianBlur(np.tile(g[2:12].mean(0, keepdims=True), (40, 1, 1)), (0, 0), 60)[0]
H[:] = np.array([38, 62, 100], np.float32); m = min(g.shape[0], 1024 - y0); H[:y0] = topo; f = g[:m]; H[y0:y0 + m] = np.where(f.max(2, keepdims=True) < 12, np.array([40, 66, 108], np.float32), f); cv2.imwrite(sys.argv[2] + '/marte_ceu.jpg', np.roll(H, 1024 - int(12700 / 23265 * 2048), 1).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
