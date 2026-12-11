// Gerenciador de NPCs de IA em Tempo Real (Gemini 4 Live) + Áudio Espacial (raio 10 m -> 100%)
// Inclui:
// - Delegacia Central: Delegado Renato, Investigadora Clara e Policial Marcos debatendo 3 crimes em aberto
//   e decidindo o plano policial junto com o jogador
// - Escola Hryz: Professores de Física, Biologia, História e Filosofia (conversa livre sobre qualquer tema)
// - Hospital Hryz: Médico Dr. Gabriel
// - Praça Central: Cidadãos únicos com vozes e personalidades distintas

import * as THREE from 'three';
import { Personagem } from '../videos/biblioteca3d/personagens/elenco/elenco.js';
import { instalarAnimacoesUniversal } from '../videos/biblioteca3d/animacoes/universal.js';
import {
  RAIO_AUDIO_NPC,
  ConfigIA,
  CaptadorMicrofone,
  ReconhecedorFala,
  SessaoGeminiLive,
  calcularGanhoProximidade,
  calcularPanEstereo,
} from './ia_live.js';
import { VozAvancada } from './voz_tts.js';
import { O_DELEGACIA, O_ESCOLA, O_HOSPITAL } from './interiores.js';
import { GerenciadorEscolaFisica } from './escola_fisica.js';
import { GerenciadorEscolaMaterias } from './escola_materias.js';
import { CASOS_HOSPITAL, GerenciadorHospitalPlantao } from './hospital_plantao.js';

const STORAGE_CASOS = 'hryz_delegacia_casos_v1';

// ====================================================================================================
// 3 Casos Criminais em Aberto na Delegacia Central (seguros, investigativos e colaborativos)
// ====================================================================================================
export const CASOS_DELEGACIA_PADRAO = [
  {
    id: 'caso_sombra',
    titulo: 'O "Sombra da Madrugada"',
    categoria: 'Crimes em Série',
    resumo: 'Suspeito misterioso atua sempre por volta das 03h da manhã e deixou símbolos feitos com giz azul em três pontos entre a Praça Central e a Rodovia. Ainda não há rosto identificado.',
    pistas: [
      'Marca de pneu esportivo novo na Praça Central',
      'Silhueta de jaqueta escura captada às 03h14 por câmera do Centro',
      'Testemunha ouviu escapamento modificado seguindo rumo à Rodovia',
    ],
    propostas: [
      'Montar campana discreta na Praça Central após 02h',
      'Cruzar câmeras de velocidade e placas na saída da Rodovia',
      'Periciar a composição do giz azul e o padrão dos pneus',
    ],
    status: 'Em aberto',
    decisao: null,
    debatePrevio: [
      { quem: 'delegado_renato', txt: 'Pessoal, terceiro ponto marcado com giz azul às 03h14. O "Sombra da Madrugada" segue um padrão claro entre a Praça e a Rodovia.' },
      { quem: 'investigadora_clara', txt: 'Pelas câmeras do Centro, a silhueta usa sempre o mesmo trajeto. Mas os sulcos do pneu esportivo sugerem um carro modificado guardado perto dali.' },
      { quem: 'policial_marcos', txt: 'Se ele foge pela Rodovia todo dia nesse horário, uma blitz discreta ou rastreio nas câmeras pega ele hoje mesmo. O que vocês acham?' },
    ],
  },
  {
    id: 'caso_bebado',
    titulo: 'Batida na Rotatória (Motorista Embriagado)',
    categoria: 'Trânsito / Fuga',
    resumo: 'Um motorista aparentemente embriagado bateu forte contra um poste e atingiu um carro estacionado perto da Rotatória, fugindo a pé antes da viatura chegar.',
    pistas: [
      'Para-choque dianteiro solto com placa parcial HRY-4...',
      'Comanda de bar das 23h40 caída no banco do passageiro',
      'Testemunha viu o motorista mancando em direção ao bairro vizinho',
    ],
    propostas: [
      'Checar câmeras do bar e prontuários no Hospital Hryz',
      'Fazer varredura no bairro vizinho e checar o registro da placa',
      'Intimar o dono do veículo no endereço cadastrado',
    ],
    status: 'Em aberto',
    decisao: null,
    debatePrevio: [
      { quem: 'policial_marcos', txt: 'Na Rotatória o cara destruiu o poste e sumiu a pé! A testemunha garantiu que ele saiu mancando e cheirando a álcool.' },
      { quem: 'investigadora_clara', txt: 'Temos metade da placa no para-choque e uma comanda de bar de 23h40. Se ele torceu o pé na batida, pode ter passado pelo Hospital Hryz.' },
      { quem: 'delegado_renato', txt: 'Bem observado, Clara. Precisamos decidir rápido se fechamos o cerco pelo endereço do carro ou checamos bar e hospital primeiro.' },
    ],
  },
  {
    id: 'caso_extorsao',
    titulo: 'Desaparecimento e Extorsão na Torre Comercial',
    categoria: 'Sequestro / Extorsão',
    resumo: 'Um empresário desapareceu do próprio escritório na Torre Comercial deixando um bilhete de extorsão exigindo transferência e um chip pré-pago descartado.',
    pistas: [
      'Bilhete exigindo transferência até a meia-noite de hoje',
      'Último sinal do chip descartável detectado próximo ao Estádio',
      'Sócio da empresa alterou a senha do cofre duas horas antes',
    ],
    propostas: [
      'Rastrear a antena próxima ao Estádio com apoio tático',
      'Trazer o sócio para depor na Delegacia imediatamente',
      'Preparar operação monitorada no ponto de entrega',
    ],
    status: 'Em aberto',
    decisao: null,
    debatePrevio: [
      { quem: 'investigadora_clara', txt: 'O sinal da antena perto do Estádio durou só doze segundos, mas coincide com o horário em que o sócio mexeu no cofre da Torre Comercial.' },
      { quem: 'delegado_renato', txt: 'Coincidência demais para ignorar. Mas se o empresário estiver mesmo em cativeiro, qualquer movimento errado coloca a vítima em risco.' },
      { quem: 'policial_marcos', txt: 'Delegado, posso ir com a viatura até os arredores do Estádio enquanto vocês chamam o sócio pra depor. Qual plano fechamos?' },
    ],
  },
];

// ====================================================================================================
// Definições de Todos os NPCs de IA em Tempo Real (cada um com modelo, personalidade e voz única)
// ====================================================================================================
export const NPCS_IA_DEFS = [
  // ---- DELEGACIA CENTRAL ----
  {
    id: 'delegado_renato',
    nome: 'Delegado Renato',
    cargo: 'Delegado Titular',
    local: 'delegacia',
    modeloGlb: 'pai.glb',
    voz: 'Charon',
    cor: '#38bdf8',
    corHex: 0x38bdf8,
    lx: -2.2,
    lz: -2.5,
    ry: 0.48,
    expressao: 'neutro',
    personalidade: 'Você é o Delegado Renato Vasconcelos, chefe experiente e analítico da Delegacia Central de Hryz City. Fala em português do Brasil com tom firme, calmo e respeitoso. Você coordena os policiais Clara Mendes e Marcos Silva nos casos em aberto da cidade, faz perguntas estratégicas ao jogador e ajuda a decidir juntos qual será o próximo passo da investigação. Respostas naturais, faladas e concisas (2 a 4 frases).',
  },
  {
    id: 'investigadora_clara',
    nome: 'Insp. Clara',
    cargo: 'Investigadora & Perita',
    local: 'delegacia',
    modeloGlb: 'mae.glb',
    voz: 'Kore',
    cor: '#c084fc',
    corHex: 0xc084fc,
    lx: 1.8,
    lz: -2.1,
    ry: -0.58,
    expressao: 'neutro',
    personalidade: 'Você é a Investigadora Clara Mendes, perita criminal detalhista e perspicaz da Delegacia Central de Hryz City. Fala em português do Brasil de forma objetiva, inteligente e observadora, sempre conectando pistas físicas, câmeras e contradições nos depoimentos. Debate com o Delegado Renato e o Policial Marcos e ouve as ideias do jogador para fechar um plano. Respostas faladas curtas e naturais (2 a 4 frases).',
  },
  {
    id: 'policial_marcos',
    nome: 'Policial Marcos',
    cargo: 'Patrulha Tática',
    local: 'delegacia',
    modeloGlb: 'policial.glb',
    voz: 'Fenrir',
    cor: '#60a5fa',
    corHex: 0x60a5fa,
    lx: 0.0,
    lz: -3.2,
    ry: 0.0,
    expressao: 'neutro',
    personalidade: 'Você é o Oficial Marcos Silva, policial de rua energético e prático da Delegacia Central de Hryz City. Conhece cada esquina (Praça Central, Rotatória, Rodovia, Estádio) e prefere ação rápida e blitz bem montada, mas respeita a estratégia do Delegado Renato, da Clara e do jogador. Fala em português do Brasil coloquial e natural (2 a 4 frases).',
  },

  // ---- ESCOLA HRYZ (Sala de Aula: Física, Biologia, História e Filosofia) ----
  {
    id: 'prof_fisica',
    nome: 'Prof. Henrique',
    cargo: 'Física',
    local: 'escola',
    modeloGlb: 'terno2.glb',
    voz: 'Orus',
    cor: '#facc15',
    corHex: 0xfacc15,
    lx: -4.2,
    lz: -3.2,
    ry: 0.22,
    expressao: 'sorriso',
    personalidade: 'Você é o Professor Henrique Almeida, professor apaixonado de Física na Escola Hryz. Adora explicar mecânica, gravidade, relatividade, física quântica, foguetes e qualquer curiosidade do universo com analogias simples e empolgantes em português do Brasil. Pode conversar livremente sobre qualquer assunto que o jogador trouxer (2 a 4 frases faladas).',
  },
  {
    id: 'prof_biologia',
    nome: 'Profa. Beatriz',
    cargo: 'Biologia',
    local: 'escola',
    modeloGlb: 'faxineira.glb',
    voz: 'Aoede',
    cor: '#4ade80',
    corHex: 0x4ade80,
    lx: -1.8,
    lz: -3.9,
    ry: 0.06,
    expressao: 'sorriso',
    personalidade: 'Você é a Professora Beatriz Nogueira, bióloga curiosa e cativante da Escola Hryz. Ama genética, neurociência, evolução, células e ecologia (e até comenta sobre o T. rex da Selva de Hryz!). Conversa sobre qualquer tema com clareza em português do Brasil (2 a 4 frases faladas).',
  },
  {
    id: 'prof_historia',
    nome: 'Prof. Eduardo',
    cargo: 'História',
    local: 'escola',
    modeloGlb: 'pai.glb',
    voz: 'Fenrir',
    cor: '#fb923c',
    corHex: 0xfb923c,
    lx: 1.8,
    lz: -3.9,
    ry: -0.06,
    expressao: 'neutro',
    personalidade: 'Você é o Professor Eduardo Tavares, professor de História da Escola Hryz e um grande contador de histórias. Sabe tudo sobre civilizações antigas, história do Brasil, guerras, invenções e política, mas conversa sobre qualquer tema atual ou antigo em português do Brasil de modo envolvente (2 a 4 frases faladas).',
  },
  {
    id: 'prof_filosofia',
    nome: 'Profa. Sofia',
    cargo: 'Filosofia',
    local: 'escola',
    modeloGlb: 'mae.glb',
    voz: 'Leda',
    cor: '#f472b6',
    corHex: 0xf472b6,
    lx: 5.2,
    lz: -3.6,
    ry: -0.18,
    expressao: 'sorriso',
    personalidade: 'Você é a Professora Sofia Vasconcelos, filósofa reflexiva e acolhedora da Escola Hryz. Dialoga no estilo socrático sobre ética, sentido da vida, estoicismo, livre-arbítrio, inteligência artificial e qualquer pergunta do jogador em português do Brasil (2 a 4 frases faladas).',
  },

  // ---- HOSPITAL HRYZ ----
  {
    id: 'medico_gabriel',
    nome: 'Dr. Gabriel',
    cargo: 'Médico Plantonista',
    local: 'hospital',
    modeloGlb: 'homem.glb',
    voz: 'Puck',
    cor: '#10b981',
    corHex: 0x10b981,
    lx: 0.2,
    lz: -2.2,
    ry: 0.0,
    expressao: 'sorriso',
    personalidade: 'Você é o Dr. Gabriel Costa, médico plantonista atencioso e bem-humorado do Hospital Hryz. Conversa sobre saúde, medicina, primeiros socorros, rotina de emergência ou qualquer outro assunto que o jogador quiser em português do Brasil (2 a 4 frases faladas).',
  },

  // ---- PRAÇA CENTRAL / CIDADE ----
  {
    id: 'cidadao_lucas',
    nome: 'Lucas "DJ"',
    cargo: 'Músico Urbano',
    local: 'cidade',
    modeloGlb: 'jovem_a.glb',
    voz: 'Puck',
    cor: '#fbbf24',
    corHex: 0xfbbf24,
    wx: 212,
    wz: 136,
    ry: 0.6,
    expressao: 'sorriso',
    personalidade: 'Você é o Lucas, um músico jovem e observador que sempre curte a Praça Central de Hryz City. Gosta de música, carros esportivos, cultura pop e das histórias bizarras que acontecem na cidade. Conversa sobre qualquer tema com bom humor em português do Brasil (2 a 4 frases faladas).',
  },
  {
    id: 'cidada_helena',
    nome: 'Dona Helena',
    cargo: 'Moradora da Praça',
    local: 'cidade',
    modeloGlb: 'velha.glb',
    voz: 'Zephyr',
    cor: '#fb7185',
    corHex: 0xfb7185,
    wx: 220,
    wz: 128,
    ry: -2.4,
    expressao: 'sorriso',
    personalidade: 'Você é a Dona Helena, moradora antiga e muito perspicaz que conhece todo mundo na Praça Central de Hryz City. É simpática, cheia de boas histórias e conversa com carinho sobre qualquer assunto em português do Brasil (2 a 4 frases faladas).',
  },
];

function criarPlacaNomeSprite(nome, cargo, corHex = '#38bdf8') {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 144;
  const ctx = canvas.getContext('2d');

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.minFilter = THREE.LinearFilter;

  const redesenhar = (falando = false, pctVol = 0) => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Fundo cápsula glass discreta
    ctx.fillStyle = falando ? 'rgba(12, 34, 62, 0.85)' : 'rgba(15, 23, 42, 0.65)';
    const x = 24, y = 16, w = canvas.width - 48, h = canvas.height - 32, r = 24;
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = falando ? '#fde047' : corHex;
    ctx.lineWidth = falando ? 6 : 4;
    ctx.stroke();

    // Cargo + indicador de áudio
    ctx.fillStyle = falando ? '#fde047' : corHex;
    ctx.font = '800 22px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const suf = falando ? ` · 🔊 FALANDO (${pctVol}%)` : (pctVol > 0 ? ` · 🎧 ${pctVol}%` : '');
    ctx.fillText(`${cargo.toUpperCase()}${suf}`, canvas.width / 2, 48);

    // Nome
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 36px system-ui, sans-serif';
    ctx.fillText(nome, canvas.width / 2, 92);

    tex.needsUpdate = true;
  };

  redesenhar(false, 0);

  const sprite = new THREE.Sprite(
    new THREE.SpriteMaterial({ map: tex, transparent: true, opacity: 0.9, depthWrite: false })
  );
  sprite.scale.set(0.88, 0.23, 1);
  sprite.position.set(0, 2.04, 0);
  sprite.userData.redesenhar = redesenhar;
  return sprite;
}

// Direção de atuação para TODAS as vozes do Gemini Live: personagem vivo, nada de locutor formal.
export const ATUACAO_VOZ = `COMO ATUAR (muito importante): você é um ator dublando este personagem num jogo, não um assistente.
- Fique 100% no papel o tempo todo. Nunca diga que é uma IA, nunca soe como atendente, locutor de rádio ou robô.
- Interprete com a VOZ: deixe a emoção do momento aparecer no ritmo, no volume e na respiração. Nervoso fala rápido e atropela; cansado suspira; bravo sobe o tom; com medo a voz falha; aliviado solta o ar.
- Fale como gente de verdade do Brasil fala na rua: português coloquial, contrações (tô, tá, pra, cê, né), gírias leves do personagem, frases que às vezes começam de novo ("eu... não, escuta").
- Use pausas, hesitações e interjeições naturais (ahn, pô, ei, olha, caramba, putz, hã?) quando combinar com o momento, sem exagerar em toda frase.
- Nada de formalidade: sem "prezado", "certamente", "compreendo sua preocupação", "estou à disposição", nem resumos ou explicações didáticas. Reaja ao que ouviu, como numa conversa.
- Respostas curtas e vivas, uma ou duas frases na maioria das vezes, a menos que o personagem precise explicar algo.
- Texto entre colchetes [assim] é informação do jogo: use para ajustar a emoção, mas nunca leia em voz alta. Também não leia emojis.
- NÃO ANUNCIE O QUE SENTE: nada de "tô nervoso", "tô com medo", "fico aliviado", "falo com calma", "estou com raiva". Ninguém narra a própria emoção; ela aparece só no jeito de falar (ritmo, volume, respiração, voz falhando).
- SEM PALAVRÕES nem xingamentos, nunca, nem leves (o jogo é para todas as idades). No lugar, use "pô", "droga", "caramba", "putz", "nossa".
- NUNCA fale nem escreva rubricas ou indicações de cena: nada de "[suaviza o tom]", "(risos)", "*suspira*", "tom compreensivo", "pausa". Diga só as palavras que o personagem fala; a emoção vai inteira no jeito de falar.`;

// Tira da legenda rubricas que escaparem do modelo: [suaviza o tom], (risos), *suspira* — inclusive um colchete ainda aberto no meio do streaming.
const TROCA_PALAVROES = [
  [/\bputa que (?:o )?pariu\b/gi, 'putz'], [/\bpqp\b/gi, 'putz'], [/\bcaralh\w*/gi, 'caramba'], [/\bporra\b/gi, 'pô'],
  [/\bmerd\w*/gi, 'droga'], [/\bfoda-?se\b/gi, 'que se dane'], [/\bfod\w*/gi, 'ferr…'], [/\bcacete\b/gi, 'caramba'],
  [/\bdesgra[çc]\w*/gi, 'droga'], [/\bfilh[oa] da puta\b/gi, 'safado'], [/\barrombad\w*/gi, 'safado'], [/\bcuz[aã]o\b/gi, 'safado'],
  [/\bviad\w*/gi, 'cara'], [/\bput[ao]s?\b/gi, 'droga'], [/\bbost\w*/gi, 'droga'], [/\bvagabund\w*/gi, 'safado'],
];
export function filtrarPalavroes(t) {
  if (!t) return t;
  for (const [re, troca] of TROCA_PALAVROES) t = t.replace(re, m => (m[0] === m[0].toUpperCase() && m[0] !== m[0].toLowerCase()) ? troca[0].toUpperCase() + troca.slice(1) : troca);
  return t;
}
export function limparRubricas(t) {
  if (!t) return t;
  t = filtrarPalavroes(t);
  return t.replace(/\[[^\]]*\]/g, ' ').replace(/\[[^\]]*$/, ' ')
    .replace(/\*[^*]{1,60}\*/g, ' ')
    .replace(/\((?:[^()0-9]{0,40}\b(?:risos?|risada|suspir\w*|pausa|tom|ri|rindo|sorri\w*|tosse|baixinho|sussurr\w*|grita\w*|gritando|nervos\w*|irritad\w*|calm\w*|compreensiv\w*|suaviz\w*)\b[^()0-9]{0,40})\)/gi, ' ')
    .replace(/\s{2,}/g, ' ').replace(/^\s+([,.!?])/, '$1').trim();
}

export class GerenciadorNpcsIA {
  constructor(opc) {
    this.scene = opc.scene;
    this.base = opc.base || './videos/biblioteca3d';
    this.interiores = opc.interiores;
    this.motorAudio = opc.motorAudio;
    this.toast = opc.toast || (() => {});
    this.abrirConfig = opc.abrirConfig || (() => {});

    this.npcs = new Map();       // id -> runtime npc object
    this._promessasLocal = new Map();
    this._cacheGlb = new Map();

    this.casos = this._carregarCasos();
    this.casoAtivoId = this.casos[0].id;
    this.alvoNpcId = null;

    this.microfone = new CaptadorMicrofone();
    this.reconhecedor = new ReconhecedorFala();   // sem chave do Gemini: o navegador transcreve a sua voz
    this.vozAvancada = new VozAvancada(this.motorAudio);   // NPCs com `ttsAvancado` (o bandido): texto + tom do modelo, voz do Gemini TTS
    this._reconhecedorTTS = false;                  // o reconhecedor do navegador está ouvindo para um NPC de voz avançada (mesmo com chave)
    this._alvoManualAte = 0;                       // depois de escolher o NPC à mão, o alvo automático espera alguns segundos
    this.micAtivo = false;
    this._autoMicDisparado = false;

    this._localAnterior = 'cidade';
    this._debateTimer = 1.6;
    this._debateOradorIdx = 0;
    this._debatePreviewIdx = 0;
    this._debateUltimoTexto = '';
    this._painelCasosAberto = false;
    this._chatExpandido = false;
    this._legendaTimer = 0;
    this._legendaDuracao = 6.5;

    this._hudMsgs = [];
    this._uiBound = false;
    this._ultHudRender = 0;
    this._camRight = new THREE.Vector3(1, 0, 0);

    // Cache de elementos DOM
    this.elHudProx = document.getElementById('hud-ia-prox');
    this.elNpcsRow = document.getElementById('ia-npcs-row');
    this.elTranscript = document.getElementById('ia-transcript');
    this.elBtnMic = document.getElementById('ia-btn-mic');
    this.elMicBarra = document.getElementById('ia-mic-nivel');
    this.elInput = document.getElementById('ia-chat-input');
    this.elBtnEnviar = document.getElementById('ia-btn-enviar');
    this.elAvisoChave = document.getElementById('ia-aviso-chave');
    this.elPainelCasos = document.getElementById('hud-delegacia-casos');
    this.elMiniAlvo = document.getElementById('ia-mini-alvo');
    this.elBtnChatToggle = document.getElementById('ia-btn-chat-toggle');
    this.elBtnChatFechar = document.getElementById('ia-btn-chat-fechar');
    this.elBtnCfgMini = document.getElementById('ia-btn-cfg-mini');

    this._bindUI();
    this.interiores?.atualizarQuadroCrimes?.(this.casos, this.casoAtivoId);
    this._escolaSaudouTema = null;
    this._escolaSaudacaoTimer = 1.0;
    this._hospitalSaudouCaso = null;
    this._hospitalSaudacaoTimer = 1.0;
    this._pracaSaudouIds = new Set();
    this._pracaSaudacaoTimer = 0.8;
    this.escolaFisica = new GerenciadorEscolaFisica({
      interiores: this.interiores,
      toast: this.toast,
      darPontos: opc.darPontos || (() => {}),
      onIniciarReforco: (tema, fala) => this._aoIniciarReforcoFisica(tema, fala),
      onPerguntaRapida: txt => this.enviarMensagem(txt, 'prof_fisica'),
      onResultadoProva: (tema, res, desbloqueou) => this._aoResultadoProvaFisica(tema, res, desbloqueou),
      onMudarTema: tema => this._aoMudarTemaFisica(tema),
    });
    this.escolaMaterias = new GerenciadorEscolaMaterias({
      interiores: this.interiores,
      toast: this.toast,
      darPontos: opc.darPontos || (() => {}),
      onIniciarDebate: (mat, fala) => this._aoIniciarDebateMateria(mat, fala),
      onResultado: (mat, res) => this._aoResultadoMateria(mat, res),
    });
    this.hospitalPlantao = new GerenciadorHospitalPlantao({
      interiores: this.interiores,
      toast: this.toast,
      darPontos: opc.darPontos || (() => {}),
      curarJogador: opc.curarJogador || (() => {}),
      onIniciarConsulta: (caso, fala) => this._aoIniciarConsultaHospital(caso, fala),
      onPerguntaRapida: txt => this.enviarMensagem(txt, 'medico_gabriel'),
      onCasoResolvido: (caso, res) => this._aoResolverHospital(caso, res),
    });

    ConfigIA.inscrever(cfg => {
      this.motorAudio?.definirVolumeMestre(cfg.volumeMestre);
      this._atualizarAvisoChave();
      if (this.micAtivo && !this._reconhecedorTTS && (this.reconhecedor.ativo === ConfigIA.temChave() || (!ConfigIA.temChave() && this.microfone.ativo))) this.alternarMicrofone(false);
      // Se chave foi removida, encerra sessões abertas; se adicionada, permite reconexão natural
      if (!ConfigIA.temChave()) {
        for (const npc of this.npcs.values()) {
          if (npc.sessao) {
            npc.sessao.encerrar();
            npc.sessao = null;
          }
        }
      } else {
        for (const npc of this.npcs.values()) {
          if (npc.sessao) {
            npc.sessao.encerrar();
            npc.sessao = null;
          }
        }
      }
      this._renderHud(true);
    });
  }

  // ====================================================================================================
  // Casos Criminais da Delegacia (Persistência + Decisão Colaborativa)
  // ====================================================================================================
  _carregarCasos() {
    let salvos = {};
    try {
      salvos = JSON.parse(localStorage.getItem(STORAGE_CASOS) || '{}') || {};
    } catch (_) {}
    return CASOS_DELEGACIA_PADRAO.map(c => {
      const s = salvos[c.id];
      return {
        ...c,
        pistas: [...c.pistas],
        propostas: [...c.propostas],
        debatePrevio: [...c.debatePrevio],
        status: s?.decisao ? 'Plano definido' : 'Em aberto',
        decisao: s?.decisao || null,
      };
    });
  }

  _salvarCasos() {
    try {
      const out = {};
      for (const c of this.casos) {
        if (c.decisao) out[c.id] = { decisao: c.decisao };
      }
      localStorage.setItem(STORAGE_CASOS, JSON.stringify(out));
    } catch (_) {}
  }

  obterCasoAtivo() {
    return this.casos.find(c => c.id === this.casoAtivoId) || this.casos[0];
  }

  selecionarCaso(id) {
    const caso = this.casos.find(c => c.id === id);
    if (!caso) return;
    this.casoAtivoId = caso.id;
    this._debatePreviewIdx = 0;
    this._debateUltimoTexto = '';
    this._debateTimer = 0.6;
    this.interiores?.atualizarQuadroCrimes?.(this.casos, this.casoAtivoId);
    this._renderPainelCasos();

    // Atualiza instrução das sessões da Delegacia se estiverem conectadas
    for (const npc of this.npcs.values()) {
      if (npc.def.local === 'delegacia' && npc.sessao) {
        npc.sessao.atualizarSistema(this._montarInstrucao(npc.def));
      }
    }
    this._registrarMsg('Sistema', `📌 Caso em pauta: ${caso.titulo}`, '#7dd3fc');
    this._renderHud(true);
  }

  registrarDecisaoCaso(id, textoDecisao) {
    const caso = this.casos.find(c => c.id === id) || this.obterCasoAtivo();
    const plano = (textoDecisao || '').trim();
    if (!caso || !plano) return false;
    caso.decisao = plano;
    caso.status = 'Plano definido';
    this._salvarCasos();
    this.interiores?.atualizarQuadroCrimes?.(this.casos, this.casoAtivoId);
    if (window.innerWidth <= 900 || window.innerHeight <= 540 || document.body.classList.contains('modo-touch')) {
      this._painelCasosAberto = false;
    }
    this._renderPainelCasos();
    this._registrarMsg('Decisão Conjunta', `✅ Plano para "${caso.titulo}": ${plano}`, '#4ade80');
    this.toast(`✅ Plano definido com a equipe: ${plano}`);

    // Delegado Renato reage à decisão conjunta (Live se conectado ou prévia)
    const renato = this.npcs.get('delegado_renato');
    if (renato && this.interiores?.localAtual === 'delegacia') {
      const cue = `[O jogador e a equipe acabaram de fechar a decisão oficial para o caso "${caso.titulo}": "${plano}". Confirme a decisão em voz alta em 2 frases e dê o próximo comando à Clara e ao Marcos.]`;
      if (ConfigIA.temChave()) {
        this._falarComNpcLive(renato, cue);
      } else {
        this._falarPreview(renato, `Combinado! Plano oficial fechado para "${caso.titulo}": ${plano}. Clara e Marcos, vamos executar imediatamente!`, 1);
      }
    }
    return true;
  }

  reabrirCaso(id) {
    const caso = this.casos.find(c => c.id === id) || this.obterCasoAtivo();
    if (!caso) return;
    caso.decisao = null;
    caso.status = 'Em aberto';
    this._salvarCasos();
    this.interiores?.atualizarQuadroCrimes?.(this.casos, this.casoAtivoId);
    this._renderPainelCasos();
    this._registrarMsg('Sistema', `↺ Caso "${caso.titulo}" reaberto para novo debate.`, '#fde047');
  }

  // ====================================================================================================
  // Carregamento dos NPCs 3D (com cache e agrupamento por local)
  // ====================================================================================================
  async carregar() {
    // Carrega só os cidadãos da Praça no boot; Delegacia, Escola e Hospital carregam sob demanda ao entrar
    await this.garantirLocal('cidade');
  }

  garantirLocal(local) {
    if (this._promessasLocal.has(local)) return this._promessasLocal.get(local);
    const defs = NPCS_IA_DEFS.filter(d => d.local === local);
    const prom = Promise.allSettled(defs.map(d => this._carregarNpc(d)));
    this._promessasLocal.set(local, prom);
    return prom;
  }

  async prontoLocal(local = 'delegacia') {
    await this.garantirLocal(local);
    return [...this.npcs.values()].filter(n => n.def.local === local);
  }

  _garantirSombraContato() {
    if (this._sombraContatoMat && this._sombraContatoGeo) return;
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const g = c.getContext('2d');
    const gr = g.createRadialGradient(32, 32, 3, 32, 32, 30);
    gr.addColorStop(0, 'rgba(0,0,0,0.42)');
    gr.addColorStop(0.58, 'rgba(0,0,0,0.16)');
    gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr;
    g.fillRect(0, 0, 64, 64);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    this._sombraContatoGeo = new THREE.PlaneGeometry(0.86, 0.86);
    this._sombraContatoGeo.rotateX(-Math.PI / 2);
    this._sombraContatoMat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false });
  }

  async _carregarNpc(def) {
    if (this.npcs.has(def.id)) return this.npcs.get(def.id);

    const url = `${this.base}/personagens/elenco/${def.modeloGlb}`;
    let pers;
    try {
      let prom = this._cacheGlb.get(url);
      if (!prom) {
        prom = Personagem.carregar(url);
        this._cacheGlb.set(url, prom);
      }
      const basePers = await prom;
      pers = basePers.clonar();
      await instalarAnimacoesUniversal(pers, { preCarregar: ['ParadoPro', 'ConversarEmPe'] });
    } catch (err) {
      console.warn(`[NPC IA] Falha ao carregar ${def.id} (${def.modeloGlb}):`, err);
      return null;
    }

    const sala = this.interiores?.salas?.[def.local];
    const origem = sala ? sala.O : { x: 0, z: 0 };
    const lx = sala ? def.lx : def.wx;
    const lz = sala ? def.lz : def.wz;
    const wx = sala ? origem.x + def.lx : def.wx;
    const wz = sala ? origem.z + def.lz : def.wz;

    pers.obj.position.set(lx, 0, lz);
    pers.obj.rotation.y = def.ry || 0;
    pers.obj.traverse(m => {
      if (m.isMesh) {
        m.castShadow = false;
        m.receiveShadow = false;
        m.frustumCulled = true;
      }
    });
    pers.tocar('ParadoPro');
    pers.piscarAuto(true);
    pers.rosto({ expressao: def.expressao || 'neutro', forca: 0.55 });

    this._garantirSombraContato();
    const sombraContato = new THREE.Mesh(this._sombraContatoGeo, this._sombraContatoMat);
    sombraContato.position.set(0, 0.025, 0);
    sombraContato.renderOrder = 1;
    pers.obj.add(sombraContato);

    // Anel sutil no chão indicando alcance de voz
    const anelChao = new THREE.Mesh(
      new THREE.RingGeometry(0.42, 0.52, 24),
      new THREE.MeshBasicMaterial({
        color: def.corHex || 0x38bdf8,
        transparent: true,
        opacity: 0.35,
        side: THREE.DoubleSide,
        depthWrite: false,
      })
    );
    anelChao.rotation.x = -Math.PI / 2;
    anelChao.position.set(lx, 0.03, lz);

    const placa = criarPlacaNomeSprite(def.nome, def.cargo, def.cor || '#38bdf8');
    pers.obj.add(placa);

    const localAtivo = this.interiores?.localAtual || 'cidade';
    const visInicial = def.local === localAtivo;
    pers.obj.visible = visInicial;
    anelChao.visible = visInicial;

    const pai3D = sala ? sala.grupo : this.scene;
    pai3D.add(pers.obj);
    pai3D.add(anelChao);

    this.motorAudio?.criarCanalNpc(def.id);

    const npc = {
      id: def.id,
      def,
      pers,
      placa,
      anelChao,
      sombraContato,
      wx,
      wz,
      lx,
      lz,
      ryBase: def.ry || 0,
      dist: 999,
      ganho: 0,
      _ultGanho: 0,
      pan: 0,
      dentroRaio: false,
      sessao: null,
      bocaPreview: 0,
      tempoPreviewRestante: 0,
      textoAtual: '',
      ultimaFalaT: -99,
      acaoAtual: 'ParadoPro',
      ultimoPctPlaca: -1,
      ultimoFalandoPlaca: false,
      _ultPlacaT: -1,
      _ultBoca: -1,
    };

    this.npcs.set(def.id, npc);
    return npc;
  }

  // ====================================================================================================
  // Cálculo de Proximidade (re-exportado para testes diretos via __jogo.npcsIA.calcularGanho)
  // ====================================================================================================
  calcularGanho(dist) {
    return calcularGanhoProximidade(dist);
  }

  // ====================================================================================================
  // Instrução de Sistema por NPC (com contexto vivo da Delegacia)
  // ====================================================================================================
  _montarInstrucao(def) {
    if (def.instrucao) return `${def.instrucao()}\n${ATUACAO_VOZ}`;
    let base = `${def.personalidade}\n${ATUACAO_VOZ}`;
    if (def.local === 'delegacia') {
      const caso = this.obterCasoAtivo();
      const outrosCasos = this.casos.map(c => `- ${c.titulo} [${c.decisao ? 'Plano definido: ' + c.decisao : 'Em aberto'}]`).join('\n');
      base += `\n\nCASO EM DEBATE AGORA NA DELEGACIA:
Título: ${caso.titulo} (${caso.categoria})
Resumo: ${caso.resumo}
Pistas: ${caso.pistas.join('; ')}
Status atual: ${caso.decisao ? 'Plano definido -> ' + caso.decisao : 'Em aberto aguardando decisão conjunta com o jogador'}

Todos os casos no quadro da Delegacia:
${outrosCasos}

Você está na sala de investigação junto com o jogador. Debata pistas e ajude a equipe a decidir uma ação concreta juntos.`;
    } else if (def.id === 'prof_fisica' && this.escolaFisica) {
      const tema = this.escolaFisica.obterTemaAtual();
      const nota = this.escolaFisica.estadoSalvo?.notas?.[tema.id];
      const ult = this.escolaFisica.estadoSalvo?.ultimasRespostas?.[tema.id];
      const jaTentou = nota !== undefined ? `Nota anterior neste tema: ${nota.toFixed(1)}/10.` : 'Ainda não entregou a folha deste tema.';
      const temasLista = ['1) Leis de Newton & Energia', '2) Eletromagnetismo, Ondas & Relatividade', '3) O Mundo Quântico (Difícil)'].join(', ');
      base += `\n\nAULA DE REFORÇO & PROVA ESCRITA DE FÍSICA (ESCOLA HRYZ):
Tema atual na lousa e na prova: Tema ${tema.nivel}/3 — "${tema.titulo}" (${tema.dificuldade}).
Fórmulas e conceitos que caem: ${tema.formulasLousa.join(' | ')}
Resumo do conteúdo: ${tema.resumoReforco.join(' ')}
Progresso do aluno: ${jaTentou}${ult ? ' (já escreveu rascunho na folha)' : ''}
Progressão completa de Física: ${temasLista} (a prova mais difícil é a 3ª, sobre o Mundo Quântico).

Seu papel na aula de reforço:
- Diga naturalmente coisas como "Olha, esse vai ser o tema, vamos falar do assunto?" quando apresentar ou mudar de tema.
- Ensine Física de verdade de maneira clara, com analogias e exemplos reais, sem entregar respostas decoradas palavra por palavra para copiar — ajude o aluno a entender de fato.
- O aluno pode fazer literalmente QUALQUER pergunta sobre Física (do básico ao Mundo Quântico) ou qualquer outro assunto antes de escrever na folha da prova.`;
    } else if (['prof_biologia', 'prof_historia', 'prof_filosofia'].includes(def.id) && this.escolaMaterias) {
      const matMap = { prof_biologia: 'biologia', prof_historia: 'historia', filosofia: 'filosofia', prof_filosofia: 'filosofia' };
      const matId = matMap[def.id];
      const mat = this.escolaMaterias.obterMateria?.(matId);
      const lousa = this.escolaMaterias.statusLousa?.() || {};
      const concluida = !!lousa[matId];
      base += `\n\nSALA DE ${matId.toUpperCase()} & DESAFIO ESCRITO (ESCOLA HRYZ):
Matéria: ${mat?.nome ? `${mat.nome} — ${mat.tema}` : def.cargo}
Status atual na lousa: ${concluida ? '✅ Desafio concluído e aprovado!' : 'Em aberto — aluno pode debater com você e preencher a folha de desafio.'}
Seu papel: explique os conceitos reais de ${matId} com clareza e exemplos práticos antes e depois do desafio escrito, permitindo que o aluno tire qualquer dúvida livremente.`;
    } else if (def.id === 'medico_gabriel' && this.hospitalPlantao) {
      const caso = this.hospitalPlantao.obterCasoAtivo?.();
      const lista = CASOS_HOSPITAL.map(c => `- ${c.titulo} [${this.hospitalPlantao.estadoSalvo?.resolvidos?.[c.id] ? 'Estabilizado' : 'Aguardando conduta'}]`).join('\n');
      base += `\n\nPLANTÃO DE EMERGÊNCIA DO HOSPITAL HRYZ:
Caso ativo no monitor e na maca: ${caso?.titulo || 'Triagem de Emergência'}
Resumo clínico: ${caso?.resumo || 'Avaliação de emergência no pronto-socorro.'}
Lista de ocorrências do plantão:
${lista}
Seu papel como Dr. Gabriel: oriente o jogador em medicina clínica segura, explique sinais vitais no monitor ECG e lembre que ele pode fazer check-up completo (curar vida 100%) e escolher a conduta na maca.`;
    } else if (def.id === 'cidadao_lucas' || def.id === 'cidada_helena') {
      const prog = this._resumoCidadeProgresso();
      base += `\n\nVIDA NA PRAÇA CENTRAL DA CIDADE HRYZ:
Você acompanha as notícias da cidade e sabe o progresso atual do jogador:
${prog.texto}.
Comente de forma espontânea, acolhedora e bem-humorada quando o assunto surgir.`;
    }
    return base;
  }

  _garantirSessaoLive(npc) {
    if (!ConfigIA.temChave()) return null;
    if (this._usaVozAvancada(npc)) return null;     // quem fala por TTS não abre sessão de áudio ao vivo (senão responderia duas vezes)
    if (npc.sessao && !npc.sessao.encerrada) { npc.sessao.garantirConexao(); return npc.sessao; }   // se a conexão caiu, volta a abrir (antes ficava morta e o NPC nunca mais te ouvia)
    const cfg = ConfigIA.obter();
    const sessao = new SessaoGeminiLive({
      npcId: npc.id,
      apiKey: cfg.apiKey,
      modelo: cfg.modelo,
      voz: npc.def.voz,
      instrucao: this._montarInstrucao(npc.def),
      motorAudio: this.motorAudio,
      onPronta: () => {
        this._renderHud(true);
      },
      onTranscricaoEntrada: txt => {
        if (txt && txt.trim()) {
          this._registrarMsg('Você (🎤)', txt.trim(), '#7dd3fc', true);
          if (npc.externo) this._acumularFalaVoz(npc, txt);
        }
      },
      onTranscricaoSaida: (chunk, acumulado) => {
        acumulado = limparRubricas(acumulado);
        npc.textoAtual = acumulado;
        npc.ultimaFalaT = performance.now() / 1000;
        this._atualizarLinhaAoVivo(npc.id, npc.def.nome, acumulado, npc.def.cor);
      },
      onFimTurno: finalTxt => {
        finalTxt = limparRubricas(finalTxt);
        if (finalTxt) {
          this._debateUltimoTexto = finalTxt;
          this._atualizarLinhaAoVivo(npc.id, npc.def.nome, finalTxt, npc.def.cor, true);
        }
        npc.textoAtual = '';
        if (finalTxt && npc.externo) { try { npc.hooks.aoFalaNpc?.(finalTxt, npc); } catch (_) {} }
        if (npc.def.local === 'delegacia') {
          this._debateTimer = Math.max(this._debateTimer, 2.8);
        }
      },
      onInterrompido: () => {
        npc.textoAtual = '';
      },
      onErro: msg => {
        this._registrarMsg('Aviso IA', `${npc.def.nome}: ${msg}`, '#f87171');
      },
    });
    npc.sessao = sessao;
    sessao.conectar();
    return sessao;
  }

  _falarComNpcLive(npc, texto) {
    if (!npc || !texto) return;
    const sessao = this._garantirSessaoLive(npc);
    if (!sessao) return;
    this.motorAudio?.interromperNpc(npc.id);
    sessao.enviarTexto(texto);
  }

  _falarPreview(npc, texto, ganho = 0.8) {
    if (!npc || !texto) return;
    npc.textoAtual = texto;
    npc.tempoPreviewRestante = Math.max(2.6, Math.min(6.5, texto.length * 0.055));
    this._debateUltimoTexto = texto;
    this._registrarMsg(npc.def.nome, texto, npc.def.cor);
    if (npc.externo) { try { npc.hooks.aoFalaNpc?.(texto, npc); } catch (_) {} }

    const cfg = ConfigIA.obter();
    if (cfg.vozFallback && !this.motorAudio?.mudo && typeof window.speechSynthesis !== 'undefined') {
      try {
        window.speechSynthesis.cancel();
        const ut = new SpeechSynthesisUtterance(texto);
        ut.lang = 'pt-BR';
        ut.volume = Math.max(0.05, Math.min(1, ganho * cfg.volumeMestre));
        // Diferencia levemente o pitch para dar personalidade mesmo no fallback
        const pitches = {
          delegado_renato: 0.78,
          investigadora_clara: 1.18,
          policial_marcos: 0.94,
          prof_fisica: 0.9,
          prof_biologia: 1.15,
          prof_historia: 0.85,
          prof_filosofia: 1.08,
          medico_gabriel: 1.0,
          cidadao_lucas: 1.05,
          cidada_helena: 1.12,
        };
        ut.pitch = npc.def.pitch ?? pitches[npc.id] ?? 1.0;
        ut.rate = 1.06;
        window.speechSynthesis.speak(ut);
      } catch (_) {}
    }
  }

  // ====================================================================================================
  // Troca de local & limpeza
  // ====================================================================================================
  aoMudarLocal(novoLocal) {
    if (novoLocal === this._localAnterior) return;
    this._localAnterior = novoLocal;
    this.garantirLocal(novoLocal);

    document.body.classList.toggle('em-interior', novoLocal !== 'cidade');
    this._chatExpandido = false;
    this._painelCasosAberto = false;
    this.escolaFisica?.fecharPainel?.();
    this.escolaMaterias?.fecharDesafio?.();
    this.hospitalPlantao?.fecharPainel?.();

    for (const npc of this.npcs.values()) {
      const mesmoLocal = npc.def.local === novoLocal;
      if (npc.pers?.obj && !npc.externo) npc.pers.obj.visible = mesmoLocal;
      if (npc.anelChao) npc.anelChao.visible = mesmoLocal;
      if (npc.sombraContato) npc.sombraContato.visible = mesmoLocal;
      if (!mesmoLocal) {
        npc.dentroRaio = false;
        npc.ganho = 0;
        npc._ultGanho = 0;
        npc.tempoPreviewRestante = 0;
        this.motorAudio?.atualizarEspacial(npc.id, 0, 0);
        this.motorAudio?.interromperNpc(npc.id);
        if (npc.sessao) {
          npc.sessao.encerrar();
          npc.sessao = null;
        }
      }
    }
    this._debateTimer = 1.4;
    this._escolaSaudacaoTimer = 1.0;
    this._hospitalSaudacaoTimer = 1.0;
    this._pracaSaudacaoTimer = 0.8;
    if (novoLocal === 'escola') this._escolaSaudouTema = null;
    if (novoLocal === 'hospital') this._hospitalSaudouCaso = null;
    if (novoLocal === 'cidade') this._pracaSaudouIds?.clear?.();
    this._hudMsgs = [];
    this._legendaTimer = 0;
    this._renderTranscript();
    this._renderPainelCasos();
    this.escolaFisica?.definirNaEscola(novoLocal === 'escola');
    this.hospitalPlantao?.definirNoHospital?.(novoLocal === 'hospital');
    this._renderHud(true);
  }

  // ====================================================================================================
  // Loop por Quadro (Distância, Áudio Espacial 0..10m, Animação Facial, Debate da Delegacia)
  // ====================================================================================================
  atualizar(dt, t, jogador, camera, localAtual = 'cidade', vis = null) {
    if (localAtual !== this._localAnterior) {
      this.aoMudarLocal(localAtual);
    }

    // Vetor "direita" da câmera no plano XZ para áudio estéreo
    const camRight = this._camRight || (this._camRight = new THREE.Vector3(1, 0, 0));
    if (camera) {
      camRight.set(1, 0, 0).applyQuaternion(camera.quaternion);
    } else {
      camRight.set(1, 0, 0);
    }

    const noRaio = [];
    for (const npc of this.npcs.values()) {
      if (npc.externo) { this._atualizarExterno(npc, localAtual, dt, t, jogador, camRight, noRaio); continue; }
      if (npc.def.local !== localAtual) {
        if (npc.pers?.obj?.visible) npc.pers.obj.visible = false;
        if (npc.anelChao?.visible) npc.anelChao.visible = false;
        if (npc.sombraContato?.visible) npc.sombraContato.visible = false;
        continue;
      }

      const d = Math.hypot(jogador.x - npc.wx, jogador.z - npc.wz);
      npc.dist = d;
      npc.dentroRaio = d <= RAIO_AUDIO_NPC;

      const ganho = calcularGanhoProximidade(d, RAIO_AUDIO_NPC);
      const pan = calcularPanEstereo(jogador, { x: npc.wx, z: npc.wz }, camRight);
      npc.ganho = ganho;
      npc.pan = pan;
      if (ganho > 0 || npc._ultGanho) {
        npc._ultGanho = ganho;
        this.motorAudio?.atualizarEspacial(npc.id, ganho, pan);
      }

      if (npc.dentroRaio) {
        noRaio.push(npc);
        if (ConfigIA.temChave() && !npc.sessao && d <= 9.6) {
          this._garantirSessaoLive(npc);
        } else if (npc.sessao) {
          npc.sessao.garantirConexao();                       // sessão que caiu volta sozinha, com espera crescente
        }
      } else if (d > 14.0 && npc.sessao) {
        npc.sessao.encerrar();
        npc.sessao = null;
      }

      // Timer do preview precisa decair mesmo se fora do cone da câmera
      if (npc.tempoPreviewRestante > 0) {
        npc.tempoPreviewRestante = Math.max(0, npc.tempoPreviewRestante - dt);
        npc.bocaPreview = npc.tempoPreviewRestante > 0 ? (0.35 + 0.45 * Math.abs(Math.sin(t * 14))) : 0;
      } else {
        npc.bocaPreview = 0;
      }

      const visCam = (vis && localAtual === 'cidade')
        ? vis.esferaVisivel(npc.wx, 1.0, npc.wz, 1.35, 65 * 65, vis.cx, vis.cz, 12)
        : true;
      npc.pers.obj.visible = visCam;
      npc.anelChao.visible = visCam;
      if (npc.sombraContato) npc.sombraContato.visible = visCam;
      if (!visCam) continue;

      const nivelLive = this.motorAudio?.medirNivelBoca(npc.id) || 0;
      const falandoLive = this.motorAudio?.estaFalando(npc.id) || false;
      const falando = falandoLive || npc.tempoPreviewRestante > 0;
      const boca = Math.max(nivelLive, npc.bocaPreview);

      const bocaNorm = Math.min(1, boca * 1.15);
      if (Math.abs(bocaNorm - (npc._ultBoca ?? -1)) > 0.025) {
        npc._ultBoca = bocaNorm;
        npc.pers.rosto({
          boca: bocaNorm,
          expressao: npc.def.expressao || 'neutro',
        });
      }

      const clipAlvo = falando ? 'ConversarEmPe' : 'ParadoPro';
      if (npc.acaoAtual !== clipAlvo) {
        npc.acaoAtual = clipAlvo;
        npc.pers.tocar(clipAlvo, 0.25);
      }
      npc.pers.atualizar(dt);

      // Gira suavemente para olhar o jogador quando perto ou durante conversa
      const alvoRot = npc.dentroRaio
        ? Math.atan2(jogador.x - npc.wx, jogador.z - npc.wz)
        : npc.ryBase;
      let diff = (alvoRot - npc.pers.obj.rotation.y + Math.PI) % (Math.PI * 2) - Math.PI;
      if (diff < -Math.PI) diff += Math.PI * 2;
      npc.pers.obj.rotation.y += diff * Math.min(1, dt * 3.2);

      // Atualiza anel no chão e placa discreta sobre a cabeça (atenua à distância e quantiza em degraus de 5%)
      npc.anelChao.material.opacity = falando
        ? (0.55 + 0.35 * Math.sin(t * 7))
        : (npc.dentroRaio ? 0.32 : 0.08);
      if (npc.placa?.material) {
        npc.placa.material.opacity = d <= 5 ? 0.92 : Math.max(0.18, 0.92 - (d - 5) * 0.16);
      }
      const pct = Math.min(100, Math.round((ganho * 100) / 5) * 5);
      if (pct !== npc.ultimoPctPlaca || falando !== npc.ultimoFalandoPlaca) {
        if (falando !== npc.ultimoFalandoPlaca || (t - (npc._ultPlacaT ?? -1)) > 0.15) {
          npc.ultimoPctPlaca = pct;
          npc.ultimoFalandoPlaca = falando;
          npc._ultPlacaT = t;
          npc.placa.userData.redesenhar?.(falando, pct);
        }
      }
    }

    noRaio.sort((a, b) => a.dist - b.dist);

    // Seleciona alvo automático se atual saiu do raio; e passa para quem ficou bem mais perto (a não ser que o jogador tenha escolhido à mão)
    if (!this.alvoNpcId || !noRaio.some(n => n.id === this.alvoNpcId)) {
      this.alvoNpcId = noRaio[0]?.id || null;
    } else if (noRaio.length > 1 && performance.now() > this._alvoManualAte) {
      const atual = noRaio.find(n => n.id === this.alvoNpcId);
      if (noRaio[0] !== atual && noRaio[0].dist + 2 < atual.dist) this.alvoNpcId = noRaio[0].id;
    }

    // Modo microfone automático ao entrar no raio de 10 m
    if (ConfigIA.obter().modoMic === 'auto' && ConfigIA.temChave()) {
      if (noRaio.length > 0 && !this.micAtivo && !this._autoMicDisparado) {
        this._autoMicDisparado = true;
        this.alternarMicrofone(true);
      } else if (noRaio.length === 0 && this.micAtivo) {
        this._autoMicDisparado = false;
        this.alternarMicrofone(false);
      }
    }

    // Atualiza barra visual de volume do microfone
    if (this.elMicBarra && this.micAtivo) {
      if (this.reconhecedor.ativo) this.reconhecedor.nivelAtual = Math.max(0.3, this.reconhecedor.nivelAtual - dt * 1.5);
      const nv = ConfigIA.temChave() ? this.microfone.nivelAtual : this.reconhecedor.nivelAtual;
      this.elMicBarra.style.transform = `scaleX(${nv.toFixed(2)})`;
    }

    // Debate ao vivo entre os policiais dentro da Delegacia Central
    if (localAtual === 'delegacia' && noRaio.length > 0 && ConfigIA.obter().debateAuto) {
      this._atualizarDebateDelegacia(dt, noRaio);
    }

    // Saudação proativa do Prof. Henrique na Escola Hryz ("Olha, esse vai ser o tema, vamos falar do assunto?")
    if (localAtual === 'escola' && this.escolaFisica) {
      this._atualizarSaudacaoEscola(dt, noRaio);
    }

    // Saudação proativa do Dr. Gabriel no Hospital Hryz
    if (localAtual === 'hospital' && this.hospitalPlantao) {
      this._atualizarSaudacaoHospital(dt, noRaio);
    }

    // Saudação sutil por proximidade (<= 4.8 m) na Praça Central
    if (localAtual === 'cidade' && noRaio.length > 0) {
      this._atualizarSaudacaoPraca(dt, noRaio);
    }

    // Auto-ocultação suave da legenda ao vivo após silêncio no modo pílula compacta
    this._legendaTimer = Math.max(0, (this._legendaTimer || 0) - dt);
    const sil = !this._chatExpandido && this._legendaTimer <= 0;
    if (this._ultSilencio !== sil) {
      this._ultSilencio = sil;
      this.elTranscript?.classList.toggle('silencio', sil);
    }

    // Atualiza HUD em ~10 Hz apenas quando há mudança real
    if (t - this._ultHudRender > 0.1 || (noRaio.length > 0) !== !!this._hudVisivel) {
      this._ultHudRender = t;
      this._renderHud(false, noRaio);
    }
  }

  _atualizarSaudacaoEscola(dt, noRaio) {
    const tema = this.escolaFisica.obterTemaAtual();
    if (!tema || this._escolaSaudouTema === tema.id) return;
    const henrique = noRaio.find(n => n.id === 'prof_fisica');
    if (!henrique) return;

    this._escolaSaudacaoTimer = (this._escolaSaudacaoTimer ?? 1.0) - dt;
    if (this._escolaSaudacaoTimer > 0) return;

    if (ConfigIA.temChave()) {
      if (!henrique.sessao?.pronta) {
        this._escolaSaudacaoTimer = 0.5;
        return;
      }
      this._escolaSaudouTema = tema.id;
      this.alvoNpcId = henrique.id;
      const cue = `[O aluno entrou na sua aula de reforço na Escola Hryz! Diga naturalmente: "Olha, esse vai ser o tema da prova: ${tema.titulo}, vamos falar do assunto?" e convide-o para tirar literalmente qualquer dúvida de Física antes de escrever na folha da prova.]`;
      henrique.sessao.enviarTexto(cue);
    } else {
      this._escolaSaudouTema = tema.id;
      this.alvoNpcId = henrique.id;
      this._falarPreview(henrique, tema.falaAbertura, henrique.ganho);
    }
  }

  _atualizarSaudacaoHospital(dt, noRaio) {
    const caso = this.hospitalPlantao.obterCasoAtivo();
    if (!caso || this._hospitalSaudouCaso === caso.id) return;
    const gabriel = noRaio.find(n => n.id === 'medico_gabriel');
    if (!gabriel) return;

    this._hospitalSaudacaoTimer = (this._hospitalSaudacaoTimer ?? 1.0) - dt;
    if (this._hospitalSaudacaoTimer > 0) return;

    if (ConfigIA.temChave()) {
      if (!gabriel.sessao?.pronta) {
        this._hospitalSaudacaoTimer = 0.5;
        return;
      }
      this._hospitalSaudouCaso = caso.id;
      this.alvoNpcId = gabriel.id;
      const cue = `[O jogador entrou no Hospital Hryz! Cumprimente como Dr. Gabriel, mencione a ocorrência atual ("${caso.titulo}") e avise que ele pode fazer um check-up completo ❤️ ou ajudar você na triagem clínica.]`;
      gabriel.sessao.enviarTexto(cue);
    } else {
      this._hospitalSaudouCaso = caso.id;
      this.alvoNpcId = gabriel.id;
      const msg = caso.falaAbertura || `Plantão Hospital Hryz: chegou uma ocorrência de "${caso.titulo}"! Aproxime-se da maca [E] para ajudar na conduta médica ou clique em ❤️ para check-up 100%.`;
      this._falarPreview(gabriel, msg, gabriel.ganho);
    }
  }

  _atualizarSaudacaoPraca(dt, noRaio) {
    const algumFalando = noRaio.some(n =>
      this.motorAudio?.estaFalando(n.id) || n.tempoPreviewRestante > 0 || n.sessao?.emTurno
    );
    if (algumFalando) return;

    const proximo = noRaio.find(n =>
      (n.id === 'cidadao_lucas' || n.id === 'cidada_helena') &&
      n.dist <= 4.8 &&
      !this._pracaSaudouIds.has(n.id)
    );
    if (!proximo) return;

    this._pracaSaudacaoTimer = (this._pracaSaudacaoTimer ?? 0.8) - dt;
    if (this._pracaSaudacaoTimer > 0) return;

    const prog = this._resumoCidadeProgresso();
    if (ConfigIA.temChave()) {
      if (!proximo.sessao?.pronta) {
        this._pracaSaudacaoTimer = 0.5;
        return;
      }
      this._pracaSaudouIds.add(proximo.id);
      this._pracaSaudacaoTimer = 0.8;
      this.alvoNpcId = proximo.id;
      const cue = `[O jogador se aproximou de você na Praça Central da Cidade Hryz (${prog.texto}). Cumprimente-o em 1 a 2 frases espontâneas comentando o clima da cidade ou o progresso dele!]`;
      proximo.sessao.enviarTexto(cue);
    } else {
      this._pracaSaudouIds.add(proximo.id);
      this._pracaSaudacaoTimer = 0.8;
      this.alvoNpcId = proximo.id;
      const msg = proximo.id === 'cidadao_lucas'
        ? `E aí! Som rolando aqui na Praça Central! Já soube do seu rolê na cidade (${prog.texto}). Quer trocar uma ideia?`
        : `Olá, vizinho! A Praça Central está movimentada hoje (${prog.texto}). Como vai a patrulha e os estudos na Cidade Hryz?`;
      this._falarPreview(proximo, msg, proximo.ganho);
    }
  }

  _atualizarDebateDelegacia(dt, noRaio) {
    const algumFalando = noRaio.some(n =>
      this.motorAudio?.estaFalando(n.id) || n.tempoPreviewRestante > 0 || n.sessao?.emTurno
    );
    if (algumFalando) return;

    this._debateTimer -= dt;
    if (this._debateTimer > 0) return;

    const caso = this.obterCasoAtivo();

    if (ConfigIA.temChave()) {
      const ordem = ['delegado_renato', 'investigadora_clara', 'policial_marcos'];
      const npcId = ordem[this._debateOradorIdx % ordem.length];
      this._debateOradorIdx++;
      const npc = this.npcs.get(npcId);
      if (!npc || !npc.sessao?.pronta) {
        this._debateTimer = 1.5;
        return;
      }
      const contextoColega = this._debateUltimoTexto
        ? `Um colega policial acabou de dizer: "${this._debateUltimoTexto}". `
        : '';
      const cue = `[Cena na Delegacia: você e sua equipe estão analisando o caso "${caso.titulo}". ${contextoColega}Comente brevemente (1 a 2 frases) uma pista ou hipótese desse caso e peça a opinião da equipe ou do jogador.]`;
      this._debateTimer = 11.5;
      npc.sessao.enviarTexto(cue);
    } else {
      const falas = caso.debatePrevio || [];
      if (falas.length === 0) return;
      const turno = falas[this._debatePreviewIdx % falas.length];
      this._debatePreviewIdx++;
      const npc = this.npcs.get(turno.quem);
      if (npc) {
        this._falarPreview(npc, turno.txt, npc.ganho);
      }
      this._debateTimer = 9.0;
    }
  }

  // ====================================================================================================
  // Fala do Jogador (Texto + Microfone 16 kHz PCM)
  // ====================================================================================================
  async enviarMensagem(textoBruto, alvoForcado = null) {
    const texto = (textoBruto || '').trim();
    if (!texto) return false;
    this.motorAudio?.desbloquear();

    // Detecta menção direta pelo nome no raio atual
    const candidatos = [...this.npcs.values()].filter(n => n.dentroRaio || (alvoForcado && n.id === alvoForcado && n.def.local === (this.interiores?.localAtual || 'cidade')));
    if (candidatos.length === 0) {
      this.toast('Aproxime-se a até 10 m de um NPC de IA para conversar.');
      return false;
    }

    let alvo = alvoForcado ? candidatos.find(n => n.id === alvoForcado) || null : null;
    if (!alvo) {
      const lower = texto.toLowerCase();
      alvo = candidatos.find(n => {
        const partes = n.def.nome.toLowerCase().replace(/["']/g, '').split(/\s+/);
        return partes.some(p => p.length > 3 && lower.includes(p)) || lower.includes(n.def.cargo.toLowerCase());
      }) || candidatos.find(n => n.id === this.alvoNpcId) || candidatos[0];
    }

    this.alvoNpcId = alvo.id;
    this._alvoManualAte = performance.now() + 4000;
    this._registrarMsg(`Você → ${alvo.def.nome}`, texto, '#f8fafc');
    this._debateTimer = 12.0;
    const ctxExt = alvo.externo ? (alvo.hooks.aoFalaJogador?.(texto, alvo) || null) : null;   // ex.: a missão do refém avalia o quanto você convenceu

    if (ConfigIA.temChave() && this._usaVozAvancada(alvo)) {
      this._responderComTTS(alvo, texto, ctxExt);        // sem await: a conversa segue enquanto a voz é gerada
    } else if (ConfigIA.temChave()) {
      this._falarComNpcLive(alvo, ctxExt?.prefixo ? `${ctxExt.prefixo} ${texto}` : texto);
    } else if (alvo.externo) {
      const resp = ctxExt?.resposta ?? alvo.hooks.respostaPadrao?.(texto, alvo);
      if (resp) this._falarPreview(alvo, resp, Math.max(0.25, alvo.ganho));
    } else {
      const caso = this.obterCasoAtivo();
      let resp;
      if (alvo.id === 'prof_fisica' && this.escolaFisica) {
        resp = this.escolaFisica.responderReforcoPreview(texto);
      } else if (['prof_biologia', 'prof_historia', 'prof_filosofia'].includes(alvo.id) && this.escolaMaterias) {
        resp = this.escolaMaterias.responderPreview(alvo.id, texto);
      } else if (alvo.id === 'medico_gabriel' && this.hospitalPlantao) {
        resp = this.hospitalPlantao.responderConsultaPreview(texto);
      } else if (alvo.id === 'cidadao_lucas' || alvo.id === 'cidada_helena') {
        const prog = this._resumoCidadeProgresso();
        resp = alvo.id === 'cidadao_lucas'
          ? `Fala! Sobre "${texto.slice(0, 45)}": a cidade tá vibrando com seu rolê (${prog.texto})! Coloca sua chave Gemini em ⚙️ pra gente trocar ideia em áudio real!`
          : `Que bom te ver por aqui! Sobre "${texto.slice(0, 45)}": todo mundo na praça tá comentando seu avanço (${prog.texto}). Se ativar a chave Gemini em ⚙️, batemos um papo completo ao vivo!`;
      } else if (alvo.def.local === 'delegacia') {
        resp = `Entendi sua visão sobre "${caso.titulo}"! Se quiser fechar "${texto.slice(0, 60)}" como nosso plano oficial, clique em Decidir Plano no painel ao lado. (Configure sua chave Gemini em ⚙️ para debater com IA real!)`;
      } else {
        resp = `Ótimo ponto sobre "${texto.slice(0, 50)}"! Assim que você colocar sua chave do Gemini 4 Live na engrenagem ⚙️ lá em cima, converso ao vivo com voz real com você sobre qualquer assunto!`;
      }
      this._falarPreview(alvo, resp, Math.max(0.25, alvo.ganho));
    }

    this._renderHud(true);
    return true;
  }

  async alternarMicrofone(forcar = null) {
    const ligar = forcar === null ? !this.micAtivo : !!forcar;
    if (!ligar) {
      this.microfone.parar();
      this.reconhecedor.parar();
      this._reconhecedorTTS = false;
      this.micAtivo = false;
      this._atualizarBotaoMic();
      return false;
    }

    const alvo = this.npcs.get(this.alvoNpcId) || [...this.npcs.values()].find(n => n.dentroRaio);
    if (!alvo) {
      this.toast('Chegue a menos de 10 m de um NPC para falar no microfone.');
      return false;
    }

    if (!ConfigIA.temChave() || this._usaVozAvancada(alvo)) {
      // sem chave do Gemini (ou falando com um NPC de voz avançada, que não tem sessão de áudio): o reconhecimento de voz do navegador
      // transcreve o que você fala e o NPC responde como se você tivesse digitado
      this._reconhecedorTTS = ConfigIA.temChave();
      await this.motorAudio?.desbloquear();
      const rec = this.reconhecedor.iniciar(txt => this._aoFalaReconhecida(txt), msg => this.toast(msg));
      if (!rec.ok) {
        this._reconhecedorTTS = false;
        this.toast(ConfigIA.temChave() ? `${rec.erro} Para falar com ${alvo.def.nome}, use o chat 💬.` : rec.erro);
        if (!ConfigIA.temChave()) this.abrirConfig();      // com chave não adianta abrir a configuração: o problema é o navegador
        return false;
      }
      this.micAtivo = true;
      this._atualizarBotaoMic();
      this.toast(ConfigIA.temChave() ? `🎤 Ouvindo você · falando com ${alvo.def.nome} (voz avançada).` : `🎤 Ouvindo você · falando com ${alvo.def.nome}. Para voz de IA completa, coloque a chave do Gemini em ⚙️.`);
      return true;
    }

    await this.motorAudio?.desbloquear();
    const res = await this.microfone.iniciar(b64 => {
      const atual = this.npcs.get(this.alvoNpcId);
      if (atual?.dentroRaio && this._usaVozAvancada(atual)) {
        if (!this.reconhecedor.ativo) { this._reconhecedorTTS = true; this.reconhecedor.iniciar(txt => this._aoFalaReconhecida(txt), msg => this.toast(msg)); }
      } else if (atual?.dentroRaio) {
        if (this._reconhecedorTTS) { this.reconhecedor.parar(); this._reconhecedorTTS = false; }   // voltou a falar com um NPC do Live: o áudio vai direto para ele
        const s = this._garantirSessaoLive(atual);   // reabre a conexão se ela tiver caído
        if (s?.pronta) {
          // Barge-in suave se o NPC estava falando no modo preview
          s.enviarAudio16k(b64);
        }
      }
    });

    if (!res.ok) {
      this.toast(res.erro);
      this.micAtivo = false;
      this._atualizarBotaoMic();
      return false;
    }

    this.micAtivo = true;
    this._garantirSessaoLive(alvo);
    this._atualizarBotaoMic();
    this.toast(`🎤 Microfone ligado · falando com ${alvo.def.nome}`);
    return true;
  }

  /** frase reconhecida pelo navegador (sem chave): vira mensagem para o NPC mais adequado dentro do alcance */
  _aoFalaReconhecida(txt) {
    if (![...this.npcs.values()].some(n => n.dentroRaio)) return;   // ninguém por perto: ignora em silêncio
    if (this._reconhecedorTTS) {
      // NPC de voz avançada: o microfone ouve a voz DELE saindo do alto-falante e o reconhecimento transcreve isso como se fosse você,
      // o que cortava a resposta no meio. Então, enquanto ele pensa ou fala, o que chega é descartado; e os pedaços de uma mesma
      // frase (o reconhecimento solta uma parte a cada pausa) são juntados antes de enviar.
      if (this._vozAvancadaOcupada()) return;
      this._recAcum = ((this._recAcum || '') + ' ' + txt).trim();
      clearTimeout(this._recTimer);
      this._recTimer = setTimeout(() => { const t = this._recAcum; this._recAcum = ''; if (t && !this._vozAvancadaOcupada()) this.enviarMensagem(t); }, 1100);
      return;
    }
    this.enviarMensagem(txt);
  }

  /** fala por voz com a chave do Gemini: o texto chega em pedaços; avalia quando você para de falar */
  _acumularFalaVoz(npc, txt) {
    npc._vozAcum = (npc._vozAcum || '') + txt;
    clearTimeout(npc._vozTimer);
    npc._vozTimer = setTimeout(() => {
      const fala = (npc._vozAcum || '').trim(); npc._vozAcum = '';
      if (fala) { try { npc.hooks.aoFalaJogador?.(fala, npc, true); } catch (_) {} }
    }, 1300);
  }

  // ====================================================================================================
  // NPCs externos: personagens que já existem na cena e são controlados por outro módulo (ex.: o bandido e os policiais da missão do refém).
  // Aqui eles só ganham a conversa (chat, microfone, voz do Gemini e áudio por proximidade); posição, pose e visibilidade são de quem os criou.
  // ====================================================================================================
  registrarNpcExterno(def, pers, hooks = {}) {
    this.removerNpcExterno(def.id);
    this.motorAudio?.criarCanalNpc(def.id);
    const p0 = hooks.posicao();
    const npc = {
      id: def.id, def: { ...def, local: 'cidade' }, pers, externo: true, hooks,
      placa: null, anelChao: null, sombraContato: null,
      wx: p0.x, wz: p0.z, lx: p0.x, lz: p0.z, ryBase: 0, dist: 999, ganho: 0, _ultGanho: 0, pan: 0, dentroRaio: false,
      sessao: null, bocaPreview: 0, tempoPreviewRestante: 0, textoAtual: '', ultimaFalaT: -99,
      acaoAtual: null, ultimoPctPlaca: -1, ultimoFalandoPlaca: false, _ultPlacaT: -1, _ultBoca: -1,
    };
    this.npcs.set(def.id, npc);
    return npc;
  }

  removerNpcExterno(id) {
    const npc = this.npcs.get(id);
    if (!npc?.externo) return;
    clearTimeout(npc._vozTimer);
    if (npc.sessao) { npc.sessao.encerrar(); npc.sessao = null; }
    this.motorAudio?.atualizarEspacial(id, 0, 0);
    this.motorAudio?.interromperNpc(id);
    this.npcs.delete(id);
    if (this.alvoNpcId === id) this.alvoNpcId = null;
    this._renderHud(true);
  }

  // ---- voz avançada (texto + tom do modelo, falado pelo Gemini TTS): hoje só o bandido da missão do refém
  _usaVozAvancada(npc) { return !!(npc?.externo && npc.def.ttsAvancado && this.vozAvancada?.disponivel()); }

  _avisoTTS(etapa, e) {
    const agora = performance.now();
    if (agora - (this._ttsAvisoT || -1e9) < 30000) return;      // não enche a tela de avisos
    this._ttsAvisoT = agora;
    this.toast(`🔊 Voz avançada (${etapa}) falhou: ${this.vozAvancada?.ultimoErro || e?.message || 'erro'}. Usando a voz comum.`);
  }

  /**
   * O NPC responde: 1) o modelo de texto escreve a fala e o tom; 2) o Gemini TTS fala com esse tom.
   * ctx = retorno do hook aoFalaJogador: { resposta (frase pronta, plano B), tom (plano B), prefixo (informação do jogo), direto }.
   * `direto` pula a etapa do texto (ex.: o grito de pânico não pode esperar o modelo).
   */
  async _responderComTTS(npc, texto, ctx = null) {
    const seq = npc._ttsSeq = (npc._ttsSeq || 0) + 1;                 // uma fala mais nova cancela a anterior
    npc._ttsPendente = true;                                          // gerando a resposta: o microfone do navegador fica de fora (ver _aoFalaReconhecida)
    try { await this._responderComTTSInterno(npc, texto, ctx, seq); }
    finally { if (npc._ttsSeq === seq) npc._ttsPendente = false; }
  }

  async _responderComTTSInterno(npc, texto, ctx, seq) {
    const va = this.vozAvancada;
    this.motorAudio?.interromperNpc(npc.id);
    try { window.speechSynthesis?.cancel(); } catch (_) {}
    this._atualizarLinhaAoVivo(npc.id, npc.def.nome, '…', npc.def.cor);
    let fala = null, tom = ctx?.tom || '';
    if (!ctx?.direto) {
      try {
        const pre = ctx?.prefixoTts ?? ctx?.prefixo;
        const usuario = `${pre ? pre + ' ' : ''}${texto}`;
        const r = await va.gerarFala({ instrucao: this._montarInstrucao(npc.def), historico: npc._hist || [], usuario });
        fala = r.fala; tom = r.tom || tom;
        (npc._hist = npc._hist || []).push({ role: 'user', parts: [{ text: usuario }] }, { role: 'model', parts: [{ text: JSON.stringify({ fala, tom }) }] });
        if (npc._hist.length > 16) npc._hist.splice(0, npc._hist.length - 16);
      } catch (e) { this._avisoTTS('texto', e); }
    }
    if (!fala) fala = ctx?.resposta ?? npc.hooks?.respostaPadrao?.(texto, npc);       // plano B: frase pronta
    if (!fala) return;
    if (seq !== npc._ttsSeq || !this.npcs.has(npc.id)) return;
    let b64 = null;
    try { b64 = await va.sintetizar(fala, { tom, voz: npc.def.vozTts || npc.def.voz }); } catch (e) { this._avisoTTS('voz', e); }
    if (seq !== npc._ttsSeq || !this.npcs.has(npc.id)) return;
    if (!b64) { this._falarPreview(npc, fala, Math.max(0.3, npc.ganho)); return; }      // plano B: voz do navegador
    npc.textoAtual = ''; npc.ultimaFalaT = performance.now() / 1000; this._debateUltimoTexto = fala;
    this._registrarMsg(npc.def.nome, fala, npc.def.cor);
    this._atualizarLinhaAoVivo(npc.id, npc.def.nome, fala, npc.def.cor, true);
    try { npc.hooks?.aoFalaNpc?.(fala, npc); } catch (_) {}
    this.motorAudio?.enfileirarPcm24k(npc.id, b64);
    npc._ttsFalaAte = performance.now() + VozAvancada.duracao(b64) * 1000 + 900;      // enquanto ele fala (e um instante depois), nada que o microfone ouvir vale
  }

  /** algum NPC de voz avançada está pensando ou falando? Então o que o reconhecimento de voz captar é o eco dele, não você. */
  _vozAvancadaOcupada() {
    const agora = performance.now();
    for (const n of this.npcs.values()) if (n.externo && n.def.ttsAvancado && (n._ttsPendente || agora < (n._ttsFalaAte || 0))) return true;
    return false;
  }

  /** o jogo faz o NPC dizer algo: com a chave, manda uma deixa para o modelo falar; sem chave, fala a frase pronta */
  dizerComoNpc(id, cue, falaLocal, tom = '') {
    const npc = this.npcs.get(id);
    if (!npc) return;
    if (ConfigIA.temChave() && this._usaVozAvancada(npc)) this._responderComTTS(npc, cue, { resposta: falaLocal, tom });
    else if (ConfigIA.temChave()) this._falarComNpcLive(npc, cue);
    else if (falaLocal) this._falarPreview(npc, falaLocal, Math.max(0.3, npc.ganho));
  }

  _atualizarExterno(npc, localAtual, dt, t, jogador, camRight, noRaio) {
    if (localAtual !== 'cidade' || npc.hooks.ativo?.() === false) {
      if (npc.dentroRaio || npc.sessao) {
        npc.dentroRaio = false; npc.dist = 999; npc.ganho = 0; npc._ultGanho = 0;
        this.motorAudio?.atualizarEspacial(npc.id, 0, 0);
        if (npc.sessao) { npc.sessao.encerrar(); npc.sessao = null; }
      }
      return;
    }
    const pos = npc.hooks.posicao();
    npc.wx = pos.x; npc.wz = pos.z;
    const d = Math.hypot(jogador.x - npc.wx, jogador.z - npc.wz);
    npc.dist = d; npc.dentroRaio = d <= RAIO_AUDIO_NPC;
    const ganho = calcularGanhoProximidade(d, RAIO_AUDIO_NPC);
    const pan = calcularPanEstereo(jogador, { x: npc.wx, z: npc.wz }, camRight);
    npc.ganho = ganho; npc.pan = pan;
    if (ganho > 0 || npc._ultGanho) { npc._ultGanho = ganho; this.motorAudio?.atualizarEspacial(npc.id, ganho, pan); }
    if (npc.dentroRaio) {
      noRaio.push(npc);
      if (ConfigIA.temChave()) {
        if (!npc.sessao && d <= 9.6) this._garantirSessaoLive(npc);
        else if (npc.sessao) npc.sessao.garantirConexao();
      }
    } else if (d > 14.0 && npc.sessao) { npc.sessao.encerrar(); npc.sessao = null; }
    if (npc.tempoPreviewRestante > 0) {
      npc.tempoPreviewRestante = Math.max(0, npc.tempoPreviewRestante - dt);
      npc.bocaPreview = npc.tempoPreviewRestante > 0 ? (0.35 + 0.45 * Math.abs(Math.sin(t * 14))) : 0;
    } else npc.bocaPreview = 0;
    // boca mexendo enquanto fala (voz do Gemini ou frase pronta); o dono do personagem aplica no rosto
    const boca = Math.min(1, Math.max(this.motorAudio?.medirNivelBoca(npc.id) || 0, npc.bocaPreview) * 1.15);
    if (Math.abs(boca - (npc._ultBoca ?? -1)) > 0.025) { npc._ultBoca = boca; try { npc.hooks.aoBoca?.(boca, npc); } catch (_) {} }
  }

  // ====================================================================================================
  // Interface HUD (Proximidade 10m + Transcrição + Painel de Casos da Delegacia)
  // ====================================================================================================
  _bindUI() {
    if (this._uiBound) return;
    this._uiBound = true;

    this.elBtnMic?.addEventListener('click', () => {
      this.motorAudio?.desbloquear();
      this.alternarMicrofone();
    });

    this.elBtnEnviar?.addEventListener('click', () => {
      const txt = this.elInput?.value || '';
      if (!txt.trim()) return;
      this.elInput.value = '';
      this.enviarMensagem(txt);
    });

    this.elInput?.addEventListener('keydown', e => {
      if (e.code === 'Enter') {
        e.preventDefault();
        const txt = this.elInput.value || '';
        if (!txt.trim()) return;
        this.elInput.value = '';
        this.enviarMensagem(txt);
      }
    });

    this.elBtnChatToggle?.addEventListener('click', () => {
      this.definirChatExpandido(true);
      this.elInput?.focus();
      if (this.elTranscript) this.elTranscript.scrollTop = this.elTranscript.scrollHeight;
    });

    this.elBtnChatFechar?.addEventListener('click', () => {
      this.definirChatExpandido(false);
    });

    this.elBtnCfgMini?.addEventListener('click', () => this.abrirConfig());

    this.elMiniAlvo?.addEventListener('click', () => {
      const local = this.interiores?.localAtual || 'cidade';
      const noRaio = [...this.npcs.values()]
        .filter(n => n.def.local === local && n.dentroRaio)
        .sort((a, b) => a.dist - b.dist);
      if (noRaio.length > 1) {
        const idx = noRaio.findIndex(n => n.id === this.alvoNpcId);
        const prox = noRaio[(idx + 1) % noRaio.length];
        this.alvoNpcId = prox.id;
        this._alvoManualAte = performance.now() + 8000;
        this._renderHud(true, noRaio);
      } else {
        this.definirChatExpandido(true);
      }
    });

    document.getElementById('ia-btn-config-inline')?.addEventListener('click', () => this.abrirConfig());

    document.querySelector('#hud-delegacia-casos .del-topo')?.addEventListener('click', () => {
      this._painelCasosAberto = !this._painelCasosAberto;
      this._renderPainelCasos();
    });

    document.getElementById('del-decisao-enviar')?.addEventListener('click', () => {
      const inp = document.getElementById('del-decisao-input');
      const val = inp?.value || '';
      if (!val.trim()) {
        this.toast('Digite ou clique numa sugestão de plano antes de decidir.');
        return;
      }
      inp.value = '';
      this.registrarDecisaoCaso(this.casoAtivoId, val);
    });
  }

  definirChatExpandido(expandir) {
    this._chatExpandido = !!expandir;
    this.elHudProx?.classList.toggle('compacto', !this._chatExpandido);
    if (this._chatExpandido) {
      this._legendaTimer = this._legendaDuracao;
      this.elTranscript?.classList.remove('silencio');
    } else if (document.activeElement === this.elInput) {
      this.elInput.blur();
    }
    this._renderHud(true);
  }

  _atualizarBotaoMic() {
    if (!this.elBtnMic) return;
    this.elBtnMic.classList.toggle('mic-on', this.micAtivo);
    const txtEl = document.getElementById('ia-btn-mic-txt');
    if (txtEl) txtEl.textContent = this.micAtivo ? '🔴 Ouvindo' : '🎤';
    if (!this.micAtivo && this.elMicBarra) {
      this.elMicBarra.style.transform = 'scaleX(0)';
    }
  }

  _atualizarAvisoChave() {
    const tem = ConfigIA.temChave();
    if (this._ultAvisoChave === tem) return;
    this._ultAvisoChave = tem;
    this.elAvisoChave?.classList.toggle('oculto', tem);
    this.elBtnCfgMini?.classList.toggle('oculto', tem);
  }

  _registrarMsg(autor, texto, cor = '#e2e8f0', combinarUltima = false) {
    if (combinarUltima && this._hudMsgs.length > 0 && this._hudMsgs[this._hudMsgs.length - 1].autor === autor) {
      this._hudMsgs[this._hudMsgs.length - 1].texto += ' ' + texto;
    } else {
      this._hudMsgs.push({ id: null, autor, texto, cor });
      if (this._hudMsgs.length > 5) this._hudMsgs.shift();
    }
    this._legendaTimer = this._legendaDuracao;
    this.elTranscript?.classList.remove('silencio');
    this._renderTranscript();
  }

  _atualizarLinhaAoVivo(npcId, autor, textoAcum, cor, finalizar = false) {
    const existente = this._hudMsgs.find(m => m.id === npcId && !m.finalizada);
    if (existente) {
      existente.texto = textoAcum;
      if (finalizar) existente.finalizada = true;
    } else {
      this._hudMsgs.push({ id: npcId, autor, texto: textoAcum, cor, finalizada: finalizar });
      if (this._hudMsgs.length > 5) this._hudMsgs.shift();
    }
    this._legendaTimer = this._legendaDuracao;
    this.elTranscript?.classList.remove('silencio');
    this._renderTranscript();
  }

  _renderTranscript() {
    if (!this.elTranscript) return;
    this.elTranscript.innerHTML = '';
    for (const m of this._hudMsgs.slice(-3)) {
      const div = document.createElement('div');
      div.className = 'ia-msg';
      const b = document.createElement('b');
      b.style.color = m.cor || '#38bdf8';
      b.textContent = `${m.autor}: `;
      const span = document.createElement('span');
      span.textContent = m.texto;
      div.append(b, span);
      this.elTranscript.appendChild(div);
    }
    this.elTranscript.scrollTop = this._chatExpandido ? this.elTranscript.scrollHeight : 0;
  }

  _renderHud(forcar = false, noRaioPassado = null) {
    if (!this.elHudProx) return;
    const local = this.interiores?.localAtual || 'cidade';
    const noRaio = noRaioPassado || [...this.npcs.values()]
      .filter(n => n.def.local === local && n.dentroRaio)
      .sort((a, b) => a.dist - b.dist);

    const visivel = noRaio.length > 0;
    const chatAberto = visivel && !!this._chatExpandido;
    if (forcar || this._hudVisivel !== visivel || this._hudChatAberto !== chatAberto) {
      this._hudVisivel = visivel;
      this._hudChatAberto = chatAberto;
      this.elHudProx.classList.toggle('oculto', !visivel);
      this.elHudProx.classList.toggle('compacto', !this._chatExpandido);
      document.body.classList.toggle('ia-em-conversa', visivel);
      document.body.classList.toggle('ia-barra-visivel', visivel);
      document.body.classList.toggle('ia-chat-aberto', chatAberto);
    }
    this._atualizarAvisoChave();
    if (!visivel && !forcar) return;

    if (this.elMiniAlvo && noRaio.length > 0) {
      const ativo = noRaio.find(n => n.id === this.alvoNpcId) || noRaio[0];
      const falandoAtivo = this.motorAudio?.estaFalando(ativo.id) || ativo.tempoPreviewRestante > 0;
      const pct = Math.round(ativo.ganho * 100);
      const extra = noRaio.length > 1 ? ` (+${noRaio.length - 1})` : '';
      const txtMini = `${falandoAtivo ? '🔊' : '🎙️'} ${ativo.def.nome} · ${pct}%${extra}`;
      if (forcar || this._ultMiniTexto !== txtMini) {
        this._ultMiniTexto = txtMini;
        this.elMiniAlvo.textContent = txtMini;
        this.elMiniAlvo.title = `${ativo.def.nome} (${ativo.dist.toFixed(1)}m · ${pct}%) — ${noRaio.length > 1 ? 'Toque para alternar NPC' : 'Toque para abrir chat'}`;
      }
    }

    if (this.elNpcsRow) {
      const assin = noRaio.map(n => {
        const pct = Math.round(n.ganho * 100);
        const fal = (this.motorAudio?.estaFalando(n.id) || n.tempoPreviewRestante > 0) ? 1 : 0;
        const dm = Math.round(n.dist * 2);
        return `${n.id}:${pct}:${fal}:${dm}:${n.id === this.alvoNpcId ? 1 : 0}`;
      }).join('|');
      if (!forcar && assin === this._ultRowAssin) return;
      this._ultRowAssin = assin;

      this.elNpcsRow.innerHTML = '';
      for (const n of noRaio) {
        const pct = Math.round(n.ganho * 100);
        const ativo = n.id === this.alvoNpcId;
        const falando = this.motorAudio?.estaFalando(n.id) || n.tempoPreviewRestante > 0;
        const chip = document.createElement('button');
        chip.type = 'button';
        chip.className = `ia-chip${ativo ? ' ativo' : ''}${falando ? ' falando' : ''}`;
        chip.style.setProperty('--npc-cor', n.def.cor || '#38bdf8');
        chip.innerHTML = `
          <span class="ia-chip-nome">${falando ? '🔊 ' : ''}${n.def.nome}</span>
          <span class="ia-chip-meta">${n.dist.toFixed(1)}m · <b>${pct}%</b></span>
          <span class="ia-vol-wrap"><i style="width:${pct}%"></i></span>
        `;
        chip.onclick = () => {
          this.alvoNpcId = n.id;
          this._alvoManualAte = performance.now() + 8000;
          this._renderHud(true);
        };
        this.elNpcsRow.appendChild(chip);
      }
    }
  }

  _renderPainelCasos() {
    if (!this.elPainelCasos) return;
    const dentroDel = this.interiores?.localAtual === 'delegacia';
    this.elPainelCasos.classList.toggle('oculto', !dentroDel);
    if (!dentroDel) return;

    this.elPainelCasos.classList.toggle('recolhido', !this._painelCasosAberto);
    const corpo = document.getElementById('del-casos-corpo');
    const toggleBtn = document.getElementById('del-casos-toggle');
    const labelEl = document.getElementById('del-casos-label');
    const abertos = this.casos.filter(c => !c.decisao).length;
    if (labelEl) {
      labelEl.textContent = this._painelCasosAberto
        ? '📋 CASOS DA DELEGACIA'
        : `📋 Casos (${abertos} aberto${abertos === 1 ? '' : 's'})`;
    }
    if (corpo) corpo.classList.toggle('oculto', !this._painelCasosAberto);
    if (toggleBtn) toggleBtn.textContent = this._painelCasosAberto ? '✕' : '▾';

    const abasEl = document.getElementById('del-casos-abas');
    if (abasEl) {
      abasEl.innerHTML = '';
      this.casos.forEach((c, idx) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `del-caso-aba${c.id === this.casoAtivoId ? ' ativa' : ''}${c.decisao ? ' fechado' : ''}`;
        btn.textContent = `${c.decisao ? '✅' : '🔴'} Caso #${idx + 1}`;
        btn.title = c.titulo;
        btn.onclick = () => this.selecionarCaso(c.id);
        abasEl.appendChild(btn);
      });
    }

    const caso = this.obterCasoAtivo();
    const titEl = document.getElementById('del-caso-titulo');
    const resEl = document.getElementById('del-caso-resumo');
    const pistasEl = document.getElementById('del-caso-pistas');
    const propsEl = document.getElementById('del-caso-propostas');
    const statusEl = document.getElementById('del-caso-status');

    if (titEl) titEl.textContent = `${caso.titulo} (${caso.categoria})`;
    if (resEl) resEl.textContent = caso.resumo;
    if (pistasEl) {
      pistasEl.innerHTML = '';
      for (const p of caso.pistas) {
        const li = document.createElement('li');
        li.textContent = p;
        pistasEl.appendChild(li);
      }
    }
    if (propsEl) {
      propsEl.innerHTML = '';
      for (const prop of caso.propostas) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'del-prop-btn';
        b.textContent = `▶ ${prop}`;
        b.onclick = () => this.registrarDecisaoCaso(caso.id, prop);
        propsEl.appendChild(b);
      }
    }
    if (statusEl) {
      statusEl.innerHTML = '';
      if (caso.decisao) {
        statusEl.className = 'del-status-box ok';
        const txt = document.createElement('span');
        txt.textContent = `✅ Plano decidido: ${caso.decisao}`;
        const reb = document.createElement('button');
        reb.type = 'button';
        reb.className = 'del-reabrir-btn';
        reb.textContent = '↺ Reabrir';
        reb.onclick = () => this.reabrirCaso(caso.id);
        statusEl.append(txt, reb);
      } else {
        statusEl.className = 'del-status-box';
        statusEl.textContent = '🔴 Caso em aberto — debata com a equipe ou escolha um plano.';
      }
    }
  }

  abrirPainelCasos() {
    this._painelCasosAberto = true;
    this._renderPainelCasos();
  }

  _aoMudarTemaFisica(tema) {
    this._escolaSaudouTema = null;
    this._escolaSaudacaoTimer = 0.4;
    const henrique = this.npcs.get('prof_fisica');
    if (henrique?.sessao) {
      henrique.sessao.atualizarSistema(this._montarInstrucao(henrique.def));
    }
    this._registrarMsg('Sistema', `📚 Tema de Física selecionado: Tema ${tema.nivel}/3 — ${tema.titulo}`, '#facc15');
  }

  _aoIniciarReforcoFisica(tema, falaAbertura) {
    const henrique = this.npcs.get('prof_fisica');
    if (henrique) {
      this.alvoNpcId = henrique.id;
      this._escolaSaudouTema = tema.id;
      this.definirChatExpandido(true);
      if (ConfigIA.temChave()) {
        const cue = `[O aluno entrou na Aula de Reforço para o Tema ${tema.nivel}/3: "${tema.titulo}" (${tema.dificuldade}). Comece dizendo naturalmente algo como "Olha, esse vai ser o tema, vamos falar do assunto?", resuma brevemente a ideia principal e convide o aluno a perguntar literalmente qualquer dúvida antes de escrever na folha da prova.]`;
        this._falarComNpcLive(henrique, cue);
      } else {
        this._falarPreview(henrique, falaAbertura, Math.max(0.55, henrique.ganho || 0.75));
      }
      this._renderHud(true);
    }
    this.elInput?.focus();
  }

  _aoResultadoProvaFisica(tema, res, desbloqueouProximo) {
    const henrique = this.npcs.get('prof_fisica');
    if (!henrique || this.interiores?.localAtual !== 'escola') return;
    this.alvoNpcId = henrique.id;

    if (ConfigIA.temChave()) {
      const cue = res.aprovado
        ? `[O aluno acabou de tirar nota ${res.notaTotal.toFixed(1)}/10 na prova escrita de "${tema.titulo}" e foi APROVADO! ${desbloqueouProximo ? 'O próximo tema mais avançado já foi desbloqueado!' : 'Ele concluiu até o desafio final do Mundo Quântico!'} Parabenize-o com entusiasmo em 2 a 3 frases e convide para falar do próximo passo.]`
        : `[O aluno tirou ${res.notaTotal.toFixed(1)}/10 na prova de "${tema.titulo}" (precisa de 6,0). Incentive-o com simpatia e chame para revisar as dúvidas aqui no reforço em 2 frases.]`;
      this._falarComNpcLive(henrique, cue);
    } else {
      const msg = res.aprovado
        ? (desbloqueouProximo
            ? `Parabéns! Nota ${res.notaTotal.toFixed(1)}/10 em "${tema.titulo}"! Você desbloqueou o próximo tema na lousa — quer começar a aula de reforço dele agora?`
            : `Incrível!! Nota ${res.notaTotal.toFixed(1)}/10 na prova de "${tema.titulo}"! Você dominou até o Mundo Quântico da Escola Hryz!`)
        : `Você tirou ${res.notaTotal.toFixed(1)}/10 em "${tema.titulo}". Quase lá! Pergunta aqui no reforço o que ficou confuso que eu te explico passo a passo antes de reescrever a folha.`;
      this._falarPreview(henrique, msg, Math.max(0.65, henrique.ganho || 0.85));
    }
    this._renderHud(true);
  }

  _resumoCidadeProgresso() {
    const casosFechados = this.casos.filter(c => !!c.decisao).length;
    const notasFisica = this.escolaFisica?.estadoSalvo?.notas || {};
    const fisicaOk = Object.values(notasFisica).filter(n => typeof n === 'number' && n >= 6).length;
    const lousaMat = this.escolaMaterias?.statusLousa?.() || {};
    const materiasOk = ['biologia', 'historia', 'filosofia'].filter(k => !!lousaMat[k]).length;
    const hospEst = this.hospitalPlantao?.estado?.() || {};
    const hospOk = Array.isArray(hospEst.resolvidos) ? hospEst.resolvidos.length : 0;
    const hospTotal = hospEst.totalCasos || CASOS_HOSPITAL.length;
    return {
      casosFechados,
      casosTotal: this.casos.length,
      fisicaOk,
      materiasOk,
      hospOk,
      hospTotal,
      texto: `Delegacia: ${casosFechados}/${this.casos.length} casos com plano; Escola: ${fisicaOk}/3 provas de Física e ${materiasOk}/3 outras matérias; Hospital: ${hospOk}/${hospTotal} emergências estabilizadas`,
    };
  }

  _aoIniciarConsultaHospital(caso, falaAbertura) {
    const gabriel = this.npcs.get('medico_gabriel');
    if (!gabriel) return;
    this.alvoNpcId = gabriel.id;
    this._hospitalSaudouCaso = caso?.id || this._hospitalSaudouCaso;
    this.definirChatExpandido(true);
    if (ConfigIA.temChave()) {
      const cue = `[O jogador iniciou uma consulta médica no Hospital Hryz sobre a ocorrência "${caso?.titulo || 'Atendimento de Emergência'}". Apresente rapidamente os sinais clínicos, dê orientações médicas seguras e pergunte como ele pretende estabilizar o paciente.]`;
      this._falarComNpcLive(gabriel, cue);
    } else {
      const msg = falaAbertura || `Bem-vindo ao plantão do Hospital Hryz! Estamos com o caso "${caso?.titulo || 'Emergência'}". Me pergunte sobre os sinais vitais, conduta de emergência ou peça um check-up completo ❤️.`;
      this._falarPreview(gabriel, msg, Math.max(0.6, gabriel.ganho || 0.85));
    }
    this._renderHud(true);
    this.elInput?.focus();
  }

  _aoResolverHospital(caso, res) {
    const gabriel = this.npcs.get('medico_gabriel');
    const prog = this._resumoCidadeProgresso();
    for (const id of ['cidadao_lucas', 'cidada_helena']) {
      const n = this.npcs.get(id);
      if (n?.sessao) n.sessao.atualizarSistema(this._montarInstrucao(n.def));
    }
    if (!gabriel || this.interiores?.localAtual !== 'hospital') return;
    this.alvoNpcId = gabriel.id;

    if (res?.checkup) {
      if (ConfigIA.temChave()) {
        this._falarComNpcLive(gabriel, '[O jogador acabou de fazer o check-up completo e recuperou 100% da vida. Comente brevemente e deseje bom plantão.]');
      } else {
        this._falarPreview(gabriel, 'Check-up finalizado! Sua vida voltou para 100% — agora você está pronto para continuar na Cidade Hryz!', Math.max(0.65, gabriel.ganho || 0.85));
      }
      this._renderHud(true);
      return;
    }

    const acertou = res?.ok !== false;
    if (ConfigIA.temChave()) {
      const cue = acertou
        ? `[O jogador estabilizou com sucesso o caso "${caso?.titulo || 'paciente'}" (${prog.hospOk}/${prog.hospTotal} emergências resolvidas)! Elogie a conduta médica em 2 frases.]`
        : `[O jogador tentou uma conduta no caso "${caso?.titulo || 'paciente'}" que não foi a ideal. Explique brevemente em 2 frases o risco fisiológico e incentive a tentar a conduta certa.]`;
      this._falarComNpcLive(gabriel, cue);
    } else if (res?.opcao?.feedback) {
      this._falarPreview(gabriel, res.opcao.feedback, Math.max(0.65, gabriel.ganho || 0.85));
    }
    this._renderHud(true);
  }

  _aoIniciarDebateMateria(mat, falaAbertura) {
    const mapNpc = { biologia: 'prof_biologia', historia: 'prof_historia', filosofia: 'prof_filosofia' };
    const npcId = mat?.npcId || mapNpc[mat?.id];
    const npc = this.npcs.get(npcId);
    if (!npc) return;
    this.alvoNpcId = npc.id;
    this.definirChatExpandido(true);
    const labelMat = mat?.nome ? `${mat.nome} (${mat.tema || ''})` : npc.def.cargo;
    if (ConfigIA.temChave()) {
      const cue = `[O aluno iniciou um debate com você sobre ${labelMat} na Escola Hryz! Apresente o tema principal em 2 frases e convide o aluno a perguntar qualquer coisa antes de entregar a folha de desafio.]`;
      this._falarComNpcLive(npc, cue);
    } else {
      const msg = falaAbertura || mat?.abertura || `Olá! Sou ${npc.def.nome}. Vamos debater ${labelMat} antes de preencher o desafio na folha!`;
      this._falarPreview(npc, msg, Math.max(0.6, npc.ganho || 0.85));
    }
    this._renderHud(true);
    this.elInput?.focus();
  }

  _aoResultadoMateria(mat, res) {
    if (this.escolaMaterias && this.interiores?.atualizarLousaEscola) {
      this.interiores.atualizarLousaEscola(null, null, this.escolaMaterias.statusLousa());
    }
    for (const id of ['cidadao_lucas', 'cidada_helena']) {
      const n = this.npcs.get(id);
      if (n?.sessao) n.sessao.atualizarSistema(this._montarInstrucao(n.def));
    }
    const mapNpc = { biologia: 'prof_biologia', historia: 'prof_historia', filosofia: 'prof_filosofia' };
    const npcId = mat?.npcId || mapNpc[mat?.id];
    const npc = this.npcs.get(npcId);
    if (!npc || this.interiores?.localAtual !== 'escola') return;
    this.alvoNpcId = npc.id;
    const nota = typeof res?.notaTotal === 'number' ? res.notaTotal.toFixed(1) : '8.0';
    const nomeMat = mat?.nome || npc.def.cargo;
    if (ConfigIA.temChave()) {
      const cue = res?.aprovado
        ? `[O aluno tirou ${nota}/10 no desafio escrito de ${nomeMat} e ganhou ✅ na lousa! Parabenize-o com entusiasmo em 2 frases.]`
        : `[O aluno tirou ${nota}/10 em ${nomeMat}. Incentive-o com calma e convide para debater aqui antes de refazer.]`;
      this._falarComNpcLive(npc, cue);
    } else {
      const msg = res?.aprovado
        ? `Excelente!! Nota ${nota}/10 em ${nomeMat}! Seu ✅ já apareceu na lousa da sala!`
        : `Você tirou ${nota}/10 em ${nomeMat}. Vamos conversar mais um pouco sobre o tema para você gabaritar na próxima!`;
      this._falarPreview(npc, msg, Math.max(0.65, npc.ganho || 0.85));
    }
    this._renderHud(true);
  }

  estado() {
    const local = this.interiores?.localAtual || 'cidade';
    return {
      local,
      temChave: ConfigIA.temChave(),
      modelo: ConfigIA.obter().modelo,
      micAtivo: this.micAtivo,
      chatExpandido: this._chatExpandido,
      painelCasosAberto: this._painelCasosAberto,
      alvoNpcId: this.alvoNpcId,
      casoAtivoId: this.casoAtivoId,
      casos: this.casos.map(c => ({ id: c.id, titulo: c.titulo, status: c.status, decisao: c.decisao })),
      escolaFisica: this.escolaFisica?.estado?.() || null,
      escolaMaterias: this.escolaMaterias?.estado?.() || null,
      hospitalPlantao: this.hospitalPlantao?.estado?.() || null,
      npcsNoLocal: [...this.npcs.values()]
        .filter(n => n.def.local === local)
        .map(n => ({
          id: n.id,
          nome: n.def.nome,
          cargo: n.def.cargo,
          voz: n.def.voz,
          dist: +n.dist.toFixed(2),
          ganho: +n.ganho.toFixed(3),
          dentroRaio: n.dentroRaio,
          falando: this.motorAudio?.estaFalando(n.id) || n.tempoPreviewRestante > 0,
        })),
      totalCarregados: this.npcs.size,
    };
  }
}
