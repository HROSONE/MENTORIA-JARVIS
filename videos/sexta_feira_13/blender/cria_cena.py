# Cena procedural: Sexta-feira 13 — RAIO / Blender 4.2+
# Gera uma cena curta de humor/suspense, sem violência explícita.
import bpy, math
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass
S=bpy.context.scene
S.render.engine='BLENDER_EEVEE_NEXT'
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=100
S.render.fps=24; S.frame_start=1; S.frame_end=300
S.render.image_settings.file_format='PNG'
S.world.color=(.025,.025,.025)
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'

def mat(n,c,metal=0,rough=.65,em=0):
    m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    if em: p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=em
    return m
wall=mat('Paredes verde petróleo',(.035,.12,.105)); floor=mat('Piso concreto',(.12,.13,.12)); wood=mat('Balcão madeira',(.20,.075,.028)); white=mat('Jaleco',(.82,.84,.78)); skin=mat('Pele',(.55,.29,.16)); black=mat('Roupa escura',(.012,.016,.022)); red=mat('Vermelho',(.48,.015,.012)); metal=mat('Aço',(.35,.39,.4),.8,.24); glass=mat('Vidro',(.03,.08,.09),.25,.12); yellow=mat('Luz quente',(1,.55,.16),0,.4,3)
def cube(n,loc,scale,ma,bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if ma:o.data.materials.append(ma)
    if bevel:
        mod=o.modifiers.new('Bordas suaves','BEVEL'); mod.width=bevel; mod.segments=3
        o.modifiers.new('Normais','WEIGHTED_NORMAL')
    return o
def uv(n,loc,scale,ma):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=loc); o=bpy.context.object; o.name=n; o.scale=scale
    if ma:o.data.materials.append(ma)
    bpy.ops.object.shade_smooth(); return o
def cyl(n,loc,r,depth,ma,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=loc,rotation=rot); o=bpy.context.object; o.name=n
    if ma:o.data.materials.append(ma)
    return o
def parent_keep(o,ctrl):
    w=o.matrix_world.copy(); o.parent=ctrl; o.matrix_world=w
def controller(name,loc):
    e=bpy.data.objects.new(name,None); S.collection.objects.link(e); e.location=loc; e.empty_display_type='PLAIN_AXES'; return e

# Loja e pequeno quarto ao fundo
cube('Piso da loja',(0,0,-.15),(9,12,.3),floor)
cube('Parede fundo',(0,5,2.5),(9,.25,5),wall)
cube('Parede esquerda',(-4.5,0,2.5),(.25,10,5),wall)
cube('Parede direita',(4.5,0,2.5),(.25,10,5),wall)
cube('Teto',(0,0,5),(9,10,.2),wall)
cube('Balcão',(0,1.0,.65),(5,.85,1.3),wood)
cube('Frente do balcão',(0,.55,.65),(4.7,.08,1.1),mat('Painel escuro',(.07,.025,.012)))
cube('Prateleira',(0,4.55,2.3),(7,.25,.12),wood)
for x in [-2.7,-1.8,-.9,0,.9,1.8,2.7]:
    cube('Caixa de produto',(x,4.25,1.65),(.55,.5,.9),glass,.025)
# Porta e placa
cube('Moldura da porta',(3.2,-4.75,1.6),(1.45,.15,3.2),wood)
cube('Porta',(3.2,-4.68,1.6),(1.25,.08,3),glass,.02)
cube('Placa Sexta-feira 13',(0,4.78,4.25),(3.8,.08,.55),black)
# letreiro sem texto para evitar fontes externas
for x in [-1.35,0,1.35]: uv('Lâmpada do letreiro',(x,4.67,4.25),(.12,.06,.12),yellow)
# Quarto lateral: cama e máscara deixada sobre ela
cube('Cama',( -3.0,-2.8,.45),(2.5,3.1,.5),wood)
cube('Colchão',(-3,-2.8,.75),(2.45,3,.22),white)
cube('Travesseiro',(-3,-4,.9),(1.4,.65,.18),white)
# Personagens reais da biblioteca 3D do canal.
# Os GLBs já incluem malha, materiais, esqueleto e clipes de animação.
import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..','..'))
ELENCO=os.path.join(ROOT,'videos','biblioteca3d','personagens','elenco')
REAL=os.path.join(ROOT,'videos','biblioteca3d','personagens','realistas')

def importar_personagem(nome, arquivo, pasta, loc, escala=1.0, rot_z=0.0):
    caminho=os.path.join(pasta,arquivo)
    if not os.path.isfile(caminho):
        raise FileNotFoundError('Modelo 3D não encontrado: '+caminho)
    antes=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=caminho)
    novos=[o for o in bpy.data.objects if o not in antes]
    if not novos:
        raise RuntimeError('O GLB não importou objetos: '+arquivo)
    raiz=bpy.data.objects.new('ATOR '+nome,None)
    S.collection.objects.link(raiz)
    raiz.location=loc
    raiz.rotation_euler[2]=rot_z
    raiz.scale=(escala,escala,escala)
    for o in novos:
        w=o.matrix_world.copy()
        o.parent=raiz
        o.matrix_world=w
    # Mantém as ações disponíveis para a etapa de animação/retarget.
    acoes=[a.name for a in bpy.data.actions if a.users]
    print('ATOR_IMPORTADO',nome,arquivo,'objetos',len(novos),'acoes',acoes[-12:])
    return raiz,novos

# Maníaco: modelo original do canal, em vez do boneco geométrico.
j,j_objs=importar_personagem('Jason / maníaco','maniaco.glb',ELENCO,(-1.7,-2.0,0),1.0,math.pi)
# Vendedor: personagem realista já vestido de jaleco.
m,m_objs=importar_personagem('Vendedor médico','nilo_jaleco.glb',REAL,(0,2.0,0),1.0,math.pi)
# Comprador civil: modelo adulto realista da biblioteca.
civil,civil_objs=importar_personagem('Comprador civil','comprador.glb',REAL,(1.5,-2.0,-8),1.0,math.pi)

# A máscara cenográfica é um acessório separado, aplicado à frente da cabeça
# do maníaco; o rosto original permanece como base do modelo.
mask_mat=mat('Máscara hockey marfim',(.78,.80,.74),0,.42)
mask_red=mat('Marcas vermelhas da máscara',(.42,.015,.012),0,.55)
mask=uv('Máscara hockey do Jason',(-1.7,-2.24,1.67),(.23,.07,.27),mask_mat)
for x in (-1.79,-1.61):
    uv('Furo escuro da máscara',(x,-2.305,1.70),(.025,.012,.025),black)
for x,z in ((-1.86,1.83),(-1.54,1.83),(-1.86,1.53),(-1.54,1.53)):
    uv('Marca vermelha da máscara',(x,-2.302,z),(.018,.012,.045),mask_red)

# Serra elétrica cenográfica, sem lâmina funcional ou ação de violência.
serra_cor=mat('Carcaça laranja da serra',(.8,.12,.012),0,.4)
serra=cube('Serra elétrica cenográfica',( -1.02,-2.25,.95),(.48,.18,.22),serra_cor)
lamina=cube('Barra metálica cenográfica',(-.68,-2.25,.95),(.32,.055,.09),metal)
# Os acessórios acompanham o ator no deslocamento.
for o in (mask,serra,lamina):
    w=o.matrix_world.copy(); o.parent=j; o.matrix_world=w

# Controladores visuais simples para ocultar/mostrar os atores durante a troca.
# A geometria importada é preservada; somente a raiz recebe os keyframes.
# Luzes
def area(n,loc,power,color,size,target):
    d=bpy.data.lights.new(n,'AREA'); d.energy=power; d.color=color; d.shape='DISK'; d.size=size
    o=bpy.data.objects.new(n,d); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Luz fria loja',(0,-1,4.5),950,(.55,.72,1),5,(0,1,1))
area('Recorte quente',(3,3,4),700,(1,.35,.12),3,(0,1,1))
area('Luz quarto',(-3,-3,3),450,(.3,.5,1),2,(-3,-2,0))
# Câmera vertical, alterna entre loja, quarto e POV final
def camera(n,loc,target,lens=42):
    d=bpy.data.cameras.new(n); o=bpy.data.objects.new(n,d); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler(); d.lens=lens; return o
cam=camera('CAM principal',(0,-8,3.2),(0,1.1,1.5),42); S.camera=cam
def camkey(f,loc,target):
    cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.keyframe_insert(data_path='location',frame=f); cam.keyframe_insert(data_path='rotation_euler',frame=f)
camkey(1,(0,-8,3.2),(0,1.1,1.5)); camkey(70,(0,-7,3.0),(0,1.4,1.5))
camkey(95,(-5,-5,2.8),(-3,-2,1.2)); camkey(145,(-5,-5,2.8),(-3,-2,1.2))
camkey(165,(0,-7,3),(0,1.4,1.5)); camkey(230,(0,-7,3),(0,1.4,1.5))
camkey(250,(1,-5,2.8),(0,2,1.6)); camkey(300,(1,-4.5,2.6),(0,2,1.6))
# Movimento dos atores importados: entrada, saída, troca de roupa e retorno.
def keyloc(o,f,loc):
    o.location=loc; o.keyframe_insert(data_path='location',frame=f)
keyloc(j,1,(-1.7,-2,0)); keyloc(j,55,(-1.7,-2,0)); keyloc(j,70,(0,-.1,0)); keyloc(j,90,(0,-.1,0))
keyloc(j,91,(-5,-2,0)); keyloc(j,150,(-5,-2,0)); keyloc(j,165,(-5,-2,0)); keyloc(j,220,(-5,-2,0)); keyloc(j,230,(-1.7,-2,0)); keyloc(j,270,(-1.7,-2,0)); keyloc(j,300,(0,-.1,0))
keyloc(civil,1,(1.5,-2,-8)); keyloc(civil,150,(1.5,-2,-8)); keyloc(civil,165,(0,-.1,0)); keyloc(civil,220,(0,-.1,0)); keyloc(civil,225,(1.5,-2,-8)); keyloc(civil,300,(1.5,-2,-8))
keyloc(m,1,(0,2,0)); keyloc(m,245,(0,2,0)); keyloc(m,285,(0,3.2,0)); keyloc(m,300,(0,3.2,0))
# Interpolação linear para evitar overshoot
for ob in (cam,j,civil,m):
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
S.render.filepath='//preview_'
S.render.image_settings.file_format='PNG'
S.camera.data.lens=42
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//sexta_feira_13.blend'))
print('CENA_SEXTA_FEIRA_13_CRIADA')
