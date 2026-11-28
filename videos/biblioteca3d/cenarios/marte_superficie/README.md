# Marte — Superfície, Desfiladeiro e Terraformação (`1400 m × 1400 m` + Horizonte `14 km`)

Cenário planetário de Marte feito no Blender 4.0 (`criar_marte_superficie.py`) a partir de dados reais em domínio público da NASA e do USGS Astrogeology (`gerar_terreno_marte.py`).

![Vista do solo na Bacia Jezero-Ares olhando para o Desfiladeiro e Montanhas](previas/marte_chao.webp)
![Vista aérea do corredor do Desfiladeiro rumo ao Biodomo](previas/marte_canion.webp)

## Fontes Oficiais da NASA / USGS Utilizadas
- **NASA MGS MOLA / ESA MEX HRSC Blended Global DEM** (USGS Astrogeology, 200 m/px): macro-altimetria regional e horizonte até 14 km.
- **NASA Viking Orbiter Colorized Global Mosaic MDIM 2.1** (NASA AMES / USGS): modulação regional de albedo marciano.
- **NASA MRO HiRISE `PIA24420`** (*Jezero Crater Dunes & Bedrock*, NASA/JPL-Caltech/UArizona): dunas basálticas escuras e crosta poligonal ferruginosa.
- **NASA MRO HiRISE `PIA19303`** (*Jezero Crater Aeolian Ripples*): ondulações eólicas reais para o normal map tangente e `marte_detalhe_normal.jpg`.
- **NASA Mars 2020 Perseverance Mastcam-Z `PIA26481`** (*Observation Rock*): textura fotográfica natural de rocha marciana nas 6 famílias de rochas e no Arco Natural.
- **NASA MSL Curiosity Mastcam `PIA17944`** (*The Kimberley, Gale Crater*): estratos sedimentares e regolito ocre-ferrugem.

## Arquivos Exportados
| Arquivo | Conteúdo |
|---|---|
| `marte_terreno.glb` (9,7 MB) | `MarteTerreno` (`321 × 321`, `1400 m`), `MarteHorizonte` (anel até `14 km` com vulcão-escudo estilo Olympus Mons) e `ArcoMarciano` |
| `marte_rochas.glb` (70 KB) | `RochaMarte0`…`RochaMarte5` com textura real Perseverance `PIA26481` |
| `marte_estruturas.glb` (504 KB) | `RoverMarte6x6` (6 rodas articuladas), `NucleoBiodomo`, `UsinaGeotermica`, `ExtratorAquifero` e `TorreMagnetosfera` |
| `rochas_marte.json` | 2.506 rochas instanciadas + alturas niveladas das bases |
| `marte_detalhe_normal.jpg` | Detalhe eólico HiRISE `PIA19303`, repete a cada `5 m` |
| `fobos.jpg` | Textura craterizada para Fobos e Deimos no céu |

## Reproduzir
```bash
/usr/bin/python3 gerar_terreno_marte.py
blender -b -P criar_marte_superficie.py -- --render previas --amostras 32
```
