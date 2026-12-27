# Sete meses num submarino nuclear: como é feito

Three.js + modelos do Blender. **A luz é calculada uma vez** no Blender e fica gravada no cenário; no render ela não custa nada.

## Peças
- `blender/pecas.py`: caixas com quina arredondada, canos com curva, sólidos de revolução, válvulas, parafusos, letreiros.
- `blender/corredor.py` → `corredor.blend`: corredor de 12 m (armários, painéis, portas, canos, luminárias, porta estanque redonda).
- `blender/assa.py`: **assador de luz**. Junta tudo, retalha as faces grandes, tira o que nenhuma câmera enxerga, calcula a luz (Cycles, com rebatidas) por vértice e por grupo de lâmpadas (branca / vermelha), tira o chuvisco e grava `cena.bin` + `cena.json`. Também mede a luz numa grade de sondas de 6 lados, usada por gente e objetos que se mexem.
- `js/sub.js`: abre o cenário, liga/apaga cada grupo de luz (`luz(C, branca, vermelha)`), reflexo da própria sala com correção de caixa, sombra do corpo, latas (3 camadas, chão que desce) e estrado.
- `js/tripulante.js`: ator com uniforme (carcela, bolsos e tarja HRYZ ANIMATION desenhados na camisa) e sombra própria (`biblioteca3d/personagens/realistas/sombra_propria.py`).
- `js/pagina.js` + `cenas/*.js`: cada cena devolve `{ dur, quadro(t), atores, foco() }`. Pós em `avenida_tres/js/motor.js`.

## Rodar
```
blender -b --python blender/corredor.py -- corredor.blend
blender -b corredor.blend --python blender/assa.py -- corredor "grupos=luz;luzverm" caixa=-.52,.52,.1,11.9,.06,2.1 passo=.17 corte=.075 am=80 am2=28 "olhos=..."
# ligar corredor.json e corredor.bin em assets/ (fora do GitHub)
node prova.js pasta teste 0.2,2.2 1280 720        # quadros soltos
node tira.js pasta 0 59 cena=teste                # em sequência (o render de verdade)
node passos.js teste                              # instante em que cada pé apoia
```

## Lições
- Letreiro em parede: o eixo X do texto é `(0, -s, 0)`; o contrário sai **espelhado**.
- LED colorido não entra no cálculo da luz (mancha a parede de chuvisco); só brilha.
- Pele perto da lâmpada estoura: a luz das sondas passa por um ombro suave.
- Pálpebra e orelha brancas = falta de sombra própria no rosto. O cabelo não conta como quem faz sombra, senão a testa fica dentada.
- Desfoque: juntar cor + oclusão + distância numa imagem só antes (0,49 s para 0,32 s por quadro).
- Ponto branco no vão do braço = luminária do compartimento de trás. Quando um pixel estoura e a causa não é óbvia, lançar um raio (THREE.Raycaster) nesse pixel e ler o nome do material, em vez de adivinhar.
- Placa com letra: usar `placa()` de `js/sub.js` (imagem com mipmap e anisotropia). Letra modelada em 3D some quando vista de lado.
- Ator em piso elevado: a janela de rastreio do acúmulo temporal conta a partir do pé dele (`POS.ator(pé, peito)`), senão a cabeça fica com imagem dupla.
