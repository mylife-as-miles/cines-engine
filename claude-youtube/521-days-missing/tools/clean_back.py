"""The second renders of a camera move (scenes/depth.py --moves) start just behind a near thing. What of that thing reaches
further back (the far side of a head, a sleeve) still stands in them, cut open; tools/dolly.py leaves it out, but its soft outline
lies on the wall beside it and would stay there as a thin line when the camera moves. Here that outline is painted over with
the wall next to it.

    python tools/clean_back.py stage/camera [...]        (once for each second render; a new one is cleaned again; "again" starts from the raw one)
"""
import json, sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import dolly as D

ROOT = Path(__file__).resolve().parents[1]; WIDE = 5            # pixels of outline that are painted over


def left_over(z, zz, o):
    """True where the second render shows something that stands only partly behind its start (tools/dolly.py back() leaves it out)."""
    H, K = zz.shape; x0, y0, x1, y1 = (int(round(v * n)) for v, n in zip(o["box"], (K, H, K, H))); q = np.s_[y0:y1, x0:x1]
    w, W = D.inv(zz[q]), D.inv(z[q]); ok = zz[q] > o["start"]; h, k = w.shape; joined = lambda a, b: np.abs(a - b) <= .012 * np.maximum(a, b)
    g = np.zeros((2 * h - 1, 2 * k - 1), np.uint8); g[::2, ::2] = ok
    g[::2, 1::2] = ok[:, 1:] & ok[:, :-1] & joined(w[:, 1:], w[:, :-1]); g[1::2, ::2] = ok[1:] & ok[:-1] & joined(w[1:], w[:-1])
    n, lab = cv2.connectedComponents(g, connectivity=4); lab = lab[::2, ::2]
    same = ok & (np.abs(w - W) <= np.maximum(.015 * W, 2e-6)); keep = np.bincount(lab[same], minlength=n) >= 40; keep[0] = False
    out = np.zeros(zz.shape, bool); out[q] = ~keep[lab] & (zz[q] > 0); return out


for name in [a for a in sys.argv[1:] if a != "again"]:
    stage, cam = name.split("/"); d = ROOT / f"out/stages/{stage}"; f = d / f"{cam}.back.json"
    if not f.exists(): print("no second render:", name); continue
    z = D.depth(d, cam)
    for o in json.loads(f.read_text())["strips"]:
        if o.get("hide"): continue
        pic = d / f"{cam}.back{o['n']}.png"; mark = d / f".{cam}.back{o['n']}.cleaned"; keep = d / f".{cam}.back{o['n']}.raw.png"
        if "again" not in sys.argv and mark.exists() and mark.stat().st_mtime >= pic.stat().st_mtime: print("clean already:", pic.name); continue
        raw = keep if keep.exists() and "again" in sys.argv else pic; im = cv2.imread(str(raw)); h, w = im.shape[:2]; bad = left_over(z, D.depth(d, f"{cam}.back{o['n']}"), o)
        n = D.SS; bad = bad[:h * n, :w * n].reshape(h, n, w, n).max((1, 3)).astype(np.uint8)       # one sample of a hair is enough
        bad = cv2.morphologyEx(cv2.dilate(bad, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        reach = cv2.dilate(bad, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * WIDE + 1,) * 2)) > 0; ring = reach & (bad == 0)
        if not ring.any(): print("nothing to clean:", pic.name); mark.touch(); continue
        _, lab = cv2.distanceTransformWithLabels(reach.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        free = ~reach; key = np.zeros(int(lab.max()) + 1, np.int64); key[lab[free]] = np.flatnonzero(free)
        soft = cv2.GaussianBlur(im.astype(np.float32) * free[..., None], (0, 0), 1.6) / np.maximum(cv2.GaussianBlur(free.astype(np.float32), (0, 0), 1.6), 1e-3)[..., None]
        fill = soft.reshape(-1, 3)[key[lab]]; keep.write_bytes(raw.read_bytes())
        out = np.where(reach[..., None], fill, im); out = np.where(reach[..., None], cv2.GaussianBlur(out.astype(np.float32), (0, 0), 1.0), im)
        cv2.imwrite(str(pic), np.clip(out + .5, 0, 255).astype(np.uint8)); mark.touch(); print("cleaned", pic.name, int(ring.sum()), "pixels")
