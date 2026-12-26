"""TROPAS da Arena HRYZ (arte do dono): infantaria, atirador, canhão de cerco e titã. Cada robô é um conjunto de peças rígidas com junta no lugar certo.
uso: blender -b --python criar_robos.py -- [--previa pasta] [--res 1600x700] [--amostras 24]
Cor por vértice (RGBA): o alfa diz o que é a peça -> 0 = cor própria (metal, preto, amarelo), 0.5 = pintura do time, 1 = luz do time, 0.75 = luz própria (brasa, mísseis). Nível II e III: peças *_nv2 e *_nv3."""
import bpy,bmesh,math,sys,os
from mathutils import Vector as V, Matrix as Mx
A=os.path.dirname(os.path.abspath(__file__))+'/'; arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; op=lambda n,d:arg[arg.index(n)+1] if n in arg else d
D=bpy.data; bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context.scene; pi=math.pi
LEVE='--leve' in arg                                                                     # versão de celular: sem chanfro e com menos lados
T,L,B=.5,1.,.75                                                                             # time, luz do time, brasa
PI=((.80,.80,.80),T); PE=((.40,.40,.42),T); CL=((2.3,2.3,2.3),T); ME=((.060,.064,.072),0); MC=((.125,.13,.14),0); GA=((.27,.28,.29),0); PR=((.016,.017,.02),0); AM=((.62,.34,.03),0); LU=((1,1,1),L); BR=((1,.30,.04),B); MI=((.75,.04,.03),B); BO=((.028,.027,.026),0)
GASTO={id(PI):CL,id(PE):PI,id(ME):MC,id(MC):GA,id(BO):ME,id(PR):PR,id(AM):AM}
class Peca:
    def __init__(s,nome,piv,pai=None): s.nome=nome; s.piv=V(piv); s.pai=pai; s.v=[]; s.f=[]; s.c=[]
    def junta(s,b,cor,mx,ch,seg=1):
        gasto=set(); b.normal_update()
        if ch and not LEVE: r=bmesh.ops.bevel(b,geom=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.35],offset=ch,segments=seg,affect='EDGES',profile=.5); gasto=set(r['faces'])
        i0=len(s.v); ix={}
        for v in b.verts: ix[v]=i0+len(ix); s.v.append(mx@v.co)
        for f in b.faces: s.f.append([ix[v] for v in f.verts]); s.c.append(GASTO.get(id(cor),cor) if f in gasto else cor)
        b.free(); return s
    def cx(s,cor,c,t,r=(0,0,0),ch=.012): b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=t,verts=b.verts[:]); return s.junta(b,cor,Mx.Translation(c)@Mx.Rotation(r[2],4,'Z')@Mx.Rotation(r[1],4,'Y')@Mx.Rotation(r[0],4,'X'),min(ch,min(t)*.4))
    def cil(s,cor,c,r,h,eixo='z',n=10,r2=None,ch=.008,rot=0): b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=max(6,n//2) if LEVE else n,radius1=r,radius2=r if r2 is None else r2,depth=h); m={'z':Mx(),'x':Mx.Rotation(pi/2,4,'Y'),'y':Mx.Rotation(pi/2,4,'X')}[eixo]; return s.junta(b,cor,Mx.Translation(c)@Mx.Rotation(rot,4,'X')@m,min(ch,r*.3))
    def bola(s,cor,c,r,esc=(1,1,1),n=2): b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=n,radius=r); return s.junta(b,cor,Mx.Translation(c)@Mx.Diagonal((*esc,1)),0)
    def loft(s,cor,secs,ch=.014,mx=None):
        """armadura: seções (z, meia largura, meia fundura, corte do canto, desvio x, desvio y) empilhadas"""
        b=bmesh.new(); R=[]
        for q in secs:
            z,w,d,k,ox,oy=(list(q)+[0,0])[:6]; k=min(k,w*.95,d*.95); R.append([b.verts.new((ox+x,oy+y,z)) for x,y in ((-w+k,-d),(w-k,-d),(w,-d+k),(w,d-k),(w-k,d),(-w+k,d),(-w,d-k),(-w,-d+k))])
        for a,c in zip(R,R[1:]):
            for i in range(8): b.faces.new((a[i],a[(i+1)%8],c[(i+1)%8],c[i]))
        b.faces.new(R[0][::-1]); b.faces.new(R[-1]); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); return s.junta(b,cor,mx or Mx(),ch)
    def pronto(s,pasta):
        me=D.meshes.new(s.nome); me.from_pydata([tuple(v-s.piv) for v in s.v],[],s.f); at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); uv=me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            c,a=s.c[p.index]; n=p.normal; e=max(range(3),key=lambda i:abs(n[i])); i,j=((1,2),(0,2),(0,1))[e]
            for l in p.loop_indices: q=me.vertices[me.loops[l].vertex_index].co; at.data[l].color=(*c,a); uv.data[l].uv=(q[i]*.6,q[j]*.6)
        o=D.objects.new(s.nome,me); me.materials.append(MAT); C.collection.objects.link(o); pasta[s.nome]=o; o['piv']=tuple(s.piv)
        if s.pai: o.parent=pasta[s.pai]; o.location=s.piv-V(pasta[s.pai]['piv'])
        else: o.location=s.piv
        return o
MAT=D.materials.new('robo'); MAT.use_nodes=True; TODOS={}
espelho=lambda f:[f(1),f(-1)]
def pino(p,c,r,e=1): p.cil(MC,c,r,.03,'x',8); p.cil(PR,(c[0]+.017*e,c[1],c[2]),r*.55,.012,'x',6,ch=0)
# ================================================================ 1. INFANTARIA (1,6 m)
def infantaria():
    n='inf_'; P=TODOS; q=Peca(n+'quadril',(0,0,.74)); q.loft(PI,[(.60,.09,.10,.03,0,-.01),(.70,.17,.15,.05),(.80,.19,.15,.05)]); q.loft(PE,[(.55,.07,.05,.02,0,-.13),(.78,.12,.05,.02,0,-.15)]); q.cil(PR,(0,0,.84),.13,.14,n=12); q.cil(ME,(0,0,.86),.15,.03,n=12); [q.cil(ME,(.19*e,0,.71),.075,.08,'x') for e in(1,-1)]; q.pronto(P)
    t=Peca(n+'tronco',(0,0,.86),n+'quadril'); t.loft(PI,[(.90,.19,.17,.07),(1.02,.31,.26,.10,0,-.01),(1.20,.385,.30,.13,0,-.01),(1.36,.35,.27,.13,0,.01),(1.46,.23,.20,.09,0,.04)],.018); t.loft(PE,[(.92,.12,.06,.03,0,-.20),(1.03,.17,.05,.03,0,-.27),(1.10,.16,.03,.02,0,-.29)]); t.loft(PI,[(1.10,.17,.03,.02,0,-.295),(1.20,.21,.03,.02,0,-.305),(1.25,.19,.02,.015,0,-.29)]); t.cx(MC,(0,-.315,1.07),(.10,.02,.025))
    for e in(1,-1): t.cil(MC,(.22*e,-.255,1.14),.035,.05,'y',8); t.cx(PR,(.26*e,-.20,1.33),(.09,.05,.05),(0,0,.3*e)); t.cil(ME,(.20*e,.22,1.50),.085,.20,'y',12); t.cil(GA,(.20*e,.11,1.50),.092,.03,'y',12); t.cil(PR,(.20*e,.33,1.50),.06,.02,'y',10,ch=0); t.cil(PR,(.37*e,.0,1.28),.12,.10,'x',12)
    t.cx(ME,(0,.27,1.22),(.34,.12,.36)); t.cx(PI,(0,.33,1.24),(.26,.05,.26)); [t.cx(PR,(0,.36,1.16+.05*i),(.18,.01,.022),ch=0) for i in range(4)]
    # cabeça de domo, enterrada entre os ombros, com um olho só
    t.loft(PI,[(1.26,.13,.12,.05,0,-.20),(1.38,.175,.17,.07,0,-.18),(1.50,.16,.16,.07,0,-.14),(1.585,.09,.10,.05,0,-.10)],.016); t.cx(PI,(0,-.17,1.565),(.05,.27,.05)); t.loft(PR,[(1.29,.10,.03,.02,0,-.325),(1.36,.125,.03,.03,0,-.335),(1.44,.105,.03,.03,0,-.31)],.006); t.cil(ME,(0,-.365,1.375),.052,.03,'y',14); t.cil(LU,(0,-.385,1.375),.040,.02,'y',14,ch=.006); t.loft(ME,[(1.23,.08,.04,.02,0,-.30),(1.29,.10,.03,.02,0,-.33)]); [t.cil(ME,(.175*e,-.17,1.38),.06,.03,'x',12) for e in(1,-1)]; t.pronto(P)
    for e,l in ((-1,'D'),(1,'E')):
        a=Peca(n+'braco'+l,(.47*e,.0,1.28),n+'tronco'); a.loft(PI,[(1.10,.11,.13,.05,.56*e),(1.22,.155,.185,.07,.55*e),(1.36,.145,.175,.07,.52*e),(1.44,.08,.11,.05,.48*e)],.018); a.cx(PE,(.60*e,0,1.115),(.20,.30,.035)); a.cx(AM,(.60*e,-.158,1.30),(.10,.02,.03),(0,.5*e,0)); a.cx(AM,(.60*e,-.163,1.24),(.07,.02,.025),(0,.5*e,0)); pino(a,(.707*e,.05,1.22),.032,e); a.cil(PR,(.56*e,0,1.06),.062,.18); a.cil(ME,(.56*e,0,1.05),.072,.05); a.cil(ME,(.56*e,0,.97),.07,.15,'x',10); a.pronto(P)
        f=Peca(n+'mao'+l,(.56*e,0,.97),n+'braco'+l); f.loft(PI,[(.66,.075,.085,.03,.57*e),(.80,.095,.115,.035,.575*e),(.93,.085,.095,.03,.57*e)]); f.cx(PE,(.665*e,0,.80),(.03,.15,.20)); f.cx(ME,(.56*e,-.01,.625),(.10,.11,.07)); [f.cx(MC,(.56*e+.028*(i-1.5),-.055,.585),(.024,.05,.065),(.35,0,0),.006) for i in range(4)]
        if e<0:                                                                             # lâmina de energia presa no antebraço
            f.cx(ME,(-.60,-.125,.80),(.09,.06,.24)); f.cx(MC,(-.60,-.135,.67),(.10,.07,.05)); b=bmesh.new(); k=[(-.045,.66),(.035,.66),(.035,.16),(-.045,.02)]; fr=[b.verts.new((-.60+.014,-.135+x-.0,z)) for x,z in k]; tr=[b.verts.new((-.60-.014,-.135+x,z)) for x,z in k]; b.faces.new(fr); b.faces.new(tr[::-1]); [b.faces.new((fr[i],tr[i],tr[(i+1)%4],fr[(i+1)%4])) for i in range(4)]; bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); f.junta(b,LU,Mx(),.006); f.cx(ME,(-.60,-.14,.43),(.034,.022,.40),ch=.004)
        else:                                                                               # escudo facetado
            for y,g in ((-.20,.35),(0,0),(.20,-.35)): f.cx(ME,(.735-abs(g)*.10,y,.80),(.035,.225,.86-abs(g)*.45),(0,0,-g),.012); f.cx(MC,(.757-abs(g)*.10,y,.80),(.02,.165,.74-abs(g)*.45),(0,0,-g),.01)
            f.cx(PI,(.775,0,.84),(.02,.13,.34)); f.cx(AM,(.788,0,.88),(.012,.05,.12)); f.cx(ME,(.68,0,.82),(.10,.10,.12))
        f.pronto(P)
        c=Peca(n+'coxa'+l,(.18*e,0,.70),n+'quadril'); c.cil(PR,(.19*e,0,.68),.075,.13); c.loft(PI,[(.44,.085,.10,.03,.20*e,-.01),(.56,.115,.13,.045,.205*e,-.01),(.68,.10,.115,.045,.205*e)]); c.cx(PE,(.205*e,-.135,.58),(.13,.03,.13)); pino(c,(.32*e,0,.60),.03,e); c.cil(ME,(.20*e,0,.41),.075,.15,'x',10); c.pronto(P)
        k=Peca(n+'canela'+l,(.20*e,0,.41),n+'coxa'+l); k.loft(PI,[(.09,.09,.10,.03,.21*e,.01),(.20,.125,.14,.045,.21*e,.01),(.33,.105,.12,.04,.21*e)]); k.loft(PI,[(.32,.07,.04,.02,.205*e,-.12),(.41,.085,.05,.025,.205*e,-.13),(.48,.06,.03,.02,.205*e,-.11)]); k.cx(PE,(.21*e,-.142,.22),(.12,.025,.13)); pino(k,(.335*e,.02,.22),.028,e); k.cil(ME,(.21*e,.01,.09),.055,.17,'x',8); k.pronto(P)
        p=Peca(n+'pe'+l,(.21*e,.01,.09),n+'canela'+l); p.loft(PI,[(.0,.115,.19,.04,.215*e,-.05),(.06,.115,.18,.04,.215*e,-.05),(.13,.075,.09,.03,.215*e,-.01)]); p.cx(ME,(.215*e,-.215,.045),(.17,.07,.075)); p.cx(MC,(.215*e,-.253,.045),(.045,.02,.07)); p.pronto(P)
    v=Peca(n+'nv2',(0,0,.86),n+'tronco'); [v.loft(GA,[(1.42,.035,.05,.015,.56*e,.0),(1.50,.03,.04,.01,.59*e),(1.62,.006,.008,.002,.64*e,.03)],.004) for e in(1,-1)]; v.loft(AM,[(1.55,.025,.10,.008,0,-.12),(1.64,.012,.07,.004,0,-.07),(1.70,.004,.02,.001,0,-.0)],.003); v.pronto(P)
    v=Peca(n+'nv3',(0,0,.86),n+'tronco'); [v.loft(LU,[(1.30,.012,.06,.004,.20*e,.40),(1.55,.012,.09,.004,.34*e,.46),(1.86,.004,.01,.001,.52*e,.56)],0) for e in(1,-1)]; [v.cx(ME,(.20*e,.36,1.32),(.07,.10,.12)) for e in(1,-1)]; v.pronto(P)
# ================================================================ 2. ATIRADOR (1,8 m, esguio)
def atirador():
    n='ati_'; P=TODOS; q=Peca(n+'quadril',(0,0,.93)); q.loft(PI,[(.80,.05,.07,.02,0,-.01),(.90,.12,.11,.04),(.98,.14,.11,.04)]); q.cx(PE,(0,-.115,.90),(.09,.03,.13)); q.cil(PR,(0,0,1.02),.085,.14,n=12); [q.cil(ME,(0,0,1.0+.035*i),.095,.015,n=12) for i in range(3)]; [q.cil(ME,(.14*e,0,.91),.055,.07,'x') for e in(1,-1)]; q.pronto(P)
    t=Peca(n+'tronco',(0,0,1.03),n+'quadril'); t.loft(PI,[(1.07,.10,.10,.04),(1.16,.15,.14,.05,0,-.01),(1.30,.225,.175,.07,0,-.015),(1.42,.215,.155,.07),(1.49,.12,.11,.05,0,.01)],.014); t.loft(PE,[(1.12,.085,.03,.015,0,-.135),(1.22,.105,.03,.015,0,-.165)]); t.cx(LU,(0,-.20,1.185),(.085,.012,.032),ch=.004)
    for e in(1,-1): t.loft(PI,[(1.26,.08,.03,.02,.105*e,-.175),(1.39,.095,.03,.02,.11*e,-.165),(1.43,.07,.02,.015,.10*e,-.14)]); t.cil(AM,(.12*e,-.205,1.36),.022,.02,'y',8); t.cil(PR,(.235*e,0,1.37),.07,.09,'x',10); t.cil(ME,(.15*e,.21,1.40),.075,.02,'x',12)
    t.cil(MC,(0,.21,1.40),.085,.40,'x',12); t.cil(AM,(.12,.21,1.40),.088,.03,'x',12); t.cil(AM,(-.12,.21,1.40),.088,.03,'x',12); t.cx(ME,(0,.16,1.28),(.20,.10,.20)); t.cil(PR,(0,0,1.51),.06,.08)
    t.loft(PI,[(1.53,.055,.065,.02,0,-.05),(1.60,.095,.115,.035,0,-.03),(1.70,.105,.125,.045,0,-.01),(1.78,.075,.09,.04,0,.01),(1.805,.035,.05,.02,0,.015)],.012); t.cx(PR,(0,-.135,1.665),(.18,.04,.062)); t.cx(LU,(0,-.157,1.667),(.155,.012,.034),ch=.004); t.loft(PE,[(1.52,.03,.03,.01,0,-.125),(1.62,.06,.03,.015,0,-.135)])
    for e,h in ((1,.24),(-1,.24)): t.cil(ME,(.112*e,.0,1.675),.05,.035,'x',12); t.cil(MC,(.132*e,0,1.675),.028,.02,'x',8); t.cx(ME,(.118*e,.03,1.70+h/2+.03),(.009,.009,h),(.12,.10*e,0),0); t.cx(MC,(.118*e+.012*e,.045,1.70+h+.03),(.014,.014,.03),(.12,.1*e,0),0)
    t.pronto(P)
    for e,l in ((-1,'D'),(1,'E')):
        a=Peca(n+'braco'+l,(.29*e,0,1.37),n+'tronco'); a.loft(PI,[(1.24,.055,.085,.03,.36*e),(1.33,.085,.115,.04,.345*e),(1.42,.080,.105,.04,.32*e),(1.465,.045,.06,.025,.30*e)],.012); a.cx(AM,(.365*e,-.108,1.36),(.05,.012,.045),(0,.4*e,0)); a.cil(PR,(.33*e,0,1.20),.04,.18); a.cil(ME,(.335*e,0,1.10),.05,.09,'x',10); a.pronto(P)
        f=Peca(n+'mao'+l,(.335*e,0,1.10),n+'braco'+l)                                       # antebraço para a frente, com a arma
        f.cx(PI,(.345*e,-.11,1.085),(.115,.24,.13)); f.cx(PE,(.345*e,-.11,1.158),(.075,.18,.02)); f.cx(ME,(.345*e,-.26,1.06),(.085,.14,.12)); f.cx(ME,(.345*e,-.34,1.075),(.10,.30,.105)); f.cx(MC,(.345*e,-.33,1.135),(.05,.26,.03)); f.cx(BR,(.345*e+.052*e,-.36,1.075),(.012,.16,.035),ch=.003); f.cx(BR,(.345*e-.052*e,-.36,1.075),(.012,.16,.035),ch=.003); f.cil(MC,(.345*e,-.53,1.08),.032,.13,'y',10); f.cil(ME,(.345*e,-.585,1.08),.042,.04,'y',10); f.cil(BR,(.345*e,-.608,1.08),.022,.012,'y',10,ch=0); f.cx(ME,(.345*e,-.25,.975),(.045,.06,.09),(.2,0,0)); f.pronto(P)
        c=Peca(n+'coxa'+l,(.13*e,0,.91),n+'quadril'); c.cil(PR,(.15*e,-.01,.88),.055,.10); c.loft(PI,[(.60,.055,.065,.02,.155*e,-.06),(.74,.08,.095,.03,.16*e,-.04),(.88,.07,.085,.03,.16*e,-.01)]); c.cx(PE,(.16*e,-.135,.74),(.08,.02,.14),(-.15,0,0)); c.cil(ME,(.155*e,-.06,.56),.06,.12,'x',10); c.cil(MC,(.22*e,-.06,.56),.035,.02,'x',8); c.pronto(P)
        k=Peca(n+'canela'+l,(.155*e,-.06,.56),n+'coxa'+l); k.loft(PI,[(.50,.06,.05,.02,.155*e,-.10),(.58,.062,.05,.02,.155*e,-.12),(.64,.04,.03,.015,.155*e,-.10)]); k.cil(PR,(.155*e,-.01,.46),.035,.16,rot=.35); k.loft(PI,[(.15,.042,.05,.015,.155*e,.05),(.30,.062,.075,.022,.155*e,.045),(.43,.05,.06,.02,.155*e,.02)]); k.cx(PE,(.155*e,-.032,.29),(.07,.02,.16)); k.cil(ME,(.155*e,.05,.12),.048,.10,'x',10); k.pronto(P)
        p=Peca(n+'pe'+l,(.155*e,.05,.12),n+'canela'+l); p.loft(PI,[(.03,.05,.07,.02,.155*e,.0),(.10,.045,.06,.02,.155*e,.02)]); [p.loft(PI,[(.0,.028,.085,.01,(.155+d*.045)*e,-.115),(.045,.026,.08,.01,(.155+d*.045)*e,-.11),(.065,.018,.04,.008,(.155+d*.045)*e,-.08)],.006) for d in(-1,1)]; p.cx(ME,(.155*e,.10,.025),(.05,.09,.045)); [p.cx(MC,((.155+d*.045)*e,-.205,.018),(.035,.02,.03),ch=.004) for d in(-1,1)]; p.pronto(P)
    v=Peca(n+'nv2',(0,0,1.03),n+'tronco'); [v.loft(GA,[(1.44,.022,.05,.008,.35*e),(1.52,.018,.04,.006,.38*e),(1.62,.004,.006,.001,.43*e,.03)],.003) for e in(1,-1)]; v.cx(AM,(0,-.17,1.755),(.06,.02,.05),(.4,0,0)); v.pronto(P)
    v=Peca(n+'nv3',(0,0,1.03),n+'tronco'); [v.loft(LU,[(1.34,.008,.05,.003,.14*e,.30),(1.58,.008,.08,.003,.30*e,.34),(1.90,.003,.01,.001,.48*e,.42)],0) for e in(1,-1)]; v.pronto(P)
# ================================================================ 3. CANHÃO DE CERCO (tanque, 2,3 m de comprimento)
def canhao():
    n='can_'; P=TODOS; c=Peca(n+'casco',(0,0,.45)); c.loft(PI,[(.24,.36,.62,.10),(.46,.44,.80,.14,0,.02),(.66,.40,.66,.12,0,.05),(.74,.32,.50,.10,0,.06)],.02); c.loft(PI,[(.30,.20,.10,.04,0,-.72),(.50,.25,.10,.05,0,-.74),(.66,.18,.08,.03,0,-.62)],.014); c.cx(ME,(0,-.825,.52),(.30,.04,.13)); c.cx(LU,(-.03,-.848,.525),(.19,.014,.045),ch=.004); c.cx(AM,(.115,-.848,.525),(.035,.014,.045),ch=.004); [c.cx(ME,(.30*e,-.80,.34),(.09,.08,.14)) for e in(1,-1)]
    c.cil(ME,(0,.05,.76),.36,.08,n=18); c.cx(ME,(0,.80,.52),(.50,.16,.26)); [c.cil(PR,(.13*e,.90,.56),.055,.06,'y',10) for e in(1,-1)]
    for e in(1,-1):
        for y0,cp,rd in ((-.60,.50,2),(.42,1.02,4)):                                         # lagarta curta na frente e comprida atrás
            r=.225; x=.64*e; c.cx(PR,(x,y0,r),(.17,cp-.18,.30)); per=2*(cp-2*r)+2*pi*r; N=max(12,int(per/(.17 if LEVE else .095)))
            for i in range(N):
                s=per*i/N; g=cp-2*r
                if s<g: y,z,a=y0-g/2+s,0,0
                elif s<g+pi*r: q=(s-g)/r; y,z,a=y0+g/2+math.sin(q)*r,r-math.cos(q)*r,q
                elif s<2*g+pi*r: y,z,a=y0+g/2-(s-g-pi*r),2*r,pi
                else: q=(s-2*g-pi*r)/r; y,z,a=y0-g/2-math.sin(q)*r,r+math.cos(q)*r,pi+q
                c.cx(BO,(x,y,z+.0+.02*math.cos(a)),(.27,.14 if LEVE else .078,.055),(a,0,0),.010)
            for i in range(rd): y=y0-(cp/2-r)+(cp-2*r)*i/max(1,rd-1); R=.165 if i in(0,rd-1) else .12; c.cil(ME,(x+.10*e,y,r if R>.15 else .15),R,.08,'x',14); c.cil(MC,(x+.145*e,y,r if R>.15 else .15),R*.45,.03,'x',10)
            c.loft(PI,[(.37,.165,cp/2+.0,.05,x-.0*e,y0),(.50,.175,cp/2+.03,.06,x,y0),(.575,.13,cp/2-.06,.05,x-.02*e,y0)],.018); c.cx(PE,(x+.166*e,y0,.40),(.03,cp*.80,.17)); [c.cil(MC,(x+.184*e,y0+d*cp*.32,.44),.022,.02,'x',6) for d in(-1,1)]
        c.cx(AM,(.815*e,.42,.42),(.012,.16,.04),ch=.002)
    c.pronto(P)
    t=Peca(n+'torre',(0,.05,.80),n+'casco'); t.loft(PI,[(.80,.30,.36,.12,0,.05),(.92,.42,.50,.18,0,.05),(1.14,.38,.44,.17,0,.08),(1.26,.24,.28,.10,0,.12)],.022); t.loft(ME,[(.84,.16,.14,.04,0,-.42),(1.16,.17,.12,.04,0,-.40),(1.24,.12,.14,.04,0,-.28)],.016)
    for e in(1,-1): t.cx(PI,(.43*e,.14,1.02),(.10,.34,.24)); [t.cx(AM,(.483*e,.06+.07*i,1.02),(.012,.035,.13),ch=.002) for i in range(3)]; t.cx(AM,(.31*e,-.30,1.03),(.012,.16,.035),(.5,0,.62*e),.002); t.cx(AM,(.33*e,-.27,.96),(.012,.12,.03),(.5,0,.62*e),.002); t.cil(MC,(.27*e,-.36,1.14),.02,.03,'y',6)
    t.cil(ME,(0,.10,1.28),.17,.05,n=14); t.loft(PI,[(1.29,.10,.09,.03,0,.05),(1.38,.115,.10,.03,0,.05),(1.42,.09,.07,.02,0,.06)],.012); t.cx(PR,(0,-.05,1.355),(.16,.03,.065)); t.cx(LU,(0,-.066,1.355),(.13,.012,.045),ch=.004); t.cil(MC,(.28,.40,1.28),.03,.06,n=8); t.cx(ME,(.28,.40,1.52),(.010,.010,.46),ch=0); t.pronto(P)
    b=Peca(n+'cano',(0,-.40,1.02),n+'torre'); b.cil(MC,(0,-.52,1.02),.165,.16,'y',14); b.cil(ME,(0,-.85,1.02),.118,.62,'y',14)
    for i in range(3): b.cil(AM if i%2==0 else PR,(0,-.70-.09*i,1.02),.121,.05,'y',14,ch=0)
    b.cil(MC,(0,-1.18,1.02),.155,.18,'y',14); b.cil(ME,(0,-1.29,1.02),.165,.07,'y',14); b.cil(PR,(0,-1.332,1.02),.105,.02,'y',14,ch=0); b.pronto(P)
    v=Peca(n+'nv2',(0,.05,.80),n+'torre'); [v.loft(GA,[(1.10,.05,.20,.02,.42*e,.05),(1.22,.04,.17,.015,.46*e,.05),(1.36,.008,.05,.003,.54*e,.12)],.006) for e in(1,-1)]; v.pronto(P)
    v=Peca(n+'nv3',(0,.05,.80),n+'torre'); [v.loft(LU,[(1.12,.014,.10,.004,.26*e,.52),(1.40,.014,.12,.004,.36*e,.60),(1.72,.004,.01,.001,.50*e,.74)],0) for e in(1,-1)]; v.cil(LU,(0,-1.05,1.02),.128,.03,'y',14,ch=0); v.pronto(P)
# ================================================================ 4. TITÃ DE VANGUARDA (3,1 m)
def tita():
    n='tit_'; P=TODOS; q=Peca(n+'quadril',(0,0,1.36)); q.loft(PI,[(1.10,.13,.16,.05,0,-.02),(1.28,.29,.24,.09),(1.44,.33,.25,.09)],.022); q.loft(PE,[(1.02,.09,.06,.03,0,-.20),(1.40,.17,.07,.03,0,-.24)],.016); q.cil(PR,(0,0,1.52),.25,.24,n=14); [q.cil(ME,(0,0,1.47+.07*i),.27,.035,n=14) for i in range(3)]; [q.cil(ME,(.33*e,0,1.29),.14,.15,'x',12) for e in(1,-1)]; q.pronto(P)
    t=Peca(n+'tronco',(0,0,1.56),n+'quadril'); t.loft(PI,[(1.62,.33,.28,.12),(1.80,.52,.42,.17,0,-.02),(2.10,.66,.50,.21,0,-.03),(2.36,.62,.46,.21,0,.0),(2.52,.40,.33,.14,0,.06)],.03); t.loft(PE,[(1.60,.17,.06,.03,0,-.30),(1.78,.24,.05,.03,0,-.42),(1.86,.20,.03,.02,0,-.46)],.016)
    for e in(1,-1): t.loft(PI,[(1.92,.19,.06,.04,.25*e,-.47),(2.14,.25,.06,.05,.27*e,-.50),(2.32,.22,.05,.04,.27*e,-.44)],.02); t.cx(AM,(.30*e,-.555,2.20),(.13,.02,.035),(0,.5*e,0)); t.cil(MC,(.42*e,-.44,1.96),.055,.06,'y',10); t.cil(PR,(.62*e,0,2.22),.20,.18,'x',14); t.cx(MC,(.33*e,-.37,2.42),(.13,.10,.08),(0,0,0)); t.cil(PR,(.33*e,-.425,2.42),.025,.02,'y',8,ch=0)
    t.cil(ME,(0,-.50,2.02),.155,.10,'y',18); t.cil(MC,(0,-.55,2.02),.135,.04,'y',18); t.cil(LU,(0,-.575,2.02),.105,.03,'y',18,ch=.012); t.cx(ME,(0,.46,2.06),(.60,.20,.62)); t.cx(PI,(0,.56,2.10),(.46,.06,.46)); [t.cil(ME,(.16*e,.60,1.98),.07,.10,'y',10) for e in(1,-1)]
    t.loft(PI,[(2.38,.22,.05,.03,0,-.30),(2.56,.25,.06,.04,0,-.24)],.016) if False else None
    for i in range(7): a=pi*(i/6)-pi; t.cx(PI,(math.cos(a)*.30,.02+math.sin(a)*-.0+(.27-abs(math.cos(a))*.10),2.52),(.17,.10,.24),(0,0,a+pi/2)) if False else None
    [t.cx(PI,(.27*e,-.06,2.54),(.09,.40,.20),(0,.18*e,0)) for e in(1,-1)]; t.cx(PI,(0,.17,2.60),(.50,.10,.24))
    t.loft(PI,[(2.36,.10,.10,.04,0,-.24),(2.46,.135,.14,.05,0,-.22),(2.60,.14,.15,.06,0,-.18),(2.70,.085,.11,.04,0,-.13)],.016); t.cx(PI,(0,-.20,2.665),(.045,.24,.06)); t.cx(PR,(0,-.345,2.555),(.20,.04,.085)); [t.cx(LU,(.052*e,-.368,2.56),(.075,.012,.026),(0,-.30*e,0),.003) for e in(1,-1)]; t.loft(PE,[(2.36,.05,.04,.02,0,-.34),(2.50,.085,.04,.02,0,-.355)],.01); [t.cx(PR,(0,-.40,2.40+.035*i),(.07,.01,.014),ch=0) for i in range(3)]
    for e in(1,-1):                                                                         # lança-mísseis
        m=Mx.Translation((.52*e,.06,2.86))@Mx.Rotation(-.10*e,4,'Z'); b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=(.40,.46,.36),verts=b.verts[:]); t.junta(b,PE,m,.06); b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=(.34,.05,.30),verts=b.verts[:]); t.junta(b,ME,m@Mx.Translation((0,-.235,0)),.02)
        for x in(-1,1):
            for z in(-1,1): w=m@V((.08*x,-.27,.072*z)); t.cil(PR,w,.062,.03,'y',12,ch=0); t.cil(MI,w+V((0,-.012,0)),.046,.04,'y',12,r2=.030,ch=0)
        t.cil(ME,(.52*e,.08,2.62),.09,.20,n=10)
    t.pronto(P)
    for e,l in ((-1,'D'),(1,'E')):
        a=Peca(n+'braco'+l,(.80*e,0,2.22),n+'tronco'); a.loft(PI,[(1.92,.17,.22,.08,.96*e),(2.10,.255,.31,.12,.94*e),(2.34,.255,.30,.13,.88*e),(2.52,.15,.20,.09,.80*e)],.03); a.cil(GA,(.78*e,0,2.26),.33,.05,'x',16); a.cx(PE,(1.0*e,0,1.95),(.32,.46,.05)); a.cx(AM,(1.0*e,-.29,2.26),(.13,.02,.05),(0,.5*e,0)); pino(a,(1.19*e,.05,2.12),.05,e); a.cil(PR,(.96*e,0,1.86),.11,.28); a.cil(ME,(.96*e,0,1.72),.13,.26,'x',12); a.pronto(P)
        f=Peca(n+'mao'+l,(.96*e,0,1.72),n+'braco'+l); f.loft(PI,[(1.16,.15,.18,.05,.98*e,-.03),(1.34,.20,.235,.07,.99*e,-.03),(1.60,.175,.20,.06,.98*e,-.01)],.024); f.cx(PE,(1.185*e,-.03,1.38),(.05,.30,.34)); [f.cx(AM,(1.215*e,-.12+.08*i,1.27),(.012,.04,.09),(.5,0,0),.002) for i in range(3)]; f.cx(PI,(.98*e,-.25,1.40),(.22,.04,.28)); f.cx(ME,(.97*e,-.03,1.10),(.20,.22,.14)); [f.cx(MC,(.97*e+.052*(i-1.5),-.13,1.02),(.046,.10,.15),(.4,0,0),.012) for i in range(4)]; f.cx(MC,(.86*e,-.10,1.05),(.05,.10,.12),(.3,0,0)); f.pronto(P)
        c=Peca(n+'coxa'+l,(.32*e,0,1.27),n+'quadril'); c.cil(PR,(.34*e,0,1.20),.13,.20); c.loft(PI,[(.78,.15,.18,.05,.37*e,-.02),(1.00,.205,.23,.08,.38*e,-.02),(1.22,.18,.20,.08,.38*e)],.024); c.cx(PE,(.38*e,-.245,1.02),(.24,.05,.24)); pino(c,(.585*e,0,1.05),.05,e); c.cil(ME,(.37*e,0,.73),.13,.28,'x',12); c.pronto(P)
        k=Peca(n+'canela'+l,(.37*e,0,.73),n+'coxa'+l); k.loft(PI,[(.17,.17,.19,.05,.39*e,.02),(.36,.225,.25,.08,.39*e,.02),(.60,.185,.21,.07,.39*e)],.026); k.loft(PI,[(.58,.12,.07,.03,.38*e,-.21),(.74,.15,.08,.04,.38*e,-.24),(.86,.10,.05,.03,.38*e,-.20)],.018); k.cx(PE,(.39*e,-.25,.40),(.22,.04,.24)); pino(k,(.61*e,.04,.38),.05,e); k.cil(ME,(.39*e,.02,.17),.10,.32,'x',10); k.pronto(P)
        p=Peca(n+'pe'+l,(.39*e,.02,.17),n+'canela'+l); p.loft(PI,[(.0,.21,.33,.07,.40*e,-.07),(.11,.21,.31,.07,.40*e,-.07),(.24,.14,.16,.05,.40*e,.0)],.024); p.cx(ME,(.40*e,-.37,.08),(.30,.12,.14)); p.cx(MC,(.40*e,-.435,.08),(.08,.03,.13)); p.pronto(P)
    v=Peca(n+'nv2',(0,0,1.56),n+'tronco'); [v.loft(GA,[(2.48,.06,.10,.02,.92*e+d*.10*e,.0),(2.60,.045,.07,.015,.97*e+d*.12*e),(2.80,.008,.01,.002,1.06*e+d*.16*e,.04)],.006) for e in(1,-1) for d in(0,1)]; v.loft(AM,[(2.68,.03,.12,.01,0,-.16),(2.80,.015,.08,.005,0,-.10),(2.90,.004,.02,.001,0,-.02)],.004); v.pronto(P)
    v=Peca(n+'nv3',(0,0,1.56),n+'tronco'); [v.loft(LU,[(2.05,.016,.10,.005,.30*e,.66),(2.60,.016,.16,.005,.70*e,.74),(3.25,.005,.02,.001,1.15*e,.90)],0) for e in(1,-1)]; [v.cx(ME,(.28*e,.62,2.06),(.12,.14,.22)) for e in(1,-1)]; v.pronto(P)
infantaria(); atirador(); canhao(); tita(); bpy.context.view_layer.update()
# sombra das dobras e sujeira: para cada canto de face, quanto do céu ele enxerga (raios contra o robô inteiro), gravado na própria cor
from mathutils.bvhtree import BVHTree; import random as R; R.seed(3)
DIR=[V((math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z)) for k in range(18) for z,a in [((k+.5)/18,k*2.39996)]]
for pre in ('inf','ati','can','tit'):
    O=[o for n,o in TODOS.items() if n.startswith(pre)]; vs=[];fs=[]
    for o in O:
        if o.name.endswith(('nv2','nv3')): continue
        k=len(vs); vs+=[o.matrix_world@v.co for v in o.data.vertices]; fs+=[[k+i for i in p.vertices] for p in o.data.polygons]
    arv=BVHTree.FromPolygons(vs,fs); alc={'inf':.42,'ati':.34,'can':.5,'tit':.8}[pre]
    for o in O:
        me=o.data; at=me.color_attributes['Col'].data; W=o.matrix_world
        for p in me.polygons:
            a=at[p.loop_indices[0]].color[3]
            if a>.7: continue
            n=p.normal; q=n.to_track_quat('Z','Y'); m=p.center
            for l in p.loop_indices:
                c=W@(me.vertices[me.loops[l].vertex_index].co.lerp(m,.12)+n*.004); ob=sum(1-(h[3]/alc) for d in DIR for h in [arv.ray_cast(c,q@d,alc)] if h[0])/len(DIR); suj=.90+.2*R.random(); k=max(.10,(1-ob)**1.7)*suj*(.86+.14*max(-1,min(1,n.z))); C_=at[l].color; at[l].color=(C_[0]*k,C_[1]*k,C_[2]*k,C_[3])
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=A+('robos_arena_leve.glb' if LEVE else 'robos_arena.glb'),use_selection=True,export_image_format='NONE',export_yup=True,export_apply=True,export_vertex_color='ACTIVE')
tri={}
for o in TODOS.values(): tri[o.name[:3]]=tri.get(o.name[:3],0)+sum(len(p.vertices)-2 for p in o.data.polygons)
print('TRIS',tri,len(TODOS),'peças',round(os.path.getsize(A+('robos_arena_leve.glb' if LEVE else 'robos_arena.glb'))/1e6,2),'MB')
if '--previa' in arg:
    S=op('--previa','.'); os.makedirs(S,exist_ok=True); G=A+'../../cenarios/arena_hryz/gerado/'
    def material(time,luz):
        m=D.materials.new('r'); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links; b=N['Principled BSDF']; a=N.new('ShaderNodeVertexColor'); a.layer_name='Col'
        def mat(op_,x,y): n=N.new('ShaderNodeMath'); n.operation=op_; (K.new(x,n.inputs[0]) if not isinstance(x,float) else setattr(n.inputs[0],'default_value',x)); (K.new(y,n.inputs[1]) if not isinstance(y,float) else setattr(n.inputs[1],'default_value',y)); return n.outputs[0]
        eq=lambda v:mat('LESS_THAN',mat('ABSOLUTE',mat('SUBTRACT',a.outputs[1],v),0.),.1); mx=lambda t,x,y,f:(lambda n:(setattr(n,'data_type','RGBA'),setattr(n,'blend_type',t),K.new(f,n.inputs[0]) if not isinstance(f,float) else setattr(n.inputs[0],'default_value',f),K.new(x,n.inputs[6]) if not isinstance(x,tuple) else setattr(n.inputs[6],'default_value',(*x,1)),K.new(y,n.inputs[7]) if not isinstance(y,tuple) else setattr(n.inputs[7],'default_value',(*y,1)),n.outputs[2])[-1])(N.new('ShaderNodeMix'))
        im=lambda f,c:(lambda n:(setattr(n,'image',D.images.load(G+f,check_existing=True)),setattr(n.image.colorspace_settings,'name','sRGB' if c else 'Non-Color'),n.outputs[0])[-1])(N.new('ShaderNodeTexImage'))
        base=mx('MULTIPLY',a.outputs[0],time,eq(T)); tx=mx('MULTIPLY',base,mx('ADD',im('metal_cor.png',True),(.72,.72,.72),1.),1.); K.new(tx,b.inputs['Base Color']); b.inputs['Metallic'].default_value=.55; b.inputs['Roughness'].default_value=.42
        nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=.35; K.new(im('metal_normal.png',False),nm.inputs[1]); K.new(nm.outputs[0],b.inputs['Normal']); em=mx('MIX',a.outputs[0],luz,eq(1.)); K.new(em,b.inputs['Emission Color']); K.new(mat('MULTIPLY',mat('ADD',eq(1.),eq(.75)),3.2),b.inputs['Emission Strength']); return m
    az,vm=material((.045,.125,.33),(.10,.62,1.)),material((.36,.030,.024),(1.,.42,.05)); X={'inf':-6.0,'ati':-2.5,'can':1.4,'tit':6.2}; dx={'inf':.85,'ati':.75,'can':1.1,'tit':1.45}
    def copia(pre,mt,x,y,rz,nivel=1):
        nov={}
        for nm,o in TODOS.items():
            if not nm.startswith(pre) or (nm.endswith('nv2') and nivel<2) or (nm.endswith('nv3') and nivel<3): continue
            c=o.copy(); c.data=o.data.copy(); c.data.materials.clear(); c.data.materials.append(mt); C.collection.objects.link(c); nov[nm]=c; c.parent=nov[o.parent.name] if o.parent else None
            if not o.parent: c.location=V((x,y,0))+Mx.Rotation(rz,3,'Z')@o.location; c.rotation_euler=(0,0,rz)
            if 'braco' in nm: c.rotation_euler=(-.18 if nm[-1]=='D' else .10,.0,0)
            if pre!='can' and 'coxa' in nm: c.rotation_euler=(-.22 if nm[-1]=='D' else .20,0,0)
            if pre!='can' and 'canela' in nm: c.rotation_euler=(.22 if nm[-1]=='D' else .02,0,0)
        return nov
    niv=int(op('--nivel','1'))
    for p in X: copia(p,az,X[p]-dx[p],.35,-.30,niv); copia(p,vm,X[p]+dx[p],-.25,-.30,niv)
    for o in TODOS.values(): o.hide_render=True
    b=bmesh.new(); bmesh.ops.create_grid(b,x_segments=1,y_segments=1,size=40); me=D.meshes.new('p'); b.to_mesh(me); o=D.objects.new('p',me); C.collection.objects.link(o); mp=D.materials.new('p'); mp.use_nodes=True; mp.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.035,.042,.05,1); mp.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35; me.materials.append(mp)
    w=D.worlds.new('m'); C.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.19,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
    for loc,e,t,cor in (((-7,-9,9),1500,5,(1,.95,.88)),((9,-6,7),800,4,(.85,.92,1)),((0,9,6),1300,8,(.6,.8,1))): l=D.lights.new('a','AREA'); l.energy=e; l.size=t; l.color=cor; o=D.objects.new('a',l); o.location=loc; o.rotation_euler=(V((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler(); C.collection.objects.link(o)
    cam=D.objects.new('c',D.cameras.new('c')); C.collection.objects.link(cam); C.camera=cam; cam.location=V((.6,-19.5,4.6)); cam.rotation_euler=(V((.6,0,1.45))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.angle=math.radians(47)
    W,H=map(int,op('--res','1600x620').split('x')); C.render.resolution_x=W; C.render.resolution_y=H; C.render.engine='CYCLES'; C.cycles.samples=int(op('--amostras','20')); C.cycles.use_denoising=True; C.cycles.max_bounces=4; C.view_settings.view_transform='AgX'; C.view_settings.look='AgX - Medium High Contrast'; C.view_settings.exposure=.35; C.render.filepath=S+'/robos_nv%d.png'%niv; bpy.ops.render.render(write_still=True); print('FOTO')
