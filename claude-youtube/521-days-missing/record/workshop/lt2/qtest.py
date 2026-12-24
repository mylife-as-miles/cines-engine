"""The quadcopter alone, small, through the dev stage's own camera switch: qtest.py cam out.png [spp] [dev|root]
The town is left out: a plain ground of its mean colour gives the light from below."""
import os, sys, time
S, RT = os.environ["S"], os.environ["ROOT"]
cam, out = sys.argv[1], sys.argv[2]
spp = int(sys.argv[3]) if len(sys.argv) > 3 else 48
D = S + "/dev" if (sys.argv[4] if len(sys.argv) > 4 else "dev") == "dev" else RT
sys.path[:0] = [D + "/scenes/stages", RT + "/scenes", RT + "/scenes/stages", RT + "/../noir-kit", S]
os.environ["TIME"] = "dawn"
sys.argv = ["x", "--", "lake_town", cam, "x"]
import bpy
import setkit as sk
sk.reset()
import lake_town as lt, lake_town_aerial as ae, lake_town_set as st, lake_town_mats as mt, lake_town_geo as g
assert lt.__file__.startswith(D), lt.__file__
st.build_range = lambda **k: None
def quad_alone(cars):
    ae._paints()
    with g.into("aerial"):
        mt.M["stand"] = mt.pbr("stand-in ground", (0.105, 0.115, 0.075), rough=(0.8, 0.9), nscale=0.05)
        g.obj("stand", g.fast_mesh("stand", [(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], mt.M["stand"]))
    with g.into("quad"):
        ae.quadcopter()
ae.build = quad_alone
lt.build()
c = lt.CAMERAS[cam]
sc = bpy.context.scene
sc.render.threads_mode, sc.render.threads = "FIXED", 4
o = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=None, fstop=c["fstop"], clip_end=c["clip_end"])
o["stage_camera"] = cam
t = time.time()
sk.render(out, spp, (1920, 1080), exposure=c["exposure"], noise_threshold=0.03)
r = sc.render
print("QTEST", cam, round(time.time() - t, 1), "s, border px", [round(v) for v in (r.border_min_x * 1920, r.border_max_x * 1920, (1 - r.border_max_y) * 1080, (1 - r.border_min_y) * 1080)], flush=True)
