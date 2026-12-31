# Script Lab

Aplicativo Android que toca música escrita por IA. A pessoa copia o pedido, cola a resposta e a banda toca: piano, cordas, sopros, sinos e bateria. Tem também uma voz que fala o que a pessoa escrever, com as cordas vocais se mexendo na tela. Salva em mp3 e funciona sem internet.

É o motor de música (`../motor-de-piano`) em versão de celular: os mesmos textos, os mesmos sons, mais leves.

## O que tem aqui

| Pasta ou arquivo | Para que serve |
|---|---|
| `pagina/` | a tela do aplicativo. `leitor.js` lê o texto, `banda.js` cuida dos instrumentos e da bateria, `tocador.js` faz o som |
| `pagina/voz/` | a voz. `voz.js` cuida da tela, dos jeitos de falar e do desenho; `locutor.js` transforma o texto em som, separado da tela |
| `prepara_voz.py` | busca a voz e as peças dela (uns 68 MB que não ficam no GitHub) |
| `capa3d/capa3d.py` | modela a capa no Blender (`pip install bpy fonttools brotli`). O resultado é `capa3d.png` |
| `grava_icone.js` | tira da capa o ícone, a capa inteira e a imagem de entrada |
| `android/` | a casca do aplicativo: uma tela só, que abre a página e salva o mp3 em Downloads |
| `musicas/` | os pares curtos de comparação. As outras músicas vêm de `../motor-de-piano/exemplos` |
| `prepara_sons.py` | deixa os sons do motor mais leves |
| `monta.py` | junta tudo: página e aplicativo |
| `testes/compara.py` | confere se o aplicativo entende os textos igual ao motor |

## Montar

```
python3 monta.py www SAIDA                               # só a página
python3 monta.py apk SAIDA PASTA_DO_SDK CHAVE.jks SENHA.txt    # o aplicativo
```

Para uma versão nova, aumenta `versionCode` e `versionName` em `android/AndroidManifest.xml`.

**A chave não fica aqui.** Este repositório é público. O Android só aceita atualizar o aplicativo por cima se a versão nova usar a mesma chave da primeira, e quem guarda a chave é o dono.

## Mexeu no motor?

O leitor e a banda existem duas vezes: em Python (`piano.py` e `banda.py`) e em JavaScript (`pagina/`). Mudou um, muda o outro e roda:

```
python3 testes/compara.py        # tem que dizer que todos os textos são iguais
```

## Voz

- Voz Faber, do Piper (gravações CC0; o modelo partiu de um treinado com o Hi-Fi TTS, CC BY 4.0, por isso o crédito na página). Até a 1.3 era o Cadu; o Jeff embola palavras quando fica grave. É mais simples que o Davi e a Lia do `../motor-de-voz`, que têm 9 GB e não cabem no celular.
- Os jeitos (normal, narrador, alegre, triste, mistério, gigante, duende) mudam velocidade, altura e pausa. Não é atuação de verdade.
- O dicionário de português precisa ser o mesmo que ensinou a voz (`dicionario.bin`, tirado do piper-tts). Com o antigo, "sol, sem ar" saía "solo, sem nar".
- Fala viva: `vive()`, no `locutor.js`, aumenta a subida e a descida da voz sem mudar o tempo; `vida`, no `JEITOS`, diz quanto. O `BALANCO`, no `voz.js`, dá um tom e um ritmo a cada frase.
- Altura da voz: `CORPO`, no `voz.js` (normal, grave e muito grave; abre no grave). Vale para todos os jeitos, menos o gigante.
- Para conferir uma pronúncia, corta a palavra e ouve sozinha. Dentro da frase, um programa que transcreve adivinha a palavra certa mesmo quando ela saiu errada.
- Texto sem acento: `acentos.json` põe de volta ("insonia" vira "insônia"). As palavras que existem dos dois jeitos estão em `DUVIDOSAS`, no `prepara_voz.py`.
- Palavra de fora que sai errada: põe no `DIZ`, no começo de `locutor.js`, escrita do jeito que se fala.
- O eSpeak NG é GPL-3.0: quem distribuir o aplicativo precisa deixar o código dele disponível. Ele está nesta pasta.

## Limites

- Precisa de Android 8 ou mais novo, com o Android System WebView atualizado.
- Toca até 5 minutos por música (3 em celular com pouca memória).
- O aplicativo antigo, "Piano das emoções", é outro: este não atualiza aquele por cima.
