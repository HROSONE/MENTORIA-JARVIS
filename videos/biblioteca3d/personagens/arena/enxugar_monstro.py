"""Versão de ARENA do monstro do lado escuro da Lua: ~10 mil triângulos, 3 materiais (corpo com cor por vértice, pelo e olhos) e só as animações da luta.
uso: blender -b --python enxugar_monstro.py -- ../monstro_lunar/monstro_lunar.glb monstro_arena.glb [mechas=1100]"""
import bpy,bmesh,sys,os,random
a=sys.argv[sys.argv.index('--')+1:]; ent,sai=a[0],a[1]; MECHAS=int(a[2]) if len(a)>2 else 1100; random.seed(5)
CLIPES=('Parado','Andar','Correr','Atacar','Rugir','Cair'); ALVO={'Corpo':3600,'Mandibula':520,'Detalhes':1700,'labios':220,'olhos':120,'fendas':150}
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; D=bpy.data; bpy.ops.import_scene.gltf(filepath=os.path.abspath(ent))
arm=next(o for o in D.objects if o.type=='ARMATURE'); [D.objects.remove(o) for o in list(D.objects) if o.type=='MESH' and o.parent!=arm]
if arm.animation_data: arm.animation_data.action=None
arm.data.pose_position='REST'
def ativa(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o
for o in [o for o in D.objects if o.type=='MESH' and o.name!='Pelo']:
    ativa(o); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004); bm.to_mesh(o.data); bm.free(); n=len(o.data.polygons); t=ALVO.get(o.name,n)
    if t<n: d=o.modifiers.new('d','DECIMATE'); d.ratio=t/n; o.modifiers.move(len(o.modifiers)-1,0); bpy.ops.object.modifier_apply(modifier='d')
    for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
# pelo: sorteia mechas inteiras e engorda cada uma em volta do próprio meio, para cobrir a mesma área com menos
pe=D.objects['Pelo']; bm=bmesh.new(); bm.from_mesh(pe.data); bm.verts.ensure_lookup_table(); visto=set(); ilhas=[]
for v in bm.verts:
    if v.index in visto: continue
    pilha=[v]; ilha=[]; visto.add(v.index)
    while pilha:
        x=pilha.pop(); ilha.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in visto: visto.add(y.index); pilha.append(y)
    ilhas.append(ilha)
random.shuffle(ilhas); fica=ilhas[:MECHAS]; k=min(2.1,(len(ilhas)/MECHAS)**.5*.95)
for il in fica:
    m=sum((v.co for v in il),il[0].co*0)/len(il)
    for v in il: v.co=m+(v.co-m)*k
bmesh.ops.delete(bm,geom=[v for il in ilhas[MECHAS:] for v in il],context='VERTS'); bm.to_mesh(pe.data); bm.free(); print('MECHAS',len(ilhas),'->',len(fica),'engorda',round(k,2))
corpo=[o for o in D.objects if o.type=='MESH' and o.name not in ('Pelo','olhos')]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in corpo]; C.view_layer.objects.active=D.objects['Corpo']; bpy.ops.object.join(); c=D.objects['Corpo']
m=D.materials.new('MonstroCorpo'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; vc=m.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Color'; m.node_tree.links.new(vc.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.68; c.data.materials.clear(); c.data.materials.append(m); [setattr(p,'material_index',0) or setattr(p,'use_smooth',True) for p in c.data.polygons]
for o in (c,pe,D.objects['olhos']): ativa(o); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
for im in D.images:
    if im.name.startswith('mecha'): im.scale(128,256)
arm.data.pose_position='POSE'
for ac in list(D.actions):
    n=ac.name.split('_')[0]
    if n not in CLIPES: D.actions.remove(ac)
for t in list(arm.animation_data.nla_tracks) if arm.animation_data else []:
    if not [s for s in t.strips if s.action]: arm.animation_data.nla_tracks.remove(t)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=os.path.abspath(sai),use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_frame_step=2,export_image_format='WEBP',export_image_quality=85,export_yup=True)
print('ENXUTO',[(o.name,len(o.data.polygons)) for o in D.objects if o.type=='MESH'],[a.name for a in D.actions],os.path.getsize(sai)//1024,'KB')
