"""Copia a cor final do Blender (AgX + contraste) para uma tabela 3D: blender -b --python faz_lut.py -- agx.lut
Eixos: canal linear x -> (log2(x)+12)/20, 0..1, 48 passos. Exposição entra antes, no motor."""
import bpy, sys, numpy as np
N = 48; sai = sys.argv[-1]; s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = 0; s.view_settings.gamma = 1; s.display_settings.display_device = 'sRGB'
e = 2.0 ** (np.linspace(0, 1, N) * 20 - 12); e[0] = 0; b, g, r = np.meshgrid(e, e, e, indexing='ij'); P = np.stack([r, g, b, np.ones_like(r)], -1).reshape(-1, 4).astype(np.float32); W, H = N * N, N
im = bpy.data.images.new('l', W, H, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(P.ravel()); im.update(); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '16'; im.save_render(sai + '.png', scene=s)
o = bpy.data.images.load(sai + '.png'); o.colorspace_settings.name = 'Non-Color'; q = np.empty(W * H * 4, np.float32); o.pixels.foreach_get(q); q = q.reshape(-1, 4)[:, :3]; q.astype(np.float32).tofile(sai)
i = lambda x: int(round((np.log2(x) + 12) / 20 * (N - 1))); k = i(.18); print('LUT', q.shape, 'cinza 18% ->', q[(k * N + k) * N + k], 'branco 16x ->', q[-1], 'preto ->', q[0])
