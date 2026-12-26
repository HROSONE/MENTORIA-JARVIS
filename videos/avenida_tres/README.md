# Avenida vazia: motor próprio de Three.js + llvmpipe (teste de 10 s)

Um plano de 10 s só em Three.js: o Henrizinho (`davi.glb`, com esqueleto e andar capturado de pessoa real) anda pela avenida ao pôr do sol. Nada é calculado no Blender na hora do render.

**Medido** (4 núcleos, sem placa, 1920x1080, fila do filme pausada): cerca de 1,4 a 1,6 s por quadro com 2 trabalhadores.

## O que o motor faz
- `js/luz.js`: o que não se mexe só é iluminado **uma vez**. A sombra da cidade é um mapa grande e parado (6144x8192); a do ator é um mapa pequeno que anda com ele. A luz rebatida vem pronta de uma grade 3D (`luz.bin`, feita pelo RAIO com `SONDA`).
- `js/motor.js`: a cena é desenhada **uma vez** por quadro (cor + profundidade) e oclusão, foco de lente, brilho, cor e contorno liso saem dessa imagem. O pós padrão do Three.js (GTAOPass, BokehPass) desenha a cena de novo em cada efeito.
- `avenida_leve.py` (Blender, roda uma vez): emagrece o cenário de 7,6 milhões para 1,6 milhão de triângulos (menos folhas e maiores, galhos dizimados, miudeza menor que 1 ponto some, junta por material e por trecho da rua).

## Lições
- No llvmpipe quem manda no tempo é **a conta da luz por ponto** (cena de 0,69 s cai para 0,22 s sem luz) e, em plano aberto, o número de triângulos.
- Oclusão em meia resolução: ler a profundidade no centro do ponto e apagar de perto (< 2,6 m), senão marca os triângulos da roupa.
- `scene.environment` alto deixa cabelo e olho brancos: usar `envMapIntensity` 0,05 a 0,12 no ator.
- Exportar GLB com WEBP falha no Blender 4.2 com imagem já empacotada: usar `AUTO`.

## Usar
`node prova.js pasta 0,2.5,5 1920 1080 "crono=1"` (quadros soltos com tempo por etapa) · `node render.js --saida pasta` · `python3 som.py som.wav`. `avenida.glb` e `luz.bin` ficam fora do GitHub (66 MB); refazer com `avenida_leve.py` a partir da avenida de `sozinho_no_mundo`.

## Ondas que vibram (moiré): causa e correção
- **Sombra**: afastar o ponto pela normal antes de consultar o mapa e usar média contínua de 4x4 pontos. Sorteio fixo na tela vira trama.
- **Desfoque**: mesmo desenho de amostras em todos os pontos e um segundo passe curto.
- **Detalhe menor que um ponto da tela** (asfalto, portas de enrolar): `motor.js` junta os quadros em sequência, alinhados pela profundidade; o ator usa o deslocamento dele e a história é descartada onde havia algo na frente (sem isso aparece um pé fantasma).
- Por causa disso, renderizar com `tira.js` (quadros em sequência; ao pular o tempo, a página aquece 8 quadros). `?junta=0` desliga.
- Conferir sempre em movimento: quadro do meio contra a média dos vizinhos alinhados. Quadro parado não mostra esse defeito.
