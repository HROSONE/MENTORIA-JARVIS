"""CHUVEIRO de 0,72 x 0,72 m com antessala. Porta do lado -y aberta (a câmera entra por ali)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
limpa(); m = materiais(); az = mat('azulejo', (206, 214, 212), .18); rej = mat('rejunte', (120, 130, 130), .8); H = 2.08
caixa((0, 0, -.03), (2.2, 3.0, .06), m.linoleo, 0); caixa((0, 0, H + .03), (2.2, 3.0, .06), m.branco, 0)
def azulejos(cx, cy, nx, ny, larg, lado):   # parede de azulejo: nx,ny = normal
    caixa((cx - nx * .012, cy - ny * .012, H / 2), (abs(ny) * larg + abs(nx) * .02, abs(nx) * larg + abs(ny) * .02, H), rej, 0); n = max(1, round(larg / lado)); w = larg / n; k = round(H / lado); h = H / k
    for i in range(n):
        for j in range(k): u = -larg / 2 + (i + .5) * w; caixa((cx + abs(ny) * u, cy + abs(nx) * u, (j + .5) * h), (abs(ny) * (w - .006) + abs(nx) * .012, abs(nx) * (w - .006) + abs(ny) * .012, h - .006), az, .003, 1)
azulejos(-.38, .40, 1, 0, .76, .152); azulejos(.38, .40, -1, 0, .76, .152); azulejos(0, .78, 0, -1, .76, .152)
caixa((0, .40, .03), (.76, .76, .06), m.porcelana, .015); roda((0, .42, .061), [(0, .003), (.04, .003), (.045, 0)], (0, 0, 1), m.aco, 24); caixa((0, .015, .07), (.76, .05, .14), m.porcelana, .015)
for s in (-1, 1): caixa((s * .43, .0, H / 2), (.10, .08, H), m.creme, .008); caixa((s * .78, .0, H / 2), (.62, .06, H), m.creme, .004); caixa((s * 1.08, -.70, H / 2), (.06, 1.5, H), m.creme, 0)
caixa((0, 0, 2.02), (.80, .08, .12), m.creme, .006); caixa((0, -1.47, H / 2), (2.2, .06, H), m.creme, 0)
# chuveiro e registro: alavanca é do Three.js
cano([(.22, .765, 1.10), (.22, .735, 1.10), (.22, .735, 1.96), (.22, .60, 1.985), (.10, .50, 1.94)], .011, m.inox, 12, .05); roda((.075, .478, 1.915), [(0, .05), (.014, .045), (.05, .008), (.05, -.006), (0, -.006)], (.35, .30, .9), m.inox, 28)
roda((.22, .755, 1.10), [(.034, .0), (.034, .02), (.020, .035), (0, .035)], (0, -1, 0), m.inox, 24); caixa((-.24, .74, 1.12), (.20, .08, .014), m.inox, .004); caixa((-.24, .73, 1.142), (.085, .055, .03), m.verde, .012)
luminaria(m, 0, .36, H - .02, .34, .16); luminaria(m, 0, -.70, H - .02, .6, .18); relogio(m, (0, .765, 1.80), (0, -1, 0), .085)
cano([(-.42, -.045, 1.93), (.42, -.045, 1.93)], .010, m.inox, 10); cano([(-.70, -.05, 1.35), (-.70, -.10, 1.35), (-.70, -.10, 1.38)], .007, m.aco, 8, .02)
caixa((-.70, -.105, 1.02), (.34, .03, .66), mat('toalha', (72, 110, 150), .95), .014)
for x, r, q in ((.62, .035, m.creme), (.74, .02, m.latao)): cano([(x, -.05, 0), (x, -.05, H)], r, q, 14)
salva()
