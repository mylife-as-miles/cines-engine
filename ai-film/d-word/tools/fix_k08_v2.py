"""Take 8's second free fix (the author's CapCut take 1, "That's depressing", 2 December 2026): the leftovers the
author named after K08_cel.mp4: the watermark's smudges, Karen's tail in the long look, and the two looks out at the
viewer.

1. The watermark's smudges (remove_watermark.py's inpaint had smeared the drawn edges the mark crossed: the ceiling
   seam in cuts 1 and 10, the ceiling light's lower edge in cuts 2, 4, 6 and 9, the yellow note's lower edge in cuts
   3 and 5, the paper's top edge behind Karen in cut 8). Not done in this file: tools/clean_mark.py (the un-blend made
   for take 9 from fix_k05.py's clean pass) is run as it is on out/takes/K08_fixed.mp4, giving K08_clean_v2.mp4, and
   the cel pass on that (see Order below). Fixes 2 and 3 are made here on that cel pass's output, as fix_k06.py does
   for take 6: the cel pass's strict twos give one drawing per two frames, and the fix is worked out once per drawing
   and laid on both of its frames, so no held frame changes on its own; the cel pass's gate leaves the held
   background bit-identical from drawing to drawing (cut 8's wall and notes do not change at all), so a held region
   meets the rest of the frame with no seam.

2. Karen's tail in the long look (cut 8, frames 416-518, 17.33-21.63 s; the package wants her still). It swings twice
   (drawings 424-438 and 464-484) at the frame's left edge, over the held wall and the pink note, well clear of her
   body (it never comes within 100 px of her hair or jacket: everything that changes left of x 340 is the tail). It is
   held: the cut's first drawing (416) is laid, for the whole cut, over every pixel left of x 340 and below y 330
   that differs from it in any drawing of the cut, widened 3 px and feathered over 2 px. As the background there is
   identical in every drawing, this is the 416 tail standing still over the same wall; nothing else moves there. Held,
   not painted out (it can be held cleanly: it never overlaps her moving body).

3. The looks out at the viewer. In the two-shots (cuts 6 and 9) Stan stands at the left and Karen at the right, so in
   his square-on single (cut 7, frames 350-415) Stan looks frame-right at her, and in hers (cut 8) Karen looks
   frame-left at him. In the take both sit converged near the middle of their eyes, looking out. fix_k06.py's method
   (take 6, Stan's eyes), reworked for these drawings: per drawing, the two eye whites are found (L above 185, a and b
   within 9 of the cream 137, 146: fix_k06's measure); the lid's lower edge is measured per column as the white's top
   (subpixel, where L crosses 185) and fitted (quadratic, robust) on the columns the iris does not cut; the iris is the
   run of columns where the white starts lower than the lid (the iris hangs from the lid in both characters' eyes),
   widened over its soft edge. fix_k06 found the lid where L crosses 118, which fails here: Stan's pinkish iris and
   Karen's amber one are lighter than that, so the white's own top is used. The eye without the iris is rebuilt
   column by column from the two columns IRIS_MARGIN px either side, aligned on the lid's edge (the fit, matched to
   the two measured edges at its ends), from 3 px inside the lid's ink down to below the iris, and never below the
   eye's lower outline. The iris is what the drawing has over that rebuilt eye (pupil, ring, highlight and the dark
   top where it meets the lid), laid at the new place in the lid's coordinates (each column moved up or down by the
   lid's change, subpixel) and clipped at the eye's lower outline and its corners. The offsets are the same for every
   drawing of the cut (so the eyes do not jitter; the iris keeps the drawing's own small drift); a drawing whose eyes
   are not found as open eyes (a blink, a narrowing) is left as drawn and logged.

Order:
  fix_k08.py out/takes/K08_capcut_take1.mp4 out/takes/K08_fixed.mp4 --pix-fmt yuv444p        (Karen's exit)
  clean_mark.py out/takes/K08_fixed.mp4 out/takes/K08_clean_v2.mp4 --pix-fmt yuv444p         (fix 1)
  cel_look.py out/takes/K08_clean_v2.mp4 CEL_BASE.mp4 --full --no-grade
  fix_k08_v2.py CEL_BASE.mp4 out/takes/K08_cel_v2.mp4 [--check DIR]                            (fixes 2 and 3)
  K08_cel.mp4 (the first fix's cel pass) is kept as it is.

Usage: fix_k08_v2.py CEL_BASE.mp4 OUT.mp4 [--check DIR]   (--check writes before/after crops of every fixed drawing)
"""
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fix_k06  # noqa: E402  (lab, sample_col, check_cuts)

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
CUTS = [0, 122, 160, 191, 226, 267, 350, 416, 519, 622, 721]   # cel_look's find_cuts on K08_clean_v2.mp4
# 2. the tail
TAIL_CUT = (416, 519)
TAIL_ZONE = (0, 330, 340, 720)        # x0, y0, x1, y1: left of her hair and jacket (x 430 on), below the paper
# 3. the looks: per cut, the box the eyes are looked for in and the iris offsets (frame-left eye, frame-right eye)
LOOKS = {"stan": dict(frames=(350, 416), box=(540, 120, 760, 240), offsets=(6, 10), width=(28, 50), iris=(6, 22),
                    deg=2),
         "karen": dict(frames=(416, 519), box=(440, 230, 880, 360), offsets=(-18, -10), width=(80, 120),
                       iris=(18, 42), deg=3)}
WHITE_L = 185
IRIS_MARGIN = 4


def lab(img):
    return fix_k06.lab(img)


# ---- 2. the tail ---------------------------------------------------------------------------------------------------

def tail_region(drawings):
    """Every pixel in the zone that differs from the cut's first drawing in any drawing, widened and feathered."""
    x0, y0, x1, y1 = TAIL_ZONE
    first = drawings[0][y0:y1, x0:x1].astype(np.int16)
    u = np.zeros(first.shape[:2], np.uint8)
    for d in drawings[1:]:
        u |= (np.abs(d[y0:y1, x0:x1].astype(np.int16) - first).max(2) > 0).astype(np.uint8)
    u = cv2.dilate(u, np.ones((7, 7), np.uint8))
    w = np.maximum(cv2.GaussianBlur(u.astype(np.float32), (5, 5), 0), u.astype(np.float32))  # 1 inside, soft out
    return w[:, :, None], int((u > 0).sum())


# ---- 3. the looks --------------------------------------------------------------------------------------------------

def white_top(L, c, y_from):
    """The white's top in column c, subpixel: going down from y_from, where L first crosses WHITE_L."""
    y = int(y_from)
    while L[y + 1, c] <= WHITE_L and y < y_from + 40:
        y += 1
    a0, a1 = L[y, c], L[y + 1, c]
    if not a0 <= WHITE_L < a1:
        return np.nan
    return y + (WHITE_L - a0) / (a1 - a0)


def find_eyes(img, box, wlim, ilim, deg):
    x0, y0, x1, y1 = box
    lb = lab(img)
    L, a, b = lb[:, :, 0], lb[:, :, 1], lb[:, :, 2]
    wm = ((L > WHITE_L) & (np.abs(a - 137) < 9) & (np.abs(b - 146) < 9)).astype(np.uint8)
    keep = np.zeros_like(wm)
    keep[y0:y1, x0:x1] = wm[y0:y1, x0:x1]
    n, lab_, st, _ = cv2.connectedComponentsWithStats(keep, 8)
    comps = sorted([k for k in range(1, n) if st[k, 4] > 120], key=lambda k: -st[k, 4])[:2]
    eyes = []
    for k in sorted(comps, key=lambda k: st[k, 0]):
        x, y, w, h, _ = st[k]
        if not wlim[0] <= w <= wlim[1]:
            return [], f"eye width {w}"
        m = lab_ == k
        cols = np.arange(x, x + w)
        if not all(m[:, c].any() for c in cols):
            return [], "a column with no white"
        first = np.array([np.argmax(m[:, c]) for c in cols])
        last = np.array([m.shape[0] - 1 - np.argmax(m[::-1, c]) for c in cols])
        edge = np.array([white_top(L, c, f0 - 2) for c, f0 in zip(cols, first)])
        sel = (cols > x + 0.08 * w) & (cols < x + 0.92 * w) & ~np.isnan(edge)
        ok = sel.copy()
        for _ in range(6):
            p = np.polyfit(cols[ok], edge[ok], deg)
            r = edge - np.polyval(p, cols)
            ok = sel & (r < 1.0)
        bite = cols[sel & (r > 1.8)]
        if len(bite) == 0:
            return [], "no iris"
        ix0, ix1 = int(bite.min()), int(bite.max())

        def darker(c):
            ly = int(np.floor(np.polyval(p, c))) + 2
            return L[ly:ly + 5, c].min() < WHITE_L - 8

        n0 = 0
        while ix0 - 1 > x + 1 and darker(ix0 - 1) and n0 < 6:
            ix0 -= 1
            n0 += 1
        n1 = 0
        while ix1 + 1 < x + w - 2 and darker(ix1 + 1) and n1 < 6:
            ix1 += 1
            n1 += 1
        if not ilim[0] <= ix1 - ix0 + 1 <= ilim[1]:
            return [], f"iris width {ix1 - ix0 + 1}"
        eyes.append(dict(x0=int(x), x1=int(x + w - 1), cols=cols, first=first, last=last, edge=edge, lid=p,
                         ix0=ix0, ix1=ix1, resid=float(np.abs(r[ok]).max())))
    if len(eyes) != 2:
        return [], f"{len(eyes)} eyes"
    return eyes, ""


def fix_look(full, cfg):
    """The eye box with both irises moved by the cut's offsets, and what was measured (None: left as drawn)."""
    bx0, by0, bx1, by1 = cfg["box"]
    eyes, why = find_eyes(full, cfg["box"], cfg["width"], cfg["iris"], cfg["deg"])
    if not eyes:
        return full[by0:by1, bx0:bx1].copy(), dict(skipped=why)
    f = full.astype(np.float32)
    L = lab(full)[:, :, 0]
    clean = f.copy()
    reg = np.zeros(L.shape, bool)
    regs = []
    for e in eyes:
        p = e["lid"]
        emap = dict(zip(e["cols"].tolist(), e["edge"].tolist()))
        lastmap = dict(zip(e["cols"].tolist(), e["last"].tolist()))
        xl, xr = max(e["ix0"] - IRIS_MARGIN, e["x0"] + 1), min(e["ix1"] + IRIS_MARGIN, e["x1"] - 1)
        el, er = emap[xl], emap[xr]
        if np.isnan(el) or np.isnan(er):
            return full[by0:by1, bx0:bx1].copy(), dict(skipped="no lid edge beside the iris")
        cl, cr = el - np.polyval(p, xl), er - np.polyval(p, xr)
        ybot = int(max(e["first"][(e["cols"] >= e["ix0"]) & (e["cols"] <= e["ix1"])])) + 4
        liml, limr = lastmap[xl] - 2, lastmap[xr] - 2
        for x in range(xl + 1, xr):
            t = (x - xl) / (xr - xl)
            ex = np.polyval(p, x) + cl + t * (cr - cl)  # the lid's edge here: the fit, matched to both ends
            yt = int(np.floor(ex)) - 3
            yb = min(ybot, lastmap[x] - 1)
            rows = np.arange(yt, yb + 1, dtype=np.float32)
            clean[yt:yb + 1, x] = ((1 - t) * fix_k06.sample_col(f, xl, np.minimum(rows + (el - ex), liml)) +
                                   t * fix_k06.sample_col(f, xr, np.minimum(rows + (er - ex), limr)))
            reg[yt:yb + 1, x] = True
        regs.append((xl, xr, int(np.floor(min(el, er))) - 4, ybot))
    Lc = lab(clean)[:, :, 0]
    D = (f - clean) * reg[:, :, None]
    alpha = np.clip((Lc - L) / 30.0, 0, 1) * reg
    out = clean.copy()
    info = []
    for e, (xl, xr, ytop, ybot), dx in zip(eyes, regs, cfg["offsets"]):
        p = e["lid"]
        cols = e["cols"]
        ec = np.array([white_top(Lc, c, np.polyval(p, c) - 4) for c in cols])
        ec = np.where(np.isnan(ec), np.polyval(p, cols), ec)
        ec = np.convolve(np.pad(ec, 2, mode="edge"), np.array([1, 2, 3, 2, 1]) / 9.0, mode="valid")
        edge_at = lambda x: ec[min(max(x, e["x0"]), e["x1"]) - e["x0"]]
        lastmap = dict(zip(cols.tolist(), e["last"].tolist()))
        nx0, nx1 = max(xl + 1 + dx, e["x0"]), min(xr - 1 + dx, e["x1"])
        oy0, oy1 = ytop - 4, ybot + 4
        mx = np.zeros((oy1 - oy0 + 1, nx1 - nx0 + 1), np.float32)
        my = np.zeros_like(mx)
        shifts = []
        for j, x in enumerate(range(nx0, nx1 + 1)):
            s = edge_at(x) - edge_at(x - dx)
            shifts.append(s)
            mx[:, j] = x - dx
            my[:, j] = np.arange(oy0, oy1 + 1) - s
        Ds = cv2.remap(D, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        As = np.clip(cv2.remap(alpha.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                               borderValue=0), 0, 1)
        Cs = cv2.remap(clean, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        Cn = clean[oy0:oy1 + 1, nx0:nx1 + 1]
        yy, xx = np.mgrid[oy0:oy1 + 1, nx0:nx1 + 1]
        lower = np.array([[lastmap.get(int(c), -99) for c in row] for row in xx], np.float32)
        inside = np.clip(lower - yy + 0.5, 0, 1)[:, :, None]
        out[oy0:oy1 + 1, nx0:nx1 + 1] = Cn + inside * (Ds + As[:, :, None] * (Cs - Cn))
        w = e["x1"] - e["x0"]
        xc = (e["ix0"] + e["ix1"]) / 2
        info.append(dict(eye=(e["x0"], e["x1"]), iris=(e["ix0"], e["ix1"]), rel=round((xc - e["x0"]) / w, 2),
                         rel_new=round((xc + dx - e["x0"]) / w, 2), lid_fit=round(e["resid"], 2),
                         dy=(round(min(shifts), 1), round(max(shifts), 1))))
    res = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return res[by0:by1, bx0:bx1], info


# ---- the run -------------------------------------------------------------------------------------------------------

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    if check:
        args.remove(check)
        os.makedirs(check, exist_ok=True)
    inp, outp = args[:2]
    cuts = fix_k06.check_cuts(inp)
    if cuts != CUTS:
        sys.exit(f"cuts on {inp} are {cuts}, not {CUTS}")
    # pass 1: cut 8's drawings, for the tail's region
    cap = cv2.VideoCapture(inp)
    cap.set(cv2.CAP_PROP_POS_FRAMES, TAIL_CUT[0])
    drawings = []
    for k in range(*TAIL_CUT):
        ok, fr = cap.read()
        if (k - TAIL_CUT[0]) % 2 == 0:
            drawings.append(fr)
    cap.release()
    tw, tpx = tail_region(drawings)
    held_tail = drawings[0][TAIL_ZONE[1]:TAIL_ZONE[3], TAIL_ZONE[0]:TAIL_ZONE[2]].astype(np.float32)
    print("tail region:", tpx, "px")
    del drawings

    cap = cv2.VideoCapture(inp)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", "24", "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", "yuv420p", "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    looks = {name: fix_k06.Held(cfg["box"], (lambda c: (lambda fr: fix_look(fr, c)))(cfg)) for name, cfg in LOOKS.items()}
    k = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        g = fr
        if TAIL_CUT[0] <= k < TAIL_CUT[1]:
            x0, y0, x1, y1 = TAIL_ZONE
            g = g.copy()
            z = g[y0:y1, x0:x1].astype(np.float32)
            g[y0:y1, x0:x1] = np.clip(np.round(held_tail * tw + z * (1 - tw)), 0, 255).astype(np.uint8)
        for name, cfg in LOOKS.items():
            f0, f1 = cfg["frames"]
            if not f0 <= k < f1:
                continue
            before = g
            g, info = looks[name].apply(g, (k - f0) % 2 == 0)
            if info is not None:
                print(name, k, *info)
                if check:
                    bx0, by0, bx1, by1 = cfg["box"]
                    a = cv2.resize(fr[by0:by1, bx0:bx1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
                    b = cv2.resize(g[by0:by1, bx0:bx1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
                    cv2.imwrite(f"{check}/{name}_{k:03d}.png", np.vstack([a, np.full((4, a.shape[1], 3), 255, np.uint8), b]))
        enc.stdin.write(np.ascontiguousarray(g).tobytes())
        k += 1
    enc.stdin.close()
    enc.wait()
    print("frames", k)


if __name__ == "__main__":
    main()
