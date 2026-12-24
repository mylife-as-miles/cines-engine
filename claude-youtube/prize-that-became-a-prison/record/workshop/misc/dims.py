import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import props
a = sys.argv[sys.argv.index("--") + 1:]
for spec in a:
    n, s, ax = spec.split(":")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    h = props.load(n, size=float(s), axis=ax)
    print("DIMS", n, "sized", ax, s, "->", list(h["dims"]))
