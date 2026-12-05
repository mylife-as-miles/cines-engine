#!/usr/bin/env python3
"""TWELVE take 2: the Mother's photograph came back as an old woman who looks like her. Put the young woman's portrait
from the photograph prop reference (refs/P07_photograph-and-candle.jpg, the frame seen square on) into her frame in
every frame it is seen, tracked, lit like the frame it sits in; and drain the small patch of dark red at her neck.
Free, made here.

    python tools/photo_replace.py track <frames dir> <ref> <first> <last> <track.json>
    python tools/photo_replace.py render <frames dir> <track.json> <ref> <first> <last> <out dir>

Tracking: the wooden frame and the picture in it, in the reference frame, followed by ECC (a homography), frame to
frame outward from the reference. Rendering: the portrait warped onto the picture's four corners; where something dark
stands in front of the picture (her gloves, a coat crossing) and joins dark outside it, the frame is left as it was;
the portrait's light follows the old picture's light in each frame; it is softened to the old picture's focus.
"""
import json, os, shutil, sys
import cv2
import numpy as np

# in the reference frame (992 x 432, 22.0 s), the picture inside the wooden frame (bottom corners run off the image)
PIC = np.float32([[386, 352], [497, 350], [500, 498], [389, 500]])
OUTER = np.float32([[358, 324], [523, 319], [528, 520], [361, 523]])     # the wooden frame's outer edge
NECK = np.float32([[398, 258], [466, 258], [466, 312], [398, 312]])       # the patch of dark red above the frame
P07 = 'refs/P07_photograph-and-candle.jpg'
P07_BOX = (1603, 116, 2030, 679)                                          # the portrait seen square on, inside its frame


def gray(p):
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY).astype(np.float32)


def track(d, r, a, b, out):
    T = gray('%s/f_%04d.png' % (d, r)); H, W = T.shape
    mask = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(mask, OUTER.astype(np.int32), 255)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
    res = {str(r): dict(H=np.eye(3).tolist(), cc=1.0)}
    for rng in (range(r + 1, b + 1), range(r - 1, a - 1, -1)):
        Hc = np.eye(3, dtype=np.float32)
        for i in rng:
            f = gray('%s/f_%04d.png' % (d, i))
            try:
                cc, Hn = cv2.findTransformECC(T, f, Hc.copy(), cv2.MOTION_HOMOGRAPHY, crit, mask, 5)
                Hc = Hn.astype(np.float32)
            except cv2.error:
                cc = -1.0
            res[str(i)] = dict(H=Hc.tolist(), cc=float(cc))
    json.dump(res, open(out, 'w'))
    for i in range(a, b + 1, 6):
        print('%4d %.2f s  cc %.3f' % (i, (i - 1) / 24, res[str(i)]['cc']))


def portrait(ref_img, Hpic):
    """The young woman's portrait, coloured and lit like the old picture in the reference frame."""
    src = cv2.imread(P07); x0, y0, x1, y1 = P07_BOX; p = src[y0:y1, x0:x1]
    pw, ph = 222, 296                                                     # 3 by 4, a little larger than it is ever seen
    p = cv2.resize(p, (pw, ph), interpolation=cv2.INTER_AREA)
    # the old picture's look: measure it where it is seen in the reference frame
    m = np.zeros(ref_img.shape[:2], np.uint8); cv2.fillConvexPoly(m, PIC.astype(np.int32), 255); m[431:] = 0
    lab_ref = cv2.cvtColor(ref_img, cv2.COLOR_BGR2LAB).astype(np.float32)[m > 0]
    lab = cv2.cvtColor(p, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]; Lm, Ls = L.mean(), L.std()
    lab[..., 0] = (L - Lm) / (Ls + 1e-6) * lab_ref[:, 0].std() * 0.9 + lab_ref[:, 0].mean()
    for c in (1, 2):                                                     # a print under cold night light: less colour, the same cast
        lab[..., c] = 128 + (lab[..., c] - 128) * 0.55 + (lab_ref[:, c].mean() - 128) * 0.8
    p = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return p, np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]])


def render(d, trk, r, a, b, out):
    os.makedirs(out, exist_ok=True)
    T = json.load(open(trk))
    ref = cv2.imread('%s/f_%04d.png' % (d, r)); H, W = ref.shape[:2]
    p, pq = portrait(ref, None)
    # the old picture's mean brightness in the reference frame, to follow its light frame by frame
    def pic_mean(img, Hm):
        q = cv2.perspectiveTransform(PIC[None], Hm)[0]
        m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, q.astype(np.int32), 255)
        m = cv2.erode(m, np.ones((5, 5), np.uint8))
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        v = g[m > 0]
        return (np.percentile(v, 70) if v.size > 50 else None), m
    ref_mean, _ = pic_mean(ref, np.eye(3, dtype=np.float32))
    for i in range(1, 100000):
        src = '%s/f_%04d.png' % (d, i)
        if not os.path.exists(src): break
        dst = '%s/f_%04d.png' % (out, i)
        if i < a or i > b or str(i) not in T:
            shutil.copyfile(src, dst); continue
        f = cv2.imread(src)
        Hm = np.array(T[str(i)]['H'], np.float32)
        q = cv2.perspectiveTransform(PIC[None], Hm)[0]
        M = cv2.getPerspectiveTransform(pq, q)
        warped = cv2.warpPerspective(p, M, (W, H), flags=cv2.INTER_LINEAR)
        cover = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(cover, q.astype(np.int32), 255)
        cover = cv2.erode(cover, np.ones((3, 3), np.uint8))
        mean_now, _ = pic_mean(f, Hm)
        gain = (mean_now / ref_mean) if (mean_now and ref_mean) else 1.0
        warped = np.clip(warped.astype(np.float32) * gain, 0, 255)
        # soften to the old picture's focus
        warped = cv2.GaussianBlur(warped, (0, 0), 0.9)
        # what stands in front: dark pixels inside the picture joined to dark outside it
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
        thr = 0.45 * (mean_now if mean_now else 150)
        dark = (g < thr).astype(np.uint8)
        ring = cv2.dilate(cover, np.ones((9, 9), np.uint8))
        n, lab = cv2.connectedComponents(dark & (ring > 0).astype(np.uint8), 8)
        occ = np.zeros((H, W), bool)
        outside = (ring > 0) & ~(cover > 0)
        for k in range(1, n):
            comp = lab == k
            if (comp & outside).sum() > 6: occ |= comp
        occ = cv2.dilate(occ.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        alpha = cv2.GaussianBlur(((cover > 0) & ~occ).astype(np.float32), (0, 0), 0.8)[..., None]
        o = f.astype(np.float32) * (1 - alpha) + warped * alpha
        # the red at her neck: dark red-purple only, inside the tracked patch
        nq = cv2.perspectiveTransform(NECK[None], Hm)[0]
        nm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(nm, nq.astype(np.int32), 255)
        hsv = cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        red = (((hh >= 160) | (hh <= 6)) & (ss > 60) & (vv < 170) & (nm > 0)).astype(np.float32)
        red = cv2.GaussianBlur(cv2.dilate(red, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
        cool = hsv.copy(); cool[..., 0] = 108; cool[..., 1] = ss * 0.25
        A = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        B = cv2.cvtColor(np.clip(cool, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        o = A * (1 - red[..., None]) + B * red[..., None]
        cv2.imwrite(dst, np.clip(o + 0.5, 0, 255).astype(np.uint8))
    print('done')


if __name__ == '__main__':
    if sys.argv[1] == 'quads':
        pass
    elif sys.argv[1] == 'track':
        track(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
    else:
        render(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7])


def render_quads(d, qp, r, out):
    """As render, but from per-frame corners (tools/photo_track2.py, tools/photo_gapfill.py)."""
    os.makedirs(out, exist_ok=True)
    Q = json.load(open(qp))
    ref = cv2.imread('%s/f_%04d.png' % (d, r)); H, W = ref.shape[:2]
    p, pq = portrait(ref, None)
    def pic_mean(img, q):
        m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.int32(q), 255)
        m = cv2.erode(m, np.ones((5, 5), np.uint8))
        v = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)[m > 0]
        return np.percentile(v, 70) if v.size > 50 else None
    ref_mean = pic_mean(ref, PIC)
    n_done = 0
    for i in range(1, 100000):
        src = '%s/f_%04d.png' % (d, i)
        if not os.path.exists(src): break
        dst = '%s/f_%04d.png' % (out, i)
        if str(i) not in Q:
            shutil.copyfile(src, dst); continue
        f = cv2.imread(src)
        q = np.float32(Q[str(i)]['pic']); nq = np.float32(Q[str(i)]['neck'])
        M = cv2.getPerspectiveTransform(pq, q)
        warped = cv2.warpPerspective(p, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)
        cover = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(cover, np.int32(np.round(q)), 255)
        cover = cv2.erode(cover, np.ones((3, 3), np.uint8))
        # the old picture's light now, measured on its pale parts that are not covered
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
        inside = g[cover > 0]
        mean_now = np.percentile(inside, 70) if inside.size > 50 else ref_mean
        gain = float(np.clip(mean_now / ref_mean, 0.5, 1.6)) if ref_mean else 1.0
        warped = cv2.GaussianBlur(np.clip(warped * gain, 0, 255), (0, 0), 0.9)
        # motion: if the picture moved fast since the last frame, blur along the move
        prev = Q.get(str(i - 1))
        if prev:
            dv = (q - np.float32(prev['pic'])).mean(axis=0); L = float(np.hypot(*dv))
            if L > 2.0:
                k = int(min(L, 25)); ker = np.zeros((k * 2 + 1, k * 2 + 1), np.float32)
                c = k; ang = np.arctan2(dv[1], dv[0])
                for t in np.linspace(-k / 2, k / 2, k * 2 + 1):
                    ker[int(round(c + t * np.sin(ang))), int(round(c + t * np.cos(ang)))] = 1
                warped = cv2.filter2D(warped, -1, ker / ker.sum())
        thr = 0.45 * min(mean_now, ref_mean)
        dark = (g < thr).astype(np.uint8)
        ring = cv2.dilate(cover, np.ones((9, 9), np.uint8))
        n, lab = cv2.connectedComponents(dark & (ring > 0).astype(np.uint8), 8)
        occ = np.zeros((H, W), bool); outside = (ring > 0) & ~(cover > 0)
        for k in range(1, n):
            comp = lab == k
            if (comp & outside).sum() > 6: occ |= comp
        # before the coat crosses (29.0 s), what stands in front can only be her gloves at the bottom edge of the
        # frame: dark inside the picture above that is the old photograph's own coat, and is replaced
        if True:
            # the coat crossing from the right is dark over the picture's whole height; the old photograph's own coat
            # only fills its lower half: so a column of the picture that is dark from top to bottom is covered
            darkfix = g < 0.45 * ref_mean
            cols = np.where(cover.any(axis=0))[0]
            coat = np.zeros((H, W), bool)
            for x in cols:
                c = cover[:, x] > 0
                if c.sum() > 8 and darkfix[c, x].mean() > 0.85: coat[c, x] = True
            coat = cv2.morphologyEx(coat.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((1, 7), np.uint8)) > 0
            if (cover > 0).sum() and (coat & (cover > 0)).sum() / (cover > 0).sum() > 0.8:
                shutil.copyfile(src, dst); continue          # the picture is all but covered: leave the frame as it is
        if True:
            band = np.zeros((H, W), np.uint8)
            hgt = float(np.linalg.norm(q[3] - q[0])); top_bottom = q[3] - (q[3] - q[0]) * 0.13
            bq = np.float32([q[0] + (q[3] - q[0]) * 0.92, q[1] + (q[2] - q[1]) * 0.92, q[2] + (q[2] - q[1]) * 0.3, q[3] + (q[3] - q[0]) * 0.3])
            cv2.fillConvexPoly(band, np.int32(np.round(bq)), 255)
            occ &= ~((cover > 0) & (band == 0))
        occ |= coat
        occ = cv2.dilate(occ.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        alpha = cv2.GaussianBlur(((cover > 0) & ~occ).astype(np.float32), (0, 0), 0.8)[..., None]
        o = f.astype(np.float32) * (1 - alpha) + warped * alpha
        nm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(nm, np.int32(np.round(nq)), 255)
        hsv = cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        red = (((hh >= 160) | (hh <= 6)) & (ss > 60) & (vv < 170) & (nm > 0)).astype(np.float32)
        red = cv2.GaussianBlur(cv2.dilate(red, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
        cool = hsv.copy(); cool[..., 0] = 108; cool[..., 1] = ss * 0.25
        A = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        B = cv2.cvtColor(np.clip(cool, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        o = A * (1 - red[..., None]) + B * red[..., None]
        cv2.imwrite(dst, np.clip(o + 0.5, 0, 255).astype(np.uint8)); n_done += 1
    print('frames changed: %d' % n_done)


if __name__ == '__main__' and sys.argv[1] == 'quads':
    render_quads(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5])
