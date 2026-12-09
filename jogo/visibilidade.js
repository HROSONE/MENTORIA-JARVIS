// Sistema de Visibilidade em 4 Camadas (Frustum + Distância + Tamanho em Tela + Oclusão 2.5D Conservadora)
// Zero alocações por quadro no loop principal: reutiliza buffers e vetores pré-alocados.
import * as THREE from 'three';

function _recortarIntervalo(a, b, lim, uMin, uMax) {
  const da = a - lim;
  const db = b - lim;
  if (da >= 0 && db >= 0) return [uMin, uMax];
  if (da < 0 && db < 0) return [1, 0];
  const t = da / (a - b);
  if (da < 0) return [Math.max(uMin, t), uMax];
  return [uMin, Math.min(uMax, t)];
}

export class SistemaVisibilidade {
  constructor({ larg = 64, alt = 24 } = {}) {
    this.larg = larg;
    this.alt = alt;
    this.zBuf = new Float32Array(larg * alt);
    this.frustum = new THREE.Frustum();
    this._projScreen = new THREE.Matrix4();
    this._sph = new THREE.Sphere();
    this._box = new THREE.Box3();
    this.oclusaoAtiva = false;
    this.cx = 0;
    this.cy = 0;
    this.cz = 0;
    this._near = 0.4;
    this._focalPx = 600;
    this._pxScaleX = 20;
    this._pxScaleY = 30;

    // Pool pré-alocado para seleção dos N oclusores mais próximos
    this._poolOcl = [];
    for (let i = 0; i < 64; i++) this._poolOcl.push({ ocl: null, d2: 0 });
    this._poolCount = 0;

    this.stats = {
      frustumCulled: 0,
      occlusionCulled: 0,
      sizeCulled: 0,
      visiveis: 0,
      oclusoresUsados: 0,
      tempoMs: 0,
    };
  }

  atualizar(camera, oclusores = null, opc = {}) {
    const t0 = performance.now();
    const {
      ativoOclusao = true,
      maxDistOclusor = 120,
      maxOclusores = 24,
      viewportW = typeof innerWidth !== 'undefined' ? innerWidth : 1280,
      viewportH = typeof innerHeight !== 'undefined' ? innerHeight : 720,
    } = opc;

    camera.updateMatrixWorld();
    this._projScreen.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    this.frustum.setFromProjectionMatrix(this._projScreen);

    this._near = camera.near || 0.4;
    const fovRad = THREE.MathUtils.degToRad(camera.fov || 56);
    this._focalPx = (viewportH * 0.5) / Math.tan(fovRad * 0.5);
    this._pxScaleX = viewportW / this.larg;
    this._pxScaleY = viewportH / this.alt;

    const st = this.stats;
    st.frustumCulled = 0;
    st.occlusionCulled = 0;
    st.sizeCulled = 0;
    st.visiveis = 0;
    st.oclusoresUsados = 0;

    const camX = camera.position.x;
    const camY = camera.position.y;
    const camZ = camera.position.z;
    this.cx = camX;
    this.cy = camY;
    this.cz = camZ;

    if (!ativoOclusao || !oclusores?.length || !camera.isPerspectiveCamera || camY >= 26) {
      this.oclusaoAtiva = false;
      st.tempoMs = +(performance.now() - t0).toFixed(3);
      return;
    }

    const W = this.larg;
    const H = this.alt;
    this.zBuf.fill(1e9);

    const maxD2 = maxDistOclusor * maxDistOclusor;
    let cnt = 0;
    const pool = this._poolOcl;
    const fr = this.frustum;
    const bx = this._box;

    for (let i = 0; i < oclusores.length; i++) {
      const b = oclusores[i];
      if (b.maxY <= camY - 1.5) continue;
      // Câmera dentro do próprio edifício não deve ocluir
      if (camX >= b.minX - 0.5 && camX <= b.maxX + 0.5 && camZ >= b.minZ - 0.5 && camZ <= b.maxZ + 0.5) continue;
      const dx = camX < b.minX ? b.minX - camX : (camX > b.maxX ? camX - b.maxX : 0);
      const dz = camZ < b.minZ ? b.minZ - camZ : (camZ > b.maxZ ? camZ - b.maxZ : 0);
      const d2 = dx * dx + dz * dz;
      if (d2 > maxD2) continue;

      bx.min.set(b.minX, 0, b.minZ);
      bx.max.set(b.maxX, b.maxY, b.maxZ);
      if (!fr.intersectsBox(bx)) continue;

      if (cnt < pool.length) {
        pool[cnt].ocl = b;
        pool[cnt].d2 = d2;
        cnt++;
      } else {
        // Substitui o mais distante se este for mais perto
        let farIdx = 0;
        let farD2 = pool[0].d2;
        for (let k = 1; k < cnt; k++) {
          if (pool[k].d2 > farD2) { farD2 = pool[k].d2; farIdx = k; }
        }
        if (d2 < farD2) { pool[farIdx].ocl = b; pool[farIdx].d2 = d2; }
      }
    }

    if (cnt === 0) {
      this.oclusaoAtiva = false;
      st.tempoMs = +(performance.now() - t0).toFixed(3);
      return;
    }

    // Insertion sort parcial por distância crescente (cnt <= 64)
    for (let i = 1; i < cnt; i++) {
      const curO = pool[i].ocl;
      const curD = pool[i].d2;
      let j = i - 1;
      while (j >= 0 && pool[j].d2 > curD) {
        pool[j + 1].ocl = pool[j].ocl;
        pool[j + 1].d2 = pool[j].d2;
        j--;
      }
      pool[j + 1].ocl = curO;
      pool[j + 1].d2 = curD;
    }

    const limite = Math.min(cnt, maxOclusores);
    const zClip = this._near + 0.25;
    const me = this._projScreen.elements;
    let usados = 0;

    for (let i = 0; i < limite; i++) {
      const b = pool[i].ocl;
      let u = 0;
      if (camX < b.minX) u += this._rasterParede(me, W, H, zClip, b.minX, b.minZ, b.minX, b.maxZ, b.maxY);
      else if (camX > b.maxX) u += this._rasterParede(me, W, H, zClip, b.maxX, b.minZ, b.maxX, b.maxZ, b.maxY);
      if (camZ < b.minZ) u += this._rasterParede(me, W, H, zClip, b.minX, b.minZ, b.maxX, b.minZ, b.maxY);
      else if (camZ > b.maxZ) u += this._rasterParede(me, W, H, zClip, b.minX, b.maxZ, b.maxX, b.maxZ, b.maxY);
      if (u > 0) usados++;
    }

    st.oclusoresUsados = usados;
    this.oclusaoAtiva = usados > 0;
    st.tempoMs = +(performance.now() - t0).toFixed(3);
  }

  _rasterParede(me, W, H, zClip, ax, az, bx, bz, topY) {
    const cwB0 = me[3] * ax + me[11] * az + me[15];
    const cwB1 = me[3] * bx + me[11] * bz + me[15];
    const cwT0 = me[3] * ax + me[7] * topY + me[11] * az + me[15];
    const cwT1 = me[3] * bx + me[7] * topY + me[11] * bz + me[15];

    let u0 = 0, u1 = 1;
    [u0, u1] = _recortarIntervalo(cwB0, cwB1, zClip, u0, u1);
    if (u0 >= u1) return 0;
    [u0, u1] = _recortarIntervalo(cwT0, cwT1, zClip, u0, u1);
    if (u0 >= u1) return 0;

    const x0 = ax + (bx - ax) * u0, z0 = az + (bz - az) * u0;
    const x1 = ax + (bx - ax) * u1, z1 = az + (bz - az) * u1;

    // 4 cantos recortados em espaço de tela [0..W, 0..H]
    const wBL = cwB0 + (cwB1 - cwB0) * u0;
    const wBR = cwB0 + (cwB1 - cwB0) * u1;
    const wTL = cwT0 + (cwT1 - cwT0) * u0;
    const wTR = cwT0 + (cwT1 - cwT0) * u1;

    let gxBL = ((me[0] * x0 + me[8] * z0 + me[12]) / wBL * 0.5 + 0.5) * W;
    let gxBR = ((me[0] * x1 + me[8] * z1 + me[12]) / wBR * 0.5 + 0.5) * W;
    let gxTL = ((me[0] * x0 + me[4] * topY + me[8] * z0 + me[12]) / wTL * 0.5 + 0.5) * W;
    let gxTR = ((me[0] * x1 + me[4] * topY + me[8] * z1 + me[12]) / wTR * 0.5 + 0.5) * W;

    let gyBL = ((me[1] * x0 + me[9] * z0 + me[13]) / wBL * 0.5 + 0.5) * H;
    let gyBR = ((me[1] * x1 + me[9] * z1 + me[13]) / wBR * 0.5 + 0.5) * H;
    let gyTL = ((me[1] * x0 + me[5] * topY + me[9] * z0 + me[13]) / wTL * 0.5 + 0.5) * H;
    let gyTR = ((me[1] * x1 + me[5] * topY + me[9] * z1 + me[13]) / wTR * 0.5 + 0.5) * H;

    // Orienta borda esquerda < borda direita
    if ((gxBL + gxTL) > (gxBR + gxTR)) {
      let tmp = gxBL; gxBL = gxBR; gxBR = tmp;
      tmp = gxTL; gxTL = gxTR; gxTR = tmp;
      tmp = gyBL; gyBL = gyBR; gyBR = tmp;
      tmp = gyTL; gyTL = gyTR; gyTR = tmp;
    }
    // Orienta base < topo
    if ((gyBL + gyBR) > (gyTL + gyTR)) {
      let tmp = gyBL; gyBL = gyTL; gyTL = tmp;
      tmp = gyBR; gyBR = gyTR; gyTR = tmp;
      tmp = gxBL; gxBL = gxTL; gxTL = tmp;
      tmp = gxBR; gxBR = gxTR; gxTR = tmp;
    }

    // Retângulo estritamente inscrito dentro da silhueta da parede (0 pop-out)
    const rx0 = Math.max(gxBL, gxTL);
    const rx1 = Math.min(gxBR, gxTR);
    const ry0 = Math.max(gyBL, gyBR);
    const ry1 = Math.min(gyTL, gyTR);

    const ix0 = Math.max(0, Math.ceil(rx0));
    const ix1 = Math.min(W - 1, Math.floor(rx1));
    const iy0 = Math.max(0, Math.ceil(ry0));
    const iy1 = Math.min(H - 1, Math.floor(ry1));
    if (ix0 > ix1 || iy0 > iy1) return 0;

    const wallMaxZ = Math.max(wBL, wBR, wTL, wTR);
    const zb = this.zBuf;
    for (let y = iy0; y <= iy1; y++) {
      const row = y * W;
      for (let x = ix0; x <= ix1; x++) {
        if (wallMaxZ < zb[row + x]) zb[row + x] = wallMaxZ;
      }
    }
    return 1;
  }

  _rectOcluido(gx0, gx1, gy0, gy1, minViewZ) {
    const W = this.larg;
    const H = this.alt;
    const ix0 = Math.max(0, Math.floor(gx0));
    const ix1 = Math.min(W - 1, Math.floor(gx1));
    const iy0 = Math.max(0, Math.floor(gy0));
    const iy1 = Math.min(H - 1, Math.floor(gy1));
    if (ix0 > ix1 || iy0 > iy1) return false;

    const lim = minViewZ - 0.6;
    const zb = this.zBuf;
    for (let y = iy0; y <= iy1; y++) {
      const row = y * W;
      for (let x = ix0; x <= ix1; x++) {
        if (zb[row + x] >= lim) return false;
      }
    }
    return true;
  }

  boxVisivel(box, minScreenPx = 0) {
    if (!this.frustum.intersectsBox(box)) {
      this.stats.frustumCulled++;
      return false;
    }
    if (!this.oclusaoAtiva && minScreenPx <= 0) {
      this.stats.visiveis++;
      return true;
    }

    const me = this._projScreen.elements;
    const W = this.larg, H = this.alt;
    const mn = box.min, mx = box.max;
    const nearLim = this._near + 0.6;

    let minZ = 1e9, minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
    for (let bit = 0; bit < 8; bit++) {
      const x = (bit & 1) ? mx.x : mn.x;
      const y = (bit & 2) ? mx.y : mn.y;
      const z = (bit & 4) ? mx.z : mn.z;
      const cw = me[3] * x + me[7] * y + me[11] * z + me[15];
      if (cw <= nearLim) {
        this.stats.visiveis++;
        return true;
      }
      if (cw < minZ) minZ = cw;
      const gx = ((me[0] * x + me[4] * y + me[8] * z + me[12]) / cw * 0.5 + 0.5) * W;
      const gy = ((me[1] * x + me[5] * y + me[9] * z + me[13]) / cw * 0.5 + 0.5) * H;
      if (gx < minX) minX = gx;
      if (gx > maxX) maxX = gx;
      if (gy < minY) minY = gy;
      if (gy > maxY) maxY = gy;
    }

    if (minScreenPx > 0) {
      const wPx = (maxX - minX) * this._pxScaleX;
      const hPx = (maxY - minY) * this._pxScaleY;
      if (wPx < minScreenPx && hPx < minScreenPx) {
        this.stats.sizeCulled++;
        return false;
      }
    }

    if (this.oclusaoAtiva && this._rectOcluido(minX, maxX, minY, maxY, minZ)) {
      this.stats.occlusionCulled++;
      return false;
    }

    this.stats.visiveis++;
    return true;
  }

  esferaVisivel(cx, cy, cz, r, maxDist2, camX, camZ, minScreenPx = 0) {
    const dx = cx - camX;
    const dz = cz - camZ;
    if (dx * dx + dz * dz > maxDist2) return false;

    this._sph.center.set(cx, cy, cz);
    this._sph.radius = r;
    if (!this.frustum.intersectsSphere(this._sph)) {
      this.stats.frustumCulled++;
      return false;
    }

    if (!this.oclusaoAtiva && minScreenPx <= 0) {
      this.stats.visiveis++;
      return true;
    }

    const me = this._projScreen.elements;
    const cwC = me[3] * cx + me[7] * cy + me[11] * cz + me[15];
    if (cwC - r <= this._near + 0.6) {
      this.stats.visiveis++;
      return true;
    }

    if (minScreenPx > 0) {
      const diamPx = (2 * r * this._focalPx) / cwC;
      if (diamPx < minScreenPx) {
        this.stats.sizeCulled++;
        return false;
      }
    }

    if (this.oclusaoAtiva) {
      const W = this.larg, H = this.alt;
      const mnX = cx - r, mxX = cx + r;
      const mnY = cy - r, mxY = cy + r;
      const mnZ = cz - r, mxZ = cz + r;
      let minZ = 1e9, minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
      for (let bit = 0; bit < 8; bit++) {
        const x = (bit & 1) ? mxX : mnX;
        const y = (bit & 2) ? mxY : mnY;
        const z = (bit & 4) ? mxZ : mnZ;
        const cw = me[3] * x + me[7] * y + me[11] * z + me[15];
        if (cw <= this._near + 0.6) { this.stats.visiveis++; return true; }
        if (cw < minZ) minZ = cw;
        const gx = ((me[0] * x + me[4] * y + me[8] * z + me[12]) / cw * 0.5 + 0.5) * W;
        const gy = ((me[1] * x + me[5] * y + me[9] * z + me[13]) / cw * 0.5 + 0.5) * H;
        if (gx < minX) minX = gx;
        if (gx > maxX) maxX = gx;
        if (gy < minY) minY = gy;
        if (gy > maxY) maxY = gy;
      }
      if (this._rectOcluido(minX, maxX, minY, maxY, minZ)) {
        this.stats.occlusionCulled++;
        return false;
      }
    }

    this.stats.visiveis++;
    return true;
  }

  estado() {
    return {
      ...this.stats,
      oclusaoAtiva: this.oclusaoAtiva,
      larg: this.larg,
      alt: this.alt,
    };
  }
}
