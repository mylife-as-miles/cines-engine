import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy, numpy as np
import setkit as sk, props
sk.reset()
for name, size, axis in (("dawn-suitcase", 0.66, "z"), ("extra-bag-closed", 0.75, "long")):
    h = props.load(name, size=size, axis=axis)
    for img in bpy.data.images:
        if img.name.startswith("Color") and img.get("done") is None:
            img["done"] = 1
            a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(-1, 4)[::7]
            lum = 0.2126 * a[:, 0] + 0.7152 * a[:, 1] + 0.0722 * a[:, 2]
            used = lum[a[:, 3] > 0.5]
            print(name, img.name, img.colorspace_settings.name, "pcts", [round(float(np.percentile(used, p)), 4) for p in (5, 25, 50, 75, 90, 97, 99.5)],
                  "mean rgb", np.round(a[:, :3].mean(0), 4))
