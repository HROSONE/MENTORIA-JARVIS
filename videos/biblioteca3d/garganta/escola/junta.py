import numpy as np,json,sys
for a in sys.argv[1:]:
    d=np.load(f'an_{a}.npz');np.c_[d['h'],d['c'],d['G'],d['K']].astype(np.float32).tofile(f'an_{a}.f32')
