"""prévia: a trilha no quintal"""
import sys; from cenario import *; from anda import *
def fila(b, T, v=2.2, passo=1.25, y0=14., sinal=-1, lado=0., seed=3, larg=.28):
    """formigas em fila pelo eixo"""
    r = np.random.default_rng(seed); n = b.n; s0 = y0 - np.arange(n) * passo + r.uniform(-.22, .22, n); vel = v * r.uniform(.92, 1.08, n); of = r.normal(0, larg, n) + lado; Y = s0[:, None] + sinal * vel[:, None] * T[None]; w = of[:, None] + .10 * np.sin(Y * 1.3 + r.uniform(0, 6, n)[:, None]); X = xc(Y) + w; dx = np.gradient(X, axis=1); dy = np.gradient(Y, axis=1); b.trilho(T, X, Y, np.arctan2(-dx, dy))
if __name__ == '__main__':
    C = Cena(); materiais(C); casco(C); monta(C); C.ceu = ceu_jardim(); b0 = Bando(0, 3, h, 1); b1 = Bando(1, 16, h, 2); b0.poe(C); b1.poe(C); T = np.linspace(-1, 6, 700)
    fila(b0, T, y0=-2.6, passo=1.35); fila(b1, T, y0=13.6, passo=1.1, seed=5); D = '/home/user/w/p1'; cams = [([1.6, -8.2, 2.6], [-.1, -.5, .5], 42, -3.2), ([-2.4, -6.6, 1.2], [.2, -2.6, .3], 40, -4), ([.4, -5.0, 7.5], [-.1, .6, 0], 34, 0)]
    for q, (c, a, l, yf) in enumerate(cams): C.quadro(D, q, b0.quadro(0.) + b1.quadro(0.), cam=camera(c, a), lente=l, luzes=[SOL()], ceu=(1., (1, 1, 1)), foco=float(np.linalg.norm(np.array(c) - [xc(yf), yf, .3])), f=[.12, .10, .3][q])
    C.grava(D); rende(D, D + '/s', 0, 3, 540, 960)
    o = Image.new('RGB', (1620, 960)); [o.paste(Image.open(f'{D}/s/f0000{i}.jpg'), (i * 540, 0)) for i in range(3)]; o.save(D + '/a.jpg', quality=92)
