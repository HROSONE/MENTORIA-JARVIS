// FICHAS DOS HERÓIS da Arena HRYZ. Herói novo = uma ficha aqui (o modelo completo em `modelo` e a versão leve em `arena`, feita por biblioteca3d/personagens/arena/enxugar.py). Nada mais precisa mudar.
// Habilidade = lista de BLOCOS prontos, na ordem em que acontecem:
//   avanco {dist, vel, dano, raio, empurra, para}   corre em linha reta batendo em quem estiver no caminho (para: para no 1º herói)
//   salto  {dist, tempo, dano, raio, ...}           voa até o ponto e bate em volta ao cair
//   linha  {alcance, larg, vel, dano, atravessa}    projétil reto
//   laser  {tempo, cada, alcance, larg, dano}       feixe contínuo: segue a mira devagar e bate em tudo que estiver na linha (anda devagar enquanto dura)
//   lanca  {alcance, arranca, tempo, dano, raio}    arranca um pedaço do chão (`arranca` s), arremessa num ponto (`tempo` s) e explode
//   volta  {raio, dano, vezes, cada}                bate em volta do herói, N vezes
//   rajada {tempo, cada, alcance, dano}             socos sem parar em quem está na frente (anda devagar enquanto bate)
//   ciclone {tempo, cada, raio, dano, suga}         gira, puxa todos para o meio e bate; ninguém acerta ele enquanto dura
//   avanco com marca: s                             deixa uma marca de onde saiu; usar de novo dentro de `s` segundos volta até ela
//   cura {valor, raio}  escudo {valor, tempo}  rapido {k, tempo}  forte {dano} (soma no próximo ataque)  livre {tempo} (ninguém acerta)
// `fosco` = roupa de tecido: menos reflexo do céu (sem isso o preto fica cinza); o número multiplica o brilho da textura.
// `corpo` = herói que atira de longe e, com o alvo colado, troca os tiros por socos: alcance deles, quantas vezes mais rápidos (`cad`) e a força de cada um.
// `forca` = quanto do ataque entra em cada golpe comum: golpes mais rápidos, cada um um pouco mais leve.
// Todo bloco que bate aceita: atordoa (s), lento {k, tempo}, puxa (m). `dano` = base + porAtq * ataque do herói; cresce com o nível.
// PASSIVA (sempre ligada, uma por herói). `tipo`:
//   combo   {golpes, forca, empurra, atordoa, some}   depois de N socos acertados, o próximo sai muito mais forte e joga o alvo para longe
//   embalo  {maximo, cad, vel, some}                  cada golpe acertado deixa mais rápido no soco e na corrida, até `maximo`
//   couraca {abaixo, porVida, tempo, espera}          com pouca vida, ganha um escudo sozinho
export const PAPEIS = { guerreiro: 'Guerreiro', abencoado: 'Abençoado', velocista: 'Ataque rápido' };
const M = './videos/biblioteca3d/personagens/';
export const HEROIS = {
  guerreiro_hryz: {
    nome: 'Guerreiro HRYZ', papel: 'guerreiro', cor: '#3aa6ff', modelo: M + 'hryz_trooper/hryz_trooper_jogo.glb', arena: M + 'arena/guerreiro_arena.glb', frase: 'Aguenta a frente e abre caminho para o time.',
    vida: 1620, atq: 88, def: 38, vel: 5.5, alcance: 2.3, cad: 1.75, forca: .62, golpe: .1, ganha: { vida: 128, atq: 6, def: 2.6 },
    passiva: { nome: 'Couraça', texto: 'Com pouca vida, a armadura cria um escudo sozinha.', tipo: 'couraca', abaixo: .35, porVida: .14, tempo: 4, espera: 40 },
    habs: [
      { nome: 'Investida', texto: 'Corre para a frente e atordoa o primeiro herói que acertar.', espera: 9, mira: 'linha', alcance: 6.5, blocos: [{ b: 'avanco', dist: 6.5, vel: 20, base: 105, porAtq: .6, raio: 1.3, para: true, atordoa: .7 }] },
      { nome: 'Escudo de plasma', texto: 'A armadura cria um escudo e solta uma onda que deixa lento.', espera: 13, mira: 'eu', alcance: 3.4, blocos: [{ b: 'escudo', valor: 200, porVida: .05, tempo: 3.5 }, { b: 'volta', raio: 3.4, base: 90, porAtq: .5, vezes: 1, lento: { k: .6, tempo: 1.6 } }] },
      { nome: 'Impacto orbital', texto: 'Salta alto e cai no ponto escolhido, atordoando todos em volta.', espera: 42, suprema: true, mira: 'ponto', alcance: 7.5, area: 3.4, blocos: [{ b: 'salto', dist: 7.5, tempo: .75, base: 240, porAtq: 1, raio: 3.4, atordoa: .8 }] },
    ],
  },
  kael: {
    nome: 'Ben', papel: 'abencoado', cor: '#ff3b52', modelo: M + 'ben/ben.glb', arena: M + 'ben/ben_arena.glb', fosco: 1.08, anime: true, frase: 'Nasceu com o dom. De longe atira energia, de perto enche de soco.',
    vida: 1240, atq: 90, def: 24, vel: 5.6, alcance: 6.4, cad: 1.75, forca: .58, tiro: { vel: 22 }, corpo: { alcance: 2.3, cad: 1.9, forca: .40, golpe: .05 }, ganha: { vida: 98, atq: 9, def: 2.5 },
    passiva: { nome: 'Quarto golpe', texto: 'Acertou 3 socos? O 4º é muito mais forte e joga o inimigo longe.', tipo: 'combo', golpes: 3, forca: 1.5, empurra: 4.2, atordoa: .45, some: 4 },
    habs: [
      { nome: 'Laser rubro', texto: 'Um segundo e meio de laser contínuo que atravessa tudo. Ele segue o alvo e você ainda anda devagar.', espera: 7, mira: 'linha', alcance: 10.5, blocos: [{ b: 'laser', tempo: 1.5, cada: .1, alcance: 10.5, larg: .75, base: 17, porAtq: .115, lento: { k: .75, tempo: .3 } }] },
      { nome: 'Salto celeste', texto: 'Dispara num salto bem longo para onde você quiser e cai batendo em volta.', espera: 10, mira: 'ponto', alcance: 12, area: 2.8, direto: true, blocos: [{ b: 'salto', dist: 12, tempo: .55, alto: 3.4, base: 110, porAtq: .6, raio: 2.8, lento: { k: .55, tempo: 1.5 } }] },
      { nome: 'Rocha do destino', texto: 'Arranca um pedaço do chão, ergue e joga nos inimigos. Atordoa todos onde cai.', espera: 36, suprema: true, mira: 'ponto', alcance: 11.5, area: 3.6, blocos: [{ b: 'lanca', alcance: 11.5, arranca: .7, tempo: .5, base: 390, porAtq: 1.5, raio: 3.6, atordoa: .9 }] },
    ],
  },
  velocista: {
    nome: 'Velocista', papel: 'velocista', cor: '#ffd23a', modelo: M + 'ciber_heroi/ciber_heroi_jogo.glb', arena: M + 'arena/velocista_arena.glb', frase: 'Entra, acerta e some antes de levar o troco.',
    vida: 1260, atq: 92, def: 27, vel: 6.4, alcance: 2.2, cad: 3.1, forca: .61, golpe: .06, ganha: { vida: 112, atq: 9, def: 3 },
    passiva: { nome: 'Embalo', texto: 'Cada golpe que acerta deixa ele mais rápido, até 5 vezes.', tipo: 'embalo', maximo: 5, cad: .05, vel: .03, some: 2.5 },
    habs: [
      { nome: 'Corte relâmpago', texto: 'Dispara longe na direção que você escolher e deixa uma marca. Aperte de novo para voltar até ela.', espera: 8.5, mira: 'linha', alcance: 11, direto: true, recarrega: true, blocos: [{ b: 'avanco', dist: 11, vel: 38, base: 95, porAtq: .7, raio: 1.4, marca: 4.5 }] },
      { nome: 'Saraivada', texto: 'Dois segundos de socos ultravelozes em quem estiver na frente.', espera: 10, mira: 'linha', alcance: 3.6, blocos: [{ b: 'rajada', tempo: 2, cada: .1, alcance: 3.6, base: 10, porAtq: .15, lento: { k: .72, tempo: .3 } }] },
      { nome: 'Ciclone', texto: 'Corre em círculo tão rápido que vira um ciclone: suga todos para o meio e bate sem parar.', espera: 42, suprema: true, mira: 'eu', alcance: 5.2, blocos: [{ b: 'ciclone', tempo: 2.6, cada: .2, raio: 5.2, base: 34, porAtq: .26, suga: 6 }] },
    ],
  },
};
