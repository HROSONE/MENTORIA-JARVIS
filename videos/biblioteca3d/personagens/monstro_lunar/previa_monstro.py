# Prévias do monstro (Eevee Next na CPU). Executado por criar_monstro.py (usa cena, ARM, PREVIA, RES, AMOSTRAS, POSES).
os.makedirs(PREVIA, exist_ok=True)
VISTAS = opc('vistas', 'tq,lado,costas,rosto').split(',')
POSE_PREVIA = opc('pose', '')          # nome de uma animação (ex.: Rugir) para fotografar em um quadro (--pose Rugir:30)

# pedestal redondo de metal escuro com anel de luz (como na imagem de referência)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=3.3, depth=0.32, location=(0, 0.2, -0.16)); ped = bpy.context.object; ped.name = 'pedestal'
bm_p = bmesh.new(); bm_p.from_mesh(ped.data)
bmesh.ops.bevel(bm_p, geom=[e for e in bm_p.edges], offset=0.04, segments=2, affect='EDGES'); bm_p.to_mesh(ped.data); bm_p.free()
bpy.ops.object.shade_smooth()
mp = bpy.data.materials.new('metal'); mp.use_nodes = True; bp = mp.node_tree.nodes['Principled BSDF']
bp.inputs['Base Color'].default_value = (0.09, 0.095, 0.11, 1); bp.inputs['Metallic'].default_value = 0.85; bp.inputs['Roughness'].default_value = 0.42
ped.data.materials.append(mp)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=3.0, depth=0.04, location=(0, 0.2, 0.012)); topo = bpy.context.object
mt = bpy.data.materials.new('rocha'); mt.use_nodes = True; bt = mt.node_tree.nodes['Principled BSDF']
bt.inputs['Base Color'].default_value = (0.07, 0.065, 0.065, 1); bt.inputs['Roughness'].default_value = 0.85
nz = mt.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 12
bmp = mt.node_tree.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.6
mt.node_tree.links.new(nz.outputs['Fac'], bmp.inputs['Height']); mt.node_tree.links.new(bmp.outputs['Normal'], bt.inputs['Normal'])
topo.data.materials.append(mt)
bpy.ops.mesh.primitive_torus_add(major_radius=3.0, minor_radius=0.03, major_segments=96, minor_segments=8, location=(0, 0.2, 0.03)); anel = bpy.context.object
ma = bpy.data.materials.new('anel'); ma.use_nodes = True; ba = ma.node_tree.nodes['Principled BSDF']
ba.inputs['Base Color'].default_value = (1, 0.3, 0.1, 1); ba.inputs['Emission Color'].default_value = (1.0, 0.32, 0.08, 1); ba.inputs['Emission Strength'].default_value = 3.0
anel.data.materials.append(ma)

w = bpy.data.worlds.new('w'); cena.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.045, 0.05, 0.06, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.55
def luz(tipo, loc, alvo, energia, cor, tam=2.0):
    l = bpy.data.objects.new('l', bpy.data.lights.new('l', tipo)); cena.collection.objects.link(l); l.location = loc
    l.data.energy = energia; l.data.color = cor
    for a_, v_ in (('shadow_softness_factor', 1.0), ('shadow_filter_radius', 1.0), ('shadow_maximum_resolution', 0.001)):
        if hasattr(l.data, a_): setattr(l.data, a_, v_)
    if tipo == 'AREA': l.data.size = tam
    d = Vector(alvo) - Vector(loc); l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return l
luz('AREA', (3.2, -4.0, 4.2), (0, -0.3, 1.6), 700, (1.0, 0.96, 0.90), 3.5)       # luz principal quente, da frente e de cima
luz('AREA', (-4.0, 3.0, 2.6), (0, 0, 1.6), 520, (1.0, 0.50, 0.32), 1.5)             # contraluz avermelhado (como a referência)
luz('AREA', (-3.5, -3.0, 1.8), (0, -0.3, 1.4), 300, (0.70, 0.80, 1.0), 4.0)          # preenchimento frio
cena.render.engine = 'BLENDER_EEVEE_NEXT'; ee = cena.eevee; ee.taa_render_samples = AMOSTRAS
ee.use_shadows = True; ee.shadow_ray_count = 3; ee.shadow_step_count = 8
ee.use_raytracing = False; ee.fast_gi_method = 'AMBIENT_OCCLUSION_ONLY'
cena.render.resolution_x, cena.render.resolution_y = RES; cena.render.image_settings.file_format = 'PNG'
cena.view_settings.view_transform = 'AgX'; cena.view_settings.look = 'AgX - Medium High Contrast'; cena.view_settings.exposure = -0.3
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); cena.collection.objects.link(cam); cena.camera = cam; cam.data.clip_end = 80
CAMS = {'tq': ((4.3, -5.4, 2.7), (0.1, 0.1, 1.40), 42), 'lado': ((8.6, 0.7, 1.7), (0, 1.0, 1.30), 42),
        'frente': ((0.3, -6.8, 2.2), (0, 0.2, 1.45), 45), 'costas': ((-4.0, 5.8, 2.9), (0, 0.6, 1.35), 45),
        'rosto': ((1.5, -3.0, 2.55), (0, -0.70, 2.25), 85), 'alto': ((4.8, -4.2, 4.2), (0, 0.4, 1.2), 38)}
PAISAGEM = ('lado', 'costas', 'alto')
POSES = [x for x in POSE_PREVIA.split(',') if x] or ['']          # --pose Rugir:30,Deitado:1 fotografa várias poses
for pose_ in POSES:
    if pose_:
        an, qd = (pose_.split(':') + ['1'])[:2]
        ARM.animation_data.action = bpy.data.actions[an]; cena.frame_set(int(qd))
    for nv in VISTAS:
        p, a, ln = CAMS[nv]; cena.render.resolution_x, cena.render.resolution_y = (max(RES), min(RES)) if nv in PAISAGEM else (min(RES), max(RES)); cam.location = p; cam.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = ln
        cena.render.filepath = os.path.join(PREVIA, f'monstro_{nv}{("_" + pose_.replace(":", "_")) if pose_ else ""}.png'); log('render', nv, pose_)
        bpy.ops.render.render(write_still=True)
log('prévias em', PREVIA)
