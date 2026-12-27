import bpy,numpy as np,math,os
SX='_l' if os.environ.get('LEVE') else ''
from mathutils import Vector
D='/tmp/claude-0/s/667494073717/scratchpad/ben/h2/'; K='/home/user/MENTORIA-JARVIS/videos/biblioteca3d/personagens/arena/kael_arena.glb'
bpy.ops.wm.open_mainfile(filepath=D+'ben_baixo'+SX+'.blend'); C=bpy.context; o=bpy.data.objects['Ben']; me=o.data; n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); V=co.reshape(-1,3).astype(float); X,Y,Z=V.T
pa=np.empty(len(me.polygons),np.int32); me.attributes['parte'].data.foreach_get('value',pa); part=np.zeros(n,int)
for p,a in zip(me.polygons,pa): part[list(p.vertices)]=a
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def eixo(z,x0,x1,y0,y1,d=.03): s=(part==0)&(abs(Z-z)<d)&(X>x0)&(X<x1)&(Y>y0)&(Y<y1); return [(X[s].min()+X[s].max())/2,(Y[s].min()+Y[s].max())/2,z]
J={}
J['CoxaE'],J['CoxaD']=[.150,.0,.03],[-.035,.0,.03]
J['CanelaE'],J['CanelaD']=eixo(-.47,.10,.31,-.13,.14),eixo(-.47,-.17,.03,-.13,.14)
J['PeE'],J['PeD']=eixo(-.86,.10,.35,-.05,.16),eixo(-.86,-.25,.0,-.05,.16)
for l,s in (('E',1),('D',-1)): q=J['Pe'+l]; J['Ponteira'+l]=[q[0]+.02*s,q[1]-.17,-.955]
J['BracoE'],J['BracoD']=[.225,.045,.470],[-.115,.045,.470]
J['AntebracoE'],J['AntebracoD']=[.312,.066,.200],[-.186,.056,.200]
J['MaoE'],J['MaoD']=[.348,.020,.005],[-.222,.015,.005]
J['OmbroE'],J['OmbroD']=[.095,.045,.515],[.015,.045,.515]
for k,z,y in (('Quadril',.06,.022),('Coluna',.13,.022),('Coluna2',.23,.022),('Peito',.34,.022),('Pescoco',.560,.022),('Cabeca',.665,.006)): J[k]=[.055,y,z]
print('JUNTAS',{k:[round(float(q),2) for q in v] for k,v in J.items()})
W={k:np.zeros(n) for k in J}
# coluna por altura
col=['Quadril','Coluna','Coluna2','Peito','Pescoco','Cabeca']; zc=[.06,.15,.25,.38,.60,.675]; T={k:np.zeros(n) for k in col}
for i in range(6):
    lo=np.ones(n) if i==0 else sm(zc[i-1],zc[i],Z); hi=np.zeros(n) if i==5 else sm(zc[i],zc[i+1],Z); T[col[i]]=lo*(1-hi)
corp=part==0
for k in col: T[k]=np.where(corp&(k=='Cabeca'),0,T[k])
r=np.hypot(X-.055,Y-.01); T['Peito']+=np.where(corp,1-sum(T.values()),0)
# capuz e ombros não seguem o pescoço
cap=corp&(Z>.44)&(r>.075); 
for k in col: T[k]=np.where(cap,1. if k=='Peito' else 0.,T[k])
h=part==1; gola=h&(Z<.668)&(np.hypot(X-.052,Y-.025)<.12)&~((Y<-.055)&(Z>.655))
for k in col: T[k]=np.where(h,0,T[k])
T['Cabeca']=np.where(h&~gola,1,T['Cabeca']); q=sm(.625,.668,Z); T['Cabeca']=np.where(gola,q*.6,T['Cabeca']); T['Pescoco']=np.where(gola,1-q*.6,T['Pescoco'])
# braços
zz=[-.20,-.12,-.06,0,.06,.14,.26,.36,.50,.60]; sE=np.interp(Z,zz,[.345,.322,.296,.277,.262,.240,.215,.207,.200,.22]); sD=np.interp(Z,zz,[-.235,-.208,-.180,-.158,-.142,-.122,-.10,-.092,-.085,-.11])
for l,dx in (('E',X-sE),('D',sD-X)):
    faixa=np.interp(Z,[-.2,.30,.38,.5],[.002,.002,.022,.045]); w=np.where(corp&(Z>-.20)&(Z<.60)&(Y>-.16)&(Y<.20),sm(-faixa,faixa,dx),0)*(1-sm(.50,.585,Z))
    a,b,m=(np.array(J[k+l]) for k in('Braco','Antebraco','Mao')); t=np.clip((b[2]-Z)/(b[2]-m[2]),0,1); ax=b[None]*(1-t[:,None])+m[None]*t[:,None]; dist=np.hypot(X-ax[:,0],Y-ax[:,1]); manga=(Z>.085)&(dist>np.interp(Z,[.09,.2,.3],[.056,.064,.07]))
    f=1-sm(.165,.245,Z); f=np.where(manga,0,f); mm=1-sm(-.012,.022,Z)
    w=np.where((Z<.10)&(dist>.082),0,w)
    for k in T: T[k]*=1-w
    omb=sm(.44,.56,Z)*.5; W['Ombro'+l]+=w*omb; W['Braco'+l]+=w*(1-omb)*(1-f); W['Antebraco'+l]+=w*f*(1-mm)*(1-omb); W['Mao'+l]+=w*f*mm*(1-omb)
# pernas e casaco
desce=np.where(corp,1-sm(-.03,.10,Z),0); br=W['BracoE']+W['AntebracoE']+W['MaoE']+W['BracoD']+W['AntebracoD']+W['MaoD']
for l,s in (('E',1),('D',-1)):
    a,b,c=(np.array(J[k+l]) for k in('Coxa','Canela','Pe')); t=np.clip((a[2]-Z)/(a[2]-b[2]),0,1); u=np.clip((b[2]-Z)/(b[2]-c[2]),0,1); ax=np.where((Z>b[2])[:,None],a*(1-t[:,None])+b*t[:,None],b*(1-u[:,None])+c*u[:,None]); d=np.hypot(X-ax[:,0],Y-ax[:,1]); W['_d'+l]=d
lado=sm(-.05,.05,X-.057); dm=np.where(X>.057,W.pop('_dE'),W.pop('_dD')); perna=corp&(Z<.10)&((dm<np.interp(Z,[-.6,-.45,-.2,0],[.125,.118,.118,.13]))|(Z<-.752)); print('PERNA',int(perna.sum()),'CASACO',int((corp&(Z<.0)&~perna&(br<.5)).sum()))
for l,wl in (('E',lado),('D',1-lado)):
    j=1-sm(-.53,-.41,Z); p=1-sm(-.885,-.835,Z); cx=np.where(perna,desce,0)*(1-br); pt=(1-sm(-.12,-.09,Y-(J['Pe'+l][1])))*(Z<-.86)
    lad=np.where(Z<-.3,(np.abs(X-J['Coxa'+l][0])<np.abs(X-J['Coxa'+('D' if l=='E' else 'E')][0])).astype(float),wl)
    W['Coxa'+l]+=cx*lad*(1-j); W['Canela'+l]+=cx*lad*j*(1-p); W['Pe'+l]+=cx*lad*p*(1-pt); W['Ponteira'+l]+=cx*lad*p*pt
    saia=np.where(corp&~perna,desce,0)*(1-br)*(.10+.52*sm(.05,.60,-Z)); W["Coxa"+l]+=saia*wl
tw=sum(W.values()); 
for k in T: T[k]*=np.where(tw>0,np.maximum(0,1-tw)/np.maximum(sum(T.values()) if False else 1,1e-9),1)
# panos
for pt_,(z0,z1,mx) in {2:(.05,-.50,.62),3:(.05,-.5,.55)}.items():
    s=part==pt_; k=sm(0,1,(z0-Z)/(z0-z1))*mx; 
    for a in list(W)+list(T): (W if a in W and a not in T else T)[a][s]=0
    W['CoxaE'][s]=k[s]; T['Quadril'][s]=1-k[s]
for q in(5,):
    s=part==q; k=sm(-.05,.20,Z)
    for a in W: W[a][s]=0
    for a in T: T[a][s]=0
    T['Coluna2'][s]=k[s]; T['Quadril'][s]=(1-k[s])*.7; W['CoxaE'][s]=(1-k[s])*.3
s=part==4; k=sm(.02,.18,Z)
for a in W: W[a][s]=0
for a in T: T[a][s]=0
T['Coluna'][s]=k[s]; T['Quadril'][s]=(1-k[s])*.75; W['CoxaD'][s]=(1-k[s])*.25
for k in T: W[k]=W[k]+T[k]
M=np.stack([W[k] for k in J],1); M[M.sum(1)<1e-4,list(J).index('Quadril')]=1; M/=M.sum(1,keepdims=True)
# amacia os pesos pelos vizinhos (não nas pernas/cabeça)
E=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); macio=corp&~(perna&(Z<-.05))&((Z<-.26)|(Z>.40))
for _ in range(4):
    A=np.zeros_like(M); c=np.zeros(n); np.add.at(A,E[:,0],M[E[:,1]]); np.add.at(A,E[:,1],M[E[:,0]]); np.add.at(c,E[:,0],1); np.add.at(c,E[:,1],1); M=np.where(macio[:,None],.5*M+.5*A/np.maximum(c,1)[:,None],M)
i=np.argsort(-M,1)[:,4:]; np.put_along_axis(M,i,0,1); M/=M.sum(1,keepdims=True)
# armadura do elenco, com as juntas do Ben
antes=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=K); novos=[x for x in bpy.data.objects if x not in antes]; arm=next(x for x in novos if x.type=='ARMATURE')
for x in novos:
    if x.type=='MESH': bpy.data.objects.remove(x)
arm.animation_data_clear(); arm.name='BenEsqueleto'; desl=Vector((-.055,0,.997)); 
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); C.view_layer.objects.active=arm; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
kc=arm.data.bones['Cabeca'].head_local.copy(); vel={b.name:b.head_local.copy() for b in arm.data.bones}; bpy.ops.object.mode_set(mode='EDIT')
for b in arm.data.edit_bones: b.use_connect=False
for b in arm.data.edit_bones:
    v=b.tail-b.head
    if b.name in J: h_=Vector(J[b.name])+desl
    elif b.name=='Raiz': h_=Vector((0,0,0)); v=Vector((0,0,1.0))
    else: h_=Vector(J['Cabeca'])+desl+(vel[b.name]-kc)
    b.head=h_; b.tail=h_+v
bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
q=[list(J).index(k+l) for k in('Braco','Antebraco','Mao','Ombro') for l in 'ED']; bw=M[:,q].sum(1); bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.index_update(); mal=[f for f in bm.faces if max(bw[v.index] for v in f.verts)-min(bw[v.index] for v in f.verts)>.45 and max(v.co.z for v in f.verts)<.36]; print('PONTES',len(mal)); bmesh.ops.delete(bm,geom=mal,context='FACES_ONLY')
visto=set(); lixo=[]
for f0 in bm.faces:
    if f0.index in visto: continue
    pilha=[f0]; visto.add(f0.index); ilha=[]
    while pilha:
        f=pilha.pop(); ilha.append(f)
        for v in f.verts:
            for g_ in v.link_faces:
                if g_.index not in visto: visto.add(g_.index); pilha.append(g_)
    if len(ilha)<90: lixo+=ilha
print('FARELOS',len(lixo)); bmesh.ops.delete(bm,geom=lixo,context='FACES_ONLY'); bm.to_mesh(me); bm.free()
me.transform(__import__('mathutils').Matrix.Translation(desl)); me.attributes.remove(me.attributes['parte'])
for q,k in enumerate(J):
    g=o.vertex_groups.new(name=k); w=M[:,q]
    for val in np.where(w>.004)[0]: g.add([int(val)],float(w[val]),'REPLACE')
o.parent=arm; o.modifiers.new('esq','ARMATURE').object=arm
me.materials.clear(); m=bpy.data.materials.new('Ben'); m.use_nodes=True; m.use_backface_culling=False; b=m.node_tree.nodes['Principled BSDF']; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+'ben_cor'+SX+'.png'); t.image.pack(); m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.78; b.inputs['Metallic'].default_value=0; me.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=D+'ben'+SX+'.blend')
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=D+('ben_arena.glb' if SX else 'ben.glb'),use_selection=True,export_image_format='WEBP',export_image_quality=90,export_animations=False,export_yup=True); print('FEITO')
