# Formigas e cenário do Short "trilha de formiga"

Tudo é desenhado por código (Python, numpy, Pillow) no motor RAIO, sem Blender e sem arquivo .glb. 1 unidade = 1 cm.
As imagens em `previas/` mostram como cada cena deve ficar.

## Onde está cada coisa
- `formiga.py`: modelo da formiga, peça por peça. `pecas(0)` = close com pelos, `pecas(1)` = perto, `pecas(2)` = multidão.
- `anda.py`: o andar. `Bando` anima várias formigas, `separa` impede que uma atravesse a outra.
- `cenario.py`: terra, pedrinhas, capim, folhas secas e fundo desfocado (`monta`, `malha_chao`, `ceu_jardim`). Texturas em `tex/`.
- `cenas.py`: cenas paradas prontas: quintal, dedo, imagina, antena, cheiro, buraco.
- `cenas_teste.py` e `filme.py`: as cenas em movimento do Short. `fila.sh` lista todas, com os tamanhos.
- `mao.py`, `pele_tex.py`: a mão e a pele. `raio_.py`: ligação com o motor. `monta_filme.py`, `pecas.py`: montagem e legenda.

## Antes de rodar
1. O RAIO precisa estar instalado (`videos/biblioteca3d/raio/pacote/LEIA.md` do repositório MENTORIA-JARVIS). `raio_.py` procura em `~/.local/share/raio` e usa o `raio-avx512`; em processador sem AVX-512, troque `MOTOR` na última linha para `raio-avx2`.
2. Os scripts usam a pasta fixa `/home/user/w`. Crie e aponte `mj` para o repositório, que tem a mão e a fonte:
   `mkdir -p /home/user/w/g && ln -s CAMINHO/DO/MENTORIA-JARVIS /home/user/w/mj`
   `fila.sh` e `folha.sh` esperam este código em `/home/user/w/f`.
3. Python com numpy e Pillow.

## Usar
- Uma cena parada: `python3 cenas.py quintal 540 960` (sai em `/home/user/w/pv_quintal.jpg`).
- Uma cena em movimento: `python3 filme.py D1 1080 1920 1 1`. As cenas J e K precisam de `VAI=1` antes.
- A primeira vez demora mais, porque cria as texturas em `/home/user/w/cache_*.pkl`. Apague esses arquivos se mudar uma textura.

As músicas, os sons e a narração do Short não estão neste pacote.
