# Edição: voz, corte, legenda, trilha e entrega (o que o dono aprovou e reprovou)

Vale para Short e vídeo longo. As regras completas estão em `videos/DIRETRIZES.md` (seções 4 a 7) e `videos/ESTILO.md`; aqui fica a ordem do trabalho e a ferramenta de cada etapa.
Os projetos citados estão na `main` (`videos/<pasta>`), com os atores em `videos/biblioteca3d/personagens/realistas/`. Asset novo só de vídeo entra também no `.vercelignore`, para não pesar o site do jogo.

## 1. Voz do dono
1. **Não mudar palavra nenhuma.** O roteiro é dele; a legenda segue o que ele FALOU ("pro", e não "para o").
2. **Limpar os erros:** recado, recomeço e frase repetida saem; fica a última tomada completa. O Whisper esconde repetição ("saúda... saudáveis"), então passar também o conferidor literal: `videos/cinco_casos/confere_literal.py`. Depois, comparar frase a frase com o roteiro para achar frase solta fora de contexto.
3. **Tirar as pausas:** `videos/cinco_casos/sem_pausas.py voz.wav palavras.json saida.wav palavras_saida.json` deixa 0,09 s entre as falas. `--guarda ini:fim` protege um silêncio de propósito.
4. **Não tratar a voz.** Só volume: ele preferiu a original às versões limpas. Ler o AAC em float, senão os picos estouram.
5. **Trocar a voz de um vídeo pronto não pede render:** `videos/core/troca_voz.py` (passo a passo em [short-3d-raio.md](short-3d-raio.md)).

## 2. Imagem
- **Vídeo comum:** o máximo de fotos e vídeos reais; 3D só quando não existe imagem. Tudo o que ele fala aparece na tela no mesmo instante, inclusive sintoma, comparação e lugar (vista de cima, e não só o mapa).
- **"Imagina que...":** pede cena nova, não imagem de arquivo.
- **Alguém fez algo na fala:** deixar a ação acontecer inteira, mesmo passando um pouco da frase.
- **Primeiro quadro:** a imagem mais forte e absurda do vídeo, clara e colorida. O fim emenda com o começo.
- **Ritmo de vídeo longo:** `python3 videos/core/ritmo.py videos/<pasta>` antes do render.
- **Escuro:** média de brilho abaixo de 60 (de 0 a 255) some no celular. Clarear na montagem com gama por cena (`LUZ` em `videos/boneco_do_parque/monta.py`), sem renderizar de novo.

## 3. Texto na tela
- **Short:** legenda de uma ou duas palavras, Anton, com a palavra forte em vermelho (medidas em [short-3d-raio.md](short-3d-raio.md)).
- **Vídeo longo:** sem legenda corrida. Título grande só na hora do nome difícil, da doença, do lugar ou do número.
- **Fonte com cara de IA foi reprovada.** Escolher pelo assunto em `videos/biblioteca3d/fontes/` (`LISTA.md`): crime mistura documentário, máquina de escrever e manchete de jornal; terror usa fonte gasta ou riscada.

## 4. Trilha
**Ler antes: [trilha-profissional.md](trilha-profissional.md)** (mapa de som, temas que voltam, âncoras, silêncio).
1. **Escolher pelo que o espectador SENTE** naquela frase, e não pelo assunto do vídeo. Medo no gancho, energia na ação, espanto no número absurdo.
2. **Trocar com corte seco** a cada mudança de assunto ou lugar. Lembrar do clima da faixa anterior: a nova tem de encaixar no sentimento que já vinha.
3. **A palavra forte cai na pancada da música**, com um respiro de silêncio antes. `python3 videos/core/pontos_musica.py <pasta> Nome_da_faixa:segundos` mostra as melhores entradas de cada música.
4. **Volume:** medir só acima de 220 Hz, que é o que o celular toca. Short: cerca de 12 dB abaixo da voz (`ABAIXO=12` em `boneco_do_parque/som.py`); com menos que isso ele disse "não ouvi nada". Vídeo longo explicativo: cerca de 20 dB abaixo; com 10 dB ele achou "muito alta".
5. **Mandar prévia antes de fechar:** 2 ou 3 opções bem diferentes, com a música sozinha e depois com a voz por cima. Uma pergunta só: qual delas.
6. **Fontes livres:** Kevin MacLeod (incompetech.com, CC BY 4.0) e Scott Buckley pedem crédito na descrição; Mixkit não pede. Trilha gerada por código foi reprovada.

| Clima | Aprovadas |
|---|---|
| Pavor no gancho | Hush, Bent and Broken (MacLeod) |
| Ação, assalto, fuga | Volatile Reaction, Five Armies (MacLeod) |
| Espanto ("tanto tempo?") | Tempting Secrets (MacLeod) |
| Mistério e crime | A Voice from The Past, The Farewell, Nield Grohm Hanging 1 (Mixkit), Signal to Noise (Scott Buckley) |
| Explicação leve | Curiosity (Mixkit) |
| Espaço épico | Epical Drums 01 (Mixkit) |
| Emoção em casa | Our Journey (Mixkit) |

Não repetir a mesma faixa em vídeos seguidos.

## 5. Efeitos
- **Só gravação real**, uma para cada ação visível, com o pico no quadro da ação (`pico()` em `boneco_do_parque/som.py`).
- **Reprovados:** subida de tensão (riser), chiado elétrico contínuo, vento sintetizado, sopro lento e abafado, zumbido.
- **Som que a história pede** (osso quebrando, porta, impacto) fica numa camada que NÃO abaixa com a voz; a música para uns 0,4 s antes.
- **Pausa da voz não é silêncio:** passos, quintal, risada, música tocando no lugar.

## 6. Conferir antes de mandar
1. `python3 videos/core/confere_cenas.py linha.json <pasta dos quadros>`: quadro faltando, cena escura, trecho congelado e coisa que pisca.
2. Folha de quadros do vídeo todo e ZOOM em mãos, olhos, cabelo, barra da roupa, placas e marca de terceiros. O dono cobrou: achar o defeito antes dele.
3. No arquivo final: `blackdetect` e `freezedetect` do ffmpeg, volume (`ebur128`, perto de -13 LUFS no Short, pico até -0,9 dB) e uma transcrição do áudio pronto, para saber se a voz se entende por cima da música.
4. Dizer ao dono o que não deu para checar: a trilha é medida, não ouvida.

## 7. Entrega
- Short com a voz dele: 1440x2560 a 60 quadros (`monta.py` com `QPS=60`). Ele pede versão leve quando está no 4G; não mandar sem pedir.
- Junto vai a descrição do YouTube com fontes e créditos.
- **Não apagar os quadros** antes de ele aprovar: trocar voz, música ou legenda sai deles em minutos.
- Cena pronta não espera a trilha: seguir fazendo as outras e perguntar só da música.
