#!/usr/bin/env python3
"""Q14 shot 4, never seen the ground: a mended copy of the still, made from the still as it came. Free; nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/first_frame_q14c.py
        ->  refs/frames/Q14C_first_mended.jpg     (the still itself stays untouched: refs/candidates/Q14C_plate_t1.jpg)

The still's deck, gunners and light came back right. What is seen through the port was at the wrong scale: six small
people standing on the plain, and a ground whose blocks could be counted. The image model's own edit of it
(refs/candidates/Q14C_plate_t1_far.jpg) removed the people but also removed the storm cloud and made the plain read as
a dark sea, so it is not used; it is used only to find the edge of the view (it left the deck and the gunners alone and
redrew everything outside, so the two pictures differ exactly where the view is).

What this does, all of it inside the port's opening and none of it on the deck, the gun or the gunners:
  1. paints the six people out of the plain (they are 30 px tall on bare grit);
  2. lays the haze of distance over the plain, more of it far off: the blacks lift to slate, the blocks soften, the
     ships sit back in the air. That is how a long way down looks;
  3. takes the pale strip beyond the Weir, which read as sea, down to the same dark haze as the plain;
  4. takes the green out of what shows through the Weir's arches.
"""
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
CROP = (900, 120, 2240, 960)                       # the port and its surround, in the still (3120 x 1328)
PORT = [(86, 46), (1250, 52), (1247, 756), (98, 754), (105, 470), (95, 290)]          # the opening, in the crop
GUN = [(548, 758), (566, 690), (572, 650), (590, 615), (625, 598), (662, 593), (700, 598), (730, 613), (747, 640), (752, 685), (762, 758)]
PEOPLE = (756, 650, 876, 726)                      # the six people
BESIDE = [(1000, 315, 1260, 760), (90, 440, 250, 760), (200, 690, 330, 760), (860, 700, 1010, 760)]   # round him; round her; their hands
HORIZON, WEIR_TOP, WEIR_FOOT = 283, 308, 352       # rows in the crop
HAZE = np.array([74, 80, 90], np.float32)          # slate: the cloud's light in the air over the plain
FAR, NEAR = 0.58, 0.34                             # how much haze at the Weir's foot, and under us


def view_matte(a, b):
    """The view through the port (1) against everything else (0): where the still and its edit differ, tidied along
    the picture's own edges, kept inside the opening, with the gun's muzzle taken out."""
    D = cv2.GaussianBlur(np.abs(a.astype(np.float32) - b.astype(np.float32)).max(2), (0, 0), 2)
    m = np.full(a.shape[:2], cv2.GC_PR_FGD, np.uint8)
    m[D > 40] = cv2.GC_BGD; m[(D > 16) & (D <= 40)] = cv2.GC_PR_BGD; m[D < 5] = cv2.GC_FGD
    cv2.grabCut(a, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    v = ((m == cv2.GC_BGD) | (m == cv2.GC_PR_BGD)).astype(np.uint8)
    port = np.zeros_like(v); cv2.fillPoly(port, [np.array(PORT, np.int32)], 1)
    # the gun's muzzle: a rough outline by hand, its true edge found by colour (lit iron against the dark plain)
    rough = np.zeros_like(v); cv2.fillPoly(rough, [np.array(GUN, np.int32)], 1)
    gm = np.full(a.shape[:2], cv2.GC_BGD, np.uint8)
    gm[cv2.dilate(rough, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))) > 0] = cv2.GC_PR_BGD
    gm[rough > 0] = cv2.GC_PR_FGD
    gm[cv2.erode(rough, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))) > 0] = cv2.GC_FGD
    gm[756:] = np.where(gm[756:] == cv2.GC_PR_BGD, cv2.GC_BGD, gm[756:])                # below the sill is not the view anyway
    cv2.grabCut(a, gm, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    gun = ((gm == cv2.GC_FGD) | (gm == cv2.GC_PR_FGD)).astype(np.uint8)
    gun = cv2.dilate(cv2.morphologyEx(gun, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), np.ones((3, 3), np.uint8))
    v = v & port & (1 - gun)
    # beside the gunners the view is cold dark plain and they are warm (skin and smock in the dusk): whatever is warm
    # there is theirs, not the view's. Without this the haze lay over the edge of his cheek
    sm = cv2.GaussianBlur(a, (0, 0), 1.0).astype(np.int16); warm = (sm[..., 0] - sm[..., 2]) > 6
    for bx0, by0, bx1, by1 in BESIDE:
        v[by0:by1, bx0:bx1][warm[by0:by1, bx0:bx1]] = 0
    k, lab, st, _ = cv2.connectedComponentsWithStats(v, 8)
    v = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    v = cv2.morphologyEx(v, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    k, lab, st, _ = cv2.connectedComponentsWithStats(v, 8)
    return (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)


def main():
    A = np.asarray(Image.open(P('out/refs/Q14C_plate_t1.png')).convert('RGB'))
    B = np.asarray(Image.open(P('out/refs/Q14C_plate_t1_far.png')).convert('RGB'))
    x0, y0, x1, y1 = CROP
    a = np.ascontiguousarray(A[y0:y1, x0:x1]); b = np.ascontiguousarray(B[y0:y1, x0:x1])
    view = view_matte(a, b)
    soft = cv2.GaussianBlur(cv2.erode(view, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.6)[..., None]
    out = a.astype(np.float32)

    # 1. the six people: dark marks on paler grit; filled from the grit around them, with its grain put back
    px0, py0, px1, py1 = PEOPLE
    reg = a[py0:py1, px0:px1]; g = cv2.cvtColor(reg, cv2.COLOR_RGB2GRAY).astype(np.float32)
    who = (cv2.medianBlur(g.astype(np.uint8), 31).astype(np.float32) - g > 11).astype(np.uint8)
    who = cv2.dilate(who, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    filled = cv2.GaussianBlur(cv2.inpaint(reg, who * 255, 7, cv2.INPAINT_NS), (0, 0), 1.2).astype(np.float32)
    fine = reg.astype(np.float32) - cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 1.2)
    sigma = float(fine[who == 0].std())                                             # the grit's own grain, measured beside them
    grain = cv2.GaussianBlur(np.random.RandomState(4).normal(0, 1, reg.shape[:2]).astype(np.float32), (0, 0), 0.7)
    grain = (grain / grain.std() * sigma)[..., None]
    w = cv2.GaussianBlur(who.astype(np.float32), (0, 0), 1.5)[..., None]
    out[py0:py1, px0:px1] = reg * (1 - w) + (filled + grain) * w
    print('people: %d px painted' % int(who.sum()))

    # 2-4. haze over the plain; the strip beyond the Weir; the green in the arches
    h, wd = a.shape[:2]
    rows = np.arange(h, dtype=np.float32)[:, None]
    amount = np.clip(FAR + (NEAR - FAR) * (rows - WEIR_FOOT) / (756 - WEIR_FOOT), NEAR, FAR)       # more far off
    amount = np.where(rows < WEIR_FOOT, 0.30, amount)                                             # the Weir itself: a little
    amount = np.where(rows < WEIR_TOP, 0.0, amount) * np.ones((1, wd), np.float32)
    plain = cv2.GaussianBlur(out, (0, 0), 1.1)                                                    # distance softens
    hazed = plain * (1 - amount[..., None]) + HAZE * amount[..., None]
    strip = ((rows >= HORIZON) & (rows < WEIR_TOP + 4)).astype(np.float32) * np.ones((1, wd), np.float32)   # to just over the wall's top edge
    strip = cv2.GaussianBlur(strip, (0, 0), sigmaX=0.01, sigmaY=3.5)[..., None]                   # a land horizon in haze is soft; a sea's is ruled
    lumps = cv2.resize(np.random.RandomState(8).rand(6, 40).astype(np.float32), (wd, h), interpolation=cv2.INTER_CUBIC)[..., None]
    far_land = (out * 0.12 + (HAZE * 0.80) * 0.88) * (0.93 + 0.14 * lumps)                        # as dark as the plain under it, and uneven: ground, not water
    below = (rows >= WEIR_TOP).astype(np.float32)[..., None] * np.ones((1, wd, 1), np.float32)
    new = out * (1 - below) + hazed * below
    new = new * (1 - strip) + far_land * strip
    arch = np.zeros((h, wd), np.float32); arch[WEIR_TOP + 6:WEIR_FOOT - 2, 540:880] = 1          # where the arches are
    lum = new.mean(2, keepdims=True); pale = (lum > 105).astype(np.float32) * arch[..., None]
    dusk = lum * np.array([1.06, 0.99, 0.90], np.float32)                                         # the band's own pale warmth
    new = new * (1 - pale) + dusk * pale
    # the haze and the softening took the film grain off the view; put back as much as the sky beside it has
    fine = a.astype(np.float32) - cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.1)
    sky_grain = float(fine[70:230, 200:1100].std())
    noise = cv2.GaussianBlur(np.random.RandomState(14).normal(0, 1, (h, wd, 3)).astype(np.float32), (0, 0), 0.6)
    lower = (rows >= HORIZON).astype(np.float32)[..., None] * np.ones((1, wd, 1), np.float32)
    new = new + noise / noise.std() * sky_grain * lower
    out = out * (1 - soft) + new * soft
    print('grain put back on the view: %.1f levels, the sky\'s own' % sky_grain)

    res = A.copy(); res[y0:y1, x0:x1] = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    os.makedirs(P('refs/frames'), exist_ok=True)
    Image.fromarray(res).save(P('refs/frames/Q14C_first_mended.jpg'), quality=96)
    d = np.abs(res.astype(np.int16) - A.astype(np.int16)).max(2)
    ys, xs = np.where(d > 0)
    print('changed pixels lie in x %d-%d, y %d-%d of 3120 x 1328; everything else is the still' % (xs.min(), xs.max(), ys.min(), ys.max()))
    np.save(P('out/refs/Q14C_view_matte.npy'), view)
    print('wrote refs/frames/Q14C_first_mended.jpg')


if __name__ == '__main__':
    main()
