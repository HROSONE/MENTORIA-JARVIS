// Cérebro plástico do Musgão, o monstro do lado escuro da Lua que vira amigo do astronauta.
// Usa o mesmo CerebroPlastico do bandido (pesos que aprendem, esquecimento, lembranças, mágoa e memória no aparelho),
// só que com sentidos e emoções de um bicho: ele não fala, então o cérebro muda o COMPORTAMENTO
// (distância em que segue, velocidade, animações de alegria, fome e cansaço, quando ruge).
import { CerebroPlastico, lim } from './cerebro.js';

export const EMOCOES_MONSTRO = ['afeto', 'medo', 'fome', 'alegria', 'raiva'];

//                        afeto   medo   fome   alegria  raiva
const PESOS = {
  deu_banana:           [ 0.30,  -0.10, -0.85,  0.30,   -0.30 ],
  carinho:              [ 0.12,  -0.08,  0,     0.20,   -0.10 ],
  reencontro:           [ 0.06,  -0.25,  0,     0.25,   -0.05 ],
  ficou_junto:          [ 0.0015, -0.01, 0,     0.002,  -0.005 ],   // contínuo (por segundo)
  abandonou:            [-0.003,  0.012, 0,    -0.010,   0.004 ],   // contínuo: jogador longe dele
  fugiu_dele:           [-0.002,  0,     0.002, 0,       0.012 ],   // contínuo: na perseguição do lado escuro
  acertou_golpe:        [ 0,      0.04,  0,    -0.05,   -0.15 ],    // ele bateu no jogador e a raiva desabafa
  tiro_perto:           [-0.15,   0.40,  0,    -0.20,    0.15 ],
};

export const CFG_MONSTRO = {
  emocoes: EMOCOES_MONSTRO,
  cod: { afeto: 'A', medo: 'M', fome: 'H', alegria: 'J', raiva: 'R' },
  repouso: { afeto: 0.1, medo: 0.3, fome: 0, alegria: 0.3, raiva: 0.45 },
  pesos: PESOS,
  marcante: { deu_banana: 'banana', carinho: 'carinho', tiro_perto: 'tiro', reencontro: 'voltou' },
  fere: { tiro_perto: 0.4, abandonou: 0.002 },     // tiro e abandono deixam mágoa: ele demora a voltar a confiar
  crescem: { fome: 0.004 },
  esquece: { afeto: 0.0015 },                     // amizade esquece bem devagar (as outras emoções passam em ~1 min)                         // a fome sobe sozinha (de 0 a cheia em uns 4 minutos)
  chave: 'hryz_cerebro_monstro_v1',
  aoCarregar(c, tem) {
    c.emo.fome = 0.3;
    if (tem('banana') || tem('carinho')) c.emo.afeto = lim(c.emo.afeto + 0.15);
    if (tem('tiro')) c.emo.medo = lim(c.emo.medo + 0.15);
  },
};

export class CerebroMonstro extends CerebroPlastico {
  constructor(armazem = null) { super(armazem, CFG_MONSTRO); }

  /** distância em que ele anda atrás do jogador: perto quando gosta ou tem medo, longe quando está bravo ou magoado */
  distanciaSeguir() {
    const { afeto, medo, raiva } = this.emo;
    let d = 5.2 - 2.6 * afeto - 1.2 * Math.max(0, medo - 0.5);
    d += 3.5 * Math.max(0, raiva - 0.6) + 3 * this.magoa;
    return Math.max(1.9, Math.min(9, d));
  }
  /** velocidade (fome alta deixa lento) */
  fatorVelocidade() { return 1 - 0.45 * Math.max(0, this.emo.fome - 0.55) / 0.45; }

  intencao() {
    const { afeto, medo, fome, alegria, raiva } = this.emo;
    if (fome > 0.75) return 'com fome';
    if (raiva > 0.7 || this.magoa > 0.6) return 'emburrado';
    if (medo > 0.6) return 'com medo';
    if (this.magoa > 0.3) return 'desconfiado';
    if (alegria > 0.7) return 'brincalhão';
    if (afeto > 0.6) return 'fiel';
    return 'desconfiado';
  }
}
