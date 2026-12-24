import bpy, numpy as np, glob
for f in sorted(glob.glob("small_Color_*.png")):
    im = bpy.data.images.load(f)
    a = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(a); a=a.reshape(-1,4)[:,:3]
    lin = np.where(a<=0.04045, a/12.92, ((a+0.055)/1.055)**2.4)
    lum = lin@np.array([0.2126,0.7152,0.0722])
    print(f[12:20], "mean lin rgb", lin.mean(0).round(4), "lum mean", lum.mean().round(4), "median", np.median(lum).round(4), "p10/p90", np.percentile(lum,10).round(4), np.percentile(lum,90).round(4))
