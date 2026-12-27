"""versão leve de uma pessoa realista (biblioteca3d/personagens/realistas) para a esquina.
uso: blender -b --python gerar_gente.py -- entrada.glb saida.glb triangulos lado_da_textura   (marta = mae_au, lia = nina, beto = campista_au; 22000 1024)"""
import bpy,sys,os
ent,sai,TRI,T=sys.argv[sys.argv.index('--')+1:][:4]; TRI=int(TRI); T=int(T)
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; D=bpy.data; bpy.ops.import_scene.gltf(filepath=ent)
arm=next(o for o in D.objects if o.type=='ARMATURE'); arm.animation_data_clear(); arm.data.pose_position='REST'
for o in list(D.objects):
    if o.type=='MESH':
        n={s.material.name.split('.')[0] for s in o.material_slots if s.material}
        if n<= {'dentes','lingua'} or not o.find_armature(): print('FORA',o.name,n); D.objects.remove(o)
M=[o for o in D.objects if o.type=='MESH']; tot=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in M); k=min(1,TRI/tot)
for o in M:
    if o.data.shape_keys: o.shape_key_clear()
    n=sum(len(p.vertices)-2 for p in o.data.polygons); nm=o.material_slots[0].material.name.split('.')[0]; r=min(1,k*(1.7 if nm=='pele' else .8 if nm in('cabelo',) else 1))
    if nm=='sapatos':                                                               # o cano da bota não pode furar a calça
        W=o.matrix_world; I=W.inverted()
        for lado in (-1,1):
            V=[v for v in o.data.vertices if (W@v.co).x*lado>0]; A=[W@v.co for v in V if (W@v.co).z>.10]
            if A:
                cx=sum(p.x for p in A)/len(A); cy=sum(p.y for p in A)/len(A)
                for v in V:
                    p=W@v.co; f=min(1,max(0,(p.z-.085)/.04))*.30; p.x+=(cx-p.x)*f; p.y+=(cy-p.y)*f; v.co=I@p
    C.view_layer.objects.active=o
    if n>400 and r<1: d=o.modifiers.new('d','DECIMATE'); d.ratio=r; o.modifiers.move(len(o.modifiers)-1,0); bpy.ops.object.modifier_apply(modifier='d')
    print('PECA',nm,n,sum(len(p.vertices)-2 for p in o.data.polygons),[m.type for m in o.modifiers])
for i in D.images:
    if i.size[0]>T: i.scale(T,int(T*i.size[1]/i.size[0]))
arm.data.pose_position='POSE'
bpy.ops.export_scene.gltf(filepath=sai,export_animations=False,export_image_format='WEBP',export_image_quality=82,export_yup=True,export_morph=False)
print('LEVE',os.path.basename(sai),tot,os.path.getsize(sai)//1024,'KB')
