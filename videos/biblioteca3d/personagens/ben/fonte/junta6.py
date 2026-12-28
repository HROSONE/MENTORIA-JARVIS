# Ben: tronco/frente (h2/corpo) + costas e braços inteiros (h2/costas), emenda macia; cabeça com gola alta (h2/cabeca).
import bpy,time,numpy as np,pyopenvdb as vdb
t0=time.time(); VX=.0042; HW=9
def le(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); o=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]; me=o.data; me.calc_loop_triangles(); m=np.array(o.matrix_world); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]; t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); return v.astype(np.float32),t.reshape(-1,3)
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
A,tA=le('h2/corpo_0.glb'); C,tC=le('h2/costas_0.glb'); C[:,:2]*=-1; C[:,1]+=.125; C[:,0]+=.008
D_=np.load('h2/campos_b.npz'); a=D_['a'].astype(np.float32); c=D_['c'].astype(np.float32); lo=D_['lo']; N=a.shape
X=(lo[0]+VX*np.arange(N[0]))[:,None,None]; Y=(lo[1]+VX*np.arange(N[1]))[None,:,None]; Z=(lo[2]+VX*np.arange(N[2]))[None,None,:]
# BASE = modelo de costas (c). Da frente (a) entram: peito+cinto, faixa branca que cai na frente e a cauda de pano da direita dele.
I=lambda zz,vv:np.interp(Z,zz,vv)
# tiras inventadas na frente do modelo de costas: fora
xr=I([-.60,-.45,-.32,-.24,-.18,-.12,-.06,0],[-.33,-.30,-.25,-.225,-.215,-.195,-.170,-.155])
tira=((Z<.03)&(Y<-.07)&(X<xr-I([-.60,-.50,-.40],[.12,.075,.038])+.45*(-Y)))|((Z>=.03)&(Z<.44)&(Y<-.137)&(X<-.02))|((Z>=-.03)&(Z<.36)&(Y<-.098)&(X<-.045))|((Z>-.05)&(Z<.42)&(X>.20)&(Y<np.where(Z<.34,-.078,-.090)))
erx,ery=I([-.60,-.45,-.24,-.06,.10],[.42,.37,.285,.215,.17]),I([-.60,-.45,-.24,-.06,.10],[.38,.33,.24,.17,.145])
tira|=(np.hypot((X-.06)/erx,Y/ery)>I([-.5,-.24,.1],[1.10,1.13,1.20]))&(Y>.06)&(X>.0)&(X<.31)&(Z<.10)&(Z>-.56)&~((X>I([-.20,-.12,0,.10],[.345,.322,.277,.25]))&(Y<.15))
tira|=(Z<-.20)&(X<xr-.040)
c=np.where(tira,HW,c)
# aba direita da frente do casaco = espelho da esquerda (que saiu limpa)
ix=np.clip(np.round((2*.060-(lo[0]+VX*np.arange(N[0]))-lo[0])/VX).astype(int),0,N[0]-1); cm=c[ix]
reg=(X<xr+.050+.45*(-Y))|((Y<-.165)&(X<.05)); wm=np.where(reg&(Z<-.005),1-sm(-.055,-.030,Y),0); c=c*(1-wm)+cm*wm; c=np.where((Z<-.20)&(Z>-.56)&(X<xr-.030),HW,c)
sD=I([.02,.26,.40,.50,.56],[.212,.212,.215,.33,.45]); sE=I([.02,.26,.42,.50,.56],[-.098,-.098,-.105,-.22,-.40])
dC=np.maximum(np.maximum(Y-.012,X-sD),np.maximum(sE-X,-.045-Z))
bd=I([.38,.48],[.018,.055]); w=sm(-bd,bd,dC); f=a*(1-w)+c*w; f=np.where(Z<.44,np.minimum(f,np.where(dC>0,c,a)),f); f=np.where(Z<.07,np.minimum(f,c),f)
# alisa só a emenda
g3=f.copy()
for _ in range(3):
    for e in (0,1,2): g3=(np.roll(g3,1,e)+2*g3+np.roll(g3,-1,e))/4
k=1-sm(.010,.030,abs(dC)); f=f*(1-k)+g3*k
for sx,vs in ((1,[.345,.322,.296,.277,.262,.240,.215,.207,.200,.22]),(-1,[-.235,-.208,-.180,-.158,-.142,-.122,-.10,-.092,-.085,-.11])):      # vão entre o braço e o tronco/casaco
    dx=(X-I([-.20,-.12,-.06,0,.06,.14,.26,.36,.50,.60],vs)); vao=I([-.24,-.21,.30,.37],[0,.0068,.0068,0]); corta=(Y>-.17)&(Y<.175)&(Z>-.24)&(Z<.37); f=np.where(corta,np.maximum(f,(vao-abs(dx))/VX),f)
f=np.where((Z>.715)|((Z>.650)&(np.hypot(X-.053,Y-.0)<.135)),HW,f)
g=vdb.FloatGrid(float(HW)); g.copyFromArray(np.clip(f,-HW,HW).astype(np.float32)); p,t3,q=g.convertToPolygons(isovalue=0.0,adaptivity=0.0); p=(p*VX+lo).astype(np.float32); print('MALHA',p.shape,q.shape)
# tira pedaços soltos
from collections import defaultdict
def solta(p,q,minf):
    pai=np.arange(len(p)); 
    for _ in range(200):
        m=pai[q].min(1); n=pai.copy()
        for k in range(4): np.minimum.at(n,q[:,k],m)
        n=n[n]; n=n[n]
        if (n==pai).all(): break
        pai=n
    r=pai[q[:,0]]; u,ct=np.unique(r,return_counts=True); print('PEDAÇOS',sorted(ct.tolist())[::-1][:8]); return q[np.isin(r,u[ct>minf])]
q=solta(p,q,2500)
H,tH=le('h2/cabeca_0.glb'); K=.227
topo=A[(A[:,2]>.74)&(A[:,2]<.90)]; 
rosto=A[(A[:,2]>.70)&(A[:,2]<.74)]; print('ROSTO A',rosto.min(0),rosto.max(0)); hr=H[(H[:,2]>-.35)&(H[:,2]<-.1)]; print('ROSTO H',hr.min(0),hr.max(0))
r=np.hypot(H[:,0]-0.0,(H[:,1]-.03)*.95); fica=(H[:,2]>-.52)|((H[:,2]>-.86)&(r<.27))
tH=tH[fica[tH].all(1)]; H=H.copy(); H[:,2]=.668+(H[:,2]+.42)*K; H[:,0]=.052+H[:,0]*K; H[:,1]=.018+H[:,1]*K
def malha(n,v,fa):
    k=fa.shape[1]; us=np.unique(fa); mp=np.zeros(len(v),np.int32); mp[us]=np.arange(len(us)); v=v[us]; fa=mp[fa]
    me=bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(len(fa)*k); me.loops.foreach_set('vertex_index',fa.ravel().astype(np.int32)); me.polygons.add(len(fa)); me.polygons.foreach_set('loop_start',np.arange(len(fa),dtype=np.int32)*k); me.update(); me.validate(); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); return o
bpy.ops.wm.read_factory_settings(use_empty=True); malha('corpo',p,q); malha('cabeca',H,tH)

def faixa(n,E,D_,nu=17,nv=61,onda=.012,fase=0.,esp=.007):
    # pano entre duas bordas (listas de pontos x,y,z), com dobras macias e a ponta em bico
    E,D_=np.array(E,float),np.array(D_,float)
    def cur(P,t):
        k=np.linspace(0,1,len(P)); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); i=np.clip((t*(len(k)-1)).astype(int),0,len(k)-2); u=(t*(len(k)-1)-i)[:,None]; a,b,c_,d=P[i],P[i+1],P[i+2],P[i+3]; return .5*(2*b+(c_-a)*u+(2*a-5*b+4*c_-d)*u**2+(3*b-a-3*c_+d)*u**3)
    t=np.linspace(0,1,nv); e,d=cur(E,t),cur(D_,t); u=np.linspace(0,1,nu)[None,:,None]; V=e[:,None]*(1-u)+d[:,None]*u; nn=np.cross(np.gradient(V,axis=0),np.gradient(V,axis=1)); nn/=np.linalg.norm(nn,axis=2,keepdims=True)+1e-9
    T=t[:,None,None]; V=V+nn*(np.sin(u*np.pi*3.2+fase+T*1.6)*onda*(.35+.9*T)+np.sin(u*np.pi*1.3+fase*2+T*4)*onda*.8*T)
    i=np.arange(nu*nv).reshape(nv,nu); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); o=malha(n,V.reshape(-1,3),q); uv=o.data.uv_layers.new(name='pano')
    L=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',L); W=np.empty((len(L),2),np.float32); W[:,0]=(L%nu)/(nu-1); W[:,1]=1-(L//nu)/(nv-1); uv.data.foreach_set('uv',W.ravel()); m=o.modifiers.new('esp','SOLIDIFY'); m.thickness=esp; m.offset=0; return o
faixa('faixa_frente',[(.050,-.185,.120),(.068,-.200,-.045),(.135,-.225,-.290),(.215,-.268,-.500)],[(.160,-.165,.120),(.238,-.215,-.106),(.292,-.262,-.320),(.328,-.292,-.452)],fase=.6)
faixa('faixa_curta',[(.055,-.198,.110),(.040,-.215,-.02),(.062,-.232,-.110)],[(.150,-.180,.110),(.178,-.222,-.05),(.200,-.243,-.150)],nv=31,onda=.008,fase=2.2)
faixa('estola',[(.236,.165,.200),(.262,.262,-.137),(.303,.352,-.437)],[(.150,.175,.200),(.133,.268,-.095),(.128,.340,-.335)],onda=.011,fase=2.9)
faixa('cauda',[(-.130,.105,.190),(-.245,.190,.030),(-.335,.285,-.105),(-.470,.400,-.327)],[(-.080,.150,.060),(-.180,.215,-.105),(-.275,.300,-.240),(-.355,.390,-.437)],onda=.018,fase=1.4)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/667494073717/scratchpad/ben/h2/ben_alto6.blend',compress=False)
O=[o for o in bpy.context.scene.objects]
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.color_type='SINGLE'; sh.single_color=(.62,.62,.66); s.render.resolution_x=600; s.render.resolution_y=1100; s.display.render_aa='5'
from mathutils import Vector
import math
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=2.08
for k,g_ in enumerate((0,90,180,270)):
    r=math.radians(g_); d=Vector((math.sin(r),-math.cos(r),0)); cam.location=Vector((.03,.03,0))+d*4; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/tmp/claude-0/s/667494073717/scratchpad/ben/h2/j6_{k}.png'; bpy.ops.render.render(write_still=True)
print('FIM',round(time.time()-t0,1),'s')
