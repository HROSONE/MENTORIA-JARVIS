"""Interiores atrás dos vidros (Blender Cycles): cada sala é uma caixa de 3,2 m vista de frente; o jogo reconstrói a profundidade a partir da foto.
uso: blender -b --python gerar_salas.py -- PASTA_SAIDA 0,1,2"""
import bpy,sys,random,math,os,glob
a=sys.argv[sys.argv.index('--')+1:]; OUT=a[0]; QUAIS=[int(x) for x in a[1].split(',')]; AM=int(a[2]) if len(a)>2 else 48
PH=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../videos/biblioteca3d/polyhaven/modelo')); W=3.2
def mat(c,r=.6,m=0,e=0):
    k=bpy.data.materials.new('m'); k.use_nodes=True; b=k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    return k
def cx(x,y,z,w,d,h,m,b=.006,rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2),rotation=(0,0,rz)); o=bpy.context.object; o.scale=(w,d,h); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if b: v=o.modifiers.new('b','BEVEL'); v.width=b; v.segments=2
    o.data.materials.append(m); return o
def cil(x,y,z,r,h,m,r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=r,radius2=r if r2 is None else r2,depth=h,location=(x,y,z+h/2)); o=bpy.context.object; [setattr(f,'use_smooth',len(f.vertices)==4) for f in o.data.polygons]; o.data.materials.append(m); return o
def bola(x,y,z,r,m,s=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=20,ring_count=12,location=(x,y,z)); o=bpy.context.object; o.scale=s; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def luz(x,y,z,f,c,t=.4,ry=0):
    l=bpy.data.lights.new('l','AREA'); l.energy=f; l.color=c; l.size=t; o=bpy.data.objects.new('l',l); o.location=(x,y,z); o.rotation_euler=(0,ry,0); bpy.context.scene.collection.objects.link(o)
def ph(n,x,y,z=0,rz=0,alt=None):
    f=glob.glob(f'{PH}/{n}/*.gltf')[0]; an=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); N=[o for o in bpy.data.objects if o not in an]; bpy.context.view_layer.update()
    P=[o.matrix_world@__import__('mathutils').Vector(c) for o in N if o.type=='MESH' for c in o.bound_box]; z0=min(p.z for p in P); h=max(p.z for p in P)-z0; s=alt/h if alt else 1
    e=bpy.data.objects.new('g',None); bpy.context.scene.collection.objects.link(e)
    for o in N:
        if o.parent is None: o.parent=e
    e.scale=(s,s,s); e.rotation_euler=(0,0,rz); e.location=(x,y,z-z0*s)
def quadro(x,z,w,h,R):
    cx(x,W-.03,z,w+.08,.03,h+.08,mat((.03,.025,.02),.4)); cx(x,W-.05,z+.04,w,.02,h,mat((R.random()*.6+.1,R.random()*.5+.1,R.random()*.5+.1),.7),0)
    for _ in range(4): cx(x+(R.random()-.5)*w*.6,W-.062,z+.08+R.random()*h*.5,w*(.1+R.random()*.25),.004,h*(.1+R.random()*.3),mat((R.random(),R.random()*.8,R.random()*.7),.7),0)
def caixa(par,piso,teto,rp=.5):
    p=mat(par,.8); cx(-W/2-.05,W/2,0,.1,W,W,p,0); cx(W/2+.05,W/2,0,.1,W,W,p,0); cx(0,W+.05,0,W+.2,.1,W,p,0); cx(0,W/2,-.1,W+.2,W,.1,mat(piso,rp),0); cx(0,W/2,W,W+.2,W,.1,mat(teto,.9),0); cx(0,W-.012,0,W,.02,.09,mat((.7,.68,.64),.5)); 
    for s in (-1,1): cx(s*(W/2-.012),W/2,0,.02,W,.09,mat((.7,.68,.64),.5))
def estante(x,y,w,h,n,m,conteudo,R,lado=0):
    """estante de n prateleiras; lado -1/1 = encostada nas paredes laterais"""
    d=.30
    def P(u,v): return (x+u,y+v) if not lado else (lado*(W/2-d/2)+(-lado)*0+ (v if False else 0)*1,y+u)
    def bx(u,v,z,ww,dd,hh,mm,b=.004):
        if lado: cx(lado*(W/2-d/2)-lado*(-v),y+u,z,dd,ww,hh,mm,b)
        else: cx(x+u,y+v,z,ww,dd,hh,mm,b)
    for u in (-w/2,w/2): bx(u,0,0,.035,d,h,m)
    for k in range(n+1): bx(0,0,k*(h-.03)/n+(.08 if k==0 else 0),w,d,.03,m)
    bx(0,d/2-.01,0,w,.012,h,m)
    for k in range(n): conteudo(bx,-w/2+.05,w/2-.05,k*(h-.03)/n+.03+(.08 if k==0 else 0),(h-.03)/n-.06,R,d)
PAL={'livro':[(.45,.05,.04),(.04,.10,.30),(.05,.22,.12),(.55,.38,.10),(.70,.62,.48),(.08,.08,.10),(.35,.10,.25),(.60,.22,.06),(.75,.72,.66)],'remedio':[(.85,.88,.9),(.10,.35,.65),(.75,.10,.10),(.12,.50,.35),(.9,.75,.2),(.8,.85,.88)],'tec':[(.03,.03,.035),(.75,.78,.8),(.05,.12,.35),(.8,.8,.82),(.4,.42,.45)]}
def livros(bx,a,b,z,h,R,d):
    u=a
    while u<b-.03:
        w=.018+R.random()*.035; hh=h*(.62+R.random()*.33)
        if R.random()<.07: u+=.06+R.random()*.08; continue
        bx(u+w/2,-.03+R.random()*.03,z,w*.93,.18,hh,mat((lambda c,f:[min(1,k*f) for k in c])(R.choice(PAL['livro']),.45+R.random()*.6),.55),.002); u+=w
def caixas(p,l0,l1):
    def f(bx,a,b,z,h,R,d):
        u=a
        while u<b-.06:
            w=l0+R.random()*(l1-l0); c=mat((lambda c,f:[min(1,k*f) for k in c])(R.choice(PAL[p]),.45+R.random()*.4),.35); hh=h*(.35+R.random()*.5); q=1+int(R.random()*3)
            for _ in range(q):
                if u>b-w: break
                bx(u+w/2,-.04,z,w*.92,.16,hh,c,.003); u+=w
            u+=R.random()*.05
    return f
def paes(bx,a,b,z,h,R,d):
    u=a+.05
    while u<b-.05: c=R.choice([(.55,.27,.08),(.62,.36,.14),(.42,.18,.05),(.70,.48,.22)]); w=.07+R.random()*.05; bx(u,-.03,z+.0,w*1.5,.16,w*.9,mat(c,.6),w*.4); u+=w*1.9
def roupas(bx,a,b,z,h,R,d):
    for k in range(3): bx(a+(b-a)*(k+.5)/3,-.02,z,(b-a)/3*.75,.22,.05+R.random()*.12,mat([.1+R.random()*.7]*1+[.1+R.random()*.6,.1+R.random()*.6],.9),.02)
def pendente(x,y,z,c=(1,.72,.42),f=26,m=None):
    cx(x,y,z+.1,.012,.012,W-z-.1,mat((.02,.02,.02),.5),0); cil(x,y,z,.16,.14,m or mat((.03,.03,.03),.4),.04); bola(x,y,z-.02,.05,mat(c,.5,0,9)); luz(x,y,z-.09,f,c,.2)
def spots(c,f,n=3):
    for k in range(n): x=(k-(n-1)/2)*1.0; cil(x,1.5,W-.05,.07,.05,mat((1,.95,.88),.5,0,7)); luz(x,1.5,W-.09,f,c,.3)
Q=(1,.76,.50); B=(1,.90,.78); F=(.90,.95,1)
def cena(i):
    R=random.Random(100+i); md=mat((.23,.12,.055),.45); mc=mat((.48,.31,.17),.45); br=mat((.82,.82,.80),.4); pt=mat((.025,.025,.03),.4)
    if i==0:                                                                      # livraria
        caixa((.34,.22,.13),(.24,.13,.06),(.75,.70,.62),.35); estante(0,W-.17,2.9,2.7,7,md,livros,R); estante(0,1.75,2.4,2.5,6,md,livros,R,-1); estante(0,1.75,2.4,2.5,6,md,livros,R,1); cx(.1,1.45,0,1.5,.7,.74,mc)
        for k in range(16): cx(-.5+(k%8)*.17,1.28+.3*(k//8),.74,.13,.19,.03+R.random()*.14,mat(R.choice(PAL['livro']),.5),.003,R.random()*.3)
        pendente(-.6,1.5,2.2); pendente(.75,1.5,2.2); luz(0,2.2,3.1,40,Q,1.6)
    elif i==1:                                                                    # padaria e café
        caixa((.62,.50,.36),(.30,.20,.12),(.80,.76,.70),.3); estante(0,W-.17,2.8,2.3,5,mc,paes,R); cx(0,1.55,0,2.5,.6,.95,md); cx(0,1.55,.95,2.6,.68,.05,mat((.75,.72,.68),.15)); cx(-.55,1.5,1.0,1.1,.5,.34,mat((.9,.85,.7),.2,0,.5),.02)
        for k in range(12): cx(-1.0+(k%6)*.18,1.24,1.02+.16*(k//6),.12,.1,.07,mat((.6,.33,.10),.6),.03)
        cx(.65,1.6,1.0,.5,.4,.42,mat((.6,.62,.64),.2,1),.03); cil(1.05,1.5,1.0,.05,.12,br); cil(.2,1.45,1.0,.04,.10,br); [pendente(x,1.5,2.15) for x in (-.9,0,.9)]; luz(0,2.4,3.1,36,Q,1.5); cx(0,W-.05,2.55,1.8,.03,.42,mat((.03,.035,.03),.8)); [cx(-.6+k*.3,W-.07,2.62+.1*(k%3),.2,.004,.02,mat((.9,.9,.85),.8),0) for k in range(5)]
    elif i==2:                                                                    # farmácia e eletrônicos: branca
        caixa((.86,.88,.88),(.62,.64,.64),(.9,.9,.9),.15); estante(0,W-.17,2.9,2.5,7,br,caixas('remedio',.05,.12),R); estante(0,1.75,2.3,2.2,6,br,caixas('remedio',.05,.11),R,-1); estante(0,1.75,2.3,2.2,6,br,caixas('tec',.07,.16),R,1); cx(.2,1.5,0,1.5,.55,.95,br,.03); cx(.2,1.21,.35,1.2,.02,.22,mat((.05,.45,.25),.3,0,.6)); cx(.5,1.5,.97,.36,.05,.28,pt)
        for y in (.9,2.1): cx(0,y,W-.04,1.8,.16,.03,mat((1,1,1),.5,0,6)); luz(0,y,W-.08,42,F,1.2)
    elif i==3:                                                                    # flores e feira
        caixa((.40,.52,.42),(.34,.27,.20),(.78,.78,.74),.4)
        for t,(y,z,n) in enumerate(((2.85,1.55,9),(2.45,1.0,9),(2.0,.5,9),(1.5,.02,8))):
            cx(0,y,0,2.9,.42,max(.03,z),mc)
            for k in range(n):
                x=-1.3+k*2.6/(n-1); c=R.choice([(.75,.05,.10),(.85,.45,.55),(.9,.7,.1),(.8,.8,.75),(.45,.12,.55),(.85,.3,.05)]); cil(x,y,z,.09,.2,mat(R.choice([(.6,.6,.6),(.35,.16,.09),(.15,.25,.22)]),.5),.12); ve=mat((.05,.20,.05),.7); fl=mat(c,.7)
                for _ in range(9): bola(x+(R.random()-.5)*.2,y+(R.random()-.5)*.18,z+.24+R.random()*.12,.05,ve,(1,1,.7))
                for _ in range(13): bola(x+(R.random()-.5)*.26,y+(R.random()-.6)*.2,z+.33+R.random()*.16,.032+R.random()*.015,fl)
        [pendente(x,1.3,2.3) for x in (-.8,.8)]; luz(0,1.9,3.1,60,B,1.8)
    elif i==4:                                                                    # moda
        caixa((.55,.52,.49),(.45,.40,.35),(.85,.85,.84),.25); estante(-.95,W-.17,.9,2.2,5,br,roupas,R); estante(.95,W-.17,.9,2.2,5,br,roupas,R); cx(0,W-.04,.3,.8,.03,2.0,mat((.75,.8,.85),.03,1))
        for s in (-1,1):
            cil(s*1.3,1.7,1.55,.012,.012,pt); cx(s*1.3,1.7,1.6,.02,2.0,.02,pt,0)
            for k in range(17): y=.75+k*.115; co=mat((R.choice([.03,.6,.25,.75,.12]),R.choice([.04,.55,.2,.1,.15]),R.choice([.06,.5,.12,.12,.35])),.9); cx(s*1.3,y,.72+R.random()*.15,.42,.05,.85,co,.03); 
        cx(0,1.6,0,.9,.9,.42,br); [cx(-.22+.44*(k%2),1.45+.35*(k//2),.42,.32,.26,.06+.06*R.random(),mat((R.random()*.6,R.random()*.5,R.random()*.6),.9),.02) for k in range(4)]; spots(B,34)
    elif i==5:                                                                    # saguão de prédio
        caixa((.52,.45,.38),(.60,.56,.50),(.85,.83,.80),.08); cx(-.6,W-.05,0,.95,.05,2.2,mat((.55,.56,.58),.18,1)); cx(-.6,W-.08,0,.01,.02,2.2,pt,0); cx(.75,2.6,0,1.1,.5,1.05,md); cx(.75,2.6,1.05,1.2,.58,.05,mat((.8,.78,.74),.1)); quadro(.75,1.5,.8,.6,R); ph('potted_plant_01',-1.35,2.5,0,0,1.1); spots(Q,30)
    elif i==6:                                                                    # sala com sofá
        caixa((.66,.58,.47),(.33,.20,.11),(.86,.84,.80),.35); ph('Sofa_01',-.1,2.45); cx(0,1.6,.003,2.4,1.5,.012,mat((.45,.22,.16),.95),0); quadro(-.55,1.55,.55,.75,R); quadro(.3,1.6,.8,.55,R); cil(1.3,2.7,0,.12,.03,pt); cx(1.3,2.7,0,.02,.02,1.5,pt,0); cil(1.3,2.7,1.42,.2,.26,mat((1,.80,.52),.8,0,2.6),.13); luz(1.2,2.5,1.4,22,Q,.3); cx(0,1.35,0,.9,.5,.36,md); pendente(0,1.6,2.5,Q,30); ph('potted_plant_01',-1.35,2.7,0,1,1.0)
    elif i==7:                                                                    # jantar
        caixa((.36,.44,.42),(.42,.29,.17),(.86,.85,.82),.3); ph('wooden_table_02',0,1.9); [ph('dining_chair_02',x,1.95,0,rz) for x,rz in ((-1.0,-1.57),(1.0,1.57))]; ph('vintage_cabinet_01',0,2.9); pendente(0,1.9,1.85,Q,40); luz(0,1.6,3.1,16,Q,1.4)
    elif i==8:                                                                    # quarto
        caixa((.45,.50,.58),(.36,.25,.16),(.86,.86,.86),.4); cx(-.15,2.3,0,1.7,1.7,.30,md); cx(-.15,2.25,.30,1.62,1.66,.22,mat((.75,.74,.72),.95),.07); cx(-.15,1.95,.50,1.66,1.1,.05,mat((.20,.28,.42),.95),.02); [cx(-.55+.8*k,2.92,.52,.62,.36,.14,mat((.85,.84,.82),.95),.06) for k in range(2)]; cx(-.15,W-.06,.2,1.8,.07,1.0,mat((.30,.27,.25),.9),.04); ph('ClassicNightstand_01',1.15,2.85); cil(1.15,2.85,.68,.06,.2,br); cil(1.15,2.85,.88,.15,.2,mat((1,.78,.48),.8,0,4),.1); luz(1.1,2.6,1.0,20,Q,.25); quadro(-.15,1.6,1.0,.5,R); luz(0,1.4,3.1,24,Q,.8)
    elif i==9:                                                                    # escritório
        caixa((.80,.81,.80),(.30,.33,.36),(.92,.92,.92),.5); estante(.7,W-.17,1.4,2.3,6,br,livros,R); ph('metal_office_desk',-.45,2.0,0,math.pi); cx(-.45,2.05,.80,.62,.04,.36,pt); cx(-.45,2.03,.82,.58,.01,.32,mat((.25,.5,.8),.4,0,1.4),0); ph('potted_plant_01',-1.3,2.85,0,.4,1.2)
        for x in (-.7,.7): cx(x,1.6,W-.04,.28,1.6,.03,mat((1,1,1),.5,0,4)); luz(x,1.6,W-.08,34,F,.9)
    elif i==10:                                                                   # sala com TV
        caixa((.24,.28,.33),(.27,.17,.10),(.80,.79,.78),.35); cx(0,2.95,0,1.9,.4,.45,md); cx(0,3.05,.62,1.4,.05,.8,pt); cx(0,3.02,.65,1.34,.01,.74,mat((.20,.42,.75),.4,0,1.8),0); ph('ArmChair_01',-.95,1.6,0,.7); ph('mid_century_lounge_chair',1.0,1.7,0,-.6); luz(0,2.7,1.0,8,(.5,.7,1),.8); pendente(.1,1.5,2.5,Q,34); quadro(-1.1,1.9,.5,.6,R); cx(0,1.5,.003,2.2,1.3,.012,mat((.55,.50,.42),.95),0)
    else:                                                                         # cozinha
        caixa((.78,.72,.60),(.52,.46,.38),(.88,.87,.85),.2); cx(0,2.9,0,W,.6,.88,mat((.16,.24,.24),.4)); cx(0,2.88,.88,W,.66,.04,mat((.80,.78,.75),.15)); cx(0,3.02,1.55,W,.34,.75,mat((.16,.24,.24),.4)); [cx(-1.6+.53*k,2.59,.05,.012,.02,.8,pt,0) for k in range(1,6)]; [cx(-1.6+.53*k,2.845,1.55,.012,.01,.75,pt,0) for k in range(1,6)]; cx(1.2,2.8,0,.75,.75,1.95,mat((.62,.64,.66),.25,1),.02)
        for k in range(7): cil(-1.3+k*.28,2.8,.92,.05,.12+.1*R.random(),mat((R.random(),R.random()*.6,R.random()*.4),.3))
        cx(-.2,1.5,0,1.5,.6,.9,mc); cx(-.2,1.5,.9,1.6,.7,.04,mat((.80,.78,.75),.15)); [pendente(x,1.5,2.0,Q,26) for x in (-.65,.25)]; luz(0,2.55,1.5,10,Q,1.2); luz(0,1.2,3.1,18,Q,1)
for i in QUAIS:
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; cena(i); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location=(0,-W,W/2); c.rotation_euler=(math.pi/2,0,0); c.data.angle=2*math.atan(.5); c.data.clip_start=.1; s.camera=c
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.20,1); s.render.engine='CYCLES'; s.cycles.samples=AM; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.view_settings.view_transform='Standard'; s.view_settings.exposure=float(os.environ.get('EXPO','-.4')); s.render.resolution_x=s.render.resolution_y=512; s.render.image_settings.file_format='PNG'; s.render.filepath=f'{OUT}/sala{i:02d}.png'; bpy.ops.render.render(write_still=True); print('SALA',i)
