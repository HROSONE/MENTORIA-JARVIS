## A ideia da direção
- **O silêncio é o vilão.** Quase todo som vem de uma coisa só por vez: a gota, a roda, o despertador. A trilha só abre no céu (f9), na chuva (g7) e no final (m9).
- **Três imagens que voltam:** a **bolsa de soro** (a5, k13, m7), a **escada** no mesmo quadro, primeiro ele não consegue e depois sobe (b16, k4), e o **olho dele em macro**, que abre o vídeo e recebe as três luzes (a1, l12).
- **A estrela baixinha** aparece em f9 e f10 sem destaque nenhum. Não pode ter brilho extra, seta ou som: quem reparar, reparou.
- **Lúcia e o porteiro nunca mostram o rosto.** Só mãos, costas e silhueta.
- **Cor:** hospital cinza-azulado, cidade com sol pálido, escola quente. O **roxo do moletom** é a cor dele, e o vermelho quase não aparece.
- **Escuro que se enxerga:** nas cenas de noite, luz de lua azul e rosto sempre legível.
- **Nada de assustar com pessoa morta.** As cortinas fechadas e a porta fechada dizem tudo.

## O Henrizinho
É o mesmo menino dos 7 dias sem dormir. Partes 1 a 4: pijama de hospital, com camisa e calça, de pantufa azul (o modelo dele não tem pés por baixo do tênis). Partes 5 a 13: moletom roxo por cima. Da parte 11 em diante, capacete e lanterna na mochila.

## Fatos conferidos
As falas de "vida real" foram comparadas com as fontes do roteiro. Uma precisa de ajuste:
- **c3:** a fonte da luz que apaga em um dia (The Straight Dope) é uma coluna de jornal respondida por um colaborador, que chama o número de "meu palpite". Não é um estudo. Trocar "Um estudo feito pros Estados Unidos calculou" por **"Uma conta feita pros Estados Unidos mostrou"**.
- Duas páginas não abriram aqui (resgate da Croácia e o artigo sobre coma). As duas informações foram confirmadas em outras fontes: o código de seis e três luzes em https://en.wikipedia.org/wiki/Alpine_distress_signal, e a diferença entre coma e sono em https://frontiersin.org/articles/10.3389/fnhum.2015.00105/pdf.

## Estado da produção
- **Prontos:** quarto do hospital (`cenas_hospital.py`), corredor e escada (`cenas_predio.py`), pijama com pantufa, moletom roxo (`faz_moletom.py`, `roupas.moletom(A, pos, giro)`).
- **Cena atuada pronta para receber a voz:** a6 (olha a bolsa, depois a porta).
- O moletom segue o esqueleto, sem simular pano: economiza uns 3 minutos por cena. O pijama ainda é simulado (`leito()` usa uma cópia leve da cama).
- Luz perto dele sempre com `reflete=False`: com reflexo ligado o cabelo castanho vira cobre.
- `CENAS=<pasta>` diz ao `estudio.py` onde estão as cenas deste vídeo.
- **Bichos** (`faz_bichos.py` prepara, `bichos.py` anima): `Galinha(pontos, andado)` e `Onca(pontos, andado)` seguem um caminho com o pé plantado; gestos em `.K` (bica, vira, inclina, asas / abaixa, cabeca, orelha, chicote). Provas: cenas `gb` e `gc`.

### Situação em 25/12/2026
- **Cenas montadas (prévia conferida):** avenida e mercado (`cenas_cidade.py`, `cenas_mercado.py`), pátio da escola (`cenas_escola.py`: f5 f6 g7 h1 h2), onça (`cenas_onca.py`: i1 i2 i3 i6 a i10), telhado (`cenas_telhado.py`: h6 h7 n5 f9 f10 l7 a l12) e biblioteca (`cenas_bib.py`: f7a f7b h4 h5 j1 j3 j4 j6 j7 l4).
- **Acertos pequenos a fazer:** f7b, sorriso não aparece ("casa nova" pede alegria); h4, a calça fura a barra do moletom no quadril e o corpo parece flutuar 2 cm.
- **Próximo:** cozinha da escola (g1 g3 g4 g8 g9), corredor da escola (h3), caixa-d'água (g5 g6), g10 e f8; depois hospital, casas, rua à noite e o final.
- `interior.py` = biblioteca (`biblioteca(hora, mapa, colchonete, regras)`, `no_mapa(lon, lat)` dá o ponto do mapa no chão). Texturas: `tex_interior.py <pasta com uf.json (malha do IBGE) e paises.json (Natural Earth)>`.
- Gestos novos em `cenas_bib.py`: `dedo` (ponta do indicador exata num ponto), `risco` (traço de caneta que cresce), `tomba` (cai de costas), `livro_aberto`.
