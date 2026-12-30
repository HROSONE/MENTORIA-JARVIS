"""o Short inteiro: quadros + voz + legenda. corte seco dentro do mesmo lugar; transição (nuvem do sonho) só do imaginado para a verdade, no quadro 187
python3 monta_filme.py saida.mp4 [trilha.wav]   /  python3 monta_filme.py legendas"""
import sys, re; from pecas import *
FO, TO = '/home/user/w/fl_out_1080', '/home/user/w/tst_out_1080'; N = 725; Y = 1480; CT = 187; TR = '/home/user/w/trans'
Q = [f'{TO if i < 119 else FO}/f{i:05d}.jpg' for i in [*range(332), *range(402, 795)]]  # 332 a 401 saíram com o 'na verdade' repetido
leg = [('o que', 0, .24, 0), ('acontece', .24, .65, 0), ('quando você', .65, .99, 0), ('interrompe', .99, 1.60, 1), ('uma trilha', 1.60, 1.97, 0), ('de formiga?', 1.97, 2.46, 1), ('será que', 2.54, 2.92, 0), ('elas ficam', 2.92, 3.17, 0), ('todas', 3.17, 3.42, 0), ('perdidas', 3.42, 3.97, 1)]
FALA = [(3.97, 4.55, 'ou simplesmente'), (4.55, 5.30, 'morde a|*tua mão'), (5.30, 6.18, 'e continua?'), (6.23, 7.99, 'provavelmente|você já|deve saber|que as|formigas|têm umas'), (7.99, 9.84, '*antenas|que elas|utilizam|para se|localizar.'), (12.20, 14.57, 'o que|na verdade|tá acontecendo|é que|elas estão|seguindo|*o rastro'), (14.57, 15.20, 'da formiga|que tá'), (15.20, 15.80, 'na frente|delas.'), (15.84, 18.66, 'isso|significa|que as|formigas|realmente|*se perdem|quando você|interrompe.'), (18.70, 20.68, 'alguns|realmente|podem|se perder|*e desistir,'), (20.74, 22.89, 'mas se|uma delas|sem querer|acabar|encontrando|*o caminho,'), (22.94, 23.99, 'as outras|vão simplesmente'), (23.99, 25.07, 'seguir|o rastro|dela|sem motivo'), (25.07, 26.42, 'nenhum|e a trilha|*vai voltar.')]
sil = lambda s: max(1, len(re.findall(r'[aeiouáéíóúâêôãõ]+', re.sub(r'(ei|ou|ão|ui|gui|que|qui)', 'xax', s.lower()))))
for a, b, s in FALA:
    if a > 9.87: a, b = a - 2.33, min(b - 2.33, N / FPS)
    P = s.split('|'); k = np.cumsum([0] + [sil(p) + .35 for p in P]); k = a + (b - a) * k / k[-1]; leg += [(p.strip('*'), k[i], k[i + 1], int(p[0] == '*')) for i, p in enumerate(P)]
def nuvem(im, u, seed=3):
    """u 0 = limpo, 1 = tudo nuvem branca; fecha das bordas para o meio"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:240, 0:135].astype('f4'); d = np.hypot((x - 67) / 80, (y - 120) / 138); n = sum(np.asarray(Image.fromarray(r.random((k * 16 // 9, k)).astype('f4')).resize((135, 240), 3)) * g for k, g in ((5, .34), (11, .20), (24, .10))) - .32
    m = np.clip((d + n - (1.55 - 1.95 * u)) / .22, 0, 1); m = np.asarray(Image.fromarray((m * 255).astype('u1')).resize((W, H), 3), 'f4')[..., None] / 255; s = np.asarray(Image.fromarray((np.clip(.90 + .22 * n, 0, 1) * 255).astype('u1')).resize((W, H), 3), 'f4')[..., None]
    return im * (1 - m) + s * np.array([.985, .99, 1.0]) * m
def transicao():
    os.makedirs(TR, exist_ok=True)
    for i in range(CT - 7, CT + 7):
        u = ((i - (CT - 8)) / 7.) if i < CT else 1 - (i - CT + 1) / 7.5; u = min(max(u, 0), 1); u = u * u * (3 - 2 * u)
        a = np.asarray(Image.open(Q[i]).convert('RGB'), 'f4'); z = 1 + .10 * u; w, h = W / z, H / z; a = np.asarray(Image.fromarray(a.astype('u1')).resize((W, H), 3, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2)), 'f4'); Image.fromarray(np.clip(nuvem(a, u), 0, 255).astype('u1')).save(f'{TR}/f{i:05d}.jpg', quality=95); Q[i] = f'{TR}/f{i:05d}.jpg'
def voz(): n = int(N / FPS * sr); v = np.zeros(n); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', '/mnt/project-files/canal/formiga/narracao-limpa.wav', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)[:n]; v[:len(x)] = x; return v * min(1, .89 / abs(v).max())
if __name__ == '__main__':
    if sys.argv[1] == 'legendas': print('\n'.join(f'{a:.2f} {b:.2f} {b-a:.2f} {t}{" *" if c else ""}' for t, a, b, c in leg)); sys.exit()
    falta = [q for q in Q if not os.path.exists(q)]; assert not falta, falta[:5]
    transicao(); wav = sys.argv[2] if len(sys.argv) > 2 else 'filme_voz.wav'; len(sys.argv) > 2 or grava(voz(), wav); video(Q, {}, [(t, a, b, c, Y) for t, a, b, c in leg], [], [], wav, sys.argv[1], 18, '14M', 4)
