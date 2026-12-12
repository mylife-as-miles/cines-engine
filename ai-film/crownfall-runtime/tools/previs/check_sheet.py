#!/usr/bin/env python3
"""Check sheets for the previs: the first, middle and last frame of each shot, one row per shot.

    python3 tools/previs/check_sheet.py            # reads out/previs/frames/<shot>/ (or <shot>_sheet/), writes out/previs/check_B1.jpg, check_B2.jpg
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import SHOTS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
TW, TH = 640, 272


def main():
    for beat in ("B1", "B2"):
        rows = [s for s in SHOTS if s["code"].startswith(beat)]
        sheet = Image.new("RGB", (TW * 3 + 8, (TH + 26) * len(rows)), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for r, s in enumerate(rows):
            fr = sorted(glob.glob(os.path.join(ROOT, "out", "previs", "frames", s["code"], "[0-9]*.jpg")))
            if fr:                                   # the full render: its first, middle and last frame
                fr = [fr[0], fr[len(fr) // 2], fr[-1]]
            else:                                    # or the three frames from  previs.py --sheet
                fr = sorted(glob.glob(os.path.join(ROOT, "out", "previs", "frames", s["code"] + "_sheet", "*.jpg")))
            d.text((6, r * (TH + 26) + 4), f"{s['code']}  {s['name']}  ·  {s['lens']} mm  ·  {s['cam']}", font=F, fill=(230, 230, 230))
            for c, f in enumerate(fr[:3]):
                sheet.paste(Image.open(f).resize((TW, TH), Image.LANCZOS), (c * (TW + 4), r * (TH + 26) + 24))
        out = os.path.join(ROOT, "out", "previs", f"check_{beat}.jpg")
        sheet.save(out, quality=88)
        print(out, sheet.size)


if __name__ == "__main__":
    main()
