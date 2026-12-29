"""A MÃE do Henrizinho: mae_au.glb com cabelo de verdade (rabo de cavalo, cada fio é uma fita fina presa na cabeça), pele e olhos castanhos e rosto que se mexe."""
import bpy, os, sys, json, math, numpy as np
from mathutils import Matrix, Vector
AQ = os.path.dirname(os.path.abspath(__file__)); PE = AQ + '/../../biblioteca3d/personagens/realistas'; D = bpy.data
GUARDA = os.environ.get('MAE_CACHE', '/tmp/claude-0/s/667494073717/scratchpad/marte/mae'); DADOS = os.environ.get('MPFB', '/tmp/claude-0/s/667494073717/scratchpad/mh/mpfbx/data')
N, K = 6500, 15
def fios():
    f = GUARDA + f'/fios_{N}.npy'
    if os.path.exists(f): return np.load(f)
    os.makedirs(GUARDA, exist_ok=True); sys.path.insert(0, PE); import ator; from mh import corpo, medidas_cabeca
    F_ = json.load(open(PE + '/fichas/mae_au.json')); V, VT, F, G, gr = corpo(DADOS, F_['corpo']); b = lambda p: np.stack([p[..., 0] * .1, -p[..., 2] * .1, p[..., 1] * .1], -1); z = b(V)[sorted(gr['body'])][:, 2].min()
    OM, kk, Ch, or_ = medidas_cabeca(V, gr, F, G); P, _ = ator.cabelo_rabo(V, F, G, gr, DADOS, np.asarray(OM), kk, np.asarray(Ch), or_, N, np.random.default_rng(4), 0.0); P = b(P) - np.array([0, 0, z]); C = b(np.asarray(Ch)) - np.array([0, 0, z])
    i = np.linspace(0, P.shape[1] - 1, K); a = np.floor(i).astype(int); a = np.minimum(a, P.shape[1] - 2); w = (i - a)[None, :, None]; P = P[:, a] * (1 - w) + P[:, a + 1] * w; P = np.concatenate([P, np.broadcast_to(C, (N, 1, 3))], 1).astype(np.float32); np.save(f, P); return P
def material():
    m = D.materials.new('mae_cabelo'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; r = np.random.default_rng(7); w, h = 128, 32; u = r.uniform(.55, 1.35, w); q = r.uniform(-.04, .10, w); v = np.linspace(.62, 1.18, h)[:, None]; c = np.array([.050, .027, .017]); a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(c * (u[None] * v)[..., None] * np.stack([1 + q, np.ones(w), 1 - q], -1)[None], 0, 1)
    s = lambda x: np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055); i = D.images.new('mae_cabelo', w, h); a[..., :3] = s(a[..., :3]); i.pixels.foreach_set(a.ravel()); i.pack(); t = n.nodes.new('ShaderNodeTexImage'); t.image = i; n.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .28; return m
def penteia(M, pos, giro, altura_esc):
    """fitas de cabelo no espaço do mundo, presas ao osso da cabeça"""
    P = fios(); C = P[:, -1]; P = P[:, :-1]; q = (np.abs(P[:, -1, 0]) > .055) & (P[:, 0, 2] < C[:, 2] + .03); P[q] = P[np.where(~q)[0][:int(q.sum())]]; print('MECHAS SOLTAS TIRADAS', int(q.sum())); W = np.array(Matrix.Translation(Vector(pos)) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(altura_esc, 4)); T = lambda p: p @ W[:3, :3].T + W[:3, 3]; P = T(P); C = T(C)[:, None]
    d = np.gradient(P, axis=1); d /= np.linalg.norm(d, axis=2, keepdims=True) + 1e-9; fora = P - C; fora -= d * (fora * d).sum(2, keepdims=True); fora /= np.linalg.norm(fora, axis=2, keepdims=True) + 1e-9; rd = np.random.default_rng(5); an = rd.normal(0, .55, (N, 1, 1)); lado = np.cross(d, fora); lado = lado * np.cos(an) + fora * np.sin(an); esp = np.interp(np.linspace(0, 1, K), [0, .05, .7, 1], [.35, 1, .9, .15])[None, :, None] * rd.uniform(.00050, .00085, (N, 1, 1))
    P = P + fora * np.interp(np.arange(K), [0, 1, K], [.0005, .0013, .0013])[None, :, None]; Vt = np.stack([P - lado * esp, P + lado * esp], 2).reshape(-1, 3); i = (np.arange(N)[:, None] * K + np.arange(K - 1)).ravel() * 2; Fc = np.stack([i, i + 1, i + 3, i + 2], 1)
    me = D.meshes.new('mae_fios'); me.from_pydata(Vt.tolist(), [], Fc.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); uv = me.uv_layers.new(name='UV'); u = rd.random(N); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); s = li // 2; uv.data.foreach_set('uv', np.stack([u[s // K], (s % K) / (K - 1)], 1).astype(np.float32).ravel()); me.materials.append(material())
    o = D.objects.new('mae_fios', me); bpy.context.scene.collection.objects.link(o); g = o.vertex_groups.new(name='head'); g2 = o.vertex_groups.new(name='spine_03'); cai = np.interp(np.arange(K), [K * .50, K - 1], [0, .88])
    for j in range(K): ix = ((np.arange(N) * K + j)[:, None] * 2 + np.array([0, 1])).ravel().tolist(); g.add(ix, 1 - float(cai[j]), 'REPLACE'); g2.add(ix, float(cai[j]), 'REPLACE')      # o rabo de cavalo cai nas costas em vez de girar junto com a cabeça
    o.parent = M.arm; o.matrix_parent_inverse = M.arm.matrix_world.inverted(); md = o.modifiers.new('arm', 'ARMATURE'); md.object = M.arm; o['viva'] = 1; M.O['cabelo'] = o; return o
def mae(K_, pos, giro, altura=1.64):
    M = K_.Gente('mae_au', pos, giro, altura=altura, sem=('cabelo',), cores={'corpo': (.93, .80, .70), 'olhoE': (.62, .40, .27), 'olhoD': (.62, .40, .27), 'sobrancelhas': (.55, .5, .45)}); penteia(M, pos, giro, M.esc); sp = M.O['sapatos']; import bmesh; b = bmesh.new(); b.from_mesh(sp.data); L_ = b.verts.layers.deform.verify(); w = sp.matrix_world; bmesh.ops.delete(b, geom=[v for v in b.verts if (w @ v.co).z > .078], context='VERTS'); b.to_mesh(sp.data); b.free(); return M                 # o cano do sapato furava a barra da calça
def rosto(M, sorri, sobe, boca, pisca=(), aperta=()):
    """curvas [(t, v)] por músculo; pisca = tempos"""
    def c(L, t): return float(np.interp(t, [a for a, _ in L], [b for _, b in L])) if L else 0.0
    N_ = bpy.context.scene.frame_end + 1
    for o in M.O.values():
        kb = o.data.shape_keys and o.data.shape_keys.key_blocks
        if not kb: continue
        for f in range(N_):
            t = f / 24; s, e, b = c(sorri, t), c(sobe, t), c(boca, t); p = max([0] + [max(0, 1 - abs(t - x) / .11) for x in pisca]); a = c(aperta, t)
            val = {'mouth-corner-puller': s, 'eyebrows-left-inner-up': e, 'eyebrows-right-inner-up': e, 'mouth-open': b, 'mouth-parling': .5 * b + .25 * s, 'eye-left-slit': max(a, .30 * s), 'eye-right-slit': max(a, .30 * s), 'eye-left-closure': p, 'eye-right-closure': p, 'mouth-elevation': .25 * s}
            for n, v in val.items():
                if n in kb: kb[n].slider_max = 1.5; kb[n].value = v; kb[n].keyframe_insert('value', frame=f)
