# 10 nascimentos mais estranhos do reino animal (longo 16:9)

A narração é do dono (17min34 gravados, cortados para 9min43 sem mudar nenhuma palavra que ficou). A gravação **não tem o encerramento** do roteiro ("Então me conta nos comentários…"); o vídeo fecha com os dez bichos numerados e a pergunta na tela.

## Direção
- **Contagem de 10 a 1**, com o número pequeno no canto e o nome grande na entrada de cada bicho; troca de bicho em chicote.
- **Foto real** para mostrar o animal, **3D** para o que ninguém filma (o parto, o corpo por dentro, a rã extinta) e **gráfico 2D** para comparações e números.
- **Todo lugar é o lugar de verdade:** Amazônia em foto da NASA; Eungella e Alcatrazes com relevo e satélite reais. Imagem de outro lugar nunca leva o nome do lugar.
- **Música baixa** (~20 dB abaixo da voz) e uma faixa por trecho; voz sem tratamento.

## Como refazer
1. Mídia (fora do git): fotos em `midia/orig` → `python3 placas.py <pasta>`; modelos em `modelos/`; créditos em `creditos.md`.
2. `python3 linha.py && python3 usados.py` (planos e quadros 3D necessários).
3. `node render.js --cena <cena> --saida midia/<cena>` para cada cena 3D.
4. `python3 som.py <voz.wav> <pasta das músicas> <som.wav>`.
5. `node render.js --saida <quadros>` e `core/montar.sh --acabamento padrao`.

## Notas de fato
- **Rã gástrica:** ninguém viu a mãe engolir os ovos; a fala diz "segundo os cientistas". Os 15 filhotes em menos de meia hora são da espécie do norte (15 em 27 min, 22 no total); o ácido que para foi descrito na do sul. Últimos registros na natureza: 1981 e 1985.
- **Mangona:** as fontes variam no número de embriões por útero; a fala diz "vários".
- **Rã do Suriname:** o tamanho do filhote varia nas fontes (1,3 cm na National Geographic, "uns dois" na fala).
- **Pulgão:** 12 filhotes por dia é o máximo citado, não a média.
- **Comparações com gente** são contas de proporção. As cenas por dentro do corpo são ilustração.
- **Mosca:** a larva saindo pela ponta de trás foi animada de memória, sem fonte conferida.

## Fontes
- Tatu: [Museu Carnegie](https://carnegiemnh.org/armadillo-identical-quadruplets-every-time/)
- Rã gástrica: [McDonald e Tyler, 1984](https://archive.org/download/biostor-114713/biostor-114713.pdf), [Queensland Museum](https://blog.qm.qld.gov.au/2021/09/03/rheobatrachus-vitellinus-a-species-that-vanished-the-year-after-its-discovery/), [AmphibiaWeb](https://amphibiaweb.org/species/3543)
- Mangona: [National Geographic](https://www.nationalgeographic.com/science/article/shark-dads-lose-babies-to-unborn-cannibal-siblings), [NOAA 1983](https://fisherybulletin.nmfs.noaa.gov/sites/default/files/pdf-content/1983/812/gilmore.pdf), [Agência FAPESP](https://agencia.fapesp.br/arquipelago-em-sao-paulo-serve-de-area-de-reproducao-para-tubaroes-ameacados-de-extincao/58212)
- Rã do Suriname: [NOVA](https://www.pbs.org/wgbh/nova/nature/surinam-toads.html)
- Demais: lista no roteiro do dono (Giraffe Conservation Foundation, NOAA, Save the Kiwi, Museu Australiano, KQED, Embrapa).

## Decupagem (gerada de linha.json)

### Abertura
- 00:00.0–00:03.7 · 3D `pipa_a`
- 00:03.7–00:08.0 · 3D `pipa_b`
- 00:08.0–00:10.4 · foto `i:nasa_manaus`
- 00:10.4–00:13.7 · foto `i:pipa_41`
- 00:13.7–00:17.9 · 3D `girafa_b`
- 00:17.9–00:19.9 · 3D `ra_c`
- 00:19.9–00:21.4 · foto `i:mangona_51`
- 00:21.4–00:23.1 · 3D `mangona_b`
- 00:23.1–00:26.0 · gráfico `misterio`
- 00:26.0–00:29.0 · 3D `v_horta`
- 00:29.0–00:35.4 · gráfico `dez`

### Girafa
- 00:35.4–00:37.0 · foto `i:girafa_21`
- 00:37.0–00:39.2 · foto `i:girafa_00`
- 00:39.2–00:41.7 · foto `i:girafa_02`
- 00:41.7–00:47.7 · 3D `girafa_a`
- 00:47.7–00:53.6 · 3D `girafa_b` + `queda2m`
- 00:53.6–00:57.3 · foto `i:girafa_07`
- 00:57.3–01:02.0 · 3D `girafa_c`
- 01:02.0–01:05.2 · foto `i:girafa_13`
- 01:05.2–01:08.3 · foto `i:girafa_27`
- 01:08.3–01:12.5 · 3D `girafa_d` + `alt180`
- 01:12.5–01:16.6 · foto `i:girafa_31`
- 01:16.6–01:21.1 · foto `i:girafa_20`

### Cavalo-marinho
- 01:21.1–01:24.0 · foto `i:cavalo_02`
- 01:24.0–01:27.8 · foto `i:cavalo_52`
- 01:27.8–01:36.4 · 3D `cavalo_a`
- 01:36.4–01:45.4 · 3D `cavalo_b`
- 01:45.4–01:50.0 · gráfico `mil`
- 01:50.0–01:51.9 · foto `i:cavalo_20`
- 01:51.9–01:53.9 · foto `i:cavalo_30`
- 01:53.9–01:57.6 · gráfico `mil`
- 01:57.6–01:59.9 · foto `i:cavalo_48`
- 01:59.9–02:04.5 · gráfico `umOvo`

### Kiwi
- 02:04.5–02:06.2 · foto `i:kiwi_01`
- 02:06.2–02:07.9 · 3D `v_mata`
- 02:07.9–02:15.3 · 3D `kiwi_raio`
- 02:15.3–02:19.9 · gráfico `pesos`
- 02:19.9–02:29.7 · 3D `kiwi_ovo`
- 02:29.7–02:32.1 · foto `i:kiwi_02`
- 02:32.1–02:34.7 · 3D `kiwi_ovo`
- 02:34.7–02:37.6 · foto `i:kiwi_09`
- 02:37.6–02:43.8 · 3D `kiwi_gema`
- 02:43.8–02:48.7 · foto `i:kiwi_22`

### Canguru-vermelho
- 02:48.7–02:50.4 · foto `i:canguru_02`
- 02:50.4–02:52.0 · foto `i:canguru_09`
- 02:52.0–03:04.7 · 3D `canguru_a` + `grama`
- 03:04.7–03:17.2 · 3D `canguru_b`
- 03:17.2–03:23.5 · 3D `canguru_c` + `min3`
- 03:23.5–03:25.6 · foto `i:canguru_13`
- 03:25.6–03:31.2 · 3D `canguru_d`
- 03:31.2–03:33.5 · foto `i:canguru_21`
- 03:33.5–03:35.9 · foto `i:canguru_41`

### Tatu-galinha
- 03:35.9–03:37.8 · gráfico `mapa`
- 03:37.8–03:40.8 · foto `i:tatu_08`
- 03:40.8–03:42.9 · foto `i:tatu_10`
- 03:42.9–03:44.6 · foto `i:tatu_12`
- 03:44.6–03:47.9 · foto `i:tatu_13`
- 03:47.9–03:54.8 · 3D `tatu_a`
- 03:54.8–03:58.2 · foto `i:tatu_12`
- 03:58.2–04:00.3 · gráfico `raro`
- 04:00.3–04:03.4 · foto `i:tatu_14`
- 04:03.4–04:10.4 · 3D `tatu_b` + `pausa`
- 04:10.4–04:13.3 · foto `i:tatu_30`
- 04:13.3–04:15.0 · foto `i:tatu_31`
- 04:15.0–04:17.3 · foto `i:tatu_38`
- 04:17.3–04:19.5 · foto `i:tatu_05`
- 04:19.5–04:22.1 · foto `i:tatu_30`
- 04:22.1–04:28.2 · gráfico `placar`

### Rã de incubação gástrica
- 04:28.2–04:30.4 · 3D `lugar_australia`
- 04:30.4–04:32.0 · gráfico `mapa`
- 04:32.0–04:37.6 · 3D `ra_a`
- 04:37.6–04:53.2 · 3D `ra_b` + `acido`
- 04:53.2–05:04.7 · 3D `ra_c` + `conta15`
- 05:04.7–05:06.8 · 3D `ra_c` + `conta22`
- 05:06.8–05:09.0 · 3D `ra_a`
- 05:09.0–05:13.7 · gráfico `extinta`
- 05:13.7–05:20.6 · gráfico `embriao`
- 05:20.6–05:23.0 · 3D `ra_c`
- 05:23.0–05:26.7 · 3D `ra_c`

### Mosca tsé-tsé
- 05:26.7–05:30.3 · foto `i:tse_05`
- 05:30.3–05:32.4 · gráfico `mapa`
- 05:32.4–05:34.3 · foto `i:tse_03`
- 05:34.3–05:37.4 · foto `i:tse_33`
- 05:37.4–05:39.1 · foto `i:tse_38`
- 05:39.1–05:48.8 · 3D `mosca_a`
- 05:48.8–05:53.2 · 3D `mosca_b`
- 05:53.2–05:58.8 · gráfico `pesos`
- 05:58.8–06:02.4 · 3D `mosca_c`
- 06:02.4–06:04.5 · 3D `mosca_d`
- 06:04.5–06:06.5 · foto `i:tse_34`
- 06:06.5–06:11.2 · foto `i:tse_33`
- 06:11.2–06:13.6 · foto `i:mangona_24`
- 06:13.6–06:17.0 · foto `i:mangona_51`

### Tubarão-mangona
- 06:17.0–06:21.6 · 3D `mangona_a`
- 06:21.6–06:38.7 · 3D `mangona_b`
- 06:38.7–06:51.6 · 3D `mangona_c`
- 06:51.6–06:54.7 · foto `i:mangona_22` + `um1m`
- 06:54.7–06:59.5 · 3D `mangona_d`
- 06:59.5–07:03.5 · foto `i:mangona_52`
- 07:03.5–07:06.0 · gráfico `mapa`
- 07:06.0–07:11.3 · 3D `lugar_alcatrazes`
- 07:11.3–07:13.4 · foto `i:mangona_47`
- 07:13.4–07:16.0 · foto `i:mangona_33`
- 07:16.0–07:18.9 · foto `i:mangona_06`

### Rã do Suriname
- 07:18.9–07:21.2 · foto `i:pipa_12`
- 07:21.2–07:23.8 · foto `i:pipa_04`
- 07:23.8–07:25.6 · gráfico `mapa`
- 07:25.6–07:27.3 · foto `i:nasa_negro`
- 07:27.3–07:30.5 · foto `i:pipa_45`
- 07:30.5–07:33.3 · foto `i:pipa_12`
- 07:33.3–07:35.5 · foto `i:pipa_43`
- 07:35.5–07:37.7 · foto `i:pipa_02`
- 07:37.7–07:42.1 · 3D `pipa_danca`
- 07:42.1–07:55.6 · 3D `pipa_ovos` + `conta100`
- 07:55.6–08:00.1 · 3D `pipa_corte1`
- 08:00.1–08:04.8 · foto `i:pipa_41` + `aflicao`
- 08:04.8–08:11.7 · 3D `pipa_corte2`
- 08:11.7–08:27.3 · 3D `pipa_c`
- 08:27.3–08:29.5 · foto `i:pipa_26`
- 08:29.5–08:32.7 · foto `i:pipa_24`
- 08:32.7–08:37.3 · foto `i:couve_16`

### Pulgão
- 08:37.3–08:39.0 · 3D `v_couve`
- 08:39.0–08:46.3 · 3D `pulgao_a`
- 08:46.3–08:49.9 · foto `i:couve_04`
- 08:49.9–08:51.8 · foto `i:pulgao_01`
- 08:51.8–09:01.4 · 3D `pulgao_b`
- 09:01.4–09:04.1 · foto `i:couve_27`
- 09:04.1–09:23.4 · 3D `pulgao_c`
- 09:23.4–09:25.6 · foto `i:pulgao_12`
- 09:25.6–09:27.9 · foto `i:pulgao_26`
- 09:27.9–09:32.4 · foto `i:couve_25`
- 09:32.4–09:37.4 · 3D `pulgao_d`
- 09:37.4–09:39.6 · 3D `pipa_c`
- 09:39.6–09:42.4 · 3D `pulgao_c`
- 09:42.4–09:49.2 · gráfico `final`
