# Protótipo de corrida HRYZ

Carro original do canal, feito por script no Blender 4.2. As proporções vêm de protótipos reais de resistência (LMDh/LMH): cabine fechada em gota, para-lamas altos, barbatana e asa com placas laterais. Não usa marca nem pintura de terceiros.

- `forma.py`: perfis da carroceria. `criar_prototipo.py`: monta e exporta. `pintar.py`: gera as 4 pinturas.
- `prototipo_hryz.glb`: carro do jogador. `prototipo_hryz_leve.glb`: rivais.
- Gerar de novo: `blender -b -P criar_prototipo.py -- prototipo_hryz.glb [--leve] [--fotos pasta]`
- Usado em `jogo/autodromo.js`.

Referências: [regras LMDh, IMSA](https://www.imsa.com/news/2020/09/18/lmdh-technical-regulations-confirmed-by-imsa-and-aco-at-le-mans-press-conference/) e [LMH, Dailysportscar](https://www.dailysportscar.com/2020/12/15/endurance-racing-101-part-two-what-is-lmh.html).
