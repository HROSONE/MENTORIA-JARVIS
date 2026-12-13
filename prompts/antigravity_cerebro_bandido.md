# Prompt para o Antigravity: cérebro plástico do bandido (Hryz City)

Copie tudo o que está dentro do bloco abaixo e mande para o Antigravity.

```
Projeto: MENTORIA-JARVIS, jogo Hryz City (pasta jogo/). Trabalhe numa branch nova e não quebre nada que já funciona.

OBJETIVO
Dar ao bandido da missão "Refém na Rotatória" um pequeno CÉREBRO PLÁSTICO: uma rede simples cujas conexões se fortalecem com a experiência e enfraquecem com o tempo, como neurônios. O Gemini Live continua sendo a VOZ dele; o cérebro é o CORAÇÃO: guarda o que ele sente sobre o jogador, muda com a convivência e fica salvo no aparelho, então cada jogador acaba criando um bandido diferente. Esta é só a 1ª etapa (só o bandido). Faça pequeno, limpo e testado.

O QUE JÁ EXISTE (leia antes)
- jogo/negociacao.js: avaliarFala() lê a fala do jogador e detecta temas (calma, empatia, nome, família, garantia, saída, pedido, oferta), ameaça e xingamento. A classe Negociacao guarda a confiança (0 a 100) e decide rendição ou pânico. instrucaoBandido() é o roteiro dele para o Gemini Live.
- jogo/missao.js: _aoFalaParaBandido() aplica a fala, mostra o toast de confiança, ajusta o rosto (_ajustarRostoBandido) e manda para o Live um prefixo entre colchetes vindo de _estadoParaModelo(), hoje "[Confiança do bandido X%]". Também há o gancho de tiros (Armas.aoAtirar) na missão.
- jogo/npcs_ia.js: sessões do Gemini Live e a legenda, que já remove texto entre colchetes e palavrões.
- Regras de voz já combinadas: ele não fala palavrão, não lê colchetes nem rubricas e não anuncia a emoção ("tô com medo"); a emoção aparece só no jeito de falar. Mantenha tudo isso.

1) NOVO MÓDULO jogo/cerebro.js (só lógica: sem Three.js e sem DOM, para dar para testar no Node)
Exporte a classe CerebroPlastico com:
- SENTIDOS (entradas, cada uma de 0 a 1): falou_calmo, empatia, falou_da_familia, deu_garantia, ofereceu_saida, pediu_refem, ameacou, xingou, atirou_perto (tiro do jogador a menos de ~15 m do bandido), apontou_arma (jogador mirando nele), chegou_perto_rapido, ficou_longe_quieto, policial_perto, silencio_longo (muitos segundos sem conversa).
- EMOÇÕES (saídas, de 0 a 1): confianca, medo, raiva, curiosidade, cansaco.
- PESOS: uma matriz sentidos × emoções com valores iniciais sensatos (ex.: ameacou aumenta medo e raiva e baixa confiança; falou_da_familia aumenta confiança e curiosidade; atirou_perto aumenta muito o medo).
- perceber(sentido, intensidade, agora): registra um estímulo. As emoções mudam pelos pesos, e o PESO usado se fortalece um pouco (plasticidade hebbiana: w += taxa × entrada × emoção resultante, com limite máximo). Assim, se o jogador sempre fala da família e isso sempre dá certo, essa ligação fica mais forte; se o jogador vive ameaçando, a ligação ameaça→raiva cresce.
- atualizar(dt): esquecimento lento. As emoções voltam devagar ao repouso, e os pesos voltam devagar ao valor inicial (ele perdoa e muda com o tempo). O cansaco sobe devagar com a duração do cerco.
- memorias: guarde no máximo 5 lembranças curtas e marcantes com o horário (ex.: "atirou perto", "falou da filha", "ameaçou de morte"), com peso que também decai.
- intencao(): devolve uma palavra derivada das emoções: 'render-se', 'negociar', 'desconfiar', 'fugir' ou 'atacar' (atacar só como tom de voz; não crie novas mortes nem tiros).
- salvar() e carregar(): JSON no localStorage com a chave 'hryz_cerebro_bandido_v1', sempre dentro de try/catch (no modo anônimo pode falhar e o jogo precisa seguir normal). Ao começar uma missão nova, ele lembra do jogador pela última vez (ex.: se levou tiro, começa com mais medo), mas com tudo bem enfraquecido.
- resumoParaModelo(): texto CURTO, só com números, para ir entre colchetes, ex.: "[C42 M70 R15 Q30 K20 lembra:atirou-perto]". Use números e códigos, nunca palavras de emoção por extenso: o Live tende a ler palavras de emoção em voz alta.

2) LIGAR NA MISSÃO (jogo/missao.js)
- Crie o cérebro quando a missão começa (carregar) e salve quando ela termina (rendição, pânico, falha ou saída).
- Em _aoFalaParaBandido(): mande para o cérebro os temas que avaliarFala() já detecta (calma→falou_calmo, familia→falou_da_familia etc.) e a ameaça ou o xingamento.
- Nos ganchos de tiro e mira da missão: atirou_perto e apontou_arma. Pela distância jogador-bandido: chegou_perto_rapido e ficou_longe_quieto. Policial perto e silêncio longo pelo tempo.
- A Negociacao continua decidindo a vitória (rendição) como hoje. O cérebro só AJUSTA: com raiva alta o ganho de confiança de cada fala cai até 40%; com medo muito alto + ameaça, o pânico fica mais fácil; com confiança do cérebro alta, o ganho sobe até 25%. A missão precisa continuar vencível só conversando.
- _estadoParaModelo(): passe a mandar a confiança de sempre + resumoParaModelo().
- _ajustarRostoBandido(): use as emoções (medo→rosto assustado, raiva→grito, confiança alta→rosto mais calmo).

3) ENSINAR O GEMINI A LER O ESTADO (jogo/negociacao.js, instrucaoBandido)
Acrescente à instrução: "As mensagens podem trazer entre colchetes o seu estado interno em números: C confiança, M medo, R raiva, Q curiosidade, K cansaço (0 a 100), e 'lembra:' com o que você lembra do jogador. Use isso só para escolher o tom e o que dizer: com M alto a voz treme e você fala rápido; com R alto você fica ríspido, mas sem palavrão; com K alto você suspira e fala devagar; se lembrar de algo, pode mencionar o fato ('você atirou perto de mim da última vez'), nunca os números. NUNCA leia os colchetes, números ou códigos em voz alta e nunca diga o nome da emoção." Confira que a legenda continua tirando os colchetes.

4) PAINEL DE TESTE (só para o dono)
Com ?cerebro no endereço, mostre num canto da tela 5 barrinhas (C, M, R, Q, K), a intenção e as lembranças, atualizando ao vivo. Sem ?cerebro, nada aparece. Com ?cerebrozero, apague o cérebro salvo e comece do zero.

5) DESEMPENHO (o jogo roda no celular)
Nada pesado por quadro: o cérebro só recalcula em eventos e no máximo 4 vezes por segundo no atualizar(). São poucos números; nada de bibliotecas de IA.

6) TESTES
- Crie jogo/testes/cerebro.test.mjs (roda com node) cobrindo: o peso usado fica mais forte depois de estímulos repetidos; o esquecimento leva emoções e pesos de volta ao repouso; salvar e carregar funcionam e falham sem quebrar sem localStorage; resumoParaModelo() sai curto e sem palavras de emoção.
- Jogue a missão: ela continua vencível só conversando; ameaçar duas vezes ainda leva ao pânico; sem chave do Gemini as falas prontas ainda funcionam; nenhum erro no console.
- No fim, me diga o que mudou em cada arquivo, como ligar o painel (?cerebro) e o que você não conseguiu testar.

FORA DESTA ETAPA (não faça agora): levar o cérebro para os policiais e os NPCs da praça, aprendizado entre jogadores diferentes, ou qualquer modelo de IA pesado.
```
