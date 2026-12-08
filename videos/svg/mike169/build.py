"""Monta mike169.html: lib do gemeos (câmera 16:9) + base do mike2 (sprites/cenário, remendado) + cenas novas."""
import json, base64, os, re
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
g = open('../gemeos.html').read()
lib = g[g.index('/* ---------------- utilidades'):g.index('/* ---------------- cenas')]
lib = lib.replace('translate(540,960) rotate', 'translate(960,540) rotate')
lib = lib.replace('let CAM = { x: 540, y: 960, z: 1, r: 0, x0: 540, y0: 960, z0: 1 };', 'let CAM = { x: 960, y: 540, z: 1, r: 0, x0: 960, y0: 540, z0: 1 };')

m = open('../mike2/mike2_src.html').read()
base = m[m.index('/* ======================= galinhas'):m.index('/* ======================= contador')]
# --- remendos de dimensão / composição ---
def sub(a, b, n=1):
    global base
    assert base.count(a) >= 1, a
    base = base.replace(a, b)
sub('const W0 = 1080, H0 = 1920;', 'const W0 = 1920, H0 = 1080;')
sub('x: R() * 2400 - 600, y: R() * 1300 - 300', 'x: R() * 3800 - 900, y: R() * 900 - 300')
sub('sx = 540 - Math.cos(ang) * 900, sy = 1500 - Math.sin(ang) * 1250', 'sx = 960 - Math.cos(ang) * 1400, sy = 760 - Math.sin(ang) * 760')
sub('mx = 540 - Math.cos(ang + Math.PI) * 900, my = 1500 - Math.sin(ang + Math.PI) * 1250', 'mx = 960 - Math.cos(ang + Math.PI) * 1400, my = 760 - Math.sin(ang + Math.PI) * 760')
sub('const CL = [[-200, 300, 1.2], [500, 180, .9], [1100, 380, 1.4], [200, 560, .8]];', 'const CL = [[-200, 180, 1.2], [700, 90, .9], [1500, 250, 1.4], [300, 380, .8], [2200, 140, 1.0]];')
sub('((x + t * (14 + i * 6) + 600) % 2400) - 600', '((x + t * (14 + i * 6) + 800) % 3600) - 800')
sub('const DUST = Array.from({ length: 50 }, () => ({ x: R() * 1080, y: R() * 1920,', 'const DUST = Array.from({ length: 60 }, () => ({ x: R() * 1920, y: R() * 1080,')
sub('% 1080)}" cy="${f1((q.y - t * 14 * (.5 + q.s / 6) + 1920 * 4) % 1920)}"', '% 1920)}" cy="${f1((q.y - t * 14 * (.5 + q.s / 6) + 1080 * 4) % 1080)}"')
sub('const VIG = () => `<rect width="1080" height="1920" fill="url(#vig)"/>`;', 'const VIG = () => `<rect width="1920" height="1080" fill="url(#vig)"/>`;')
sub('`<rect width="1080" height="1920" fill="url(#noiseP)" opacity=".07" transform', '`<rect width="2400" height="1400" fill="url(#noiseP)" opacity=".07" transform')
# machado opcional / chapéu opcional no fazendeiro
sub("+ axe + `<path d=\"${armF.d}\"", "+ (P.noAxe ? '' : axe) + `<path d=\"${armF.d}\"")
sub('  s += `<path d="M-160 -1026', '  if (P.hat !== 0) s += `<path d="M-160 -1026')
# celeiro com a marca (pintada na parede, uma vez só)
sub('function barn(x, y, s, lit = 1) {', 'function barn(x, y, s, lit = 1, brand = 1) {')
sub("  p += `<path d=\"M-300 0 L-300 -330 L-200 -470 L-200 0Z\" fill=\"#000\" opacity=\".18\"/>`;\n  return p + '</g>';",
    "  p += `<path d=\"M-300 0 L-300 -330 L-200 -470 L-200 0Z\" fill=\"#000\" opacity=\".18\"/>`;\n  if (brand) p += `<text x=\"0\" y=\"-296\" text-anchor=\"middle\" font-family=\"'DejaVu Sans',sans-serif\" font-weight=\"800\" font-size=\"41\" letter-spacing=\"7\" fill=\"${trim}\">HRYZ ANIMATION</text>`;\n  return p + '</g>';")

src = open('mike169_src.html').read()
cenas = ''.join(open(f).read() + '\n' for f in ['cenas1.js', 'cenas2.js', 'cenas3.js'] if os.path.exists(f))
s = (src.replace('/*LIB*/', lib).replace('/*BASE*/', base).replace('/*CENAS*/', cenas)
        .replace('<!--GAL-->', '<script>window.GAL=' + open('galinhas.json').read() + ';</script>'))
if os.environ.get('EMBED_AUDIO') and os.path.exists('mike169_sfx.mp3'):
    s = s.replace('<!--AUDIO-->', '<script>window.AUDIO_SRC="data:audio/mpeg;base64,' + base64.b64encode(open('mike169_sfx.mp3', 'rb').read()).decode() + '";</script>')
open('mike169.html', 'w').write(s)
print('ok', len(s) // 1024, 'KB')
