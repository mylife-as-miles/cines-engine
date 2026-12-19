#!/usr/bin/env python3
"""Contact sheet of stills (PNG/JPG), each labelled with its file name.

    python3 tools/capture/sheet.py out/capture/chess/sheet.jpg out/capture/chess/stills/*.png
    python3 tools/capture/sheet.py sheet.jpg a.png b.png --cols 3 --width 640

Pillow only. Writes a JPEG (quality 90).
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('images', nargs='+')
    ap.add_argument('--cols', type=int, default=3); ap.add_argument('--width', type=int, default=640)
    a = ap.parse_args()
    cells = []
    for path in a.images:
        im = Image.open(path).convert('RGB')
        h = round(im.height * a.width / im.width)
        cells.append((os.path.splitext(os.path.basename(path))[0], im.resize((a.width, h), Image.LANCZOS)))
    label = 26
    rows = (len(cells) + a.cols - 1) // a.cols
    ch = max(im.height for _, im in cells) + label
    sheet = Image.new('RGB', (a.cols * a.width + (a.cols + 1) * 6, rows * ch + (rows + 1) * 6), (16, 14, 12))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
    except OSError:
        font = ImageFont.load_default()
    for i, (name, im) in enumerate(cells):
        x = 6 + (i % a.cols) * (a.width + 6)
        y = 6 + (i // a.cols) * (ch + 6)
        sheet.paste(im, (x, y + label))
        draw.text((x + 4, y + 4), name, fill=(230, 210, 160), font=font)
    sheet.save(a.out, quality=90)
    print(a.out, sheet.size)


if __name__ == '__main__':
    main()
