"""Instala o motor na primeira vez: um Python só dele e os modelos, tudo em ~/.cache/motor-de-voz."""
import os, subprocess, sys, time, urllib.request

CASA = os.environ.get('MOTOR_DE_VOZ', os.path.expanduser('~/.cache/motor-de-voz'))
HF = 'https://huggingface.co'
MODELOS = {   # pasta: (repositório, licença, arquivos)
    'VoxCPM2': ('openbmb/VoxCPM2', ['config.json', 'tokenizer.json', 'tokenizer_config.json', 'special_tokens_map.json', 'tokenization_voxcpm2.py', 'audiovae.pth', 'model.safetensors']),
    'ouvinte': ('Systran/faster-whisper-small', ['config.json', 'tokenizer.json', 'vocabulary.txt', 'model.bin']),
    'letras': ('jonatasgrosman/wav2vec2-large-xlsr-53-portuguese', ['config.json', 'preprocessor_config.json', 'special_tokens_map.json', 'vocab.json', 'pytorch_model.bin']),
}
PACOTES = ['voxcpm==2.0.3', 'faster-whisper', 'pyworld', 'soundfile', 'librosa']


def baixa(url, destino):
    if os.path.exists(destino):
        return
    os.makedirs(os.path.dirname(destino), exist_ok=True); parte = destino + '.parte'
    for vez in range(6):
        try:
            tem = os.path.getsize(parte) if os.path.exists(parte) else 0
            r = urllib.request.Request(url, headers={'User-Agent': 'motor-de-voz', **({'Range': f'bytes={tem}-'} if tem else {})})
            with urllib.request.urlopen(r, timeout=60) as e, open(parte, 'ab' if tem and e.status == 206 else 'wb') as s:
                falta = int(e.headers.get('Content-Length') or 0); veio = 0
                while b := e.read(1 << 20):
                    s.write(b); veio += len(b)
            if falta and veio < falta:
                raise OSError('veio cortado')
            os.replace(parte, destino); return
        except Exception as x:
            erro = x; time.sleep(5 * (vez + 1))
    raise SystemExit(f'ERRO: não consegui baixar {url} ({erro})')


def garante(canta=False):
    py = os.path.join(CASA, 'py', 'Scripts' if os.name == 'nt' else 'bin', 'python')
    if not os.path.exists(os.path.join(CASA, 'py', 'pronto')):
        print('primeira vez: instalando o motor de voz (uns minutos)...', flush=True)
        base = next((p for p in ('python3.11', 'python3.12', 'python3.10', sys.executable) if subprocess.run([p, '-c', 'import sys,venv;sys.exit(not (3,10)<=sys.version_info[:2]<=(3,12))'], capture_output=True).returncode == 0), None) if os.name != 'nt' else sys.executable
        if not base:
            raise SystemExit('ERRO: preciso do Python 3.10, 3.11 ou 3.12')
        subprocess.run([base, '-m', 'venv', os.path.join(CASA, 'py')], check=True)
        placa = subprocess.run('nvidia-smi', shell=True, capture_output=True).returncode == 0
        pip = [py, '-m', 'pip', '-q', '--disable-pip-version-check', 'install']
        # a 2.8 é a última linha testada: as mais novas tiraram uma função que o modelo usa
        subprocess.run(pip + ['torch==2.8.0', 'torchaudio==2.8.0'] + ([] if placa else ['--index-url', 'https://download.pytorch.org/whl/cpu']), check=True)
        subprocess.run(pip + PACOTES, check=True)
        open(os.path.join(CASA, 'py', 'pronto'), 'w').close()
    for pasta, (repo, arqs) in MODELOS.items():
        if pasta == 'letras' and not canta:
            continue
        for a in arqs:
            d = os.path.join(CASA, 'm', pasta, a)
            if not os.path.exists(d):
                print(f'  baixando {pasta}/{a}', flush=True)
            baixa(f'{HF}/{repo}/resolve/main/{a}', d)
    if os.path.realpath(sys.prefix) != os.path.realpath(os.path.join(CASA, 'py')):
        os.environ['TOKENIZERS_PARALLELISM'] = 'false'
        raise SystemExit(subprocess.run([py, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz.py')] + sys.argv[1:]).returncode)
