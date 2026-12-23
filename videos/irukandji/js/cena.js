// Cena da irukandji (16:9): mar aberto → close do sino → escala com o dedo do mergulhador → disparo dos nematocistos → recua até sumir.
import * as THREE from 'three';
import { criarMotor, canvasTex } from '../../core/motor.js';
import { clamp, lerp, suave, sai, mulberry32 } from '../../core/util.js';
import { criarMao } from '../../biblioteca3d/objetos/mao_luva.js';
import { PLANOS, TOTAL, T_TOQUE } from './tempo.js';
import { criarOceano, COR_NEVOA } from './oceano.js';
import { criarIrukandji, matGel, PASSO_AGL } from './irukandji.js';

const Q = new URLSearchParams(location.search);
export const { renderer, scene, cam, capturar } = criarMotor({ exposicao: 1.0, near: 0.05, far: 6000, fov: 35, largPadrao: 1920, altPadrao: 1080 });
renderer.shadowMap.enabled = false;
export { PLANOS };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const plano = t => PLANOS.find(p => t >= p.t0 && t < p.t1) || PLANOS[PLANOS.length - 1];
export const efeitos = () => ({ subs: 1, flash: 0 });

const SOL = V(0.25, 1, -0.35).normalize();
let mar, agua, mao, larva, fios, capsulas;
const J = t => V(0, 0.12 * t, 0);               // centro do sino (sobe devagar a cada pulso)
const TENT = 0, AGL = 9;                        // aglomerado que dispara no plano macro

export async function construir() {
  scene.fog = new THREE.FogExp2(COR_NEVOA, 0.0075);
  scene.add(new THREE.HemisphereLight(0x9fdcff, 0x06203a, 1.3));
  const dl = new THREE.DirectionalLight(0xdff4ff, 2.2); dl.position.copy(SOL).multiplyScalar(100); scene.add(dl); scene.add(dl.target);
  const frente = new THREE.DirectionalLight(0x8fd2ff, 1.6); frente.position.set(0.3, 0.4, 1).multiplyScalar(100); scene.add(frente);
  const contra = new THREE.DirectionalLight(0x6fe0ff, 2.5); contra.position.set(0.6, 0.5, -1).multiplyScalar(100); scene.add(contra);
  mar = criarOceano(scene);
  agua = criarIrukandji(); scene.add(agua.grupo);

  // mão do mergulhador (luva escura de neoprene); o modelo é em metros: ×100 para centímetros
  mao = criarMao('D'); mao.grupo.scale.setScalar(100); scene.add(mao.grupo);
  mao.pose({ d: [0.04, 0.3, 0.36, 0.42], d2: [[0.05, 0.08, 0.06], null, null, null], p: { abre: 0.05, gira: 0.35, dobra: 0.25 } });
  const marca = canvasTex(1024, 192, (c, w, h) => {
    c.fillStyle = '#0d1a2c'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#7fd0ff'; c.font = 'bold 104px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('HRYZ ANIMATION', w / 2, h / 2 + 4);
  });
  const patch = new THREE.Mesh(new THREE.PlaneGeometry(0.066, 0.0125), new THREE.MeshStandardMaterial({ map: marca, roughness: 0.8, side: THREE.DoubleSide }));
  patch.scale.set(-1, -1, 1);
  patch.position.set(0.0425, 0.062, 0.001); patch.rotation.set(0, Math.PI / 2, Math.PI / 2); mao.grupo.add(patch);
  mao.patch = patch;

  // larva de peixe transparente (atraída pelos aglomerados, que funcionam como isca)
  larva = new THREE.Group(); scene.add(larva);
  const corpo = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 14), matGel({ cor: 0xfff1c8, borda: 0xfff7e0, base: 0.12, forca: 0.85, pot: 1.8 }));
  corpo.scale.set(0.27, 0.055, 0.045); larva.add(corpo);
  larva.scale.setScalar(0.7);
  const olhoM = new THREE.MeshBasicMaterial({ color: 0x050607 });
  for (const z of [-0.035, 0.035]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.033, 12, 8), olhoM); o.position.set(0.2, 0.012, z); larva.add(o); }
  const tripa = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), new THREE.MeshBasicMaterial({ color: 0xc8742e })); tripa.position.set(0.05, -0.01, 0); tripa.scale.set(1.6, 0.8, 0.8); larva.add(tripa);
  const cauda = new THREE.Group(); cauda.position.x = -0.24; larva.add(cauda);
  const nad = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 8), matGel({ cor: 0xfff1c8, base: 0.06, forca: 0.7, pot: 1.6 })); nad.scale.set(0.16, 0.08, 0.012); nad.position.x = -0.12; cauda.add(nad);
  larva.cauda = cauda;

  // fios de nematocistos (arpões) e cápsulas na superfície do aglomerado
  const rnd = mulberry32(21), NF = 44;
  fios = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 4, 1, true), matGel({ cor: 0xe8fbff, borda: 0xffffff, base: 0.45, forca: 0.5, pot: 1.2 }), NF);
  fios.frustumCulled = false; fios.dados = []; scene.add(fios);
  for (let i = 0; i < NF; i++) fios.dados.push({ d: V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5), l: 0.1 + rnd() * 0.2, atraso: rnd() * 0.07, mira: rnd() < 0.6 });
  capsulas = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), matGel({ cor: 0xffffff, borda: 0xffffff, base: 0.35, forca: 0.9, pot: 1.3 }), 60);
  capsulas.frustumCulled = false; capsulas.dados = []; scene.add(capsulas);
  for (let i = 0; i < 60; i++) capsulas.dados.push(V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize());
  return { total: TOTAL };
}

// ------------------------------------------------------------------ câmeras (relativas ao centro J da água-viva)
const _alvo = V();
function camera(t) {
  const pl = plano(t), j = J(t);
  let pos, alvo, near = 0.05;
  if (pl.id === 'abertura') {
    const u = suave(t / 5);
    pos = V(lerp(-8, -5, u), lerp(-6, -4, u), lerp(75, 45, u)); alvo = V(0, lerp(-5, -3, u), 0);
  } else if (pl.id === 'sino') {
    const u = (t - 5) / 5, su = suave(u), th = lerp(0.45, 1.55, su), d = lerp(8, 6.2, su);
    pos = V(Math.sin(th) * d, lerp(-0.2, 2.0, su), Math.cos(th) * d); alvo = V(0, lerp(0.75, 0.6, u), 0);
  } else if (pl.id === 'escala') {
    const u = suave((t - 10) / 5);
    pos = V(lerp(6.5, 5.8, u), lerp(-1.0, -1.6, u), lerp(36, 31, u)); alvo = V(6, -3.2, 0);
  } else if (pl.id === 'tentaculo') {
    near = 0.01;
    const s = lerp(0.6, (AGL + 1) * PASSO_AGL, sai(clamp((t - 15) / 1.7)));
    const p = agua.pontoTent(TENT, s, t, V()), d = lerp(1.6, 0.75, suave(clamp((t - 16.2) / 2.6)));
    alvo = p.clone(); pos = p.clone().add(V(0.25, 0.22, 1).normalize().multiplyScalar(d));
  } else {
    const u = suave((t - 20) / 4);
    pos = V(lerp(1.5, -8, u), lerp(0.8, -6, u), lerp(9, 75, Math.pow(u, 1.3))); alvo = V(0, lerp(0.4, -5, u), 0);
  }
  cam.position.copy(pos.add(j)); cam.lookAt(_alvo.copy(alvo).add(j));
  if (cam.near !== near) { cam.near = near; cam.updateProjectionMatrix(); }
  return pl;
}

// ------------------------------------------------------------------ atualização
export function atualizar(t) {
  const j = J(t), pl = camera(t);
  agua.grupo.position.copy(j);
  cam.updateMatrixWorld(true);
  const luzVista = SOL.clone().transformDirection(cam.matrixWorldInverse);
  const macro = pl.id === 'tentaculo';
  agua.atualizar(t, { luzVista, brilho: pl.id === 'abertura' || pl.id === 'fecho' ? 1.25 : 1 });
  for (const o of [larva, fios, capsulas]) for (const m of [o.material].flat()) if (m && m.uniforms) m.uniforms.uLuz.value.copy(luzVista);
  larva.traverse(o => { if (o.material && o.material.uniforms) o.material.uniforms.uLuz.value.copy(luzVista); });
  fios.material.uniforms.uLuz.value.copy(luzVista);
  mar.atualizar(t, cam, j, macro ? 30 : 120, macro ? 0.12 : 1);

  // mão: só no plano da escala. Entra pela direita e para com a ponta do indicador a ~3,5 cm do sino
  mao.grupo.visible = pl.id === 'escala';
  if (mao.grupo.visible) {
    const ent = sai(clamp((t - 10.3) / 1.6)), sai_ = suave(clamp((t - 14.1) / 0.9));
    const Y = V(-0.85, 0.5, -0.15).normalize();
    const ponta = j.clone().add(V(2.3, 1.2 + Math.sin(t * 1.7) * 0.08, 0.4)).addScaledVector(Y, -(1 - ent) * 22 - sai_ * 3);
    const Z = V(0, -1, 0); Z.addScaledVector(Y, -Z.dot(Y)).normalize();
    const X = Y.clone().cross(Z);
    mao.grupo.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
    mao.grupo.position.set(0, 0, 0); mao.grupo.updateMatrixWorld(true);
    const p0 = mao.dedos[0].ponta.getWorldPosition(V());
    mao.grupo.position.copy(ponta.sub(p0));
  }

  // macro: aglomerado que dispara, larva e fios
  const cAgl = agua.pontoTent(TENT, (AGL + 1) * PASSO_AGL, t, V()).add(j);
  const rAgl = agua.tamAgl(AGL);
  larva.visible = macro; fios.visible = macro && t >= T_TOQUE; capsulas.visible = macro;
  if (macro) {
    const vem = V(0.75, 0.05, -0.65).normalize();
    const ini = cAgl.clone().addScaledVector(vem, 2.4).add(V(0, 0.5, 0)), toque = cAgl.clone().addScaledVector(vem, rAgl + 0.2);
    const u = sai(clamp((t - 15.4) / (T_TOQUE - 15.4)));
    const dt = t - T_TOQUE;
    if (dt < 0) {
      larva.position.lerpVectors(ini, toque, u);
      larva.position.y += Math.sin(t * 9) * 0.02 * (1 - u);
      larva.quaternion.setFromUnitVectors(V(1, 0, 0), toque.clone().sub(ini).normalize());
      larva.cauda.rotation.y = Math.sin(t * 28) * 0.55;
    } else {
      const tremor = Math.exp(-dt * 2.2);
      larva.position.copy(toque).add(V(Math.sin(dt * 47) * 0.02 * tremor, Math.sin(dt * 31) * 0.015 * tremor, 0));
      larva.cauda.rotation.y = Math.sin(dt * 40) * 0.7 * tremor;
    }
    // cápsulas na superfície do aglomerado; as do lado da larva "abrem" no disparo
    const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), dir = toque.clone().sub(cAgl).normalize();
    capsulas.dados.forEach((d, i) => {
      const lado = d.dot(dir) > 0.1, f = lado && dt > 0 ? clamp(1 - dt / 0.12) : 1;
      const s = 0.014 * (0.35 + 0.65 * f);
      _q.setFromUnitVectors(V(0, 1, 0), d);
      _m.compose(cAgl.clone().addScaledVector(d, rAgl * 0.98), _q, V(s, s * 1.8, s)); capsulas.setMatrixAt(i, _m);
    });
    capsulas.instanceMatrix.needsUpdate = true;
    if (dt >= 0) {
      fios.dados.forEach((f, i) => {
        const dd = f.mira ? dir.clone().multiplyScalar(1.6).add(f.d).normalize() : dir.clone().multiplyScalar(0.7).add(f.d.clone().multiplyScalar(1.6)).normalize();
        const L = f.l * sai(clamp((dt - f.atraso) / 0.07)) + 1e-4;
        _q.setFromUnitVectors(V(0, 1, 0), dd);
        _m.compose(cAgl.clone().addScaledVector(dd, rAgl + L / 2), _q, V(0.0016, L, 0.0016)); fios.setMatrixAt(i, _m);
      });
      fios.instanceMatrix.needsUpdate = true;
    }
  }
}
