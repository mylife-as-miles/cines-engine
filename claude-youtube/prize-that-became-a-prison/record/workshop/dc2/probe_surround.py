import sys
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, S); sys.path.insert(0, S + "/stages")
import bpy
import setkit as sk, props
sk.reset()
h = props.load("cell-door", size=2.1, axis="z", loc=(0, 0, 0))
bpy.context.view_layer.update()
ob = [o for o in h.children_recursive if o.type == "MESH"][0]
mw = ob.matrix_world
pts = [mw @ v.co for v in ob.data.vertices]
fr = [p for p in pts if p.x > 0.342 and 1.0 < p.z < 2.0 and abs(p.y) < 0.45]
print("proud verts near window:", len(fr))
print(" y", round(min(p.y for p in fr),3), round(max(p.y for p in fr),3), " z", round(min(p.z for p in fr),3), round(max(p.z for p in fr),3), " x max", round(max(p.x for p in fr),3))
for zb in [1.0,1.1,1.15,1.2,1.25,1.3,1.4,1.5,1.6,1.7,1.75,1.8,1.85,1.9]:
    s = [p for p in fr if zb <= p.z < zb + 0.05]
    if s: print(f"  z {zb:.2f} n {len(s):4d} y {min(p.y for p in s):.3f}..{max(p.y for p in s):.3f} xmax {max(p.x for p in s):.3f}")
# whole face: proud elsewhere (hinges etc.)
oth = [p for p in pts if p.x > 0.345 and not (1.0 < p.z < 2.0 and abs(p.y) < 0.45) and not (0.64 < p.z < 1.14 and abs(p.y) < 0.26)]
print("other proud verts", len(oth))
import collections
c = collections.Counter((round(p.y, 1), round(p.z, 1)) for p in oth)
print(sorted(c.items())[:80])
print("---- x profile")
for (y0, y1, z0, z1, nm) in [(-0.4, 0.4, 0.2, 0.6, "lower leaf"), (-0.4, 0.4, 1.85, 2.0, "upper leaf"), (-0.3, -0.2, 1.2, 1.8, "beside window L"), (0.2, 0.3, 1.2, 1.8, "beside window R"),
                              (-0.05, 0.05, 1.72, 1.82, "above window"), (-0.05, 0.05, 1.18, 1.28, "below window"), (-0.55, -0.45, 0.5, 1.5, "hinge edge"), (0.45, 0.55, 0.5, 1.5, "latch edge")]:
    s = sorted(p.x for p in pts if y0 < p.y < y1 and z0 < p.z < z1 and p.x > 0)
    if s:
        import statistics
        print(f"  {nm:16s} n {len(s):5d} x p10 {s[len(s)//10]:.3f} median {statistics.median(s):.3f} p90 {s[9*len(s)//10]:.3f} max {s[-1]:.3f}")
