import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import setkit as sk, props
import numpy as np
for name in ("judge-chair", "gallery-bench", "microphone"):
    sk.reset()
    h = props.load(name, size=1.0, axis="z")
    for im in bpy.data.images:
        if im.name.startswith("Color_"):
            im.scale(512, 512)
            px = np.array(im.pixels[:]).reshape(-1, 4)
            a = px[:, 3] > 0.5
            print(name, "mean albedo (srgb)", px[a, :3].mean(0).round(3), "p10", np.percentile(px[a, :3], 10, axis=0).round(3), "p90", np.percentile(px[a, :3], 90, axis=0).round(3))
            im.filepath_raw = f"$WORK/court/tex_{name}.png"
            im.file_format = "PNG"
            im.save()
