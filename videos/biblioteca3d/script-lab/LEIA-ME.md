# Script Lab

Aplicativo Android que toca música escrita por IA. A pessoa copia o pedido, cola a resposta e a banda toca: piano, cordas, sopros, sinos e bateria. Salva em mp3 e funciona sem internet.

É o motor de música (`../motor-de-piano`) em versão de celular: os mesmos textos, os mesmos sons, mais leves.

## O que tem aqui

| Pasta ou arquivo | Para que serve |
|---|---|
| `pagina/` | a tela do aplicativo. `leitor.js` lê o texto, `banda.js` cuida dos instrumentos e da bateria, `tocador.js` faz o som |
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

## Limites

- Precisa de Android 8 ou mais novo, com o Android System WebView atualizado.
- Toca até 5 minutos por música (3 em celular com pouca memória).
- O aplicativo antigo, "Piano das emoções", é outro: este não atualiza aquele por cima.
