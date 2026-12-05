"""Take 5's free fixes (the author's CapCut take 1, 2 December 2026): the wall sign's letters and the watermark's
smudges; the phone left as it is.

Order (two passes of this tool, then the cel pass):
  fix_k05.py take  out/takes/K05_capcut_take1.mp4 out/takes/K05_fixed.mp4 --pix-fmt yuv444p
  fix_k05.py clean out/takes/K05_fixed.mp4 out/takes/K05_clean_v2.mp4 --pix-fmt yuv444p
  cel_look.py out/takes/K05_clean_v2.mp4 out/takes/K05_cel_v2.mp4 --full --no-grade
`take` fixes the picture itself; K05_fixed.mp4 still carries the watermark, as K04_fixed.mp4 does. `clean` takes the
watermark out exactly as remove_watermark.py does (its own find_mask and fill, imported, with take 1's settings: box
0 0 0.16 0.07, grow 2; a mask of 3,153 px on the CapCut take, 3,159 on K05_fixed.mp4) and then, in the same pass,
patches the places where that fill smudged a
drawn edge. So the patches sit on the watermark-free frames, and nothing fills over them afterwards.

(a) The wall sign (take pass). A red sign at the left edge of cuts 2, 7 and 9 glows with letters ("SAT", "AT"). E03 has
    no sign, and the prompt allows writing only on the phone. The sign is still within each cut, so one mask per cut,
    made on the cut's median frame: the letters are the sign's brightest red (R > 165, R - G > 100) in a box round the
    sign, widened 2 px and then over their soft glow (four times, the pixels still redder than the fill, inside the
    sign's red). They are filled from the sign's own red round them by a smooth (harmonic) fill, so the sign keeps its
    shading. The frame's left edge acts as a mirror for the fill (there are no pixels beyond it), so the letters cut by
    the edge ("S" in cut 2, "A" in 7 and 9) leave no trace there; take 1's scratch try (OpenCV inpainting) left a red
    trace along that edge. The filled sign is laid over every frame of its cut wherever the frame still matches the
    median (nothing passes in front of the sign; the key is there in case).
(b) The watermark's smudges (clean pass). The fill blurs any drawn edge the mark crossed: the left end of the front
    ceiling light in the wide (cuts 5 and 10) and the ceiling-tile seams beside it under "CapCut", the ceiling seam
    behind Stan (cut 9), the plant's leaves and the noticeboard's dark post (cut 1, until Stan walks in over them at
    frame 39). In those four places the background is held, so the real picture under the mark is recovered once per
    cut, from the take itself, and laid in. The mark is semi-transparent white with a faint dark halo:
    seen = picture x (1 - a) + white x a, and in the halo (a < 0) seen = picture x (1 + a). The amount a is measured
    per pixel from the take: the median, over frames of the flat ceilings of cuts 2, 7 and 9, of how far each marked
    pixel sits from the fill towards white (or towards black). The cut's median frame (so the compression noise
    averages out) is divided by it: brightness at full resolution, colour at the take's 4:2:0 resolution (the mark's
    edges are twice as soft in the colour). Those two (the halo and the colour resolution) are what take 1's un-blending
    lacked (remove_watermark.py's note: a dotted outline that still read as the word). The faint outline still left at
    the letters' edges is taken out by a median over the letters' footprint only: 5 x 5 on flat paint, 3 x 3 on drawn
    edges (Sobel > 60), so the light's lip line, the leaves' outlines and the seams stay sharp. The patch is laid in,
    feathered, only where the marked frame still matches the cut's median frame: Stan's horns crossing the corner in
    cuts 9 and 10, and his body in cut 1 from frame 39, keep the plain fill.
(c) The phone, not changed. On the couch (cuts 1, 3, 5, 10) Chaz holds the rose-gold phone with the gold horn logo; the
    insert (cut 4) shows a grey rugged case. Recolouring the back to the case's slate grey was tried and dropped: the
    back cannot be told from the hands by colour. Measured in Lab (frames 130 and 175): the back L 152-173, a 144-154,
    b 138-157; Chaz's fingers on it L 164-190, a 146-152, b 137-142 (late in cut 3 the same paint as the back); Ron's
    hand gripping its far end L 147-197, a 145-161, b 154-167. A key on the back's colour greys Chaz's fingers in every
    couch cut tried (frames
    20, 130, 175, 260) and Ron's hand and forearm in cuts 1 and 3, and the ink outline between the phone and Ron's hand
    is open in cut 1, so a region grown from inside the phone runs up his arm. Only a matte drawn by hand on every
    drawing would separate them.
Sound is copied as it is.

Usage: fix_k05.py take|clean IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
"""
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import remove_watermark  # noqa: E402  (its sibling tool: the same mask and fill)

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]

# (a) the sign
SIGN_CUTS = [(79, 118), (421, 528), (589, 635)]   # cuts 2, 7 and 9 (first frame, end)
SIGN_CROP = (0, 200, 160, 420)                     # x0, y0, x1, y1 round the sign, for its median and fill
SIGN_BOX = (0, 240, 95, 360)                       # where its letters are looked for
GLOW_STEPS = 4

# (b) the watermark
WM_BOX, WM_GROW = (0.0, 0.0, 0.16, 0.07), 2        # take 1's settings (K05_clean.mp4, a mask of 3,153 px)
TL = (0, 0, 260, 90)                               # x0, y0, x1, y1: the corner the mark sits in
ALPHA_FRAMES = list(range(85, 115, 3)) + list(range(430, 525, 8)) + list(range(592, 632, 3))  # flat ceilings: 2, 7, 9
PATCHES = [  # (frames the patch covers, frames its held background is taken from)
    ((0, 79), (0, 39)),        # cut 1: the plant's leaves and the noticeboard's post, before Stan walks in
    ((230, 345), (230, 345)),  # cut 5: the wide, the front ceiling light's left end and the seams beside it
    ((589, 635), (589, 635)),  # cut 9: the ceiling seam behind Stan
    ((635, 721), (635, 721)),  # cut 10: the wide again
]
KEY_TOL = 16                                       # how far a frame may sit from the held background and still match


def stream(path):
    """The take's frames one at a time (not all held in memory: 721 frames are 2 GB)."""
    cap = cv2.VideoCapture(path)
    while True:
        ok, f = cap.read()
        if not ok:
            return
        yield f


def corner_crops(path, box):
    """One crop of every frame (x0, y0, x1, y1), with the take's size and frame rate."""
    cap = cv2.VideoCapture(path)
    fps, w, h = cap.get(cv2.CAP_PROP_FPS), int(cap.get(3)), int(cap.get(4))
    x0, y0, x1, y1 = box
    return [f[y0:y1, x0:x1].copy() for f in stream(path)], fps, w, h


def encoder(inp, outp, w, h, fps, pix):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                             "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", outp],
                            stdin=subprocess.PIPE)


def key(frame, plate, tol=KEY_TOL):
    """1 where the frame still shows the held background, 0 where something has come in front, opened so no stray
    pixel of a passing figure matches by chance, softened at its edge."""
    d = np.abs(frame.astype(np.int16) - plate.astype(np.int16)).max(2)
    k = (d < tol).astype(np.uint8) * 255
    k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    k = cv2.erode(k, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(k, (5, 5), 0).astype(np.float32) / 255.0


# ---------------------------------------------------------------------------------------------------------------- (a)
def harmonic_fill(img, mask, iters=1500):
    out = img.astype(np.float32).copy()
    m = mask > 0
    out[m] = cv2.blur(img.astype(np.float32), (31, 31))[m]
    for _ in range(iters):
        avg = cv2.blur(out, (3, 3), borderType=cv2.BORDER_REFLECT)  # the frame's left edge: a mirror
        out[m] = avg[m]
    return out


def sign_patch(med):
    """The letters' mask and the filled sign, on the cut's median crop."""
    R = med[:, :, 2].astype(np.float32)
    G = med[:, :, 1].astype(np.float32)
    box = np.zeros(R.shape, bool)
    cx0, cy0 = SIGN_CROP[:2]
    box[SIGN_BOX[1] - cy0:SIGN_BOX[3] - cy0, SIGN_BOX[0] - cx0:SIGN_BOX[2] - cx0] = True
    core = box & (R > 165) & (R - G > 100)
    mask = cv2.dilate(core.astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    for _ in range(GLOW_STEPS):
        fill = harmonic_fill(med, mask)
        glow = box & ((R - fill[:, :, 2]) > 5) & ((R - G) > 60)
        mask = cv2.dilate((glow | (mask > 0)).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
    fill = harmonic_fill(med, mask)
    alpha = cv2.GaussianBlur(mask, (5, 5), 0).astype(np.float32) / 255.0
    return mask, fill, alpha


def run_take(inp, outp, pix, check):
    crops, fps, w, h = corner_crops(inp, SIGN_CROP)
    x0, y0, x1, y1 = SIGN_CROP
    patches = []
    for a, b in SIGN_CUTS:
        med = np.median(np.stack(crops[a:b]), 0).astype(np.uint8)
        mask, fill, alpha = sign_patch(med)
        patches.append((a, b, med, fill, alpha))
        print(f"sign, frames {a}-{b - 1}: letters' mask {int((mask > 0).sum())} px")
    enc = encoder(inp, outp, w, h, fps, pix)
    n = 0
    for i, f in enumerate(stream(inp)):
        n += 1
        g = f
        for a, b, med, fill, alpha in patches:
            if a <= i < b:
                crop = f[y0:y1, x0:x1].astype(np.float32)
                al = (alpha * key(f[y0:y1, x0:x1], med))[:, :, None]
                g = f.copy()
                g[y0:y1, x0:x1] = np.clip(crop * (1 - al) + fill * al, 0, 255).astype(np.uint8)
        if check and i in (98, 474, 612):
            cv2.imwrite(f"{check}/sign_{i}.png", np.hstack([f[y0:y1, x0:x1], g[y0:y1, x0:x1]]))
        enc.stdin.write(g.tobytes())
    enc.stdin.close()
    enc.wait()
    print("take pass:", n, "frames")


# ---------------------------------------------------------------------------------------------------------------- (b)
def mark_alpha(crops, mask):
    """Per pixel, how far the mark pulls the picture towards white (a > 0) or, in its halo, towards black (a < 0)."""
    x0, y0, x1, y1 = TL
    m = mask[y0:y1, x0:x1]
    est = []
    for i in ALPHA_FRAMES:
        crop = crops[i]
        s = cv2.cvtColor(crop, cv2.COLOR_BGR2YCrCb)[:, :, 0].astype(np.float32)
        ref = cv2.cvtColor(cv2.inpaint(crop, m, 4, cv2.INPAINT_TELEA), cv2.COLOR_BGR2YCrCb)[:, :, 0]
        ref = cv2.GaussianBlur(ref.astype(np.float32), (0, 0), 1.5)
        est.append(np.where(s >= ref, (s - ref) / (255 - ref + 1e-3), (s - ref) / (ref + 1e-3)))
    a = np.median(np.stack(est), 0).astype(np.float32)
    a[m == 0] = 0
    return np.clip(a, -0.6, 0.95)


def unblend(img, a):
    """The picture under the mark: brightness divided out at full resolution, colour at 4:2:0 resolution."""
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    h, w = a.shape
    ac = cv2.resize(cv2.resize(a, (w // 2, h // 2), interpolation=cv2.INTER_AREA), (w, h),
                    interpolation=cv2.INTER_LINEAR)
    out = ycc.copy()
    ap, an = np.maximum(a, 0), np.maximum(-a, 0)
    out[:, :, 0] = (ycc[:, :, 0] - 255 * ap) / (1 - ap - an)
    cp, cn = np.maximum(ac, 0), np.maximum(-ac, 0)
    for c in (1, 2):
        out[:, :, c] = (ycc[:, :, c] - 128 * (cp + cn)) / (1 - cp - cn)
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR)


def tidy(u, a):
    """The faint outline left at the letters' edges: median 5 x 5 on flat paint, 3 x 3 on drawn edges."""
    foot = cv2.dilate((np.abs(a) > 0.012).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    m5, m3 = cv2.medianBlur(u, 5), cv2.medianBlur(u, 3)
    g = cv2.cvtColor(m5, cv2.COLOR_BGR2GRAY).astype(np.float32)
    edge = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) > 60
    edge = cv2.dilate(edge.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    out = u.copy()
    out[foot & ~edge] = m5[foot & ~edge]
    out[foot & edge] = m3[foot & edge]
    return out


def run_clean(inp, outp, pix, check):
    mask = remove_watermark.find_mask(inp, WM_BOX, WM_GROW)
    print("mask pixels:", int((mask > 0).sum()))
    crops, fps, w, h = corner_crops(inp, TL)
    x0, y0, x1, y1 = TL
    a = mark_alpha(crops, mask)
    region = cv2.dilate(mask[y0:y1, x0:x1], np.ones((5, 5), np.uint8))
    region = cv2.GaussianBlur(region, (5, 5), 0).astype(np.float32) / 255.0
    plates = []
    for (p0, p1), (b0, b1) in PATCHES:
        held = np.median(np.stack(crops[b0:b1]), 0).astype(np.uint8)
        plates.append((p0, p1, held, tidy(unblend(held, a), a).astype(np.float32)))
    enc = encoder(inp, outp, w, h, fps, pix)
    checks = {}
    n = 0
    for i, f in enumerate(stream(inp)):
        n += 1
        g = cv2.inpaint(f, mask, 4, cv2.INPAINT_TELEA)  # remove_watermark.py's fill
        for p0, p1, held, patch in plates:
            if p0 <= i < p1:
                al = (region * key(f[y0:y1, x0:x1], held))[:, :, None]
                crop = g[y0:y1, x0:x1].astype(np.float32)
                g[y0:y1, x0:x1] = np.clip(crop * (1 - al) + patch * al, 0, 255).astype(np.uint8)
        if check and i in (20, 44, 260, 612, 690, 700):
            checks[i] = (f[y0:y1, x0:x1], cv2.inpaint(f, mask, 4, cv2.INPAINT_TELEA)[y0:y1, x0:x1], g[y0:y1, x0:x1])
        enc.stdin.write(g.tobytes())
    enc.stdin.close()
    enc.wait()
    if check:
        for i, (f, plain, g) in checks.items():
            big = [cv2.resize(v, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST) for v in (f, plain, g)]
            cv2.imwrite(f"{check}/wm_{i}.png", np.vstack(big))
    print("clean pass:", n, "frames")


def main():
    mode, inp, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    {"take": run_take, "clean": run_clean}[mode](inp, outp, pix, check)


if __name__ == "__main__":
    main()
