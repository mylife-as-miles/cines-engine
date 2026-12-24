import sys; sys.dont_write_bytecode=True
R="/home/user/cines-engine/claude-youtube/"
sys.path[:0]=[R+"521-days-missing/scenes/stages",R+"noir-kit"]
import bpy, desert_road_mats as mt, inspect
print(inspect.signature(mt.build_world))
for t in mt.SKY:
    w=bpy.data.worlds.new(t); mt.build_world(w,t,0.0006)
    print(t,len(w.node_tree.nodes),[l.from_node.name for l in w.node_tree.links if not l.is_valid])
