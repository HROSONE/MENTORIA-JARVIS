"""junta2.py filme_antigo.mp4 plano.json pasta_quadros som.wav saida.mp4 : troca os quadros refeitos e pula os tirados, sem remontar o filme (uma passada só de compressão)."""
import sys, json, subprocess as sp
V, P, D, SOM, SAI = sys.argv[1:]; P = json.load(open(P)); T = 1920 * 1080 * 3 // 2; COR = 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p'
a = sp.Popen(['ffmpeg', '-v', 'error', '-i', V, '-map', '0:v', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=sp.PIPE, bufsize=T)
l = D + '/lista.txt'; open(l, 'w').write(''.join(f"file '{D}/f{i:05d}.jpg'\nduration 0.04\n" for i, o, t in P if t is not None))
b = sp.Popen(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-vf', COR, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=T)
c = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']
s = sp.Popen(['ffmpeg', '-v', 'error', '-stats', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1920x1080', '-r', '24', *c, '-i', '-', '-i', SOM, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '5700k', '-bufsize', '11400k', *c, '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', SAI], stdin=sp.PIPE)
n = -1
for i, o, t in P:
    if t is None:
        while n < o: q = a.stdout.read(T); n += 1; assert len(q) == T, ('acabou o filme', i, o, n)
        s.stdin.write(q)
    else: r = b.stdout.read(T); assert len(r) == T, ('faltou quadro', i); s.stdin.write(r)
s.stdin.close(); s.wait(); a.kill(); print('FILME PRONTO', len(P))
