"""Monta o Script Lab.
   python3 monta.py www PASTA                      -> só a página (dá pra abrir num servidor local)
   python3 monta.py apk PASTA SDK CHAVE.jks SENHA.txt  -> a página e o aplicativo Android (PASTA/script-lab.apk)
Precisa de ffmpeg, npm, pip install onnx, node com playwright (só pro ícone), java e das ferramentas do Android (aapt2, d8, zipalign, apksigner).
A CHAVE e a SENHA nunca vão pro GitHub: sem elas não dá pra atualizar o aplicativo por cima do instalado."""
import glob, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.join(AQUI, '..', 'motor-de-piano')
import prepara_sons, prepara_voz
roda = lambda *a, **k: subprocess.run(a, check=True, **k)


def musica(x, saida):
    nome = os.path.basename(x)[:-4]
    tmp = f'{saida}/tmp-{nome}'
    shutil.copy(x, tmp + '.txt')                       # o motor grava o som ao lado do texto
    roda(sys.executable, os.path.join(MOTOR, 'piano.py'), tmp + '.txt', stdout=subprocess.DEVNULL)
    roda('ffmpeg', '-v', 'error', '-y', '-i', tmp + '.wav', '-c:a', 'libopus', '-b:a', '96k', '-map_metadata', '-1', f'{saida}/www/musicas/{nome}.opus')
    for f in glob.glob(tmp + '.*'): os.remove(f)


def www(saida):
    w = f'{saida}/www'
    roda('node', os.path.join(AQUI, 'grava_icone.js'), saida)
    shutil.copytree(os.path.join(AQUI, 'pagina'), w, dirs_exist_ok=True)
    os.makedirs(w + '/musicas', exist_ok=True)
    shutil.copy(saida + '/capa3d.webp', w)
    shutil.copy(os.path.join(MOTOR, 'PEDIDO-BANDA.txt'), w + '/pedido-banda.txt')
    if not os.path.exists(w + '/sons/sons.json'): prepara_sons.main(w + '/sons')
    if not os.path.exists(w + '/voz/dicionario.bin'): prepara_voz.main(w + '/voz')
    xs = sorted(glob.glob(MOTOR + '/exemplos/*.txt') + glob.glob(AQUI + '/musicas/*.txt'))
    with ThreadPoolExecutor(4) as t: list(t.map(lambda x: musica(x, saida), xs))
    m = roda('node', os.path.join(AQUI, 'musicas.js'), *xs, capture_output=True).stdout
    json.loads(m)
    open(w + '/musicas/musicas.json', 'wb').write(m)


def apk(saida, sdk, chave, senha):
    acha = lambda n: sorted(glob.glob(f'{sdk}/**/{n}', recursive=True))[-1]
    bt, jar, tmp, AND = os.path.dirname(acha('aapt2')), acha('android.jar'), f'{saida}/tmp', os.path.join(AQUI, 'android')
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp + '/cls'); shutil.copytree(AND + '/res', tmp + '/res')
    os.makedirs(tmp + '/res/mipmap-xxxhdpi'); shutil.copy(f'{saida}/frente.png', tmp + '/res/mipmap-xxxhdpi/frente.png')
    roda(bt + '/aapt2', 'compile', '--dir', tmp + '/res', '-o', tmp + '/res.zip')
    roda(bt + '/aapt2', 'link', '-o', tmp + '/a.apk', '-I', jar, '--manifest', AND + '/AndroidManifest.xml', '--java', tmp + '/gen', '-A', f'{saida}/www', '-0', 'opus', '-0', 'woff2', tmp + '/res.zip')
    roda('javac', '-nowarn', '-source', '11', '-target', '11', '-classpath', jar, '-d', tmp + '/cls', *glob.glob(tmp + '/gen/**/*.java', recursive=True), *glob.glob(AND + '/java/**/*.java', recursive=True), stderr=subprocess.DEVNULL)
    roda(bt + '/d8', '--release', '--min-api', '26', '--lib', jar, '--output', tmp, *glob.glob(tmp + '/cls/**/*.class', recursive=True))
    roda('zip', '-q', '-j', tmp + '/a.apk', tmp + '/classes.dex')
    roda(bt + '/zipalign', '-f', '-P', '16', '4', tmp + '/a.apk', tmp + '/b.apk')
    roda(bt + '/apksigner', 'sign', '--ks', chave, '--ks-pass', 'file:' + senha, '--out', f'{saida}/script-lab.apk', tmp + '/b.apk')
    roda(bt + '/apksigner', 'verify', f'{saida}/script-lab.apk')
    print('pronto:', os.path.getsize(f'{saida}/script-lab.apk') // 100000 / 10, 'MB')


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    www(sys.argv[2])                                    # sempre refaz a página, pra nunca sair uma versão velha
    if sys.argv[1] == 'apk': apk(*sys.argv[2:6])
