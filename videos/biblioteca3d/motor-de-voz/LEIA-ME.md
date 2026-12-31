# Motor de voz

Entra um roteiro escrito, sai a narração pronta, em português do Brasil. Serve pra narrar, conversar, atuar com emoção e, como extra, cantar. As vozes são inventadas: não são de nenhuma pessoa real.

## Pro Henrique

Pede pro Claude assim:

> Narra este texto com a voz do Davi, tom de suspense no final.

Ou uma cena:

> Faz uma conversa entre a Lia e o Davi: ela assustada, sussurrando, e ele calmo.

Sai o áudio (mp3 e wav), a **legenda** (.srt) e um arquivo com a **hora de cada palavra** (.json), que serve pra mexer a boca de personagem no tempo certo.

| Voz | Como é |
|---|---|
| `davi` | homem, voz grave e quente |
| `lia` | mulher, voz macia e clara |

Jeitos: `narrador`, `conversa`, `alegre`, `triste`, `bravo`, `medo`, `sussurro`, `suspense` e `canta`.

## O roteiro

Igual a um roteiro de teatro: quem fala, o jeito e a fala.

```
titulo: O barulho na cozinha
lia (sussurro): Davi, acorda. Tem alguém na cozinha.
davi (conversa): Deve ser o gato. Volta a dormir.
pausa: 0.8
lia (medo): A gente não tem gato!
```

- Sem jeito, vale `narrador`. Linha sem nome continua a fala de cima. Linha que começa com `#` é anotação.
- `pausa: 1.5` é silêncio, em segundos.
- Número, sigla e nome estrangeiro: escreve como se fala ("vinte e três", "ó ene u"), que sai mais certo.
- Canto livre: `davi (canta): Deixei a luz acesa na varanda.` A voz inventa a melodia. É o mais natural.
- Canto por notas: `davi (canta, 76): Quan-do a ma-ré vol-tar | A2:.5 B2:.5 C#3:1 E3:.5 C#3:.5 B2:1 A2:2`. As sílabas separadas por hífen, uma barra, e uma nota pra cada sílaba, com as batidas depois dos dois pontos. `-:1` é silêncio. As notas são as mesmas do `../motor-de-piano`, então dá pra fazer a base lá e a voz aqui. O Davi canta bem de A2 a A3 e a Lia de A3 a A4.

## Pro Claude que vai usar

```
python3 voz.py CAMINHO/roteiro.txt          # mp3, wav, srt e json ao lado do .txt
python3 voz.py CAMINHO/roteiro.txt --ver    # confere o roteiro e estima o tempo, sem gravar
python3 voz.py --vozes
python3 testa.py                            # testes do leitor, sem modelo
```

Precisa de `ffmpeg` e de Python 3.10, 3.11 ou 3.12. Na primeira vez ele se instala sozinho em `~/.cache/motor-de-voz` (uns 10 GB; os modelos não ficam no GitHub). Sem placa de vídeo, cada segundo de voz leva uns 6 pra gravar: roda em segundo plano. O que já foi gravado fica guardado, e mudar uma linha só regrava aquela linha.

Depois de gravar, ele **escuta** cada fala e compara com o texto. Se alguma palavra saiu errada, tenta de novo, até 3 vezes, e avisa se mesmo assim ficou dúvida.

**Voz nova** (foi assim que Davi e Lia nasceram): o VoxCPM2 cria a voz por uma descrição **em inglês** entre parênteses antes do texto em português (em português ele ignora a descrição). 1) gravar várias opções de narrador e escolher pela altura e pela transcrição; 2) gravar um texto pra cada jeito, com a descrição da emoção; 3) passar todos pro timbre do narrador com a conversão de voz do Chatterbox (`ChatterboxVC`, pesos `ResembleAI/Chatterbox-Multilingual-pt-br`), porque cada emoção sai com cara de outra pessoa; 4) salvar em `vozes/nome_jeito.wav` com o texto exato em `vozes/nome_jeito.txt`. Pra usar a voz de alguém de verdade, só com a autorização da pessoa.

## Licenças

| Peça | Pra quê | Licença |
|---|---|---|
| [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) | a voz | Apache 2.0, uso comercial liberado |
| [Chatterbox pt-BR](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-pt-br) | igualar o timbre, só na criação das vozes | MIT |
| [Whisper small](https://huggingface.co/Systran/faster-whisper-small) | conferir as palavras | MIT |
| [wav2vec2 português](https://huggingface.co/jonatasgrosman/wav2vec2-large-xlsr-53-portuguese) | achar as sílabas do canto | Apache 2.0 |
| [WORLD](https://github.com/mmorise/World) | afinar o canto | BSD |

As vozes de referência passaram pelo Chatterbox, que põe nelas uma marca inaudível dizendo que foram feitas por computador.
