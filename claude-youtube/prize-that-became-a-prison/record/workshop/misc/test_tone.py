import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes")
import bpy
import setkit as sk
sk.reset()
import people
tones = [0.09, 0.035, 0.015]
for i, t in enumerate(tones):
    h = people.man(f"T{i}", tone=(t, t, t * 1.08))
    h.location = (i * 0.9 - 0.9, 0, 0)
sk.area_light("key", (0, -2.0, 3.0), (1.2, 1.2), 500, rot=(0.55, 0, 0))
sk.box("floor", (8, 8, 0.01), (0, 0, -0.005), sk.mat("f", (0.1, 0.1, 0.1), 0.8))
sk.camera((0, -4.2, 1.5), (0, 0, 1.2), lens=40)
sk.render("$WORK/tone_test.png", 16, (720, 400), exposure=-1.0)
