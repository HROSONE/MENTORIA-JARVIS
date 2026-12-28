"""acha a pose da mao direita apertando o nariz (dedos dos dois lados, sem entrar no rosto)"""
import sys; sys.path.insert(0,'.'); from base import *; import json,time
nome=sys.argv[1]; p=Pessoa(nome); c=p.m['corpo']; mw=c.matrix_world; dg=bpy.context.evaluated_depsgraph_get()
h=p.h['head']; vp=p.vp; f=vp[(abs(vp[:,0])<.004)&(vp[:,2]>h.z-.05)&(vp[:,2]<h.z+.12)]; nariz=f[f[:,1].argmin()]; print('nariz',nariz,'cabeca',h)
lz=lambda v: math.exp(-(max(0,abs(v[2]-(nariz[2]-.003))-.008)/.007)**2)*(1 if v[1]<nariz[1]+.022 else max(0,1-(v[1]-nariz[1]-.022)/.010))*(1 if abs(v[0])<.022 else 0)
vp=np.array([[v[0]*(1-.38*lz(v)),v[1],v[2]] for v in vp])
cab=[i for i,v in enumerate(vp) if v[2]>h.z-.08 and abs(v[0])<.12]; s=set(cab); polys=[tuple(q.vertices) for q in c.data.polygons if all(v in s for v in q.vertices)]; bvh=BVHTree.FromPolygons([V(v) for v in vp],polys)
# largura do nariz (asas): vertices perto da ponta, 1,2 cm para tras
asa=vp[(abs(vp[:,2]-(nariz[2]-.004))<.006)&(abs(vp[:,1]-(nariz[1]+.014))<.005)&(abs(vp[:,0])<.03)]; print('asa',asa[:,0].min(),asa[:,0].max(),len(asa)); lx=.0085
S='_r'; W=np.array(p.h['hand'+S]); J={k:np.array([p.h[f'{k}_0{i}{S}'] for i in (1,2,3)]+[p.t[f'{k}_03{S}']]) for k in ('thumb','index','middle','ring','pinky')}
def rot(ax,a): return np.array(M.Rotation(a,3,V(ax)))
mm=J['middle'][0]-W; pal=np.cross(J['index'][0]-W,J['pinky'][0]-W); pal/=np.linalg.norm(pal)      # normal da palma
flex=np.cross(J['index'][0]-J['pinky'][0],[0,0,0]) if False else (J['pinky'][0]-J['index'][0]); flex/=np.linalg.norm(flex)
def dedos(q):   # q: thumb(3 flex +2 base) index(3) resto(1)
    out={}
    for k in J:
        P=J[k].copy(); 
        if k=='thumb': ang=[(eixT,q[0]),(eixT,q[1]),(eixT,q[2])]; R0=rot(mm/np.linalg.norm(mm),q[3])@rot(pal,q[4])
        elif k=='index': ang=[(flex,q[5]),(flex,q[6]),(flex,q[7])]; R0=rot(pal,q[8])
        else: ang=[(flex,q[9]),(flex,q[9]*1.15),(flex,q[9]*.8)]; R0=np.eye(3)
        R=R0; N=[P[0]]
        for i in range(3): R=R@rot(*ang[i]) ; N.append(N[-1]+R@(P[i+1]-P[i]))
        out[k]=np.array(N)
    return out
tv=J['thumb'][3]-J['thumb'][0]; eixT=np.cross(tv,J['index'][0]-J['thumb'][0]); eixT/=np.linalg.norm(eixT)
# sinal de flexao: fecha o indicador -> ponta vai para o lado da palma (polegar)
t0=dedos([0]*10)['index'][3]; t1=dedos([0]*5+[.5,.5,.5,0,0])['index'][3]
lado=np.dot(t1-t0,J['thumb'][3]-t0); flex=flex if lado>0 else -flex; print('flex',lado)
alvoT=np.array([-(lx+.0085),nariz[1]+.0125,nariz[2]-.002]); alvoI=np.array([(lx+.0085),nariz[1]+.0125,nariz[2]-.002])
def mundo(q):
    R=np.array(M.Rotation(q[2],3,'Z')@M.Rotation(q[1],3,'Y')@M.Rotation(q[0],3,'X')); w=np.array(q[3:6])
    return R,w,{k:w+(v-W)@R.T for k,v in dedos(q[6:]).items()}
om=np.array(p.h['upperarm'+S]); a1=(p.h['lowerarm'+S]-p.h['upperarm'+S]).length; a2=(p.h['hand'+S]-p.h['lowerarm'+S]).length
fa=np.array(p.h['hand'+S]-p.h['lowerarm'+S]); fa/=np.linalg.norm(fa)
def custo(q,det=False):
    R,w,F=mundo(q); pad=lambda k:F[k][3]*.75+F[k][2]*.25
    e=((pad('thumb')-alvoT)**2).sum()*4e4+((pad('index')-alvoI)**2).sum()*4e4
    raio=dict(thumb=.0095,index=.0085,middle=.0085,ring=.0085,pinky=.0075); pior=0
    pts=[(w,.026),((w+F['middle'][0])/2,.02),(F['middle'][0]*.5+F['ring'][0]*.5,.017)]
    for k,v in F.items():
        for i in range(1,4): pts+= [((v[i]*(1-u)+v[i-1]*u),raio[k]) for u in (0,.5)]
    for x,r in pts:
        co,no,_,d=bvh.find_nearest(V(x)); sd=(V(x)-co).dot(no); sd=d if sd>0 else -d
        pen=max(0,r-.002-sd); e+=pen*pen*8e4; pior=max(pior,pen)
    # punho: antebraco alinhado com a mao
    el=cotovelo(w); d=(w-el)/np.linalg.norm(w-el); d2=R@fa; e+=max(0,.80-d@d2)**2*25; D=np.linalg.norm(w-om); e+=max(0,D-(a1+a2)*.97)**2*1e4
    e+=(max(0,w[0]+.005)+max(0,-.07-w[0]))**2*4e3+max(0,w[2]-(nariz[2]-.085))**2*4e3
    lim=[(0,1),(0,1.1),(0,1.2),(-.7,.7),(-.5,.5),(0,1.5),(0,1.7),(0,1.1),(-.3,.3),(.9,1.45)]
    for v,(l,u) in zip(q[6:],lim): e+=(max(0,l-v)+max(0,v-u))**2*30
    e+=.02*((np.array(q[6:14])-.3)**2).sum()
    return (e,pior,pad('thumb')-alvoT,pad('index')-alvoI,d@d2) if det else e
def cotovelo(w):
    d=w-om; D=min(np.linalg.norm(d),(a1+a2)*.999); u=d/np.linalg.norm(d); x=(a1*a1-a2*a2+D*D)/(2*D); r=math.sqrt(max(0,a1*a1-x*x)); pv=np.array([-.75,-.25,-1.]); pv-=u*(pv@u); pv/=np.linalg.norm(pv); return om+u*x+pv*r
rng=np.random.default_rng(int(sys.argv[2])); best=None; t=time.time()
while time.time()-t<45:
    q=np.r_[rng.uniform(-3.1,3.1,3),nariz+[rng.uniform(-.07,0),rng.uniform(-.12,-.02),rng.uniform(-.16,-.08)],.3,.4,.4,0,0,.7,.8,.5,0,1.2]; e=custo(q); sg=np.r_[[.6]*3,[.03]*3,[.25]*10]
    for i in range(1500):
        k=rng.random(16)<.35; n=q+rng.normal(size=16)*sg*k; en=custo(n)
        if en<e: q,e=n,en; sg=np.minimum(sg*1.08,1)
        else: sg*=.996
        if i==400 and best and e>best[0]*12+8: break
    if best is None or e<best[0]: best=(e,q); print(round(e,3),custo(q,True)[1:],flush=True)
json.dump(dict(e=float(best[0]),q=[float(v) for v in best[1]],nariz=list(map(float,nariz)),flex=[float(v) for v in flex],eixT=[float(v) for v in eixT],mm=[float(v) for v in mm/np.linalg.norm(mm)],pal=[float(v) for v in pal]),open(f'pinca_{nome}_{sys.argv[2]}.json','w'))
