"""blender -b --python exr_npy.py -- a.exr b.exr → a.npy, b.npy (float32, RGB, de cima para baixo)"""
import bpy, sys, numpy as np
for f in sys.argv[sys.argv.index('--') + 1:]:
    i = bpy.data.images.load(f); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * i.channels, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, -1)[::-1, :, :3]; np.save(f[:-4], a); print('NPY', a.shape, a.max())
