# Traje espacial HRYZ do Henrizinho
`traje_espacial.glb` (4,9 MB, 171 mil triângulos): tecido com gomos e dobras, botas com sola, luvas (a mão dele engrossada), capacete de vidro com casco e lanternas, caixa do peito com tela e botões, mangueiras, mochila de oxigênio com antena. Usa os mesmos 53 ossos do `davi.glb`: qualquer animação dele serve.

- Refazer: `python3 malha.py traje.npz` (numpy, scipy, scikit-image) e `blender -b --python criar_traje.py -- traje.npz traje_espacial.glb [foto]`.
- No Three.js: `vestirTraje(D, { poeira, reflexo, sol })` em `videos/marte_volta/js/traje.js`. Troca os ossos, põe a marca (peito e costas), o pó nas botas, o reflexo do cenário no vidro e esconde o corpo por baixo.
- `criarOlhar(D)` (mesmo arquivo): gira os olhos de verdade, sem mexer a cabeça.
- Afastar braços e pernas ao animar (`abre()` em `marte_volta/js/pagina.js`): o traje é mais grosso que o corpo.
