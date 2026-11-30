#!/usr/bin/env python3
"""Q15 shot 3, Karst's answer: the place reference and the reference sheet. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q15c.py
        ->  refs/crops/Q15_behind_karst.jpg  what stands behind his head in his close shot, at that shot's size, and
                                             nothing else: a piece of the wide's still
                                             (refs/candidates/Q15A_plate_t1.jpg): the round head of the left arch,
                                             full of pale light, its lit jamb, and the wall of black stone beside it.
                                             No wheel, no handle, no person. Enlarged twice.
            design/boards/Q15C_refs.jpg      the two references in the order they are attached

The take is made from the approved character sheet, as the film's other talks were; this crop gives it the place and
the light of the wide it is cut against.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import animatic_q15 as q

an = q.an; BOLD, REG, GOLD, PAPER, INK = an.BOLD, an.REG, an.GOLD, an.PAPER, (16, 17, 20)
BEHIND = (230, 330, 820, 640)                       # of the wide's still (3120 x 1328): the head of the left arch and the wall beside it. He stands at x 1150 and the wheel's nearest handle ends at x 960: neither is in it
REFS = [('refs/CHAR_C02_karst.jpg', '@Image 1 · character sheet: KARST', 'The approved sheet CHAR_C02, whole'),
        ('refs/crops/Q15_behind_karst.jpg', '@Image 2 · what is behind him', "From the wide's still: the left arch's pale light and the black wall")]


def main():
    c = Image.open(P('refs/candidates/Q15A_plate_t1.jpg')).convert('RGB').crop(BEHIND)
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS); c.save(P('refs/crops/Q15_behind_karst.jpg'), quality=95)
    print('wrote refs/crops/Q15_behind_karst.jpg', c.size)
    f1, f2 = ImageFont.truetype(BOLD, 26), ImageFont.truetype(REG, 20)
    H = 560; tiles = []
    for path, name, what in REFS:
        im = Image.open(P(path)).convert('RGB'); im = im.resize((int(im.width * H / im.height), H), Image.LANCZOS); tiles.append((im, name, what))
    W = sum(t[0].width for t in tiles) + 40 * (len(tiles) + 1)
    R = Image.new('RGB', (W, H + 130), INK); d = ImageDraw.Draw(R); x = 40
    for im, name, what in tiles:
        R.paste(im, (x, 30)); d.text((x, H + 44), name, fill=GOLD, font=f1); d.text((x, H + 80), what, fill=PAPER, font=f2); x += im.width + 40
    R.save(P('design/boards/Q15C_refs.jpg'), quality=90); print('wrote design/boards/Q15C_refs.jpg', R.size)


if __name__ == '__main__':
    main()
