// FASE DO EXPLORADOR: Caçadores de Curiosidades. Doze descobertas de ciência escondidas pela cidade, cada uma no lugar a que ela
// se refere. O radar (quente/frio) leva até elas; cada cartão fica guardado no Álbum, no aparelho.
// FATOS: todo cartão tem fonte (campo f). Não acrescentar nenhum sem conferir.
import * as THREE from 'three';

export const DESCOBERTAS = [
  { id: 'rotatoria', x: 236, z: 226, i: '🔄', n: 'Rotatória que salva', t: 'Num estudo com cruzamentos trocados por rotatórias modernas nos Estados Unidos, mortes e feridos graves caíram cerca de 90%.', f: 'Wikipedia, "Roundabout"' },
  { id: 'pista', x: 150, z: 552, i: '🛫', n: 'O número da pista', t: 'O número pintado na pista é a direção da bússola dividida por 10. Uma pista 09 aponta para 90°, o leste.', f: 'FAA, Aeronautical Information Manual' },
  { id: 'foguete', x: 556, z: 512, i: '🚀', n: 'Fugir da Terra', t: 'Para escapar da gravidade da Terra é preciso chegar a 11,2 km por segundo: mais de 40 mil km/h.', f: 'Wikipedia, "Escape velocity"' },
  { id: 'sol', x: 219, z: 154, i: '☀️', n: 'Luz do passado', t: 'A luz do Sol leva cerca de 8 minutos e 20 segundos até chegar aqui. Você sempre vê o Sol como ele era há 8 minutos.', f: 'NASA Space Place' },
  { id: 'trex', x: 452, z: 262, i: '🦖', n: 'A mordida do T. rex', t: 'Estimativas dão à mordida do T. rex adulto até 57 mil newtons, a mais forte entre os animais terrestres conhecidos.', f: 'Wikipedia, "Tyrannosaurus"' },
  { id: 'arvore', x: 350, z: 60, i: '🌳', n: 'Idade da árvore', t: 'Em regiões com estações marcadas, a árvore ganha um anel por ano. Contar os anéis conta a idade dela.', f: 'Wikipedia, "Dendrochronology"' },
  { id: 'campo', x: 404, z: 128, i: '⚽', n: 'Tamanho oficial', t: 'A FIFA recomenda um campo de 105 por 68 metros, a medida usada em grandes torneios.', f: 'Wikipedia, "Football pitch"' },
  { id: 'concreto', x: 180, z: 24, i: '🏗️', n: 'Só perde para a água', t: 'O concreto é a segunda substância mais usada do mundo. A primeira é a água.', f: 'Wikipedia, "Concrete"' },
  { id: 'som', x: 34, z: 250, i: '💥', n: 'A barreira do som', t: 'No ar a 20 °C, o som viaja a cerca de 1.235 km/h. Leva quase 3 segundos para andar 1 km.', f: 'Wikipedia, "Speed of sound"' },
  { id: 'coracao', x: 150, z: 100.5, i: '❤️', n: 'Motor do corpo', t: 'O coração de um adulto em repouso bate normalmente de 60 a 100 vezes por minuto. O de um atleta pode bater menos.', f: 'American Heart Association (via Wikipedia)' },
  { id: 'sirene', x: 156, z: 164, i: '🚓', n: 'Por que a sirene muda', t: 'A sirene soa mais aguda quando se aproxima e mais grave quando se afasta. É o efeito Doppler.', f: 'Wikipedia, "Doppler effect"' },
  { id: 'faro', x: 262, z: 306, i: '🐕', n: 'Superfaro', t: 'Cientistas estimam que o faro dos cães seja de 10 mil a 100 mil vezes mais apurado que o nosso.', f: 'PBS NOVA' },
];
export const CRITERIOS_DESCOBERTAS = ['Encontrar 4 descobertas', 'Encontrar 8 descobertas', 'Completar o álbum com as 12'];
const CHAVE = 'hryz_album_v1', RAIO = 2.6;

/** texto e força (0..1) do radar pela distância */
export function radar(d) {
  const k = Math.max(0, Math.min(1, 1 - (d - 4) / 190));
  return { k, txt: d < 14 ? 'FERVENDO!' : d < 40 ? 'Muito quente' : d < 85 ? 'Quente' : d < 140 ? 'Morno' : 'Frio' };
}

export class FaseDescobertas {
  /** ctx: { scene, som, toast, onPontos, armazem, marcarEstrela(i), aoAchar(n) } */
  constructor(ctx) {
    this.c = ctx; this.ativa = false; this.g = new THREE.Group(); this.g.name = 'descobertas'; this.g.visible = false; ctx.scene.add(this.g);
    const N = DESCOBERTAS.length, bas = (cor, op) => new THREE.MeshBasicMaterial({ color: cor, transparent: op < 1, opacity: op, depthWrite: op >= 1, side: THREE.DoubleSide });
    this.cubos = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.55), new THREE.MeshLambertMaterial({ color: 0x38bdf8, emissive: 0x0ea5e9, emissiveIntensity: 0.7 }), N);
    this.aneis = new THREE.InstancedMesh(new THREE.TorusGeometry(1.1, 0.07, 8, 32).rotateX(Math.PI / 2), bas(0x7dd3fc, 0.9), N);
    this.feixes = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.35, 0.55, 14, 12, 1, true), bas(0x7dd3fc, 0.16), N);
    for (const m of [this.cubos, this.aneis, this.feixes]) { m.frustumCulled = false; this.g.add(m); }
    this._m = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(); this._p = new THREE.Vector3(); this._s = new THREE.Vector3();
    this.marcador = { tipo: 'descoberta', x: 0, z: 0, feito: true, g: null };
    try { this.album = new Set(JSON.parse(ctx.armazem?.getItem(CHAVE) || '[]')); } catch (_) { this.album = new Set(); }
    this._montarHud();
  }
  iniciar() { this.ativa = true; this.g.visible = true; this.t = 0; this.tBip = 0; this.refazendo = this.album.size >= DESCOBERTAS.length; this.achadas = new Set(this.refazendo ? [] : this.album); this.hud.classList.remove('oculto'); this.c.aoAchar?.(this.achadas.size, true); }
  limpar() { this.ativa = false; this.g.visible = false; this.hud.classList.add('oculto'); this.elCartao.classList.remove('visivel'); }
  atualizar(dt, j) {
    if (!this.ativa) return; this.t += dt; let melhor = null, md = 1e9;
    DESCOBERTAS.forEach((d, i) => {
      const feita = this.achadas.has(d.id), dist = Math.hypot(j.x - d.x, j.z - d.z);
      if (!feita && dist < md) { md = dist; melhor = d; }
      const vis = !feita && dist < 170, k = vis ? 1 : 0;
      this._q.setFromEuler(this._e.set(0, this.t * 1.6 + i, 0)); this._m.compose(this._p.set(d.x, 1.5 + 0.18 * Math.sin(this.t * 2.4 + i), d.z), this._q, this._s.setScalar(k)); this.cubos.setMatrixAt(i, this._m);
      const pul = k * (1 + 0.12 * Math.sin(this.t * 3 + i)); this._q.identity(); this._m.compose(this._p.set(d.x, 0.35, d.z), this._q, this._s.set(pul, k, pul)); this.aneis.setMatrixAt(i, this._m);
      // o feixe só aparece de perto: de longe quem guia é o radar
      const kf = vis && dist < 60 ? 1 : 0; this._m.compose(this._p.set(d.x, 7, d.z), this._q, this._s.setScalar(kf)); this.feixes.setMatrixAt(i, this._m);
    });
    this.cubos.instanceMatrix.needsUpdate = this.aneis.instanceMatrix.needsUpdate = this.feixes.instanceMatrix.needsUpdate = true;
    this.alvo = melhor;
    if (!melhor) { this.elRadar.style.width = '0%'; this.elTxt.textContent = 'Álbum completo!'; return; }
    const r = radar(md); this.elRadar.style.width = `${Math.round(r.k * 100)}%`; if (this._txt !== r.txt) { this._txt = r.txt; this.elTxt.textContent = r.txt; }
    this.tBip -= dt; if (r.k > 0.25 && this.tBip <= 0) { this.tBip = 2.2 - 1.75 * r.k; this.c.som?.tocarBeep?.(420 + 620 * r.k, 0.05, 0.028); }
    if (md < RAIO + (j.noVeiculo ? 2.5 : 0)) this._achar(melhor);
  }
  _achar(d) {
    const nova = !this.album.has(d.id); this.achadas.add(d.id); this.album.add(d.id); try { this.c.armazem?.setItem(CHAVE, JSON.stringify([...this.album])); } catch (_) { /* fica só nesta partida */ }
    this.c.som?.tocarChimeFamilia?.(); this.c.onPontos?.(nova ? 120 : 30); this._cartao(d); const n = this.album.size;
    [4, 8, 12].forEach((m, i) => { if (n >= m) this.c.marcarEstrela?.(i); });
    this.c.aoAchar?.(this.achadas.size);
  }
  _cartao(d) {
    const e = this.elCartao; e.querySelector('.de-i').textContent = d.i; e.querySelector('b').textContent = d.n; e.querySelector('p').textContent = d.t; e.querySelector('small').textContent = `Fonte: ${d.f}`; e.querySelector('.de-n').textContent = `${this.achadas.size}/${DESCOBERTAS.length}`;
    e.classList.add('visivel'); clearTimeout(this._tc); this._tc = setTimeout(() => e.classList.remove('visivel'), 11000);
  }
  _montarHud() {
    const h = this.hud = document.createElement('div'); h.id = 'hud-radar'; h.className = 'oculto'; h.innerHTML = '<span>Radar</span><div><i></i></div><b></b>'; document.body.appendChild(h); this.elRadar = h.querySelector('i'); this.elTxt = h.querySelector('b');
    const c = this.elCartao = document.createElement('div'); c.id = 'cartao-descoberta'; c.innerHTML = '<div class="de-i"></div><div><span class="de-n"></span><b></b><p></p><small></small></div>'; c.addEventListener('click', () => c.classList.remove('visivel')); document.body.appendChild(c);
  }
}
