import sys, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy
import setkit as sk
sk.reset()
import desert_road as dr
dr.build(cast=False)
for k in dr.V:
    g = bpy.data.objects[k + "_greenhouse"]
    print(k, {p: round(g[p], 3) for p in ("ws_x0", "ws_x1", "ws_z0", "ws_r", "ws_p1", "ws_p2")}, "parent", g.parent.name if g.parent else None)
m = bpy.data.materials["car glass"]
print("glass nodes", len(m.node_tree.nodes), "links", len(m.node_tree.links))
print("leaves nodes", len(bpy.data.materials["sage leaves"].node_tree.nodes))
