import sys, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.endswith(("_Baked_hair_cards", "_Individual_brow_hairs")):
        a = o.data.attributes["Color"]
        c = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get("color", c); c = c.reshape(-1, 4)
        lum = c[:, :3].mean(1)
        print(o.name, a.domain, a.data_type, "n", len(c), "frac lum>0.1", (lum > 0.1).mean().round(3), ">0.2", (lum > 0.2).mean().round(3), "median rgb", np.median(c[:, :3], 0).round(4), "hist", np.histogram(lum, bins=[0, .03, .05, .08, .12, .2, .3, .5, 1])[0])
        # sRGB of median
        m = np.median(c[:, :3], 0)
        print("  median as sRGB hex", "#" + "".join("%02x" % int(round(255 * (1.055 * x ** (1 / 2.4) - 0.055 if x > 0.0031308 else 12.92 * x))) for x in m))
