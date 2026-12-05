#!/usr/bin/env python3
"""Q14 shot 4, never seen the ground: the reference crops, the reference sheet and the shot's board. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q14c.py
        ->  refs/crops/Q14_gun_deck_parts.jpg   two parts of the approved gun deck ENV_E11, side by side: its nearest gun
                                                with its ropes, bucket, rammer and the planks; and a stretch of its
                                                white boarded wall and beam. Left out on purpose, because an image model
                                                draws what a reference shows before what a prompt says: the deck's tall
                                                pointed openings (this scene's ports are the square lidded ports of the
                                                ports shot), its long row of guns, its doorways and its ladder
            refs/crops/Q14_gun_crew.jpg         two of the gun crew, untouched: the gunner CHAR_C11 from behind (his
                                                sheet's rear view; its front view has no head and is never sent), and
                                                the young woman of the crew line-up CROWD_K05 from the collar down (her
                                                only picture is full face, looking into the lens, and both gunners are
                                                seen from behind)
            refs/crops/Q14_below.jpg            what is under the ship, side by side: the plain and the Weir from the
                                                air (the film's own aerial plate E05A_t2a, its middle), and two ships of
                                                the fleet far off in this scene's dusk (a corner of the ports take's
                                                last frame)
            design/boards/Q14C_refs.jpg         the three references in the order they are attached
            design/boards/Q14C_board.jpg        the shot at its first and last moments (the animatic's sketch)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import animatic_q14 as an

BOLD, REG, GOLD, PAPER, INK = an.BOLD, an.REG, an.GOLD, an.PAPER, (16, 17, 20)
DECK_A, DECK_B = (770, 690, 1770, 1404), (2800, 0, 3276, 1404)      # of ENV_E11 (3276 x 1404)
REAR, WOMAN = (1090, 60, 1700, 1536), (1985, 355, 2359, 1330)       # of CHAR_C11 (2752 x 1536) and CROWD_K05 (3168 x 1344)
PLAIN, SHIPS = (640, 74, 1340, 560), (0, 660, 660, 1328)            # of E05A_t2a (2048 x 878) and Q14A_last_open (3120 x 1328)
REFS = [('refs/crops/Q14_gun_deck_parts.jpg', '@Image 1 · the gun deck', 'Two parts of the approved ENV_E11: its nearest gun, ropes and planks; its white boarded wall. Its pointed openings, doorways and row of guns are left out'),
        ('refs/crops/Q14_gun_crew.jpg', '@Image 2 · two of the gun crew', 'The gunner C11 from behind (his sheet\'s rear view) and the young woman of the crew K05 from the collar down. Untouched'),
        ('refs/crops/Q14_below.jpg', '@Image 3 · what is under the ship', 'The plain and the Weir from the air (the film\'s own aerial plate) and two ships of the fleet far off in this scene\'s dusk')]


def side_by_side(parts, height, gap, ground):
    ims = [im.resize((round(im.width * height / im.height), height), Image.LANCZOS) for im in parts]
    out = Image.new('RGB', (sum(i.width for i in ims) + gap * (len(ims) - 1), height), ground); x = 0
    for im in ims:
        out.paste(im, (x, 0)); x += im.width + gap
    return out


def wrap(d, text, x, y, width, font, fill, step=19):
    line = ''
    for wd in text.split():
        if d.textlength(line + ' ' + wd, font=font) > width:
            d.text((x, y), line, fill=fill, font=font); y += step; line = wd
        else:
            line = (line + ' ' + wd).strip()
    d.text((x, y), line, fill=fill, font=font)
    return y + step


def main():
    e = Image.open(P('refs/ENV_E11_gun-deck.jpg')).convert('RGB')
    deck = side_by_side([e.crop(DECK_A), e.crop(DECK_B)], DECK_A[3] - DECK_A[1], 16, INK)
    deck.save(P('refs/crops/Q14_gun_deck_parts.jpg'), quality=95); print('wrote refs/crops/Q14_gun_deck_parts.jpg', deck.size)
    c = Image.open(P('refs/CHAR_C11_gunner.jpg')).convert('RGB'); k = Image.open(P('refs/CROWD_K05_fleet-crew.jpg')).convert('RGB')
    rear = c.crop(REAR); rear = rear.resize((round(rear.width * 1180 / rear.height), 1180), Image.LANCZOS)
    woman = k.crop(WOMAN)                                              # at her own size beside him, feet level with his
    crew = Image.new('RGB', (rear.width + woman.width, 1180), woman.getpixel((6, 6)))
    crew.paste(rear, (0, 0)); crew.paste(woman, (rear.width, 1180 - woman.height))
    crew.save(P('refs/crops/Q14_gun_crew.jpg'), quality=95); print('wrote refs/crops/Q14_gun_crew.jpg', crew.size)
    below = side_by_side([Image.open(P('refs/candidates/E05A_t2a.jpg')).convert('RGB').crop(PLAIN),
                          Image.open(P('refs/frames/Q14A_last_open.jpg')).convert('RGB').crop(SHIPS)], SHIPS[3] - SHIPS[1], 16, INK)
    below.save(P('refs/crops/Q14_below.jpg'), quality=95); print('wrote refs/crops/Q14_below.jpg', below.size)

    w, h, pad, cap = 760, 400, 14, 70
    R = Image.new('RGB', (pad + len(REFS) * (w + pad), pad + h + cap + pad), INK); d = ImageDraw.Draw(R)
    g1 = ImageFont.truetype(BOLD, 18); g2 = ImageFont.truetype(REG, 15)
    for i, (path, title, text) in enumerate(REFS):
        im = Image.open(P(path)).convert('RGB'); im.thumbnail((w, h), Image.LANCZOS); x = pad + i * (w + pad)
        R.paste(im, (x + (w - im.width) // 2, pad + (h - im.height) // 2)); d.text((x, pad + h + 5), title, fill=GOLD, font=g1)
        wrap(d, text, x, pad + h + 29, w - 6, g2, PAPER)
    R.save(P('design/boards/Q14C_refs.jpg'), quality=90); print('wrote design/boards/Q14C_refs.jpg', R.size)

    an.load()
    W, H = 1280 * 3 // 4, 544 * 3 // 4; pad, hd, cap, gap = 16, 84, 96, 14
    S = Image.new('RGB', (pad * 2 + W * 2 + gap, hd + H + cap + pad), INK); d = ImageDraw.Draw(S)
    f0 = ImageFont.truetype(BOLD, 24); f1 = ImageFont.truetype(BOLD, 17); f2 = ImageFont.truetype(REG, 15)
    d.text((pad, 14), 'THE WEIGHT OF HEAVEN  ·  Q14 shot 4  ·  never seen the ground  ·  4 s  ·  a frame within a frame', fill=GOLD, font=f0)
    d.text((pad, 50), 'Shapes that place things, drawn in code. The still is made from the approved references and its prompt, never from this.', fill=PAPER, font=f2)
    for i, (u, title, text) in enumerate(((0.0, 'FIRST FRAME (the still)', 'Square to the ship\'s side, on the axis of one gunport. The gun runs out through it. One young gunner kneels at each side, dark against the dusk. Through the port: the horizon high, the plain far below, ships of the lower ranks under us.'),
                                          (1.0, 'LAST FRAME (the take, 4 s)', 'The gunner on the right has leaned in to look down. Outside, the ships have sunk a little and the cloud has moved. One fixed camera; one action, with an end.'))):
        x = pad + i * (W + gap)
        S.paste(Image.fromarray(an.shot4(u)).resize((W, H), Image.LANCZOS), (x, hd)); d.text((x, hd + H + 8), title, fill=GOLD, font=f1)
        wrap(d, text, x, hd + H + 32, W - 8, f2, PAPER)
    S.save(P('design/boards/Q14C_board.jpg'), quality=90); print('wrote design/boards/Q14C_board.jpg', S.size)


if __name__ == '__main__':
    main()
