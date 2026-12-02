"""Take the CapCut mark out by un-blending it, the way tools/fix_k05.py's clean pass does, for a take whose background
under the mark is held in every cut. Made for take 9 (the author's CapCut take 1, 2 December 2026), where
remove_watermark.py's fill (K09_clean.mp4) smeared every drawn edge the mark crossed: Stan's collar points and tie knot
as he walks in under it (frames 9-18), the wall seam in the elevator cut, the ceiling light's left end in Karen's cut,
the light's corner in the break room and the vent box's lower-left edge in the empty corridor.

The mark is semi-transparent white with a faint dark halo: seen = picture x (1 - a) + white x a, and in the halo
(a < 0) seen = picture x (1 + a). So the drawing under it can be recovered rather than filled over. fix_k05.py's own
functions are imported and used as they are (stream, encoder, key, tidy); its unblend and mark_alpha are restated
here with what take 9 needs added (the colour's amount given; the cuts flat at each pixel); remove_watermark.py's
find_mask gives the same mask as before. fix_k05.py itself is not changed.

1. The mask: remove_watermark.find_mask with take 1's settings (box 0 0 0.16 0.07 of the frame, grow 2), as in
   K09_clean.mp4 (3,166 px on K09_fixed.mp4).
2. The cuts, found as cel_look.py finds them (a mean change over 20 on a 320 x 180 grey frame), and per cut the held
   background: the cut's median crop round the mark, taken again over only the frames that match it, so a figure
   passing under the mark does not get into it.
3. The mark's amount a per pixel: fix_k05's mark_alpha measure (how far each marked pixel sits from the fill towards
   white, or towards black in the halo), on 10 frames from each cut, but each pixel taken only from the cuts where the
   picture round it is flat (the blurred fill's gradient under 3), so no cut's drawn edges are read as part of the mark
   (fix_k05 chose flat ceilings by hand; take 9 has no such cut, and every mask pixel is flat in at least two cuts).
4. Where the frame still matches its cut's held background (everywhere but Stan walking in): fix_k05's way. The held
   background is un-blended once per cut and tidied (a median over the letters' footprint only, 5 x 5 on flat paint,
   3 x 3 on drawn edges) and laid in, feathered. Three things measured on take 9 and added, all for the elevator
   cut's pink wall, which showed a faint pale, less red patch under "Ai" at 4x in the cel pass: (a) the mark's amount
   in the colour is fitted on the held backgrounds' flat parts (a blurred by 2 px and x 1.35; fix_k05 takes a at the
   take's 4:2:0 resolution, which fits worse: mean square error 1.37 against 1.20); (b) the colour is tidied too: on
   flat paint the colour is the fill's (remove_watermark.py's, which matches the paint round the mark), the
   un-blended colour kept within 5 px of drawn edges (the seam, the lights, the vent box); (c) the held background
   follows the frame's light: the elevator cut opens up to 1.8 darker round the mark than its median, and
   cel_look.py holds a cut's first drawing wherever the picture stays still, so a fixed median showed there as a
   lighter patch. The smooth difference between the frame's fill and the held background's (a 4 px blur, only where
   the frame still matches) is added to the patch.
5. Where it does not (Stan's shoulder, collar and tie, frames 9-18): the frame itself is un-blended, with two
   differences, both measured on those frames. The take's encode kept the mark out of the moving drawing's colour (on
   Stan's shirt in frame 12 the colour does not dip under the letters: Cr 147, Cb 113 across them and beside them),
   so there only the brightness is un-blended and the colour kept as seen (un-blending it too drew the letters in
   orange on the shirt). And the moving brightness is noisier than a held median, so the tidy's median on flat paint
   is 9 x 9 there (5 x 5 left the letters' bodies as faint blotches on the shirt); 3 x 3 on drawn edges as before, so
   the collar points, the knot and the tie's outline stay sharp.
Sound is copied as it is.

Order for take 9:
  fix_k09.py out/takes/K09_capcut_take1.mp4 out/takes/K09_fixed.mp4 --pix-fmt yuv444p
  clean_mark.py out/takes/K09_fixed.mp4 out/takes/K09_clean_v2.mp4 --pix-fmt yuv444p
  cel_look.py out/takes/K09_clean_v2.mp4 out/takes/K09_cel_v2.mp4 --full --no-grade

Usage: clean_mark.py IN.mp4 OUT.mp4 [--box X0 Y0 X1 Y1] [--grow PX] [--pix-fmt yuv444p] [--check DIR]
       [--check-frames 10,12,...]   (box as frame fractions, as remove_watermark.py)
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fix_k05           # noqa: E402  (take 5's clean pass: stream, encoder, key, tidy)
import remove_watermark  # noqa: E402  (the mask)

BOX, GROW = (0.0, 0.0, 0.16, 0.07), 2   # take 1's settings, as K09_clean.mp4 and fix_k05.py
MARGIN = 40                              # the crop round the mask that is worked on
CUT_THRESH = 20.0                        # cel_look.find_cuts' threshold
ALPHA_PER_CUT = 10                       # frames per cut for the mark's amount
FLAT_GRAD = 3.0                          # the fill's gradient under which a cut's picture counts as flat there
MOVING_TIDY = 9                          # the tidy's median on flat paint over a moving drawing
COLOUR_SIGMAS = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)  # blurs of a tried for the mark's amount in the colour
DRIFT_SIGMA = 4.0                        # how smooth the held background's following of the frame's light is
EDGE_REACH = 5                           # px round drawn edges where the held background keeps its un-blended colour
MATCH_TOL, MATCH_PX = 16, 30             # a frame matches the held background: under 30 px of the mark region off
                                         # by 16 or more (the key's tolerance, fix_k05.KEY_TOL)


def crops_and_cuts(path, box):
    """One crop of every frame round the mark, and the cuts (cel_look.find_cuts' rule), in one pass."""
    x0, y0, x1, y1 = box
    crops, cuts, prev = [], [0], None
    for i, f in enumerate(fix_k05.stream(path)):
        crops.append(f[y0:y1, x0:x1].copy())
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (320, 180)).astype(np.float32)
        if prev is not None and np.abs(g - prev).mean() > CUT_THRESH:
            cuts.append(i)
        prev = g
    return crops, cuts + [len(crops)]


def held_background(crops, a0, b0, near):
    """The cut's median crop, then again over only the frames that match it under the mark."""
    med = np.median(np.stack(crops[a0:b0]), 0).astype(np.uint8)
    still = [i for i in range(a0, b0) if off_count(crops[i], med, near) < MATCH_PX]
    if still and len(still) < b0 - a0:
        med = np.median(np.stack([crops[i] for i in still]), 0).astype(np.uint8)
    moving = [i for i in range(a0, b0) if off_count(crops[i], med, near) >= MATCH_PX]
    return med, moving


def off_count(crop, held, near):
    d = np.abs(crop.astype(np.int16) - held.astype(np.int16)).max(2)
    return int(((d >= MATCH_TOL) & near).sum())


def flat_map(held, m):
    """Where the cut's picture round the mark is flat: the gradient of the blurred fill under FLAT_GRAD."""
    ref = cv2.cvtColor(cv2.inpaint(held, m, 4, cv2.INPAINT_TELEA), cv2.COLOR_BGR2YCrCb)[:, :, 0].astype(np.float32)
    g = cv2.GaussianBlur(ref, (0, 0), 3)
    return np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) < FLAT_GRAD


def mark_alpha(crops, m, picks):
    """fix_k05.mark_alpha's measure, per pixel the median over the picked frames of the cuts flat there.
    picks: a list of (frame indices, that cut's flat map)."""
    est = []
    for frames, flat in picks:
        for i in frames:
            crop = crops[i]
            s = cv2.cvtColor(crop, cv2.COLOR_BGR2YCrCb)[:, :, 0].astype(np.float32)
            ref = cv2.cvtColor(cv2.inpaint(crop, m, 4, cv2.INPAINT_TELEA), cv2.COLOR_BGR2YCrCb)[:, :, 0]
            ref = cv2.GaussianBlur(ref.astype(np.float32), (0, 0), 1.5)
            e = np.where(s >= ref, (s - ref) / (255 - ref + 1e-3), (s - ref) / (ref + 1e-3))
            est.append(np.where(flat, e, np.nan))
    est = np.stack(est)
    a = np.full(m.shape, 0.0, np.float32)
    seen = (~np.isnan(est)).any(0)
    a[seen] = np.nanmedian(est[:, seen], 0)
    a[m == 0] = 0
    return np.clip(a, -0.6, 0.95), int(((m > 0) & ~seen).sum())


def colour_alpha(helds, flats, m, a):
    """The mark's amount in the colour: a blurred and scaled, fitted by least squares on the held backgrounds' flat
    parts round the mark (seen colour - fill = amount x (128 - fill), Cr and Cb together)."""
    foot = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0
    D, X = [], []
    for held, flat in zip(helds, flats):
        s = cv2.cvtColor(held, cv2.COLOR_BGR2YCrCb)[:, :, 1:].astype(np.float32)
        ref = cv2.cvtColor(cv2.inpaint(held, m, 4, cv2.INPAINT_TELEA), cv2.COLOR_BGR2YCrCb)[:, :, 1:]
        ref = cv2.GaussianBlur(ref.astype(np.float32), (0, 0), 1.5)
        z = flat & foot
        D.append((s - ref)[z])
        X.append((128 - ref)[z])
    D, X = np.concatenate(D), np.concatenate(X)
    best = None
    for sig in COLOUR_SIGMAS:
        b = cv2.GaussianBlur(a, (0, 0), sig)
        P = np.concatenate([b[flat & foot] for flat in flats])[:, None] * X
        scale = float((D * P).sum() / (P * P).sum())
        res = float(((D - scale * P) ** 2).mean())
        if best is None or res < best[0]:
            best = (res, sig, scale)
    h, w = a.shape  # fix_k05's own colour model (a at 4:2:0), for the record
    ac05 = cv2.resize(cv2.resize(a, (w // 2, h // 2), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_LINEAR)
    P = np.concatenate([ac05[flat & foot] for flat in flats])[:, None] * X
    return best[2] * cv2.GaussianBlur(a, (0, 0), best[1]), best, float(((D - P) ** 2).mean()), float((D ** 2).mean())


def unblend(img, a, ac):
    """fix_k05.unblend with the colour's amount given (fix_k05 takes a at the take's 4:2:0 resolution)."""
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    out = ycc.copy()
    ap, an = np.maximum(a, 0), np.maximum(-a, 0)
    out[:, :, 0] = (ycc[:, :, 0] - 255 * ap) / (1 - ap - an)
    cp, cn = np.maximum(ac, 0), np.maximum(-ac, 0)
    for c in (1, 2):
        out[:, :, c] = (ycc[:, :, c] - 128 * (cp + cn)) / (1 - cp - cn)
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR)


def colour_tidy(u, fill):
    """The held background's colour on flat paint taken from the fill (remove_watermark.py's, whose colour matches
    the paint round the mark), the un-blended colour kept within EDGE_REACH px of drawn edges (Sobel over 60 on the
    5 x 5 median's brightness, as fix_k05.tidy finds them), feathered."""
    U = cv2.cvtColor(u, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    F = cv2.cvtColor(fill, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    g = cv2.cvtColor(cv2.medianBlur(u, 5), cv2.COLOR_BGR2GRAY).astype(np.float32)
    edge = (np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) > 60).astype(np.uint8)
    e = cv2.dilate(edge, np.ones((2 * EDGE_REACH + 1, 2 * EDGE_REACH + 1), np.uint8)).astype(np.float32)
    e = cv2.GaussianBlur(e, (0, 0), 2)[:, :, None]
    U[:, :, 1:] = U[:, :, 1:] * e + F[:, :, 1:] * (1 - e)
    return cv2.cvtColor(np.clip(U, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR)


def unblend_brightness(img, a):
    """fix_k05.unblend's brightness only; the colour kept as seen (a moving drawing: see 5 above)."""
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    ap, an = np.maximum(a, 0), np.maximum(-a, 0)
    ycc[:, :, 0] = (ycc[:, :, 0] - 255 * ap) / (1 - ap - an)
    return cv2.cvtColor(np.clip(ycc, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR)


def tidy(u, a, flat=5):
    """fix_k05.tidy with the flat-paint median's size as a parameter (5 there)."""
    foot = cv2.dilate((np.abs(a) > 0.012).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    mf, m3 = cv2.medianBlur(u, flat), cv2.medianBlur(u, 3)
    g = cv2.cvtColor(cv2.medianBlur(u, 5), cv2.COLOR_BGR2GRAY).astype(np.float32)
    edge = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) > 60
    edge = cv2.dilate(edge.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    out = u.copy()
    out[foot & ~edge] = mf[foot & ~edge]
    out[foot & edge] = m3[foot & edge]
    return out


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    box = tuple(float(v) for v in sys.argv[sys.argv.index("--box") + 1:sys.argv.index("--box") + 5]) \
        if "--box" in sys.argv else BOX
    grow = int(arg("--grow", GROW))
    pix = arg("--pix-fmt", "yuv420p")
    check = arg("--check", None)

    mask = remove_watermark.find_mask(inp, box, grow)
    ys, xs = np.nonzero(mask)
    H, W = mask.shape
    x0, y0 = max(0, xs.min() - MARGIN), max(0, ys.min() - MARGIN)
    x1, y1 = min(W, xs.max() + 1 + MARGIN), min(H, ys.max() + 1 + MARGIN)
    m = mask[y0:y1, x0:x1]
    print("mask pixels:", int((mask > 0).sum()), "box x %d-%d, y %d-%d; crop x %d-%d, y %d-%d"
          % (xs.min(), xs.max(), ys.min(), ys.max(), x0, x1 - 1, y0, y1 - 1))
    crops, cuts = crops_and_cuts(inp, (x0, y0, x1, y1))
    print("frames:", len(crops), "cuts at", cuts[:-1])
    near = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0
    region = cv2.dilate(m, np.ones((5, 5), np.uint8))
    region = (cv2.GaussianBlur(region, (5, 5), 0).astype(np.float32) / 255.0)[:, :, None]

    helds, picks, moving_all = [], [], set()
    for c in range(len(cuts) - 1):
        a0, b0 = cuts[c], cuts[c + 1]
        held, moving = held_background(crops, a0, b0, near)
        helds.append(held)
        moving_all.update(moving)
        still = [i for i in range(a0, b0) if i not in moving]
        pick = [still[j] for j in np.linspace(0, len(still) - 1, min(ALPHA_PER_CUT, len(still))).astype(int)]
        picks.append((pick, flat_map(held, m)))
        print(f"cut {c + 1}, frames {a0}-{b0 - 1}: frames with something moving under the mark: "
              f"{(min(moving), max(moving), len(moving)) if moving else 'none'}; flat under the mark "
              f"{picks[-1][1][m > 0].mean():.0%}")
    a, unflat = mark_alpha(crops, m, picks)
    core = a[a > 0.3]
    print("mark's amount: letters' cores median %.3f, max %.3f; halo min %.3f; mask px flat in no cut: %d"
          % (np.median(core), a.max(), a.min(), unflat))
    ac, (res, sig, scale), res05, res0 = colour_alpha(helds, [p[1] for p in picks], m, a)
    print("mark's amount in the colour: a blurred by %.1f px, x %.3f (mean square error %.2f; fix_k05's 4:2:0 model "
          "%.2f; none %.2f)" % (sig, scale, res, res05, res0))
    held_fills = [cv2.inpaint(h, m, 4, cv2.INPAINT_TELEA) for h in helds]
    plates = [colour_tidy(fix_k05.tidy(unblend(h, a, ac), a), hf).astype(np.float32) for h, hf in zip(helds, held_fills)]
    held_fills = [hf.astype(np.float32) for hf in held_fills]

    checks_at = [int(v) for v in arg("--check-frames", "").split(",") if v] or \
        [10, 12, 14, 16] + [(cuts[c] + cuts[c + 1]) // 2 for c in range(len(cuts) - 1)]
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    enc = fix_k05.encoder(inp, outp, W, H, fps, pix)
    n, own_frames = 0, 0
    for i, f in enumerate(fix_k05.stream(inp)):
        n += 1
        c = max(k for k in range(len(cuts) - 1) if cuts[k] <= i)
        g = cv2.inpaint(f, mask, 4, cv2.INPAINT_TELEA)  # remove_watermark.py's fill, kept only outside the mask
        crop = f[y0:y1, x0:x1]
        k = fix_k05.key(crop, helds[c])[:, :, None]
        fill = g[y0:y1, x0:x1].astype(np.float32)
        # the held background follows the frame's light (cut 3 opens up to 1.8 darker than its median, and cel_look
        # holds a cut's first drawing wherever the picture stays still): the smooth difference between the frame's
        # fill and the held background's, taken only where the frame still shows the held background
        wsum = cv2.GaussianBlur(k[:, :, 0], (0, 0), DRIFT_SIGMA)
        drift = cv2.GaussianBlur((fill - held_fills[c]) * k, (0, 0), DRIFT_SIGMA) / np.maximum(wsum, 1e-3)[:, :, None]
        patch = plates[c] + np.clip(drift, -MATCH_TOL, MATCH_TOL)
        if (k[region[:, :, 0] > 0] < 0.999).any():
            own = tidy(unblend_brightness(crop, a), a, MOVING_TIDY).astype(np.float32)
            patch = k * patch + (1 - k) * own
            own_frames += 1
        g[y0:y1, x0:x1] = np.clip(fill * (1 - region) + patch * region + 0.5, 0, 255).astype(np.uint8)
        if check and i in checks_at:
            plain = cv2.inpaint(f, mask, 4, cv2.INPAINT_TELEA)[y0:y1, x0:x1]
            big = [cv2.resize(v, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST) for v in (crop, plain, g[y0:y1, x0:x1])]
            cv2.imwrite(f"{check}/clean_{i:03d}.png", np.vstack(big))
        enc.stdin.write(np.ascontiguousarray(g).tobytes())
    enc.stdin.close()
    enc.wait()
    print("clean pass:", n, "frames;", own_frames, "with the frame's own drawing un-blended where it moves;",
          "moving frames found:", sorted(moving_all))


if __name__ == "__main__":
    main()
