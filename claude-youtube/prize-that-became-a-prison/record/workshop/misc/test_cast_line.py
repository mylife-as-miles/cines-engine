import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
for i, h in enumerate([people.dawn(), people.dawn_prison(), people.officer("OfficerA", 0), people.man("Tim", age=0.58, suit="male_elegantsuit01", tone=(0.09, 0.09, 0.1))]):
    h.location = (i * 0.95 - 1.42, 0, 0)
sk.area_light("key", (0, -2.0, 3.0), (1.2, 1.2), 500, rot=(0.55, 0, 0))
sk.box("floor", (8, 8, 0.01), (0, 0, -0.005), sk.mat("f", (0.1, 0.1, 0.1), 0.8))
sk.camera((0, -5.0, 1.5), (0, 0, 1.15), lens=40)
sk.render("$WORK/cast_line.png", 16, (800, 400), exposure=-1.0)
