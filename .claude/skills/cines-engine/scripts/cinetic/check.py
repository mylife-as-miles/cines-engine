"""`cinetic setup` ends here: draw shaped type, encode it on several workers, read it back, and write an alpha layer."""
import sys
from pathlib import Path

import cines
from cines import kt, lt, np, sk, st

tmp = Path(sys.argv[1])
font = next((p for p in ("/usr/share/fonts/opentype/inter/Inter-Medium.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if Path(p).is_file()), None)
if not font:
    sys.exit("No sans font found here. Install fonts-inter, or put the brand's TTF or OTF in the production.")
line = kt.title(font, "Cinetic is ready", size=96)
ink = sk.Paint(AntiAlias=True, Color=0xFF16161D)


def draw(canvas, t, frame):
    canvas.save(); canvas.translate(0, 4 * (frame % 3)); canvas.drawPath(line.path, ink); canvas.restore()


def scene(t, frame):
    surface = sk.Surface(1920, 1080)
    surface.getCanvas().clear(0xFFFFFFFF)
    draw(surface.getCanvas(), t, frame)
    return cines.g.rgb(surface.makeImageSnapshot())


cines.render(scene, tmp / "a.mp4", .2, workers=3)
with cines.clip(tmp / "a.mp4", 0, 12) as take:
    seen = cines.g.rgb(take[7])
assert np.abs(seen.astype(int) - scene(0, 7)).mean() < 1.5, "The encoded frame does not match the drawing."
cines.layer(draw, tmp / "a.mov", .1, fps=30)
print(f"Cinetic is ready: skia {sk.__version__}, type, parallel render, H.264, footage and alpha layer all work. Sans font here: {font} ({lt.font_report(font).family})")
