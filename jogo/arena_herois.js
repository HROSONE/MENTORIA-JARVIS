// FICHAS DOS HERÓIS da Arena HRYZ. Herói novo = uma ficha aqui (o modelo completo em `modelo` e a versão leve em `arena`, feita por biblioteca3d/personagens/arena/enxugar.py). Nada mais precisa mudar.
// Habilidade = lista de BLOCOS prontos, na ordem em que acontecem:
//   avanco {dist, vel, dano, raio, empurra, para}   corre em linha reta batendo em quem estiver no caminho (para: para no 1º herói)
//   salto  {dist, tempo, dano, raio, ...}           voa até o ponto e bate em volta ao cair
//   linha  {alcance, larg, vel, dano, atravessa}    projétil reto
//   lanca  {alcance, tempo, dano, raio}             arremessa num ponto e explode
//   volta  {raio, dano, vezes, cada}                bate em volta do herói, N vezes
//   rajada {tempo, cada, alcance, dano}             socos sem parar em quem está na frente (anda devagar enquanto bate)
//   ciclone {tempo, cada, raio, dano, suga}         gira, puxa todos para o meio e bate; ninguém acerta ele enquanto dura
//   avanco com marca: s                             deixa uma marca de onde saiu; usar de novo dentro de `s` segundos volta até ela
//   cura {valor, raio}  escudo {valor, tempo}  rapido {k, tempo}  forte {dano} (soma no próximo ataque)  livre {tempo} (ninguém acerta)
// Todo bloco que bate aceita: atordoa (s), lento {k, tempo}, puxa (m). `dano` = base + porAtq * ataque do herói; cresce com o nível.
export const PAPEIS = { guerreiro: 'Guerreiro', abencoado: 'Abençoado', velocista: 'Ataque rápido' };
const M = './videos/biblioteca3d/personagens/';
export const HEROIS = {
  guerreiro_hryz: {
    nome: 'Guerreiro HRYZ', papel: 'guerreiro', cor: '#3aa6ff', modelo: M + 'hryz_trooper/hryz_trooper_jogo.glb', arena: M + 'arena/guerreiro_arena.glb', frase: 'Aguenta a frente e abre caminho para o time.',
    vida: 1750, atq: 104, def: 46, vel: 5.7, alcance: 2.3, cad: 1.05, ganha: { vida: 175, atq: 8, def: 5 },
    habs: [
      { nome: 'Investida', texto: 'Corre para a frente e atordoa o primeiro herói que acertar.', espera: 9, mira: 'linha', alcance: 6.5, blocos: [{ b: 'avanco', dist: 6.5, vel: 20, base: 120, porAtq: .7, raio: 1.3, para: true, atordoa: .9 }] },
      { nome: 'Escudo de plasma', texto: 'A armadura cria um escudo e solta uma onda que deixa lento.', espera: 12, mira: 'eu', alcance: 3.4, blocos: [{ b: 'escudo', valor: 260, porVida: .08, tempo: 4 }, { b: 'volta', raio: 3.4, base: 90, porAtq: .5, vezes: 1, lento: { k: .6, tempo: 1.6 } }] },
      { nome: 'Impacto orbital', texto: 'Salta alto e cai no ponto escolhido, atordoando todos em volta.', espera: 42, suprema: true, mira: 'ponto', alcance: 7.5, area: 3.4, blocos: [{ b: 'salto', dist: 7.5, tempo: .75, base: 280, porAtq: 1.15, raio: 3.4, atordoa: 1 }] },
    ],
  },
  kael: {
    nome: 'Kael', papel: 'abencoado', cor: '#ff3b52', modelo: M + 'elenco/kael.glb', arena: M + 'arena/kael_arena.glb', anime: true, frase: 'Nasceu com o dom. Bate de longe e acaba com grupos.',
    vida: 1180, atq: 86, def: 22, vel: 5.5, alcance: 6.4, cad: .95, tiro: { vel: 17 }, ganha: { vida: 98, atq: 9, def: 2.5 },
    habs: [
      { nome: 'Rajada rubra', texto: 'Feixe vermelho que atravessa tudo em linha reta.', espera: 6.5, mira: 'linha', alcance: 10, blocos: [{ b: 'linha', alcance: 10, larg: 1.1, vel: 24, base: 120, porAtq: .75, atravessa: true }] },
      { nome: 'Pulo celeste', texto: 'Super pulo: cai no ponto, bate e deixa lento.', espera: 13, mira: 'ponto', alcance: 7, area: 2.6, blocos: [{ b: 'salto', dist: 7, tempo: .6, base: 90, porAtq: .5, raio: 2.6, lento: { k: .55, tempo: 1.5 } }] },
      { nome: 'Rocha do destino', texto: 'Ergue uma pedra gigante e arremessa.', espera: 38, suprema: true, mira: 'ponto', alcance: 11, area: 3.2, blocos: [{ b: 'lanca', alcance: 11, tempo: .8, base: 300, porAtq: 1.25, raio: 3.2, atordoa: .5 }] },
    ],
  },
  velocista: {
    nome: 'Velocista', papel: 'velocista', cor: '#ffd23a', modelo: M + 'ciber_heroi/ciber_heroi_jogo.glb', arena: M + 'arena/velocista_arena.glb', frase: 'Entra, acerta e some antes de levar o troco.',
    vida: 1260, atq: 92, def: 27, vel: 6.4, alcance: 2.2, cad: 2.1, golpe: .07, ganha: { vida: 112, atq: 9, def: 3 },
    habs: [
      { nome: 'Corte relâmpago', texto: 'Dispara longe na direção que você escolher e deixa uma marca. Aperte de novo para voltar até ela.', espera: 8.5, mira: 'linha', alcance: 11, direto: true, recarrega: true, blocos: [{ b: 'avanco', dist: 11, vel: 38, base: 95, porAtq: .7, raio: 1.4, marca: 4.5 }] },
      { nome: 'Saraivada', texto: 'Dois segundos de socos ultravelozes em quem estiver na frente.', espera: 10, mira: 'linha', alcance: 3.6, blocos: [{ b: 'rajada', tempo: 2, cada: .1, alcance: 3.6, base: 10, porAtq: .15, lento: { k: .72, tempo: .3 } }] },
      { nome: 'Ciclone', texto: 'Corre em círculo tão rápido que vira um ciclone: suga todos para o meio e bate sem parar.', espera: 42, suprema: true, mira: 'eu', alcance: 5.2, blocos: [{ b: 'ciclone', tempo: 2.6, cada: .2, raio: 5.2, base: 34, porAtq: .26, suga: 6 }] },
    ],
  },
};
