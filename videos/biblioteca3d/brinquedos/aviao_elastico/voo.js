// Simulação do voo de um aviãozinho de brinquedo movido a cordão torcido (matemática pura: roda no Node e no navegador).
// Massa pontual com sustentação/arrasto, arfagem de 2ª ordem (dá o "sobe-e-desce" do planador), motor cuja força cai com as voltas
// que restam, contato com o chão e deslize. Resultado pré-calculado em passos fixos: o vídeo só lê (função do tempo).
// Eixos: x = frente (direção do voo), y = para cima, z = lado. Unidades SI.
export const G = 9.81, RHO = 1.2;
export const Y_CHAO = 0.085, TH_REPOUSO = -0.2;               // altura do centro do avião quando a ponta da hélice toca o chão; cabeceio de repouso (nariz baixo)
export const AVIAO = { massa: 0.010, area: 0.0306, cl0: 0.30, clA: 4.0, clMax: 1.45, cd0: 0.070, k: 0.10, vTrim: 2.8, arf: { kA: 70, kC: 0.55 } };

/** Roda um voo. `voltas` = voltas de torção no cordão ao soltar. Devolve amostras a `dt` e o resumo. */
export function voar({ voltas, v0 = 3.0, y0 = 1.35, gama0 = 0.03, empuxo0 = 0.030, dt = 1 / 240, tMax = 40, curva = 0.012 } = {}) {
  const A = AVIAO, m = A.massa, W = m * G, S = A.area;
  const alfaTrim = ((W / (0.5 * RHO * A.vTrim ** 2 * S)) - A.cl0) / A.clA;
  const cl = a => a < 0.3 ? A.cl0 + A.clA * a : Math.max(0.35, A.cl0 + A.clA * 0.3 - 7 * (a - 0.3));
  let x = 0, y = y0, z = 0, vx = v0 * Math.cos(gama0), vy = v0 * Math.sin(gama0), th = gama0 + alfaTrim, w = 0, n = voltas, ang = 0, rps = 0, chao = false, tChao = null, xChao = null, psi = 0;
  const out = []; let t = 0;
  const rpsDe = nn => nn <= 0 ? 0 : 8 + 20 * Math.pow(Math.min(1, nn / voltas), 0.7);
  while (t < tMax) {
    rps = chao ? 0 : rpsDe(n);
    out.push({ t, x, y, z, th, rps, ang, n: Math.max(0, n), chao, psi, gama: Math.atan2(vy, vx) });
    if (chao && vx < 0.01) { for (let k = 0; k < 120; k++) { t += dt; out.push({ ...out[out.length - 1], t }); } break; }
    const V = Math.hypot(vx, vy), gama = Math.atan2(vy, vx);
    if (!chao) {
      const alfa = th - gama, q = 0.5 * RHO * V * V, CL = cl(alfa);
      const L = q * S * CL, D = q * S * (A.cd0 + A.k * CL * CL);
      const frac = voltas > 0 ? Math.max(0, n) / voltas : 0;
      const T = n > 0 ? empuxo0 * (0.12 + 0.88 * Math.pow(frac, 0.8)) * Math.min(1, n / 4) : 0;       // a força cai com as voltas e some devagar no fim
      const ax = (T * Math.cos(th) - D * Math.cos(gama) - L * Math.sin(gama)) / m;
      const ay = (T * Math.sin(th) - D * Math.sin(gama) + L * Math.cos(gama)) / m - G;
      vx += ax * dt; vy += ay * dt;
      // arfagem: volta para o ângulo de ataque de equilíbrio, amortecida; a velocidade baixa deixa o nariz cair
      const acc = -A.arf.kA * (alfa - alfaTrim - 0.4 * (A.vTrim - V) * 0.05) - A.arf.kC * 2 * Math.sqrt(A.arf.kA) * w * 0.35;
      w += acc * dt; th += w * dt;
      n -= rps * dt; ang += rps * 2 * Math.PI * dt;
      psi += curva * dt;                                                // leve curva (o torque da hélice inclina o avião)
      x += vx * Math.cos(psi) * dt; z += vx * Math.sin(psi) * dt; y += vy * dt;
      if (y <= Y_CHAO) { chao = true; tChao = t; xChao = x; y = Y_CHAO; vy = 0; }
    } else {
      const a = Math.min(vx / dt, 2.8), f = vx > 0 ? 1 - a * dt / vx : 0;
      vx *= f; vy = 0; th += (TH_REPOUSO - th) * 0.08; w = 0; x += vx * Math.cos(psi) * dt; z += vx * Math.sin(psi) * dt;
    }
    t += dt;
  }
  const fimMotor = out.find(s => s.n <= 0)?.t ?? null;
  return { dt, amostras: out, tChao, xChao, fimMotor, distancia: out[out.length - 1].x, alfaTrim };
}

/** estado interpolado no tempo `s` (s em segundos desde a soltura) */
export function estadoEm(voo, s) {
  const a = voo.amostras, i = Math.min(a.length - 2, Math.max(0, Math.floor(s / voo.dt))), f = Math.min(1, Math.max(0, s / voo.dt - i));
  const p = a[i], q = a[i + 1], L = k => p[k] + (q[k] - p[k]) * f;
  return { x: L('x'), y: L('y'), z: L('z'), th: L('th'), psi: L('psi'), rps: L('rps'), ang: L('ang'), n: L('n'), gama: L('gama'), chao: p.chao };
}
