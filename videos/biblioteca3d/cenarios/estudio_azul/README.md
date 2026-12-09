# Estúdio azul-claro com grade

Fundo neutro azul-claro com linhas em grade (chão e parede), névoa até o horizonte e luz clara de estúdio.
```js
import { criarEstudio, textoNoChao, gradeMat } from './estudio.js';
const est = criarEstudio({ scene, renderer, centroX: 20, comprimento: 150, paredeZ: -8 });
est.ajustarSol(centroDoObjeto, meiaLarguraDaSombra);   // a sombra segue o objeto (chame a cada quadro)
est.faixas(30, 5, zDoNumero);                           // fitas no chão a cada 5 m com o número pintado
est.macro(true);                                        // papel milimetrado (2 cm / 10 cm) atrás da ação, para planos de perto
scene.add(textoNoChao('HRYZ ANIMATION', { x, z, alt, larg, eixo: 'z' }));
```
O shader de grade inclui `colorspace_fragment`: sem isso o chão sai escuro e não casa com o fundo (a "Chave quebrada" e o "Triângulo impossível" têm o chão mais escuro por isso).
