# rascunho rápido de uma cena (sem luz calculada), só para conferir pose, movimento e câmera: rascunho.py -- cena quadros|a:b:passo larg alt saida.jpg [colunas]
import sys,os,bpy,glob,importlib,time
sys.path.insert(0,'/home/user/MENTORIA-JARVIS/videos/sete_dias_sem_dormir/blender'); import estudio as E
a=sys.argv[sys.argv.index('--')+1:]; [importlib.import_module(os.path.basename(f)[:-3]) for f in glob.glob(E.AQUI+'/cenas_*.py')]; f,n=E.CENAS[a[0]]; os.environ['SEM_PANO']=os.environ.get('SEM_PANO','1'); f('/tmp/claude-0/s/667494073717/scratchpad/quarto/cache'); s=bpy.context.scene; D=bpy.data
COR=dict(pele=(.80,.55,.42),camiseta=(.72,.05,.05),roupa=(.10,.16,.30),fio=(.10,.06,.04),cabelo=(.10,.06,.04),fio_cabelo=(.10,.06,.04),olho_hd=(.9,.9,.9),cornea=(.9,.9,.9),sapatos=(.85,.85,.85),dentes=(.95,.93,.88),lingua=(.7,.3,.3),mucosa=(.75,.4,.38),led=(1,.1,.08))
for m in D.materials:
    b=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None; c=COR.get(m.name.split('.')[0])
    if c is None and b: c=tuple(b.inputs['Base Color'].default_value)[:3] if not b.inputs['Base Color'].is_linked else ((.42,.27,.15) if 'madeira' in m.name or 'piso' in m.name else (.45,.45,.48))
    m.diffuse_color=(*(c or (.5,.5,.5)),1)
s.render.engine='BLENDER_WORKBENCH'; s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=int(a[2]),int(a[3]),100; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='TEXTURE'; sh.show_shadows=False; sh.show_cavity=True; sh.cavity_type='WORLD'; s.display.render_aa='5'; s.view_settings.view_transform='Standard'; s.view_settings.exposure=0; s.render.image_settings.file_format='JPEG'; s.render.use_motion_blur=False
for o in D.objects:
    if o.name.startswith(('penugem','colisor','teto','cabelo_curto')): o.hide_render=True
    for m in o.modifiers:
        if m.type=='SUBSURF': m.render_levels=min(m.render_levels,1 if o.name.startswith('corpo') else 0)
q=list(range(*[int(x) for x in a[1].split(':')])) if ':' in a[1] else [int(x) for x in a[1].split(',')]; t=time.time(); F=[]
for k in q: s.frame_set(k); s.render.filepath=f'{a[4][:-4]}_{k:04d}.jpg'; bpy.ops.render.render(write_still=True); F.append(s.render.filepath)
print('RASCUNHO',a[0],len(q),'quadros',round(time.time()-t,1),'s memória',[int(l.split()[1])//1024 for l in open('/proc/self/status') if l.startswith('VmHWM')],flush=True); open(a[4][:-4]+'.lista','w').write('\n'.join(F))
