import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
import props, setkit as sk
sk.reset()
h = props.load("gate-seating", size=2.4, axis="long")
print("TP holder scale", tuple(h.scale))
for im in bpy.data.images:
    if im.size[0] == 0: continue
    a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(-1, 4)
    if im.name.startswith("Color"):
        lum = a[:, :3].mean(1)
        print("TP color lum hist", np.histogram(lum, bins=10, range=(0, 1))[0].tolist())
    if im.name.startswith("ORM"):
        for c, n in ((1, "rough"), (2, "metal")):
            print("TP", n, "hist", np.histogram(a[:, c], bins=10, range=(0, 1))[0].tolist())
        lum_c = None
# joint: metallic vs colour luminance
ims = {im.name.split("_")[0]: im for im in bpy.data.images if im.size[0]}
def arr(im):
    a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32); im.pixels.foreach_get(a); return a.reshape(-1, 4)
c, o = arr(ims["Color"]), arr(ims["ORM"])
lum = c[:, :3].mean(1)
for lo, hi in ((0, 0.1), (0.1, 0.2), (0.2, 0.35), (0.35, 0.6), (0.6, 1.01)):
    sel = (lum >= lo) & (lum < hi)
    if sel.sum():
        print(f"TP lum {lo}-{hi}: n {sel.sum()} metal mean {o[sel, 2].mean():.2f} rough mean {o[sel, 1].mean():.2f}")
me = [x for x in h.children_recursive if x.type == "MESH"][0]
vs = np.array([v.co[:] for v in me.data.vertices])
print("TP mesh local extent", vs.min(0).round(3).tolist(), vs.max(0).round(3).tolist(), "obj scale", tuple(me.scale), "world scale", me.matrix_world.to_scale()[:])
