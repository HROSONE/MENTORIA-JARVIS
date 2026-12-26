"""ARENA HRYZ no Blender (mapa 1, da imagem de referência do dono): base de metal, muralha, Top, Mid e Bot de laje, lago cruzado com cachoeiras, selva, bases, torres e núcleos.
uso: blender -b --python criar_arena.py -- [--previa pasta] [--amostras 24] [--res 1280x720] [--cam geral,jogo,base,torre]
Sai: arena_mapa.glb (parado), arena_pecas.glb (Torre, Nucleo) e arena_plantas.json (onde vai cada planta da floresta). As texturas ficam fora do GLB (gerado/ -> converter.sh)."""
import faulthandler; faulthandler.dump_traceback_later(50,exit=False)
import bpy,bmesh,json,sys,os,math,random,numpy as np
from mathutils import Vector as V, Matrix as Mx
A=os.path.dirname(os.path.abspath(__file__))+'/'; arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; op=lambda n,d:arg[arg.index(n)+1] if n in arg else d
M=json.load(open(A+'arena_mapa.json')); random.seed(11); D=bpy.data; bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context.scene; pi=math.pi; P=lambda x,z,h=0:V((x,-z,h))
# ---------------------------------------------------------------- materiais
def img(n,cor=False): i=D.images.load(A+'gerado/'+n+'.png'); i.colorspace_settings.name='sRGB' if cor else 'Non-Color'; return i
def mat(n,cor=(1,1,1),tex=None,luz=None,forca=0,met=0,rug=.5,alfa=1):
    m=D.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*cor,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=rug; b.inputs['Alpha'].default_value=alfa
    if tex:
        t=N.new('ShaderNodeTexImage'); t.image=img(tex+'_cor',True); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*cor,1); K.new(t.outputs[0],x.inputs[6]); K.new(x.outputs[2],b.inputs['Base Color']); o=N.new('ShaderNodeTexImage'); o.image=img(tex+'_orm'); s=N.new('ShaderNodeSeparateColor'); K.new(o.outputs[0],s.inputs[0]); K.new(s.outputs[1],b.inputs['Roughness']); K.new(s.outputs[2],b.inputs['Metallic']); n_=N.new('ShaderNodeTexImage'); n_.image=img(tex+'_normal'); q=N.new('ShaderNodeNormalMap'); q.inputs[0].default_value=.8; K.new(n_.outputs[0],q.inputs[1]); K.new(q.outputs[0],b.inputs['Normal'])
    if luz=='tex': t=N.new('ShaderNodeTexImage'); t.image=img(tex+'_luz',True); K.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=forca
    elif luz: b.inputs['Emission Color'].default_value=(*luz,1); b.inputs['Emission Strength'].default_value=forca
    return m
AZ,VM=(.05,.42,1),(1,.09,.05); MT=mat('metal',(.62,.68,.76),'metal'); MC=mat('metal_claro',(1.35,1.4,1.45),'metal'); ME=mat('metal_escuro',(.24,.27,.32),'metal'); MO=mat('metal_ouro',(1.5,1.02,.42),'metal'); LA=mat('luz_azul',(.01,.02,.03),luz=AZ,forca=2.6); LV=mat('luz_verm',(.03,.01,.01),luz=VM,forca=2.6); LT=mat('luz_time',(.01,.02,.03),luz=AZ,forca=2.6); CT=mat('cristal_time',(.1,.45,.9),luz=AZ,forca=1.1,rug=.12); LR=mat('luz_roxa',(.02,.01,.03),luz=(.55,.14,1),forca=6); LO=mat('luz_ouro',(.03,.02,.01),luz=(1,.6,.12),forca=5); CR=mat('cristal_ciano',(.1,.6,.7),luz=(.05,.75,.9),forca=2.2,rug=.12); PD=mat('pedra',(1,1,1),'pedra'); FP=mat('pinheiro',rug=.8); FB=mat('copa',rug=.7); TR=mat('tronco',(.16,.10,.06),rug=.9); VR=mat('regia',(.10,.30,.08),rug=.5); FL=mat('flor',(.9,.35,.6),rug=.5); FO=mat('fogo',(.05,.02,0),luz=(1,.42,.08),forca=4); CH=mat('chao',(1,1,1),'chao',luz='tex',forca=1.6); AG=mat('agua',(.03,.22,.26),rug=.06,alfa=.62)
for m in (FP,FB): a=m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
# ---------------------------------------------------------------- malhas
class Peca:
    """junta formas simples numa malha só, com chanfro e UV de caixa (4 m por repetição da chapa)"""
    def __init__(s,nome): s.nome=nome; s.bm=bmesh.new(); s.mats=[]
    def _m(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _fim(s,b,m,mx,ch=0):
        """cada forma nasce numa malha pequena só dela e depois é copiada para a grande (mexer direto na grande fica cada vez mais lento)"""
        k=s._m(m)
        if ch: b.normal_update(); bmesh.ops.bevel(b,geom=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.5],offset=ch,segments=1,affect='EDGES',profile=.5)
        T={v:s.bm.verts.new(mx@v.co) for v in b.verts}
        for f in b.faces: s.bm.faces.new([T[v] for v in f.verts]).material_index=k
        b.free(); return s
    def caixa(s,m,c,t,rz=0,ch=.05,rx=0,ry=0): b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=t,verts=b.verts[:]); return s._fim(b,m,Mx.Translation(c)@Mx.Rotation(rz,4,'Z')@Mx.Rotation(ry,4,'Y')@Mx.Rotation(rx,4,'X'),min(ch,min(t)*.45))
    def cone(s,m,c,r0,r1,h,n=8,ch=.05,rz=0,mx=None): b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=n,radius1=max(r0,.001),radius2=max(r1,.001),depth=h); bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=.004); return s._fim(b,m,Mx.Translation(c)@(mx or Mx())@Mx.Rotation(rz,4,'Z')@Mx.Translation((0,0,h/2)),ch)
    def anel(s,m,c,r,larg,h,n=32,a0=0,a1=2*pi,h0=0):
        k=s._m(m); cheio=a1-a0>2*pi-.01; L=[]
        for i in range(n+(0 if cheio else 1)): a=a0+(a1-a0)*i/n; L.append([s.bm.verts.new(V(c)+V((math.cos(a)*q,math.sin(a)*q,z))) for q,z in ((r-larg/2,h0),(r+larg/2,h0),(r+larg/2-.04,h),(r-larg/2+.04,h))])
        for i in range(n):
            a,b=L[i],L[(i+1)%len(L)]
            for j in range(4): s.bm.faces.new((a[j],b[j],b[(j+1)%4],a[(j+1)%4])).material_index=k
        if not cheio: s.bm.faces.new(L[0]).material_index=k; s.bm.faces.new(L[-1][::-1]).material_index=k
        return s
    def fita(s,m,L,perfil,fecha=False):
        """varre o perfil [(lado, altura)] pela linha L [(x,z)]; lado positivo = direita de quem anda"""
        k=s._m(m); n=len(L); R=[]
        for i,(x,z) in enumerate(L):
            a=L[(i-1)%n] if fecha else L[max(0,i-1)]; b=L[(i+1)%n] if fecha else L[min(n-1,i+1)]; d=V((b[0]-a[0],b[1]-a[1])).normalized(); R.append([s.bm.verts.new(P(x-d.y*o,z+d.x*o,h)) for o,h in perfil])
        q=len(perfil)
        for i in range(n if fecha else n-1):
            for j in range(q): s.bm.faces.new((R[i][j],R[(i+1)%n][j],R[(i+1)%n][(j+1)%q],R[i][(j+1)%q])).material_index=k
        if not fecha: s.bm.faces.new(R[0]).material_index=k; s.bm.faces.new(R[-1][::-1]).material_index=k
        return s
    def pronto(s,esc=.25):
        bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); uv=s.bm.loops.layers.uv.new('UVMap')
        for f in s.bm.faces:
            n=f.normal; e=max(range(3),key=lambda i:abs(n[i])); a,b=((1,2),(0,2),(0,1))[e]
            for l in f.loops: l[uv].uv=(l.vert.co[a]*esc,l.vert.co[b]*esc)
        me=D.meshes.new(s.nome); s.bm.to_mesh(me); s.bm.free(); [me.materials.append(m) for m in s.mats]; o=D.objects.new(s.nome,me); C.collection.objects.link(o); return o
rot=[[(p['x'],p['z']) for p in r] for r in M['rotas']]; R=random; LGO=M['lago']; EX,EZ,CHF=63.5,49.5,9.
def dseg(p,a,b): d=(b[0]-a[0],b[1]-a[1]); k=max(0,min(1,((p[0]-a[0])*d[0]+(p[1]-a[1])*d[1])/(d[0]**2+d[1]**2+1e-9))); return math.hypot(p[0]-a[0]-d[0]*k,p[1]-a[1]-d[1]*k)
drota=lambda x,z:min(dseg((x,z),r[i],r[i+1]) for r in rot for i in range(len(r)-1)); su=lambda a,b,v:(lambda t:t*t*(3-2*t))(max(0,min(1,(v-a)/(b-a))))
def folga(x,z,ex=M['meio']['x'],ez=M['meio']['z']): r=M['meio']['rFora'] if x*z>0 else M['meio']['rBase']; qx,qz=abs(x)-(ex-r),abs(z)-(ez-r); return r-math.hypot(qx,qz) if qx>0 and qz>0 else min(ex-abs(x),ez-abs(z))
_lg=np.load(A+'gerado/lago.npz')['dl']
def dlago(x,z): i=min(527,max(0,int((x+66)/132*528))); j=min(415,max(0,int((z+52)/104*416))); return float(_lg[j,i])
altura=lambda x,z:-.75*(1-su(-2.4,.3,dlago(x,z)))*su(4.0,4.8,drota(x,z)) if dlago(x,z)<.4 else 0.
ocup=[(p['x'],p['z'],p['r']) for p in M['paredes']]; dmuro=lambda x,z:min(math.hypot(x-a,z-b)-r for a,b,r in ocup)
praca=lambda x,z:(lambda X,Z:X<-20.2 and Z>13)(*((x,z) if x<0 else (-x,-z)))
gira=lambda L:[(-x,-z) for x,z in L]
octo=lambda e=0:[(s*a,t*b) for s,t,a,b in ((1,-1,EX-CHF+e*.41,EZ+e),(1,-1,EX+e,EZ-CHF+e*.41),(1,1,EX+e,EZ-CHF+e*.41),(1,1,EX-CHF+e*.41,EZ+e),(-1,1,EX-CHF+e*.41,EZ+e),(-1,1,EX+e,EZ-CHF+e*.41),(-1,-1,EX+e,EZ-CHF+e*.41),(-1,-1,EX-CHF+e*.41,EZ+e))]
def anda(L,passo,fecha=True):
    F=[]
    for i in range(len(L) if fecha else len(L)-1): a,b=L[i],L[(i+1)%len(L)]; n=max(1,round(math.dist(a,b)/passo)); F+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]
    return F if fecha else F+[L[-1]]
def rumo(L,i,fecha=False): a=L[(i-1)%len(L)] if fecha else L[max(0,i-1)]; b=L[(i+1)%len(L)] if fecha else L[min(len(L)-1,i+1)]; d=V((b[0]-a[0],b[1]-a[1])).normalized(); return d,math.atan2(-d.y,d.x)
# ================================================================ chão (grade de 1 m; o lago é cavado)
bm=bmesh.new(); uv=bm.loops.layers.uv.new('UVMap'); G={}
for j in range(-50,51):
    for i in range(-64,65):
        x,z=max(-EX,min(EX,float(i))),max(-EZ,min(EZ,float(j))); e=(EX+EZ-CHF)-abs(x)-abs(z)
        if e<-1.01: continue
        if e<0: x-=math.copysign(-e/2,x); z-=math.copysign(-e/2,z)
        G[i,j]=bm.verts.new(P(x,z,altura(x,z)))
for (i,j) in list(G):
    q=[v for v in (G.get(k) for k in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))) if v]
    if len(q)>2 and len({tuple(round(c,3) for c in v.co) for v in q})==len(q):
        f=bm.faces.new(q); f.smooth=True
        for l in f.loops: l[uv].uv=((l.vert.co.x+66)/132,(l.vert.co.y+52)/104)
def fecha(bm,nome,m,cima=True):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=D.meshes.new(nome); bm.to_mesh(me); bm.free(); me.materials.append(m)
    if cima and sum(p.normal.z for p in me.polygons)<0: me.flip_normals()
    o=D.objects.new(nome,me); C.collection.objects.link(o); return o
fecha(bm,'Chao',CH)
# água: só onde é lago, com folga para dentro da margem
bm=bmesh.new(); G={}
for j in range(-34,35):
    for i in range(-46,47):
        if (dlago(i,j)<1.3 or min(math.hypot(i-c['x'],j-c['z']) for c in M['chefes'])<7.5) and drota(i,j)>3.6: G[i,j]=1      # em volta das plataformas a água passa por baixo delas
W_={}
for (i,j) in G:
    if all(k in G for k in ((i+1,j),(i,j+1),(i+1,j+1))): bm.faces.new([W_.setdefault(k,None) or W_.__setitem__(k,bm.verts.new(P(k[0],k[1],-.16))) or W_[k] for k in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))])
fecha(bm,'Agua',AG)
# ================================================================ casco industrial
K=Peca('Casco'); O=octo(); K.fita(MT,O,[(.6,-.4),(.6,.30),(0,.42),(-.7,.36),(-1.1,0),(-1.1,-1.1),(-.5,-1.5),(-.5,-9),(-1.3,-9.4),(-1.3,-10.6),(3,-13),(3,-.4)],True)
F=anda(O,2.6); LETRA=lambda x,z:z>49 and abs(x)<13
for k,(x,z) in enumerate(F):
    d,rz=rumo(F,k,True); n=V((d.y,-d.x)); q=lambda o,h,l=0:P(x+n.x*o+d.x*l,z+n.y*o+d.y*l,h); t=LA if x<0 else LV; livre=not LETRA(x,z)
    if k%6==0 and livre: K.caixa(MO,q(.85,-1.2),(1.7,1.5,3.0),rz,.12); K.caixa(MO,q(-.4,.42),(1.7,2.6,.22),rz,.06); K.caixa(MO,q(.8,-6.4),(1.5,1.1,4.2),rz,.12); [K.cone(ME,q(1.62,-1.2+s*.95),.17,.17,.16,6,0,0,Mx.Rotation(-pi/2,4,'X') if abs(n.y)>.7 else Mx.Rotation(math.copysign(pi/2,n.x),4,'Y')) for s in (-1,1)]
    elif k%6==3 and livre: K.caixa(ME,q(.75,-5.2),(1.9,.7,2.4),rz,.1); [K.caixa(MC,q(1.12,-4.5-s*.36),(1.5,.08,.14),rz,0) for s in range(5)]; K.caixa(t,q(1.12,-2.6),(1.3,.08,.14),rz,0)
    elif k%6 in (1,5) and livre: K.caixa(MC,q(.62,-3.4),(2.2,.35,2.2),rz,.08); K.caixa(ME,q(.7,-7.2),(2.0,.5,2.6),rz,.1); K.caixa(t,q(.92,-7.2),(.9,.12,.1),rz,0)
    elif livre: [K.cone(MO if s else ME,q(.95,-8.6,-.5+s*.5),.16,.16,5.4,8,0) for s in range(3)]; K.caixa(MC,q(.95,-5.6),(1.7,.5,.24),rz,.05); K.caixa(MC,q(.95,-7.6),(1.7,.5,.24),rz,.05)
    if k%4==2: K.caixa(ME,q(-1.9,.18),(1.8,1.2,.34),rz,.07); K.caixa(t,q(-1.9,.37),(1.0,.12,.04),rz,0)
for lista,h,m,r in (((-1,1),.62,ME,.13),((-1,1),.50,MO,.08)):                                 # canos no convés
    for s in lista: L=[(-50,s*(EZ-3.9)),(-20,s*(EZ-3.9)),(-18,s*(EZ-3.2)),(16,s*(EZ-3.2)),(18,s*(EZ-3.9)),(50,s*(EZ-3.9))]; L=[(x,z+(.0 if m==ME else .3*s)) for x,z in L]; K.fita(m,L,[(math.cos(a)*r,h+math.sin(a)*r) for a in [i*pi/3 for i in range(6)]])
K.pronto()
# ================================================================ muralha de fora
B_=lambda L,f:[p for p in L if f(p)]
def borda(e,passo=1.):                                                                       # contorno do lado de dentro, afastado e metros
    L=[]
    for sx,sz,a0 in ((1,-1,-pi/2),(1,1,0),(-1,1,pi/2),(-1,-1,pi)):
        r=M['meio']['rFora'] if sx*sz>0 else M['meio']['rBase']
        for i in range(9): a=a0+i/8*pi/2; L.append((sx*(M['meio']['x']-r)+math.cos(a)*(r+e),sz*(M['meio']['z']-r)+math.sin(a)*(r+e)))
    return anda(L,passo)
MU=Peca('Muralha'); L=borda(1.05); n=len(L); vaos=[(-12,-1,3.6),(12,1,3.6),(-1,24,0)]; aberto=lambda p:(abs(p[0]+9)<4.2 and p[1]<0) or (abs(p[0]-9)<4.2 and p[1]>0) or (p[0]<-53 and abs(p[1]+7)<3) or (p[0]>53 and abs(p[1]-7)<3) or math.dist(p,(-48.6,-36))<4.4 or math.dist(p,(48.6,36))<4.4
base_=lambda p:(p[0]<-19 and p[1]>12) or (p[0]>19 and p[1]<-12); Fx=[]; seg=[]
ini=next(i for i,p in enumerate(L) if aberto(p)); L=L[ini:]+L[:ini]
for p in L+[L[0]]:
    if aberto(p):
        if len(seg)>3: Fx.append(seg)
        seg=[]
    else: seg.append(p)
for seg in Fx:
    for a in (0,1):
        for m,pf in ((MT,[(-.55,-.3),(-.55,1.15),(-.42,1.3),(.42,1.3),(.55,1.15),(.55,-.3)]),(ME,[(-.66,-.3),(-.66,.34),(.66,.34),(.66,-.3)]),(MC,[(-.62,1.3),(-.62,1.5),(.62,1.5),(.62,1.3)])):
            if a==0: MU.fita(m,seg,pf)
    for i in range(0,len(seg),5):
        d,rz=rumo(seg,i); x,z=seg[i]; t=LA if x<0 else LV; alto=2.5 if base_((x,z)) and i%10==0 else 1.75; MU.caixa(ME,P(x,z,alto/2),(1.15,1.5,alto),rz,.12); MU.caixa(MC,P(x,z,alto+.08),(1.3,1.65,.26),rz,.07)
        [MU.caixa(t,P(x-d.y*s*.76,z+d.x*s*.76,alto*.62),(.34,.05,.62),rz,0) for s in (-1,1)]
        if alto>2: MU.cone(t,P(x,z,alto+.2),.26,.0,1.1,5,0,.4)
MU.pronto()
# ================================================================ bases: muros de dentro, pilares com chama, pedestais e portal
B=Peca('Bases')
for mu in M['muros']:
    if mu['tipo']!='metal': continue
    q=[(p['x'],p['z']) for p in mu['pts']]; t=LA if q[0][0]<0 else LV; F=anda(q,1.,False); B.fita(MT,F,[(-.55,-.2),(-.55,1.3),(-.4,1.45),(.4,1.45),(.55,1.3),(.55,-.2)]); B.fita(ME,F,[(-.7,-.2),(-.7,.4),(.7,.4),(.7,-.2)]); B.fita(MC,F,[(-.62,1.45),(-.62,1.64),(.62,1.64),(.62,1.45)])
    for i in range(0,len(F),max(1,(len(F)-1)//2)):
        d,rz=rumo(F,i); x,z=F[i]; fim=i in (0,len(F)-1) or i+max(1,(len(F)-1)//2)>=len(F); h=2.9 if fim else 2.1; B.caixa(ME,P(x,z,h/2),(1.3,1.6,h),rz,.14); B.caixa(MC,P(x,z,h+.1),(1.5,1.8,.3),rz,.08); [B.caixa(t,P(x-d.y*s*.81,z+d.x*s*.81,h*.6),(.36,.05,h*.42),rz,0) for s in (-1,1)]
        if fim: B.cone(t,P(x,z,h+.25),.0,.3,.35,6,0); B.cone(t,P(x,z,h+.6),.3,.0,1.3,6,0); B.caixa(MO,P(x,z,h*.24),(1.42,1.72,.22),rz,.05)
for s,t in ((1,LA),(-1,LV)):
    for bx,bz in ((-49.5,22),(-32,22),(-32,35.5)):
        p=P(bx*s,bz*s); B.anel(ME,p,1.55,.5,.26,16); B.anel(MC,p,1.18,.16,.36,16); B.anel(t,p,1.36,.08,.30,24)
        for i in range(4): a=pi/2*i+pi/4; e=V((math.cos(a),math.sin(a),0)); B.caixa(ME,p+e*1.62+V((0,0,.28)),(.55,.8,.56),a,.1); B.caixa(t,p+e*1.62+V((0,0,.575)),(.3,.42,.03),a,0)
    # plataforma dos heróis no canto atrás do núcleo (pedido do dono: larga, cabem 6): degrau, piso em gomos, seis lugares acesos e pilares com chama no fundo
    c=P(-48.3*s,35.5*s); f0=(pi*1.25 if s>0 else pi*.25); B.cone(ME,c-V((0,0,.2)),4.95,4.85,.32,48,.04); B.cone(ME,c,4.72,4.60,.30,48,.04); B.anel(MC,c,4.42,.34,.38,48); B.anel(t,c,4.12,.12,.335,48); B.anel(t,c,1.05,.10,.335,32); B.cone(MC,c,.80,.74,.36,6,.04)
    for i in range(6):
        a=f0+pi/6+pi/3*i; e=V((math.cos(a),math.sin(a),0)); B.anel(MC,c+e*2.72,.92,.12,.345,24); B.anel(t,c+e*2.72,.74,.07,.335,24); a+=pi/6; e=V((math.cos(a),math.sin(a),0)); B.caixa(MC,c+e*2.75+V((0,0,.27)),(2.3,.16,.12),a,.02)
    for d in (-1.05,-.36,.36,1.05): a=f0+d; e=V((math.cos(a),math.sin(a),0)); q=c+e*4.62; B.caixa(ME,q+V((0,0,.75)),(.66,.86,1.5),a,.12); B.caixa(MC,q+V((0,0,1.55)),(.80,1.0,.2),a,.06); B.caixa(t,q-e*.34+V((0,0,.85)),(.05,.34,.8),a,0); B.cone(t,q+V((0,0,1.62)),.0,.22,.28,6,0); B.cone(t,q+V((0,0,1.90)),.22,.0,1.0,6,0)
    for d in (2.3,3.14159,-2.3): a=f0+d; e=V((math.cos(a),math.sin(a),0)); B.caixa(MO,c+e*4.86+V((0,0,.05)),(.42,1.5,.2),a,.05)
    c=P(-55.2*s,38.4*s); ang=pi*.25 if s>0 else pi*1.25                                       # portal de energia no canto da base
    for k in range(9): a=pi*k/8; e=V((math.cos(a)*1.9*math.cos(ang),math.cos(a)*1.9*math.sin(ang),math.sin(a)*2.5+.4)); B.caixa(ME if k%2 else MC,c+e,(.75,.95,.95),ang,.12,ry=-(a-pi/2) if True else 0)
B.pronto()
# ================================================================ muros de pedra da selva, com bloco solto, rachado e musgo
random.seed(23); PR=Peca('Pedras'); planta={}
def poe(nm,x,z,s,h=None,g=None): planta.setdefault(nm,[]).append([round(v,3) for v in (x,altura(x,z) if h is None else h,z,R.uniform(0,2*pi) if g is None else g,s)])
esc=lambda *L:R.choice(L); BUSH=('Copa0','Copa1','Copa2')
def bloco(x,z,rz,L,W,h,m=PD,ch=.17): PR.caixa(m,P(x,z,h/2-.12),(L,W,h+.24),rz+R.uniform(-.10,.10),ch,rx=R.uniform(-.06,.06),ry=R.uniform(-.06,.06))
meia=[m for m in M['muros'] if m['tipo'] in('pedra','penhasco')][::2]                       # os pares são meio mapa e o giro
for mu in meia:
    q=[(p['x'],p['z']) for p in mu['pts']]; r=mu['r']; F=anda(q,.25,False); comp=sum(math.dist(a,b) for a,b in zip(q,q[1:])); s=0; est=R.getstate()
    for lado in (1,-1):
        R.setstate(est); s=.1
        while s<comp+.2:
            l=R.uniform(1.0,1.9); i=min(len(F)-1,int((s+l/2)/comp*(len(F)-1))); d,rz=rumo(F,i); x,z=F[i]; alto=(R.uniform(.95,1.75) if mu['tipo']=='pedra' else R.uniform(2.6,4.4))*(.75 if s<.6 or s>comp-1.2 else 1); w=r*R.uniform(1.25,1.6); X,Z=x*lado,z*lado; o=R.uniform(-.15,.15)
            bloco(X,Z,rz+(pi if lado<0 else 0),l*1.06,w,alto); topo=alto-.05
            if R.random()<.55: bloco(X+(-d.y)*lado*(w*.45),Z+d.x*lado*(w*.45),rz+R.uniform(-.4,.4),l*.7,w*.6,alto*R.uniform(.35,.6),PD,.14)
            if R.random()<.5: bloco(X-(-d.y)*lado*(w*.45),Z-d.x*lado*(w*.45),rz+R.uniform(-.4,.4),l*.65,w*.55,alto*R.uniform(.3,.55),PD,.14)
            k=R.random(); cr=R.uniform(.72,1.05); nm=esc(*BUSH)
            if k<.52: poe(nm,X,Z,cr*(1.15 if r>1.2 else 1),topo-.25,R.uniform(0,6))
            elif k<.62: poe('Pinheiro%d'%R.randint(0,1),X,Z,R.uniform(.50,.68),topo-.3)
            k=R.random(); lad=1 if R.random()<.5 else -1; px,pz=X-d.y*lado*lad*(w*.5+.45),Z+d.x*lado*lad*(w*.5+.45)
            if k<.40: poe(esc(*BUSH),px,pz,R.uniform(.55,.8),-.1)
            elif k<.75: poe(esc('Samambaia0','Samambaia1','Samambaia2'),px,pz,R.uniform(.9,1.4))
            s+=l
    # pontas arredondadas por pedras soltas
    for lado in (1,-1):
        for x,z in (q[0],q[-1]): poe(esc('Rocha0','Rocha1','Rocha2'),x*lado+R.uniform(-.5,.5),z*lado+R.uniform(-.5,.5),R.uniform(.5,.75))
# cachoeiras: o penhasco já é muro; aqui a bica e as pedras do pé
for lado in (1,-1):
    for a,b,h,s in ((-39.6,-26.0,4.4,2.2),(-41.2,-25.0,3.4,2.0),(-38.6,-28.4,3.9,2.1)): bloco(a*lado,b*lado,.9,s*1.25,s,h,PD,.3)
    for k in range(7): poe(esc('Rocha0','Rocha2','Rocha3'),(-37.6+R.uniform(-1.6,1.6))*lado,(-24.4+R.uniform(-2.2,1.2))*lado,R.uniform(.35,.7))
CA=Peca('Cachoeira')
for lado in (1,-1):
    n_=V((.83,.56)); t_=V((-.56,.83)); ant=None
    for (o,h) in ((0,4.05),(.7,4.05),(1.15,3.7),(1.45,2.6),(1.65,1.2),(1.8,-.14)):
        a=[CA.bm.verts.new(P((-39.4+n_.x*o+t_.x*l)*lado,(-25.9+n_.y*o+t_.y*l)*lado,h)) for l in (-1.25,-.4,.4,1.25)]
        if ant: [CA.bm.faces.new((ant[k],ant[k+1],a[k+1],a[k])) for k in range(3)]
        ant=a
CA.mats=[AG]; CA.pronto(.5)
# ilhas dos chefes, passarela de pedras e vitórias-régias
for c in M['chefes']:
    PR.cone(PD,P(c['x'],c['z'],-1.0),4.6,4.15,1.02,14,.12)
    for i in range(7): a=2*pi*i/7+.3; bloco(c['x']+math.cos(a)*4.5,c['z']+math.sin(a)*4.5,-a,.8,1.1,R.uniform(.5,1.9) if i%2 else .5,PD,.2); (i%2 and PR.caixa(LR if c['poder']=='forca' else LO,P(c['x']+math.cos(a)*4.02,c['z']+math.sin(a)*4.02,.55),(.05,.2,.7),-a,0))
for lado in (1,-1):
    for k in range(6): u=k/5; x,z=-15.5+u*5.2-u*0,-15.6+u*9.6; [PR.cone(PD,P((x+R.uniform(-.3,.3)+o)*lado,(z-o*.6)*lado,-.75),R.uniform(.55,.8),R.uniform(.5,.7),.72,8,.08,R.random()) for o in (0,)] if dlago(x,z)<0 else 0
LI=Peca('Regias')
for lado in (1,-1):
    k=0
    while k<34:
        x,z=R.uniform(-38,-3),R.uniform(-30,-2)
        if dlago(x,z)<-.6 and min(math.hypot(x-c['x'],z-c['z']) for c in M['chefes'])>5.6 and drota(x,z)>4.4:
            k+=1; r=R.uniform(.22,.46); a0=R.uniform(0,6.28); vs=[LI.bm.verts.new(P(x*lado,z*lado,-.135))]+[LI.bm.verts.new(P((x+math.cos(a0+i*5.6/9)*r)*lado,(z+math.sin(a0+i*5.6/9)*r)*lado,-.125)) for i in range(10)]
            for i in range(1,10): f=LI.bm.faces.new((vs[0],vs[i],vs[i+1])); f.material_index=LI._m(VR)
            if k%6==0: LI.cone(FL,P(x*lado,z*lado,-.12),.05,.15,.16,6,0)
LI.pronto()
# tochas no cruzamento do Mid com o lago
d_=V((42,-29)).normalized(); TO=Peca('Tochas')
for a,l in ((-5.6,-4.7),(-5.6,4.7),(5.6,-4.7),(5.6,4.7)): x,z=d_.x*a-d_.y*l,d_.y*a+d_.x*l; TO.caixa(PD,P(x,z,.75),(1.0,1.0,1.7),.6,.14); TO.caixa(PD,P(x,z,1.68),(1.25,1.25,.25),.6,.07); TO.cone(ME,P(x,z,1.8),.32,.5,.3,8,.03); TO.cone(FO,P(x,z,2.05),.34,.0,.9,6,0)
TO.pronto()
# caverna de energia no canto de cima e monte de pedra no de baixo (iguais, para os dois lados)
for lado in (1,-1):
    cx,cz=-49.6*lado,-37.4*lado; ang=-pi/4 if lado>0 else pi*.75
    for k in range(9): a=pi*k/8; e=math.cos(a)*2.5; PR.caixa(PD,P(cx,cz)+V((e*math.cos(ang+pi/2+pi/2*0),e*math.sin(ang+pi/2),0))*1.0+V((0,0,math.sin(a)*3.1+.1)),(1.7,1.6,1.7),R.uniform(0,1),.3,rx=R.uniform(-.3,.3),ry=R.uniform(-.3,.3))
    for k in range(8): a=R.uniform(0,6.28); poe(esc('Rocha0','Rocha1','Rocha2'),cx+math.cos(a)*3.4-lado*1.2,cz+math.sin(a)*3.4-lado*1.2,R.uniform(.6,1.2))
PR.pronto(.25)
CV=Peca('Caverna')
for lado,m in ((1,LA),(-1,LV)): ang=-pi/4 if lado>0 else pi*.75; CV.caixa(m,P(-50.1*lado,-37.9*lado,1.5),(.08,3.6,3.2),ang,0)
CV.pronto()
# letreiro na frente do casco
for tx,x,m,tam in (('HRYZ ANIMATION',0,MO,2.5),('ARENA HRYZ',0,LT,1.5)):
    f=D.curves.new('letra','FONT'); f.body=tx; f.align_x='CENTER'; f.size=tam; f.extrude=.14; f.resolution_u=2; o=D.objects.new('Letreiro',f); o.matrix_world=Mx.Translation(P(x,EZ+.62 if m==MO else EZ+.62,-4.4 if m==MO else -7.4))@Mx.Rotation(pi/2,4,'X'); C.collection.objects.link(o); bpy.context.view_layer.update(); me=D.meshes.new_from_object(o); n=D.objects.new('Letreiro_'+m.name,me); n.matrix_world=o.matrix_world; me.materials.clear(); me.materials.append(m); C.collection.objects.link(n); D.objects.remove(o)
# ================================================================ protótipos de planta próprios (pinheiro em camadas e arbusto em tufos de folha)
def cor_vert(me,f): c=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); [setattr(c.data[l.index],'color',(*[q**2.2 for q in f(me.vertices[l.vertex_index].co)],1)) for l in me.loops]
PLA=[]
for v in range(2):
    random.seed(40+v); Q=Peca('Pinheiro%d'%v); Q.cone(TR,(0,0,0),.24,.14,1.4,6,0); n=6+v
    for c in range(n):
        u=c/(n-1); r=1.55*(1-u)**.9+.22; h=1.0+u*4.4; pts=13; ce=Q.bm.verts.new((0,0,h+1.15)); an=[]
        for i in range(pts*2): a=pi*i/pts+c*.7; q=r*(1 if i%2==0 else .66)*R.uniform(.9,1.1); an.append(Q.bm.verts.new((math.cos(a)*q,math.sin(a)*q,h-(.42 if i%2==0 else .12)*r*.55)))
        ba=Q.bm.verts.new((0,0,h+.15)); k=Q._m(FP)
        for i in range(pts*2): f=Q.bm.faces.new((ce,an[i],an[(i+1)%(pts*2)])); f.material_index=k; f.smooth=False; f=Q.bm.faces.new((ba,an[(i+1)%(pts*2)],an[i])); f.material_index=k
    o=Q.pronto(); cor_vert(o.data,lambda c:tuple(a+(b-a)*min(1,math.hypot(c.x,c.y)/1.5*.8+c.z/6.5*.35) for a,b in zip((.10,.22,.17),(.30,.58,.36)))); PLA.append(o)
for v in range(3):
    random.seed(60+v); Q=Peca('Copa%d'%v); k=Q._m(FB); T=[]
    for b in range(5+v): a=6.28*b/(5+v); r=.62 if b else 0; T.append((math.cos(a)*r*R.uniform(.7,1.1),math.sin(a)*r*R.uniform(.7,1.1),R.uniform(.35,.6)+(.35 if b==0 else 0),R.uniform(.46,.62)))
    for (x,y,z,r) in T:                                                                     # cada tufo: folhas grandes em roseta por cima de um miolo escuro
        g=bmesh.ops.create_icosphere(Q.bm,subdivisions=1,radius=r*.82)['verts']; bmesh.ops.translate(Q.bm,verts=g,vec=(x,y,z)); [setattr(f,'material_index',k) for f in {f for w in g for f in w.link_faces}]
        for i in range(26):
            t=math.acos(1-1.25*(i+.5)/26); a=i*2.39996; nrm=V((math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t))); tg=nrm.cross(V((0,0,1))); tg=tg.normalized() if tg.length>.05 else V((1,0,0)); bt=nrm.cross(tg); bt=-bt if bt.z>0 else bt; c=V((x,y,z))+nrm*r*.80; l=r*R.uniform(.50,.66); q=[c+nrm*.02-bt*l*.35,c+nrm*.07+tg*l*.42+bt*l*.15,c+nrm*.05+bt*l*.95,c+nrm*.07-tg*l*.42+bt*l*.15]; f=Q.bm.faces.new([Q.bm.verts.new(w) for w in q]); f.material_index=k
    Q.bm.normal_update(); o=Q.pronto(); cor_vert(o.data,lambda c:tuple(a+(b-a)*max(0,min(1,(c.z-.05)/1.25)) for a,b in zip((.07,.20,.18),(.26,.60,.44)))); PLA.append(o)
random.seed(77)
# ================================================================ peças: torre, núcleo com três anéis que giram
T=Peca('Torre'); T.cone(ME,(0,0,0),1.75,1.55,.35,12,.05); T.cone(MC,(0,0,.35),1.45,1.2,.42,12,.05); T.anel(LT,(0,0,.77),1.08,.1,.06,24); T.cone(MT,(0,0,.77),.98,.80,3.2,12,.05)
for h in (1.35,3.3): T.anel(ME,(0,0,h),.94,.16,.28,24)
for i in range(6): a=pi/3*i; e=V((math.cos(a),math.sin(a),0)); T.caixa(MC,e*.98+V((0,0,2.35)),(.22,.34,2.0),a,.06,ry=-.05); (T.caixa(LT,e*1.10+V((0,0,2.35)),(.04,.14,1.6),a,0,ry=-.05) if i%2==0 else T.caixa(MO,e*1.1+V((0,0,3.2)),(.06,.2,.3),a,.02))
for i in range(4): a=pi/2*i+pi/4; e=V((math.cos(a),math.sin(a),0)); T.caixa(ME,e*1.45+V((0,0,.5)),(.6,.62,.8),a,.1); T.caixa(LT,e*1.45+V((0,0,.91)),(.3,.3,.03),a,0)
T.cone(ME,(0,0,3.97),.86,1.22,.42,12,.06); T.cone(MC,(0,0,4.39),1.26,1.16,.26,12,.05); T.anel(LT,(0,0,4.65),.80,.12,.07,24)
for i in range(6): a=pi/3*i+pi/6; e=V((math.cos(a),math.sin(a),0)); T.caixa(MT,e*1.08+V((0,0,4.95)),(.26,.62,.85),a,.07); T.caixa(ME,e*1.22+V((0,0,5.5)),(.2,.3,.75),a,.06,ry=.22); T.caixa(LT,e*1.225+V((0,0,4.95)),(.04,.2,.5),a,0)
T.pronto(); Q=Peca('Torre_cristal'); Q.cone(CT,(0,0,4.85),.0,.46,.6,6,0); Q.cone(CT,(0,0,5.45),.46,.0,1.15,6,0); Q.pronto(); Q=Peca('Torre_anel'); Q.anel(MO,(0,0,5.4),.72,.09,.1,20); [Q.caixa(LT,V((math.cos(a),math.sin(a),0))*.72+V((0,0,5.45)),(.16,.16,.16),a,0) for a in (0,2*pi/3,4*pi/3)]; Q.pronto()
N=Peca('Nucleo'); N.cone(ME,(0,0,0),3.5,3.2,.45,16,.07); N.cone(MC,(0,0,.45),2.9,2.5,.5,16,.07); N.anel(LT,(0,0,.95),2.25,.16,.07,40); N.cone(MT,(0,0,.95),1.95,1.5,.6,12,.06); N.anel(LT,(0,0,1.55),1.2,.16,.07,30); N.cone(LT,(0,0,1.5),.95,.7,.12,12,0)
for i in range(8):
    a=pi/4*i; e=V((math.cos(a),math.sin(a),0)); N.caixa(ME,e*3.1+V((0,0,.6)),(1.0,1.05,1.15),a,.12); N.caixa(LT,e*3.1+V((0,0,1.19)),(.5,.5,.04),a,0); N.caixa(MO,e*3.62+V((0,0,.6)),(.1,.7,.5),a,.03)
    if i%2: N.caixa(MT,e*2.35+V((0,0,1.7)),(.42,.6,1.7),a,.09,ry=-.30); N.caixa(MO,e*2.0+V((0,0,2.55)),(.3,.4,.5),a,.06,ry=-.5); N.caixa(LT,e*2.56+V((0,0,1.75)),(.05,.18,1.1),a,0,ry=-.30)
N.pronto(); Q=Peca('Nucleo_cristal'); Q.cone(CT,(0,0,2.0),.0,1.15,1.7,6,0); Q.cone(CT,(0,0,3.7),1.15,.0,2.6,6,0); [Q.cone(CT,V((math.cos(a),math.sin(a),0))*.95+V((0,0,2.7)),.34,.0,1.7,5,0,0,Mx.Rotation(.3,4,V((-math.sin(a),math.cos(a),0)))) for a in (.4,1.7,2.9,4.1,5.3)]; Q.pronto()
for k,(r,l) in enumerate(((3.05,.34),(2.68,.30),(2.32,.26))): Q=Peca('Nucleo_anel%d'%(k+1)); Q.anel(MC if k!=1 else MO,(0,0,-l/2),r,.16,l,48); Q.anel(LT,(0,0,-.03),r+.085,.03,.06,48); Q.anel(LT,(0,0,-.03),r-.085,.03,.06,48); [Q.caixa(ME,V((math.cos(a),math.sin(a),0))*r,(.34,.5,l*1.5),a,.06) for a in [pi/2*i for i in range(4)]]; o=Q.pronto(); o.location=(0,0,3.75)
PEC=[o for o in D.objects if o.name.startswith(('Torre','Nucleo'))]
# ================================================================ onde vai cada planta
livre=lambda x,z:dmuro(x,z)>.35 and not praca(x,z) and folga(x,z)>.5 and dlago(x,z)>1.3
k=0; pos=[]
for _ in range(9000):                                                                        # faixa de mata entre a muralha e o metal: pinheiros altos ao norte, baixos ao sul (a câmera olha do sul)
    x,z=R.uniform(-59,59),R.uniform(-45,45); f=folga(x,z); fora=min(EX-abs(x),EZ-abs(z),(EX+EZ-CHF-abs(x)-abs(z))/1.414)
    if f>-2.1 or fora<5.3 or base_((x,z)) and R.random()<.5: continue
    if any(math.dist((x,z),q)<1.75 for q in pos): continue
    pos.append((x,z)); sul=z>30; poe('Pinheiro%d'%R.randint(0,1),x,z,R.uniform(.55,.95)*(.62 if sul else 1),-.1) if R.random()<.5 else poe(esc(*BUSH),x,z,R.uniform(1.0,1.7)*(.8 if sul else 1),-.15)
for x0,z0,s in ((-9,-42.4,1),(9,42.4,1),(-55.4,-7,0),(55.4,7,0)):                            # tufos altos nas aberturas da muralha
    for _ in range(90): poe('CapimAlto',x0+R.uniform(-4.4,4.4) if s else x0+R.uniform(-1,1),z0+R.uniform(-1,1) if s else z0+R.uniform(-3.4,3.4),R.uniform(1.1,1.6))
for _ in range(4200):
    x,z=R.uniform(-53,53),R.uniform(-40,40)
    if livre(x,z) and drota(x,z)>3.5: poe(esc(*['Capim0','Capim1','Capim2']*4,'Flores0','Flores1','Flores2'),x,z,R.uniform(.9,1.6)) if dmuro(x,z)<2.2 or R.random()<.35 else 0
for _ in range(1500):
    x,z=R.uniform(-42,42),R.uniform(-32,32); d=dlago(x,z)
    if -.7<d<1.2 and drota(x,z)>4.4 and dmuro(x,z)>-.4: (poe(esc('Seixo0','Seixo1','Seixo2'),x,z,R.uniform(.9,2.0)) if R.random()<.7 else poe(esc('Rocha0','Rocha3','Rocha4'),x,z,R.uniform(.28,.6)) if R.random()<.6 else poe('CapimAlto',x,z,R.uniform(.9,1.3)))
moi=[]
for m in M['moitas']: moi.append([(lambda x,z:[round(v,3) for v in (x,altura(x,z),z,R.uniform(0,6.28),R.uniform(1.2,1.75))])(m['x']+math.cos(a)*m['rx']*q,m['z']+math.sin(a)*m['rz']*q) for a,q in ((R.uniform(0,6.28),math.sqrt(R.random())*.96) for _ in range(int(m['rx']*m['rz']*pi*4.6)))])
json.dump({'instancias':planta,'moitas':moi},open(A+'arena_plantas.json','w'),separators=(',',':'))
# ================================================================ exporta (sem texturas: entram no Three.js pelo nome do material)
def exporta(nome,L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.ops.export_scene.gltf(filepath=A+nome,use_selection=True,export_image_format='NONE',export_yup=True,export_apply=True,export_materials='EXPORT',export_vertex_color='ACTIVE')
bpy.context.view_layer.update(); fixo=[o for o in C.objects if o not in PEC and o not in PLA]; tr=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons); exporta('arena_mapa.glb',fixo); exporta('arena_pecas.glb',PEC); exporta('arena_flora.glb',PLA)
print('TRIS mapa',sum(map(tr,fixo)),{o.name:tr(o) for o in fixo},'peças',{o.name:tr(o) for o in PEC},'flora',{o.name:tr(o) for o in PLA},'plantas',{k:len(v) for k,v in planta.items()},'moitas',sum(map(len,moi)))
if '--previa' in arg:
    S=op('--previa','.'); os.makedirs(S,exist_ok=True); antes=set(D.objects); bpy.ops.import_scene.gltf(filepath=A+'../floresta/floresta_plantas.glb'); pr={o.name:o.data for o in PLA}
    for o in [o for o in D.objects if o not in antes]:
        if o.type=='MESH': pr[o.name]=o.data
        D.objects.remove(o)
    for o in PLA: o.hide_render=True
    def planta_(n,q): o=D.objects.new('pl',pr[n]); o.matrix_world=Mx.Translation(P(q[0],q[2],q[1]))@Mx.Rotation(q[3],4,'Z')@Mx.Scale(q[4],4); C.collection.objects.link(o)
    for n,L in planta.items(): [planta_(n,q) for q in L]
    for L in moi: [planta_('CapimAlto',q) for q in L]
    CTv=mat('cv',(.9,.10,.07),luz=VM,forca=1.1,rug=.12)
    for lista,base in ((M['torres'],'Torre'),([{**n,'time':i} for i,n in enumerate(M['nucleos'])],'Nucleo')):
        for t in lista:
            for o in PEC:
                if o.name.startswith(base):
                    me=o.data.copy()
                    if t['time']:
                        for i,m in enumerate(me.materials): me.materials[i]=LV if m==LT else CTv if m==CT else m
                    n=D.objects.new('p',me); n.location=P(t['x'],t['z'])+o.location; C.collection.objects.link(n)
                    if 'anel' in o.name and base=='Nucleo': n.rotation_euler={'1':(1.1,.3,0),'2':(-.9,.5,.4),'3':(.25,-.3,0)}[o.name[-1]]
    for o in PEC: o.hide_render=True
    w=D.worlds.new('m'); C.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; e=w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image=D.images.load(A+'../../polyhaven/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); w.node_tree.links.new(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=.55
    N_=w.node_tree.nodes; lp=N_.new('ShaderNodeLightPath'); mx=N_.new('ShaderNodeMixShader'); b2=N_.new('ShaderNodeBackground'); b2.inputs[0].default_value=(.006,.012,.022,1); K_=w.node_tree.links; K_.new(lp.outputs[0],mx.inputs[0]); K_.new(b.outputs[0],mx.inputs[1]); K_.new(b2.outputs[0],mx.inputs[2]); K_.new(mx.outputs[0],N_['World Output'].inputs[0])
    l=D.lights.new('sol','SUN'); l.energy=3.8; l.angle=.03; l.color=(1,.93,.82); o=D.objects.new('sol',l); o.rotation_euler=(.62,.42,.4); C.collection.objects.link(o)
    cam=D.objects.new('cam',D.cameras.new('cam')); C.collection.objects.link(cam); C.camera=cam; W,H=map(int,op('--res','1280x720').split('x')); C.render.resolution_x=W; C.render.resolution_y=H; C.render.engine='CYCLES'; C.cycles.samples=int(op('--amostras','16')); C.cycles.use_denoising=True; C.cycles.max_bounces=3; C.cycles.transparent_max_bounces=5; C.view_settings.view_transform='AgX'; C.view_settings.look='AgX - Medium High Contrast'; C.view_settings.exposure=.3
    CAM={'geral':((0,150,172),(0,-7,8),37),'jogo':((-30,17,-3),(-30,1,-17.5),42),'base':((-33,20,52),(-41,1,29),45),'torre':((-3,8,14),(-11,2.6,6),42),'cachoeira':((-24,11,-8),(-34,1,-23),42),'frente':((8,10,86),(0,-3,45),40)}
    for n in op('--cam','geral').split(','): c,a,lens=CAM[n]; cam.location=P(c[0],c[2],c[1]); cam.rotation_euler=(P(a[0],a[2],a[1])-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.angle=math.radians(lens); cam.data.clip_end=900; C.render.filepath=S+'/'+n+'.png'; bpy.ops.render.render(write_still=True); print('FOTO',n,flush=True)
