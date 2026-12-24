import bpy, numpy as np
D='$WORK/gmr/'
sc=bpy.context.scene; v=sc.view_settings; v.view_transform='AgX'; v.look='AgX - Base Contrast'; v.exposure=0
c=np.array([1.0,.55,.27]); S=2.0**np.linspace(-9,3,241)                     # hair in gold light, along its measured hue
def view(px):
    h,w=px.shape[:2]; im=bpy.data.images.new('t',w,h,float_buffer=True); q=np.ones((h,w,4),np.float32); q[...,:3]=px; im.pixels.foreach_set(q.ravel())
    sc.render.image_settings.file_format='PNG'; im.save_render(D+'r2.png',scene=sc); o=bpy.data.images.load(D+'r2.png'); o.colorspace_settings.name='Non-Color'
    a=np.empty(w*h*4,np.float32); o.pixels.foreach_get(a); bpy.data.images.remove(o); return (a.reshape(h,w,4)[...,:3]*255)
np.savez(D+'ramp2.npz',S=S,D=view((c*S[:,None])[None])[0])
