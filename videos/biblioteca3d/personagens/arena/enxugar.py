"""Versão de ARENA de um personagem: poucos triângulos, um material e uma textura só, com o mesmo esqueleto (serve para a biblioteca universal de animações).
uso: blender -b --python enxugar.py -- entrada.glb saida.glb [triangulos=15000] [textura=1024]"""
import bpy,sys,os
a=sys.argv[sys.argv.index('--')+1:]; ent,sai=a[0],a[1]; TRI=int(a[2]) if len(a)>2 else 15000; T=int(a[3]) if len(a)>3 else 1024
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; D=bpy.data; bpy.ops.import_scene.gltf(filepath=ent)
arm=next(o for o in D.objects if o.type=='ARMATURE'); M=[o for o in D.objects if o.type=='MESH' and (o.find_armature() or o.parent==arm or (o.parent and o.parent_type=='BONE'))]
for o in list(D.objects):
    if o.type=='MESH' and o not in M: D.objects.remove(o)
if arm.animation_data: arm.animation_data_clear()
for ac in list(D.actions): D.actions.remove(ac)
arm.data.pose_position='REST'; C.view_layer.update(); tot=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in M); k=min(1,TRI/tot)
for o in M:
    if o.data.shape_keys: o.shape_key_clear()
    if o.parent_type=='BONE' and not o.find_armature():                                     # peça presa num osso vira peso cheio nesse osso
        b=o.parent_bone; w=o.matrix_world.copy(); o.parent=arm; o.parent_type='OBJECT'; o.matrix_world=w; g=o.vertex_groups.new(name=b); g.add(range(len(o.data.vertices)),1,'REPLACE'); o.modifiers.new('a','ARMATURE').object=arm
    n=sum(len(p.vertices)-2 for p in o.data.polygons)
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    o.data.uv_layers[0].name='UVMap'
    for u in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(u)
    C.view_layer.objects.active=o; o.select_set(True)
    if n>60: d=o.modifiers.new('d','DECIMATE'); d.ratio=max(k,min(1,40/n)); o.modifiers.move(len(o.modifiers)-1,0); bpy.ops.object.modifier_apply(modifier='d')
    o.select_set(False)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in M]; C.view_layer.objects.active=M[0]; bpy.ops.object.join() if len(M)>1 else None; o=C.view_layer.objects.active; me=o.data
at=me.uv_layers.new(name='atlas'); me.uv_layers.active=at; me.uv_layers['UVMap'].active_render=True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.004,area_weight=.35); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active=me.uv_layers['atlas']; me.uv_layers['UVMap'].active_render=True
C.scene.render.engine='CYCLES'; C.scene.cycles.samples=1; C.scene.render.bake.margin=6; C.scene.view_settings.view_transform='Standard'
def assa(nome,tam,srgb,fonte):
    im=D.images.new(nome,tam,tam); im.colorspace_settings.name='sRGB' if srgb else 'Non-Color'
    for m in {s.material for s in o.material_slots if s.material}:
        N=m.node_tree.nodes; K=m.node_tree.links; b=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None); out=next(n for n in N if n.type=='OUTPUT_MATERIAL' and n.is_active_output); e=N.get('ASSA') or N.new('ShaderNodeEmission'); e.name='ASSA'
        for l in list(e.inputs[0].links): K.remove(l)
        e.inputs[1].default_value=1; fonte(N,K,b,e); K.new(e.outputs[0],out.inputs[0]); t=N.get('ALVO') or N.new('ShaderNodeTexImage'); t.name='ALVO'; t.image=im; N.active=t
    bpy.ops.object.bake(type='EMIT',uv_layer='atlas'); im.pack(); return im
def cor(N,K,b,e):
    s=b.inputs['Base Color'] if b else None
    if s and s.is_linked: K.new(s.links[0].from_socket,e.inputs[0])
    else: e.inputs[0].default_value=s.default_value if s else (.5,.5,.5,1)
def orm(N,K,b,e):
    c=N.new('ShaderNodeCombineColor'); c.inputs[0].default_value=1
    for i,n in ((1,'Roughness'),(2,'Metallic')):
        s=b.inputs[n] if b else None
        if s and s.is_linked: K.new(s.links[0].from_socket,c.inputs[i])
        else: c.inputs[i].default_value=s.default_value if s else (.6 if i==1 else 0)
    K.new(c.outputs[0],e.inputs[0])
def luz(N,K,b,e):
    s=b.inputs['Emission Color'] if b else None; f=b.inputs['Emission Strength'].default_value if b else 0; e.inputs[1].default_value=min(1.,f)
    if s and s.is_linked: K.new(s.links[0].from_socket,e.inputs[0])
    else: e.inputs[0].default_value=s.default_value if s else (0,0,0,1)
ic,io,il=assa('cor',T,True,cor),assa('orm',T//2,False,orm),assa('luz',T//2,True,luz)
me.uv_layers.remove(me.uv_layers['UVMap']); me.uv_layers[0].name='UVMap'; m=D.materials.new('heroi'); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links; b=N['Principled BSDF']
def tex(i): t=N.new('ShaderNodeTexImage'); t.image=i; return t.outputs[0]
K.new(tex(ic),b.inputs['Base Color']); s=N.new('ShaderNodeSeparateColor'); K.new(tex(io),s.inputs[0]); K.new(s.outputs[1],b.inputs['Roughness']); K.new(s.outputs[2],b.inputs['Metallic']); K.new(tex(il),b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1
me.materials.clear(); me.materials.append(m); [setattr(p,'material_index',0) for p in me.polygons]; bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); arm.data.pose_position='POSE'
for q in list(me.color_attributes): me.color_attributes.remove(q)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=sai,use_selection=True,export_animations=False,export_image_format='WEBP',export_image_quality=86,export_yup=True)
print('ENXUTO',os.path.basename(sai),tot,'->',sum(len(p.vertices)-2 for p in me.polygons),'tris',os.path.getsize(sai)//1024,'KB')
