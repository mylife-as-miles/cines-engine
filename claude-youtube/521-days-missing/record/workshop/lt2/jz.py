"""zoom from above on a part of the jacket: jz.py start|settled cx cy width out"""
import sys, os
S = os.environ["S"]
src = open(S + "/jv.py").read()
head, tail = src.split("rows = []\n")
mode, cx, cy, w, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
sys.argv = ["x", mode, "0", out]
exec(head)
V = V0
f = 640 / w * 2.0
img = view(V, (cx, cy - 0.9, 1.8), (cx, cy, 0.03), f, 640, 420, (0.5, 0.35, 0.6))
img = np.clip(img, 0, 1) ** (1 / 2.2)
im = bpy.data.images.new("v", img.shape[1], img.shape[0]); a = np.ones((*img.shape[:2], 4), np.float32); a[..., :3] = img[::-1]
im.pixels.foreach_set(a.ravel()); im.filepath_raw = out; im.file_format = "PNG"; im.save()
