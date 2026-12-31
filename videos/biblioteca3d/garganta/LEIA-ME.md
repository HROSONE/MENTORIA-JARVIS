# Garganta: a voz calculada

Instrumento de voz com som todo calculado: nenhuma gravação toca. Os movimentos da boca foram aprendidos medindo a voz inventada Davi.

1. `corda.js`: as cordas vocais (duas dobras que abrem e fecham) e o tubo da garganta e da boca, em 24 fatias.
2. `boca.js`: transforma os sons do texto em movimentos do tubo, força do ar e melodia.
3. `desenho.js`: mostra as cordas e o tubo com os mesmos números que fazem o som.
4. `memoria.bin` e `memoria.json`: os movimentos aprendidos (0,7 MB). São números de forma de boca, força e nota, não áudio.

A pasta `escola` guarda como ela aprendeu: mede as gravações do Davi, voz inventada do `motor-de-voz` (VoxCPM2, Apache 2.0).
São ferramentas de bancada: os caminhos de arquivo dentro delas são da máquina onde foram usadas e precisam de ajuste.

Situação: em teste. Na prova de 18 frases novas, perto de 90% das palavras certas, com 134 s de treino. Ainda não está no Script Lab.
A pronúncia (texto para sons) vem do eSpeak NG, GPL-3.0, o mesmo que o Script Lab já usa.

`demo.html` precisa dos arquivos que `escola/demo.mjs` gera (`demo.json` e `demo.x`) na mesma pasta.
