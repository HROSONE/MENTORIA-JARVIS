#!/usr/bin/env python3
"""ROTEIRO de "Arroz soltinho": gera roteiro.md (com tempos e cenas) e narracao.md (só a fala). Uso: python3 roteiro.py
Cada batida: (parte ou '', fala, segundos só de imagem e som depois da fala, cena, câmera). Tempo = palavras / RITMO + respiro; muda com a voz gravada."""
RITMO = 2.72
B = [
("INÍCIO · A prévia", "Olha isso. Grão por grão, sem grudar nenhum.", 2.0, "Um garfo levanta o arroz pronto e os grãos caem um a um, com vaporzinho. É a cena da capa.", "Bem de perto, câmera lenta, subindo junto com o garfo"),
("", "Agora olha esse aqui.", 2.2, "Uma colher levanta um bloco de papa. Ele treme e cai inteiro no prato: PLOF.", "Corte seco, mesmo enquadramento, para comparar"),
("", "Mesma cozinha, mesmo arroz, mesma panela. O que separa um do outro são cinco erros.", .8, "Os dois pratos lado a lado. Na geladeira, cinco ímãs grudam em fila, todos virados de costas: PLEC, PLEC, PLEC.", "Recua dos pratos e gira até a geladeira"),
("", "Quatro eu vou te mostrar no caminho. O quinto eu só conto no final, porque ele pega até quem já sabe fazer.", 1.0, "Os quatro primeiros dão uma tremidinha, doidos para virar. O quinto fica quieto.", "Aproxima devagar do ímã 5"),
("", "E a gente tem um prazo. São onze e vinte, o almoço é meio-dia, e tem gente aqui que já sentou na mesa com a colher na mão.", 1.2, "Relógio da parede em 11:20. O Henrizinho espera sentado, de colher em pé. A mãe dele amarra o avental.", "Do relógio desce até o rosto dele"),
("", "Então bora. Quarenta minutos, do pacote até o prato.", 1.0, "A mãe bate as mãos e a bancada se ilumina.", "Passa rápido da mesa para a bancada"),

("MEIO 1 · Os ingredientes", "Você vai precisar de cinco coisas. Só cinco.", 1.0, "Bancada limpa, vista de cima, com cinco espaços vazios.", "De cima, descendo"),
("", "Uma xícara de arroz branco, aquele do grão comprido. No pacote vem escrito agulhinha.", 1.8, "O arroz cai na xícara e a mão passa a faca reta por cima para nivelar.", "De lado, na altura da xícara"),
("", "Duas xícaras de água. Guarda essa conta, que ela é a mais importante do vídeo: um de arroz, dois de água.", 1.2, "A mesma xícara enche duas vezes. Na bancada: 1 xícara de arroz, 2 de água.", "Gira em volta das três medidas"),
("", "Uma colher de sopa de óleo.", 1.4, "O fio de óleo enche a colher até a borda.", "Bem de perto, luz atravessando o óleo"),
("", "Dois dentes de alho.", 1.4, "O alho rola e a lâmina deitada amassa: TRAC. A casca solta.", "Corte no impacto"),
("", "E uma colher de chá de sal. Rasa, tá? Não é montanha.", 1.4, "Colher com um montinho exagerado; o dedo passa e nivela.", "De perto, de frente"),
("", "Quer cebola? Pode. Um quarto dela, bem picadinha, entra na panela um pouco antes do alho.", 1.0, "Uma cebola entra rolando na bancada, como convidada de última hora. O Henrizinho já fica com o olho cheio d'água.", "Acompanha a cebola rolando"),
("", "E a panela? Uma média, de fundo grosso, e com tampa que feche bem. Fundo fino esquenta num ponto só e queima bem no meio.", 1.4, "Duas panelas vistas por baixo com calor em cores: a fina com uma mancha vermelha no meio, a grossa toda por igual.", "Passa por baixo das duas panelas"),
("", "Isso dá pra umas três pessoas. Se vier mais gente, é só dobrar tudo e pegar uma panela maior.", 1.0, "Os ingredientes prontos, enfileirados. O Henrizinho conta três nos dedos e aponta para ele mesmo três vezes.", "Sobe e abre para mostrar a bancada toda"),
("", "Só um aviso: essa conta é do arroz branco. O integral e o parboilizado pedem mais água e mais tempo. Aí quem manda é o pacote.", 1.0, "Três montinhos: branco, dourado e marrom. Os dois últimos fazem fila atrás do relógio.", "Desliza pelos três montinhos"),
("", "E já aparece o primeiro erro: medir no olho.", 1.2, "O ímã 1 vira na geladeira. Uma mão despeja água direto da chaleira, sem medir.", "Aproxima rápido do ímã e volta"),
("", "Um pouquinho a mais de água parece que não é nada. Só que ela não some. Ela entra no arroz, e o arroz vira papa.", 1.6, "Panela cortada ao meio: a água sobra, os grãos incham, estouram e grudam.", "Entra na panela pela lateral"),
("", "E de menos também dá ruim. Fica duro no meio, e o fundo gruda na panela.", 1.4, "O garfo bate num grão e ele sai pulando, durinho: TIC.", "Segue o grão que pula"),
("", "Por isso você escolhe uma xícara e usa a mesma pra tudo. Pode ser até um copo. O que não pode é trocar no meio.", .9, "Xícara, copo e caneca em fila; duas saem de cena e uma fica.", "Desliza de lado"),

("MEIO 2 · O preparo", "Primeira coisa: coloca a água pra esquentar. Ela vai entrar quente na panela, pra não esfriar tudo na hora H.", 1.4, "Chaleira no fogo, chama azul acende.", "Da chama sobe até a chaleira"),
("", "E agora a briga que divide família: precisa lavar o arroz?", 1.4, "Duas mãos disputam a peneira. O Henrizinho olha para um lado e para o outro.", "Vai e volta entre os dois lados"),
("", "Quando você lava, a água fica branca assim. Isso é um pozinho de amido que tava solto do lado de fora do grão.", 2.0, "Água cristalina caindo no arroz e ficando leitosa em redemoinho.", "De cima, girando com a água"),
("", "Todo mundo aprendeu que é esse pozinho que gruda. Só que uns cientistas testaram isso. Três tipos de arroz, lavado e sem lavar.", 1.0, "A bancada vira laboratório: três tipos de arroz em duas fileiras.", "Passa voando pelas fileiras"),
("", "E sabe quanto mudou? Quase nada.", 2.0, "As duas fileiras viram pratos iguais. A mãe para, de boca aberta, com a peneira na mão.", "Aproxima do rosto dela. Meio segundo de silêncio"),
("", "Porque o que gruda de verdade não tá do lado de fora. Tá aqui dentro.", 1.6, "GRANDE CENA: a câmera mergulha num grão, que vira um túnel de cristal cheio de amido.", "Mergulho sem corte, da mão até dentro do grão"),
("", "É um amido que vaza enquanto o grão cozinha. E cada tipo de arroz solta de um jeito. Tem arroz que nasceu pra grudar, tipo o de sushi.", 1.6, "O grão aquece e solta fios brilhantes que puxam outro grão. Surge um sushi.", "Gira em volta dos dois grãos"),
("", "O nosso é o comprido, que fica mais soltinho. Então lava se você quiser.", 1.2, "O grão de agulhinha, comprido e firme, separado dos outros. Um joinha para quem lava, outro para quem não lava.", "Sai do grão e volta para a cozinha"),
("", "Mas se lavar, tem que escorrer direito, uns dez minutos na peneira. Arroz encharcado não refoga, ele cozinha antes da hora.", 1.4, "Gotas pingam da peneira. O relógio corre. Um grão encharcado cozinha sozinho, sem graça, no canto da panela.", "Das gotas até o relógio"),
("", "Enquanto ele escorre, pica o alho bem miudinho.", 3.0, "Faca balançando rápido na tábua. O alho vira pedacinhos.", "Rente à tábua, acompanhando a faca"),

("MEIO 3 · A panela", "Onze e trinta e dois. Panela no fogo médio, óleo, e espera um minutinho.", 2.2, "Relógio em 11:32. O óleo corre pelo fundo e brilha.", "De cima, dentro da panela"),
("", "Alho.", 2.6, "O alho cai e chia. Borbulhas em volta de cada pedacinho.", "Bem de perto, câmera lenta"),
("", "Esse barulho é o melhor som de uma cozinha brasileira, e ninguém me convence do contrário.", 1.6, "O vapor do alho atravessa a casa. O Henrizinho, lá da mesa, vira a cabeça na mesma hora.", "Voa com o cheiro da panela até a mesa"),
("", "Deixa só começar a dourar. Se ficar marrom ele amarga, e aí amarga o arroz inteiro.", 1.0, "Três alhos lado a lado: branco, dourado e queimado. O do meio ganha um brilho.", "Desliza pelos três"),
("", "Agora sim, o arroz.", 2.4, "O arroz cai em cascata na panela.", "A câmera cai junto com os grãos"),
("", "E olha o segundo erro chegando: jogar a água logo em seguida. Segura essa mão.", 1.2, "O ímã 2 vira. A mão já vem com a chaleira e freia no ar.", "Aproxima rápido da chaleira"),
("", "Primeiro você mexe por dois minutos. Dois minutos de relógio.", 2.6, "O timer HRYZ é girado para 2:00. A colher de pau roda o arroz.", "Gira junto com a colher"),
("", "Cada grão vai ganhando uma capinha de óleo. No começo ele tava todo embolado. Agora ele corre sozinho.", 1.2, "Os grãos ficam brilhantes e escorregam uns sobre os outros.", "Bem de perto, rente ao fundo"),
("", "Escuta só.", 3.0, "Só o som do arroz raspando no fundo, igual areia. O Henrizinho encosta a orelha no ar, de olho fechado.", "Parada quase total, avançando devagar"),
("", "Esse barulhinho de areia é o sinal. Pode vir a água, quente, de uma vez só.", 3.4, "A água cai e uma nuvem de vapor explode para cima.", "Contra a luz da janela, subindo com o vapor"),
("", "Viu essa nuvem? É por isso que a gente joga virado pra lá, com o rosto longe da panela.", 1.2, "A mãe se inclina para trás enquanto o vapor sobe e embaça a janela.", "De lado, mostrando a distância dela"),
("", "Sal. Uma mexida pra espalhar. E prova um tiquinho dessa água, com cuidado que tá pelando. Ela tem que tá salgadinha.", 1.4, "O sal cai, a colher dá uma volta. A mãe sopra, prova e faz sinal de positivo.", "Do sal sobe até o rosto dela"),
("", "Gostou de mexer? Que bom, porque essa foi a última vez.", 1.4, "A colher de pau é tirada da panela, em câmera lenta, como uma despedida.", "Acompanha a colher indo embora"),

("MEIO 4 · O fogo", "Terceiro erro, o campeão do Brasil: ficar mexendo.", 1.4, "O ímã 3 vira. A mão do Henrizinho aparece de fininho, com outra colher.", "Por trás dele, na altura da mesa"),
("", "Quando você mexe, o grão quebra e solta aquele amido na panela toda. É assim que se faz risoto. Risoto é maravilhoso, mas hoje não.", 1.4, "Os grãos se esfregam e viram creme. Um prato de risoto passa e é empurrado para fora.", "De perto, girando com o creme"),
("", "Então tampa, deixa uma frestinha, fogo médio, e larga essa colher.", 1.6, "A tampa pousa torta. A mãe tira a colher da mão do Henrizinho.", "Desce com a tampa"),
("", "A frestinha tem motivo. Com a panela toda fechada nessa hora, a espuma sobe e lambuza o fogão inteiro.", 1.6, "Ao lado, uma panela toda tampada: a espuma ergue a tampa e escorre: TSSS.", "Desce com a espuma até a chama"),
("", "Nos primeiros minutos parece que deu errado. Parece uma sopa. Calma, tá certinho.", 1.6, "Borbulhas grandes. O Henrizinho espia, preocupado.", "De cima, por cima do ombro dele"),
("", "Agora vem ver o que tá acontecendo lá dentro.", 1.8, "GRANDE CENA: a panela se abre ao meio, em corte, com o fogo embaixo.", "Atravessa a parede da panela"),
("", "A água tá entrando em cada grão, e ele vai engordando. E o vapor precisa subir, então ele vai abrindo caminho no meio do arroz.", 2.4, "Grãos crescendo em tempo acelerado. Túneis de vapor sobem brilhando entre eles.", "Sobe por dentro de um túnel de vapor"),
("", "Uns sete minutos depois, ele chega em cima e aparecem uns furinhos. É o arroz te avisando que a água de cima acabou.", 1.6, "A câmera sai por um furinho: a superfície toda cheia de buraquinhos soltando vapor.", "Sai do túnel e abre para o alto"),
("", "Na mesma hora: fogo baixo, o mais baixo que tiver. Tampa fechada. E mais oito minutos.", 1.8, "O botão gira, a chama encolhe. A tampa fecha: CLOC. Timer em 8:00.", "Botão, chama, tampa, timer: quatro cortes"),
("", "Fogão elétrico ou cooktop demora mais pra esfriar. Então abaixa um pouquinho antes.", 1.0, "Um cooktop ainda vermelho, apagando bem devagar.", "Rente ao vidro do cooktop"),
("", "E não abre pra dar uma olhadinha. É o vapor que tá terminando o serviço, e cada vez que você abre, ele vai embora.", 1.6, "A mão do Henrizinho chega na tampa. O pano de prato da mãe estala do lado: PAF. Ele assobia, disfarçando.", "Rente à bancada, seguindo a mão"),
("", "Tocou o timer? Enfia um garfo até o fundo e abre um espacinho. Ainda tem água, mais dois minutos. Secou, desliga.", 1.8, "Garfo abrindo uma fresta: o fundo sequinho. O botão gira até apagar o fogo.", "Desce com o garfo até o fundo"),
("", "E se provar e tiver duro, sem desespero. Três colheres de água quente por cima, tampa, fogo baixo e mais três minutinhos.", 1.0, "A mãe morde um grão e faz careta. Três colheradas caem como chuva.", "Do rosto dela até as gotas"),
("", "E se virou papa? Papa não volta a ser soltinho. Mas vira bolinho de arroz, e aí ninguém reclama.", 2.2, "O bloco de papa do começo volta, cabisbaixo. Corta: bolinhos dourados estalando. O Henrizinho rouba um.", "Corte casado: o bloco vira o prato de bolinhos"),

("MEIO 5 · O descanso", "Onze e cinquenta. A casa inteira já tá cheirando. E é aqui que quase todo mundo põe tudo a perder.", 1.2, "Relógio em 11:50. O Henrizinho flutua de leve atrás do cheiro, como em desenho.", "Segue o vapor até o nariz dele"),
("", "Quarto erro: servir na hora.", 1.2, "O ímã 4 vira. O prato já vem voando para a panela.", "Aproxima rápido do ímã"),
("", "Agora o grão tá mole por fora, e o fundo tá mais molhado que em cima. Se mexer, quebra.", 1.2, "Panela em corte: azul embaixo, claro em cima. Um grão se parte.", "Desce do topo até o fundo da panela"),
("", "Então deixa quietinho. Fogo desligado, tampa fechada, dez minutos. A umidade se espalha sozinha e o grão firma.", 1.6, "O azul se espalha por igual, devagar. Os grãos ficam firmes.", "Recua devagar"),
("", "Quer um truque de vó? Pano de prato limpo entre a panela e a tampa. Ele segura as gotinhas que iam pingar de volta no arroz. Só com o fogo desligado, hein?", 1.6, "Gotas se juntam na tampa e o pano bebe todas. As pontas do pano ficam presas em cima, longe da boca do fogão.", "De dentro da panela, olhando para a tampa"),
("", "Dez minutos dá pra arrumar a mesa, lavar a louça, se inscrever no canal...", 1.6, "Três cortes rápidos: pratos, espuma, e o Henrizinho apertando um botão vermelho na mesa.", "Um movimento diferente em cada corte"),
("", "Ou ficar olhando pra panela, né?", 2.6, "O Henrizinho e a panela, frente a frente. O sol anda na parede. Só o tique-taque.", "Aproxima dos dois, bem devagar"),

("FIM · O arroz pronto", "Meio-dia em ponto.", 3.2, "A tampa sobe e o vapor toma a tela inteira.", "De frente, contra a luz"),
("", "Nada de colher. Garfo, de levinho, de baixo pra cima.", 3.2, "Os grãos caem em câmera lenta, um por um, com a luz da janela atrás.", "Volta exatamente à cena de abertura"),
("", "Olha isso. Igualzinho ao do começo.", 2.4, "O prato servido, branquinho e soltinho.", "Gira em volta do prato"),
("", "Aí é só chamar os amigos dele: um feijãozinho, um bife acebolado e um ovo com a gema mole por cima.", 3.0, "O feijão escorre pelo arroz, o bife pousa, a gema estoura e desce dourada.", "Bem de perto, um pouso atrás do outro"),
("", "Um pra dois. Dois minutos refogando. Quinze no fogo, sem mexer. Dez descansando. Acabou.", 1.4, "Quatro imagens rápidas, uma para cada número.", "Quatro cortes no ritmo da fala"),
("", "", 2.4, "O Henrizinho dá a primeira garfada, congela e arregala os olhos. A mãe ri.", "Aproxima do rosto dele"),
("FIM · A reviravolta", "Opa. Faltou o quinto erro.", 1.0, "O ímã 5, ainda de costas.", "Aproxima devagar do ímã"),
("", "Sobrou arroz, né? O certo é guardar na geladeira em até uma hora. Mas aí a gente deixa na panela, com um foguinho bem baixinho, só pra manter quente. É rapidinho.", 1.6, "A mão acende a chama. A mãe sai de cena, conversando. O timer fica ali, parado no zero.", "Fica na panela enquanto ela sai"),
("", "", 4.4, "Silêncio. O relógio dispara. Um fiozinho de fumaça sai pela tampa.", "Aproxima da tampa, sem pressa"),
("", "Tá sentindo esse cheiro?", 1.8, "Mãe e Henrizinho param de mastigar e se olham. A mãe corre e desliga o fogo.", "Do rosto de um para o do outro"),
("", "", 2.6, "A tampa sobe. Fumaça. No fundo, um disco preto. O garfo bate nele: TOC, TOC.", "De cima, igual à revelação do arroz bonito"),
("", "Quinto erro: sair de perto.", 1.4, "O ímã 5 vira. Está queimadinho nas bordas.", "Corte seco"),
("", "É... às vezes isso pode acontecer.", 1.6, "Os dois olham para a câmera com cara de culpa. O Henrizinho dá um sorrisinho. Corta.", "De dentro da panela, olhando para eles"),
]
def mm(t): t = int(round(t)); return f'{t // 60}:{t % 60:02d}'
def gera():
    t = 0; L = []; partes = []; n = 0
    for p, f, r, c, k in B:
        w = len(f.replace('...', ' ').split()); n += w; d = w / RITMO + r
        if p: partes.append([p, t, 0])
        partes[-1][2] = t + d; L.append((p, f, c, k, t, d)); t += d
    return L, partes, t, n
TOPO = """# Arroz soltinho: roteiro do vídeo longo

**Formato:** 16:9, tudo em 3D numa cozinha clara. **Duração prevista:** {T} ({n} palavras, com respiro para os sons da cozinha). O tempo exato sai da sua gravação.

**A ideia:** são cinco erros que estragam o arroz. Quatro aparecem ensinando. O quinto fica escondido desde o começo, e o vídeo inteiro prepara a piada: a panela queimada no final **é** o quinto erro.

## Quem aparece
- **A mãe do Henrizinho** cozinha.
- **O Henrizinho** está com fome e quer mexer em tudo. É ele que dá pressa, graça e reação ao vídeo.
- **O timer da HRYZ** aparece em todas as etapas. No final ninguém liga ele. É a pista.
- **Os cinco ímãs da geladeira** são o placar: um vira a cada erro.

## Títulos
1. **Arroz soltinho: 5 erros que estragam tudo** (o meu preferido)
2. **Como fazer arroz soltinho SEMPRE (sem erro)**
3. **Seu arroz vira papa? É por causa disso**

**Capa:** o garfo levantando o arroz soltinho de um lado, e a panela preta queimada do outro. Texto curto: "O 5º ERRO". Não entrega que a queimada é do final.

## A receita que o vídeo ensina
| O que | Quanto |
|---|---|
| Arroz branco agulhinha | 1 xícara |
| Água quente | 2 xícaras (a mesma xícara) |
| Óleo | 1 colher de sopa |
| Alho | 2 dentes |
| Sal | 1 colher de chá rasa |

| Etapa | Fogo | Tempo |
|---|---|---|
| Lavar (se quiser) e escorrer | - | 10 min |
| Esquentar o óleo | médio | 1 min |
| Dourar o alho | médio | menos de 1 min |
| Refogar o arroz | médio | 2 min |
| Cozinhar com a tampa entreaberta, sem mexer | médio | uns 7 min, até aparecerem os furinhos |
| Terminar com a tampa fechada | baixo | 8 min |
| Descansar com a tampa fechada | **desligado** | 10 min |

Você falou "tempo de forno": usei o **fogo do fogão**, que é como se faz esse arroz.

## Partes
"""
FIM = """
## Som
- **Sons da cozinha em primeiro plano:** faca, alho chiando, arroz raspando igual areia, nuvem de vapor, tampa, garfo no fundo queimado. Só gravação real.
- **Trilha:** leve e brincalhona, bem baixa, trocando a cada parte. **Some de vez** quando a panela é esquecida: só o tique-taque. Mando opções para você escolher.

## Fatos conferidos
- **Lavar quase não muda o quanto o arroz gruda:** teste com arroz glutinoso, de grão médio e jasmim. O que gruda é a amilopectina, que vaza no cozimento, e o tipo do arroz pesa mais. [The Conversation](https://theconversation.com/do-you-need-to-wash-rice-before-cooking-heres-the-science-204692), sobre o [estudo de 2019](https://pubmed.ncbi.nlm.nih.gov/30236691/). É um estudo só, por isso a fala diz "uns cientistas testaram".
- **Grão comprido fica mais seco e soltinho; o curto gruda:** [Wikipedia, Rice](https://en.wikipedia.org/wiki/Rice).
- **1 de arroz para 2 de água quente, a mesma xícara, 12 a 15 minutos, mais 1 ou 2 se o fundo estiver molhado, e descanso tampado:** [Catraca Livre](https://catracalivre.com.br/gastronomia/arroz-soltinho-sem-panela-eletrica-como-acertar-a-agua-e-o-tempo-na-panela-comum/). Ela descansa 5 minutos; outras receitas vão até 10, e usei 10.
- **Refogar de 2 a 3 minutos, até brilhar:** [Correio](https://www.correio24horas.com.br/em-alta/como-fazer-arroz-branco-e-soltinho-passo-a-passo-infalivel-sem-erro-para-iniciantes-1126).
- **Pano entre a panela e a tampa segura as gotas:** [America's Test Kitchen](https://www.americastestkitchen.com/articles/5359-wrap-your-pot-lid-with-a-kitchen-towel). No vídeo, só com o fogo desligado.
- **Sobra na geladeira, de preferência em até 1 hora:** [Food Standards Scotland](https://www.foodstandards.gov.scot/consumers/food-safety/at-home/rice).
- **Sem fonte, é prática de cozinha:** quantidade de óleo, alho e sal, "dá para três pessoas" e a dica do cooktop. A receita não foi testada na panela por mim.
"""
def salva():
    L, P, T, n = gera(); o = TOPO.format(T=mm(T), n=n)
    for p, a, b in P: o += f'- **{mm(a)} a {mm(b)}** · {p}\n'
    o += '\n---\n\n**Como ler:** em negrito está a sua fala. Embaixo vem o que aparece e o que a câmera faz.\n'; nar = '# Arroz soltinho: só a sua fala\n\nLeia como quem conversa na cozinha. Uma linha em branco é uma pausa curta. Errou? Repete a frase inteira e segue, que eu corto depois. Não leia os títulos.\n'
    for p, f, c, k, t, d in L:
        if p: o += f'\n## {p}\n'; nar += f'\n## {p}\n'
        o += f'\n**{mm(t)}** ' + (f'· **{f}**' if f else '· *(sem fala)*') + f'  \n{c}  \n*Câmera: {k[0].lower() + k[1:]}.*\n'; nar += f'\n{f}\n' if f else ''
    open('roteiro.md', 'w').write(o + '\n---\n' + FIM); open('narracao.md', 'w').write(nar)
if __name__ == '__main__':
    L, P, T, n = gera(); print(mm(T), n, 'palavras', round(sum(b[2] for b in B)), 's de respiro', len(B), 'batidas'); [print(' ', p, mm(a), mm(b)) for p, a, b in P]
    print('batida mais longa', max((round(x[5], 1), x[1][:40]) for x in L), '| ímãs:', [(mm(x[4]), x[1][:22]) for x in L if 'erro' in x[1].lower()])
    salva()
