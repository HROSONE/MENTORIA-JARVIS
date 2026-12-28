import bpy, numpy as np, sys
o=bpy.data.objects['corpo']; me=o.data; W=np.array(o.matrix_world); kb=me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices
P=np.array([k.co for k in kb]); P=P@W[:3,:3].T+W[:3,3]; me.calc_loop_triangles(); T=np.array([t.loops for t in me.loop_triangles]); L=np.array([l.vertex_index for l in me.loops]); U=np.array([u.uv for u in me.uv_layers[0].data])
np.savez(sys.argv[-1],P=P,T=T,L=L,U=U); e=[bpy.data.objects[n].matrix_world.translation[:] for n in('olhoE_piv','olhoD_piv')]; print('DUMP',P.min(0),P.max(0),len(T),e,[k.name for k in me.shape_keys.key_blocks][:12],[x.name for x in bpy.data.objects],[ (m.name,m.type) for m in o.modifiers])
