import math, sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import setkit as sk
a = sys.argv[sys.argv.index("--") + 1:]
name, size, axis, out = a[0], float(a[1]), a[2], a[3]
sk.reset()
import props
h = props.load(name, size=size, axis=axis, sat=1.0)
d = h["dims"]
r = max(d) * 1.25
sk.area_light("top", (0, 0, r * 2), (r * 2, r * 2), 300 * r * r)
sk.box("floor", (r * 8, r * 8, 0.01), (0, 0, -0.005), sk.mat("f", (0.12, 0.12, 0.12), 0.8))
sc = bpy.context.scene
for i, ang in enumerate((45, 135, 225, 315)):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    t = math.radians(ang)
    sk.camera((r * 1.5 * math.cos(t), r * 1.5 * math.sin(t), r * 1.3), (0, 0, d[2] * 0.45), lens=40)
    sk.render(out.replace(".png", f"_{ang}.png"), 16, (480, 360), exposure=-1.0)
