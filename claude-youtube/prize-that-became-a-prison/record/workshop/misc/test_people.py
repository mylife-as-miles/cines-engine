import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import setkit as sk
sk.reset()
import people
for f, args in ((people.dawn, ()), (people.dawn_prison, ()), (people.officer, ("OfficerA", 1)), (people.staff, ("Agent", 1)), (people.man, ("Tim",))):
    h = f(*args)
    print("OK", f.__name__, h.name, [o.name for o in h.children_recursive if o.type == "MESH"][:6])
