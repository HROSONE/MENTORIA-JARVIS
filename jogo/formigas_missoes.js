// VIDA DE FORMIGA, missões: quem é cada espécie, o que ela faz e em que ordem. Só dados e a conta do progresso (testado no Node).
// Passos: vai (chegar) | leva (pegar e entregar n) | trilha (marcar o caminho e esperar n entregas) | chama (juntar amigas) | limpa (bicho morto, em grupo)
//         grupo (arrastar algo pesado) | morde | aperta (trabalho no lugar) | sola | gota | crianca | jangada | ponte | aneis
export const ESPECIES = {
  cortadeira: { nome: 'Cortadeira', apelido: 'Saúva', cor: '#d9743a', lar: 'Formigueiro no quintal', dom: 'Corta folhas e carrega peso', tam: 1.5, vel: 17, corre: 30, forca: 1, chama: 14, vento: .9 },
  lavape: { nome: 'Lava-pés', apelido: 'Formiga-de-fogo', cor: '#e2482a', lar: 'Montinho perto da calçada', dom: 'Ferroada forte e sabe boiar', tam: 1.25, vel: 17, corre: 30, forca: 1, chama: 22, vento: 1, morde: 2 },
  domestica: { nome: 'Doceira', apelido: 'Formiga-fantasma', cor: '#e0bd84', lar: 'Fresta na parede da cozinha', dom: 'Pequenina e a mais rápida', tam: 1.05, vel: 21, corre: 38, forca: .8, chama: 18, vento: 1.2 },
  correicao: { nome: 'Correição', apelido: 'Formiga-soldado', cor: '#c98a48', lar: 'Acampamento debaixo da raiz', dom: 'Chama um exército inteiro', tam: 1.4, vel: 19, corre: 33, forca: 1, chama: 240, vento: .9, porVez: 24 },
  tecela: { nome: 'Tecelã', apelido: 'Formiga-costureira', cor: '#a8c04a', lar: 'Ninho de folhas na árvore', dom: 'Gruda bem e escala tudo', tam: 1.35, vel: 19, corre: 34, forca: .9, chama: 14, vento: .45 },
  carpinteira: { nome: 'Carpinteira', apelido: 'Formiga-gigante', cor: '#8f7a6a', lar: 'Tronco oco caído', dom: 'A mais forte de todas', tam: 1.85, vel: 17, corre: 29, forca: 1.6, chama: 12, vento: .7 },
};
export const MISSOES = {
  cortadeira: [
    { id: 'folha', nome: 'A primeira folha', resumo: 'Suba na árvore, corte folhas e alimente o jardim.', fato: 'A saúva não come a folha. Ela usa a folha para cultivar um fungo, e é o fungo que alimenta a colônia.', passos: [
      { t: 'vai', a: 'copa', txt: 'Suba no tronco e chegue ao galho das folhas. Formiga anda em parede: é só ir em frente.' }, { t: 'leva', de: 'folhas', item: 'folha', para: 'jardim', n: 2, verbo: 'Cortar', txt: 'Corte um pedaço de folha e leve ao jardim de fungo, no fundo do ninho.' }, { t: 'leva', de: 'fungo', item: 'fungo', para: 'rainha', n: 1, verbo: 'Colher', txt: 'Colha um pedaço do fungo e dê para a rainha comer.' }] },
    { id: 'faxina', nome: 'Faxina do formigueiro', resumo: 'Leve o lixo para fora e cave uma sala nova.', fato: 'As saúvas têm salas só para o lixo, e algumas operárias passam a vida cuidando dele, longe do jardim.', passos: [
      { t: 'leva', de: 'lixo', item: 'lixo', para: 'depejo', n: 3, verbo: 'Pegar lixo', txt: 'Tire o lixo e os dejetos da salinha e jogue longe do ninho.' }, { t: 'leva', de: 'tampao', item: 'grao', para: 'fora', n: 4, verbo: 'Cavar', ajuda: 1, tampa: 1, txt: 'Cave a passagem com as amigas: tire os grãos de terra para fora.' }] },
    { id: 'estrada', nome: 'Estrada de folhas', resumo: 'Marque uma trilha de cheiro e veja a fila se formar.', fato: 'A trilha é feita de cheiro (feromônio). Quanto mais formigas passam, mais forte ela fica.', passos: [
      { t: 'trilha', de: 'casa', ate: 'copa', item: 'folha', n: 12, txt: 'Ligue o cheiro na porta do ninho e ande até o galho das folhas.' }, { t: 'leva', de: 'fungo', item: 'fungo', para: 'rainha', n: 2, verbo: 'Colher', txt: 'O jardim cresceu! Leve fungo para a rainha.' }] },
    { id: 'sola', nome: 'O dia da sola', resumo: 'Um gigante vai passar. Você vai grudar nele.', fato: 'Uma formiga pode escapar de uma pisada se ficar nos vãos da sola ou num buraquinho do chão.', perigo: 'gente', passos: [
      { t: 'vai', a: 'trilha_gente', txt: 'Vá até o caminho de pedras, por onde os gigantes passam.' }, { t: 'sola', txt: 'Fique no caminho e deixe a sola te levar. Aperte Soltar quando o pé encostar no chão.' }, { t: 'vai', a: 'casa', txt: 'Que passeio! Agora volte para casa. Lá, as amigas cuidam das suas pernas.' }] }],
  lavape: [
    { id: 'monte', nome: 'Grão por grão', resumo: 'Construa o formigueiro com as amigas.', fato: 'O montinho da lava-pés funciona como aquecedor: ele pega sol, e as operárias levam os filhotes para a parte mais quentinha.', passos: [
      { t: 'leva', de: 'tampao', item: 'grao', para: 'fora', n: 5, verbo: 'Cavar', ajuda: 1, tampa: 1, monte: 1, txt: 'Cave lá embaixo, traga o grão para fora e faça o monte crescer.' }, { t: 'leva', de: 'sementes', item: 'semente', para: 'salao', n: 2, verbo: 'Pegar', txt: 'Sala pronta! Traga sementes para a despensa.' }] },
    { id: 'banquete', nome: 'Banquete da rainha', resumo: 'Um grilo morreu no quintal: comida para todas.', fato: 'As operárias adultas quase só tomam líquido. Quem digere a comida sólida são as larvas mais velhas.', passos: [
      { t: 'leva', de: 'grilo', item: 'carne', para: 'rainha', n: 2, verbo: 'Pegar pedaço', txt: 'Ache o grilo e leve pedaços para a rainha.' }, { t: 'trilha', de: 'casa', ate: 'grilo', item: 'carne', n: 12, txt: 'Marque a trilha do ninho até o grilo para as amigas buscarem o resto.' }] },
    { id: 'criancas', nome: 'As crianças chegaram!', resumo: 'O formigueiro foi destruído. Salve os filhotes.', fato: 'Quando o ninho é atacado, a primeira reação das operárias é carregar ovos, larvas e pupas para um lugar seguro.', passos: [
      { t: 'crianca', txt: 'Que tremor é esse? Tem alguém pulando em cima do formigueiro!' }, { t: 'leva', de: 'larvas', item: 'larva', para: 'abrigo', n: 4, verbo: 'Salvar larva', ajuda: 1, txt: 'Salve as larvas! Leve cada uma para debaixo da folha seca.' }, { t: 'morde', o: 'tenis', n: 5, txt: 'Suba no tênis da criança e dê ferroadas até ela ir embora.' }, { t: 'leva', de: 'graos_fora', item: 'grao', para: 'entrada', n: 4, verbo: 'Pegar grão', ajuda: 1, monte: 1, txt: 'Hora de reconstruir. Traga grãos para o monte.' }] },
    { id: 'jangada', nome: 'A jangada viva', resumo: 'O quintal alagou. Juntas, elas boiam.', fato: 'Na enchente, as lava-pés se agarram umas às outras e viram uma jangada que boia por dias, até semanas.', comeca: 'baixada', passos: [
      { t: 'chama', n: 12, txt: 'Vai chover forte! Chame pelo menos 12 amigas.' }, { t: 'jangada', ate: 'perto_calcada', txt: 'Vocês viraram uma jangada. Reme até a calçada, que é mais alta.' }, { t: 'vai', a: 'perto_calcada', r: 26, txt: 'Suba na calçada com todo mundo.' }] }],
  domestica: [
    { id: 'mesa', nome: 'A subida da mesa', resumo: 'Tem bolo lá em cima. Suba e traga farelos.', fato: 'A formiga-fantasma mede cerca de 1,5 milímetro. A cabeça é escura e o resto é quase transparente.', passos: [
      { t: 'vai', a: 'mesa', txt: 'Suba pela perna da mesa. São 78 centímetros de escalada!' }, { t: 'leva', de: 'bolo', item: 'farelo', para: 'rainha', n: 2, verbo: 'Pegar bolo', txt: 'Pegue farelo de bolo e leve para a rainha. Dica: pular da mesa não machuca.' }] },
    { id: 'acucar', nome: 'A trilha do açúcar', resumo: 'Ligue o açucareiro à fresta da parede.', fato: 'Formiga que acha doce volta marcando o caminho com cheiro. Por isso a fila aparece tão rápido na cozinha.', passos: [
      { t: 'trilha', de: 'casa', ate: 'acucar', item: 'acucar', n: 14, txt: 'Ligue o cheiro na fresta e ande até o açúcar, em cima da mesa.' }] },
    { id: 'faxina', nome: 'Faxina da madrugada', resumo: 'Limpe as migalhas e fuja da esponja.', fato: 'Em Nova York, cientistas calcularam que formigas e outros bichinhos comem, em duas avenidas, o equivalente a uns 60 mil cachorros-quentes por ano.', perigo: 'esponja', passos: [
      { t: 'leva', de: 'chao_cozinha', item: 'farelo', para: 'lixeira', n: 4, verbo: 'Limpar', txt: 'Junte as migalhas do chão e leve para perto da lixeira.' }, { t: 'leva', de: 'farelos', item: 'farelo', para: 'beira_mesa', n: 4, verbo: 'Limpar', txt: 'Agora a mesa: jogue as migalhas pela beirada. Cuidado com a esponja!' }] },
    { id: 'gota', nome: 'Presa na gota', resumo: 'Para uma formiga, uma gota é uma bolha grudenta.', fato: 'A "pele" da água é tão forte para um bicho desse tamanho que uma gota pode prender a formiga.', passos: [
      { t: 'vai', a: 'pe_bancada', txt: 'Vá até o pé do armário da pia.' }, { t: 'gota', txt: 'Suba na bancada e passe pela pia. A torneira está pingando...' }, { t: 'leva', de: 'mel', item: 'mel', para: 'rainha', n: 1, verbo: 'Pegar mel', txt: 'Você escapou! Leve uma gotinha de mel para a rainha.' }] }],
  correicao: [
    { id: 'chamado', nome: 'O chamado', resumo: 'Forme um exército e marche pelo quintal.', fato: 'A formiga-de-correição não constrói ninho: o acampamento é feito com os próprios corpos, umas agarradas nas outras.', passos: [
      { t: 'chama', n: 60, txt: 'Chame as irmãs até juntar 60. Elas seguem você em qualquer superfície.' }, { t: 'vai', a: 'besouro', com: 40, txt: 'Marche com o exército até o besouro morto.' }] },
    { id: 'besouro', nome: 'Limpeza do besouro', resumo: 'Em grupo, desmonte o besouro peça por peça.', fato: 'Formigas são as faxineiras do chão: levam embora boa parte dos bichinhos mortos.', passos: [
      { t: 'limpa', o: 'besouro', n: 24, txt: 'Leve o exército até o besouro e morda junto. Sozinha demora muito!' }, { t: 'leva', de: 'restos_besouro', item: 'carne', para: 'rainha', n: 2, verbo: 'Pegar pedaço', txt: 'Guarde os melhores pedaços para a rainha.' }] },
    { id: 'ponte', nome: 'A ponte viva', resumo: 'Tem água no caminho. A ponte são vocês.', fato: 'As correições fazem pontes com o próprio corpo, e, se alguém desfaz a ponte, elas montam outra rapidinho.', passos: [
      { t: 'chama', n: 30, txt: 'Junte 30 irmãs.' }, { t: 'vai', a: 'vala', com: 24, txt: 'Leve todas até a beira da vala.' }, { t: 'ponte', txt: 'Aperte Ação na beira: elas se agarram e viram ponte.' }, { t: 'vai', a: 'ilha', txt: 'Atravesse por cima das suas irmãs.' }, { t: 'leva', de: 'presas', item: 'carne', para: 'rainha', n: 2, verbo: 'Pegar caça', txt: 'Tem caça deste lado. Leve para a rainha, de volta pela ponte.' }] },
    { id: 'lagartixa', nome: 'A grande limpeza', resumo: 'Uma lagartixa inteira, do outro lado da água.', fato: 'Uma colônia de correição tem de 100 mil a mais de 1 milhão de formigas.', ponte: 1, passos: [
      { t: 'chama', n: 80, txt: 'Essa é grande. Junte 80 irmãs.' }, { t: 'limpa', o: 'lagartixa', n: 60, txt: 'Atravesse a ponte e limpe a lagartixa inteira, até sobrar só o esqueleto.' }, { t: 'leva', de: 'restos_lagartixa', item: 'carne', para: 'rainha', n: 1, verbo: 'Pegar pedaço', txt: 'Leve o último pedaço para a rainha.' }] }],
  tecela: [
    { id: 'puxa', nome: 'Puxa a folha', resumo: 'Junte as amigas e feche o ninho de folhas.', fato: 'Quando a folha está longe, as tecelãs se penduram uma na cintura da outra e puxam em corrente.', passos: [
      { t: 'chama', n: 6, txt: 'Chame 6 amigas para puxar com você.' }, { t: 'aperta', de: 'juntas', n: 3, golpes: 6, com: 4, verbo: 'Puxar', txt: 'Vá a cada abertura do ninho e puxe a folha até fechar.' }] },
    { id: 'seda', nome: 'Cola de seda', resumo: 'As larvas são o seu tubo de cola.', fato: 'Quem solta a seda é a larva. A operária segura o filhote na boca e o usa como um tubo de cola. Essas tecelãs vivem na Ásia, na África e na Austrália.', passos: [
      { t: 'leva', de: 'larvas_ninho', item: 'larva', para: 'juntas', n: 3, verbo: 'Pegar larva', gasta: 0, txt: 'Pegue uma larva e encoste em cada abertura para costurar com seda.' }, { t: 'leva', de: 'folhas', item: 'folha', para: 'casa', n: 1, verbo: 'Cortar', txt: 'Traga uma folha nova para o telhado.' }] },
    { id: 'predio', nome: 'O topo do prédio', resumo: 'Oito metros de parede, com vento.', fato: 'A formiga gruda em parede lisa com almofadinhas úmidas nos pés, que enchem e esvaziam a cada passo.', perigo: 'vento', passos: [
      { t: 'vai', a: 'predio', txt: 'Vá até a parede do prédio, depois da calçada.' }, { t: 'vai', a: 'meio_predio', txt: 'Suba! Quando o vento avisar, segure o botão Agarrar.' }, { t: 'vai', a: 'flor', txt: 'Continue até o terraço. Tem uma flor cheia de néctar lá em cima.' }] },
    { id: 'vento', nome: 'Carregada pelo vento', resumo: 'Pegue uma pétala e voe para casa.', fato: 'Cair do alto quase não machuca uma formiga: ela é tão leve que o ar freia a queda.', comeca: 'terraco', perigo: 'petala', passos: [
      { t: 'leva', de: 'flor', item: 'petala', para: 'beirada', n: 1, verbo: 'Pegar pétala', fica: 1, txt: 'Suba na flor, pegue uma pétala e vá até a beirada do prédio.' }, { t: 'aneis', n: 5, txt: 'Pule! Passe por 5 rodas de vento e plane até a árvore.' }, { t: 'vai', a: 'casa', txt: 'Volte para o ninho na árvore.' }] }],
  carpinteira: [
    { id: 'pau', nome: 'O pau pesado', resumo: 'Um graveto gigante. Ninguém carrega sozinha.', fato: 'Quando a carga é grande demais para uma, várias formigas se juntam e puxam ao mesmo tempo.', passos: [
      { t: 'chama', n: 5, txt: 'Chame 5 amigas.' }, { t: 'grupo', o: 'graveto', ate: 'largada', com: 5, txt: 'Segure o graveto com o botão Ação e arraste até a porta do tronco. Mais amigas, mais rápido!' }] },
    { id: 'oficina', nome: 'A oficina', resumo: 'Abra espaço na madeira para os filhotes.', fato: 'A carpinteira não come madeira. Ela só cava túneis e joga a serragem para fora.', passos: [
      { t: 'leva', de: 'madeira', item: 'serragem', para: 'fora', n: 4, verbo: 'Roer', ajuda: 1, txt: 'Roa a madeira dentro do tronco e jogue a serragem lá fora.' }, { t: 'leva', de: 'sementes', item: 'semente', para: 'rainha', n: 2, verbo: 'Pegar', txt: 'Traga comida para a rainha na casa nova.' }] },
    { id: 'pulgoes', nome: 'O rebanho de pulgões', resumo: 'Tire o melado e enfrente a joaninha.', fato: 'Formigas cuidam de pulgões como um rebanho: elas protegem os bichinhos e, em troca, ganham gotas doces.', passos: [
      { t: 'leva', de: 'pulgoes', item: 'mel', para: 'rainha', n: 2, verbo: 'Pegar melado', txt: 'Suba na planta e pegue as gotas doces dos pulgões para a rainha.' }, { t: 'morde', o: 'joaninha', n: 6, txt: 'Uma joaninha quer comer o rebanho! Suba na planta e morda até ela voar.' }] },
    { id: 'medica', nome: 'A médica da colônia', resumo: 'Depois da pisada, resgate as feridas.', fato: 'Cientistas viram carpinteiras da Flórida limparem feridas e até amputarem a perna machucada de uma companheira, que depois volta a andar.', passos: [
      { t: 'leva', de: 'feridas', item: 'amiga', para: 'casa', n: 3, verbo: 'Carregar amiga', txt: 'Pisaram na trilha! Procure as feridas e carregue cada uma para casa.' }, { t: 'aperta', de: 'macas', n: 3, golpes: 5, verbo: 'Cuidar', txt: 'Agora trate cada uma: limpe a ferida até ela levantar.' }] }],
};
/** tarefas soltas do modo Vida livre, sorteadas a partir das missões da própria espécie */
export function tarefaLivre(esp, r = Math.random) { const L = MISSOES[esp].flatMap(m => m.passos.filter(p => ['leva', 'trilha', 'vai'].includes(p.t) && !['larvas', 'feridas', 'flor', 'restos_besouro', 'restos_lagartixa', 'graos_fora'].includes(p.de) && !(p.t === 'vai' && ['besouro', 'ilha', 'vala'].includes(p.a) && p.com)).map(p => ({ ...p, ajuda: 0, tampa: 0, com: 0 }))); return { ...L[r() * L.length | 0] }; }

export const CHAVE = 'hryz_formigas_v1';
/** progresso guardado no aparelho */
export class Diario {
  constructor(armazem = null) { this.armazem = armazem; this.d = { feitas: {}, livres: 0 }; try { const q = JSON.parse(armazem?.getItem(CHAVE) || 'null'); if (q?.feitas) this.d = q; } catch (_) { /* começa vazio */ } }
  salvar() { try { this.armazem?.setItem(CHAVE, JSON.stringify(this.d)); } catch (_) { /* só nesta partida */ } }
  feitas(esp) { return this.d.feitas[esp] || []; }
  feita(esp, id) { return this.feitas(esp).includes(id); }
  marca(esp, id) { const L = this.d.feitas[esp] ||= []; if (!L.includes(id)) L.push(id); this.salvar(); }
  completas() { return Object.keys(MISSOES).filter(e => this.feitas(e).length >= MISSOES[e].length).length; }
  /** estrelas da campanha: 1, 3 e 6 espécies com todas as missões */
  criterios() { const c = this.completas(); return [c >= 1, c >= 3, c >= 6]; }
  proxima(esp) { const i = MISSOES[esp].findIndex(m => !this.feita(esp, m.id)); return i < 0 ? 0 : i; }
}
/** anda pelos passos de uma missão */
export class Roteiro {
  constructor(missao) { this.m = missao; this.i = 0; this.q = 0; this.fim = false; }
  get passo() { return this.m.passos[this.i]; }
  get meta() { return this.passo?.n || 1; }
  /** soma progresso; devolve 'passo' quando o passo fecha, 'fim' quando a missão fecha */
  soma(k = 1) { if (this.fim) return null; this.q = Math.min(this.meta, this.q + k); return this.q >= this.meta ? this.avanca() : 'mais'; }
  poe(q) { if (this.fim) return null; this.q = Math.min(this.meta, q); return this.q >= this.meta ? this.avanca() : null; }
  avanca() { this.i++; this.q = 0; if (this.i >= this.m.passos.length) { this.fim = true; return 'fim'; } return 'passo'; }
}
