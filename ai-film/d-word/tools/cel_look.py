"""Make a generated 2D take look more like hand-drawn cel animation, for free, here.

The author, 1 December 2026: "try to make T01 more hand drawing like cel... You can remove some frames etc and draw on
it to make it more cel animation".

What it does, in order:
1. Timing on twos. The model draws a new picture on every frame (25 a second), which reads as smooth digital motion.
   The take is re-timed to 24 fps and each drawing is held for two frames (12 drawings a second), restarting the count
   at every cut so no drawing is held across a cut. Picture time is kept, so the sound stays in sync.
2. Clean fills. A light edge-preserving smoothing takes the model's fine painterly noise out of the flat colours and
   keeps every detail and colour. (--flatten meanshift and --quant give much flatter fills, but on T01 they shifted
   small colours off model, Stan's red eyes going brown, and smeared the background detail, so they are off by default.)
3. Ink. The dark linework is found in the original drawing and inked again on top in one dark-brown ink, a touch
   heavier, so lines read as drawn lines rather than soft edges.
4. Line boil. Each new drawing's ink is shifted by a small, smooth random warp (well under a pixel to about one), the
   way hand-traced lines shift between drawings. Held frames share the same drawing, so they do not boil.

Layered mode (--layers SPEC.json), the way cels were shot: per cut one painted background plate that never changes
(the cut's median, inked once, no boil) and each character region as a cel over it on its own timing: twos, threes, or
"adaptive" (threes, twos while moving fast). A new drawing that hardly changes the busiest patch of the region is not
used, so holds are dead still; each drawing is taken from the middle of its hold so mouths keep up with the voice.
Grounding (1 Dec 2026): twos are the hand-drawn default, ones for fast action, threes for slow scenes and limited
animation, mixed within a scene; characters on cels over a single reused painted background; smooth generated
in-betweens erase the holds and snap that make drawn animation read as drawn.

Full mode (--full): the whole frame redrawn on strict twos in the tv look, with no still plate, for takes where a
clean background cannot be had (see render_full).

Usage: cel_look.py IN.mp4 OUT.mp4 [--layers SPEC.json | --full] [--stills DIR] (stills writes before/after crops instead).
"""
import argparse
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # its sibling tools (toon_shade)

INK_BGR = np.array([28, 24, 38], np.float32)  # the sheets' dark brown line

# Colour: every re-encode to yuv420p shifted the picture (1 Dec 2026, take 2: about -2 L each time, three times
# over: the author saw it, "I prefer the original color"). In-between files can be yuv444p (--pix-fmt yuv444p:
# no shift); the conversion uses accurate rounding and full chroma, which halves the shift on the one final 420.
SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]



def find_cuts(frames, thresh=20.0):
    cuts, prev = [0], None
    for i, f in enumerate(frames):
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (320, 180)).astype(np.float32)
        if prev is not None and np.abs(g - prev).mean() > thresh:
            cuts.append(i)
        prev = g
    return cuts


def palette_for(frames, k=28):
    sample = np.concatenate([cv2.resize(f, (480, 270)).reshape(-1, 3) for f in frames[:: max(1, len(frames) // 6)]])
    lab = cv2.cvtColor(sample.reshape(-1, 1, 3), cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    rng = np.random.default_rng(7)
    lab = lab[rng.choice(len(lab), min(len(lab), 60000), replace=False)]
    _, _, centers = cv2.kmeans(lab, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3,
                               cv2.KMEANS_PP_CENTERS)
    return centers


def ink_mask(img, dark_l=72, contrast=16, min_area=60):
    """The drawn linework only: thin, clearly darker than its surroundings, and long enough to be a line, so the
    painted background's soft shading edges are not inked as broken dashes."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    L = lab[:, :, 0]
    local = cv2.adaptiveThreshold(L, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, contrast)
    dark = (L < dark_l).astype(np.uint8) * 255
    m = cv2.bitwise_and(local, dark)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= min_area
    m = keep[lbl].astype(np.uint8) * 255
    return m


def boil_field(h, w, rng, amp):
    gx = cv2.resize(rng.standard_normal((h // 64 + 2, w // 64 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    gy = cv2.resize(rng.standard_normal((h // 64 + 2, w // 64 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return xx + gx * amp, yy + gy * amp


def draw(img, centers, rng, quant=0.0, boil=0.8, ink_alpha=0.9, flatten="light"):
    if flatten == "meanshift":  # strong flat fills; loses background detail and shifts small colours (eyes)
        hh, ww = img.shape[:2]
        small = cv2.resize(img, (ww // 2, hh // 2), interpolation=cv2.INTER_AREA)
        small = cv2.pyrMeanShiftFiltering(small, 6, 14)
        flat = cv2.bilateralFilter(cv2.resize(small, (ww, hh), interpolation=cv2.INTER_LINEAR), 7, 20, 5)
    else:  # "light": only takes the model's fine painterly noise out of the fills, keeps every detail and colour
        flat = cv2.bilateralFilter(img, 7, 14, 5)
    h, w = flat.shape[:2]
    if quant > 0:
        lab = cv2.cvtColor(flat, cv2.COLOR_BGR2LAB).astype(np.float32)
        px = lab.reshape(-1, 3)
        idx = np.empty(len(px), np.int32)
        c2 = (centers ** 2).sum(1)
        for s in range(0, len(px), 262144):
            p = px[s:s + 262144]
            idx[s:s + 262144] = (c2[None, :] - 2.0 * p @ centers.T).argmin(1)
        idx = cv2.medianBlur(idx.reshape(h, w).astype(np.uint8), 5).reshape(-1)  # no stray islands of colour
        q = centers[idx].reshape(h, w, 3)
        mixed = lab * (1 - quant) + q * quant
        out = cv2.cvtColor(np.clip(mixed, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    else:
        out = flat.astype(np.float32)
    m = ink_mask(img)
    m = cv2.dilate(m, np.ones((2, 2), np.uint8))
    if boil > 0:
        mx, my = boil_field(h, w, rng, boil)
        m = cv2.remap(m, mx, my, cv2.INTER_LINEAR)
    a = (cv2.GaussianBlur(m, (3, 3), 0).astype(np.float32) / 255.0 * ink_alpha)[:, :, None]
    out = out * (1 - a) + INK_BGR * a
    return np.clip(out, 0, 255).astype(np.uint8)


# ---- painted backgrounds -------------------------------------------------------------------------------------------
# Cel backgrounds were paintings on board (gouache, poster colour, watercolour): no black ink lines, soft edges, the
# brush and the paper showing, a touch softer than the cels so the inked characters sit on top of them.

def zone_mask(shape, polys):
    h, w = shape[:2]
    m = np.zeros((h, w), np.uint8)
    for poly in polys:
        cv2.fillPoly(m, [np.array([(int(x * w), int(y * h)) for x, y in poly], np.int32)], 255)
    return m


def character_mask(img, plate, polys, min_share=0.25):
    """A cartoon character is wrapped in closed ink: flood the picture from outside the character zones through
    everything that is not ink; what the flood cannot reach inside a zone is character. Anything that moved against
    the cut's plate is added; per zone only the big pieces are kept (not a trophy or a drawer enclosed by its own
    lines)."""
    h, w = img.shape[:2]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    L = lab[:, :, 0]
    ink = ((cv2.adaptiveThreshold(L, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 12) > 0) & (L < 80))
    seal = cv2.dilate(ink.astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
    out = np.zeros((h, w), np.uint8)
    moved = (np.abs(lab.astype(np.float32) - cv2.cvtColor(plate, cv2.COLOR_BGR2LAB).astype(np.float32)).max(2) > 16)
    for poly in polys:
        z = zone_mask(img.shape, [poly])
        free = (seal == 0).astype(np.uint8)
        _, lbl = cv2.connectedComponents(free, connectivity=4)
        reach = np.isin(lbl, np.unique(lbl[(z == 0) & (free > 0)]))
        ch = (((~reach) | moved) & (z > 0)).astype(np.uint8) * 255
        ch = cv2.morphologyEx(ch, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, l2, st, _ = cv2.connectedComponentsWithStats(ch, 8)
        if n > 1:
            a = st[1:, cv2.CC_STAT_AREA]
            keep = np.zeros(n, bool)
            keep[1:] = a >= min_share * a.max()
            ch = keep[l2].astype(np.uint8) * 255
        out |= cv2.morphologyEx(ch, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    return out


def background_only(frames, plate, polys, exclude=()):
    """The cut's background with the characters taken out: each pixel from the frames where no character covers
    it; where a character covers it for the whole cut, filled in (it stays under that character)."""
    h, w = plate.shape[:2]
    acc = np.zeros((h, w, 3), np.float64)
    cnt = np.zeros((h, w), np.float64)
    for f in frames:
        m = cv2.dilate(character_mask(f, plate, polys), np.ones((5, 5), np.uint8))
        b = m == 0
        acc[b] += f[b]
        cnt[b] += 1
    bg = (acc / np.maximum(cnt, 1)[:, :, None]).astype(np.uint8)
    hole = (cnt == 0).astype(np.uint8) * 255
    for x0, y0, x1, y1 in exclude:  # props that are never character: the cut's median shows them whole
        ys, xs = slice(int(y0 * h), int(y1 * h)), slice(int(x0 * w), int(x1 * w))
        bg[ys, xs] = plate[ys, xs]
        hole[ys, xs] = 0
    return cv2.inpaint(bg, hole, 5, cv2.INPAINT_TELEA)


def _noise(rng, h, w, scale):
    n = rng.standard_normal((h // scale + 2, w // scale + 2)).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


def paint_background(bg, seed=3):
    rng = np.random.default_rng(seed)
    h, w = bg.shape[:2]
    L = cv2.cvtColor(bg, cv2.COLOR_BGR2LAB)[:, :, 0]
    lines = (((cv2.adaptiveThreshold(L, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 10) > 0)
              & (L < 90)).astype(np.uint8) * 255)
    base = cv2.inpaint(bg, cv2.dilate(lines, np.ones((3, 3), np.uint8)), 3, cv2.INPAINT_TELEA)
    base = cv2.edgePreservingFilter(base, flags=1, sigma_s=30, sigma_r=0.22)
    # lines painted in a darker, warmer shade of the colour around them, not black ink
    shade = base.astype(np.float32) * np.array([0.50, 0.52, 0.60], np.float32)
    a = (cv2.GaussianBlur(lines, (0, 0), 0.9).astype(np.float32) / 255 * 0.85)[:, :, None]
    out = base.astype(np.float32) * (1 - a) + shade * a
    # gouache: uneven paint (low-frequency mottling), brush strokes in a few directions, a little paper tooth
    mott = _noise(rng, h, w, 48) * 0.035
    raw = rng.standard_normal((h, w)).astype(np.float32)
    pick = _noise(rng, h, w, 160)
    strokes = np.zeros((h, w), np.float32)
    for k, deg in enumerate([0, 45, 90, 135]):
        ker = np.zeros((21, 21), np.float32)
        t = np.deg2rad(deg)
        for s_ in range(-10, 11):
            ker[int(round(10 + s_ * np.sin(t))), int(round(10 + s_ * np.cos(t)))] = 1
        strokes += cv2.filter2D(raw, -1, ker / ker.sum()) * np.exp(-((pick - (k - 1.5)) ** 2) * 1.5)
    strokes = cv2.GaussianBlur(strokes, (0, 0), 1.0)
    strokes = strokes / (np.abs(strokes).max() + 1e-6) * 0.07
    tooth = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 1.2) * 0.012
    out = out * (1 + mott + strokes + tooth)[:, :, None]
    hsv = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 1] *= 0.92
    out = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    out = 128 + (out - 128) * 0.94
    # the hand's waver in ruler-straight lines; a painting does not move, so this never changes within a cut
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    dx, dy = _noise(rng, h, w, 90) * 1.3, _noise(rng, h, w, 90) * 1.3
    return cv2.remap(np.clip(out, 0, 255).astype(np.uint8), xx + dx, yy + dy, cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REFLECT)


# ---- the bright TV look (the author: "more vibrant and bright... like something Family Guy") ------------------------

def tv_grade(img, sat=1.28, gamma=0.86, neutral=0.25, clarity=0.0, mean=None):  # the author chose this ("now")
    """Bright, clean, saturated: lifts the mid-tones, strengthens colour, and takes a quarter of the overall mauve cast
    out so whites read white. mean: the colour cast to take out (default: this image's own; pass one per cut so the
    grade cannot shift between drawings when, say, a sheet of paper fills the frame)."""
    f = img.astype(np.float32)
    if mean is None:
        mean = f.reshape(-1, 3).mean(0)
    f = f * (1 - neutral + neutral * mean.mean() / np.maximum(mean, 1))[None, None, :]
    f = np.clip((f - 6) * 1.05, 0, 255)
    hsv = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * sat, 0, 255)
    hsv[:, :, 2] = 255.0 * (hsv[:, :, 2] / 255.0) ** gamma
    out = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    big = cv2.GaussianBlur(out, (0, 0), 12)  # a little local contrast, so shapes read crisp and clean
    return np.clip(out + clarity * (out - big), 0, 255).astype(np.uint8)


def clean_background(bg):
    """A TV-cartoon background: flat clean colour areas, crisp dark outlines, sharp; no paper, no brush."""
    flat = cv2.pyrMeanShiftFiltering(bg, 5, 12)
    lines = ink_mask(bg, dark_l=85, contrast=12, min_area=30)
    shade = flat.astype(np.float32) * 0.42
    a = (lines.astype(np.float32) / 255.0 * 0.9)[:, :, None]
    out = flat.astype(np.float32) * (1 - a) + shade * a
    blur = cv2.GaussianBlur(out, (0, 0), 1.2)
    out = np.clip(out + 0.6 * (out - blur), 0, 255)
    return out.astype(np.uint8)


def code_screen(plate, search, seed=0):
    """Redraw a monitor's screen in code, crisp and still: find the light-blue screen inside the search box, and lay a
    flat interface drawing (title bar, red banner, rows) over it in its own perspective."""
    h, w = plate.shape[:2]
    x0, y0, x1, y1 = int(search[0] * w), int(search[1] * h), int(search[2] * w), int(search[3] * h)
    hsv = cv2.cvtColor(plate[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    m = ((hsv[:, :, 0] > 80) & (hsv[:, :, 0] < 130) & (hsv[:, :, 1] > 35) & (hsv[:, :, 2] > 140)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return plate
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    cnt, _ = cv2.findContours((lbl == big).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = cv2.convexHull(cnt[0])
    quad = cv2.approxPolyDP(hull, 0.02 * cv2.arcLength(hull, True), True).reshape(-1, 2)
    if len(quad) != 4:
        r = cv2.minAreaRect(hull)
        quad = cv2.boxPoints(r)
    quad = quad.astype(np.float32) + np.array([x0, y0], np.float32)
    s_ = quad.sum(1); d_ = np.diff(quad, axis=1).ravel()
    tl, br, tr, bl = quad[np.argmin(s_)], quad[np.argmax(s_)], quad[np.argmin(d_)], quad[np.argmax(d_)]
    inset = 0.03
    c = (tl + tr + br + bl) / 4
    tl, tr, br, bl = [p + (c - p) * inset for p in (tl, tr, br, bl)]
    W, H = 800, 520
    ui = np.full((H, W, 3), (240, 205, 150), np.uint8)  # screen blue (BGR)
    cv2.rectangle(ui, (0, 0), (W, 46), (170, 110, 55), -1)  # title bar
    for i in range(3):
        cv2.rectangle(ui, (16 + i * 70, 14), (70 + i * 70, 32), (245, 240, 235), -1)
    cv2.rectangle(ui, (300, 70), (W - 24, 140), (70, 70, 215), -1)  # red banner
    cv2.rectangle(ui, (330, 96), (W - 60, 112), (235, 235, 250), -1)
    for i in range(6):  # list rows, left
        y = 80 + i * 66
        cv2.rectangle(ui, (24, y), (270, y + 44), (250, 248, 244), -1)
        cv2.rectangle(ui, (36, y + 16), (36 + 120 + (i * 37) % 90, y + 26), (190, 170, 150), -1)
    for i in range(4):  # detail rows, right
        y = 170 + i * 76
        cv2.rectangle(ui, (300, y), (W - 24, y + 50), (250, 248, 244), -1)
        cv2.rectangle(ui, (316, y + 20), (316 + 200 + (i * 53) % 160, y + 30), (190, 170, 150), -1)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), np.float32([tl, tr, br, bl]))
    warped = cv2.warpPerspective(ui, M, (w, h), flags=cv2.INTER_AREA)
    mask = cv2.warpPerspective(np.full((H, W), 255, np.uint8), M, (w, h))
    mask = cv2.GaussianBlur(mask, (3, 3), 0).astype(np.float32)[:, :, None] / 255.0
    return (plate.astype(np.float32) * (1 - mask) + warped.astype(np.float32) * mask).astype(np.uint8)


def toon_mask(img, plate, regions):
    """The characters to shade flat: their outline cut-out inside the zones, less any prop boxes to leave alone."""
    polys = [r["zone"] for r in regions if "zone" in r]
    m = character_mask(img, plate, polys)
    h, w = m.shape
    for r in regions:
        for x0, y0, x1, y1 in r.get("toon_exclude", []):
            m[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 0
    return m


def clean_and_ink(img, rng, boil, ink_alpha=0.9):
    """One drawing: fills cleaned, lines inked again; boil > 0 shifts this drawing's ink slightly."""
    return draw(img, None, rng, 0.0, boil, ink_alpha)


def render_layers(frames, src_fps, cuts, spec, out_fps, rng, hold_thr=5.0, fast_thr=6.0, diff_thr=14, feather=9,
                  paint=False, look="paint", toon=False, grade=True):
    """The cel way: per cut, one painted background plate that never changes (the temporal median of the cut, inked
    once, no boil), and each character region as a cel layer over it, re-drawn on its own timing:
    step 2 (twos), 3 (threes), or "adaptive" (threes, but twos while the region moves fast). A new drawing that hardly
    differs from the one on screen is not used, so holds are dead still instead of shimmering."""
    _grade = tv_grade if grade else (lambda img: img)  # --no-grade: the source's own colours
    duration = len(frames) / src_fps
    n_out = int(round(duration * out_fps))
    cut_t = [c / src_fps for c in cuts]
    h, w = frames[0].shape[:2]
    plates, plate_lab, raw_plates, steady = {}, {}, {}, {}
    for ci in range(len(cuts) - 1):
        seg = np.stack(frames[cuts[ci]:cuts[ci + 1]])
        plate = np.median(seg, 0).astype(np.uint8)
        plate_lab[ci] = cv2.cvtColor(plate, cv2.COLOR_BGR2LAB).astype(np.float32)
        raw_plates[ci] = plate
        if paint:
            polys = [r["zone"] for r in spec[ci]]
            excl = [b for r in spec[ci] for b in r.get("exclude", [])]
            bg = background_only(frames[cuts[ci]:cuts[ci + 1]:2], plate, polys, excl)
            if look == "tv":
                plates[ci] = clean_background(bg)
                for r in spec[ci]:
                    for box in r.get("screens", []):
                        plates[ci] = code_screen(plates[ci], box)
                plates[ci] = _grade(plates[ci])
            else:
                plates[ci] = paint_background(bg, seed=ci + 3)
            # one fixed character shape for the cut: character in most drawings. Per drawing, only what truly moved
            # is added, so nothing near a character flips between cel and painting from one drawing to the next.
            votes = np.mean([character_mask(f, plate, polys) > 0 for f in frames[cuts[ci]:cuts[ci + 1]:2]], 0)
            steady[ci] = cv2.morphologyEx((votes > 0.5).astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            for r in spec[ci]:  # props that are never character (a monitor, a keyboard) stay in the still background
                for x0, y0, x1, y1 in r.get("exclude", []):
                    steady[ci][int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 0
        else:
            plates[ci] = clean_and_ink(plate, rng, 0.0)
            if look == "tv":
                plates[ci] = _grade(plates[ci])
    cel_cache = {}
    palettes = {}
    if toon:  # flat two-tone shading on the characters: one palette per cut, so the tones never change mid-cut
        import toon_shade
        for ci in range(len(cuts) - 1):
            polys = [r["zone"] for r in spec[ci] if "zone" in r]
            if not polys:
                continue
            seg = frames[cuts[ci]:cuts[ci + 1]:4]
            masks = [toon_mask(f, raw_plates[ci], spec[ci]) for f in seg]
            palettes[ci] = toon_shade.build_palette(seg, masks)
            plate_mask = toon_mask(raw_plates[ci], raw_plates[ci], spec[ci])
            shaded = toon_shade.shade(raw_plates[ci], plate_mask, palettes[ci], ink_mask(raw_plates[ci]))
            if not paint:  # the still plate holds the characters' still parts: shade them there too
                plates[ci] = clean_and_ink(shaded, rng, 0.0)
                if look == "tv":
                    plates[ci] = _grade(plates[ci])

    def cel(src, ci):
        if src not in cel_cache:
            if len(cel_cache) > 12:
                cel_cache.pop(next(iter(cel_cache)))
            if paint:  # the character exactly, so no unpainted background rides along with it
                m = character_mask(frames[src], raw_plates[ci], [r["zone"] for r in spec[ci]])
                moved = (np.abs(cv2.cvtColor(frames[src], cv2.COLOR_BGR2LAB).astype(np.float32) - plate_lab[ci]).max(2)
                         > 16).astype(np.uint8) * 255
                moved = cv2.dilate(moved, np.ones((7, 7), np.uint8))
                n_, l_, st_, _ = cv2.connectedComponentsWithStats(moved, 8)  # a body moving, not text shimmering
                keep_ = np.zeros(n_, bool)
                keep_[1:] = st_[1:, cv2.CC_STAT_AREA] >= 0.0015 * h * w
                moved = keep_[l_].astype(np.uint8) * 255
                m = cv2.bitwise_or(steady[ci], cv2.bitwise_and(m, moved))
                m = cv2.dilate(m, np.ones((3, 3), np.uint8))
                m = cv2.GaussianBlur(m, (5, 5), 0).astype(np.float32) / 255.0
            else:
                lab = cv2.cvtColor(frames[src], cv2.COLOR_BGR2LAB).astype(np.float32)
                m = (np.abs(lab - plate_lab[ci]).max(2) > diff_thr).astype(np.uint8) * 255
                m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
                m = cv2.dilate(m, np.ones((7, 7), np.uint8))
                m = cv2.GaussianBlur(m, (feather * 2 + 1, feather * 2 + 1), 0).astype(np.float32) / 255.0
            base = frames[src]
            if ci in palettes:
                base = toon_shade.shade(base, toon_mask(base, raw_plates[ci], spec[ci]), palettes[ci], ink_mask(base))
            cel_cache[src] = (clean_and_ink(base, np.random.default_rng(src), 0.0 if (paint or toon) else 0.8),
                              m[:, :, None])
            if look == "tv":
                cel_cache[src] = (_grade(cel_cache[src][0]), cel_cache[src][1])
        return cel_cache[src]

    def region_motion(a, b, x0, x1):
        """(overall, local): the mean change, and the change in the busiest small patch (a mouth, a blink), so a
        talking mouth is never held while the rest of the face is still."""
        xa, xb = int(x0 * w), int(x1 * w)
        da = cv2.resize(frames[a][:, xa:xb], None, fx=0.25, fy=0.25).astype(np.float32)
        db = cv2.resize(frames[b][:, xa:xb], None, fx=0.25, fy=0.25).astype(np.float32)
        d = np.abs(da - db).mean(2)
        blocks = cv2.resize(d, (max(1, d.shape[1] // 8), max(1, d.shape[0] // 8)), interpolation=cv2.INTER_AREA)
        return float(d.mean()), float(blocks.max())

    state = {}  # (cut, region) -> [shown_src, next_change_k]
    log = []
    for k in range(n_out):
        t = k / out_fps
        ci = max(i for i in range(len(cut_t) - 1) if cut_t[i] <= t + 1e-6)
        out = plates[ci].astype(np.float32)
        for ri, r in enumerate(spec[ci] if ci < len(spec) else [{"x0": 0.0, "x1": 1.0, "step": 2}]):
            key = (ci, ri)
            look = 2 if r["step"] == 2 else 3  # take each drawing from the middle of the frames it will be held for,
            src_now = min(cuts[ci + 1] - 1, max(cuts[ci], int(round((t + (look - 1) / 2 / out_fps) * src_fps))))  # so
            # a held mouth is never behind the voice
            if key not in state:
                state[key] = [src_now, k]
            shown, due = state[key]
            if k >= due:
                motion, local = region_motion(shown, src_now, r["x0"], r["x1"])
                if local >= hold_thr:
                    shown = src_now  # a new drawing
                step = r["step"]
                if step == "adaptive":
                    step = 2 if motion >= fast_thr else 3
                state[key] = [shown, k + int(step)]
                log.append((k, ri, shown, round(local, 2), step))
            img, m = cel(shown, ci)
            xa, xb = int(r["x0"] * w), int(r["x1"] * w)
            mm = np.zeros((h, w, 1), np.float32)
            mm[:, xa:xb] = m[:, xa:xb]
            out = out * (1 - mm) + img.astype(np.float32) * mm
        yield np.clip(out, 0, 255).astype(np.uint8), ci, log


def colour_match(src_samples, drawn_samples, pix="yuv420p"):
    """Per-channel gains that bring drawings back to the source's own colour: what the re-inking (thicker dark lines)
    and the one final encode take away, measured on sample drawings sent through that same encode and decoded."""
    import tempfile
    h, w = drawn_samples[0].shape[:2]
    tmp = tempfile.mktemp(suffix=".mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "14", *SWS, "-pix_fmt", pix, tmp],
                           stdin=subprocess.PIPE)
    for f in drawn_samples:
        enc.stdin.write(np.ascontiguousarray(f).tobytes())
    enc.stdin.close()
    enc.wait()
    dec = subprocess.run(["ffmpeg", "-v", "error", "-i", tmp, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    os.remove(tmp)
    back = np.frombuffer(dec, np.uint8).reshape(-1, h, w, 3)
    want = np.mean([f.reshape(-1, 3).astype(np.float64).mean(0) for f in src_samples], 0)
    got = np.mean([f.reshape(-1, 3).astype(np.float64).mean(0) for f in back], 0)
    return np.clip(want / np.maximum(got, 1), 0.9, 1.1).astype(np.float32)


def render_full(frames, src_fps, cuts, out_fps, rng, gate_thr=8.0, grade=True, pix="yuv420p"):
    """Whole-frame redraw on strict twos (the --full mode), for takes where no clean still background can be had: the
    camera moves, or a character stays in one place the whole cut, so a median plate would mix his poses into the wall
    (take 1, Gary's cut: wall colour showed through his face). Each drawing is the source frame cleaned, inked and
    graded (one grade per cut). Where the source has hardly changed since what is on screen, the drawing on screen is
    kept, so still areas stay dead still instead of shimmering from one drawing to the next."""
    n_out = int(round(len(frames) / src_fps * out_fps))
    cut_t = [c / src_fps for c in cuts]
    cut_mean, cut_gain, shown, ref, cur = {}, {}, None, None, None
    lab = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
    for k in range(n_out):
        t = k / out_fps
        ci = max(i for i in range(len(cut_t) - 1) if cut_t[i] <= t + 1e-6)
        k0 = int(np.ceil(cut_t[ci] * out_fps - 1e-6))  # the cut's first output frame: every cut starts a new drawing
        kd = k0 + ((k - k0) // 2) * 2
        if kd != cur:
            src = min(cuts[ci + 1] - 1, max(cuts[ci], int(round((kd + 0.5) / out_fps * src_fps))))  # middle of the hold
            if ci not in cut_mean:
                cut_mean[ci] = np.mean([f.reshape(-1, 3).astype(np.float32).mean(0)
                                        for f in frames[cuts[ci]:cuts[ci + 1]:3]], 0)
            img = clean_and_ink(frames[src], rng, 0.0)
            if grade:  # off: the generated colours kept (the author on take 2, 1 Dec: "I prefer the original color")
                img = tv_grade(img, mean=cut_mean[ci])
                img = img.astype(np.float32)
            else:  # and matched back to them, cut by cut (see colour_match)
                if ci not in cut_gain:
                    samp = frames[cuts[ci]:cuts[ci + 1]][::max(1, (cuts[ci + 1] - cuts[ci]) // 4)][:4]
                    cut_gain[ci] = colour_match(samp, [clean_and_ink(f, np.random.default_rng(0), 0.0) for f in samp],
                                                pix)
                img = np.clip(img.astype(np.float32) * cut_gain[ci][None, None, :], 0, 255)
            L = lab(frames[src])
            if kd == k0 or shown is None:
                shown, ref = img, L
            else:
                m = (np.abs(L - ref).max(2) > gate_thr).astype(np.uint8) * 255
                m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))  # not compression speckle
                m = cv2.dilate(m, np.ones((7, 7), np.uint8))
                a = (cv2.GaussianBlur(m, (9, 9), 0).astype(np.float32) / 255.0)[:, :, None]
                shown = shown * (1 - a) + img * a
                ref = ref * (1 - a) + L * a
            cur = kd
        yield np.clip(shown, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--stills", default=None)
    ap.add_argument("--quant", type=float, default=0.0)
    ap.add_argument("--flatten", default="light", choices=["light", "meanshift"])
    ap.add_argument("--boil", type=float, default=0.8)
    ap.add_argument("--fps", type=float, default=24.0)
    ap.add_argument("--step", type=int, default=2)
    ap.add_argument("--paint-bg", action="store_true", help="paint the backgrounds (needs a zone per region)")
    ap.add_argument("--toon", action="store_true", help="flat two-tone shading on the characters (needs zones)")
    ap.add_argument("--twos", action="store_true", help="every image held exactly two frames: 12 a second, no longer holds")
    ap.add_argument("--look", default="paint", choices=["paint", "tv"], help="background style with --paint-bg")
    ap.add_argument("--layers", default=None, help="JSON: per cut, a list of regions {x0, x1, step: 2|3|adaptive}")
    ap.add_argument("--full", action="store_true", help="whole-frame redraw on strict twos, tv look, no still plate")
    ap.add_argument("--no-grade", action="store_true", help="keep the source colours: no tv grade, each cut matched back to the source")
    ap.add_argument("--pix-fmt", default="yuv420p", help="yuv444p for an in-between file (no colour shift)")
    a = ap.parse_args()

    cap = cv2.VideoCapture(a.inp)
    src_fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cuts = find_cuts(frames) + [len(frames)]
    print("source", len(frames), "frames at", src_fps, "cuts at", cuts[:-1], file=sys.stderr)
    palettes = [palette_for(frames[cuts[i]:cuts[i + 1]]) for i in range(len(cuts) - 1)]
    rng = np.random.default_rng(11)

    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for ci in range(len(cuts) - 1):
            mid = (cuts[ci] + cuts[ci + 1]) // 2
            after = draw(frames[mid], palettes[ci], rng, a.quant, a.boil, flatten=a.flatten)
            cv2.imwrite(os.path.join(a.stills, f"cut{ci + 1}_before.png"), frames[mid])
            cv2.imwrite(os.path.join(a.stills, f"cut{ci + 1}_after.png"), after)
        return

    duration = len(frames) / src_fps
    n_out = int(round(duration * a.fps))
    if a.full:
        tmp = a.out + ".video.mp4"
        h, w = frames[0].shape[:2]
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                                "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                                *SWS, "-pix_fmt", a.pix_fmt, tmp], stdin=subprocess.PIPE)
        for img in render_full(frames, src_fps, cuts, a.fps, rng, grade=not a.no_grade, pix=a.pix_fmt):
            enc.stdin.write(img.tobytes())
        enc.stdin.close()
        enc.wait()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", a.inp, "-map", "0:v", "-map", "1:a", "-c:v",
                        "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", a.out], check=True)
        os.remove(tmp)
        print("wrote", a.out, file=sys.stderr)
        return
    if a.layers:
        import json
        spec = json.loads(open(a.layers).read() if os.path.exists(a.layers) else a.layers)
        tmp = a.out + ".video.mp4"
        h, w = frames[0].shape[:2]
        first_pix = "yuv444p" if a.no_grade else a.pix_fmt  # no-grade: matched afterwards, so keep full colour first
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                                "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                                *SWS, "-pix_fmt", first_pix, tmp], stdin=subprocess.PIPE)
        log = []
        if a.twos:
            for cut in spec:
                for r in cut:
                    r["step"] = 2
        for img, ci, log in render_layers(frames, src_fps, cuts, spec, a.fps, rng, paint=a.paint_bg, look=a.look,
                                          toon=a.toon, hold_thr=0.0 if a.twos else 5.0, grade=not a.no_grade):
            enc.stdin.write(img.tobytes())
        enc.stdin.close()
        enc.wait()
        if a.no_grade:  # each cut's colour matched back to the source (what clean-up, ink and the encode take away)
            cut_t = [c / src_fps for c in cuts]
            ci_of = lambda k: max(i for i in range(len(cut_t) - 1) if cut_t[i] <= k / a.fps + 1e-6)
            cap2 = cv2.VideoCapture(tmp)
            outs, k = [], 0
            while True:
                ok, f = cap2.read()
                if not ok:
                    break
                outs.append((ci_of(k), cv2.resize(f, (w // 2, h // 2), interpolation=cv2.INTER_AREA)))
                k += 1
            gains = {}
            for ci in range(len(cuts) - 1):
                ks = [i for i, (c, _) in enumerate(outs) if c == ci]
                if not ks:
                    continue
                pick = ks[::max(1, len(ks) // 4)][:4]
                src = [cv2.resize(frames[min(len(frames) - 1, int(round(i / a.fps * src_fps)))], (w // 2, h // 2),
                                  interpolation=cv2.INTER_AREA) for i in pick]
                gains[ci] = colour_match(src, [outs[i][1] for i in pick], a.pix_fmt)
            print("colour gains per cut (B, G, R):", {c: [round(float(x), 3) for x in g] for c, g in gains.items()},
                  file=sys.stderr)
            tmp2 = a.out + ".matched.mp4"
            enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s",
                                    f"{w}x{h}", "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", "14",
                                    "-preset", "slow", *SWS, "-pix_fmt", a.pix_fmt, tmp2], stdin=subprocess.PIPE)
            cap2 = cv2.VideoCapture(tmp)
            k = 0
            while True:
                ok, f = cap2.read()
                if not ok:
                    break
                g = gains.get(ci_of(k), np.ones(3, np.float32))
                enc.stdin.write(np.clip(f.astype(np.float32) * g[None, None, :], 0, 255).astype(np.uint8).tobytes())
                k += 1
            enc.stdin.close()
            enc.wait()
            os.replace(tmp2, tmp)
        with open(a.out + ".timing.txt", "w") as f:
            for row in log:
                f.write("frame %d region %d drawing %d local-change %.2f step %s\n" % row)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", a.inp, "-map", "0:v", "-map", "1:a", "-c:v",
                        "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", a.out], check=True)
        os.remove(tmp)
        print("wrote", a.out, file=sys.stderr)
        return
    cut_times = [c / src_fps for c in cuts]
    tmp = a.out + ".video.mp4"
    h, w = frames[0].shape[:2]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                            *SWS, "-pix_fmt", a.pix_fmt, tmp], stdin=subprocess.PIPE)
    cache = {}
    for k in range(n_out):
        t = k / a.fps
        ci = max(i for i in range(len(cut_times) - 1) if cut_times[i] <= t + 1e-6)
        k0 = int(np.ceil(cut_times[ci] * a.fps - 1e-6))  # first output frame of this cut
        kd = k0 + ((k - k0) // a.step) * a.step  # the drawing this frame holds
        src = min(len(frames) - 1, max(cuts[ci], int(round(kd / a.fps * src_fps))))
        if src not in cache:
            cache.clear()
            cache[src] = draw(frames[src], palettes[ci], rng, a.quant, a.boil, flatten=a.flatten)
        enc.stdin.write(cache[src].tobytes())
    enc.stdin.close()
    enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", a.inp, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", a.out], check=True)
    os.remove(tmp)
    print("wrote", a.out, n_out, "frames at", a.fps, file=sys.stderr)


if __name__ == "__main__":
    main()
