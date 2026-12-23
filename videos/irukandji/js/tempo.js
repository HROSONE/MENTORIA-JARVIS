// Linha do tempo da animação (segundos). Unidade do mundo: 1 = 1 cm.
export const PLANOS = [
  { id: 'abertura', t0: 0, t1: 5 },      // mar aberto: a água-viva quase invisível, só brilhos
  { id: 'sino', t0: 5, t1: 10 },         // close do sino transparente, 4 pedálias e tentáculos
  { id: 'escala', t0: 10, t1: 15 },      // dedo de mergulhador ao lado: ela tem ~2 cm
  { id: 'tentaculo', t0: 15, t1: 20 },   // macro: aglomerados de nematocistos disparando numa larva de peixe
  { id: 'fecho', t0: 20, t1: 24 },       // recua até sumir no azul (emenda com o quadro 0)
];
export const TOTAL = 24;
export const T_TOQUE = 17.45;            // larva encosta no aglomerado
