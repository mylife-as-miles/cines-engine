#!/usr/bin/env python3
"""Q15 shot 2, Marl's line: the place reference and the reference sheet. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q15b.py
        ->  refs/crops/Q15_behind_marl.jpg   what stands behind her in her close shot, and nothing else: a piece of the
                                             wide's still (refs/candidates/Q15A_plate_t1.jpg), the wheel's lower right:
                                             spokes, the iron-bound rim, a pale handle, the wall of black stone, in this
                                             dusk's light. Cut above the fighters' heads and hands: no person is in it
                                             (a reference with people in it brings the people). Enlarged twice.
            design/boards/Q15B_refs.jpg      the two references in the order they are attached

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
BEHIND = (1600, 300, 2330, 860)                     # of the wide's still (3120 x 1328): the wheel's lower right, above every head and hand
REFS = [('refs/CHAR_C03_marl.jpg', '@Image 1 · character sheet: MARL', 'The approved sheet CHAR_C03, whole'),
        ('refs/crops/Q15_behind_marl.jpg', '@Image 2 · what is behind her', "From the wide's still: spokes, rim, handles, the black wall; no person")]


def main():
    c = Image.open(P('refs/candidates/Q15A_plate_t1.jpg')).convert('RGB').crop(BEHIND)
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS); c.save(P('refs/crops/Q15_behind_marl.jpg'), quality=95)
    print('wrote refs/crops/Q15_behind_marl.jpg', c.size)
    f1, f2 = ImageFont.truetype(BOLD, 26), ImageFont.truetype(REG, 20)
    H = 560; tiles = []
    for path, name, what in REFS:
        im = Image.open(P(path)).convert('RGB'); im = im.resize((int(im.width * H / im.height), H), Image.LANCZOS); tiles.append((im, name, what))
    W = sum(t[0].width for t in tiles) + 40 * (len(tiles) + 1)
    R = Image.new('RGB', (W, H + 130), INK); d = ImageDraw.Draw(R); x = 40
    for im, name, what in tiles:
        R.paste(im, (x, 30)); d.text((x, H + 44), name, fill=GOLD, font=f1); d.text((x, H + 80), what, fill=PAPER, font=f2); x += im.width + 40
    R.save(P('design/boards/Q15B_refs.jpg'), quality=90); print('wrote design/boards/Q15B_refs.jpg', R.size)


if __name__ == '__main__':
    main()
