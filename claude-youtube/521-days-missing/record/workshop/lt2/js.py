"""quick look at how the settling moves: coarse cloth, several settings"""
import sys, time, os
S = os.environ["S"]; R = S + "/dev/scenes/stages"
sys.path[:0] = [R, os.environ["ROOT"] + "/scenes", os.environ["ROOT"] + "/../noir-kit"]
import bpy, numpy as np
import setkit as sk
sk.reset()
src = open(R + "/lake_town_jacket.py").read().replace("H = 0.0125", "H = 0.020")
import types; J = types.ModuleType("J"); J.__file__ = R + "/lake_town_jacket.py"; exec(compile(src, "J", "exec"), J.__dict__)
V0, F, FP, U, L, ch = J.sew()
rs = (U[:, 0] > .40) & (U[:, 1] < 1); ls = (U[:, 0] < -.40) & (U[:, 1] < 1); bd = (np.abs(U[:, 0]) < .2) & (U[:, 1] < 1); col = U[:, 1] > 1
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [0, 2]]]), 1), axis=0)
print("points", len(V0), "edges", len(E), "shortest", np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1).min().round(4))
def run(tag, **kw):
    sc = bpy.context.scene
    t = time.time(); log = []
    old = sc.frame_set
    s_src = src
    ns = dict(J.__dict__)
    body = src[src.index("def settle("):src.index("def stiffness(")]
    for k, v in kw.items():
        a, b = v
        assert a in body, a
        body = body.replace(a, b)
    body = body.replace("        sc.frame_set(f)\n", "        sc.frame_set(f)\n        LOG(f, ob)\n")
    def LOG(f, ob):
        if f in (2, 4, 6, 8, 10, 15, 20, 30, 40, 60):
            ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); co = np.empty(len(ev.data.vertices) * 3, np.float32); ev.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            log.append((f, *[tuple((co[m].mean(0) - V0[m].mean(0)).round(3)) for m in (rs, ls, bd, col)]))
    ns["LOG"] = LOG
    exec(compile(body, "s", "exec"), ns)
    V = ns["settle"](V0, F, J.stiffness(U, FP, F), frames=40)
    print("==", tag, round(time.time() - t, 1), "s")
    for l in log: print("  f%d right sleeve %s left %s body %s collar %s" % (l[0], *l[1:]))
which = sys.argv[1:]
runs = {"base": {}, "noself": dict(a=("c.use_self_collision = True", "c.use_self_collision = False")), "air": dict(a=("s.air_damping = 2.5", "s.air_damping = 10.0")),
        "nofric": dict(a=("c.self_friction = 9.0", "c.self_friction = 0.5")), "thin": dict(a=("c.self_distance_min = 0.0050", "c.self_distance_min = 0.0020"))}
for w in which: run(w, **runs[w])
