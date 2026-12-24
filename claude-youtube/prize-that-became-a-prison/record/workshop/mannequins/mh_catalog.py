import sys, bpy, math, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast
row, out = sys.argv[-2], sys.argv[-1]
sk.reset()
women = [("female_casualsuit01", "shoes01"), ("female_casualsuit02", "shoes04"), ("female_elegantsuit01", "shoes05"), ("female_sportsuit01", "shoes03")]
men = [(f"male_casualsuit0{i}", "shoes02") for i in range(1, 7)] + [("male_elegantsuit01", "shoes06"), ("male_worksuit01", "shoes03")]
items = women if row == "women" else men
gap = 0.8
t0 = time.time()
for i, (suit, shoes) in enumerate(items):
    x = (i - (len(items) - 1) / 2) * gap
    if row == "women":
        h = cast.person(f"W{i}", gender=0.0, height_cm=168, age=0.45, hair="bun", location=(x, 0, 0))
    else:
        h = cast.person(f"M{i}", gender=1.0, height_cm=178, age=0.45, hair="short", location=(x, 0, 0))
    cast.dress(h, [suit, shoes])
    rigged.pose_figure(h, {"l_arm": (4, 5, 12), "r_arm": (4, 5, 12)})
print("BUILT", len(items), round(time.time() - t0, 1), "s")
sk.box("floor", (40, 40, 0.02), (0, 0, -0.01), sk.mat("f", (0.22, 0.22, 0.23)))
for loc, en in (((-3, -5, 5), 1400), ((4, -3, 3), 400), ((0, 4, 4), 700)):
    l = sk.area_light("k", loc, (4, 4), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
cam = sk.camera((0.0, -8.0, 0.95), (0.0, 0, 0.95), lens=50)
cam.data.type = "ORTHO"; cam.data.ortho_scale = gap * len(items) + 0.2
w = 400 * len(items)
sk.render(out, 24, (w, 640), exposure=0.0, world=0.1)
from PIL import Image, ImageDraw, ImageFont
im = Image.open(out).convert("RGB"); d = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 20)
for i, (suit, shoes) in enumerate(items):
    cx = int((i + 0.5) * w / len(items)); t = suit.replace("_", " ")
    d.text((cx - d.textlength(t, font=f) / 2, 600), t, font=f, fill=(235, 235, 235))
im.save(out.replace(".png", ".jpg"), quality=88)
