// Interiores Exploráveis do Hryz City:
// - Delegacia Central (com Quadro de Investigações ao vivo, mesa tática, recepção e cela)
// - Escola Hryz (corredor, lousa gigante, globo, estantes e carteiras para 4 professores)
// - Hospital Hryz (recepção, maca, monitor cardíaco e consultório médico)

import * as THREE from 'three';
import { mesclarEstaticos } from './otimizar.js';

export const DELEGACIA_PORTA = { x: 138, z: 162.4, saidaX: 138, saidaZ: 164.2, saidaRy: 0 };
export const ESCOLA_PORTA    = { x: 168, z: 173.4, saidaX: 168, saidaZ: 171.4, saidaRy: Math.PI };
export const HOSPITAL_PORTA  = { x: 144, z: 102.2, saidaX: 144, saidaZ: 100.4, saidaRy: Math.PI };

export const O_DELEGACIA = { x: -330, z: -260 };
export const O_ESCOLA    = { x: -330, z: -180 };
export const O_HOSPITAL  = { x: -330, z: -100 };

function criarCanvasTex(w, h, desenhar) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  desenhar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

function caixa(sx, sy, sz, mat, x, y, z) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = false;
  return m;
}

function cilindro(rT, rB, h, mat, x, y, z, segs = 12) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rT, rB, h, segs), mat);
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = false;
  return m;
}

function obstaculo(O, lx, lz, sx, sz) {
  const pad = 0.08;
  return {
    minX: O.x + lx - sx / 2 - pad,
    maxX: O.x + lx + sx / 2 + pad,
    minZ: O.z + lz - sz / 2 - pad,
    maxZ: O.z + lz + sz / 2 + pad,
  };
}

function criarAnelPortal(cor = 0x38bdf8, rIn = 0.55, rOut = 0.78) {
  const g = new THREE.Group();
  const anel = new THREE.Mesh(
    new THREE.RingGeometry(rIn, rOut, 32),
    new THREE.MeshBasicMaterial({ color: cor, transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false })
  );
  anel.rotation.x = -Math.PI / 2;
  anel.position.y = 0.03;
  g.add(anel);

  const centro = new THREE.Mesh(
    new THREE.CircleGeometry(rIn * 0.92, 24),
    new THREE.MeshBasicMaterial({ color: cor, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false })
  );
  centro.rotation.x = -Math.PI / 2;
  centro.position.y = 0.025;
  g.add(centro);

  return { grupo: g, anel, centro };
}

function montarCascoSala(grupo, { L, P, H, pisoMat, paredeMat, rodapeMat, tetoMat, vidroMat, lampMat }) {
  // Chão e Teto
  grupo.add(caixa(L, 0.14, P, pisoMat, 0, -0.07, 0));
  grupo.add(caixa(L, 0.14, P, tetoMat, 0, H + 0.07, 0));

  // Paredes Norte, Oeste, Leste
  grupo.add(caixa(L, H, 0.24, paredeMat, 0, H / 2, -P / 2));
  grupo.add(caixa(0.24, H, P, paredeMat, -L / 2, H / 2, 0));
  grupo.add(caixa(0.24, H, P, paredeMat, L / 2, H / 2, 0));

  // Parede Sul com vão central da porta (2.2 m de largura, 2.5 m de altura)
  const vao = 2.2;
  const lat = (L - vao) / 2;
  grupo.add(caixa(lat, H, 0.24, paredeMat, -(vao / 2 + lat / 2), H / 2, P / 2));
  grupo.add(caixa(lat, H, 0.24, paredeMat, (vao / 2 + lat / 2), H / 2, P / 2));
  grupo.add(caixa(vao, H - 2.5, 0.24, paredeMat, 0, 2.5 + (H - 2.5) / 2, P / 2));
  const portaVidro = caixa(vao - 0.1, 2.48, 0.06, vidroMat, 0, 1.24, P / 2);
  portaVidro.userData.dinamico = true;
  grupo.add(portaVidro);

  // Rodapé / Faixa decorativa nas 3 paredes fechadas
  if (rodapeMat) {
    grupo.add(caixa(L - 0.25, 1.05, 0.05, rodapeMat, 0, 0.525, -P / 2 + 0.13));
    grupo.add(caixa(0.05, 1.05, P - 0.25, rodapeMat, -L / 2 + 0.13, 0.525, 0));
    grupo.add(caixa(0.05, 1.05, P - 0.25, rodapeMat, L / 2 - 0.13, 0.525, 0));
  }

  // Luminárias de teto
  const xs = L >= 16 ? [-4.6, 0, 4.6] : [-3.0, 3.0];
  const zs = P >= 13 ? [-3.4, 2.4] : [-2.2, 2.2];
  for (const x of xs) {
    for (const z of zs) {
      grupo.add(caixa(1.6, 0.06, 0.42, lampMat, x, H - 0.04, z));
    }
  }
}

export class GerenciadorInteriores {
  constructor(opc) {
    this.scene = opc.scene;
    this.jogo = opc.jogo;
    this.localAtual = 'cidade'; // 'cidade' | 'delegacia' | 'escola' | 'hospital'
    this.salas = {};
    this._aneisAnim = [];
    this.grupoExternos = null;
    this._itensExternos = [];
    this._quadroCanvas = null;
    this._quadroTex = null;
    this._lousaCanvas = null;
    this._lousaTex = null;
    this._ecgCanvas = null;
    this._ecgTex = null;
    this._ultimoTemaLousa = null;
    this._ultimoProgressoLousa = null;
    this._materiasStatusLousa = {};
  }

  async carregar() {
    this._montarDelegacia();
    this._montarEscola();
    this._montarHospital();
    this._montarPortaisExternos();
  }

  getGrupo(id) {
    return this.salas[id]?.grupo || null;
  }

  getPlataforma(id) {
    return this.salas[id]?.plataforma || null;
  }

  // ====================================================================================================
  // 1) DELEGACIA CENTRAL (18 m × 14 m × 4 m)
  // ====================================================================================================
  _montarDelegacia() {
    const O = O_DELEGACIA;
    const L = 18, P = 14, H = 4.0;
    const grupo = new THREE.Group();
    grupo.position.set(O.x, 0, O.z);
    grupo.visible = false;
    this.scene.add(grupo);

    const pisoTex = criarCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = '#334155';
      c.fillRect(0, 0, w, h);
      const n = 8;
      for (let y = 0; y < n; y++) {
        for (let x = 0; x < n; x++) {
          c.fillStyle = (x + y) % 2 === 0 ? '#3b485c' : '#2f3b4d';
          c.fillRect(x * w / n + 2, y * h / n + 2, w / n - 4, h / n - 4);
        }
      }
    });
    pisoTex.wrapS = pisoTex.wrapT = THREE.RepeatWrapping;
    pisoTex.repeat.set(4, 3);

    const pisoMat = new THREE.MeshLambertMaterial({ map: pisoTex });
    const paredeMat = new THREE.MeshLambertMaterial({ color: 0xe2e8f0 });
    const rodapeMat = new THREE.MeshLambertMaterial({ color: 0x1e3a5f });
    const tetoMat = new THREE.MeshLambertMaterial({ color: 0xcbd5e1 });
    const vidroMat = new THREE.MeshStandardMaterial({ color: 0x7dd3fc, roughness: 0.08, transparent: true, opacity: 0.28 });
    const lampMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xdbeafe, emissiveIntensity: 1.8 });
    const madeiraMat = new THREE.MeshLambertMaterial({ color: 0x5c3d28 });
    const madeiraEscMat = new THREE.MeshLambertMaterial({ color: 0x3b2618 });
    const metalMat = new THREE.MeshLambertMaterial({ color: 0x334155 });
    const telaMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, emissive: 0x1d4ed8, emissiveIntensity: 0.6 });
    const papelMat = new THREE.MeshLambertMaterial({ color: 0xf8fafc });
    const pastaMat = new THREE.MeshLambertMaterial({ color: 0xd97706 });

    montarCascoSala(grupo, { L, P, H, pisoMat, paredeMat, rodapeMat, tetoMat, vidroMat, lampMat });

    const obst = [];

    // Letreiro superior interno
    const bannerTex = criarCanvasTex(1280, 140, (c, w, h) => {
      c.fillStyle = '#0f172a';
      c.fillRect(0, 0, w, h);
      c.strokeStyle = '#38bdf8';
      c.lineWidth = 6;
      c.strokeRect(5, 5, w - 10, h - 10);
      c.fillStyle = '#f8fafc';
      c.font = '900 38px system-ui, sans-serif';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText('1º DISTRITO POLICIAL · DELEGACIA CENTRAL HRYZ', w / 2, h / 2, w - 60);
    });
    const banner = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 0.78), new THREE.MeshBasicMaterial({ map: bannerTex }));
    banner.position.set(0, 3.45, -P / 2 + 0.16);
    banner.userData.dinamico = true;
    grupo.add(banner);

    // Quadro de Investigações Dinâmico na parede norte
    this._quadroCanvas = document.createElement('canvas');
    this._quadroCanvas.width = 1280;
    this._quadroCanvas.height = 540;
    this._quadroTex = new THREE.CanvasTexture(this._quadroCanvas);
    this._quadroTex.colorSpace = THREE.SRGBColorSpace;
    this._quadroTex.anisotropy = 4;

    const molduraQuadro = caixa(5.8, 2.48, 0.08, madeiraEscMat, 0, 2.02, -P / 2 + 0.16);
    grupo.add(molduraQuadro);
    const quadroMesh = new THREE.Mesh(
      new THREE.PlaneGeometry(5.6, 2.28),
      new THREE.MeshBasicMaterial({ map: this._quadroTex })
    );
    quadroMesh.position.set(0, 2.02, -P / 2 + 0.21);
    quadroMesh.userData.dinamico = true;
    grupo.add(quadroMesh);

    // Mesa central de briefing / investigação (-0.3, -1.2)
    grupo.add(caixa(3.2, 0.76, 1.65, madeiraMat, -0.3, 0.38, -1.2));
    grupo.add(caixa(3.38, 0.07, 1.82, madeiraEscMat, -0.3, 0.79, -1.2));
    // Pastas, folhas e canecas sobre a mesa
    grupo.add(caixa(0.42, 0.04, 0.32, pastaMat, -1.0, 0.84, -1.2));
    grupo.add(caixa(0.42, 0.04, 0.32, pastaMat, 0.15, 0.84, -1.05));
    grupo.add(caixa(0.32, 0.03, 0.25, papelMat, 0.8, 0.84, -1.35));
    grupo.add(cilindro(0.055, 0.05, 0.11, new THREE.MeshLambertMaterial({ color: 0xdc2626 }), -0.45, 0.88, -0.8));
    grupo.add(cilindro(0.055, 0.05, 0.11, new THREE.MeshLambertMaterial({ color: 0x0284c7 }), 0.65, 0.88, -0.9));
    obst.push(obstaculo(O, -0.3, -1.2, 3.4, 1.85));

    // Mesa do Delegado (oeste-norte)
    grupo.add(caixa(2.5, 0.76, 1.15, madeiraEscMat, -6.2, 0.38, -4.6));
    grupo.add(caixa(2.65, 0.07, 1.25, madeiraMat, -6.2, 0.79, -4.6));
    grupo.add(caixa(0.75, 0.48, 0.06, telaMat, -6.2, 1.12, -4.85)); // monitor
    const placaDel = new THREE.Mesh(
      new THREE.PlaneGeometry(1.0, 0.24),
      new THREE.MeshBasicMaterial({
        map: criarCanvasTex(320, 80, (c, w, h) => {
          c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h);
          c.strokeStyle = '#facc15'; c.lineWidth = 4; c.strokeRect(3, 3, w - 6, h - 6);
          c.fillStyle = '#facc15'; c.font = '800 26px system-ui'; c.textAlign = 'center'; c.textBaseline = 'middle';
          c.fillText('DELEGADO RENATO', w / 2, h / 2);
        }),
      })
    );
    placaDel.position.set(-6.2, 0.94, -3.96);
    placaDel.userData.dinamico = true;
    grupo.add(placaDel);
    obst.push(obstaculo(O, -6.2, -4.6, 2.7, 1.3));

    // Balcão de Recepção (sudoeste)
    grupo.add(caixa(3.2, 1.02, 0.9, madeiraMat, -5.4, 0.51, 2.6));
    grupo.add(caixa(3.35, 0.07, 1.05, madeiraEscMat, -5.4, 1.05, 2.6));
    grupo.add(caixa(0.7, 0.45, 0.06, telaMat, -5.4, 1.36, 2.65));
    obst.push(obstaculo(O, -5.4, 2.6, 3.35, 1.05));

    // Cela de detenção (leste-norte)
    grupo.add(caixa(0.2, H, 5.8, paredeMat, 4.9, H / 2, -4.0)); // divisória lateral com passagem à frente? Não, cela fechada de barras
    // Frente da cela com grades em z = -1.1, de x = 5.0 até 8.9
    grupo.add(caixa(3.9, 0.14, 0.16, metalMat, 6.95, 0.07, -1.1));
    grupo.add(caixa(3.9, 0.16, 0.16, metalMat, 6.95, 2.95, -1.1));
    for (let bx = 5.2; bx <= 8.7; bx += 0.35) {
      grupo.add(cilindro(0.025, 0.025, 2.85, metalMat, bx, 1.5, -1.1, 8));
    }
    // Beliche/banco dentro da cela
    grupo.add(caixa(1.9, 0.45, 0.75, metalMat, 7.6, 0.225, -5.8));
    const placaCela = new THREE.Mesh(
      new THREE.PlaneGeometry(0.95, 0.28),
      new THREE.MeshBasicMaterial({
        map: criarCanvasTex(256, 80, (c, w, h) => {
          c.fillStyle = '#7f1d1d'; c.fillRect(0, 0, w, h);
          c.fillStyle = '#fff'; c.font = '900 32px system-ui'; c.textAlign = 'center'; c.textBaseline = 'middle';
          c.fillText('CELA 01', w / 2, h / 2);
        }),
      })
    );
    placaCela.position.set(6.95, 3.22, -1.0);
    placaCela.userData.dinamico = true;
    grupo.add(placaCela);
    obst.push(obstaculo(O, 6.9, -4.0, 4.2, 6.0));

    // Portal de saída
    const saida = criarAnelPortal(0x38bdf8, 0.5, 0.72);
    saida.grupo.position.set(0, 0, P / 2 - 1.0);
    saida.grupo.traverse(o => { o.userData.dinamico = true; });
    grupo.add(saida.grupo);
    this._aneisAnim.push({ ...saida, local: 'delegacia' });

    mesclarEstaticos(grupo);

    this.salas.delegacia = {
      id: 'delegacia',
      nome: 'Delegacia Central',
      O,
      L,
      P,
      H,
      grupo,
      luzes: [],
      entradaJogador: { x: O.x, z: O.z + P / 2 - 1.75, ry: Math.PI },
      saidaPortalLocal: { x: 0, z: P / 2 - 1.0 },
      portaExterna: DELEGACIA_PORTA,
      plataforma: {
        y: 0,
        teto: H,
        camDistMax: 3.6,
        minX: O.x - L / 2 + 0.55,
        maxX: O.x + L / 2 - 0.55,
        minZ: O.z - P / 2 + 0.55,
        maxZ: O.z + P / 2 - 0.55,
        interior: true,
        obst,
      },
    };
  }

  atualizarQuadroCrimes(casos = [], casoAtivoId = null) {
    if (!this._quadroCanvas || !this._quadroTex) return;
    const ctx = this._quadroCanvas.getContext('2d');
    const w = this._quadroCanvas.width;
    const h = this._quadroCanvas.height;

    // Fundo de cortiça + quadro escuro investigativo
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#1e293b';
    ctx.fillRect(18, 66, w - 36, h - 84);

    // Cabeçalho
    ctx.fillStyle = '#0284c7';
    ctx.fillRect(18, 16, w - 36, 44);
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 24px system-ui, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('📋 QUADRO DE INVESTIGAÇÕES · CASOS EM ABERTO', 34, 38);

    ctx.fillStyle = '#fde047';
    ctx.font = '800 18px system-ui, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText('Aperte [E] perto do quadro ou converse com a equipe', w - 34, 38);

    // Fios vermelhos conectando casos no quadro
    ctx.strokeStyle = 'rgba(239, 68, 68, 0.55)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(220, 120);
    ctx.lineTo(640, 145);
    ctx.lineTo(1060, 120);
    ctx.stroke();

    const cols = 3;
    const gap = 22;
    const cardW = (w - 36 * 2 - gap * (cols - 1)) / cols;
    const cardY = 86;
    const cardH = h - 110;

    casos.slice(0, 3).forEach((caso, i) => {
      const cx = 36 + i * (cardW + gap);
      const ativo = caso.id === casoAtivoId;
      const resolvido = !!caso.decisao;

      ctx.fillStyle = ativo ? '#0f2744' : '#0b1322';
      ctx.fillRect(cx, cardY, cardW, cardH);
      ctx.strokeStyle = ativo ? '#38bdf8' : (resolvido ? '#22c55e' : '#475569');
      ctx.lineWidth = ativo ? 5 : 2;
      ctx.strokeRect(cx, cardY, cardW, cardH);

      // Pino vermelho
      ctx.fillStyle = ativo ? '#facc15' : '#ef4444';
      ctx.beginPath();
      ctx.arc(cx + cardW / 2, cardY + 18, 9, 0, Math.PI * 2);
      ctx.fill();

      // Badge categoria / status
      ctx.fillStyle = resolvido ? '#166534' : '#7f1d1d';
      ctx.fillRect(cx + 16, cardY + 38, cardW - 32, 30);
      ctx.fillStyle = resolvido ? '#86efac' : '#fecaca';
      ctx.font = '900 15px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(resolvido ? '✅ PLANO DEFINIDO' : '🔴 EM ABERTO · DEBATENDO', cx + cardW / 2, cardY + 53);

      // Título
      ctx.fillStyle = '#f8fafc';
      ctx.font = '900 20px system-ui, sans-serif';
      ctx.textAlign = 'left';
      const titulo = caso.titulo || '';
      ctx.fillText(titulo.length > 30 ? titulo.slice(0, 29) + '…' : titulo, cx + 16, cardY + 96);

      ctx.fillStyle = '#7dd3fc';
      ctx.font = '700 15px system-ui, sans-serif';
      ctx.fillText(`Categoria: ${caso.categoria || 'Investigação'}`, cx + 16, cardY + 124);

      // Pistas
      ctx.fillStyle = '#cbd5e1';
      ctx.font = '600 15px system-ui, sans-serif';
      (caso.pistas || []).slice(0, 3).forEach((pista, pi) => {
        const py = cardY + 164 + pi * 42;
        const txt = `• ${pista}`;
        ctx.fillText(txt.length > 40 ? txt.slice(0, 39) + '…' : txt, cx + 16, py);
      });

      // Decisão ou chamada
      ctx.fillStyle = resolvido ? 'rgba(34, 197, 94, 0.16)' : 'rgba(250, 204, 21, 0.1)';
      ctx.fillRect(cx + 14, cardY + cardH - 96, cardW - 28, 78);
      ctx.fillStyle = resolvido ? '#86efac' : '#fde047';
      ctx.font = '800 15px system-ui, sans-serif';
      const rodape = resolvido ? `Plano: ${caso.decisao}` : 'Converse com Renato, Clara e Marcos para decidir o plano!';
      const linha1 = rodape.slice(0, 36);
      const linha2 = rodape.slice(36, 72);
      ctx.fillText(linha1, cx + 22, cardY + cardH - 66);
      if (linha2) ctx.fillText(linha2 + (rodape.length > 72 ? '…' : ''), cx + 22, cardY + cardH - 40);
    });

    this._quadroTex.needsUpdate = true;
  }

  // ====================================================================================================
  // 2) ESCOLA HRYZ (18 m × 14 m × 4 m · Lousa + Carteiras + 4 Professores)
  // ====================================================================================================
  _montarEscola() {
    const O = O_ESCOLA;
    const L = 18, P = 14, H = 4.0;
    const grupo = new THREE.Group();
    grupo.position.set(O.x, 0, O.z);
    grupo.visible = false;
    this.scene.add(grupo);

    const pisoTex = criarCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = '#b08968';
      c.fillRect(0, 0, w, h);
      for (let i = 0; i < 12; i++) {
        c.fillStyle = i % 2 ? '#a27b5c' : '#b7906f';
        c.fillRect(0, i * h / 12, w, h / 12 - 2);
      }
    });
    pisoTex.wrapS = pisoTex.wrapT = THREE.RepeatWrapping;
    pisoTex.repeat.set(4, 3);

    const pisoMat = new THREE.MeshLambertMaterial({ map: pisoTex });
    const paredeMat = new THREE.MeshLambertMaterial({ color: 0xfaf5e8 });
    const rodapeMat = new THREE.MeshLambertMaterial({ color: 0x0f766e });
    const tetoMat = new THREE.MeshLambertMaterial({ color: 0xf1f5f9 });
    const vidroMat = new THREE.MeshStandardMaterial({ color: 0x93c5fd, roughness: 0.08, transparent: true, opacity: 0.28 });
    const lampMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfffbeb, emissiveIntensity: 1.7 });
    const madeiraMat = new THREE.MeshLambertMaterial({ color: 0x7c4a26 });
    const metalMat = new THREE.MeshLambertMaterial({ color: 0x475569 });

    montarCascoSala(grupo, { L, P, H, pisoMat, paredeMat, rodapeMat, tetoMat, vidroMat, lampMat });

    const obst = [];

    // Faixa Sala 101 acima da lousa
    const faixaTex = criarCanvasTex(1280, 128, (c, w, h) => {
      c.fillStyle = '#1e3a8a';
      c.fillRect(0, 0, w, h);
      c.fillStyle = '#fef08a';
      c.font = '900 32px system-ui, sans-serif';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText('🏫 ESCOLA HRYZ · SALA 101 · FÍSICA · BIOLOGIA · HISTÓRIA · FILOSOFIA', w / 2, h / 2, w - 56);
    });
    const faixa = new THREE.Mesh(new THREE.PlaneGeometry(9.2, 0.68), new THREE.MeshBasicMaterial({ map: faixaTex }));
    faixa.position.set(0, 3.45, -P / 2 + 0.16);
    faixa.userData.dinamico = true;
    grupo.add(faixa);

    // Lousa Verde Dinâmica (atualiza conforme o tema de Física progride até o Mundo Quântico!)
    this._lousaCanvas = document.createElement('canvas');
    this._lousaCanvas.width = 1280;
    this._lousaCanvas.height = 440;
    this._lousaTex = new THREE.CanvasTexture(this._lousaCanvas);
    this._lousaTex.colorSpace = THREE.SRGBColorSpace;
    this._lousaTex.anisotropy = 4;
    this.atualizarLousaEscola();

    grupo.add(caixa(9.4, 2.24, 0.08, madeiraMat, 0, 2.0, -P / 2 + 0.16));
    const lousa = new THREE.Mesh(new THREE.PlaneGeometry(9.1, 2.02), new THREE.MeshBasicMaterial({ map: this._lousaTex }));
    lousa.position.set(0, 2.0, -P / 2 + 0.21);
    lousa.userData.dinamico = true;
    grupo.add(lousa);

    // Estantes nas paredes laterais
    for (const lx of [-8.4, 8.4]) {
      for (const lz of [-2.2, 1.8]) {
        grupo.add(caixa(0.55, 2.2, 1.8, madeiraMat, lx, 1.1, lz));
        obst.push(obstaculo(O, lx, lz, 0.7, 1.9));
      }
    }

    // Mesas dos alunos (2 fileiras espaçadas com corredores largos para chegar nos 4 professores)
    for (const lz of [0.6, 2.9]) {
      for (const lx of [-4.6, 0, 4.6]) {
        grupo.add(caixa(1.35, 0.06, 0.7, madeiraMat, lx, 0.74, lz));
        grupo.add(caixa(1.22, 0.72, 0.08, metalMat, lx, 0.36, lz - 0.25));
        grupo.add(caixa(0.52, 0.45, 0.48, madeiraMat, lx, 0.225, lz + 0.55));
        obst.push(obstaculo(O, lx, lz + 0.2, 1.45, 1.25));
      }
    }

    // Folha de Prova de Física 3D + Caneta Azul + Placa + Anel na carteira da frente esquerda (-4.6, 0.6)
    const folhaTex = criarCanvasTex(256, 320, (c, w, h) => {
      c.fillStyle = '#fcfaf2';
      c.fillRect(0, 0, w, h);
      c.strokeStyle = 'rgba(239,68,68,0.55)';
      c.lineWidth = 3;
      c.beginPath(); c.moveTo(32, 0); c.lineTo(32, h); c.stroke();
      c.strokeStyle = 'rgba(59,130,246,0.35)';
      c.lineWidth = 1.5;
      for (let y = 52; y < h - 14; y += 22) {
        c.beginPath(); c.moveTo(14, y); c.lineTo(w - 14, y); c.stroke();
      }
      c.fillStyle = '#1e3a8a';
      c.font = '900 18px system-ui, sans-serif';
      c.fillText('PROVA DE FÍSICA', 42, 30);
    });
    const folhaMat = new THREE.MeshLambertMaterial({ map: folhaTex });
    const folhaProva3D = caixa(0.42, 0.015, 0.54, folhaMat, -4.6, 0.78, 0.6);
    folhaProva3D.rotation.y = 0.08;
    grupo.add(folhaProva3D);

    const canetaAzul = cilindro(0.014, 0.012, 0.24, new THREE.MeshLambertMaterial({ color: 0x1d4ed8 }), -4.3, 0.79, 0.64, 8);
    canetaAzul.rotation.set(Math.PI / 2, 0.35, 0);
    grupo.add(canetaAzul);

    const placaProva = new THREE.Mesh(
      new THREE.PlaneGeometry(0.56, 0.16),
      new THREE.MeshBasicMaterial({
        map: criarCanvasTex(320, 88, (c, w, h) => {
          c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h);
          c.strokeStyle = '#facc15'; c.lineWidth = 5; c.strokeRect(3, 3, w - 6, h - 6);
          c.fillStyle = '#fef08a'; c.font = '900 26px system-ui, sans-serif';
          c.textAlign = 'center'; c.textBaseline = 'middle';
          c.fillText('📝 PROVA DE FÍSICA', w / 2, h / 2, w - 16);
        }),
      })
    );
    placaProva.position.set(-4.6, 0.92, 0.34);
    placaProva.rotation.x = -0.22;
    placaProva.userData.dinamico = true;
    grupo.add(placaProva);

    const anelProva = criarAnelPortal(0xf59e0b, 0.44, 0.62);
    anelProva.grupo.position.set(-4.6, 0, 1.55);
    anelProva.grupo.traverse(o => { o.userData.dinamico = true; });
    grupo.add(anelProva.grupo);
    this._aneisAnim.push({ ...anelProva, local: 'escola' });

    const saida = criarAnelPortal(0xfacc15, 0.5, 0.72);
    saida.grupo.position.set(0, 0, P / 2 - 1.0);
    saida.grupo.traverse(o => { o.userData.dinamico = true; });
    grupo.add(saida.grupo);
    this._aneisAnim.push({ ...saida, local: 'escola' });

    mesclarEstaticos(grupo);

    this.salas.escola = {
      id: 'escola',
      nome: 'Escola Hryz',
      O,
      L,
      P,
      H,
      grupo,
      luzes: [],
      entradaJogador: { x: O.x, z: O.z + P / 2 - 1.75, ry: Math.PI },
      saidaPortalLocal: { x: 0, z: P / 2 - 1.0 },
      portaExterna: ESCOLA_PORTA,
      plataforma: {
        y: 0,
        teto: H,
        camDistMax: 3.6,
        minX: O.x - L / 2 + 0.55,
        maxX: O.x + L / 2 - 0.55,
        minZ: O.z - P / 2 + 0.55,
        maxZ: O.z + P / 2 - 0.55,
        interior: true,
        obst,
      },
    };
  }

  atualizarLousaEscola(tema = null, progresso = null, materiasStatus = null) {
    if (tema) this._ultimoTemaLousa = tema;
    if (progresso) this._ultimoProgressoLousa = progresso;
    if (materiasStatus) this._materiasStatusLousa = { ...(this._materiasStatusLousa || {}), ...materiasStatus };
    if (!this._lousaCanvas || !this._lousaTex) return;

    const temaEf = tema || this._ultimoTemaLousa;
    const progEf = progresso || this._ultimoProgressoLousa;

    const c = this._lousaCanvas.getContext('2d');
    const w = this._lousaCanvas.width;
    const h = this._lousaCanvas.height;

    const nivel = temaEf?.nivel ?? 1;
    const titulo = temaEf?.titulo || 'Leis de Newton, Movimento e Energia';
    const dif = temaEf?.dificuldade || 'Fundamental';
    const formulas = temaEf?.formulasLousa || [
      '1ª Lei: ΣF = 0 (Inércia)',
      '2ª Lei: F = m · a',
      '3ª Lei: Ação e Reação',
      'Ec = ½mv² · Ep = mgh',
    ];
    const nota = temaEf && progEf?.notas?.[temaEf.id];
    const quantico = nivel === 3;

    // Fundo de lousa verde-escura
    c.fillStyle = quantico ? '#0e2f38' : '#114232';
    c.fillRect(0, 0, w, h);

    // Divisor entre área principal de Física (68%) e outras disciplinas (32%)
    const divX = 870;
    c.strokeStyle = 'rgba(255,255,255,0.24)';
    c.lineWidth = 3;
    c.beginPath(); c.moveTo(divX, 18); c.lineTo(divX, h - 18); c.stroke();

    // Cabeçalho Física Ativa
    c.fillStyle = quantico ? '#c4b5fd' : '#fef08a';
    c.font = '900 28px system-ui, sans-serif';
    c.textAlign = 'left';
    c.textBaseline = 'alphabetic';
    c.fillText(`FÍSICA · TEMA ${nivel}/3 (${dif.toUpperCase()})`, 30, 48, divX - 50);

    c.fillStyle = '#ffffff';
    c.font = '800 25px system-ui, sans-serif';
    c.fillText(titulo, 30, 86, divX - 50);

    // Fórmulas reais do tema atual
    c.fillStyle = '#e2f5ea';
    c.font = '700 22px monospace';
    formulas.slice(0, 4).forEach((f, idx) => {
      c.fillText(`• ${f}`, 32, 146 + idx * 46, 510);
    });

    // Diagrama em giz à direita da área de Física (x = 570..845)
    c.save();
    c.strokeStyle = quantico ? '#a78bfa' : '#fde047';
    c.lineWidth = 3;
    if (tema?.diagramaLousa === 'quantico') {
      // Ondas de probabilidade & dupla fenda
      c.strokeStyle = '#67e8f9';
      c.strokeRect(585, 130, 12, 55);
      c.strokeRect(585, 210, 12, 55);
      for (let r = 24; r <= 120; r += 26) {
        c.beginPath(); c.arc(597, 198, r, -0.75, 0.75); c.stroke();
        c.beginPath(); c.arc(597, 275, r, -0.75, 0.75); c.stroke();
      }
      c.fillStyle = '#e9d5ff';
      c.font = '700 18px system-ui, sans-serif';
      c.fillText('Dupla Fenda |ψ|²', 640, 325);
    } else if (tema?.diagramaLousa === 'ondas') {
      // Onda senoidal λ + f
      c.strokeStyle = '#38bdf8';
      c.beginPath();
      for (let dx = 0; dx <= 240; dx += 6) {
        const py = 215 + Math.sin(dx * 0.08) * 46;
        if (dx === 0) c.moveTo(585 + dx, py);
        else c.lineTo(585 + dx, py);
      }
      c.stroke();
      c.fillStyle = '#bae6fd';
      c.font = '700 18px system-ui, sans-serif';
      c.fillText('Ondas v = λ·f & Luz c', 600, 310);
    } else {
      // Bloco com vetor força F ->
      c.strokeStyle = '#fde047';
      c.strokeRect(615, 195, 92, 68);
      c.strokeStyle = '#4ade80';
      c.beginPath(); c.moveTo(712, 229); c.lineTo(810, 229); c.lineTo(790, 216); c.moveTo(810, 229); c.lineTo(790, 242); c.stroke();
      c.fillStyle = '#bbf7d0';
      c.font = '800 20px monospace';
      c.fillText('m = 5kg', 625, 236);
      c.fillText('F = m·a →', 690, 182);
    }
    c.restore();

    // Rodapé de status na lousa
    c.fillStyle = nota !== undefined && nota >= 6.0 ? '#4ade80' : '#fde047';
    c.font = '800 21px system-ui, sans-serif';
    const rodape = nota !== undefined && nota >= 6.0
      ? `✅ Tema ${nivel} aprovado (Nota ${nota.toFixed(1)}/10) — escolha o próximo tema!`
      : '🎓 Reforço aberto com Prof. Henrique · 📝 Folha da Prova na carteira (aperte E)';
    c.fillText(rodape, 30, h - 34, divX - 50);

    // Coluna direita: Biologia, História, Filosofia
    const stM = this._materiasStatusLousa || {};
    const dirX = divX + 24;
    c.fillStyle = '#4ade80'; c.font = '800 22px system-ui'; c.fillText(`BIOLOGIA${stM.biologia ? ' ✅' : ''}`, dirX, 54);
    c.fillStyle = '#e2f5ea'; c.font = '600 18px monospace'; c.fillText('DNA: A-T / C-G · ATP', dirX, 92, w - dirX - 20);

    c.fillStyle = '#fb923c'; c.font = '800 22px system-ui'; c.fillText(`HISTÓRIA${stM.historia ? ' ✅' : ''}`, dirX, 174);
    c.fillStyle = '#e2f5ea'; c.font = '600 18px monospace'; c.fillText('Civilizações · Memória', dirX, 212, w - dirX - 20);

    c.fillStyle = '#f472b6'; c.font = '800 22px system-ui'; c.fillText(`FILOSOFIA${stM.filosofia ? ' ✅' : ''}`, dirX, 294);
    c.fillStyle = '#e2f5ea'; c.font = '600 18px monospace'; c.fillText('"Conhece-te a ti mesmo"', dirX, 332, w - dirX - 20);

    this._lousaTex.needsUpdate = true;
  }

  // ====================================================================================================
  // 3) HOSPITAL HRYZ (14 m × 12 m × 3.8 m · Recepção, Maca, Monitor ECG & Consultório)
  // ====================================================================================================
  _montarHospital() {
    const O = O_HOSPITAL;
    const L = 14, P = 12, H = 3.8;
    const grupo = new THREE.Group();
    grupo.position.set(O.x, 0, O.z);
    grupo.visible = false;
    this.scene.add(grupo);

    const pisoTex = criarCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = '#e2e8f0';
      c.fillRect(0, 0, w, h);
      for (let y = 0; y < 8; y++) {
        for (let x = 0; x < 8; x++) {
          c.fillStyle = (x + y) % 2 ? '#f8fafc' : '#e2e8f0';
          c.fillRect(x * w / 8 + 2, y * h / 8 + 2, w / 8 - 4, h / 8 - 4);
        }
      }
    });
    pisoTex.wrapS = pisoTex.wrapT = THREE.RepeatWrapping;
    pisoTex.repeat.set(3, 3);

    const pisoMat = new THREE.MeshLambertMaterial({ map: pisoTex });
    const paredeMat = new THREE.MeshLambertMaterial({ color: 0xf8fafc });
    const rodapeMat = new THREE.MeshLambertMaterial({ color: 0x0d9488 });
    const tetoMat = new THREE.MeshLambertMaterial({ color: 0xf1f5f9 });
    const vidroMat = new THREE.MeshStandardMaterial({ color: 0xa5f3fc, roughness: 0.08, transparent: true, opacity: 0.28 });
    const lampMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xe0f2fe, emissiveIntensity: 1.8 });
    const brancoMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
    const azulMedMat = new THREE.MeshLambertMaterial({ color: 0x0284c7 });
    const metalMat = new THREE.MeshLambertMaterial({ color: 0x94a3b8 });

    montarCascoSala(grupo, { L, P, H, pisoMat, paredeMat, rodapeMat, tetoMat, vidroMat, lampMat });

    const obst = [];

    // Letreiro Pronto-Atendimento
    const banner = new THREE.Mesh(
      new THREE.PlaneGeometry(6.8, 0.78),
      new THREE.MeshBasicMaterial({
        map: criarCanvasTex(1024, 128, (c, w, h) => {
          c.fillStyle = '#0f766e'; c.fillRect(0, 0, w, h);
          c.fillStyle = '#ffffff'; c.font = '900 34px system-ui'; c.textAlign = 'center'; c.textBaseline = 'middle';
          c.fillText('🏥 HOSPITAL HRYZ · PRONTO-ATENDIMENTO', w / 2, h / 2, w - 56);
        }),
      })
    );
    banner.position.set(0, 3.18, -P / 2 + 0.16);
    banner.userData.dinamico = true;
    grupo.add(banner);

    // Cruz vermelha na parede norte (ao lado esquerdo do médico para destacar bem)
    const cruzMat = new THREE.MeshStandardMaterial({ color: 0xdc2626, emissive: 0x991b1b, emissiveIntensity: 0.35 });
    grupo.add(caixa(0.9, 0.25, 0.06, cruzMat, -2.8, 2.15, -P / 2 + 0.16));
    grupo.add(caixa(0.25, 0.9, 0.06, cruzMat, -2.8, 2.15, -P / 2 + 0.16));

    // Balcão de recepção esquerda
    grupo.add(caixa(2.8, 1.0, 0.85, brancoMat, -4.0, 0.5, 1.2));
    obst.push(obstaculo(O, -4.0, 1.2, 2.95, 0.95));

    // Maca / leito de atendimento direita
    grupo.add(caixa(1.15, 0.5, 2.2, metalMat, 3.8, 0.25, -2.2));
    grupo.add(caixa(1.1, 0.2, 2.1, azulMedMat, 3.8, 0.6, -2.2));
    obst.push(obstaculo(O, 3.8, -2.2, 1.3, 2.35));

    // Monitor ECG ao vivo
    const ecgC = document.createElement('canvas');
    ecgC.width = 512;
    ecgC.height = 320;
    this._ecgCanvas = ecgC;
    this._ecgTex = new THREE.CanvasTexture(ecgC);
    this._ecgTex.colorSpace = THREE.SRGBColorSpace;
    this._ecgTex.anisotropy = 4;

    const ecgMesh = new THREE.Mesh(
      new THREE.PlaneGeometry(1.15, 0.72),
      new THREE.MeshBasicMaterial({ map: this._ecgTex })
    );
    ecgMesh.position.set(3.8, 1.78, -P / 2 + 0.18);
    ecgMesh.userData.dinamico = true;
    grupo.add(ecgMesh);
    this.atualizarMonitorHospital();

    // Portal discreto ao lado da maca para abrir prontuário e check-up
    const anelMaca = criarAnelPortal(0x14b8a6, 0.42, 0.58);
    anelMaca.grupo.position.set(2.4, 0, -1.6);
    anelMaca.grupo.traverse(o => { o.userData.dinamico = true; });
    grupo.add(anelMaca.grupo);
    this._aneisAnim.push({ ...anelMaca, local: 'hospital' });

    const saida = criarAnelPortal(0x10b981, 0.5, 0.72);
    saida.grupo.position.set(0, 0, P / 2 - 1.0);
    saida.grupo.traverse(o => { o.userData.dinamico = true; });
    grupo.add(saida.grupo);
    this._aneisAnim.push({ ...saida, local: 'hospital' });

    mesclarEstaticos(grupo);

    this.salas.hospital = {
      id: 'hospital',
      nome: 'Hospital Hryz',
      O,
      L,
      P,
      H,
      grupo,
      luzes: [],
      entradaJogador: { x: O.x, z: O.z + P / 2 - 1.7, ry: Math.PI },
      saidaPortalLocal: { x: 0, z: P / 2 - 1.0 },
      portaExterna: HOSPITAL_PORTA,
      plataforma: {
        y: 0,
        teto: H,
        camDistMax: 3.4,
        minX: O.x - L / 2 + 0.55,
        maxX: O.x + L / 2 - 0.55,
        minZ: O.z - P / 2 + 0.55,
        maxZ: O.z + P / 2 - 0.55,
        interior: true,
        obst,
      },
    };
  }

  atualizarMonitorHospital(caso = null, est = null) {
    if (!this._ecgCanvas || !this._ecgTex) return;
    const c = this._ecgCanvas.getContext('2d');
    const w = this._ecgCanvas.width;
    const h = this._ecgCanvas.height;

    const resolvido = !!(caso && est?.resolvidos?.[caso.id]);
    const sig = caso ? (resolvido ? caso.sinaisEstavel : caso.sinaisCriticos) : { bpm: 74, spo2: 99, pa: '120/80', detalhe: 'Prontuário Ativo' };
    const corOnda = resolvido || !caso ? '#22c55e' : '#f87171';

    c.fillStyle = '#020617';
    c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(56, 189, 248, 0.16)';
    c.lineWidth = 1;
    for (let gx = 0; gx < w; gx += 32) { c.beginPath(); c.moveTo(gx, 0); c.lineTo(gx, h); c.stroke(); }
    for (let gy = 0; gy < h; gy += 32) { c.beginPath(); c.moveTo(0, gy); c.lineTo(w, gy); c.stroke(); }

    c.fillStyle = '#0f172a';
    c.fillRect(0, 0, w, 46);
    c.fillStyle = '#5eead4';
    c.font = '900 20px system-ui, sans-serif';
    c.fillText('MONITOR ECG · HOSPITAL HRYZ', 16, 29);

    c.fillStyle = resolvido || !caso ? '#4ade80' : '#facc15';
    c.font = '800 18px monospace';
    c.textAlign = 'right';
    c.fillText(resolvido ? '✅ ESTÁVEL' : (caso ? '⚠️ URGÊNCIA' : 'ONLINE'), w - 14, 29);
    c.textAlign = 'left';

    c.fillStyle = corOnda;
    c.font = '900 32px monospace';
    c.fillText(`${sig.bpm} BPM   SpO₂ ${sig.spo2}%   PA ${sig.pa}`, 18, 92);

    // Traçado ECG
    c.strokeStyle = corOnda;
    c.lineWidth = 4;
    c.beginPath();
    const base = 178;
    const amp = resolvido || !caso ? 42 : 66;
    const ciclos = resolvido || !caso ? 3 : 5;
    const step = (w - 32) / ciclos;
    c.moveTo(16, base);
    for (let i = 0; i < ciclos; i++) {
      const x0 = 16 + i * step;
      c.lineTo(x0 + step * 0.25, base);
      c.lineTo(x0 + step * 0.34, base - amp * 0.28);
      c.lineTo(x0 + step * 0.42, base + amp * 0.25);
      c.lineTo(x0 + step * 0.50, base - amp);
      c.lineTo(x0 + step * 0.58, base + amp * 0.45);
      c.lineTo(x0 + step * 0.68, base);
      c.lineTo(x0 + step, base);
    }
    c.stroke();

    c.fillStyle = '#cbd5e1';
    c.font = '700 18px system-ui, sans-serif';
    c.fillText(caso ? `Paciente: ${caso.paciente} — ${sig.detalhe}` : 'Prontuário de Emergência & Check-up (aperte E na maca)', 18, 286, w - 36);

    this._ecgTex.needsUpdate = true;
  }

  // ====================================================================================================
  // Portais e Letreiros Externos na Cidade
  // ====================================================================================================
  _montarPortaisExternos() {
    this.grupoExternos = new THREE.Group();
    this.grupoExternos.name = 'PortaisInterioresExternos';
    this.scene.add(this.grupoExternos);
    this._itensExternos = [];

    const portais = [
      { id: 'delegacia', porta: DELEGACIA_PORTA, cor: 0x38bdf8 },
      { id: 'escola',    porta: ESCOLA_PORTA,    cor: 0xfacc15 },
      { id: 'hospital',  porta: HOSPITAL_PORTA,  cor: 0x10b981 },
    ];
    for (const p of portais) {
      const anel = criarAnelPortal(p.cor, 0.58, 0.82);
      anel.grupo.position.set(p.porta.x, 0.16, p.porta.z);
      anel.grupo.traverse(o => { o.userData.dinamico = true; });
      this.grupoExternos.add(anel.grupo);
      this._aneisAnim.push({ ...anel, local: 'cidade' });
      this._itensExternos.push({ g: anel.grupo, x: p.porta.x, z: p.porta.z, r: 1.6, isAnel: true });
    }

    // Letreiro luminoso "ESCOLA HRYZ" na fachada do prédio em (168, 180) voltado para Avenida Hryz (-Z)
    const placaEscola = new THREE.Mesh(
      new THREE.PlaneGeometry(6.4, 1.1),
      new THREE.MeshBasicMaterial({
        map: criarCanvasTex(1024, 180, (c, w, h) => {
          c.fillStyle = '#0f172a';
          c.fillRect(0, 0, w, h);
          c.strokeStyle = '#facc15';
          c.lineWidth = 10;
          c.strokeRect(5, 5, w - 10, h - 10);
          c.fillStyle = '#facc15';
          c.font = '900 78px system-ui, sans-serif';
          c.textAlign = 'center';
          c.textBaseline = 'middle';
          c.fillText('🏫 ESCOLA HRYZ', w / 2, h / 2 + 2);
        }),
      })
    );
    placaEscola.position.set(ESCOLA_PORTA.x, 4.7, 174.42);
    placaEscola.rotation.y = Math.PI;
    placaEscola.userData.dinamico = true;
    this.grupoExternos.add(placaEscola);
    this._itensExternos.push({ g: placaEscola, x: ESCOLA_PORTA.x, z: 174.42, r: 4.5, isAnel: false });
  }

  definirExternosVisiveis(v) {
    if (this.grupoExternos) this.grupoExternos.visible = !!v;
  }

  cullarExternos(vis, cx, cz, viewDist = 180) {
    if (!this.grupoExternos || !this.grupoExternos.visible || !this._itensExternos) return;
    const dMax = Math.min(viewDist, 140);
    const dMax2 = dMax * dMax;
    for (let i = 0; i < this._itensExternos.length; i++) {
      const it = this._itensExternos[i];
      it.g.visible = vis ? vis.esferaVisivel(it.x, 1.8, it.z, it.r, dMax2, cx, cz, 2) : true;
    }
  }

  // ====================================================================================================
  // Interação [E] & Transição
  // ====================================================================================================
  interacao() {
    if (this.jogo.noVeiculo()) return null;
    const j = this.jogo.jogador();

    if (this.localAtual !== 'cidade') {
      const sala = this.salas[this.localAtual];
      if (!sala) return null;
      const sx = sala.O.x + sala.saidaPortalLocal.x;
      const sz = sala.O.z + sala.saidaPortalLocal.z;
      if (Math.hypot(j.x - sx, j.z - sz) < 1.55) {
        return { texto: `[E] Sair: ${sala.nome}`, fazer: () => this.sair() };
      }
      if (this.localAtual === 'delegacia') {
        const bx = sala.O.x;
        const bz = sala.O.z - sala.P / 2 + 1.4;
        if (Math.hypot(j.x - bx, j.z - bz) < 2.6) {
          return { texto: '[E] 📋 Abrir Painel de Casos da Delegacia', fazer: () => this.jogo.abrirQuadroCasos?.() };
        }
      }
      if (this.localAtual === 'escola') {
        const cx = sala.O.x - 4.6;
        const cz = sala.O.z + 1.25;
        if (Math.hypot(j.x - cx, j.z - cz) < 2.15) {
          return { texto: '[E] 📝 Escrever na Folha da Prova de Física', fazer: () => this.jogo.abrirProvaFisica?.() };
        }
        const hx = sala.O.x - 4.2;
        const hz = sala.O.z - 3.2;
        if (Math.hypot(j.x - hx, j.z - hz) < 2.8) {
          return { texto: '[E] 🎓 Aula de Reforço com Prof. Henrique', fazer: () => this.jogo.iniciarReforcoFisica?.() };
        }
        if (Math.hypot(j.x - (sala.O.x - 1.8), j.z - (sala.O.z - 3.9)) < 2.35) {
          return { texto: '[E] 🧬 Desafio & Debate de Biologia (Profa. Beatriz)', fazer: () => this.jogo.abrirMateriaEscola?.('biologia') };
        }
        if (Math.hypot(j.x - (sala.O.x + 1.8), j.z - (sala.O.z - 3.9)) < 2.35) {
          return { texto: '[E] 🏛️ Desafio & Debate de História (Prof. Eduardo)', fazer: () => this.jogo.abrirMateriaEscola?.('historia') };
        }
        if (Math.hypot(j.x - (sala.O.x + 5.2), j.z - (sala.O.z - 3.6)) < 2.35) {
          return { texto: '[E] 🦉 Desafio & Debate de Filosofia (Profa. Sofia)', fazer: () => this.jogo.abrirMateriaEscola?.('filosofia') };
        }
      }
      if (this.localAtual === 'hospital') {
        if (Math.hypot(j.x - (sala.O.x + 2.4), j.z - (sala.O.z - 1.6)) < 2.3) {
          return { texto: '[E] 🏥 Prontuário de Emergência & Check-up', fazer: () => this.jogo.abrirPlantaoHospital?.() };
        }
        if (Math.hypot(j.x - (sala.O.x + 0.2), j.z - (sala.O.z - 2.2)) < 2.5) {
          return { texto: '[E] 🩺 Consultar Dr. Gabriel', fazer: () => this.jogo.iniciarConsultaHospital?.() };
        }
      }
      return null;
    }

    if (Math.hypot(j.x - DELEGACIA_PORTA.x, j.z - DELEGACIA_PORTA.z) < 2.35) {
      return { texto: '[E] 👮 Entrar na Delegacia Central', fazer: () => this.entrar('delegacia') };
    }
    if (Math.hypot(j.x - ESCOLA_PORTA.x, j.z - ESCOLA_PORTA.z) < 2.35) {
      return { texto: '[E] 🏫 Entrar na Escola Hryz', fazer: () => this.entrar('escola') };
    }
    if (Math.hypot(j.x - HOSPITAL_PORTA.x, j.z - HOSPITAL_PORTA.z) < 2.45) {
      return { texto: '[E] 🏥 Entrar no Hospital Hryz', fazer: () => this.entrar('hospital') };
    }
    return null;
  }

  async entrar(id) {
    const sala = this.salas[id];
    if (!sala) return;
    await this.jogo.garantirCompleto?.();
    this.sairForcado(false);
    this.localAtual = id;
    sala.grupo.visible = true;
    for (const l of sala.luzes) l.visible = true;
    this.definirExternosVisiveis(false);
    this.jogo.entrar(sala.entradaJogador, sala.plataforma, id);
  }

  sair() {
    const sala = this.salas[this.localAtual];
    if (!sala) return;
    const p = sala.portaExterna;
    this.sairForcado(false);
    this.jogo.sair({ x: p.saidaX, z: p.saidaZ, ry: p.saidaRy });
  }

  sairForcado(avisarJogo = true) {
    for (const s of Object.values(this.salas)) {
      s.grupo.visible = false;
      for (const l of s.luzes) l.visible = false;
    }
    this.localAtual = 'cidade';
    this.definirExternosVisiveis(true);
    if (avisarJogo) this.jogo.aoMudarLocal?.('cidade');
  }

  atualizar(dt, t) {
    const loc = this.localAtual;
    for (let i = 0; i < this._aneisAnim.length; i++) {
      const a = this._aneisAnim[i];
      if (a.local && a.local !== loc) continue;
      if (!a.grupo.visible) continue;
      a.anel.rotation.z += dt * 1.1;
      a.centro.material.opacity = 0.14 + 0.08 * Math.sin(t * 2.8 + i);
    }
  }

  desenharMinimapa(ctx, toMM, W, H) {
    const pts = [
      { x: DELEGACIA_PORTA.x, z: DELEGACIA_PORTA.z, cor: '#38bdf8', txt: 'P' },
      { x: ESCOLA_PORTA.x,    z: ESCOLA_PORTA.z,    cor: '#facc15', txt: 'E' },
      { x: HOSPITAL_PORTA.x,  z: HOSPITAL_PORTA.z,  cor: '#10b981', txt: '+' },
    ];
    for (const p of pts) {
      const [mx, my] = toMM(p.x, p.z);
      if (mx < -12 || my < -12 || mx > W + 12 || my > H + 12) continue;
      ctx.fillStyle = p.cor;
      ctx.beginPath();
      ctx.arc(mx, my, 6.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = 'rgba(11,18,32,0.85)';
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.fillStyle = '#0b1220';
      ctx.font = '900 8px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(p.txt, mx, my + 0.5);
    }
  }
}
