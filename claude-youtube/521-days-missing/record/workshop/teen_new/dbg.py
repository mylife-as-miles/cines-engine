"""one-off look at the window room with her hair treated differently (DBG=nohair|flat|asis). She stays fully dressed, seen from behind."""
import os, runpy, sys
HERE = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0] = [HERE, HERE + "/stages", HERE + "/../../noir-kit"]
import bpy
import safe_room_window as sw
orig, mode = sw.her, os.environ["DBG"]
def her():
    orig()
    for o in sw.G["who"].objects:
        if o.type == "CURVES" or "scalp" in o.name:
            print("DBG hair object", o.name, o.type, [m.name for m in o.data.materials], flush=True)
            if mode == "nohair":
                o.hide_render = True
            if mode == "flat":
                m = bpy.data.materials.new("flat hair"); m.use_nodes = True
                b = m.node_tree.nodes["Principled BSDF"]
                b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = (0.02, 0.012, 0.008, 1), 1.0, 0.0
                o.data.materials.clear(); o.data.materials.append(m)
sw.her = her
out = sys.argv[-1]
sys.argv = ["shoot.py", "--", "safe_room", "window", out, "--res", "960x540", "--spp", "24"]
runpy.run_path(HERE + "/shoot.py", run_name="__main__")
