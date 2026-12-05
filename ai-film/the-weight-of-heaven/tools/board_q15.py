#!/usr/bin/env python3
"""Q15, the Weir: the reference crops for the wide's still, the reference sheet and the scene's board. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q15.py
        ->  refs/crops/Q15_weir_wall.jpg     a panel of the Weir's face from the approved location ENV_E06: stone only. (A
                                             wider crop showed the wall at an angle, sky, a road, green hills through the
                                             arches and grey daylight, and an image model draws what a reference shows.)
                                             ENV_E06's own wheel has a water-wheel's buckets and is not the film's
            refs/crops/Q15_wheel_front.jpg   the approved wheel PROP_P12, its front view, the sheet's printed number greyed over
            refs/crops/Q15_weir_dusk.jpg     the Weir as the film has it at this dusk: the black wall and its lit arches and
                                             nothing else, from the armies' first frame (refs/frames/Q14D_first_mended.jpg),
                                             enlarged twice. (The first crop was mostly an army, spears and hull bottoms)
            design/boards/Q15A_refs.jpg      the three references in the order they are attached
            design/boards/Q15_board.jpg      the scene's three shots (the animatic's sketches)
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import animatic_q15 as q
from board_q14c import wrap

an = q.an; BOLD, REG, GOLD, PAPER, INK = an.BOLD, an.REG, an.GOLD, an.PAPER, (16, 17, 20)
WALL = (1725, 420, 1945, 960)                       # of ENV_E06 (3276 x 1404): a panel of the wall's face and nothing else (no sky, no road, no hills through an arch)
DUSK = (0, 995, 620, 1085)                          # of the armies' first frame (refs/frames/Q14D_first_mended.jpg): the black wall and its lit arches, nothing else
WHEEL = (1975, 20, 2680, 760)                       # of PROP_P12 (2752 x 1536): view 2, the front
NUMBER = (610, 660, 705, 740)                       # the printed "2" in that crop
REFS = [('refs/crops/Q15_weir_wall.jpg', '@Image 1 · the wall\'s face', 'A panel of the approved location ENV_E06: stone only'),
        ('refs/crops/Q15_wheel_front.jpg', '@Image 2 · the wheel', 'The approved prop PROP_P12, its front view'),
        ('refs/crops/Q15_weir_dusk.jpg', '@Image 3 · the wall at this dusk', 'From a frame of the film (Q14\'s last shot): the black wall and its lit arches, nothing else')]


def crops():
    Image.open(P('refs/ENV_E06_the-weir.jpg')).convert('RGB').crop(WALL).save(P('refs/crops/Q15_weir_wall.jpg'), quality=95)
    w = np.asarray(Image.open(P('refs/PROP_P12_weir-wheel.jpg')).convert('RGB').crop(WHEEL)).copy()
    x0, y0, x1, y1 = NUMBER
    for y in range(y0, y1):
        w[y, x0:x1] = w[y, x0 - 30:x0 - 4].mean(0)
    Image.fromarray(w).save(P('refs/crops/Q15_wheel_front.jpg'), quality=95)
    f = Image.open(P('refs/frames/Q14D_first_mended.jpg')).convert('RGB').crop(DUSK); f = f.resize((f.width * 2, f.height * 2), Image.LANCZOS)
    f.save(P('refs/crops/Q15_weir_dusk.jpg'), quality=95)
    for r in ('Q15_weir_wall', 'Q15_wheel_front', 'Q15_weir_dusk'):
        print('wrote refs/crops/%s.jpg' % r, Image.open(P('refs/crops/%s.jpg' % r)).size)


def main():
    crops()
    w, h, pad, cap = 760, 430, 14, 92
    R = Image.new('RGB', (pad + len(REFS) * (w + pad), pad + h + cap + pad), INK); d = ImageDraw.Draw(R)
    g1 = ImageFont.truetype(BOLD, 18); g2 = ImageFont.truetype(REG, 15)
    for i, (path, title, text) in enumerate(REFS):
        im = Image.open(P(path)).convert('RGB'); im.thumbnail((w, h), Image.LANCZOS); x = pad + i * (w + pad)
        R.paste(im, (x + (w - im.width) // 2, pad + (h - im.height) // 2)); d.text((x, pad + h + 5), title, fill=GOLD, font=g1)
        wrap(d, text, x, pad + h + 29, w - 6, g2, PAPER)
    R.save(P('design/boards/Q15A_refs.jpg'), quality=90); print('wrote design/boards/Q15A_refs.jpg', R.size)
    an.load()
    W, H = 1280 * 5 // 8, 544 * 5 // 8; pad, hd, cap, gap = 16, 84, 132, 14
    S = Image.new('RGB', (pad * 2 + W * 3 + gap * 2, hd + H + cap + pad), INK); d = ImageDraw.Draw(S)
    f0 = ImageFont.truetype(BOLD, 24); f1 = ImageFont.truetype(BOLD, 17); f2 = ImageFont.truetype(REG, 15)
    d.text((pad, 14), 'THE WEIGHT OF HEAVEN  ·  Q15  ·  the Weir: "All nine gates"  ·  three shots, about 17 s', fill=GOLD, font=f0)
    d.text((pad, 50), 'Shapes that place things, drawn in code. A take is made from its references and its prompt, never from this.', fill=PAPER, font=f2)
    for i, (fn, u, title, text) in enumerate(((q.shot1, 0.6, '1 · THE WHEEL (6 s) · radial balance, the frame with size', 'Square on to the Weir, low and far; the wall runs out of the top. The wheel, forty feet across; an arch of pale light either side. Six fighters in two knots at its two lowest handles, Marl nearest the middle; Karst at the lock-pin. They lean in, one knot and then the other. The dusk rakes in from the left. No words.'),
                                               (q.shot2, 0.3, '2 · MARL (7.5 s) · rule of thirds', 'On the right third, looking left to the pin and the dusk, the low light on her face from the side her eyes go to. MARL: "My seal is not on your truce." ... "All nine gates. All at once, before she fires."'),
                                               (q.shot3, 0.4, '3 · KARST (3.5 s) · rule of thirds, dark against an arch of light', 'On the left third, his back to the dusk, dark against an arch of pale light, the wheel\'s spokes and the wall behind him, his hand on the pin, his eyes on her. KARST: "She has not fired."'))):
        x = pad + i * (W + gap)
        S.paste(Image.fromarray(fn(u)).resize((W, H), Image.LANCZOS), (x, hd)); d.text((x, hd + H + 8), title, fill=GOLD, font=f1)
        wrap(d, text, x, hd + H + 32, W - 8, f2, PAPER)
    S.save(P('design/boards/Q15_board.jpg'), quality=90); print('wrote design/boards/Q15_board.jpg', S.size)


if __name__ == '__main__':
    main()
