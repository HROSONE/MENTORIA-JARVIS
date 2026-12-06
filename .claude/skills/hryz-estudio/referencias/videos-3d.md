# Short 3D em Three.js (o jeito que funciona)

Exemplo completo e recente: `videos/camara_ar/` (moto do Blender, fundo azul, câmara de ar que deforma, raio-x, 8 planos, 37 s).
Outros: `elevador/`, `trex_corrida/`, `lucas_poder/` (nível cinema, com pós), `mestres_gravidade/`.

Motion design (2D em canvas + 3D por cima, narrado por voz sintética): `videos/como_faco/`.
- O canvas 2D é a tela principal.
- O Three.js renderiza numa camada transparente (`alpha: true`), que entra no 2D com `drawImage(R.domElement, 0, 0, W, H)`.
  - Sempre passar `W, H`, senão a prévia em 540×960 sai pela metade.
- Planos sem 3D ficam baratos: ~0,1 s por quadro.

## Esqueleto de um projeto
```
videos/<nome>/
  index.html      # importmap do three@0.160.0; window.__setTime(t), window.__frame(t), window.__total, window.__ready
  js/cena.js      # criarMotor() do core, construir(), atualizar(t), efeitos(t), PLANOS e TOTAL
  render.js       # require('../core/render').renderizar(__dirname)
  quadros.js      # require('../core/quadros').capturarQuadros(__dirname)   (stills em instantes soltos)
  montar.sh       # exec bash "$(dirname "$0")/../core/montar.sh" --acabamento padrao "$@"
  roteiro.md      # tabela tempo · o que aparece · fala (o dono narra)
```

## O vídeo é uma função do tempo
- `atualizar(t)` posiciona tudo (objetos, deformações, câmera) só a partir de `t`. Sem estado acumulado, para que qualquer quadro possa ser
  renderizado em qualquer ordem e em vários navegadores.
- **Planos:** a lista `PLANOS = [{ id, t0, t1 }]` e `plano(t)` decidem o que aparece. A câmera é um `switch` por plano com `lerp` +
  `suave()` entre duas posições (push-in, pull-out, órbita), mais o `tremor(cam, t, a)` do core.
- **Efeitos de corte:** `efeitos(t)` devolve `flash` (clarão branco) e `subs` (borrão de movimento com subamostras perto dos cortes). O
  `capturar` do core junta as subamostras.
- **Raio-x:** trocar os materiais por um `MeshBasicMaterial` claro e transparente (guardar o original em `userData.mat0`) e desenhar as
  linhas-chave como `TubeGeometry` emissivo com `setDrawRange` animado (o laço que "se desenha").
- **Objeto deformável** (ex.: a câmara de ar): uma curva fechada de pontos de controle → `CatmullRomCurve3(..., 'centripetal')` →
  `getSpacedPoints(N)` → seção achatada em volta da curva, com a geometria atualizada a cada quadro (`BufferAttribute` +
  `computeVertexNormals`). As formas são funções (`anelDeitado`, `anelPuxado`, `preso`) misturadas por `suave(inv(a, b, k))`.
- **Herói legível:** borda de luz via `onBeforeCompile` (fresnel somado no fim do fragment shader), peças que tapam a ação escondidas ou
  transparentes só nos closes.

## Comandos
```bash
cd videos/<nome>
W=540 H=960 node quadros.js /tmp/pasta/q 1.5 5 10 20     # stills rápidos para revisar
node render.js --saida /tmp/quadros --ate 119              # teste de 4 s para o dono
node render.js --saida /tmp/quadros --trabalhadores 2      # vídeo inteiro (~0,5 s/quadro com llvmpipe); pula quadros já feitos
ffmpeg -f lavfi -i anullsrc=r=48000:cl=stereo -t <dur> silencio.wav   # quando o vídeo vai sem som (o dono narra)
bash montar.sh /tmp/quadros silencio.wav /tmp/saida.mp4
```
- O `render.js` **retoma de onde parou**: arquivos `fNNNNN.jpg` que já existem são pulados, e dá para trocar opções no meio.
- Folha de contato: um script Pillow que cola os quadros (veja `sheet.py`, ou faça um rápido em Python).
- Entrega: MP4 até ~20 MB (o celular do dono não baixa 70 MB). Mandar com o SendUserFile; nunca commitar MP4.

## Lições de direção que custaram caro
- Câmera de frente para a roda escondia a ação atrás do para-lama → ângulo 3/4, de cima ou de baixo, conforme o ponto-chave.
- Pessoa em silhueta tapando a câmera → o dono pediu "só os objetos"; personagem só se for o assunto.
- O dono descreveu a ação ("a câmara deitada, por cima do pneu, puxando por trás"): seguir exatamente a descrição física dele, depois
  conferir se não atravessa nada (a carenagem fica acima do pneu: entra pela frente, por baixo do bico).
- Whip pan muito forte deixa alguns quadros só com o fundo: usar giro menor ou cortar no meio do giro.
- Ilusão de ponto de vista (triângulo impossível): a câmera tem que ficar **exatamente** na linha que liga as duas pontas; para mostrar o vão,
  a vista boa é **perpendicular** a essa linha e escolhida para que ela fique **vertical** na tela 9:16 (direção da câmera ⟂ linha e com a
  projeção da linha = "para cima"). Vista de lado "comum" deixa a linha na diagonal e não cabe no vertical.
- Órbita para testar hipóteses: girar em volta do **centro da peça naquele momento** (ex.: peça achatada fica no plano da ponta, não no centro
  original), senão ela sai do quadro. Placa vista exatamente de lado some: parar o giro antes (~55°).
- Texto/carimbo no chão fica espelhado quando a câmera passa para trás: esconder no plano que é visto de trás.
- Mão de luva procedural (chave_quebrada): a pose de pinça foi achada por **busca em Node** (o `objetos.js` roda no Node com o three de
  `videos/node_modules`; script fora da pasta não acha o pacote 'three', então importe só o módulo do projeto). Posicionar a mão pelo
  ponto de pinça + eixo indicador→polegar + direção da palma (`segurar`), não pelo pulso.
- Metal (cromo, latão) com o RoomEnvironment fica escuro num estúdio claro: gere o reflexo de uma cena própria (esfera em degradê claro +
  caixas de luz brancas, `ambienteEstudio()`).
- Furo que deixa ver o que está dentro (rasgo da chave): nenhuma peça cheia pode tapar por trás (a tampa do aro precisa ser anel);
  túnel escuro curto com lado de dentro (BackSide) e o objeto de dentro na frente dele.
- Correia de relógio (toro) atravessava o mostrador: conferir peças pequenas com um plano bem fechado antes do render.
- **Ácaros (dez/2026), realismo com vários mundos numa cena só:** cada mundo (micro em mm, quarto, estúdio, lavanderia, varal) é um `Group` que liga por plano; a luz que fica dentro do grupo apagado não conta. `RoomEnvironment` (PMREM) num quarto realista **estoura tudo**: usar só em estúdio/objeto e baixar `envMapIntensity` (0,35) onde ficar; **exposição por plano** (`renderer.toneMappingExposure` num mapa por id) acerta o que a luz sozinha não acerta.
- **Bicho que tapa a câmera:** esconder, a cada quadro, os figurantes a menos de X da câmera (atualizar os bichos *depois* de posicionar a câmera).
- **Pessoa deitada sob edredom:** braços em A-pose furam tudo; levar as mãos por IK para o lado da pelve e **encolher as mãos (escala 0,01)** enquanto estão sob o pano; o edredom é um campo de altura das cápsulas dos ossos, desfocado e com folga (+3 cm). No `dobrar` do esqueleto `game_engine`, x positivo = flexão para a frente (queixo para baixo).
- **Vidro de porta de máquina:** uma caixa inteira atrás do aro tampa o tambor; furar a frente (`ExtrudeGeometry` com `holes`) e usar vidro quase invisível (opacidade 0,07). `IcosahedronGeometry` não é indexada: depois de deformar, as normais ficam facetadas; usar `SphereGeometry`. Água de tambor: segmento de círculo (corda reta), não fatia de pizza.
- **Render:** micro com GTAO + DOF a 1080×1920 ≈ 6 s/quadro por trabalhador (4 em paralelo ≈ 1,5 s/quadro efetivo).

