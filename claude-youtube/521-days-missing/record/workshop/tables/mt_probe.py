import json
sc=bpy.context.scene; bpy.context.view_layer.update()
H=m._homography(sc,(960,540)); json.dump(H,open('$WORK/tables/H.json','w'))
print('mats',[mm.name for mm in bpy.data.objects['map_string'].data.materials])
