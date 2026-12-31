"""Prepara os sons do aplicativo a partir dos sons do motor: mesmos sons, mais leves.
   python3 prepara_sons.py PASTA_DE_SAIDA
Precisa do ffmpeg. As gravações não ficam aqui: vêm de ../motor-de-piano/sons."""
import glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__))
SONS = os.path.join(AQUI, '..', 'motor-de-piano', 'sons')
USA, SEGUNDOS, TAXA = (4, 10, 16), 12, '64k'          # 3 forças do piano (o motor tem 6), até 12 s por nota


def leve(de, para, corta=None):
    os.makedirs(os.path.dirname(para), exist_ok=True)
    f = ['-t', str(corta), '-af', f'afade=t=out:st={corta - 1.5}:d=1.5'] if corta else []
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', de, *f, '-c:a', 'libopus', '-b:a', TAXA, '-ar', '48000', '-map_metadata', '-1', para], check=True)


def main(saida):
    d = json.load(open(os.path.join(SONS, 'sons.json')))
    b = json.load(open(os.path.join(SONS, 'banda.json')))
    fila = [(f'{SONS}/{m:03d}_{c:02d}.opus', f'{saida}/piano/{m}_{c}.opus', SEGUNDOS) for m in d['notas'] for c in USA]
    fila += [(a, f'{saida}/{os.path.relpath(a, SONS)}', None) for a in glob.glob(f'{SONS}/*/*.opus')]
    with ThreadPoolExecutor(4) as t:
        list(t.map(lambda x: leve(*x), fila))
    d['usa'] = list(USA); d['nivel'] = {k: v for k, v in d['nivel'].items() if int(k.split('_')[1]) in USA}
    json.dump({'piano': d, 'instrumentos': b['instrumentos'], 'bateria': b['bateria']}, open(f'{saida}/sons.json', 'w'), separators=(',', ':'))
    print(len(fila), 'sons')


if __name__ == '__main__':
    main(sys.argv[1])
