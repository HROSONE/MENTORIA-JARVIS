# Motor de piano (e banda)

Entra um arquivo de texto com as notas, sai a música pronta em mp3 e wav. O som é de um piano de cauda de verdade, gravado tecla por tecla. Desde 31 de dezembro de 2026 ele toca também violino, sopros, bateria e outros instrumentos, todos gravados de verdade. Dá pra fazer a música inteira.

## Pro Henrique

Tu não precisa escrever nota nenhuma. Pede pro Claude assim:

> Faz uma música de piano de 20 segundos: começa com dúvida e no segundo 8 vira aventura.

Ou com a banda:

> Faz uma música de 30 segundos com bateria, contrabaixo, piano e trompete, bem animada.

O Claude escreve as notas, roda o motor e te manda o áudio. Tu escuta e diz o que mudar: mais triste, mais rápido, mais grave.

Pode usar no YouTube, e o crédito não é obrigatório (os detalhes estão em LICENCA-DO-SOM.md).

### Atualizar

Não precisa mandar o zip de novo. A versão que vale mora na `main` do MENTORIA-JARVIS, nesta pasta. Quem trabalha dentro do projeto já recebe a versão nova. Numa cópia solta (outro projeto, um zip antigo), pede pro Claude:

> Atualiza o motor de música.

Ele roda `python3 atualiza.py` dentro da pasta. Baixa só o que mudou, guarda os arquivos trocados em `versao-anterior/` e não mexe nas tuas músicas. Cópia que ainda não tem o `atualiza.py`: baixa ele de https://raw.githubusercontent.com/HROSONE/MENTORIA-JARVIS/main/videos/biblioteca3d/motor-de-piano/atualiza.py e roda.

### Fazer sozinho, sem o Claude

A página **Piano das emoções** lê um script e toca na hora. Serve pra qualquer pessoa e qualquer IA.

1. Na página, escreve como tu quer a música e aperta **Copiar o pedido**.
2. Cola no ChatGPT (ou outra IA) e copia a resposta inteira.
3. Cola no quadro da página e aperta **Tocar**.

O pedido também está aqui, em PEDIDO-PRA-IA.txt. Os scripts da página e os do `piano.py` são os mesmos. **Pra tocar a banda no celular existe o Script Lab**, o aplicativo Android em `../script-lab`: ele lê os mesmos scripts, com todos os instrumentos. A página "Piano das emoções" continua só de piano. Pra pedir um script de banda pra outra IA, usa o PEDIDO-BANDA.txt.

## Pro Claude que vai usar

Precisa de `python3`, `numpy` e `ffmpeg`. A pasta `sons` tem que ficar do lado do `piano.py`.

```
python3 piano.py musicas/nome.txt           # sai nome.mp3 e nome.wav do lado do .txt
python3 piano.py musicas/nome.txt --notas   # sai também nome.json, com a hora de cada nota
```

Leva uns 15 segundos por música.

O leitor é tolerante: script de IA com texto em volta, bloco de código, negrito, Dó Ré Mi, tabela, `C4 (1)` ou `C4=1` passa. O que ele não entende ele pula, toca o resto e mostra `AVISO linha N: ...` em português. Se saiu aviso, arruma o script e roda de novo. Só para quando não acha nenhuma nota.

### Um exemplo completo

```
titulo: Exemplo
sala: sala
final: 4

[pergunta]
dura: 8
direita: @p A4:1/2 C5 B4 E5:2.5 | A4:1/2 C5 B4 G#5:2.5 |
esquerda: @pp (Am)2:4~arpejo/2 | (E7)2:4~arpejo/2 |

[resposta]
andamento: 140
som: brilhante
direita: @f [A4 A5]:1.5 [C5 C6] [B4 B5]:1 | [E5 E6]:4! |
esquerda: @mf A1:1/2! E2 A2 A1! E2 A2 A1! E2 | (A)2:4~arpejo/2 |
```

### Notas

| Escreve | Quer dizer |
|---|---|
| `C4` ou `Do4` | dó do meio. Letras: C D E F G A B = dó ré mi fá sol lá si |
| `F#3`, `Bb2` | sustenido e bemol (`Fá#3`, `Sib2` também vale) |
| `C4 E G` | a oitava e a duração ficam valendo até mudar |
| `C4:2`, `C4:1/2`, `C4:1.5` | duração em batidas |
| `-:1` | silêncio de 1 batida |
| `[C4 E4 G4]:2` | notas juntas |
| `(Am)3:4~arpejo/2` | acorde pelo nome, na oitava 3, por 4 batidas, 2 notas em cada batida |
| `(Am/E)2:4` | acorde com outro baixo |
| `\|` | fim do compasso. O motor avisa se a conta não fechar |
| `@pp @p @mp @mf @f @ff` | força, de fraquinho a muito forte |
| `@p>f:8` | cresce de p até f em 8 batidas |
| `C4!` e `C4'` | com acento; bem curtinha |
| `C2:4x8` | 8 notas iguais dentro de 4 batidas |
| `//` | comentário |

Desenhos de acorde: `bloco rolado arpejo onda balanco pulsa valsa marcha`.
Tipos de acorde: nada (maior), `m dim aug 7 maj7 m7 m7b5 dim7 sus2 sus4 add9 madd9 6 m6 9 mmaj7 5`.

### Banda: violino, sopros, bateria

Escreve o nome do instrumento no lugar de `direita:`. As notas são escritas igualzinho. Música antiga, só com piano, sai idêntica.

```
[refrão]
bateria: rock x3 virada
contrabaixo: @pizz @f C2:1 C2 G2 G2 | A1:1 A1 E2 E2 | F2:1 F2 C3 C3 | G2:1 G2 D2 D2 |
piano: @mp (C)3:4 | (Am)3:4 | (F)3:4 | (G)3:4 |
trompete: @f E5:1.5 D5:1/2 C5:2 | C5:1 D5 E5:2 | F5:1.5 E5:1/2 D5:1 C5 | D5:4 |
```

| Nome na linha | Alcance | Serve pra |
|---|---|---|
| `violino` (um só) | G3 a E7 | melodia que canta |
| `violinos` (vários) | G3 a F6 | fundo largo, correria |
| `viola` | C3 a F6 | recheio do meio |
| `violoncelo` | C2 a G5 | melodia grave, emoção |
| `contrabaixo` | E1 a D4 | base. Em banda usa `@pizz` |
| `harpa` | C1 a G7 | brilho, arpejos |
| `flauta` | B3 a D7 | leve, alegre |
| `oboe` | Bb3 a G6 | saudade |
| `clarinete` | D3 a G6 | macio, brincalhão |
| `fagote` | Bb1 a D5 | grave, engraçado |
| `trompete` | E3 a D6 | brilho, chamada |
| `trompa` | A1 a G5 | herói, distância |
| `trombone` | Bb1 a G#4 | peso |
| `tuba` | E1 a E4 | chão dos metais |
| `sinos`, `xilofone` | F5 a C8, F4 a C8 | brilhinho |
| `timpano` | D2 a Bb3 | tambor de orquestra com nota |
| `cordas`, `metais`, `madeiras` | todo | o grupo inteiro: cada nota vai pro instrumento da altura dela |

Nota fora do alcance muda de oitava e sai aviso. Pra duas flautas, escreve `flauta 1:` e `flauta 2:`. Sozinho, `baixo:` continua sendo a mão grave do piano. Ainda não tem saxofone, guitarra, violão, sanfona nem voz: o motor avisa e toca no piano.

**Jeito de tocar**, no meio da linha, vale até mudar:

| Escreve | Faz |
|---|---|
| `@pizz` | beliscado com o dedo (cordas) |
| `@trem` | tremendo, suspense (cordas) |
| `@curto` | notas curtinhas (cordas e sopros). `C4'` faz numa nota só |
| `@arco` | volta ao normal, ligado |

Notas seguidas saem ligadas sozinhas. Pra respirar, põe um silêncio (`-:1/2`). `@p>f:4` cresce até dentro de uma nota comprida.

**Bateria**, três jeitos de escrever:

1. Ritmo pronto, um por compasso: `bateria: rock x3 virada`. Tem `rock pop balada disco funk samba bossa baiao marcha epico jazz valsa metronomo virada pausa`. Depois da virada entra um prato sozinho.
2. Quadradinhos, uma linha por peça. Cada batida tem 4: `X` forte, `x` normal, `o` fraquinho, `.` nada. No chimbal, `o` é aberto. Com barras `|`, o compasso é dividido por quantos quadradinhos tiver (8, 12, 16).
3. Peça por peça, com duração: `bateria: bumbo+chimbal:1/2 chimbal caixa+chimbal! chimbal`

```
bumbo:   X... .... X.x. ....
caixa:   .... X... .... X...
chimbal: x.x. x.x. x.x. x.o.
```

Peças: `bumbo caixa aro chimbal chimbal aberto chimbal pe tom agudo tom grave prato conducao cupula chocalho pandeiro triangulo triangulo abafado cowbell claves`. Linha de bateria mais curta se repete até a parte acabar.

**Pra soar como banda:** melodia em `@f`, acompanhamento em `@p` ou `@mp`. Um instrumento na melodia por vez, os outros respondem quando ela descansa. O contrabaixo anda junto com o bumbo. Piano com `pedal: nao` e notas curtas quando tem bateria. `sala: quarto` pra banda, `salao` pra orquestra. Exemplos 10 a 13.

O som e a leitura da banda moram no `banda.py`. Mexeu nele, roda `python3 testa_banda.py`.

### Partes e vozes

`[nome]` começa uma parte. Dentro dela, `direita:`, `esquerda:` ou qualquer outro nome é uma voz, e todas tocam juntas. Repetir o nome da voz na linha de baixo continua a mesma voz. `[refrão] x2` toca a parte duas vezes, e um `[refrão]` vazio mais adiante repete a primeira.

Se um compasso ficou com batida a mais ou a menos e as mãos têm o mesmo número de barras `|`, o leitor acerta as duas mãos de novo em cada barra.

### Opções

Antes da primeira parte valem pra música toda. Dentro de uma parte valem só nela.

| Opção | Valores |
|---|---|
| `andamento` | batidas por minuto. `60 > 42` muda aos poucos |
| `compasso` | `4`, `3` ou `livre` |
| `som` | `normal`, `abafado` (macio), `brilhante`. Muda só o piano |
| `sala` | `seco quarto sala salao catedral`, do menor eco ao maior |
| `pedal` | só do piano. `sim` (renova a cada compasso), `nao`, `preso`, ou um número de batidas |
| `transpor` | meios tons pra cima ou pra baixo, como `-3` |
| `dura` | só na parte: duração exata em segundos. Manda mais que o andamento |
| `comeca` | só na parte: segundo em que ela entra |
| `repete` | só na parte: quantas vezes toca |
| `titulo`, `final`, `volume`, `humano` | só na música toda. `final` é o tempo do último som morrendo (4), `volume` em LUFS (-17), `humano` é a imperfeição de quem toca (0 a 1) |

### Casar com um vídeo

1. Anota em que segundo cada cena começa.
2. Faz uma parte por cena, com `dura` igual ao tempo da cena.
3. Usa um tema de 3 a 5 notas e repete em todas, mudando velocidade, altura, força e acorde. O exemplo 9 faz isso.
4. Depois de gravar, põe a trilha abaixo da voz. O wav é o melhor pra editar.

### Receitas de emoção

São costumes, não leis. Quem decide é o ouvido dele. Cada uma tem um exemplo pronto na pasta `exemplos`.

| Emoção | Acorde | Velocidade | Altura | Força | Truque |
|---|---|---|---|---|---|
| Tristeza | menor | 50 a 70 | meio | @p | melodia desce por vizinhas, baixo desce junto, abafado, atrasa no fim |
| Dúvida | para no acorde que pede volta | 80 a 95 | meio | @mp | frase sobe e para, silêncio, baixo de relógio, nunca resolve |
| Mistério | menor, com acordes de fora | 100 a 116 em 3 | agudo solto e grave | @p | baixo desce de meio em meio tom, salão |
| Aventura | menor que fecha em maior | 130 a 150 | tudo | @f | baixo 3+3+2 com acento, saltos pra cima, oitavas |
| Medo | notas vizinhas juntas | 76 e acelera | grave e agudo, sem meio | @mf>ff | batida de coração, tudo sobe, susto, silêncio de verdade |
| Calma | maior com 7ª e 9ª | 60 a 76 | meio | @mp | mão esquerda balança igual, abafado |
| Alegria | maior | 120 a 150 | agudo | @mf | notas curtas, sem pedal, brilhante, quarto |
| Esperança | menor que fecha em maior | 72 a 84 | sobe | @p>f | começa vazio e vai enchendo |

Emendar uma emoção na outra: guarda uma nota comum entre a última e a primeira, ou termina a parte num acorde que pede volta (E7 antes de Am) e deixa a próxima responder.

### Mexer na página

Fica na pasta `guia` do projeto (não vai no zip). O endereço é o da página "Piano das emoções": edita e publica no mesmo endereço.

| Arquivo | O que é |
|---|---|
| `modelo.html`, `pagina.js` | o desenho da página, os botões e o texto do pedido pra IA |
| `leitor.js` | lê o script. É o gêmeo da leitura do `piano.py` |
| `tocador.js`, `lame.min.js` | fazem o som no navegador e o mp3 |
| `prepara_pagina.py` | gera `sons-da-pagina.json`, os sons mais leves |
| `monta.py` | junta tudo em `piano-das-emocoes.html` |
| `testes/compara.py` | confere que `leitor.js` e `piano.py` leem igual os 28 scripts de teste. Precisa de `node` |

A banda não existe nesta página: script com violino ou bateria toca certo só no `piano.py` e no Script Lab.

Mudou a leitura num, muda no outro e roda `compara.py`: tudo tem que sair "igual". O botão de salvar o áudio usa a capacidade `downloads` da página, e some pra quem abre pelo link sem conta no Claude. A página toca no máximo 5 minutos.

### Aplicativo de Android

O aplicativo é o **Script Lab**, em `videos/biblioteca3d/script-lab` do MENTORIA-JARVIS (não vem na cópia solta do motor). Mudou a leitura, um som ou o PEDIDO-BANDA.txt, roda `testes/compara.py` e `monta.py` de lá. O aplicativo antigo, só de piano, ficou na pasta `app` do projeto antigo.

### Cuidados

- As duas teclas mais agudas (B7 e C8) têm barulho de madeira forte. Evita.
- Ninguém mediu beleza aqui: a afinação, os estalos e o volume foram conferidos por programa. Quem aprova é ele, ouvindo.
- Manda opções numeradas, de uns 20 a 30 segundos, e espera ele escolher antes de pôr no vídeo.
- Não copia música que já existe. Escreve coisa nova.
