# Orquestra: motor de música

Toca **piano, violino, viola, violoncelo e contrabaixo** a partir de uma partitura em texto. Os sons são calculados (só `numpy` e `ffmpeg`), então a música é nossa e não pede crédito.

- `motor.py`: os instrumentos, a sala (eco) e a mesa (`Peca`).
- `mare_viva.py`: exemplo completo, a trilha da fase Maré Viva. `python3 mare_viva.py PASTA [nomes]`.

```python
from motor import *
tema, tempos = ler("F#4:.5 A4:.5 D5:3 | E5:2 A4:2", 4)      # nota:tempos, | separa compassos
p = Peca(80, tempos)
p.arpejo(['D', 'A/C#'])                                      # mão esquerda do piano
p.piano(tema, .5)                                            # melodia no piano
p.arco(tema, 'violino', .6, .7)                              # a mesma melodia no violino
p.cordas(['D', 'A/C#'], 4)                                   # naipe de cordas segurando o acorde
p.grava('musica.m4a', -17)
```

Dicas: `menor(tema)` deixa o tema triste, `sobe(tema, 12)` sobe uma oitava, `tremolo=11` faz a corda tremer (suspense), `vozes=3` vira naipe. Cada faixa leva cerca de 10 a 25 s para gerar.
