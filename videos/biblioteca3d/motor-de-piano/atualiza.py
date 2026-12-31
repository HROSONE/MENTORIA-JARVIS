#!/usr/bin/env python3
"""ATUALIZA O MOTOR: troca esta cópia pela versão mais nova, baixando só o que mudou.

    python3 atualiza.py          # atualiza
    python3 atualiza.py --ver    # só mostra o que mudaria

A versão que vale mora na main do MENTORIA-JARVIS. As tuas músicas e outros arquivos teus ficam
como estão. Todo arquivo trocado é guardado antes em versao-anterior/.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

REPO = 'HROSONE/MENTORIA-JARVIS'
PASTA = 'videos/biblioteca3d/motor-de-piano'
AQUI = os.path.dirname(os.path.abspath(__file__))


def pega(url):
    for vez in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'atualiza-motor'}), timeout=60) as r:
                return r.read()
        except Exception as e:
            erro = e
    raise SystemExit(f'ERRO: não consegui baixar ({erro}). Nada foi trocado.')


def sha(dados):
    """A mesma impressão digital que o GitHub usa."""
    return hashlib.sha1(b'blob %d\0' % len(dados) + dados).hexdigest()


def no_projeto():
    """Dentro do próprio MENTORIA-JARVIS quem atualiza é o git."""
    r = subprocess.run(['git', '-C', AQUI, 'remote', '-v'], capture_output=True, text=True) if shutil.which('git') else None
    return bool(r and REPO.lower() in r.stdout.lower())


def lista():
    api = f'https://api.github.com/repos/{REPO}'
    commit = json.loads(pega(f'{api}/commits/main'))['sha']
    mae, nome = os.path.split(PASTA)
    pasta = next(x['sha'] for x in json.loads(pega(f'{api}/contents/{mae}?ref={commit}')) if x['name'] == nome)
    t = json.loads(pega(f'{api}/git/trees/{pasta}?recursive=1'))
    if t.get('truncated'):
        raise SystemExit('ERRO: a lista de arquivos veio cortada. Nada foi trocado.')
    return commit, [(x['path'], x['sha']) for x in t['tree'] if x['type'] == 'blob']


def main():
    if no_projeto():
        print('Esta pasta já é a do projeto: ela se atualiza com "git pull".'); return
    commit, arqs = lista()
    muda = []
    for p, s in arqs:
        d = os.path.join(AQUI, p)
        if not os.path.abspath(d).startswith(AQUI + os.sep):
            raise SystemExit('ERRO: caminho estranho na lista. Nada foi trocado.')
        if os.path.isfile(d):
            with open(d, 'rb') as a:
                if sha(a.read()) == s:
                    continue
        muda.append((p, s))
    if not muda:
        print('O motor já está na versão mais nova.'); return
    novos = sum(not os.path.exists(os.path.join(AQUI, p)) for p, _ in muda)
    print(f'{len(muda)} arquivos para atualizar ({novos} novos).')
    if '--ver' in sys.argv:
        print('\n'.join('   ' + p for p, _ in muda if not p.endswith('.opus'))); return
    with tempfile.TemporaryDirectory(dir=AQUI) as tmp:          # baixa e confere tudo antes de trocar qualquer coisa
        def baixa(x):
            i, (p, s) = x
            d = pega(f'https://raw.githubusercontent.com/{REPO}/{commit}/{PASTA}/{urllib.parse.quote(p)}')
            if sha(d) != s:
                raise SystemExit(f'ERRO: {p} chegou com defeito. Nada foi trocado.')
            with open(os.path.join(tmp, str(i)), 'wb') as a:
                a.write(d)
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(baixa, enumerate(muda)))
        for i, (p, _) in enumerate(muda):
            d = os.path.join(AQUI, p)
            if os.path.exists(d):
                v = os.path.join(AQUI, 'versao-anterior', p)
                os.makedirs(os.path.dirname(v), exist_ok=True); shutil.copy2(d, v)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.move(os.path.join(tmp, str(i)), d)
    print('Pronto, o motor está atualizado.')


if __name__ == '__main__':
    main()
