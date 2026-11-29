#!/usr/bin/env python3
"""Q13, the hall: the truce. Storyboard and reference sheets. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q13.py
        ->  design/boards/Q13_board.jpg (seven frames), design/boards/Q13A_refs.jpg, Q13B_refs.jpg, Q13C_refs.jpg

Six of the seven frames are frames the film already has (the set-ups the takes return to). The seventh, the new sheet
with its seals, is a piece of its approved prop sheet. The dashed lines are the
composition of each shot. The takes are made from the references, not from these.
"""
import importlib.util, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)


def load(name):
    spec = importlib.util.spec_from_file_location(name, P('tools', name + '.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


b12 = load('board_q12')
b11, W, H, still, thirds, dash, note, arrow = b12.b11, b12.W, b12.H, b12.still, b12.thirds, b12.dash, b12.note, b12.arrow
GOLD, INK, PAPER, BOLD, REG = b12.GOLD, b12.INK, b12.PAPER, b12.BOLD, b12.REG
S_CLOSE, K_CLOSE, SHARD, TRUCE, FLOOR = 'refs/frames/Q12_setup_serath.jpg', 'refs/frames/Q12_setup_karst.jpg', 'refs/frames/Q11_setup_shard.jpg', 'refs/PROP_P08_the-truce.jpg', 'refs/crops/Q13_hall_floor.jpg'
REFS_A = [('refs/CHAR_C02_karst.jpg', '@Image 1 · KARST', 'Approved sheet'),
          (K_CLOSE, '@Image 2 · his shot', 'A frame of Q11 take 1: the view of shots 1 and 3'),
          (TRUCE, '@Image 3 · the new sheet', 'Approved prop sheet: grey seals and one empty place'),
          (FLOOR, '@Image 4 · the floor', 'A piece of the approved hall: under the sheet in shot 2')]
REFS_B = [('refs/CHAR_C01_serath.jpg', '@Image 1 · SERATH', 'Approved sheet'),
          ('refs/CHAR_C02_karst.jpg', '@Image 2 · KARST', 'Approved sheet'),
          (S_CLOSE, '@Image 3 · her close shot', 'A frame of Q11 take 1: the view of shots 1 and 3'),
          (K_CLOSE, '@Image 4 · his shot', 'A frame of Q11 take 1: the view of shot 2')]
REFS_C = [(SHARD, '@Image 1 · first frame', 'A frame of Q10 take 2: the shard on the last sheet')]


def new_sheet():
    """the one frame the film has not returned, sketched from its approved prop sheet: the end of the row of seals and the empty place"""
    pr = Image.open(P(TRUCE)).convert('RGB'); w, h = pr.size
    c = pr.crop((int(0.27 * w), int(0.325 * h), int(0.60 * w), int(0.585 * h))).resize((W, H), Image.LANCZOS).point(lambda v: int(v * 0.78))   # the frame never shows the whole row
    d = ImageDraw.Draw(c); dash(d, (W / 2, 0), (W / 2, H))
    note(d, (36, 22), 'sketch: a piece of its approved prop sheet. In the take it lies on the hall\'s floor, by the lamp')
    return c


def sheet(cells, path):
    f1 = ImageFont.truetype(BOLD, 20); f2 = ImageFont.truetype(REG, 17); f0 = ImageFont.truetype(BOLD, 24)
    pad, cap, gap, hd = 16, 134, 14, 86; cols = 3; rows = (len(cells) + cols - 1) // cols
    S = Image.new('RGB', (pad * 2 + W * cols + gap * (cols - 1), hd + rows * (H + cap) + pad), INK); d = ImageDraw.Draw(S)
    d.text((pad, 14), 'THE WEIGHT OF HEAVEN  ·  Q13  ·  the hall: the truce  ·  storyboard  ·  three takes: 20 s, 13 s and 5 s', fill=GOLD, font=f0)
    d.text((pad, 48), 'It follows "We would have you come down." and ends the hall. Every line is spoken on camera. Dashed lines: the composition of each shot.', fill=PAPER, font=f2)
    for k, (im, title, text) in enumerate(cells):
        x = pad + (k % cols) * (W + gap); y = hd + (k // cols) * (H + cap)
        S.paste(im.convert('RGB'), (x, y)); d.text((x, y + H + 8), title, fill=GOLD, font=f1)
        line, yl = '', y + H + 36
        for wd in text.split():
            if d.textlength(line + ' ' + wd, font=f2) > W - 8:
                d.text((x, yl), line, fill=PAPER, font=f2); yl += 22; line = wd
            else:
                line = (line + ' ' + wd).strip()
        d.text((x, yl), line, fill=PAPER, font=f2)
    S.save(path, quality=90); print('wrote', os.path.relpath(path, HERE), S.size)


def main():
    a1, d = still(K_CLOSE, lambda d: thirds(d)); note(d, (36, 388), 'a frame the film has (Q11): his set-up, his eyes lowered to her')
    a3, d = still(K_CLOSE, lambda d: thirds(d)); note(d, (36, 388), 'the same set-up')
    b1, d = still(S_CLOSE, lambda d: thirds(d)); note(d, (36, 22), 'a frame the film has (Q11): she has read it; her eyes are on him')
    b2, d = still(K_CLOSE, lambda d: thirds(d)); note(d, (36, 388), 'the same set-up as take A')
    b3, d = still(S_CLOSE, lambda d: thirds(d)); note(d, (36, 22), 'the same set-up: refused, she says nothing')
    c1, d = still(SHARD, lambda d: None); arrow(d, (300, 40), (350, 150), w=5); arrow(d, (420, 150), (470, 40), w=5)
    note(d, (36, 388), 'the frame of her bare hand (3:21), again: now a gloved hand closes on the shard and takes it')
    cells = [
        (a1, 'TAKE A · SHOT 1 · 0–9.2 s · Karst, on the left third',
         'He has laid one new sheet before her. "A truce." A breath. "No hand raised against anyone who comes down unarmed, until the harvest is in."'),
        (new_sheet(), 'TAKE A · SHOT 2 · 9.2–12.8 s · the new sheet: an insert, low across the paper',
         'The end of the row of grey seals, and the one empty place. No hand, no words: she is counting. It answers the red seal she pressed at 0:28, framed the same way.'),
        (a3, 'TAKE A · SHOT 3 · 12.8–20 s · Karst',
         '"Ten." A breath. "The eleventh is in the courtyard, handing out spears." Then he is still.'),
        (b1, 'TAKE B · SHOT 1 · 0–5.1 s · Serath, right of centre',
         'Low and level: "Give me time." A breath. "I will put it to the Council" and the cut takes the rest.'),
        (b2, 'TAKE B · SHOT 2 · 5.1–10.6 s · Karst',
         'Almost at once, without heat: "We gave you time once." A breath. Quieter: "You are still spending it."'),
        (b3, 'TAKE B · SHOT 3 · 10.6–13 s · Serath',
         'She says nothing.'),
        (c1, 'TAKE C · one shot, 5 s · no words · the gloved hand',
         'The hall\'s last picture. Her glove is back on: the hand that lay bare on the shard now closes on it and carries it out of the frame. The sheet and the lamp are left. Bought alone: a hand taking a thing away is new.'),
    ]
    sheet(cells, P('design/boards/Q13_board.jpg'))
    b11.refs_sheet(REFS_A, 'design/boards/Q13A_refs.jpg'); b11.refs_sheet(REFS_B, 'design/boards/Q13B_refs.jpg'); b11.refs_sheet(REFS_C, 'design/boards/Q13C_refs.jpg')


if __name__ == '__main__':
    main()
