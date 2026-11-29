#!/usr/bin/env python3
"""Q14 shot 5, the armies look up: the reference crop, the reference sheet and the shot's board. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q14d.py
        ->  refs/crops/Q14_armies_from_behind.jpg   the armies as the film already has them, from behind, with the Weir
                                                    and the pale band over them: the middle of the opening shot's still
                                                    (refs/candidates/Q14B_plate_t1_level.jpg), untouched. The approved
                                                    line-up CROWD_K04 is not sent: every one of its people faces the
                                                    lens, and an image model draws what a reference shows; the opening
                                                    shot's armies were made from it and are seen from behind
            design/boards/Q14D_refs.jpg             the two references in the order they are attached
            design/boards/Q14D_board.jpg            the shot at its first and last moments (the animatic's sketch)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import animatic_q14 as an
from board_q14c import wrap

BOLD, REG, GOLD, PAPER, INK = an.BOLD, an.REG, an.GOLD, an.PAPER, (16, 17, 20)
ARMIES = (860, 800, 2260, 1250)                    # of the opening shot's still (3120 x 1328)
REFS = [('refs/crops/Q14_armies_from_behind.jpg', '@Image 1 · the armies, the Weir, the pale band', 'The middle of the opening shot\'s still, untouched: the film\'s own armies from behind, the Weir and the dusk over them'),
        ('refs/frames/Q14A_last_open.jpg', '@Image 2 · a ship of the fleet from below, its ports open', 'The last frame of the ports take: the hull from below in this scene\'s dusk')]


def main():
    still = Image.open(P('refs/candidates/Q14B_plate_t1_level.jpg')).convert('RGB')
    crop = still.crop(ARMIES); crop.save(P('refs/crops/Q14_armies_from_behind.jpg'), quality=95)
    print('wrote refs/crops/Q14_armies_from_behind.jpg', crop.size)
    w, h, pad, cap = 1000, 430, 14, 70
    R = Image.new('RGB', (pad + len(REFS) * (w + pad), pad + h + cap + pad), INK); d = ImageDraw.Draw(R)
    g1 = ImageFont.truetype(BOLD, 18); g2 = ImageFont.truetype(REG, 15)
    for i, (path, title, text) in enumerate(REFS):
        im = Image.open(P(path)).convert('RGB'); im.thumbnail((w, h), Image.LANCZOS); x = pad + i * (w + pad)
        R.paste(im, (x + (w - im.width) // 2, pad + (h - im.height) // 2)); d.text((x, pad + h + 5), title, fill=GOLD, font=g1)
        wrap(d, text, x, pad + h + 29, w - 6, g2, PAPER)
    R.save(P('design/boards/Q14D_refs.jpg'), quality=90); print('wrote design/boards/Q14D_refs.jpg', R.size)

    an.load()
    W, H = 1280 * 3 // 4, 544 * 3 // 4; pad, hd, cap, gap = 16, 84, 96, 14
    S = Image.new('RGB', (pad * 2 + W * 2 + gap, hd + H + cap + pad), INK); d = ImageDraw.Draw(S)
    f0 = ImageFont.truetype(BOLD, 24); f1 = ImageFont.truetype(BOLD, 17); f2 = ImageFont.truetype(REG, 15)
    d.text((pad, 14), 'THE WEIGHT OF HEAVEN  ·  Q14 shot 5  ·  the armies look up  ·  5 s  ·  silhouette', fill=GOLD, font=f0)
    d.text((pad, 50), 'Shapes that place things, drawn in code. The still is made from its references and its prompt, never from this.', fill=PAPER, font=f2)
    for i, (u, title, text) in enumerate(((0.0, 'FIRST FRAME (the still)', 'From among the last rank, low, looking over the shoulders of the rank in front and up. Helmets, shoulders and spears black against the pale band; the Weir a thin line between them; over them the fleet, the nearest hulls huge, seen from below.'),
                                          (1.0, 'LAST FRAME (the take, 5 s)', 'The hulls have come lower: there is more ship than sky. The heads have tipped back to follow them. The spears sway a hand\'s breadth. One fixed camera.'))):
        x = pad + i * (W + gap)
        S.paste(Image.fromarray(an.shot5(u)).resize((W, H), Image.LANCZOS), (x, hd)); d.text((x, hd + H + 8), title, fill=GOLD, font=f1)
        wrap(d, text, x, hd + H + 32, W - 8, f2, PAPER)
    S.save(P('design/boards/Q14D_board.jpg'), quality=90); print('wrote design/boards/Q14D_board.jpg', S.size)


if __name__ == '__main__':
    main()
