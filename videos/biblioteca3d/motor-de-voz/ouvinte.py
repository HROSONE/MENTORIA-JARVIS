"""O conferente: escuta um áudio e devolve o que entendeu. Roda separado da voz, pra não disputar o processador.
Entra um caminho por linha, sai um JSON por linha."""
import json, sys


def main():
    from faster_whisper import WhisperModel
    m = WhisperModel(sys.argv[1], device='cpu', compute_type='int8')
    for l in sys.stdin:
        seg = list(m.transcribe(l.strip(), language='pt', beam_size=5, word_timestamps=True)[0])
        print(json.dumps([' '.join(x.text.strip() for x in seg), [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for x in seg for w in x.words]]), flush=True)


if __name__ == '__main__':
    main()
