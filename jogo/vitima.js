// Vítima presa no incêndio (fase do Bombeiro): Dona Cida, uma senhora em pânico dentro do mercadinho em chamas.
// Só lógica (sem Three.js nem DOM), para ser testada no Node.
//  - CÉREBRO: o mesmo CerebroPlastico do bandido, com outras emoções: confiança (no bombeiro) e pânico;
//  - SENTIDOS: o que o jogador fala (calma, promessa de tirar ela dali, instrução de segurança, perguntar o nome)
//    e o que acontece em volta (fogo perto dela, bombeiro longe, chama apagada perto dela);
//  - ela só aceita sair andando atrás do bombeiro quando o pânico baixa e a confiança sobe;
//  - o Gemini Live é a voz: recebe só o estado em números entre colchetes (nunca palavras de emoção).
// Dicas de segurança citadas aqui são as orientações usuais de bombeiros: ficar abaixo da fumaça, cobrir nariz e boca com pano.
import { lim } from './cerebro.js';
import { normalizar } from './negociacao.js';

export const EMOCOES_VITIMA = ['confianca', 'panico'];

//                     confiança  pânico
const PESOS = {
  falou_calmo:        [ 0.04,     -0.05 ],
  tranquilizou:       [ 0.06,     -0.07 ],   // "vou te tirar daqui", "você vai ficar bem", "estou aqui"
  instruiu:           [ 0.05,     -0.04 ],   // "abaixa", "cobre o nariz", "vem comigo"
  perguntou_nome:     [ 0.07,     -0.03 ],
  gritou:             [-0.10,      0.16 ],   // "anda logo", "cala a boca", grito em maiúsculas
  chegou_perto:       [ 0.08,     -0.06 ],   // o bombeiro chegou do lado dela
  apagou_fogo_perto:  [ 0.05,     -0.08 ],   // uma chama perto dela apagou
  fogo_perto:         [ 0,         0.10 ],   // contínuo (por segundo): chama a menos de 2,5 m
  sozinha:            [-0.004,     0.012],   // contínuo (por segundo): bombeiro longe
  sem_fogo:           [ 0.004,    -0.035],   // contínuo (por segundo): nenhuma chama perto e o bombeiro junto dela
};

export const CFG_VITIMA = {
  emocoes: EMOCOES_VITIMA,
  cod: { confianca: 'C', panico: 'P' },
  repouso: { confianca: 0.1, panico: 0.85 },
  pesos: PESOS,
  marcante: { gritou: 'gritou-comigo', perguntou_nome: 'sabe-meu-nome', tranquilizou: 'prometeu-me-tirar' },
  fere: { gritou: 0.12 },
  chave: null,
  crescem: {},
  esquece: { panico: 0.012, confianca: 0.006 },   // se ninguém fala com ela, o pânico volta devagar
};

/** limites para ela topar sair andando e para travar de novo no caminho */
export const VITIMA = { panicoParaSeguir: 0.42, confiancaParaSeguir: 0.42, panicoTrava: 0.72 };

const TEMAS_VITIMA = {
  tranquilizou: ['vou te tirar', 'vou tirar voce', 'vou tirar a senhora', 'tirar voce daqui', 'tirar a senhora daqui', 'voce vai ficar bem', 'a senhora vai ficar bem', 'vai ficar tudo bem', 'vai dar tudo certo', 'estou aqui', 'to aqui', 'tô aqui', 'cheguei', 'estou com voce', 'to com voce', 'estou com a senhora', 'ninguem vai se machucar', 'voce esta segura', 'a senhora esta segura', 'vai sair daqui', 'confia em mim', 'pode confiar', 'eu prometo', 'sou bombeiro', 'somos bombeiros'],
  falou_calmo: ['calma', 'respira', 'respire', 'tranquila', 'tranquilo', 'devagar', 'sem pressa', 'tudo bem', 'fica calma', 'fique calma', 'olha pra mim', 'olhe para mim', 'escuta', 'escute'],
  instruiu: ['abaixa', 'abaixe', 'agacha', 'agache', 'fica baixa', 'fique baixa', 'perto do chao', 'cobre o nariz', 'cubra o nariz', 'cobre a boca', 'cubra a boca', 'pano', 'vem comigo', 'venha comigo', 'me segue', 'me siga', 'segura minha mao', 'segure minha mao', 'segura em mim', 'por aqui', 'vamos sair', 'vamos juntos', 'atras de mim'],
  perguntou_nome: ['qual seu nome', 'qual o seu nome', 'qual e o seu nome', 'como voce se chama', 'como a senhora se chama', 'seu nome', 'dona cida', 'cida'],
  gritou: ['anda logo', 'anda rapido', 'rapido', 'cala a boca', 'para de chorar', 'para de gritar', 'sua burra', 'idiota', 'se vira', 'nao tenho tempo', 'para com isso'],
};

/** que sentidos uma fala do jogador ativa (com peso 0..1) */
export function avaliarFalaVitima(texto) {
  const bruto = String(texto || '');
  const t = ' ' + normalizar(bruto) + ' ';
  const palavras = t.trim().split(/\s+/).filter(Boolean).length;
  const sentidos = [];
  for (const [s, lista] of Object.entries(TEMAS_VITIMA)) {
    if (lista.some(p => t.includes(' ' + normalizar(p) + ' ') || t.includes(normalizar(p)))) sentidos.push(s);
  }
  const letras = bruto.replace(/[^A-Za-zÀ-ÿ]/g, '');
  const gritando = letras.length >= 8 && letras === letras.toUpperCase() && /[A-Z]/.test(letras);
  if (gritando && !sentidos.includes('gritou')) sentidos.push('gritou');
  if (sentidos.includes('gritou')) return { palavras, sentidos: ['gritou'] };     // um grito estraga a frase inteira
  if (!sentidos.length && palavras >= 3) sentidos.push('falou_calmo');            // falar com ela já ajuda um pouco
  return { palavras, sentidos };
}

export function aplicarFalaVitima(cerebro, texto) {
  const r = avaliarFalaVitima(texto);
  if (r.palavras < 2) return r;
  for (const s of r.sentidos) cerebro.perceber(s, s === 'falou_calmo' && r.sentidos.length === 1 ? 0.7 : 1);
  return r;
}

export function querSeguir(cerebro) {
  return cerebro.emo.panico <= VITIMA.panicoParaSeguir && cerebro.emo.confianca >= VITIMA.confiancaParaSeguir;
}

/** códigos curtos para o modelo de voz (nunca palavras de emoção, senão ele lê em voz alta) */
export function resumoVitima(cerebro, extra = '') {
  const p = Math.round(cerebro.emo.panico * 100), c = Math.round(cerebro.emo.confianca * 100);
  const mem = cerebro.memorias.map(m => m.id).join(',');
  return `[P${p} C${c}${extra ? ' ' + extra : ''}${mem ? ' lembra:' + mem : ''}]`;
}

const FRASES = {
  panico: ['Socorro! Tem fogo pra todo lado, eu não consigo sair!', 'Não, não, não… a fumaça tá entrando, eu não enxergo nada!', 'Eu vou morrer aqui dentro, meu Deus, me ajuda!', 'Tá muito quente! Eu não consigo me mexer!'],
  medo: ['Você… você é bombeiro mesmo? Promete que não vai me deixar aqui?', 'Eu tô tremendo inteira… o que eu faço?', 'Tá bom, tá bom… mas eu tô com muito medo.', 'Fica comigo, por favor, não sai de perto.'],
  quase: ['Tá… tô respirando. Me fala o que eu faço.', 'Eu confio em você. Mas vai devagar comigo, tá?', 'Tá bom, eu cubro o nariz. E agora?'],
  segue: ['Tá bom, eu vou com você. Não solta de mim!', 'Vamos, vamos… eu tô logo atrás de você.', 'Tô indo, tô indo. Ai, minhas pernas…'],
  trava: ['Não! Tem fogo ali, eu não passo! Eu não passo!', 'Para, para! Tá queimando na frente!'],
  salva: ['Ai, meu Deus… obrigada, meu filho. Obrigada mesmo.', 'Eu tô viva… eu tô viva! Que Deus te abençoe.'],
  gritou: ['Não grita comigo! Eu já tô apavorada!', 'Por que você tá gritando? Eu não consigo pensar!'],
  nome: ['Cida… Aparecida. Mas todo mundo me chama de Dona Cida.'],
};

/** resposta pronta (sem chave do Gemini, ou como plano B) */
export function respostaVitima(cerebro, r = null, giro = 0, estado = 'presa') {
  let lista;
  if (estado === 'salva') lista = FRASES.salva;
  else if (estado === 'trava') lista = FRASES.trava;
  else if (r?.sentidos?.includes('gritou')) lista = FRASES.gritou;
  else if (r?.sentidos?.includes('perguntou_nome') && !cerebro._disseNome) { cerebro._disseNome = true; lista = FRASES.nome; }
  else if (estado === 'segue' || querSeguir(cerebro)) lista = FRASES.segue;
  else if (cerebro.emo.panico > 0.68) lista = FRASES.panico;
  else if (cerebro.emo.panico > 0.5) lista = FRASES.medo;
  else lista = FRASES.quase;
  return lista[giro % lista.length];
}

export function instrucaoVitima() {
  return `Você é Dona Cida (Aparecida), uma senhora de 72 anos, dona de um pequeno mercadinho no bairro. O mercadinho pegou fogo e você está presa lá dentro, encolhida perto do balcão, com fumaça e chamas entre você e a porta.
Quem fala com você é um bombeiro que veio te resgatar. Fale sempre em português do Brasil, frases curtas (no máximo duas), voz de senhora assustada, ofegante, tossindo às vezes por causa da fumaça.
Antes de cada fala do bombeiro, o jogo manda o seu estado em códigos entre colchetes: P = pânico (0 a 100), C = confiança no bombeiro (0 a 100), "lembra:" = o que te marcou. Use isso só para o TOM e para o que você aceita fazer:
- P alto: você chora, pede socorro, não consegue pensar nem se mexer, repete que vai morrer;
- P médio: você treme, pergunta se ele é bombeiro mesmo, pede que ele não te deixe sozinha;
- P baixo e C alto: você respira, obedece o que ele pede (abaixar, cobrir o nariz, ir atrás dele) e aceita sair andando com ele;
- se ele gritar com você, você se assusta e fica pior;
- se ele perguntar seu nome, você responde e fica um pouco mais calma.
NUNCA diga os números, os códigos, nem o nome da emoção ("estou em pânico", "agora confio"): só mostre na voz e no que você diz. Nunca fale palavrão. Nunca descreva o que faz entre parênteses ou colchetes.`;
}
