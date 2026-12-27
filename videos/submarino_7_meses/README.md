# Sete meses num submarino nuclear: como é feito

Three.js + modelos do Blender. **A luz é calculada uma vez** no Blender e fica gravada no cenário; no render ela não custa nada.

## Peças
- `blender/pecas.py`: caixas com quina arredondada, canos com curva, sólidos de revolução, válvulas, parafusos, letreiros.
- `blender/corredor.py` → `corredor.blend`: corredor de 12 m (armários, painéis, portas, canos, luminárias, porta estanque redonda).
- `blender/assa.py`: **assador de luz**. Junta tudo, retalha as faces grandes, tira o que nenhuma câmera enxerga, calcula a luz (Cycles, com rebatidas) por vértice e por grupo de lâmpadas (branca / vermelha), tira o chuvisco e grava `cena.bin` + `cena.json`. Também mede a luz numa grade de sondas de 6 lados, usada por gente e objetos que se mexem.
- `js/sub.js`: abre o cenário, liga/apaga cada grupo de luz (`luz(C, branca, vermelha)`), reflexo da própria sala com correção de caixa, sombra do corpo, latas (3 camadas, chão que desce) e estrado.
- `js/tripulante.js`: ator com uniforme (carcela, bolsos e tarja HRYZ ANIMATION desenhados na camisa) e sombra própria (`biblioteca3d/personagens/realistas/sombra_propria.py`).
- `js/pagina.js` + `cenas/*.js`: cada cena devolve `{ dur, quadro(t), atores, foco() }`. Pós em `avenida_tres/js/motor.js`.

- `blender/base.py`: materiais e peças comuns das salas. Salas: `rancho`, `controle`, `chuveiro`, `escotilha`, `comandante`, `tubos`, `quarto9`. Casas da família: `casa.py` (`sala`, `mae`, `portao`, `banheiro`).
- `blender/fora.py`: submarino por fora, 150 m. `blender/corte.py`: casa de bonecas com 13 salas; `blender/capa.py`: metade da frente do casco, que some.
- `blender/mini.py` + `js/povo.js`: tripulante de 3 mil triângulos; os clipes viram quadros prontos e são desenhados por instância (34 pessoas na casa de bonecas).
- `js/corte.js`: `montarCorte()`, `C.acende('cozinha', 1)` liga uma sala de cada vez.
- `js/mar.js`: `fundo()` (névoa, raios, cáustica, partículas), `tona()` (ondas, espuma no casco, esteira, céu de foto), `submarino({ caustica, algas, some })`.
- `js/objetos.js`: os três papéis da irmã (`brilho` acende "pai", `dobra`), pão, pratos, frutas, cesta, caneca, ponteiros, porta do forno, tampa da escotilha, cortina, vapor.
- `cenas/ver.js`, `objs.js`, `vercorte.js`, `vermar.js`: só para conferir. `cenas/a1.js`: abertura.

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
- Peça redonda com perfil desenhado de cima para baixo fica com a face para dentro e o assador a joga fora (sumiram botões e relógios). `roda()` agora vira sozinha.
- Parede desenhada duas vezes no mesmo lugar sai preta na luz gravada: uma divisória, um dono.
- A luz gravada entra pelo caminho do reflexo: sem `scene.environment` a sala fica preta. Luz de fora (sol do mar) é zerada dentro das salas.
- Mexer em `location` e ler `matrix_world` logo depois, sem `view_layer.update()`, devolve zero: o sofá desabou por isso.
- Triângulo sem área grava normal (0,0,0) e vira NaN; a fotografia do reflexo espalha o NaN e a sala inteira sai **preta** (aconteceu no prédio). `abrir()` troca a normal zero por "para cima".
- `Math.pow` de número levemente negativo também dá NaN: sempre `Math.max(0, x)`.
- Parar a fila: matar a árvore inteira (`xargs` e `node` ficam órfãos se só o pai morrer) e nunca subir duas filas juntas.

## Gestos (`js/gestos.js`)
- `sentar(D, t, { chao })`: `chao` é a altura do piso em andar alto, senão a perna procura o térreo.
- `caneta(D, l, alvo, { d, t })`: a caneta passa pela pinça e pela curva entre polegar e indicador, e a **ponta** encosta no alvo (a mão é que se ajusta).
- `tocaDedo(D, l, alvo, ...)`: indicador esticado encosta na tela ou no botão, os outros recolhidos.
- Mão que segura celular: dedos para a **direita** da tela (mão esquerda), palma atrás, indicador esticado; conferir de que lado cada mão entra no quadro antes de afinar a pose.
- `seguraFolha`, `agarra`, `pega`, `leva`, `fixa`: folha com dedos atrás e polegar na frente, cilindro sem furar, ponto de pega, alvo do pulso, pé preso.

## Do roteiro ao arquivo final
1. `linha.py`: prende cada plano às palavras (`palavras.json`) e escreve `linha.json`. `=nome` repete um plano já feito (`desde`, `limpa=1`).
2. `./fila.sh pasta nomes...`: dois renders por vez, continua de onde parou, `.ok` quando o plano fecha.
3. `som.py saida.wav --trilha echoes`: voz, um efeito por ação (partes 1 a 8 e fecho) e trilha baixa; `--so-efeitos` para conferir.
4. `monta.py pasta som.wav video.mp4`.
