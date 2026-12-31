# MENTORIA-JARVIS: instruções do projeto

Canal Hryz Animation. Os vídeos ficam em `videos/` e os modelos 3D reutilizáveis em `videos/biblioteca3d/`.

## Antes de criar qualquer vídeo
1. Ler `videos/DIRETRIZES.md` (o que dá certo no canal, estrutura, visual, som, fatos, formato) e `videos/ESTILO.md` (movimento, gancho, gramática de câmera e retenção).
2. **Pensar como diretor de cinema** (regra do dono): para cada cena, escolher o melhor ângulo, o tamanho do plano, a lente, o movimento com motivo, a luz e a transição, seguindo a seção "Direção de cena" de `videos/ESTILO.md`. Escrever a decupagem antes de animar e mostrar ao dono junto com o plano de cenas.
3. **Vídeo longo:** seguir "Ritmo que prende em vídeo longo" de `videos/ESTILO.md`: tabela de batidas antes da voz e `python3 videos/core/ritmo.py videos/<pasta>` antes do render.
4. **Ao sugerir tema:** ler `videos/TEMAS.md` (o que o dono já fez) e anotar lá os novos.
5. Checar a biblioteca antes de criar assets (`videos/biblioteca3d/`, seção "Antes de criar um vídeo" de `DIRETRIZES.md`).
6. Checar os fatos com fonte; nunca apresentar ficção como fato real.

## Música (piano, cordas, sopros e bateria)
O motor de piano do dono fica em `videos/biblioteca3d/motor-de-piano/`. Entra um texto com as notas e sai a música em mp3 e wav, com som de piano de cauda gravado (domínio público, sem crédito obrigatório). Ler o `LEIA-ME.md` de lá antes de usar. Rodar: `python3 videos/biblioteca3d/motor-de-piano/piano.py CAMINHO/musica.txt` (precisa de `numpy` e `ffmpeg`; o áudio sai ao lado do `.txt`). Exemplos por emoção na pasta `exemplos/`. Desde 31/12/2026 toca também violino, viola, violoncelo, contrabaixo, harpa, flauta, oboé, clarinete, fagote, trompete, trompa, trombone, tuba, tímpano, sinos, xilofone e bateria, todos gravados (CC0): é só escrever o nome do instrumento no começo da linha (`violino:`, `bateria: rock x3 virada`). Exemplos 10 a 13. É o motor único de música do projeto: melhorar este, não criar outro. Mexeu na banda (`banda.py`), rodar `testa_banda.py`. Esta pasta, na `main`, é a versão oficial: o dono não precisa mandar zip. Cópias em outros projetos se atualizam com `python3 atualiza.py`. O aplicativo de celular do motor é o Script Lab, em `videos/biblioteca3d/script-lab/`: mexeu na leitura ou na banda, mudar também lá e rodar `testes/compara.py`. A chave que assina o aplicativo nunca vai para o GitHub.

## Voz (narração, conversa, emoção e canto)
O motor de voz fica em `videos/biblioteca3d/motor-de-voz/`. Entra um roteiro (`davi (suspense): fala`) e sai mp3, wav, legenda e a hora de cada palavra. Ler o `LEIA-ME.md` de lá antes de usar. Rodar: `python3 videos/biblioteca3d/motor-de-voz/voz.py CAMINHO/roteiro.txt` em segundo plano (se instala sozinho na primeira vez; uns 6 segundos de gravação por segundo de voz sem placa de vídeo). Não troca a narração do dono: só usar quando ele pedir voz feita por computador.

## Guia técnico do projeto
A skill `.claude/skills/hryz-estudio/` explica como tudo é feito (vídeos 2D/3D, render rápido sem GPU com Mesa llvmpipe, Blender por script, elenco em Python, kit de veículos, jogo Hryz City) e guarda as descobertas. Ler antes de produzir ou otimizar.

## Vídeo gerado por IA
Quando o dono pedir decupagem e prompts para uma IA de imagem/vídeo (Seedance, Kling, Veo…), usar a skill `.claude/skills/decupagem-ia/` (padrão de qualidade: `videos/acaros_travesseiro/prompts_ia_v2.md`: história contínua com um protagonista, nunca uma compilação de planos soltos).

## Dúvida sem resposta: seguir sozinho (regra do dono)
O dono pode estar ocupado ou sem internet. Sempre que a mensagem final terminar com uma dúvida sobre um trabalho que ele já deu:
1. Antes de encerrar, programar um aviso para esta mesma sessão com `send_later` (30 minutos, `initiation: human_schedule`), dizendo qual foi a dúvida, a opção recomendada e o que fazer a seguir. Na mensagem, contar qual opção será seguida se ele não responder.
2. Se ele responder antes, apagar o aviso (`delete_trigger`) e seguir a resposta.
3. Se o aviso chegar sem resposta, decidir pela opção recomendada, continuar o trabalho até o fim e contar depois o que foi decidido e como desfazer.
4. Vale só para decisões dentro do trabalho já pedido. Continuam esperando o dono: mesclar na `main` ou publicar, apagar coisas dele, gastar dinheiro, enviar algo a outras pessoas e dar acesso a contas ou chaves.
