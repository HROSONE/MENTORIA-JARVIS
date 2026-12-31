# Garganta: o instrumento de voz

Fala português do Brasil tocando batidas reais de cordas vocais, uma por uma, como um piano gravado toca teclas. Não usa rede neural para falar.

1. `boca.js`: transforma os sons do texto em movimentos, escolhe as batidas, faz a melodia e costura as emendas.
2. `corda.js`: cordas vocais e tubo da boca só por cálculo (a primeira versão, com som sintético). Ainda serve de base para o desenho.
3. `desenho.js`: mostra as cordas e o tubo se mexendo.
4. `batidas.opus` e `batidas.i32`: as gravações e o instante de cada batida. `memoria.bin` e `memoria.json`: formas da boca, força, nota e onde está cada som.

## De onde vem a voz
Gravações da voz "faber", doadas ao domínio público (CC0) no acervo Nabu Casa Voice Datasets, https://github.com/OHF-Voice/voice-datasets
Foram usadas 420 frases (21 minutos), escolhidas pelas combinações de sons. A nota sai 3 semitons mais grave que a original.
A pronúncia (texto para sons) vem do eSpeak NG, GPL-3.0, o mesmo que o Script Lab já usa.

## Situação
Em teste, ainda fora do Script Lab. Na prova de 18 frases novas, 97% das palavras certas segundo um transcritor automático.
Falhas conhecidas: "lá o chão tremeu", "Sibéria", "com o pior" e "com ar" saem imperfeitas.
A pasta `escola` guarda as ferramentas de bancada usadas para medir as gravações; os caminhos dentro delas precisam de ajuste.
