# Garganta: onde parou e como continuar

## Pronto
- Fala português com batidas reais de cordas vocais (gravações CC0). `fala.mjs` fala qualquer texto pelo terminal.
- Desenho das cordas e do tubo da boca (`desenho.js`, `demo.html`; vídeo com `escola/demo.mjs` e `escola/filma.js`).
- 97% das palavras certas em 18 frases (`escola/teste2.json`). Esse número foi usado para os ajustes; meça também com frases novas.

## Falta
1. **Ouvido do dono:** ele ainda não disse se a voz com batidas reais deixou de soar robótica. É o que decide o rumo.
2. **Tropeços:** "lá o chão tremeu", "Sibéria", "com o pior", "com ar". Há 1.150 frases no acervo e só 420 foram usadas; mais frases devem ajudar.
3. **Mais emoção:** as gravações são neutras. A melodia vem de `melodia()` e o peso dela é a opção `segue`.
4. **Script Lab:** ainda usa a voz antiga (1.4). Trocar em `script-lab/pagina/voz/locutor.js` (`grava`): sai o ONNX Runtime e o `voz.bin` (cerca de 47 MB), entram os arquivos desta pasta (cerca de 15 MB). O eSpeak continua. O desenho pode usar `ab`, `f0` e `X`, que `fala()` já devolve.
5. **Testar no celular de verdade.** Ainda não foi feito.
6. **Opcional, voz só do dono:** ele lê as frases de treino, e o mesmo caminho da pasta `escola` monta a memória. O áudio dele não vai para o GitHub sem ele autorizar.

## Como a memória é montada (pasta `escola`)
`lista.mjs` e `pega2.mjs` escolhem as frases; `guia.mjs` fala cada uma para servir de régua de tempo; `regua.py` mede notas, batidas e forma da boca; `une.mjs` devolve acentos; `afina.py` acerta as marcas; `nota_som.py` marca os sons mal falados; `banco.mjs` junta tudo.
A prova de palavras é `prova4.sh` com `nota2.py` (faster-whisper). A textura é `humano.py`.

## O que já foi tentado
- Cordas só por cálculo (`corda.js`): o dono achou robótica e pouco clara.
- Aprender com voz de modelo leve: errava quase toda frase, descartado.
- Mais brilho e consoante mais forte na versão calculada: não mudou a nota da prova.
