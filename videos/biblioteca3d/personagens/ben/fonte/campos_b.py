# Ben: tronco/frente (h2/corpo) + costas e braços inteiros (h2/costas), emenda macia; cabeça com gola alta (h2/cabeca).
import bpy,time,numpy as np,pyopenvdb as vdb
t0=time.time(); VX=.0042; HW=9
def le(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); o=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]; me=o.data; me.calc_loop_triangles(); m=np.array(o.matrix_world); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]; t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); return v.astype(np.float32),t.reshape(-1,3)
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
A,tA=le('h2/corpo_0.glb'); C,tC=le('h2/costas_0.glb'); C[:,:2]*=-1; C[:,1]+=.125; C[:,0]+=.008
CUT=.012
# saia do casaco: a silhueta das costas encosta na da frente, altura por altura
zs=np.arange(-.72,-.10,.04); dE=[];dD=[]
for z in zs:
    q=lambda V:V[(abs(V[:,2]-z)<.012)&(abs(V[:,1]-CUT)<.02)][:,0]
    a,c=q(A),q(C); f=lambda s,p:np.percentile(s,p) if len(s)>8 else np.nan
    dE.append(f(a,2)-f(c,2)); dD.append(f(a,98)-f(c,98))
lim=lambda d:np.convolve(np.pad(np.clip(np.nan_to_num(np.array(d)),-.06,.06),1,'edge'),[.25,.5,.25],'valid'); dE,dD=lim(dE),lim(dD); print('SAIA',np.round(dE,3),np.round(dD,3))
z=C[:,2]; x=C[:,0]; amp=1-sm(-.28,-.16,z); ombros=1-sm(.07,.30,C[:,1]); peso=np.clip((x-.045)/.2,-1,1)
pass
lo=np.array([-.52,-.46,-1.03]); hi=np.array([.52,.56,1.03]); N=tuple(int(round((b-a)/VX)) for a,b in zip(lo,hi))
def campo(v,t):
    g=vdb.FloatGrid.createLevelSetFromPolygons(((v-lo)/VX).astype(np.float64),triangles=t.astype(np.uint32),transform=vdb.createLinearTransform(1.0),halfWidth=HW); a=np.empty(N,np.float32); g.copyToArray(a,ijk=(0,0,0)); return a
a=campo(A,tA); c=campo(C,tC); print('CAMPOS',N,round(time.time()-t0,1),'s')
np.savez('h2/campos_b.npz',a=a.astype(np.float16),c=c.astype(np.float16),lo=lo,VX=VX)
