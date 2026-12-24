from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene
for res in ((960,540),(1280,720)):
    sc.render.resolution_x,sc.render.resolution_y=res; bpy.context.view_layer.update()
    print(m.frame_metadata('page',sc,res)['corners'])
import json
pg=bpy.data.objects['page_main']; print(pg.matrix_world); print([tuple(v.co) for v in pg.data.vertices][:1], sc.camera.matrix_world)
