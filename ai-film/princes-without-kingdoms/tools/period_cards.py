"""Draw the four period cards (world name over its period) as transparent 2520x1080 PNGs.
Usage: python3 tools/period_cards.py OUTDIR"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = "/home/user/cines-engine/ai-film/crownfall-runtime/out/fonts/CormorantGaramond-wght.ttf"
CARDS = [("KWIND-15", "The far future"),
         ("KORVENIA", "The Crown Years"),
         ("SOLFORIZ", "The Unsealed Ages"),
         ("AETHELGARD", "Year 12 of the Interregnum")]
W, H = 2520, 1080
def font(size, wght):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
def spaced(d, xy, text, f, fill, track):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + track
out = sys.argv[1]
for i, (name, period) in enumerate(CARDS, 1):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer, fill in ((sh, (0, 0, 0, 200)), (img, (232, 216, 187, 240))):
        d = ImageDraw.Draw(layer)
        spaced(d, (150, H - 205), name, font(50, 600), fill, 9)
        d.text((152, H - 140), period, font=font(38, 500), fill=fill)
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    Image.alpha_composite(sh, img).save(f"{out}/card{i}.png")
print("ok")
