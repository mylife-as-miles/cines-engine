import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy, numpy as np
import props
bpy.ops.wm.read_factory_settings(use_empty=True)
h = props.load("handbag-tote", size=0.35, axis="long")
o = [c for c in h.children_recursive if c.type == "MESH"][0]
nt = o.material_slots[0].material.node_tree
for lab in ("BASE COLOR", "METALLIC ROUGHNESS"):
    img = next(n.image for n in nt.nodes if n.type == "TEX_IMAGE" and n.label == lab)
    W, H = img.size
    a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(H, W, 4)
    x0, x1, y0, y1 = 420, 660, 180, 300
    blk = a[y0:y1, x0:x1, :3]
    ref = np.median(a[215:260, 560:640, :3].reshape(-1, 3), axis=0)
    diff = np.abs(blk - ref).sum(axis=2)
    print(lab, "ref", ref.round(3))
    for yy in range(y1 - y0 - 6, -1, -6):
        print(f"{y0+yy:4d} " + "".join("#" if diff[yy:yy+6, xx:xx+6].max() > 0.15 else ("+" if diff[yy:yy+6, xx:xx+6].max() > 0.07 else ".") for xx in range(0, x1 - x0, 6)))
    print("     " + "".join(str(((x0 + xx) // 10) % 10) if (x0 + xx) % 60 < 6 else " " for xx in range(0, x1 - x0, 6)))
