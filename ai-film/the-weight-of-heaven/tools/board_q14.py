#!/usr/bin/env python3
"""Q14, the fleet comes down: storyboard and reference sheet. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q14.py
        ->  refs/crops/Q14_ship_hero.jpg (the one reference for the still: the hero view cut from the approved sheet
            SHIP_V02, its labels and its other views left out. The sheet's side view is a different ship in its details:
            its spire stands aft of the middle and it has two tall masts; the hero view is the one the sheet's own brief
            describes: "one spire with a white banner")
            design/boards/Q14_board.jpg (five frames), design/boards/Q14A_refs.jpg (the references, in attach order)

The frames are the sketches of tools/animatic_q14.py, each at one moment: made from the approved sheets on a painted
dusk. They place things; a take is made from its references and its prompt, never from these.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import animatic_q14 as an

BOLD, REG, GOLD, PAPER, INK = an.BOLD, an.REG, an.GOLD, an.PAPER, (16, 17, 20)
CROPS = [('refs/crops/Q14_ship_hero.jpg', (120, 20, 1320, 820), '@Image 1 · a ship of the line', 'The hero view of the approved sheet SHIP_V02, untouched. Its ports are open; the still is asked for them shut')]
CELLS = [(0.75, 'SHOT 1 · THE AMBER · 6 s · horizon, low', 'From the plain. The whole frame is the underside of the cloud, amber. It breaks in a dozen places, then in a hundred: white keels come down through it. The armies are the thin dark line on the horizon. The frame with size, held.'),
         (0.55, 'SHOT 2 · THE PORTS · 5 s · THE TEST: a still, then MAGI-2', 'One hull long across the frame, seen from far below; warm on its belly, cold on its back; a few far hulls in the haze. Its gunports open as one slow wave, bow to stern. (Sketch from the sheet\'s side view, which is not the ship\'s true design: the still is made from its hero view.)'),
         (0.30, 'SHOT 3 · IN CLEAR · 5 s · over the shoulder', 'On a deck. Far off, the flagship\'s lamp flashes, clipped to white. A signalman takes it down on a slate; an officer reads over his shoulder. (Sketch from the crew sheet, dark: in the take they are seen from behind his shoulder.)'),
         (0.90, 'SHOT 4 · NEVER SEEN THE GROUND · 4 s · off centre', 'Along the hull, from the side: an open port, its lid up. Young gunners lean into it in profile and look down, the dusk on their faces from below. (Sketch: faces from the crew sheet, frontal and centred; the shot is from the side.)'),
         (0.60, 'SHOT 5 · THE ARMIES LOOK UP · 5 s · over the shoulder', 'From behind the spears, dark and near: beyond them there is more ship than sky. The scene ends here; the film goes to the Weir.')]


def main():
    an.load()
    sheet = Image.open(P('refs/SHIP_V02_ship-of-the-line.jpg')).convert('RGB')
    for path, box, _, _ in CROPS:
        sheet.crop(box).save(P(path), quality=95); print('wrote', path, sheet.crop(box).size)
    W, H = 1280 // 2, 544 // 2; f0 = ImageFont.truetype(BOLD, 24); f1 = ImageFont.truetype(BOLD, 17); f2 = ImageFont.truetype(REG, 15)
    pad, cap, gap, hd, cols = 16, 132, 14, 86, 3; rows = 2
    S = Image.new('RGB', (pad * 2 + W * cols + gap * (cols - 1), hd + rows * (H + cap) + pad), INK); d = ImageDraw.Draw(S)
    d.text((pad, 14), 'THE WEIGHT OF HEAVEN  ·  Q14  ·  the fleet comes down  ·  storyboard  ·  five shots, 25 s, no words', fill=GOLD, font=f0)
    d.text((pad, 50), 'It follows the gloved hand and the lamp: the lamp\'s amber becomes the amber of the cloud. Sketches from the design sheets; a take makes the picture.', fill=PAPER, font=f2)
    for k, ((u, title, text), make) in enumerate(zip(CELLS, an.MAKE)):
        x = pad + (k % cols) * (W + gap); y = hd + (k // cols) * (H + cap)
        S.paste(Image.fromarray(make(u)).resize((W, H), Image.LANCZOS), (x, y)); d.text((x, y + H + 8), title, fill=GOLD, font=f1)
        line, yl = '', y + H + 32
        for wd in text.split():
            if d.textlength(line + ' ' + wd, font=f2) > W - 8:
                d.text((x, yl), line, fill=PAPER, font=f2); yl += 19; line = wd
            else:
                line = (line + ' ' + wd).strip()
        d.text((x, yl), line, fill=PAPER, font=f2)
    x = pad + 2 * (W + gap); y = hd + (H + cap)
    for r, t in enumerate(('The light plan, the same in all five:', 'the dusk is in the west, level under the cloud:', 'amber from the west and from below,', 'cold grey from the cloud above.', '', 'The fleet heads west: bows to the left.', 'No camera moves. No gun fires.', '', 'The test is shot 2: a still first,', 'then five seconds of MAGI-2 moving it.')):
        d.text((x + 10, y + 20 + r * 24), t, fill=GOLD if r in (0, 8, 9) else PAPER, font=f2)
    S.save(P('design/boards/Q14_board.jpg'), quality=90); print('wrote design/boards/Q14_board.jpg', S.size)
    w, h, pad, cap = 900, 430, 14, 52
    R = Image.new('RGB', (pad + len(CROPS) * (w + pad), pad + h + cap + pad), INK); d = ImageDraw.Draw(R); g1 = ImageFont.truetype(BOLD, 18); g2 = ImageFont.truetype(REG, 15)
    for k, (path, _, title, text) in enumerate(CROPS):
        im = Image.open(P(path)).convert('RGB'); im.thumbnail((w, h), Image.LANCZOS); x = pad + k * (w + pad)
        R.paste(im, (x + (w - im.width) // 2, pad + (h - im.height) // 2)); d.text((x, pad + h + 5), title, fill=GOLD, font=g1); d.text((x, pad + h + 28), text, fill=PAPER, font=g2)
    R.save(P('design/boards/Q14A_refs.jpg'), quality=90); print('wrote design/boards/Q14A_refs.jpg', R.size)


if __name__ == '__main__':
    main()
