import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
a = people.dawn(); a.location = (-0.95, 0, 0)
b = people.dawn_prison(); b.location = (0, 0, 0)
try:
    c = people.dawn_prison(uniform=True)
except Exception as e:  # two figures named DawnPrison may clash
    print("UNIFORM BUILD ERROR", repr(e)[:300]); c = None
if c: c.location = (0.95, 0, 0)
sk.area_light("key", (-1.5, -3.0, 3.2), (2.0, 2.0), 900, rot=(0.75, 0, -0.45))
sk.box("floor", (8, 8, 0.01), (0, 0, -0.005), sk.mat("f", (0.1, 0.1, 0.1), 0.8))
sk.camera((0, -5.2, 1.3), (0, 0, 0.9), lens=50)
sk.render("$WORK/uniform_test.png", 24, (900, 600), exposure=-1.2)
