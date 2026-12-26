"""Roda no Colab (chamado pelo notebook) ou aqui: renderiza uma cena do filme, mostra o andamento, continua de onde parou, monta o MP4 e calcula o custo do filme inteiro.
uso: python3 roda.py --blender /content/blender/blender --cena teste --saida pasta --placa 1 [--larg 1920 --alt 1080 --am 192] [--quadros_filme 13028]"""
import subprocess, sys, os, re, json, time, glob
a = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(1, len(sys.argv) - 1, 2)}; AQUI = os.path.dirname(os.path.abspath(__file__)); BL = os.path.abspath(AQUI + '/../blender'); saida = os.path.abspath(a['saida']); cena = a.get('cena', 'teste'); os.makedirs(saida, exist_ok=True)
QUADROS = {'teste': 168}; de = int(a.get('de', 0)); ate = int(a.get('ate', QUADROS.get(cena, 120) - 1)); n = ate - de + 1; meus = lambda: sorted(f for f in glob.glob(f'{saida}/{cena}_[0-9][0-9][0-9][0-9].jpg') if de <= int(f[-8:-4]) <= ate); FILME = int(a.get('quadros_filme', 13028)); placa = a.get('placa', '1')
cmd = [a['blender'], '-b', '--python', BL + '/estudio.py', '--', '--cena', cena, '--saida', saida, '--placa', placa, '--larg', a.get('larg', '1920'), '--alt', a.get('alt', '1080'), '--am', a.get('am', '192'), '--de', str(de), '--ate', str(ate), '--passo', a.get('passo', '1'), '--cache', a.get('cache', saida + '/../tecido')]
ja = len(meus()); print(f'Já prontos de antes: {ja} de {n} quadros.' if ja else 'Começando do zero.', flush=True); print('Preparando a cena (1 a 3 minutos)...', flush=True)
T, erro = [], []
def roda(amb):
    global T, erro
    t0 = time.time(); T, erro = [], []; feitos = len(meus()); usada = ''; log = open(saida + '/registro.txt', 'a'); p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='ignore', bufsize=1, env={**os.environ, **amb})
    for l in p.stdout:
        ruim = re.search(r'Error|Traceback|[Oo]ut of memory|OPTIX_ERROR|Failed to', l)
        if ruim or re.search(r'^(PLACA|ROUPA|CENA|FILA|QUADRO|MEDIA)|line \d+', l): log.write(l); log.flush()
        if l.startswith('PLACA'): usada = l[6:].strip(); print('Placa em uso:', usada, flush=True)
        elif l.startswith('ROUPA'): print('Conferência da roupa:', l[6:].strip(), flush=True)
        elif l.startswith('CENA MONTADA'): print(f'Cena pronta em {time.time() - t0:.0f} s. Renderizando...', flush=True)
        elif l.startswith('QUADRO'):
            T.append(float(l.split()[3])); feitos += 1; m = sum(T[1:] or T) / len(T[1:] or T); print(f'\rquadro {feitos}/{n} · {T[-1]:.1f} s neste · média {m:.1f} s · faltam uns {max(0, n - feitos) * m / 60:.0f} min    ', end='', flush=True)
        elif ruim: erro.append(l.strip()); print('\n' + l.strip()[:300], flush=True)
    p.wait(); print(); return usada
usada = roda({})
if erro and not T and usada.startswith('OPTIX'): print('O modo OptiX falhou nesta máquina. Tentando com CUDA, que é mais lento...', flush=True); usada = roda({'CYCLES_PLACA': 'CUDA'})
q = meus()
if T:
    m = sum(T[1:] or T) / len(T[1:] or T); json.dump(dict(cena=cena, segundos_por_quadro=round(m, 2), primeiro=round(T[0], 1), quadros=len(T), larg=a.get('larg', '1920'), amostras=a.get('am', '192'), placa=usada), open(saida + '/resultado.json', 'w'))
    if 'L4' in usada: h = FILME * m / 3600; u = h * 1.71; print(f'\n===== RESULTADO: {m:.1f} segundos por quadro =====\nFilme inteiro ({FILME} quadros, {FILME / 24 / 60:.0f} minutos): cerca de {h:.0f} horas de L4\nGasto estimado: {u:.0f} unidades de computação (uns US$ {u / 10:.0f}, contando 100 unidades = US$ 10)\nConfira o preço de hoje na sua conta do Colab antes de comprar.\nTire um print desta parte e mande para mim.')
    else: print(f'\n===== {m:.1f} segundos por quadro nesta placa ({usada or "processador"}) =====\nEla serviu para ver a qualidade. O custo do filme só dá para medir com a L4.')
if len(q) >= n or a.get('monta') == '1':
    limpos = saida + '/sem_piscar'; pl = f'{saida}/planos_{cena}.json'; pl = json.load(open(pl)) if os.path.exists(pl) else {}                       # cada quadro é somado com os vizinhos já alinhados: some o "tremelique" da pele e das paredes
    print('Tirando o tremelique entre os quadros...', flush=True); prim = int(q[0][-8:-4]); k = subprocess.run([sys.executable, AQUI + '/../../core/estabiliza.py', f'{saida}/{cena}_%04d.jpg', limpos, '--de', str(prim), '--ate', str(prim + len(q) - 1), '--vizinhos', '4', '--forca', '1.6', '--passes', '1', '--cortes', ','.join(map(str, pl.get('cortes', []))), '--sem', ','.join(f'{max(0, u)}-{v}' for u, v in pl.get('sem', []))], capture_output=True, text=True); lq = sorted(glob.glob(f'{limpos}/{cena}_[0-9][0-9][0-9][0-9].jpg'))
    if k.returncode == 0 and len(lq) >= len(q): q = lq
    else: print('(essa limpeza falhou; o vídeo sai com os quadros originais)', k.stderr.strip()[-200:], flush=True)
    lista = saida + '/lista.txt'; open(lista, 'w').write(''.join(f"file '{f}'\nduration {1 / 24:.6f}\n" for f in q)); mp4 = f"{saida}/{a.get('nome', cena)}.mp4"; r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-r', '24', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4]); 
    som = AQUI + f'/../som/{cena}.py'                                                                   # som da cena: gravações baixadas do banco de sons e misturadas aqui
    if r.returncode == 0 and len(q) >= n and os.path.exists(som):
        w, t = f'{saida}/{cena}.wav', f'{saida}/{cena}_som.mp4'; k = subprocess.run([sys.executable, som, w], capture_output=True, text=True)
        if k.returncode == 0 and subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp4, '-ss', f'{de / 24:.4f}', '-i', w, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', t]).returncode == 0: os.replace(t, mp4)
        else: print('(o som não entrou, mas o vídeo está inteiro)', k.stderr.strip()[-200:])
    print('VÍDEO PRONTO:' if r.returncode == 0 else 'O vídeo não montou:', mp4)
else: print(f'Parou em {len(q)} de {n}. É só apertar o play desta célula de novo: ele continua de onde parou.')
sys.exit(1 if erro and not T and len(q) < n else 0)
