import bpy,numpy as np,time,os
LV=bool(os.environ.get('LEVE')); SX='_l' if LV else ''
t0=time.time(); D='/tmp/claude-0/s/667494073717/scratchpad/ben/h2/'; bpy.ops.wm.open_mainfile(filepath=D+'ben_alto6.blend'); C=bpy.context
ALVO={'corpo':8600,'cabeca':5200} if LV else {'corpo':17000,'cabeca':10500}; P=[]
for n in ('corpo','cabeca','faixa_frente','faixa_curta','cauda','estola'):
    o=bpy.data.objects[n]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o
    if n in ALVO:
        if n=='cabeca':
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.00002); bpy.ops.object.mode_set(mode='OBJECT')
            # rosto com mais detalhe que o cabelo
            g=o.vertex_groups.new(name='menos'); v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); ros=(v[:,1]<-.03)&(v[:,2]<.80)&(v[:,2]>.665)&(abs(v[:,0]-.052)<.09); g.add(np.where(~ros)[0].tolist(),1.0,'REPLACE'); g.add(np.where(ros)[0].tolist(),.35,'REPLACE')
        nt=sum(len(p.vertices)-2 for p in o.data.polygons); m=o.modifiers.new('d','DECIMATE'); m.ratio=ALVO[n]/nt
        if n=='cabeca': m.vertex_group='menos'; m.vertex_group_factor=1.0
        bpy.ops.object.modifier_apply(modifier='d')
    else:
        o.modifiers.clear(); 
        m=o.modifiers.new('d','DECIMATE'); m.decimate_type='UNSUBDIV'; m.iterations=2; bpy.ops.object.modifier_apply(modifier='d'); m=None if LV else o.modifiers.new('e','SOLIDIFY')
        if m: m.thickness=.006; m.offset=0; bpy.ops.object.modifier_apply(modifier='e')
    for p in o.data.polygons: p.use_smooth=True
    pn=o.data.uv_layers.get('pano') or o.data.uv_layers.new(name='pano'); at=o.data.uv_layers.new(name='UVMap'); o.data.uv_layers.active=at; at.active_render=True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
    a=o.data.attributes.new('parte','INT','FACE'); a.data.foreach_set('value',np.full(len(o.data.polygons),len(P),np.int32)); P.append(n); print('BAIXO',n,sum(len(p.vertices)-2 for p in o.data.polygons),round(time.time()-t0,1))
bpy.ops.object.select_all(action='DESELECT'); [bpy.data.objects[n].select_set(True) for n in P]; C.view_layer.objects.active=bpy.data.objects['corpo']; bpy.ops.object.join(); o=C.view_layer.objects.active; o.name='Ben'; me=o.data; o.vertex_groups.clear()
me.uv_layers.active=me.uv_layers['UVMap']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
# cabeça com 2,1x mais pontos de textura
uv=me.uv_layers['UVMap']; W=np.empty(len(me.loops)*2,np.float32); uv.data.foreach_get('uv',W); W=W.reshape(-1,2); pa=np.empty(len(me.polygons),np.int32); me.attributes['parte'].data.foreach_get('value',pa); lt=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt); lp=np.repeat(pa,lt); W[lp==1]*=2.1; uv.data.foreach_set('uv',W.ravel())
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0018,rotate=True,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print('UV',round(time.time()-t0,1))
me.calc_loop_triangles(); L=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',L); pt=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('polygon_index',pt); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); no=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('normal',no); G={}
for n in ('UVMap','pano'): W=np.empty(len(me.loops)*2,np.float32); me.uv_layers[n].data.foreach_get('uv',W); G[n]=W.reshape(-1,2)[L].reshape(-1,3,2)
np.savez(D+'baixo'+SX+'.npz',P=co.reshape(-1,3)[vi[L]].reshape(-1,3,3),N=no.reshape(-1,3)[vi[L]].reshape(-1,3,3),uv=G['UVMap'],pano=G['pano'],parte=pa[pt]); me.uv_layers.remove(me.uv_layers['pano']); bpy.ops.wm.save_as_mainfile(filepath=D+'ben_baixo'+SX+'.blend'); print('BAIXO total',len(me.loop_triangles),round(time.time()-t0,1))
