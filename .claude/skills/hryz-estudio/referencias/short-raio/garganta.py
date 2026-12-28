from base import *
DY=.014
def ajusta(P):
    """leva a anatomia para dentro do corpo de vidro"""
    for n,o in P.items():
        o.matrix_world=M.Translation((0,DY,0))@o.matrix_world
    up(); ys=.045
    for n,o in P.items():
        if re.search(r'rib|sternum|manubrium|xiphoid|costal|clavicle|scapula|pulmao|coracao|sternal',n):
            f=.74; o.matrix_world=M.Translation((0,ys*(1-f),0))@M.Diagonal((.93,f,1,1))@o.matrix_world
        if re.search(r'frontal|parietal|occipital|temporal|sphenoid|ethmoid|vomer|nasal|lacrimal|palatine|zygomatic|maxilla|mandible|concha|tooth|cerebro|olho|incisor|canine|molar',n):
            c=V((0,-.04,1.60)); o.matrix_world=M.Translation(c)@M.Diagonal((.95,.95,.925,1))@M.Translation(-c)@o.matrix_world
        if re.search(r'cervical|atlas|axis',n): o.matrix_world=M.Translation((0,.0135,0))@o.matrix_world
    up()
# caminho do ar (y,z,raio_x,raio_yz)
NAR=[(-.152,1.594,.007,.006),(-.138,1.607,.008,.009),(-.110,1.612,.009,.011),(-.085,1.611,.011,.010),(-.066,1.602,.013,.009),(-.058,1.585,.014,.008),(-.055,1.562,.015,.0095),(-.055,1.540,.0155,.0115),(-.050,1.514,.011,.007)]
ESO=[(-.050,1.514,.011,.007),(-.045,1.495,.008,.0045),(-.040,1.465,.0075,.004),(-.030,1.43,.0075,.004),(-.018,1.39,.0075,.004),(-.008,1.33,.0075,.004)]
BOC=[(-.146,1.566,.014,.004),(-.128,1.572,.017,.007),(-.105,1.576,.017,.006),(-.082,1.574,.015,.006),(-.060,1.560,.013,.008)]
TRA=[(-.053,1.535,.010,.007),(-.064,1.520,.008,.007),(-.070,1.503,.0085,.0085),(-.068,1.475,.0085,.0085),(-.058,1.44,.0085,.0085),(-.045,1.40,.0085,.0085),(-.036,1.365,.0085,.0085)]
BR=[[(-.040,1.375,.008,.008,0),(-.034,1.355,.0065,.0065,s*.012),(-.026,1.33,.0055,.0055,s*.032)] for s in (1,-1)]
def curva(P,n=60):
    P=np.array([(list(p)+[0])[:5] for p in P]); t=np.linspace(0,1,len(P)); u=np.linspace(0,1,n); out=[]
    Pp=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    for a in u*(len(P)-1):
        i=min(int(a),len(P)-2); f=a-i; p0,p1,p2,p3=Pp[i:i+4]; out.append(.5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3))
    return np.array(out)
def tubo(nome,C,mais=0,n=22,tampa=True):
    c=curva(C); pos=[V((p[4],p[0],p[1])) for p in c]; VV,F=[],[]
    for i,p in enumerate(c):
        t=(pos[min(i+1,len(c)-1)]-pos[max(i-1,0)]).normalized(); x=V((1,0,0)); x=(x-t*x.dot(t)).normalized(); b=t.cross(x)
        for j in range(n): a=2*math.pi*j/n; VV.append(pos[i]+x*math.cos(a)*(p[2]+mais)+b*math.sin(a)*(p[3]+mais))
    for i in range(len(c)-1):
        for j in range(n): k=(j+1)%n; F.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    F.append(tuple(range(n))[::-1]); F.append(tuple((len(c)-1)*n+j for j in range(n)))
    me=D.meshes.new(nome); me.from_pydata(VV,[],F); me.validate(); return link(D.objects.new(nome,me))
def aplica(o):
    up(); me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; return o
def funde(L,vox):
    o=L[0]; 
    import bmesh; bm=bmesh.new()
    for q in L: bm.from_mesh(q.data)
    me=D.meshes.new('f'); bm.to_mesh(me); o.data=me
    for q in L[1:]: D.objects.remove(q)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=5; return aplica(o)
def carne(nome,cor,cor2,rug=.35):
    m,t,N,L=nomat(nome); b=N['Principled BSDF']; no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=260; no.inputs['Detail'].default_value=4; co=N.new('ShaderNodeTexCoord'); L.new(co.outputs['Object'],no.inputs['Vector'])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=srgb(cor); mx.inputs[7].default_value=srgb(cor2); L.new(no.outputs[0],mx.inputs['Factor']); L.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rug; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.0006; L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    b.inputs['Emission Color'].default_value=srgb(cor); b.inputs['Emission Strength'].default_value=.12; return m
RASGO=V((0,-.0435,1.541))      # parede de tras da garganta
def garganta(corte=True):
    fora=funde([tubo('a',NAR,.0032),tubo('b',ESO,.0028),tubo('c',BOC,.003),tubo('d',TRA,.0032)]+[tubo('e',b,.0028) for b in BR],.0011)
    dent=funde([tubo('a',[(-.166,1.590,.007,.006)]+NAR),tubo('b',ESO+[(-.004,1.30,.0075,.004)]),tubo('c',[(-.165,1.565,.014,.004)]+BOC),tubo('d',TRA)]+[tubo('e',b+[(-.018,1.30,.005,.005,b[-1][4]*1.6)]) for b in BR],.0011)
    fora.name='garganta'; b=fora.modifiers.new('d','BOOLEAN'); b.object=dent; b.operation='DIFFERENCE'; b.solver='EXACT'; aplica(fora)
    if corte:
        me=D.meshes.new('cx'); x0,x1,y0,y1,z0,z1=-.2,0,-.3,.2,1.365,1.75; me.from_pydata([(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); cx=link(D.objects.new('cx',me)); b=fora.modifiers.new('d','BOOLEAN'); b.object=cx; b.solver='EXACT'; aplica(fora); D.objects.remove(cx)
    D.objects.remove(dent); fora.data.materials.clear(); fora.data.materials.append(carne('mucosa',0xe0697a,0xb8404f)); [setattr(f,'use_smooth',True) for f in fora.data.polygons]; return fora
def rasgo(g):
    """cunha que abre o buraco; escala = quanto abriu"""
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); rng=np.random.default_rng(4)
    for v in bm.verts: v.co*=1+.16*math.sin(v.co.z*9+v.co.x*5)+rng.normal()*.03
    me=D.meshes.new('cunha'); bm.to_mesh(me); c=link(D.objects.new('cunha',me)); c.location=RASGO; c.hide_render=True; c.display_type='WIRE'
    b=g.modifiers.new('rasgo','BOOLEAN'); b.object=c; b.solver='EXACT'; me.materials.append(carne('borda',0xa81f2c,0x7d0f1c,.25)); g.data.materials.append(me.materials[0]); b.material_mode='TRANSFER'
    def abre(k): c.scale=(max(k,.01)*.014,max(k,.01)*.0125,max(k,.01)*.0125); g.modifiers['rasgo'].show_render=k>.02
    return c,abre
def vidro(cor=0x2468c8,rim=0xdff2ff,a0=.05,a1=.92,pot=1.7):
    m,t,N,L=nomat('vidro'); N.clear(); out=N.new('ShaderNodeOutputMaterial'); tr=N.new('ShaderNodeBsdfTransparent'); e=N.new('ShaderNodeEmission'); mx=N.new('ShaderNodeMixShader'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
    p=N.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=pot; L.new(lw.outputs['Facing'],p.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=a0; mr.inputs['To Max'].default_value=a1; L.new(p.outputs[0],mr.inputs['Value'])
    c=N.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].color=srgb(cor); c.color_ramp.elements[0].position=.7; c.color_ramp.elements[1].color=srgb(rim); c.color_ramp.elements[1].position=.98; L.new(lw.outputs['Facing'],c.inputs[0]); L.new(c.outputs[0],e.inputs[0]); L.new(mr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(e.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
    m.surface_render_method='BLENDED'; m.use_backface_culling=True; m.show_transparent_back=False; return m
def liso(nome,cor,rug=.45,emi=.1,alfa=1):
    m,t,N,L=nomat(nome); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=srgb(cor); b.inputs['Roughness'].default_value=rug; b.inputs['Emission Color'].default_value=srgb(cor); b.inputs['Emission Strength'].default_value=emi; return m
def raiox(corpo='vidro'):
    p=Pessoa(corpo); P=anatomia(p); ajusta(P); v=vidro()
    for o in p.m.values(): o.data.materials.clear(); o.data.materials.append(v); o.visible_shadow=False
    os_=liso('osso',0xe9dcc0,.5,.06); ca=liso('cart',0xa9c8dc,.5,.06); mt={'cerebro':liso('cer',0xe2a0a4),'pulmao':liso('pul',0xe88f98,.4),'coracao':liso('cor',0xb3202c,.3),'olho':liso('olh',0xf2f2ee,.15)}
    for n,o in P.items():
        o.data.materials.clear(); o.data.materials.append(next((m for k,m in mt.items() if k in n),ca if o.name.startswith('cart') else os_))
        if re.search('estomago|pancreas|figado|rim_|intestino',n): o.hide_render=True
    import bmesh
    for n,o in P.items():      # pedacinhos soltos longe do pulmao
        if 'pulmao' in n: bm=bmesh.new(); bm.from_mesh(o.data); W=o.matrix_world; bmesh.ops.delete(bm,geom=[v for v in bm.verts if (W@v.co).z<1.165],context='VERTS'); bm.to_mesh(o.data)
    return p,P

def inteiros(P):
    """cerebro e cranio viram pecas lisas e fechadas antes do corte (sem estilhacos)"""
    for pad,vox,it in ((r'cerebro',.0024,6),(r'frontal|parietal|occipital',.0013,3)):
        N=[n for n in P if re.search(pad,n)]; print('INTEIRO',pad,[(n,len(P[n].data.polygons)) for n in N])
        if not N: continue
        for n in N: P[n].data.transform(P[n].matrix_world); P[n].matrix_world=M()
        mat=P[N[0]].data.materials[0]; o=funde([P[n] for n in N],vox); o.modifiers.new('s','SMOOTH').iterations=it; aplica(o); o.data.materials.clear(); o.data.materials.append(mat)
        for f in o.data.polygons: f.use_smooth=True
        for n in N: P.pop(n)
        P[pad.split('|')[0]+'_todo']=o; print('  ->',len(o.data.polygons))
def meia(P,padrao):
    """corta no meio (tira x<0) e fecha a face do corte"""
    import bmesh
    for n,o in P.items():
        if not re.search(padrao,n): continue
        me=o.data; me.transform(o.matrix_world); o.matrix_world=M(); xs=[v.co.x for v in me.vertices]
        if min(xs)>=0: continue
        if max(xs)<=.002: o.hide_render=True; continue
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True)
        ed=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
        try: f=bmesh.ops.triangle_fill(bm,edges=ed,use_beauty=True,normal=(-1,0,0)); [setattr(q,'smooth',False) for q in f['geom'] if isinstance(q,bmesh.types.BMFace)]
        except Exception as e: print('fill',n,e)
        bm.to_mesh(me); bm.free(); me.update()
CABECA=r'cervical|atlas|axis|mandible|maxilla|hyoid|frontal|parietal|occipital|temporal|sphenoid|ethmoid|vomer|nasal|lacrimal|palatine|zygomatic|concha|cerebro|olho_d|tooth|incisor|canine|molar'
