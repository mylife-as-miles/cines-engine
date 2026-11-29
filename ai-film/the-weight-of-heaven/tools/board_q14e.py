#!/usr/bin/env python3
"""Q14 shot 3, in clear: the reference crops, the reference sheet and the shot's board. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/board_q14e.py
        ->  refs/crops/Q14_signal_crew.jpg      the two people, from the approved sheets, without a face: the signalman's
                                                cap and his jacket from the collar down (CROWD_K05, the fourth of the
                                                line-up), and an officer's coat from behind, from the collar down (the
                                                rear view on CHAR_C07: the only rear view of an officer's coat among the
                                                approved sheets). Both are seen from behind in the shot, and a reference
                                                that shows a face is drawn as a face
            refs/crops/Q14_flagship_side.jpg    the flagship from its side, bow to the left (SHIP_V01, its side view; the
                                                sheet's printed label, which falls in the crop's corner, is greyed over)
            refs/crops/Q14_sky.jpg              the sky of the ports take, which the shot is cut from: the left of its last
                                                frame (refs/frames/Q14A_last_open.jpg), with the two far ships. The bowsprit
                                                that crosses that part of the frame is painted out, so that the reference
                                                shows sky and nothing that could be drawn into the new picture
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
JACKET = (1250, 340, 1620, 780)                    # the same man from under the chin to below the hem of his jacket
COAT = (1150, 238, 1640, 1100)                     # of CHAR_C07 (2752 x 1536): the rear view, from the top of the collar down
SIDE = (40, 872, 1560, 1460)                       # of SHIP_V01 (2752 x 1536): the side view
LABEL = (0, 0, 366, 84)                             # the sheet's label in that crop's corner
SKY = (0, 0, 570, 1328)                            # of the ports take's last frame (3120 x 1328): its left
SPAR = [(140, 430), (570, 548), (570, 640), (140, 486)]      # the bowsprit across it
REFS = [('refs/crops/Q14_signal_crew.jpg', '@Image 1 · the signalman and the officer, without a face', 'The signalman\'s cap and his jacket (CROWD_K05, the fourth of the line-up); an officer\'s coat from behind (the rear view on CHAR_C07), both from the collar down'),
        ('refs/crops/Q14_flagship_side.jpg', '@Image 2 · the flagship from its side', 'SHIP_V01, the side view: bow to the left, the glass bridge house at the bow, the long hall, the spire and its pennant'),
        ('refs/crops/Q14_sky.jpg', '@Image 3 · the sky of the shot before', 'The left of the ports take\'s last frame: storm cloud, warm low light, two ships far off. Its bowsprit is painted out')]


def crops():
    k = Image.open(P('refs/CROWD_K05_fleet-crew.jpg')).convert('RGB'); c7 = Image.open(P('refs/CHAR_C07_flag-captain.jpg')).convert('RGB')
    cap, jacket, coat = k.crop(CAP), k.crop(JACKET), c7.crop(COAT)
    H = 900; grey = tuple(int(v) for v in np.asarray(k)[40:80, 40:80].reshape(-1, 3).mean(0))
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
    a = np.asarray(Image.open(P('refs/frames/Q14A_last_open.jpg')).convert('RGB'))[SKY[1]:SKY[3], SKY[0]:SKY[2]].copy()
    m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(SPAR, np.int32)], 255)
    L = cv2.GaussianBlur(a.astype(np.float32).mean(2), (0, 0), 1.2); bg = cv2.GaussianBlur(L, (0, 0), 30)
    spar = ((np.abs(L - bg) > 7) & (m > 0)).astype(np.uint8) * 255              # the spar itself inside the strip drawn along it, grown a little
    spar = cv2.dilate(cv2.morphologyEx(spar, cv2.MORPH_CLOSE, an.ell(15)), an.ell(13))
    out = cv2.inpaint(a, spar, 9, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(spar.astype(np.float32) / 255, (0, 0), 4)[..., None]
    fine = a.astype(np.float32) - cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.1); rs = np.random.RandomState(3)
    grain = cv2.GaussianBlur(rs.normal(0, 1, a.shape).astype(np.float32), (0, 0), 0.6); grain *= fine[700:900, 0:400].std() / grain.std()
    out = np.clip(cv2.GaussianBlur(out, (0, 0), 3).astype(np.float32) * soft + out.astype(np.float32) * (1 - soft) + grain * soft + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(out).save(P('refs/crops/Q14_sky.jpg'), quality=95); print('wrote refs/crops/Q14_sky.jpg', out.shape[1], out.shape[0], 'painted: %.1f %%' % (100.0 * (spar > 0).mean()))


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
    for i, (u, title, text) in enumerate(((0.02, 'FIRST FRAME (the still)', 'On a ship of the fleet, looking north. At the left edge an officer\'s shoulder and the back of his head, nearest, dark and soft. Beyond him the signalman from behind, a slate held up beside his line of sight, two rows of strokes on it, his chalk at the third. Far off at the right the flagship, small, its lamp lit.'),
                                          (0.5, 'MIDDLE (the take, 2.5 s)', 'The lamp flashes, long and short. For each flash the chalk makes a stroke. Nobody else moves. The cloud goes from left to right.'),
                                          (1.0, 'LAST FRAME (the take, 5 s)', 'The lamp has gone dark and stays dark. The third row is written; the chalk has lifted off the slate. Both men are still, looking at the dark ship. One fixed camera.'))):
        x = pad + i * (W + gap)
        S.paste(Image.fromarray(an.shot3(u)).resize((W, H), Image.LANCZOS), (x, hd)); d.text((x, hd + H + 8), title, fill=GOLD, font=f1)
        wrap(d, text, x, hd + H + 32, W - 8, f2, PAPER)
    S.save(P('design/boards/Q14E_board.jpg'), quality=90); print('wrote design/boards/Q14E_board.jpg', S.size)


if __name__ == '__main__':
    main()
