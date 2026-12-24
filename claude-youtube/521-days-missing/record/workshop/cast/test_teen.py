import sys, time, math
S="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
D="$WORK/cast"
sys.path.insert(0, S); sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, D)
import bpy, setkit as sk
sk.reset()
import people, probe
tag = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "a"
poses = sys.argv[sys.argv.index("--")+2].split(",") if "--" in sys.argv and len(sys.argv) > sys.argv.index("--")+2 else ["stand","sit_floor","sit_edge"]
t0=time.time()
X = {"stand": 0.0, "sit_floor": 1.6, "sit_edge": 3.2}
for p in poses:
    h = people.teen(f"T_{p}", pose=p, seat_z=0.45)
    h.location.x = X[p]
    print("built", p, round(time.time()-t0,1), flush=True)
bpy.context.view_layer.update()
tint = {"_body": 0.85, "_hood": 0.55, "_hoodie": 0.55, "casualsuit02": 0.35, "shoes": 0.3}
for p in poses:
    x = X[p]
    zc = 1.0 if p == "stand" else 0.55
    for view, loc in (("back", (x + 0.25, 1.9, zc + 0.45)), ("side", (x - 2.0, -0.1, zc + 0.05)), ("q", (x - 1.3, 1.3, zc + 0.3)),
                      ("sideR", (x + 2.0, -0.25, zc + 0.05))):
        lens = 50 if p == "stand" else 60
        probe.shade(dict(loc=loc, aim=(x, -0.05, zc), lens=lens), f"{D}/{tag}_{p}_{view}.png", res=(300, 300), tint=tint,
                    objs=[o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(f"T_{p}")])
print("total", round(time.time()-t0,1))
