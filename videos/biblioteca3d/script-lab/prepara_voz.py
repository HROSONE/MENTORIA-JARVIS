"""Busca as peças da voz e deixa tudo leve:  python3 prepara_voz.py PASTA_DO_SITE/voz
Precisa de npm e de: pip install onnx wordfreq
 - voz Faber, do projeto Piper (gravações doadas em domínio público, CC0; o modelo partiu de um treinado com o Hi-Fi TTS, CC BY 4.0): de 63 para 32 MB
 - eSpeak NG (GPL-3.0): transforma o texto em sons da fala
 - dicionário de português do piper-tts (eSpeak NG mais novo, GPL-3.0): o mesmo que ensinou a voz. O de dentro do espeak-ng do npm é antigo e erra
 - acentos.json: palavra escrita sem acento -> com acento, tirada das frequências do wordfreq (CC BY-SA 4.0)
 - ONNX Runtime Web (MIT): roda a voz dentro da página"""
import glob, json, os, re, shutil, struct, subprocess, sys, tempfile, unicodedata, urllib.request, zipfile
FONTE = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx'
DICIONARIO = ['phontab', 'phonindex', 'phondata', 'intonations', 'pt_dict', 'lang/roa/pt-BR', 'lang/roa/pt']
PECAS = ['onnxruntime-web@1.31.1', 'espeak-ng@1.0.2']


def leve(de, para):
    import numpy as np, onnx
    from onnx import TensorProto as T, helper, numpy_helper as h
    m = onnx.load(de); g = m.graph; pesos, abre = [], []
    for t in g.initializer:                         # guarda os pesos com metade dos bits; ao abrir, eles voltam ao tamanho normal
        if t.data_type == T.FLOAT and int(np.prod(t.dims)) > 256:
            pesos.append(h.from_array(h.to_array(t).astype(np.float16), t.name + '_f16'))
            abre.append(helper.make_node('Cast', [t.name + '_f16'], [t.name], to=T.FLOAT, name='abre_' + t.name))
        else: pesos.append(t)
    nos = list(g.node); del g.initializer[:]; del g.node[:]
    g.initializer.extend(pesos); g.node.extend(abre + nos); onnx.checker.check_model(m); onnx.save(m, para)


def dicionario(t, para):
    subprocess.run([sys.executable, '-m', 'pip', 'download', '-q', '--no-deps', '-d', t, 'piper-tts==1.9.3'], check=True)
    with zipfile.ZipFile(glob.glob(t + '/piper_tts*.whl')[0]) as z:
        ds = [z.read('piper_tts/espeak-ng-data/' + a) for a in DICIONARIO]
    i = json.dumps([[a, len(x)] for a, x in zip(DICIONARIO, ds)]).encode()
    with open(para, 'wb') as f: f.write(struct.pack('<I', len(i)) + i + b''.join(ds))


# existem com e sem acento ("ele pratica", "a prática"): só muda quando o texto inteiro está sem acento
DUVIDOSAS = 'pratica publica publico fabrica critica critico numero duvida influencia historia policia medico musica negocio transito termino inicio principio comercio exercicio anuncio odio copia maquina musico valido habito calculo titulo circulo sequencia referencia experiencia diferencia ate sera sao de'.split()
A_MAIS = {'la': 'lá', 'ja': 'já', 'so': 'só', 'duvida': 'dúvida', 'africa': 'áfrica', 'australia': 'austrália', 'historia': 'história'}


def acentos(para):
    from wordfreq import top_n_list, word_frequency as f
    sem = lambda w: ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c))
    d = {}
    for w in top_n_list('pt', 60000):
        k = sem(w)
        if re.fullmatch('[a-zà-ÿ]{3,}', w) and k != w and f(w, 'pt') > 12 * f(k, 'pt') and (k not in d or f(w, 'pt') > f(d[k], 'pt')): d[k] = w
    raras = {k: d.pop(k) for k in DUVIDOSAS if k in d} | A_MAIS
    for k in raras: d.pop(k, None)
    d['africa'], d['australia'] = 'áfrica', 'austrália'
    with open(para, 'w', encoding='utf-8') as a: json.dump([d, raras], a, ensure_ascii=False, separators=(',', ':'))


def main(d):
    os.makedirs(d, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['npm', 'i', '--silent', '--ignore-scripts', '--prefix', t, *PECAS], check=True)
        n = t + '/node_modules/'
        for de, para in [('onnxruntime-web/dist/ort.wasm.bundle.min.mjs', 'ort.js'), ('onnxruntime-web/dist/ort-wasm-simd-threaded.wasm', 'ort.bin'),
                         ('espeak-ng/dist/espeak-ng.js', 'espeak.js'), ('espeak-ng/dist/espeak-ng.wasm', 'espeak.bin'), ('espeak-ng/LICENSE', 'espeak-LICENCA.txt')]:
            shutil.copy(n + de, f'{d}/{para}')
        urllib.request.urlretrieve(FONTE, t + '/v.onnx'); leve(t + '/v.onnx', d + '/voz.bin')
        dicionario(t, d + '/dicionario.bin'); acentos(d + '/acentos.json')
        with urllib.request.urlopen(FONTE + '.json') as r: c = json.load(r)
        with open(d + '/sons-da-fala.json', 'w', encoding='utf-8') as f: json.dump(c['phoneme_id_map'], f, ensure_ascii=False)


if __name__ == '__main__': main(sys.argv[1])
