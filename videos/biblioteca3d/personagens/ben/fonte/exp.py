import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='h2/ben_alto6.blend'); R={}
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    me=o.evaluated_get(dg).to_mesh(); n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); no=np.empty(n*3,np.float32); me.vertices.foreach_get('normal',no); R[o.name+'_v']=v.reshape(-1,3); R[o.name+'_n']=no.reshape(-1,3); print('OBJ',o.name,n)
np.savez('h2/alto6.npz',**R)
