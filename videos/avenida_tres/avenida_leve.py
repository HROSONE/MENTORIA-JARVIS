import bpy, bmesh, math, time, numpy as np, collections
S='/tmp/claude-0/s/667494073717/scratchpad/'; D=bpy.data; t0=time.time(); rnd=np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=S+'pista/t1a/quarto.glb'); C=bpy.context.scene.collection
bpy.context.view_layer.update(); MW={o:o.matrix_world.copy() for o in D.objects}
for o,m in MW.items(): o.parent=None; o.matrix_world=m
bpy.context.view_layer.update()
for o in list(D.objects):
    if o.type!='MESH' or o.name.startswith(('bic','moch','MATG','alca')): D.objects.remove(o,do_unlink=True)
def le(me):
    n=len(me.vertices); P=np.empty(n*3,'f4'); me.vertices.foreach_get('co',P); me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',T); L=np.empty(len(T),'i4'); me.loop_triangles.foreach_get('loops',L); U=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',U) if me.uv_layers else U.fill(0); return P.reshape(-1,3),T.reshape(-1,3),U.reshape(-1,2)[L].reshape(-1,3,2)
def cria(nome,P,T,U,mat):
    us=np.unique(T.ravel()); mp=np.zeros(len(P),'i4'); mp[us]=np.arange(len(us)); me=D.meshes.new(nome); me.from_pydata(P[us].tolist(),[],mp[T].tolist()); l=me.uv_layers.new(); l.data.foreach_set('uv',U.reshape(-1).astype('f4')); [me.materials.append(m) for m in mat]; return me
def ilhas(P,T):
    pai=np.arange(len(P))
    for _ in range(30):
        m=np.minimum.reduce([pai[T[:,0]],pai[T[:,1]],pai[T[:,2]]]); q=pai.copy(); [np.minimum.at(q,T[:,k],m) for k in range(3)]; q=q[q]
        if (q==pai).all(): break
        pai=q
    return pai
def folhagem(me,f,g):
    """fica com a fração f das folhas, cada uma g vezes maior"""
    P,T,U=le(me); _,wl=np.unique(np.round(P,4),axis=0,return_inverse=True); wl=wl.ravel(); i=ilhas(np.zeros(wl.max()+1),wl[T])[wl]; u,inv=np.unique(i,return_inverse=True); c=np.zeros((len(u),3)); n=np.bincount(inv); [c.__setitem__((slice(None),k),np.bincount(inv,P[:,k])/n) for k in range(3)]; P=(c[inv]+(P-c[inv])*g).astype('f4'); fica=rnd.random(len(u))<f; k=fica[inv[T[:,0]]]; print('FOLHA',me.name,len(u),'->',int(fica.sum())); return cria(me.name+'_v',P,T[k],U[k],me.materials)
def dizima(o,r):
    m=o.modifiers.new('d','DECIMATE'); m.ratio=r; dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); return me
G=collections.defaultdict(list); [G[o.data.name if o.name.startswith('arv') else o.name].append(o) for o in D.objects]
for k,L in list(G.items()):
    n=L[0].name.split('.')[0]; new=None
    if n=='arv_branches_l': new=dizima(L[0],.022)
    elif n=='arv_branches': new=dizima(L[0],.07)
    elif n=='arv_trunk_l': new=dizima(L[0],.25)
    elif n=='arv_trunk': new=dizima(L[0],.35)
    elif n=='arv_flores': new=folhagem(L[0].data,.40,1.45)
    elif n=='arv_folhas': new=folhagem(L[0].data,.34,1.5)
    elif n=='arv_flores_l': new=folhagem(L[0].data,.45,1.35)
    elif n=='arv_folhas_l': new=folhagem(L[0].data,.40,1.35)
    if new and n in ('arv_flores','arv_folhas','arv_flores_l','arv_folhas_l'):
        q=D.objects.new('q',new); C.objects.link(q); new=dizima(q,.45); D.objects.remove(q,do_unlink=True)
    if new:
        for o in L: o.data=new
# miudezas da cidade: o que está longe e é menor que um pixel sai
for n in ('cid_pre','cid_alu','cid_brc','cid_laje','cid_esc','cid_ant','mato_mato1','mato_mato2','folhas_folhas'):
    o=D.objects.get(n)
    if not o: continue
    P,T,U=le(o.data); M=np.array(o.matrix_world); W=P@M[:3,:3].T+M[:3,3]; c=W[T].mean(1); i=ilhas(P,T); u,inv=np.unique(i,return_inverse=True); lo=np.full((len(u),3),1e9); hi=-lo; [ (np.minimum.at(lo[:,k],inv,W[:,k]),np.maximum.at(hi[:,k],inv,W[:,k])) for k in range(3)]; tam=np.sort(hi-lo,1); d=np.maximum(0,np.maximum(-55-c[:,1],c[:,1]+20))+np.maximum(0,np.abs(c[:,0])-14)*2
    fino=tam[inv[T[:,0]]][:,1]; k=(fino>d*.0016)
    if n.startswith('mato'): k=(c[:,1]>-62)&(c[:,1]<25)&(rnd.random(len(u))<.6)[inv[T[:,0]]]
    if n=='folhas_folhas': k=(c[:,1]>-70)&(c[:,1]<30)
    print('MIUDO',n,len(T),'->',int(k.sum())); o.data=cria(n+'_v',P,T[k],U[k],o.data.materials)
F=[o for o in D.objects if o.name.split('.')[0]=='fio']; Q=[]
for o in F:
    y=(o.matrix_world@o.data.vertices[0].co).y
    if y>60 or y<-90: D.objects.remove(o,do_unlink=True); continue
    o.data=dizima(o,.10)
# junta por material e por trecho de rua (o que está fora da tela não é desenhado)
bpy.context.view_layer.update(); J=collections.defaultdict(list)
for o in D.objects:
    c=o.matrix_world.translation; y=c.y if abs(c.y)>.01 else 0; grande=o.name.startswith(('cid','chao','poste','mato','folhas','semaforo','fio')); J[(o.data.materials[0].name, 'g' if grande else int((y+300)//24))].append(o)
fim=[]
for (m,z),L in J.items():
    if len({o.data.name for o in L})==1 and L[0].name.startswith('arv'): fim+=L; continue
    bpy.ops.object.select_all(action='DESELECT'); 
    for o in L: 
        if o.data.users>1: o.data=o.data.copy()
        o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    L[0].name=f'{m}_{z}'; fim.append(L[0])
tri=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in D.objects if o.type=='MESH'); H=collections.Counter(); [H.update({o.data.materials[0].name:len(o.data.polygons)}) for o in D.objects if o.type=='MESH']; print('PESO',H.most_common(16)); print('LEVE tri',tri,'obj',len(D.objects),round(time.time()-t0,1),'s')
bpy.ops.export_scene.gltf(filepath=S+'leve/avenida.glb',export_format='GLB',export_image_format='AUTO',export_apply=True,export_animations=False,export_yup=True,export_materials='EXPORT')
import os; print('GLB',os.path.getsize(S+'leve/avenida.glb')//1048576,'MB',round(time.time()-t0,1),'s')
