import bpy, numpy as np, os
sc=bpy.context.scene; v=sc.view_settings
v.view_transform='AgX'; v.look='AgX - Base Contrast'; v.exposure=0
rows=[('amber',(1,.30,.03)),('amber x brown',(.069,.0126,.00081)),('gold x brown',(.069,.0311,.0119)),('cloth red',(1,.04,0))]
S=[2**(k/2) for k in range(-8,13)]
im=bpy.data.images.new('t',len(S),len(rows),float_buffer=True,alpha=False)
px=np.ones((len(rows),len(S),4),np.float32)
for j,(n,c) in enumerate(rows):
    c=np.array(c)/max(c)
    for i,s in enumerate(S): px[j,i,:3]=c*s
im.pixels.foreach_set(px.ravel())
p='$WORK/gmr/ramp.png'
sc.render.image_settings.file_format='PNG'; im.save_render(p,scene=sc)
o=bpy.data.images.load(p); o.colorspace_settings.name='Non-Color'
a=np.empty(len(o.pixels),np.float32); o.pixels.foreach_get(a); a=(a.reshape(len(rows),len(S),4)*255).round().astype(int)
for j,(n,c) in enumerate(rows):
    print(n); print('  '+' '.join('%.2f:%d,%d,%d'%(s,*a[j,i,:3]) for i,s in enumerate(S)))
