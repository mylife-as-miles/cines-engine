import bpy, sys, numpy as np
sys.path.insert(0, 'tools/previs')
import previs as PV
from PIL import Image
cam = PV.new_scene(False)
P = PV.DAWN
PV.ground(P)
a = PV.cyl("a", 2, 30, (-6, 40, 15), (0.945, 0.957, 0.949, 0.45))
b = PV.cyl("b", 2, 30, (6, 40, 15), (2.4, 2.4, 2.4, 0.45))
print("stored", tuple(b.color))
PV.sun(0, -70, 30)
PV.aim(cam, (0, 0, 1.7), 0, 14, 40)
PV.SC.render.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
im = np.asarray(Image.open(sys.argv[-1]).convert("RGBA"))
for x in (455, 825):
    col = im[150:300, x-6:x+6].reshape(-1, 4).mean(0)
    print(x, col.round())
