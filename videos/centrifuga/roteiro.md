# Centrífuga: ontem e hoje (plano de cenas e decupagem, para aprovação)

Short vertical 1080×1920, 30 fps, cerca de 45 s, sem narração e sem legendas (o mesmo formato do Short da decomposição; trocar se o dono pedir). Render em Three.js.

## A história (um protagonista: o tubo de sangue)
Uma amostra de sangue precisa ser separada. Em 1900, uma mão gira a manivela de uma centrífuga de latão; hoje, uma mão de luva fecha a tampa de uma máquina que faz tudo sozinha. Os dois tubos terminam com as mesmas camadas, e a câmera mergulha dentro do tubo para mostrar o que é cada uma.

Estrutura (Premissa, Previsão, Tragédia, Concerto):
- **Premissa:** o sangue "vermelho e inteiro" entra no aparelho.
- **Previsão:** em 1900 é braço e paciência; hoje é botão.
- **Tragédia (o momento de tensão):** a máquina moderna é carregada com um tubo sem par do outro lado, detecta o desequilíbrio e para sozinha. A mão coloca o tubo que faltava e ela gira.
- **Concerto:** o tubo sai em camadas e a câmera entra nele.

## O que é fato (com fonte)
| O que aparece | Fonte |
|---|---|
| Centrífuga de laboratório de manivela, c. 1900: base de madeira, manivela com cabo de madeira, suporte para **dois tubos de vidro** dentro de **tubos de latão**. É a referência do modelo antigo. | [Whipple Museum, Cambridge, nº 6688](https://collections.whipplemuseum.cam.ac.uk/objects/15507) |
| Miescher usou uma centrífuga simples em 1869 para isolar material do núcleo de glóbulos brancos; de Laval fez o separador contínuo de creme em 1877; Svedberg inventou a ultracentrífuga em 1925 | [Eppendorf, "A short history of centrifugation"](https://www.eppendorf.com/es-en/lab-academy/life-science/cell-biology/a-short-history-of-centrifugation/) |
| As primeiras centrífugas de hematócrito eram de manivela; as elétricas vieram no começo do século XX | [The Blood Project, "Spun hematocrit"](https://www.thebloodproject.com/cases-archive/spun-hematocrit/postcript) |
| Centrífuga de bancada de hoje: rotor basculante para até 24 tubos de coleta, tampa que trava sozinha, desliga sozinha se a carga estiver desequilibrada, reconhece o rotor | [Thermo Megafuge 8](https://www.thermofisher.com/order/catalog/product/75007211), [Fisher, centrífugas de bancada](https://fishersci.ie/ie/en/browse/90180033/Benchtop-Centrifuges) |
| Camadas depois de centrifugar: plasma amarelo em cima (~55%), camada branca fina de glóbulos brancos e plaquetas (< 1%), glóbulos vermelhos embaixo (~45%). No tubo com gel, o gel fica entre o líquido e as células | [News-Medical, separação do sangue](https://www.news-medical.net/whitepaper/20230113/Everything-about-blood-separation.aspx), [patente US4159896A](https://patents.google.com/patent/US4159896A/en) |

Cuidados para não mentir na imagem:
- **Sem números de velocidade na centrífuga antiga.** Não achei fonte para a rotação de uma de manivela; ela só aparece girando rápido com a mão.
- No visor da moderna, só números comuns de rotina (ex.: "4000 RPM" e "10:00"), sem marca real; a marca na tampa é **HRYZ ANIMATION**.
- As porcentagens das camadas são valores típicos, variam de pessoa para pessoa; por isso não aparecem escritas, só na proporção do tubo.

## Visual
- **1900:** bancada de madeira escura, lampião a querosene, frascos de vidro, papel e caneta-tinteiro, luz quente e baixa. A mão é uma **silhueta escura com borda de luz** (o estilo preferido do dono), com punho de camisa e colete.
- **Hoje:** o **estúdio azul-claro com grade** do canal (o do avião de cordão), branco e limpo, luz fria. A mão é a **mão de luva** da biblioteca (`biblioteca3d/objetos/mao_luva.js`).
- **Ligação entre as épocas:** um calendário de parede "1900" no laboratório antigo e o visor digital na moderna. Texto só diegético.
- **Dentro do tubo (final):** em escala de célula: discos vermelhos empilhados no fundo, glóbulos brancos e plaquetas na faixa fina, e o plasma amarelo-palha translúcido em cima.

## Decupagem (12 planos, ~45 s)
| # | Tempo | Função | Plano e ângulo | Lente | Movimento e motivo | Luz e foco | Transição |
|---|---|---|---|---|---|---|---|
| 1 | 0–2,5 s | **Gancho:** a imagem mais forte. O tubo de vidro girando quase deitado, o sangue se separando em faixas diante dos olhos | plano detalhe, lateral, acompanhando o tubo | grande-angular macro | a câmera gira junto com o rotor (o tubo fica parado na tela, o mundo passa borrado atrás) | o tubo nítido, contra a luz; o resto em borrão de movimento | o giro desacelera e "rebobina" (whip pan ao contrário) |
| 2 | 2,5–5 s | Onde estamos: laboratório de 1900 | plano geral curto, 3/4 de cima | 35 mm | grua descendo do lampião até a bancada | lampião quente; calendário "1900" na parede | corte no movimento |
| 3 | 5–8 s | A amostra: a mão encaixa o tubo de vidro no tubo de latão | close, por cima do ombro | 50 mm | push-in lento no encaixe | o sangue vermelho-escuro brilha no vidro | corte na ação |
| 4 | 8–11 s | O esforço: a mão gira a manivela, cada vez mais rápido; os tubos sobem até ficar deitados | plano médio, contra-plongée (a máquina "ganha força") | 28 mm | órbita de 90° em volta da centrífuga | borda de luz na mão; latão reluzindo | — |
| 5 | 11–14 s | O tempo passando: o lampião baixa, o relógio de bolso avança, o braço continua girando | plano detalhe do relógio de bolso → recua até a mão | 85 mm | pull-out | foco passando do relógio para a manivela | **match cut:** a manivela girando vira o rotor moderno girando, no mesmo lugar da tela |
| 6 | 14–17 s | Hoje: o mesmo gesto, outro mundo | plano geral, estúdio azul-claro com grade | 35 mm | dolly lateral revelando a centrífuga branca com HRYZ ANIMATION na tampa | luz fria, chão de grade | corte seco |
| 7 | 17–21 s | A carga: a mão de luva coloca os tubos de tampa colorida no rotor basculante, um de cada lado | plongée de cima, dentro da máquina | 24 mm | descida vertical até os encaixes | brilho nas tampas coloridas | corte na ação |
| 8 | 21–25 s | **Tragédia:** a tampa trava (clique), a máquina acelera e de repente para; o visor pisca "DESEQUILÍBRIO" | close do visor → plano médio da máquina tremendo | 50 mm | push-in no visor quando ele pisca | o visor vermelho é o único ponto quente do quadro | raccord de olhar (a mão volta para dentro) |
| 9 | 25–28 s | A correção: a mão coloca o tubo que faltava no lado vazio, de frente para o outro | detalhe de cima | 35 mm | travelling curto seguindo o tubo | foco no par de tubos | corte seco |
| 10 | 28–33 s | O giro de hoje: os 24 tubos sobem juntos, visor "4000 RPM" e "10:00" contando; vê-se pela janela da tampa | plano médio, ângulo baixo pela janela | 28 mm | órbita lenta de 180° | luz estroboscópica fria girando pela janela | o contador chega a 0:00, bip |
| 11 | 33–38 s | O resultado lado a lado: o tubo de vidro de 1900 e o tubo de plástico de hoje, com as mesmas camadas | plano detalhe dos dois tubos, à altura dos olhos | 100 mm | push-in até o tubo moderno | os dois tubos contra luz; fundo dividido (madeira à esquerda, azul à direita) | mergulho para dentro do tubo |
| 12 | 38–45 s | **O que é cada camada:** a câmera desce pelo plasma amarelo, atravessa a faixa branca de glóbulos brancos e plaquetas e chega aos discos vermelhos no fundo; recua até o tubo girando como no plano 1 | macro "impossível" dentro do tubo | grande-angular | travelling vertical para baixo, depois pull-out rápido | cada camada com a sua cor; profundidade de campo curta | **loop:** o último quadro casa com o primeiro |

## Som (sem música, sem narração)
- **1900:** catraca e engrenagem da manivela (acelerando), tique do relógio de bolso, chiado baixo do lampião, vidro tilintando no latão.
- **Hoje:** clique da trava, motor elétrico subindo de tom, bip de alarme no desequilíbrio, bip de fim; vidro e plástico encaixando.
- **Dentro do tubo:** só um "whoosh" grave e curto em cada camada.
- Gravações reais da biblioteca (BigSoundBank e Kenney) com a mesa de som do projeto; síntese só para impactos curtos.

## O que reaproveito da biblioteca
- Estúdio azul-claro com grade: `biblioteca3d/brinquedos/aviao_elastico/` e `chave_quebrada/js/cena.js`.
- Mão de luva com dedos articulados: `biblioteca3d/objetos/mao_luva.js`.
- Núcleo de render: `videos/core/`.
- **Faço do zero:** centrífuga de manivela de 1900 (modelo da peça do Whipple Museum), centrífuga de bancada moderna com rotor basculante, tubos de vidro e de coleta com tampa colorida e gel, laboratório de 1900 (bancada, lampião, calendário, relógio de bolso) e as células dentro do tubo.
