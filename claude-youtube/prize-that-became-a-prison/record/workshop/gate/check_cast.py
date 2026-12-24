import os, sys, time
ST = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, ST)
sys.path.insert(0, os.path.join(ST, "stages"))
import bpy
import setkit as sk
sk.reset()
t = time.time()
import departure_gate as g
g.build(cast=True)
print("BUILD", round(time.time() - t, 1), "s")
import departure_gate_aircraft as ac
for n in ("aircraft_ws_-1", "aircraft_ws_1", "aircraft_side_-1_0", "aircraft_side_-1_1", "aircraft_side_1_0", "aircraft_ws_seal_-1"):
    ob = bpy.data.objects.get(n)
    if ob is None:
        print(n, "MISSING"); continue
    me = ob.data
    vs = [ob.matrix_world @ v.co for v in me.vertices]
    if not vs:
        print(n, "EMPTY"); continue
    lo = [min(v[i] for v in vs) for i in range(3)]; hi = [max(v[i] for v in vs) for i in range(3)]
    print(n, len(me.polygons), "faces", "x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
for n in ("jb_cab", "jb_tunnel_0", "jb_tunnel_1", "jb_fold_9", "jb_fold_0", "belt_aft_chassis", "cart_0_deck", "mast_head_1", "aircraft_cowl_-1"):
    ob = bpy.data.objects.get(n)
    print(n, tuple(round(c, 2) for c in ob.matrix_world.translation) if ob else "MISSING")
print("lights", len(g.st.LIGHTS), "dims", len(g.DIMS))
print("door", ac.door_world(g.st.AIR))
d = bpy.data.objects["Dawn"]
pts = g.body_points(d)
print("Dawn extent z %.3f..%.3f" % (min(p.z for p in pts), max(p.z for p in pts)))
suit = bpy.data.objects.get("Dawn_female_elegantsuit01")
print("suit mods", [m.type for m in suit.modifiers])
