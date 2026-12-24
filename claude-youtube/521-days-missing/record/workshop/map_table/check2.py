exec(open("check.py").read().split("for n, c in mod.CAMERAS.items():")[0])
c = mod.CAMERAS["string_low"]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c["focus"], fstop=c["fstop"])
bpy.context.view_layer.update()
W = st.WINDOW
def px(p):
    q = world_to_camera_view(sc, sc.camera, Vector(p)); return (round(q.x, 3), round(1 - q.y, 3), round(q.z, 2))
for nm, p in (("win low-south", (W["x"], W["y0"], W["z0"])), ("win low-north", (W["x"], W["y1"], W["z0"])), ("win top-north", (W["x"], W["y1"], W["z1"])),
              ("table W edge on view line", (-1.2, 0.55, st.TOP)), ("table N edge", (-0.6, 0.65, st.TOP)), ("wall base on line", (-2.15, 1.0, 0.0)),
              ("wall at table height", (-2.15, 1.0, 0.76)), ("NW corner", tuple(st.sheet_to_world(-0.6, 0.4)))):
    print(nm, px(p))
