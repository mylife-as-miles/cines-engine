import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
h = people.dawn_prison()
sk.area_light("key", (0, -1.5, 2.6), (1.0, 1.0), 300, rot=(0.6, 0, 0))
sk.box("floor", (6, 6, 0.01), (0, 0, -0.005), sk.mat("f", (0.1, 0.1, 0.1), 0.8))
sk.camera((0, -2.6, 1.3), (0, 0, 1.15), lens=50)

sc = bpy.context.scene
orig = sk.render
import time
for i, look in enumerate(["AgX - Base Contrast", "AgX - Medium High Contrast", "AgX - High Contrast", "AgX - Punchy"]):
    sk.render(f"$WORK/look_{i}.png", 12, (300, 300), exposure=-1.0)
    sc.view_settings.look = look
    sc.render.filepath = f"$WORK/look_{i}.png"
    bpy.ops.render.render(write_still=True)
