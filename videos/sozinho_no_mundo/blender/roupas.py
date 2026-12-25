"""Troca de roupa do Henrizinho. pijama() está em cenas_hospital; moletom(A) põe o moletom roxo por cima (sem simulação: segue o esqueleto)."""
import bpy, os, math
from mathutils import Matrix, Vector
AQ = os.path.dirname(os.path.abspath(__file__)); D = bpy.data
def moletom(A, pos, giro):
    velha = A.O['camiseta']; D.objects.remove(velha, do_unlink=True)
    with D.libraries.load(AQ + '/moletom.blend') as (de, para): para.objects = ['moletom']
    o = para.objects[0]; o.name = 'camiseta'; bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(math.radians(giro), 4, 'Z'); next(m for m in o.modifiers if m.type == 'ARMATURE').object = A.arm; o['camisa'] = AQ + '/tex/moletom.png'; A.O['camiseta'] = o
    for x in [x for x in D.objects if x.type == 'ARMATURE' and x != A.arm]: D.objects.remove(x, do_unlink=True)
    return o
