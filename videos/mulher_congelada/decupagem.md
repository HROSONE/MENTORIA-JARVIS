# Decupagem (1080×1920, 30 qps, 1.073 quadros)

Regra: nada parado, nenhum movimento de câmera repetido em seguida, estúdio azul primeiro e cenário depois. Tempos presos às palavras em `linha.json`.

| cena | fala | o que se vê | câmera |
|---|---|---|---|
| c1 | Essa mulher congelou | rosto de gelo, olhos abertos (gancho) | macro que desenrosca e recua |
| c2 | até ficar dura igual uma tábua | corpo rígido ao lado da tábua, no estúdio azul | recua girando |
| c3 | e acordou conversando | o gelo estoura e ela fala | avança no rosto |
| c4 | Ela tinha 19 anos | jaqueta vermelha, número 19 aceso | sobe em volta |
| c5 | e o carro dela caiu numa vala de noite | o carro derrapa e afunda na neve | baixa, acompanha a batida |
| c6 | num frio de 30 graus negativos | termômetro despenca e a placa congela | mergulho no número |
| c7 | Ela andou 3 quilômetros... | caminha encolhida; a casa acesa lá longe | sobe da bota e gira para trás |
| c8 | Só que caiu bem na frente da porta | tropeça e cai de lado | desce junto com ela |
| c9 | Ficou ali seis horas, com os olhos abertos | a lua corre, a neve cobre, olhos abertos | aproxima até os olhos |
| c10 | a agulha quebrava no braço dela | a agulha enverga e quebra | macro lateral |
| c11 | O coração batia só oito vezes | coração real nas costelas de gelo, uma batida só | órbita que abre |
| c12 | pensavam em cortar as pernas dela | visão dela: pernas geladas e os médicos | sobe dos pés aos rostos |
| c13 | Aí esquentaram o corpo devagar | bolsas laranja, o azul vira cor de gente | de cima, girando e descendo |
| c14 | perto do meio-dia ela já estava falando | relógio, e ela tagarelando | chicote para baixo e recuo |
| c15 | Voltou pra casa só com bolhas | dedos mexendo, sorriso | foco sobe dos dedos ao rosto |
| c16 | E hoje ela não pega mais estrada... porque... | chave na mão, a geada fecha o vidro e o rosto volta a ser o de c1 | avança de fora para dentro |

## Refazer
1. `python3 faz_texturas.py <tex da atriz> ../biblioteca3d/... <npz> <saida>` (peles normal, gelo, degelo) e PNG de `blender/tex/*.webp`.
2. `bash fila.sh c1 ... c16` (RAIO) · 3. `python3 som.py voz.wav som.wav` · 4. `python3 monta.py <quadros> som.wav saida.mp4`.

Trocar a voz: transcrever com tempo por palavra, `voz/aperta.py`, `linha.py`, e renderizar de novo só as cenas que mudarem de tamanho.
