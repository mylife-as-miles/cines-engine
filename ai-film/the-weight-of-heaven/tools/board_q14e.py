#!/usr/bin/env python3
"""Q14 shot 3, in clear: the reference crops, the reference sheet and the shot's board. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q14e.py
        ->  refs/crops/Q14_signal_crew.jpg      what the two men wear, from the approved sheets, without a face and cut to
                                                what is in the frame: the sailor's cap, and his jacket's collar and
                                                shoulders (CROWD_K05, the fourth of the line-up); an officer's coat from
                                                behind, its collar and shoulders (the rear view on CHAR_C07: the only
                                                rear view of an officer's coat among the approved sheets). A reference
                                                that shows a face is drawn as a face, and one that shows a whole coat is
                                                drawn as a whole man
            refs/crops/Q14_flagship_side.jpg    the flagship from its side, bow to the left (SHIP_V01, its side view; the
                                                sheet's printed label, which falls in the crop's corner, is greyed over)
            refs/crops/Q14_view.jpg             the view from the ship, in two parts, one above the other: the sky of the
                                                next shot's first frame (refs/frames/Q14C_first_mended.jpg: storm cloud
                                                and the pale band, nothing under the horizon), and under it the film's
                                                own plain from the air (refs/candidates/E05A_t2a.jpg: black rock, stacks
                                                of broken columns, mist). The strip of the next shot's frame under its
                                                horizon was tried first and read as a dark sea with a causeway
            design/boards/Q14E_refs.jpg         the three references in the order they are attached
            design/boards/Q14E_board.jpg        the shot at its first, middle and last moments (the animatic's sketch)
"""
import os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import animatic_q14 as an
from board_q14c import wrap

BOLD, REG, GOLD, PAPER, INK = an.BOLD, an.REG, an.GOLD, an.PAPER, (16, 17, 20)
CAP = (1352, 160, 1512, 228)                       # of CROWD_K05 (3168 x 1344): the fourth of the line-up, his cap, down to its peak
JACKET = (1250, 340, 1620, 560)                    # the same man's jacket: its collar and shoulders
COAT = (1150, 238, 1640, 520)                      # of CHAR_C07 (2752 x 1536): the rear view, its collar and shoulders
SIDE = (40, 872, 1560, 1460)                       # of SHIP_V01 (2752 x 1536): the side view
LABEL = (0, 0, 366, 84)                             # the sheet's label in that crop's corner
SKY = (1010, 172, 1990, 400)                       # of the gunners' first frame (3120 x 1328): storm cloud and the pale band, down to the horizon
PLAIN = (0, 100, 600, 300)                         # of the plain's still (refs/candidates/E05A_t2a.jpg, 2048 x 878): rock, stacks, mist; no arches, no pale channel
REFS = [('refs/crops/Q14_signal_crew.jpg', '@Image 1 · what the two men wear, without a face', 'The sailor\'s cap and his jacket\'s collar and shoulders (CROWD_K05, the fourth of the line-up); an officer\'s coat from behind, its collar and shoulders (the rear view on CHAR_C07)'),
        ('refs/crops/Q14_flagship_side.jpg', '@Image 2 · the flagship from its side', 'SHIP_V01, the side view: bow to the left, the glass bridge house at the bow, the long hall, the spire and its pennant'),
        ('refs/crops/Q14_view.jpg', '@Image 3 · the view from the ship', 'Two parts: the sky of the next shot\'s first frame (storm cloud, the pale band), and under it the film\'s own plain from the air (rock, stacks, mist)')]


def crops():
    k = Image.open(P('refs/CROWD_K05_fleet-crew.jpg')).convert('RGB'); c7 = Image.open(P('refs/CHAR_C07_flag-captain.jpg')).convert('RGB')
    cap, jacket, coat = k.crop(CAP), k.crop(JACKET), c7.crop(COAT)
    H = 420; grey = tuple(int(v) for v in np.asarray(k)[40:80, 40:80].reshape(-1, 3).mean(0))
    jacket = jacket.resize((int(jacket.width * H / jacket.height), H), Image.LANCZOS); coat = coat.resize((int(coat.width * H / coat.height), H), Image.LANCZOS)
    cap = cap.resize((cap.width * 3, cap.height * 3), Image.LANCZOS); pad = 40
    S = Image.new('RGB', (pad * 4 + cap.width + jacket.width + coat.width, H + pad * 2), grey)
    S.paste(cap, (pad, pad + (H - cap.height) // 2)); S.paste(jacket, (pad * 2 + cap.width, pad)); S.paste(coat, (pad * 3 + cap.width + jacket.width, pad))
    S.save(P('refs/crops/Q14_signal_crew.jpg'), quality=95); print('wrote refs/crops/Q14_signal_crew.jpg', S.size)
    v = np.asarray(Image.open(P('refs/SHIP_V01_flagship.jpg')).convert('RGB'))[SIDE[1]:SIDE[3], SIDE[0]:SIDE[2]].copy()
    x0, y0, x1, y1 = LABEL                                                     # the label: each column takes the grey of the rows under it, and each row the change the sheet has beside it
    vf = v.astype(np.float32); under = vf[y1 + 8:y1 + 40, x0:x1].mean(0); beside = vf[y0:y1, x1 + 4:x1 + 40].mean(1) - vf[y1 + 8:y1 + 40, x1 + 4:x1 + 40].mean((0, 1))
    fill = under[None, :, :] + beside[:, None, :]
    fill += cv2.GaussianBlur(np.random.RandomState(2).normal(0, 1, fill.shape).astype(np.float32), (0, 0), 0.7) * 1.2
    v[y0:y1, x0:x1] = np.clip(fill + 0.5, 0, 255).astype(np.uint8)
    v[y1 - 4:y1 + 6, x0:x1 + 6] = cv2.GaussianBlur(v[y1 - 4:y1 + 6, x0:x1 + 6], (0, 0), 2); v[y0:y1 + 6, x1 - 5:x1 + 6] = cv2.GaussianBlur(v[y0:y1 + 6, x1 - 5:x1 + 6], (0, 0), 2)
    Image.fromarray(v).save(P('refs/crops/Q14_flagship_side.jpg'), quality=95); print('wrote refs/crops/Q14_flagship_side.jpg', v.shape[1], v.shape[0])
    sky = Image.open(P('refs/frames/Q14C_first_mended.jpg')).convert('RGB').crop(SKY); pl = Image.open(P('refs/candidates/E05A_t2a.jpg')).convert('RGB').crop(PLAIN)
    pl = pl.resize((sky.width, int(round(pl.height * sky.width / pl.width))), Image.LANCZOS)
    view = Image.new('RGB', (sky.width, sky.height + pl.height)); view.paste(sky, (0, 0)); view.paste(pl, (0, sky.height)); view.save(P('refs/crops/Q14_view.jpg'), quality=95)
    print('wrote refs/crops/Q14_view.jpg', view.size)


def main():
    crops()
    w, h, pad, cap = 760, 430, 14, 92
    R = Image.new('RGB', (pad + len(REFS) * (w + pad), pad + h + cap + pad), INK); d = ImageDraw.Draw(R)
    g1 = ImageFont.truetype(BOLD, 18); g2 = ImageFont.truetype(REG, 15)
    for i, (path, title, text) in enumerate(REFS):
        im = Image.open(P(path)).convert('RGB'); im.thumbnail((w, h), Image.LANCZOS); x = pad + i * (w + pad)
        R.paste(im, (x + (w - im.width) // 2, pad + (h - im.height) // 2)); d.text((x, pad + h + 5), title, fill=GOLD, font=g1)
        wrap(d, text, x, pad + h + 29, w - 6, g2, PAPER)
    R.save(P('design/boards/Q14E_refs.jpg'), quality=90); print('wrote design/boards/Q14E_refs.jpg', R.size)

    an.load()
    W, H = 1280 * 5 // 8, 544 * 5 // 8; pad, hd, cap, gap = 16, 84, 116, 14
    S = Image.new('RGB', (pad * 2 + W * 3 + gap * 2, hd + H + cap + pad), INK); d = ImageDraw.Draw(S)
    f0 = ImageFont.truetype(BOLD, 24); f1 = ImageFont.truetype(BOLD, 17); f2 = ImageFont.truetype(REG, 15)
    d.text((pad, 14), 'THE WEIGHT OF HEAVEN  ·  Q14 shot 3  ·  in clear  ·  5 s  ·  depth, over the shoulder', fill=GOLD, font=f0)
    d.text((pad, 50), 'Shapes that place things, drawn in code. The still is made from its references and its prompt, never from this.', fill=PAPER, font=f2)
    for i, (u, title, text) in enumerate(((0.0, 'FIRST FRAME (the still)', 'On a ship of the fleet, looking north. At the left edge an officer\'s shoulder and the back of his head, nearest, dark and soft. Beyond him a sailor from behind, at the ship\'s side; on its flat top a slate, two rows of strokes on it, his chalk at the third. Far off at the right the flagship, small, unlit. The plain and the Weir far below.'),
                                          (0.2, 'MIDDLE (the take, with the lamp laid in afterwards)', 'The lamp at the flagship\'s bow flashes, long and short. After each flash the chalk makes a stroke. Nobody else moves. The cloud goes from left to right.'),
                                          (1.0, 'LAST FRAME (the take, 5 s)', 'The lamp has gone dark and stays dark. Three strokes are written; the chalk has lifted off the slate. Both men are still, looking at the dark ship. One fixed camera.'))):
        x = pad + i * (W + gap)
        S.paste(Image.fromarray(an.shot3(u)).resize((W, H), Image.LANCZOS), (x, hd)); d.text((x, hd + H + 8), title, fill=GOLD, font=f1)
        wrap(d, text, x, hd + H + 32, W - 8, f2, PAPER)
    S.save(P('design/boards/Q14E_board.jpg'), quality=90); print('wrote design/boards/Q14E_board.jpg', S.size)


if __name__ == '__main__':
    main()
