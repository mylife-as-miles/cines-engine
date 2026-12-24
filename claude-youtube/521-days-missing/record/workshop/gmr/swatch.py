import bpy, numpy as np, subprocess, sys
sc=bpy.context.scene
sc.view_settings.view_transform="AgX"
looks=[l.identifier for l in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
sc.view_settings.look="AgX - Base Contrast" if "AgX - Base Contrast" in looks else "None"
sc.view_settings.exposure=0
sc.render.image_settings.file_format="PNG"
hues=[(1,.55,.2),(1,.45,.12),(1,.38,.06),(1,.30,.03),(1,.22,.01),(1,.15,0)]
lv=[0.05,0.1,0.18,0.3,0.5,0.8,1.2,2,3.5,6]
W,H=len(lv)*64,len(hues)*64
a=np.ones((H,W,4),np.float32)
for i,h in enumerate(hues):
    for j,l in enumerate(lv):
        a[(len(hues)-1-i)*64:(len(hues)-i)*64,j*64:(j+1)*64,:3]=np.array(h)*l
im=bpy.data.images.new("s",W,H,float_buffer=True); im.colorspace_settings.name="Linear Rec.709"
im.pixels.foreach_set(a.ravel())
im.save_render(sys.argv[-1],scene=sc)
