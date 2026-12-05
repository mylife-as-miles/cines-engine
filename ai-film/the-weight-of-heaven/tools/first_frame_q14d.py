#!/usr/bin/env python3
"""Q14 shot 5, the armies look up: a mended copy of the still, made from the still as it came. Free; nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/first_frame_q14d.py
        ->  refs/frames/Q14D_first_mended.jpg     (the still itself stays untouched: refs/candidates/Q14D_plate_t1.jpg)

The still is the frame that was asked for, with one fault that would spoil the take: four spear heads stand against the
hull's lower edge, so the ship reads as propped on the spears, and a take in which the hull comes lower would slide its
keel down four shafts. This shortens those four spears so that sky shows between every spear head and the keel:

  1. one clean spear head is lifted off the picture with its outline: the head of the banner spear at the left, which
     stands against open sky (the four heads to be moved stand against the hull's shaded belly, too close to it in
     tone to be lifted cleanly: a first try that lifted each spear's own head left stubs and pale ghosts);
  2. each of the four spears is painted out from above its old tip down to where its new tip will be: a strip on the
     spear's own line, wide enough for the head, over planks, keel and cloud; the still's grain is put back on it;
  3. the clean head is set on each shortened shaft, on the shaft's own line.

It also takes three small marks off the top of the Weir, which the film's Weir does not have.
Nothing else is touched: the five people, their hands, the hull, the sky are the still's own.
"""
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
# the four spears, in the still (3120 x 1328): tip (x, y), a point lower on the shaft (x, y), how far down the head goes
SPEARS = [((1540, 462), (1578, 950), 104), ((1910, 345), (1960, 950), 232), ((1985, 440), (2045, 950), 150), ((2378, 338), (2412, 950), 236)]
HEAD = 150                                         # rows from the tip that are lifted and set down again: head and socket
HALF = 26                                          # half the width of the strip worked on
DONOR = ((1180, 445), (1168, 950))                 # the banner spear: its head stands against open sky
MARKS = [(234, 1004), (272, 1004), (334, 1004), (372, 1004), (506, 1010), (530, 1010)]   # on the Weir's top: x from, x to, lowest row, in pairs
SPOTS = [(2350, 558, 2382, 584)]                   # a speck of an old spear's lug left in the sky


def strip(img, tip, low, y0, y1):
    """The rows y0..y1 of a strip centred on the spear's own line, straightened: (strip, centre x per row)."""
    (xt, yt), (xl, yl) = tip, low
    ys = np.arange(y0, y1); xc = xt + (xl - xt) * (ys - yt) / float(yl - yt)
    mapx = (xc[:, None] + np.arange(-HALF, HALF + 1)[None, :]).astype(np.float32)
    mapy = np.repeat(ys[:, None], 2 * HALF + 1, 1).astype(np.float32)
    return cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR), xc


def spear_alpha(s):
    """How much of each pixel of a straightened strip is spear. A spear here is a dark core with a bright edge on its
    left, where the dusk touches it: it differs from what lies either side of it both ways, darker and lighter. (Taking
    only the dark part left the lit edge behind, and the paint-out then filled the strip from that edge: a pale ghost.)"""
    L = cv2.GaussianBlur(s.astype(np.float32).mean(2), (0, 0), 0.7)
    w = L.shape[1]
    left, right = np.median(L[:, :6], axis=1)[:, None], np.median(L[:, -6:], axis=1)[:, None]
    bg = left + (right - left) * (np.arange(w, dtype=np.float32)[None, :] / (w - 1))            # the background, row by row
    a = np.clip((np.abs(L - bg) - 8) / 10.0, 0, 1)
    a[:, :HALF - 19] = 0; a[:, HALF + 20:] = 0                                                 # the spear is on the strip's centre line
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((1, 7), np.uint8))                        # no gap between core and edge
    return cv2.GaussianBlur(a, (0, 0), 0.6)


def main():
    A = np.asarray(Image.open(P('out/refs/Q14D_plate_t1.png')).convert('RGB')).copy()
    out = A.copy(); H, W = A.shape[:2]
    fine = A.astype(np.float32) - cv2.GaussianBlur(A.astype(np.float32), (0, 0), 1.1)
    grain = float(fine[150:330, 300:1000].std()); rs = np.random.RandomState(5)
    head, _ = strip(A, DONOR[0], DONOR[1], DONOR[0][1] - 8, DONOR[0][1] + HEAD); a_head = spear_alpha(head)
    a_head[-24:] *= np.linspace(1, 0, 24, dtype=np.float32)[:, None]            # the socket fades into the shaft it is set on
    for tip, low, down in SPEARS:
        (xt, yt), (xl, yl) = tip, low
        # the shaft's own line, read from the picture: its dark core, row by row, below the head
        g = cv2.GaussianBlur(A.astype(np.float32).mean(2), (0, 0), 1.5); pts = []
        for y in range(yt + 170, 900, 6):
            x_guess = xt + (xl - xt) * (y - yt) / float(yl - yt)
            seg = g[y, int(x_guess) - 22:int(x_guess) + 23]; pts.append((y, int(x_guess) - 22 + int(np.argmin(seg))))
        pts = np.array(pts, np.float32); k, c = np.polyfit(pts[:, 0], pts[:, 1], 1)
        line = lambda y: k * y + c
        # paint the spear out from above its old tip to just under where the new tip will be. Everything behind it
        # (planks, the keel's rim, cloud) runs across the picture, so each row is filled across the strip from what
        # lies just left and right of it. (A general fill dragged the keel's pale rim down the strip into the sky.)
        y0, y1 = yt - 16, yt + down + 112                                        # down to where the new head's socket will sit: the old shaft is wider than a spear's point and would show beside it
        for y in range(y0, y1):
            hw = 34 if y < yt + 160 else 20                                      # the head and its lugs are wider than the shaft
            cx = int(round(line(y))); xa, xb = cx - hw, cx + hw
            left = out[y, xa - 6:xa - 1].astype(np.float32).mean(0); right = out[y, xb + 2:xb + 7].astype(np.float32).mean(0)
            t = np.linspace(0, 1, xb - xa + 1, dtype=np.float32)[:, None]
            row = left * (1 - t) + right * t
            n_ = cv2.GaussianBlur(rs.normal(0, 1, (1, xb - xa + 1, 3)).astype(np.float32), (0, 0), 0.6)[0]
            out[y, xa:xb + 1] = np.clip(row + n_ / max(n_.std(), 1e-3) * grain + 0.5, 0, 255).astype(np.uint8)
        # soften the strip's two edges and its rows into one another a little, as the still's own softness
        bx0, bx1 = int(min(line(y0), line(y1))) - 40, int(max(line(y0), line(y1))) + 40
        reg = out[y0 - 6:y1 + 6, bx0:bx1].astype(np.float32); edge = np.zeros(reg.shape[:2], np.float32)
        for y in range(y0, y1):
            hw = 34 if y < yt + 160 else 20; cx = int(round(line(y))) - bx0
            edge[y - y0 + 6, cx - hw - 3:cx + hw + 4] = 1
        edge = cv2.GaussianBlur(edge, (0, 0), 1.5)[..., None]
        soft = cv2.GaussianBlur(reg, (0, 0), sigmaX=0.8, sigmaY=1.6)
        fineg = reg - cv2.GaussianBlur(reg, (0, 0), 1.1)
        out[y0 - 6:y1 + 6, bx0:bx1] = np.clip(reg * (1 - edge) + (soft + fineg * 0.6) * edge + 0.5, 0, 255).astype(np.uint8)
        # set the clean head on the shortened shaft, on the shaft's own line
        for r in range(head.shape[0]):
            y = yt + down - 8 + r
            x_ = int(round(line(y))) - HALF
            al = a_head[r][:, None]
            out[y, x_:x_ + 2 * HALF + 1] = np.clip(out[y, x_:x_ + 2 * HALF + 1] * (1 - al) + head[r] * al + 0.5, 0, 255).astype(np.uint8)
        print('spear at x %d: tip from y %d to y %d' % (xt, yt, yt + down))
    # the marks on the Weir's top. The wall's top is a straight line and the sky over it is even, so each mark is
    # replaced column by column: sky above the line that joins the wall's top on either side of it, wall below
    Lw = cv2.GaussianBlur(out.astype(np.float32).mean(2), (0, 0), 1.0)
    def wall_top(x):
        col = Lw[940:1012, x]; sky = col[:8].mean()
        return 940 + int(np.argmax(col < sky * 0.55))
    for (xa, yb), (xb, _) in zip(MARKS[0::2], MARKS[1::2]):
        ya, yc = wall_top(xa - 4), wall_top(xb + 4)
        for x in range(xa, xb + 1):
            t = (x - xa) / float(xb - xa); yw = int(round(ya + (yc - ya) * t))
            for y in range(940, yb):
                src = out[y, xa - 6:xa - 2].astype(np.float32).mean(0) * (1 - t) + out[y, xb + 3:xb + 7].astype(np.float32).mean(0) * t
                if (y < yw) == (y < min(ya, yc)) or (y >= yw) == (y >= max(ya, yc)):
                    out[y, x] = np.clip(src + rs.normal(0, grain, 3), 0, 255).astype(np.uint8)
                else:                                                            # between the two heights: sky above the line, wall below
                    ref = out[min(ya, yc) - 3, xa - 4] if y < yw else out[max(ya, yc) + 3, xa - 4]
                    out[y, x] = np.clip(ref.astype(np.float32) + rs.normal(0, grain, 3), 0, 255).astype(np.uint8)
    for x0, y0, x1, y1 in SPOTS:
        reg = out[y0 - 10:y1 + 10, x0 - 10:x1 + 10]; mk = np.zeros(reg.shape[:2], np.uint8); mk[10:-10, 10:-10] = 255
        out[y0 - 10:y1 + 10, x0 - 10:x1 + 10] = cv2.inpaint(reg, mk, 5, cv2.INPAINT_TELEA)
    os.makedirs(P('refs/frames'), exist_ok=True)
    Image.fromarray(out).save(P('refs/frames/Q14D_first_mended.jpg'), quality=96)
    d = np.abs(out.astype(np.int16) - A.astype(np.int16)).max(2); ys, xs = np.where(d > 0)
    print('changed pixels: %d (%.2f %% of the picture), within x %d-%d, y %d-%d' % (len(ys), 100.0 * len(ys) / d.size, xs.min(), xs.max(), ys.min(), ys.max()))
    print('wrote refs/frames/Q14D_first_mended.jpg')


if __name__ == '__main__':
    main()
