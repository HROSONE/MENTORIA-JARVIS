# Carros HRYZ (Blender por script)

Cinco carros originais, com 26 a 33 mil triângulos e menos de 500 KB cada. Marca HRYZ, sem copiar modelo nem logotipo real.

| Arquivo | Carro | No jogo |
|---|---|---|
| `esportivo` | supercarro laranja com aerofólio | `sedan-sports` |
| `formula` | monoposto azul, branco e amarelo, com halo e piloto | `race` |
| `formula_pista` | monoposto elétrico roxo com neon ciano | `race-future` |
| `suv` | SUV de luxo azul-petróleo | `suv-luxury` |
| `jipe` | jipe verde com bagageiro, guincho, snorkel e estepe | `suv` |

- **Gerar:** `BLENDER=<blender 4.2> ./gerar.sh [carro...]`
- **Compactar:** `NODE_MODULES=<pasta com @gltf-transform> node compactar.mjs *.glb`
- **Usar em Three.js:** `carrosGLB.js`: `await preparar(cena)` e depois `criar(cena, nome)`. Devolve a mesma API do kit (rodas, direção, faróis, freio) e `ocupado(bool)`, que mostra o piloto nos monopostos.
- **Peças comuns:** `base.py` (casca, rodas, vidros, asas, halo, piloto, recortes projetados na lataria).

**Medidas:** o tamanho partiu de dados publicados de carros da mesma categoria: [Fórmula E Gen3](https://en.wikipedia.org/wiki/Formula_E_Gen3), [supercarro](https://www.vehiclesizes.com/cars/ferrari/296/296-speciale-coupe-2026) e [jipe curto](https://www.autodeal.com.ph/cars/compare/land-rover+defender+90-19153+vs+jeep+wrangler-162+rubicon-2-door). As do monoposto azul e do SUV são aproximadas, sem fonte confirmada.
