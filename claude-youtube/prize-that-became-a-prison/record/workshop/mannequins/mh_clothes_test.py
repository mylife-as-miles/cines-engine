import sys, bpy, traceback, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast
C = "$WORK/mh_pack/unpacked/clothes/"
sk.reset()
cast._setup()
HS = cast.HS
t0 = time.time()
def dress(holder, items):
    body = bpy.data.objects[holder["body"]]
    out = []
    for it in items:
        try:
            ob = HS.add_mhclo_asset(C + f"{it}/{it}.mhclo", body, asset_type="Clothes")
            out.append(ob)
            print("ADDED", it, ob.name if ob else None, "parent", ob.parent.name if ob and ob.parent else None,
                  "mods", [(m.type, getattr(m, "object", None) and m.object.name) for m in ob.modifiers] if ob else None)
        except Exception:
            traceback.print_exc()
    print("BODY mods", [(m.type, m.name) for m in body.modifiers])
    return out
d = cast.person("Dawn", gender=0.0, height_cm=168, age=0.45, hair="bun", location=(-0.45, 0, 0))
dress(d, ["female_casualsuit01", "shoes01"])
m = cast.person("Man", gender=1.0, height_cm=178, age=0.45, hair="short", location=(0.45, 0, 0))
dress(m, ["male_casualsuit01", "shoes02"])
rigged.pose_figure(d, {"head": (10, 0), "l_arm": (5, 5, 14), "r_arm": (5, 5, 14)})
rigged.pose_figure(m, {"head": (4, 10), "l_arm": (5, 5, 12), "r_arm": (12, 5, 30)})
print("BUILT", round(time.time() - t0, 1), "s")
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.22, 0.22, 0.23)))
for loc, en in (((-2, -3, 4), 500), ((3, -1, 3), 170), ((0, 3, 3), 350)):
    l = sk.area_light("k", loc, (2, 2), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
sk.camera((0.6, -3.4, 1.1), (0.0, 0, 0.92), lens=40)
sk.render(sys.argv[-1], 20, (1280, 900), exposure=0.0, world=0.1)
