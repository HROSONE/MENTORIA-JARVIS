// Negociação da missão "Refém na Rotatória": o jogador pode CONVENCER o bandido a soltar a refém e se entregar.
// Este módulo é só lógica (sem Three.js nem DOM), para ser testado à parte:
//  - avaliarFala(): lê o que o jogador disse (digitado ou falado) e diz o quanto aquilo aproxima ou afasta o bandido;
//  - Negociacao: guarda a confiança do bandido (0 a 100), evita ganho por repetição, decide quando ele se rende ou entra em pânico;
//  - respostaBandido()/respostaPolicial(): falas prontas para quando não há chave do Gemini (com a chave, quem fala é o modelo);
//  - instrucaoBandido()/instrucaoPolicial(): o roteiro de cada personagem para o Gemini Live.

/** minúsculas, sem acento, só letras e números, com espaço nas pontas (facilita achar palavras inteiras) */
export function normalizar(txt) {
  return ' ' + String(txt || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, ' ').trim() + ' ';
}

// Cada tema vale pontos de confiança. O que ele quer ouvir: calma, ser tratado como gente, a filha, garantias de que ninguém atira,
// uma saída (acordo, advogado) e o pedido claro de soltar a refém. Ameaça e xingamento fazem o contrário.
export const TEMAS = {
  calma:    { pts: 5,  rotulo: 'calma',       re: / (calma|calmo|tranquilo|respira|respire|devagar|sem pressa|vamos conversar|quero conversar|so conversar|pode falar|to ouvindo|estou ouvindo|te ouco|te escuto|estou aqui) / },
  empatia:  { pts: 8,  rotulo: 'empatia',     re: / (entendo|compreendo|sei como|sei que|deve ser dificil|nao e o fim|nao e mau|nao e um criminoso|nao e bandido|pessoa boa|todo mundo erra|segunda chance|cometeu um erro|errou|passando por|sua situacao|seu problema) / },
  nome:     { pts: 9,  rotulo: 'o nome dele', re: / (jorge|seu jorge|senhor jorge|matos) / },
  familia:  { pts: 11,  rotulo: 'a família',   re: / (filha|bia|sua filha|familia|crianca|menina|ela precisa de voce|te espera|esta te esperando|sentindo sua falta|remedio da|asma) / },
  garantia: { pts: 11,  rotulo: 'garantias',   re: / (ninguem vai atirar|ninguem vai se machucar|ninguem vai te machucar|ninguem sai ferido|ninguem precisa se machucar|nao vamos atirar|nao vao atirar|nao vou deixar atirarem|garanto|prometo|minha palavra|pode confiar|confia em mim|vai ficar tudo bem|juro|sem violencia|sem ninguem ferido) / },
  saida:    { pts: 10,  rotulo: 'uma saída',   re: / (acordo|negociar|negociacao|saida|solucao|advogado|defensor|pena menor|pena reduzida|reduzir a pena|vou te ajudar|posso te ajudar|te ajudo|juntos|resolver|cooperar|colaborar|tem jeito|ainda da tempo|ainda ha tempo|ainda da pra) / },
  pedido:   { pts: 8,  rotulo: 'o pedido',    re: / (solta ela|solte ela|solta a refem|solte a refem|solta a mulher|solte a mulher|libera ela|libere ela|deixa ela ir|deixe ela ir|deixa ela sair|abaixa a arma|abaixe a arma|baixa a arma|baixe a arma|larga a arma|largue a arma|guarda a arma|se entregue|se entrega|se render|se renda|entregue se|entrega se|solta ela por favor) / },
  oferta:   { pts: 7,  rotulo: 'ouvi-lo',     re: / (o que voce quer|o que voce precisa|do que voce precisa|o que posso fazer|o que eu posso fazer|me diz o que|me conta|me conte|o que aconteceu|por que fez|por que voce fez|vamos achar um jeito|me explica) / },
};

// ameaça e xingamento: derrubam a confiança
const AMEACA = / (vou te matar|te mato|vou atirar|vou matar|vai morrer|voce vai morrer|morre|estouro|estourar|vou entrar|vamos entrar|invadir|invadimos|ultima chance|ultimo aviso|vai levar bala|bala em voce|te pego|vou te pegar) /;
const XINGAMENTO = / (otario|idiota|vagabundo|covarde|lixo|desgracado|imbecil|babaca|miseravel|filho da|cala a boca|cala boca|bosta|maldito|animal) /;

/**
 * Lê uma fala do jogador.
 * @returns {{ ganho:number, temas:string[], ameaca:boolean, insulto:boolean, util:boolean }}
 * `ganho` já vem sem o desconto por repetição (quem aplica o desconto é a Negociacao).
 */
export function avaliarFala(texto) {
  const t = normalizar(texto);
  const palavras = t.trim().split(' ').filter(Boolean).length;
  const res = { ganho: 0, temas: [], ameaca: false, insulto: false, util: false, palavras };
  if (palavras < 2) return res;
  res.ameaca = AMEACA.test(t);
  res.insulto = XINGAMENTO.test(t);
  if (res.ameaca || res.insulto) return res;                // quem ameaça não ganha ponto nenhum na mesma fala
  for (const [id, tema] of Object.entries(TEMAS)) if (tema.re.test(t)) { res.temas.push(id); res.ganho += tema.pts; }
  res.util = res.temas.length > 0;
  if (!res.util && palavras >= 4) res.ganho = 1;            // conversa sem ser nada específico ainda mantém o diálogo vivo
  return res;
}

export const META = 100;
const MIN_RODADAS = 4;        // o bandido não se rende na primeira frase bonita
const MIN_TEMAS = 4;          // precisa ter ouvido pelo menos 4 tipos de argumento diferentes
const JANELA_REPETICAO = 40;  // segundos: repetir o mesmo tema nessa janela vale cada vez menos
const TETO_POR_FALA = 28;

export class Negociacao {
  constructor() { this.reiniciar(); }

  reiniciar() {
    this.confianca = 16;
    this.rodadas = 0;
    this.temasOuvidos = new Set();
    this.recentes = new Map();     // tema -> [instantes]
    this.ameacas = [];
    this.ultimoTema = null;
    this.ultimaResposta = null;
    this.estado = 'aberta';        // aberta | rendeu | panico
    this.t = 0;
  }

  /** nível de 0 a 3 (hostil, hesitante, amolecendo, quase) */
  get nivel() { return this.confianca < 34 ? 0 : this.confianca < 62 ? 1 : this.confianca < 88 ? 2 : 3; }
  get pronto() { return this.confianca >= META && this.rodadas >= MIN_RODADAS + (this.rodadasExtras || 0) && this.temasOuvidos.size >= MIN_TEMAS; }

  /**
   * Aplica uma fala do jogador. `agora` em segundos (relógio do jogo).
   * @returns {{ ganho:number, antes:number, depois:number, temas:string[], ameaca:boolean, insulto:boolean, util:boolean, evento:null|'rendeu'|'panico' }}
   */
  aplicar(texto, agora = this.t, ajuste = {}) {
    const fator = ajuste.fator ?? 1, limitePanico = ajuste.limitePanico ?? 5, multQueda = ajuste.multQueda ?? 1;
    this.rodadasExtras = ajuste.rodadasExtras ?? this.rodadasExtras ?? 0;
    this.t = agora;
    const av = avaliarFala(texto);
    const antes = this.confianca;
    const out = { ...av, antes, depois: antes, evento: null };
    if (this.estado !== 'aberta') return out;
    if (av.palavras < 2) return out;
    this.rodadas++;
    if (av.ameaca || av.insulto) {
      this.ameacas = this.ameacas.filter(x => agora - x < 90); this.ameacas.push(agora);
      this.confianca = Math.max(0, this.confianca - (av.ameaca ? 32 : 18) * multQueda);
      this.ultimoTema = av.ameaca ? 'ameaca' : 'insulto';
      // duas ameaças em pouco tempo e ele perde a cabeça
      if (this.ameacas.length >= 2 && this.confianca <= limitePanico) { this.estado = 'panico'; out.evento = 'panico'; }
    } else {
      let ganho = 0;
      for (const id of av.temas) {
        const lista = (this.recentes.get(id) || []).filter(x => agora - x < JANELA_REPETICAO);
        ganho += TEMAS[id].pts * Math.pow(0.45, lista.length);   // 1ª vez vale tudo, 2ª quase metade, 3ª quase nada
        lista.push(agora); this.recentes.set(id, lista); this.temasOuvidos.add(id);
        this.ultimoTema = id;
      }
      if (!av.temas.length) ganho = av.ganho;
      ganho = Math.min(TETO_POR_FALA, ganho * fator);   // o cérebro do bandido ajusta o quanto cada fala convence
      out.ganho = ganho;
      this.confianca = Math.min(META, this.confianca + ganho);
      if (this.pronto) { this.estado = 'rendeu'; out.evento = 'rendeu'; }
      // chegou a 100 mas faltou argumento: segura em 96 para o jogador continuar conversando
      else if (this.confianca >= META) this.confianca = META - 4;
    }
    out.depois = this.confianca;
    return out;
  }

  /** o que falta, em palavras, para o jogador saber o que tentar (para a dica do negociador) */
  dicaFaltando() {
    const falta = Object.keys(TEMAS).filter(id => !this.temasOuvidos.has(id));
    const ordem = ['familia', 'garantia', 'saida', 'pedido', 'calma', 'empatia', 'nome', 'oferta'];
    return ordem.filter(id => falta.includes(id)).slice(0, 2).map(id => TEMAS[id].rotulo);
  }
}

// ------------------------------------------------------------------------------------------------ falas prontas (sem chave do Gemini)
const pick = (lista, n) => lista[n % lista.length];

const BANDIDO = {
  hostil: {
    base: ['Não chega perto! Eu não tô de brincadeira!', 'Para de falar! Eu quero um carro e ninguém me seguindo!', 'Vocês só sabem mentir! Recua!', 'Eu tô com ela, eu mando aqui!'],
    calma: ['Não me manda ficar calmo! Eu tô calmo!', 'Calma… calma uma pinoia! Olha a arma aqui!'],
    empatia: ['Você não sabe nada da minha vida!', 'Não vem com essa de "eu entendo"!'],
    nome: ['Como você sabe meu nome?! Quem te contou?!', 'Não me chama assim! Vocês mexeram na minha vida!'],
    familia: ['Não fala da minha filha! Não fala da Bia!', 'Deixa a minha filha fora disso!'],
    garantia: ['Promessa de polícia vale nada!', 'Eu já ouvi isso antes. Mentira!'],
    saida: ['Acordo? Eu vou é pra cadeia! Sai fora!', 'Advogado… isso é papo pra me enrolar!'],
    pedido: ['Soltar ela? Aí vocês me matam!', 'Eu largo a arma e vocês atiram! Nem pensar!'],
    oferta: ['O que eu quero? Um carro e ninguém atrás de mim!', 'Eu quero sair daqui, só isso!'],
    ameaca: ['Ah é?! Então eu atiro nela!', 'Não me ameaça! Eu faço uma besteira!'],
    insulto: ['Não me xinga! Eu tô com a faca e o queijo!', 'Respeito! Quero respeito!'],
  },
  hesitante: {
    base: ['Eu… eu não queria que fosse assim.', 'Tá… fala. Mas devagar.', 'Eu só queria sair daqui, entende?', 'Não sei mais o que fazer…'],
    calma: ['Tá bom, tá bom… eu tô tentando me acalmar.', 'Respirar… é… você tem razão.'],
    empatia: ['Pelo menos você escuta. Ninguém escuta.', 'Não sou má pessoa… eu só tô desesperado.'],
    nome: ['Jorge… faz tempo que ninguém me chama pelo nome.', 'É… é Jorge mesmo.'],
    familia: ['A Bia… ela tem asma, o remédio acabou. Foi por isso.', 'Minha filha nem sabe onde eu tô…'],
    garantia: ['E como eu sei que vocês não vão atirar?', 'Você garante? Olha nos meus olhos e garante.'],
    saida: ['Advogado… eu consigo um advogado de verdade?', 'Se tivesse um jeito… eu não queria cadeia longa.'],
    pedido: ['Se eu soltar ela, o que acontece comigo?', 'Largar a arma… eu tenho medo, entende?'],
    oferta: ['Eu só queria o remédio da minha filha e um jeito de pagar o aluguel.', 'Me deram um carro e eu sumo, só isso. Mas… não sei.'],
    ameaca: ['Não faz isso! Eu perco a cabeça!', 'Tá vendo? Vocês não querem conversar!'],
    insulto: ['Ei! Eu tava começando a confiar em você!', 'Não precisa disso!'],
  },
  amolecendo: {
    base: ['Eu tô cansado, moça… cansado de tudo isso.', 'Continua falando. Tá me ajudando.', 'Eu nem tenho coragem de usar essa arma de verdade…'],
    calma: ['Tá… tá passando o tremor.', 'Faz tempo que eu não respirava assim, fundo.'],
    empatia: ['É… eu errei feio. Eu sei.', 'Obrigado por não me tratar como bicho.'],
    nome: ['É Jorge. Jorge Matos. Podia ser outro dia, outra vida…'],
    familia: ['A Bia vai ficar sem pai por causa de uma burrice minha…', 'Eu quero voltar pra casa e ver ela dormir…'],
    garantia: ['Se você garante que ninguém atira… eu quero acreditar.', 'Tá. Eu confio um pouco. Só um pouco.'],
    saida: ['Um advogado e pena menor… dá pra aguentar isso.', 'Se for assim, eu penso. Eu penso mesmo.'],
    pedido: ['Soltar ela… eu acho que tá na hora.', 'Eu vou baixar a arma… só me dá mais um minuto.'],
    oferta: ['Eu só preciso de alguém que me escute.', 'Não preciso mais do carro. Preciso sair vivo.'],
    ameaca: ['Por que você fez isso agora?! Eu tava quase!', 'Se você ameaça, eu volto atrás!'],
    insulto: ['Pensei que você fosse diferente…', 'Não precisava disso, eu tava me entregando…'],
  },
  quase: {
    base: ['Tá bom… tá bom. Eu tô quase.', 'Eu vou fazer. Só preciso ouvir mais uma vez que vai dar certo.'],
    calma: ['Pronto. Calmo. Eu tô calmo.'],
    empatia: ['Você é a primeira pessoa que me trata como gente hoje.'],
    nome: ['Jorge. Pode me chamar de Jorge.'],
    familia: ['Pela Bia… eu faço isso pela Bia.'],
    garantia: ['Eu acredito em você. Não me faz me arrepender.'],
    saida: ['Com advogado e tudo certo, eu aceito.'],
    pedido: ['Eu vou soltar ela. Segura aí, eu vou soltar.'],
    oferta: ['O que eu quero? Acabar com isso.'],
    ameaca: ['Pra quê isso agora?! Eu estava me rendendo!'],
    insulto: ['Fala direito comigo, eu tô me entregando!'],
  },
};
const BANDIDO_FINAL = ['Tá bom… você venceu. Eu largo a arma. Eu me rendo.', 'Eu me rendo! Eu solto ela! Não atira, por favor!', 'Pela minha filha… eu me entrego. Pronto, tô largando a arma.'];
const BANDIDO_PANICO = ['EU AVISEI!!', 'Chega! Chega de conversa!'];

/** fala do bandido sem Gemini. `res` = retorno de Negociacao.aplicar(). */
export function respostaBandido(neg, res, giro = 0) {
  const faixa = ['hostil', 'hesitante', 'amolecendo', 'quase'][neg.nivel];
  const grupo = BANDIDO[faixa];
  if (res.evento === 'rendeu') return pick(BANDIDO_FINAL, giro);
  if (res.evento === 'panico') return pick(BANDIDO_PANICO, giro);
  if (res.ameaca) return pick(grupo.ameaca, giro);
  if (res.insulto) return pick(grupo.insulto, giro);
  // responde ao último argumento do jogador; sem argumento, fala genérica daquela faixa
  const tema = res.temas?.length ? res.temas[giro % res.temas.length] : null;
  if (tema && grupo[tema]) return pick(grupo[tema], giro);
  return pick(grupo.base, giro);
}

/** direção de voz para o TTS (como a frase deve SOAR), pelo estado da conversa. Em inglês de propósito: o TTS separa melhor
 *  a instrução (inglês) do texto a falar (português) e não lê a instrução em voz alta. `res` = retorno de Negociacao.aplicar(). */
export function tomBandido(neg, res = {}) {
  if (res.evento === 'rendeu') return 'broken voice, crying quietly, relieved and defeated, slow';
  if (res.evento === 'panico') return 'screaming in desperation, torn raspy voice, out of breath';
  if (res.ameaca || res.insulto) return neg.nivel >= 2 ? 'hurt and furious, trembling voice getting louder' : 'shouting in anger, rough aggressive voice';
  return ['tense and angry, raspy voice, short clipped sentences',
    'wary and hesitant, strained voice, swallowing between words',
    'tired, low trembling voice, almost whispering, wanting to believe',
    'shaky and vulnerable, close to tears, speaking slowly'][neg.nivel] || '';
}

// ------------------------------------------------------------------------------------------------ policiais
const DICAS = [
  'Chame ele de Jorge e fale com calma. Ele se assustou com a polícia, não é um assassino.',
  'Ele tem uma filha pequena, a Bia. Falar dela pode abrir uma brecha, mas sem forçar.',
  'Ele tem medo de que a gente atire. Garanta que ninguém vai atirar, e só prometa o que for cumprir.',
  'Ofereça uma saída: acordo, advogado, pena menor. Ele precisa ver que existe um depois.',
  'No fim, peça com jeito para ele soltar a refém e baixar a arma. Pedir logo de cara estraga tudo.',
  'Nada de ameaça nem xingamento. Se ele perder a cabeça, a refém paga.',
];
const POLICIAL = [
  { re: / (quem e ele|quem e o bandido|nome dele|como ele se chama|identidade|quem e o cara|quem e o homem) /, fala: 'O nome dele é Jorge Matos, 34 anos, ex-motorista de aplicativo. Tentou assaltar a farmácia da rotatória e se desesperou quando o alarme tocou.' },
  { re: / (o que ele quer|o que quer|exigencia|exigencias|pediu|pede|quer um carro|o que ele pediu) /, fala: 'Ele pediu um carro e que ninguém o siga. Mas o que ele quer de verdade é sair dessa vivo.' },
  { re: / (filha|familia|esposa|casado|tem filho|tem filhos) /, fala: 'Pelo que apuramos, ele tem uma filha de seis anos, a Bia, que tem asma. Isso pode ajudar na conversa.' },
  { re: / (refem|mulher|quem esta com ele|quem ele segura) /, fala: 'A refém é a Ana. Não está ferida, mas está em choque. Ele não tem apontado a arma para ela por maldade, está tremendo.' },
  { re: / (sniper|atirar|atiro|tiro|franco atirador|terraco) /, fala: 'A sniper é o último recurso, do terraço da torre residencial. Tente conversar antes. Se der errado, é lá que você resolve.' },
  { re: / (arma|armas) /, fala: 'Há uma pistola, uma metralhadora e uma sniper espalhadas pela cidade. Mas arma nenhuma resolve isso melhor do que a conversa.' },
  { re: / (como|dica|dicas|conselho|ajuda|me ajuda|o que eu faco|o que devo|o que digo|o que falo|convencer|negociar|plano|estrategia) /, fala: null },   // null = dá uma dica
  { re: / (oi|ola|bom dia|boa tarde|boa noite|e ai|opa|salve) /, fala: 'Aqui é a equipe de crise. O alvo é o Jorge Matos. Se for falar com ele, vá com calma: qualquer erro e a refém paga.' },
];
export function respostaPolicial(texto, neg, giro = 0) {
  const t = normalizar(texto);
  for (const r of POLICIAL) {
    if (r.re.test(t)) {
      if (r.fala) return r.fala;
      const falta = neg?.dicaFaltando?.() || [];
      const base = pick(DICAS, giro + (neg?.rodadas || 0));
      return falta.length ? `${base} Ainda não tentou ${falta.join(' nem ')}.` : base;
    }
  }
  const quase = neg && neg.confianca > 60 ? 'Está funcionando, ele está cedendo. Continue assim.' : neg && neg.confianca < 20 ? 'Ele ainda está hostil. Vá com calma e não o pressione.' : 'Ele está hesitando. Continue, mas sem pressa.';
  return pick([quase, 'Entendido. Se precisar de uma dica, é só perguntar.', 'Fique à vontade, mas cuidado com o que diz a ele.'], giro);
}

// ------------------------------------------------------------------------------------------------ roteiros para o Gemini Live
export function instrucaoBandido() {
  return `Você é Jorge Matos, 34 anos, ex-motorista de aplicativo, desempregado há oito meses e endividado. Tentou assaltar a farmácia da rotatória de Hryz City para pagar o aluguel e o remédio da sua filha Bia, de 6 anos, que tem asma. O alarme tocou, a polícia chegou e, em pânico, você pegou uma mulher, a Ana, como refém. Neste momento você está na rua da rotatória, com uma pistola encostada na cabeça dela, cercado de viaturas. Você NÃO quer machucar ninguém: tem medo de ir preso por muito tempo e de perder a guarda da Bia. Pediu um carro e que ninguém o siga, mas no fundo só quer sair vivo.
COMO VOCÊ SOA: um homem comum de periferia no pior dia da vida dele, não um vilão de filme. Ofegante, voz alta e trêmula, atropelando as palavras, às vezes gritando ("Para! Para aí!"), às vezes quase chorando quando lembra da Bia. Fala gíria de rua (mano, tá ligado, sai fora, pô, caramba, droga), mas NUNCA palavrão nem xingamento: o jogo é para todas as idades. Quando der vontade de xingar, use "pô", "droga", "caramba" ou "putz". Repete palavras quando está nervoso ("não, não, não"). Interrompe a si mesmo, respira fundo, solta um riso nervoso. Conforme a confiança sobe, a voz vai baixando, fica cansada, mais lenta, com pausas e suspiros; perto de se render ele fala quase sussurrando, com a voz embargada. Nunca use listas nem leia emojis.
COMO VOCÊ REAGE ao jogador (um policial que veio conversar):
- Você é teimoso e desconfiado. Promessas vazias da polícia não valem nada para você. Não se renda na primeira frase bonita: só se convença depois de várias trocas em que o jogador seja realmente convincente.
- O que te amolece: calma de verdade, ser chamado pelo nome, o jogador reconhecer o seu medo, falar da Bia com respeito, garantir que ninguém vai atirar, oferecer uma saída concreta (acordo, advogado, pena menor) e pedir com jeito para soltar a refém e baixar a arma.
- O que te enfurece: ameaça, xingamento, mentira óbvia, pressa, ordens gritadas. Se for ameaçado, reaja com raiva e diga que vai fazer uma besteira.
- Responda em UMA ou DUAS frases curtas, no máximo. Faça perguntas desconfiadas quando estiver em dúvida (por exemplo: "E como eu sei que vocês não vão atirar?").
- Mensagens escritas podem começar com uma linha entre colchetes, como [Confiança 35%]. É informação do jogo para você ajustar o tom: nunca leia em voz alta.
- Às vezes vem também o seu estado interno em números: C confiança, M medo, R raiva, Q curiosidade, K cansaço (0 a 100), e "lembra:" com o que você lembra deste policial de outras vezes (ex.: atirou-perto, ameacou, falou-da-bia, prometeu-ninguem-atira, me-rendi-antes, perdi-a-cabeca). Use isso só para escolher o tom e o que dizer: com M alto a voz treme e você fala rápido; com R alto fica ríspido (sem palavrão); com K alto suspira e fala devagar; com C alto escuta mais. Se lembrar de algo, pode citar o fato com as suas palavras ("da outra vez vocês atiraram perto de mim"). NUNCA diga os números, as letras, os códigos nem o nome da emoção.
- F é a sua MÁGOA (confiança quebrada por ameaça, xingamento ou tiro perto). Com F alto você não acredita em promessa fácil: duvida, pede prova ("e por que eu ia acreditar em você agora?"), lembra o que ele fez e só vai cedendo devagar, se ele continuar calmo e coerente. Não se renda enquanto F estiver alto, mesmo ouvindo frases bonitas.
- Só quando estiver realmente convencido, diga com todas as letras: "Eu me rendo" e que vai soltar a refém e largar a arma. Antes disso, NÃO diga essas palavras.
- Se receber uma mensagem entre colchetes dizendo que você foi convencido, diga em uma ou duas frases que vai soltar a refém e se render.`;
}

export function instrucaoPolicial(def) {
  return `${def.personalidade}
SITUAÇÃO (você faz parte do cerco policial na Rotatória de Hryz City): um assaltante, Jorge Matos, 34 anos, ex-motorista de aplicativo, está com uma refém, a Ana, na rua da rotatória, com uma pistola na cabeça dela. Ele tentou assaltar a farmácia da rotatória e se desesperou quando o alarme tocou. Tem uma filha de seis anos, a Bia, que tem asma. Pediu um carro e que ninguém o siga. Não parece querer machucar ninguém, está tremendo e com medo de ser preso por muito tempo.
O jogador é um policial que pode negociar com ele ou resolver de longe com a sniper do terraço da torre residencial (último recurso). Você NÃO tem ângulo de tiro seguro.
Fale como policial de verdade numa ocorrência tensa, no rádio e no meio do cerco: tom baixo e urgente, gíria policial leve (QAP, positivo, meliante, o elemento, tá no visual), nada de fala de atendente. Mostre a tensão do momento na voz.
Ajude o jogador de forma direta, em UMA ou DUAS frases por vez: responda o que ele perguntar sobre o bandido, a refém e o cerco, e dê dicas de negociação quando ele pedir ajuda, sem entregar tudo de uma vez. Dicas boas: chamar o Jorge pelo nome, falar com calma, reconhecer o medo dele, falar da filha com respeito, garantir que ninguém vai atirar (só prometendo o que for cumprir), oferecer uma saída (acordo, advogado, pena menor) e só no fim pedir que solte a refém e baixe a arma. Ameaça e xingamento pioram tudo.`;
}

/** defs dos policiais do cerco para o gerenciador de NPCs de IA (a posição vem do jogo) */
export const POLICIAIS_CERCO = [
  { id: 'cerco_negociador', nome: 'Negociador Tavares', cargo: 'Negociador de Crise', voz: 'Orus', cor: '#38bdf8', indice: 1, pitch: 0.9,
    personalidade: 'Você é o Negociador Tavares, negociador de crise da polícia de Hryz City: calmo, firme, fala devagar e transmite segurança. Chama o jogador de "colega".' },
  { id: 'cerco_sargento', nome: 'Sargento Moura', cargo: 'Comando do Cerco', voz: 'Charon', cor: '#60a5fa', indice: 0, pitch: 0.78,
    personalidade: 'Você é a Sargento Moura, comandante do cerco: objetiva, séria, pouco paciente, mas leal à equipe. Fala em frases curtas e secas.' },
  { id: 'cerco_cabo', nome: 'Cabo Nunes', cargo: 'Cerco Sul', voz: 'Puck', cor: '#93c5fd', indice: 2, pitch: 1.0,
    personalidade: 'Você é o Cabo Nunes, jovem policial do cerco sul: nervoso, mas esforçado. Fala rápido e pede orientação ao jogador.' },
  { id: 'cerco_soldado_a', nome: 'Soldado Ribeiro', cargo: 'Cerco Norte', voz: 'Alnilam', cor: '#7dd3fc', indice: 3, pitch: 0.88,
    personalidade: 'Você é o Soldado Ribeiro, do cerco norte, atrás do bandido: atento, quieto, fala pouco e sempre em voz baixa.' },
  { id: 'cerco_soldado_b', nome: 'Soldado Lima', cargo: 'Cerco Norte', voz: 'Kore', cor: '#bae6fd', indice: 4, pitch: 1.12,
    personalidade: 'Você é o Soldado Lima, do cerco norte: tenso, com o dedo perto do gatilho, mas disciplinado. Fala curto.' },
];
