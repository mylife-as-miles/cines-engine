import os, sys
ST = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, ST); sys.path.insert(0, os.path.join(ST, "stages"))
import bpy
import setkit as sk
sk.reset()
import people
for fn in (lambda: people.man("Tim", age=0.58, suit="male_elegantsuit01", tone=(0.09, 0.09, 0.1)), people.dawn_prison):
    h = fn()
    print("HOLDER", h.name, h["body"])
    for o in [h] + list(h.children_recursive):
        if o.type == "MESH":
            mats = [(s.material.name if s.material else None) for s in o.material_slots]
            print("  ", o.name, "hide", o.hide_render, "parent", o.parent.name if o.parent else None, mats, [m.type + ":" + m.name for m in o.modifiers][:6])
    names = {o.name for o in [h] + list(h.children_recursive)}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in names and (h.name in o.name or h["body"] in o.name):
            print("   NOT CHILD:", o.name, "parent", o.parent.name if o.parent else None)
