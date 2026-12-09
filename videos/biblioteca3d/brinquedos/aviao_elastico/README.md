# Avião de brinquedo de cordão torcido

Aviãozinho de balsa e espuma cujo cordão elástico já vem torcido (supermola). Metros; +x = frente, +y = cima.

```js
import { criarAviao, criarCordao, GANCHO_FRENTE, GANCHO_CAUDA } from './aviao.js';
import { voar, estadoEm } from './voo.js';
const aviao = criarAviao();               // { grupo, helicePose(ang, rps), asa }
const cordao = criarCordao();             // { grupo, atualizar(espinha[], { rh, passo, fase, nos, raioMult }) }
const voo = voar({ voltas: 240, v0: 2.8, y0: 1.35, gama0: 0, empuxo0: 0.02 });   // pré-calculado, 240 Hz
const e = estadoEm(voo, s);               // { x, y, z, th, psi, rps, ang, n (voltas que restam), chao }
```
- `voo.js` é matemática pura (roda no Node). Massa 10 g, asa 0,0306 m², planeio ~6:1, velocidade de equilíbrio 2,8 m/s. Poucas voltas = lançamento fraco que mergulha; muitas voltas = voo longo e suave. Distâncias do vídeo saem **do modelo**, não de medida no brinquedo real.
- O cordão é um tubo que enrola em hélice (`rh` = raio, `passo` = comprimento de uma volta, `nos` = amassados). Aproximar os dois ganchos dá folga; esticar reduz o raio.
- A marca HRYZ fica na face de cima da asa (lida de trás para a frente).
Usado em `videos/aviao_elastico/`.
