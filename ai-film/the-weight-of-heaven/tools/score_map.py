#!/usr/bin/env python3
"""The music map for the string theme's package: where the song lies in cut v29, and where the theme would lie.

    /root/leonxlnx/earshot/.venv/bin/python tools/score_map.py   ->  design/boards/SCORE_map.jpg

A drawing of times, nothing generated. The times are cut v29's own (edit/film_v29.edl.json and its notes).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
GOLD, INK, PAPER, DIM = (214, 170, 96), (16, 17, 20), (232, 232, 232), (120, 124, 132)
SONG, THEME, PICT = (176, 92, 72), (110, 150, 196), (58, 62, 70)
T0, T1, W, H, L, R = 110.0, 285.0, 2200, 900, 250, 40
X = lambda t: L + (t - T0) / (T1 - T0) * (W - L - R)
mmss = lambda t: f'{int(t // 60)}:{int(t % 60):02d}'


def main():
    im = Image.new('RGB', (W, H), INK); d = ImageDraw.Draw(im)
    f0, f1, f2, f3 = ImageFont.truetype(BOLD, 30), ImageFont.truetype(BOLD, 21), ImageFont.truetype(REG, 19), ImageFont.truetype(REG, 17)
    d.text((30, 22), 'THE WEIGHT OF HEAVEN  ·  the music from the descent to the end of the hall', fill=GOLD, font=f0)
    d.text((30, 64), 'Film time runs left to right. A thick bar is music at full level; a thin bar is music held down under talk.', fill=PAPER, font=f2)
    for t in range(120, 286, 15):                                           # the clock
        x = X(t); d.line([(x, 118), (x, H - 40)], fill=(36, 38, 44), width=1); d.text((x - 18, 96), mmss(t), fill=DIM, font=f3)
    def row(y, name, sub=''):
        d.text((30, y + 6), name, fill=GOLD, font=f1)
        if sub: d.text((30, y + 34), sub, fill=DIM, font=f3)
    def bar(y, a, b, col, thick, text='', dashed=False):
        h = 44 if thick else 14; y0 = y + (44 - h) // 2
        if dashed:
            x = X(a)
            while x < X(b):
                d.rectangle([x, y0, min(x + 14, X(b)), y0 + h], fill=col); x += 24
        else:
            d.rectangle([X(a), y0, X(b), y0 + h], fill=col)
        if text: d.text((X(a) + 8, y + 50), text, fill=PAPER, font=f3)
    def fade(y, a, b, col, h0, h1):                                         # a bar that changes height from h0 to h1
        n = 40
        for k in range(n):
            ta, tb = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; h = h0 + (h1 - h0) * (k + 0.5) / n
            d.rectangle([X(ta), y + 22 - h / 2, X(tb), y + 22 + h / 2], fill=col)
    # the picture
    y = 140; row(y, 'The picture', 'cut v29')
    for a, b, t in ((110, 154.2, 'the descent · the yard'), (154.2, 193.3, 'the hall: the treaty · "The marriage bell."'),
                    (193.3, 216.9, 'the hand · "I did not read it."'), (216.9, 249.0, 'the plain · the terms · "…come down."')):
        d.rectangle([X(a) + 1, y, X(b) - 1, y + 44], fill=PICT); d.text((X(a) + 8, y + 12), t, fill=PAPER, font=f3)
    d.rectangle([X(249.0) + 1, y, X(275) - 1, y + 44], outline=DIM, width=2); d.text((X(249.0) + 8, y + 12), 'next: the truce (not made)', fill=DIM, font=f3)
    # as it is
    y = 290; row(y, 'The music now', 'cut v29')
    fade(y, 118.9, 124, SONG, 4, 44); bar(y, 124, 147.5, SONG, True); fade(y, 147.5, 149, SONG, 44, 14); bar(y, 149, 237, SONG, False); fade(y, 237, 252, SONG, 14, 1)
    d.text((X(124) + 8, y + 50), 'the song, full', fill=PAPER, font=f3); d.text((X(152), y + 50), 'the song (its chorus and choir), held far down under all the talk; it runs out at 4:12', fill=PAPER, font=f3)
    # proposed
    y = 450; row(y, 'Proposed', 'the song, then the strings')
    fade(y, 118.9, 124, SONG, 4, 44); bar(y, 124, 147.5, SONG, True); fade(y, 147.5, 149, SONG, 44, 14); bar(y, 149, 198.5, SONG, False); fade(y, 198.5, 202.5, SONG, 14, 1)
    fade(y, 199.5, 203.5, THEME, 1, 14); bar(y, 203.5, 243.5, THEME, False); fade(y, 243.5, 247.5, THEME, 14, 34); bar(y, 247.5, 270, THEME, False); fade(y, 247.5, 270, THEME, 34, 34); fade(y, 270, 280, THEME, 34, 2)
    d.text((X(152), y + 50), 'the song, held down, leaves under "Every bell is a mountain now."', fill=PAPER, font=f3)
    d.text((X(204), y - 26), 'the strings enter on the hand: cellos and viola only, low', fill=(170, 200, 235), font=f3)
    d.text((X(236), y + 50), 'the violin enters after "…come down."', fill=(170, 200, 235), font=f3)
    # the other place to try
    y = 610; row(y, 'Also to compare', 'free: the same piece, laid earlier')
    fade(y, 118.9, 124, SONG, 4, 44); bar(y, 124, 147.5, SONG, True); fade(y, 147.5, 156, SONG, 44, 1)
    fade(y, 152.5, 157, THEME, 1, 14); bar(y, 157, 243.5, THEME, False); fade(y, 243.5, 247.5, THEME, 14, 34); fade(y, 247.5, 270, THEME, 34, 34); fade(y, 270, 280, THEME, 34, 2)
    d.text((X(158), y + 50), 'the strings carry the whole hall, from its first wide; the song ends as the yard does', fill=PAPER, font=f3)
    # the moments
    for t, name in ((147.5, 'the song\'s hit: Karst, "We did not attack your city"'), (201.25, 'her hand on the shard'), (244.6, '"…come down."')):
        x = X(t); d.line([(x, 122), (x, H - 110)], fill=GOLD, width=2)
    d.text((X(147.5) - 250, H - 100), 'the song\'s hit, 2:27', fill=GOLD, font=f3); d.text((X(201.25) - 96, H - 100), 'her hand on the shard, 3:21', fill=GOLD, font=f3); d.text((X(244.6) - 70, H - 100), '"…come down.", 4:05', fill=GOLD, font=f3)
    d.rectangle([30, H - 52, 70, H - 36], fill=SONG); d.text((80, H - 56), 'the song (made, in the film)', fill=PAPER, font=f3)
    d.rectangle([420, H - 52, 460, H - 36], fill=THEME); d.text((470, H - 56), 'the string theme (to be made: one piece, about three minutes, $0.08)', fill=PAPER, font=f3)
    out = os.path.join(HERE, 'design', 'boards', 'SCORE_map.jpg'); im.save(out, quality=92); print('wrote', os.path.relpath(out, HERE), im.size)


if __name__ == '__main__':
    main()
