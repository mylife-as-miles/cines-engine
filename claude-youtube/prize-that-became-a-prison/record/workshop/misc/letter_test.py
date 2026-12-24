import sys, os
sys.path.insert(0, "scenes/anim_moves")
import moves  # sets paths
import bpy, math
import setkit as sk
sk.reset()
import shots
ob = shots.letter(0, 0, 10)
cam = sk.camera((0, -0.35, 0.3), (0, 0, 0), lens=50)
li = bpy.data.lights.new("s", "SUN"); li.energy = 3.0
lo = bpy.data.objects.new("s", li); bpy.context.scene.collection.objects.link(lo)
sk.render("out/anim_moves/test/letter_alone.png", 32, (960, 540), exposure=0.0)
