"""Trilha original da fase Maré Viva: um tema (o dos dois irmãos) que muda de roupa conforme a história.
uso: python3 mare_viva.py PASTA_SAIDA [nomes...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor import *
TEMA, N = ler("""F#4:.5 A4:.5 D5:1.5 C#5:.5 D5:1 | E5:1.5 C#5:.5 A4:2 | B4:.5 D5:.5 F#5:1.5 E5:.5 D5:1 | B4:3 -:1 | A4:.5 D5:.5 A5:1.5 G5:.5 F#5:1 | G5:.5 F#5:.5 E5:1 D5:1 B4:1 | E5:1.5 F#5:.5 G5:1 E5:1 | C#5:3 -:1""", 4)
RESP, _ = ler("""B4:1 D5:1 G5:1.5 F#5:.5 | E5:1 C#5:1 A5:2 | A5:.5 G5:.5 F#5:1 C#5:2 | D5:3 B4:1 | G5:1.5 F#5:.5 E5:.5 D5:.5 B4:1 | A4:1 F#5:2 E5:1 | E5:1 G5:1 C#5:1 E5:1 | D5:4""", 4)
HA = 'D A/C# Bm G D/F# G Em7 A'.split(); HB = 'G A F#m Bm G D/F# A7 D'.split(); HAm = 'Dm Am/C Bb Gm Dm/F Gm C A'.split()
def irmaos(s):        # recife e menu: brincadeira, piano leve e cordas que beliscam de longe
    p = Peca(92, 64); p.arpejo(HA + HB, des=(0, 3, 2, 4, 3, 5, 4, 3), vel=.30); p.piano(sobe(TEMA, 12), .50, .8); p.piano(RESP, .56, t0=32); p.arco(sobe(RESP, 0), 'violino', .42, .34, 32); p.cordas(HB, 4, vel=.3, k=.24, t0=32); return p.grava(s, -18, 1.8, .2)
def perda(s):         # o navio leva o irmão: o mesmo tema em menor, só violino e notas graves
    p = Peca(58, 32, 4.5); p.cordas(HAm, 4, 4, .4, .34); p.arco(menor(TEMA), 'violino', .66, .85, 0, vib=1.2); p.piano([(i * 4, 4, [acorde(a, 3)[0], acorde(a, 3)[0] + 12]) for i, a in enumerate(HAm)], .42); return p.grava(s, -17, 3.2, .34)
def azul(s):          # tubarões e porto: piano grave insistente, cordas tremendo
    A = 'Dm Dm Bb Bb Gm Gm A A Dm Dm F F Gm Bb A A'.split(); p = Peca(116, 64); p.arpejo(A, passo=.5, des=(0, 1, 2, 1, 3, 1, 2, 1), vel=.42, oit=3, pedal=.05); p.cordas(A[::1], 4, 4, .5, .30, tremolo=11)
    m, _ = ler("D5:3 F5:1 | E5:2 D5:2 | Bb4:3 D5:1 | F5:4 | G5:2 F5:1 D5:1 | Bb4:4 | C#5:2 E5:2 | A4:4 | D5:3 E5:1 | F5:2 A5:2 | C5:3 F5:1 | A5:4 | Bb5:2 A5:1 G5:1 | F5:2 D5:2 | E5:2 C#5:2 | A4:4", 4); p.arco(sobe(m, -12), 'cello', .7, .55, 0, vozes=2); p.piano([(i * 8, 7, [26, 38]) for i in range(8)], .62, .9); return p.grava(s, -17, 1.9, .2)
def abismo(s):        # onde o sol não chega: gotas de piano no agudo, um fio de violino, chão grave
    p = Peca(50, 32, 6); g, _ = ler("A5:1 -:2 E6:1 | -:3 F6:1 | D6:1 -:3 | -:2 C#6:1 A5:1 | -:1 Bb5:1 -:2 | E6:1 -:2 D6:1 | -:3 G#5:1 | A5:1 -:3", 4); p.piano(g, .34, 1.1, pedal=3.5); p.piano(sobe(g, -12), .16, .6, 1.5, pedal=3)
    p.arco([(0, 16, [38]), (16, 8, [34]), (24, 8, [33])], 'baixo', .5, .5, 0, vozes=2, ataque=1.2, vib=.3); v, _ = ler("-:4 | A4:7 Bb4:1 | A4:4 | -:4 | F4:6 E4:2 | D4:4", 4); p.arco(v, 'violino', .3, .34, 0, ataque=.8, vib=.7); return p.grava(s, -21, 4.5, .5, 3800)
def encontro(s):      # o tanque: piano sozinho, o violino responde, como dois irmãos
    p = Peca(66, 64, 4.5); p.arpejo(HA + HB, des=(0, 2, 3, 4, 3, 4, 3, 2), vel=.26, oit=3); p.piano(TEMA, .50); p.arco(RESP, 'violino', .60, .72, 32); p.piano([(t, d, [m - 12]) for t, d, (m,) in RESP if d >= 1], .24, .6, 32); p.cordas(HB, 4, vel=.32, k=.30, t0=32); return p.grava(s, -18, 2.8, .3)
def correnteza(s):    # a viagem: piano correndo sem parar e o violino voando por cima
    A = 'D G Bm A D G Em7 A Bm G D/F# A Bm G Em7 D'.split(); p = Peca(104, 64); p.arpejo(A, passo=.25, des=(0, 2, 3, 4, 5, 6, 5, 4, 3, 4, 5, 6, 5, 4, 3, 2), vel=.27, k=.8, pedal=.25)
    m, _ = ler("A4:2 D5:2 | B4:3 D5:1 | F#5:2 E5:1 D5:1 | E5:4 | A5:2 F#5:2 | G5:3 E5:1 | D5:1 E5:1 G5:2 | C#5:4 | F#5:3 A5:1 | B5:2 A5:1 G5:1 | F#5:3 D5:1 | E5:4 | D5:1 F#5:1 B5:2 | A5:2 G5:2 | E5:2 F#5:1 E5:1 | D5:4", 4); p.arco(m, 'violino', .62, .62, 0); p.cordas(A, 4, vel=.36, k=.32); return p.grava(s, -17, 2.4, .26)
def silencio(s):      # o recife vazio: pedaços do tema, com buracos
    p = Peca(54, 32, 5); g, _ = ler("F#4:.5 A4:.5 D5:3 | -:4 | B4:.5 D5:.5 F#5:3 | -:4 | A4:.5 D5:.5 G5:3 | -:2 E5:2 | C#5:4 | -:4", 4); p.piano(menor(g), .36, pedal=3); p.piano([(i * 8 + 4, 4, x) for i, x in enumerate(([38, 45], [34, 41], [31, 43], [33, 45]))], .24, pedal=2); p.arco([(4, 4, [57]), (12, 4, [58]), (20, 4, [55]), (26, 6, [57])], 'viola', .34, .4, 0, ataque=.7, vib=.6, vozes=2); return p.grava(s, -20, 3.8, .42, 4200)
def volta(s):         # tudo vivo de novo: o tema inteiro com piano aberto, violino e naipe
    p = Peca(84, 64, 5); p.arpejo(HA + HB, passo=.25, des=(0, 2, 3, 4, 5, 4, 3, 2, 3, 4, 5, 6, 5, 4, 3, 2), vel=.32, k=.8); p.piano([(t, d, [ms[0], ms[0] + 12]) for t, d, ms in TEMA], .58, .85); p.arco(TEMA, 'violino', .5, .40, 0); p.cordas(HA + HB, 4, vel=.48, k=.42, vozes=4)
    p.arco(sobe(RESP, 0), 'violino', .74, .80, 32, vozes=3); p.piano([(t, d, [ms[0], ms[0] + 12]) for t, d, ms in RESP], .64, .8, 32); p.arco([(32 + i * 4, 4, [acorde(a, 3)[0] - 12]) for i, a in enumerate(HB)], 'baixo', .55, .5, 0, vozes=2, ataque=.25); return p.grava(s, -16, 2.6, .28)
if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(d, exist_ok=True)
    for n in sys.argv[2:] or 'irmaos perda azul abismo encontro correnteza silencio volta'.split(): y = globals()[n](f'{d}/mare_{n}.m4a'); print(n, f'{len(y) / SR:.1f}s pico {np.abs(y).max():.2f} rms {20 * np.log10(np.sqrt((y ** 2).mean())):.1f} dB', flush=True)
