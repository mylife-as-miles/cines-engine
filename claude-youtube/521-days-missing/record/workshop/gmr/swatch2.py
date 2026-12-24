import bpy, numpy as np, subprocess, sys
sc=bpy.context.scene
vts=[v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items]
looks=[l.identifier for l in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
print(vts, looks)
hues=[(1,.38,.06),(1,.30,.03),(1,.22,.01),(1,.15,0),(1,1,1)]
lv=[0.02,0.05,0.1,0.18,0.3,0.5,0.8,1.2,2,3.5]
W,H=len(lv)*64,len(hues)*64
a=np.ones((H,W,4),np.float32)
for i,h in enumerate(hues):
    for j,l in enumerate(lv):
        a[(len(hues)-1-i)*64:(len(hues)-i)*64,j*64:(j+1)*64,:3]=np.array(h)*l
im=bpy.data.images.new("s",W,H,float_buffer=True); im.colorspace_settings.name="Linear Rec.709"
im.pixels.foreach_set(a.ravel())
sc.render.image_settings.file_format="PNG"
for k,(vt,lk) in enumerate((("AgX","AgX - Base Contrast"),("AgX","AgX - Punchy"),("AgX","AgX - Medium High Contrast"),("Khronos PBR Neutral","None"),("Filmic","None"),("Standard","None"))):
    try:
        sc.view_settings.view_transform=vt; sc.view_settings.look=lk
    except Exception as e: print(vt,lk,e); continue
    im.save_render(f"{sys.argv[-1]}/sw_{k}.png",scene=sc)
