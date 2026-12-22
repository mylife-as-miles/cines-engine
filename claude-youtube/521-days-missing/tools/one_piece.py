"""one_piece.py: a caged lamp moves as one thing when the camera goes past it.

    python tools/one_piece.py stage/camera [...]

The depth picture knows every bar of a cage and every slit between bar and glass. A slit shows the view behind, a bar stands a finger
before the glass, so in a moving shot the slits tore open and the bars broke into dashes. scenes/depth.py writes down where such lamps
stand ("pieces" in <camera>.depth.json); there the slits are closed and the bars are laid onto the glass. Done once per depth picture.
"backdrop": metres in the same file: all that is farther away is one far picture (a planet before the stars: its rim does not fray).
"""
import json, sys
from pathlib import Path

import cv2, numpy as np

ROOT = Path(__file__).resolve().parents[1]


def one_piece(w, box, slit=0.10, bar=0.075):
    """w: 1 / distance. slit, bar: how wide a slit is closed and how thick a bar is taken away, in shares of the lamp's width."""
    h, W = w.shape; x0, y0, x1, y1, z = box; bw = (x1 - x0) * W; pad = int(bw * .12) + 4
    X0, X1, Y0, Y1 = max(0, int(x0 * W) - pad), min(W, int(x1 * W) + pad), max(0, int(y0 * h) - pad), min(h, int(y1 * h) + pad)
    if X1 - X0 < 12 or Y1 - Y0 < 12: return w
    c = w[Y0:Y1, X0:X1].copy(); far = 1 / (z + .32); mine = (c > far) & (c < 1 / max(z - .45, .05))
    n = max(3, int(bw * slit)); rows = np.zeros((1, n), np.uint8) + 1
    full = cv2.morphologyEx(mine.astype(np.uint8), cv2.MORPH_CLOSE, rows, borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0
    full &= (c <= 1 / max(z - .45, .05))                                           # what stands before the lamp stays before it
    k = max(3, int(bw * bar)) | 1; e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)); big = 1e3
    low = cv2.erode(np.where(mine, c, big), e, borderType=cv2.BORDER_CONSTANT, borderValue=big)
    low = cv2.dilate(np.where(full & (low < big), low, 0), e)
    low = np.where(full, low, 0); m = (low > 0).astype(np.float32); s = max(1.5, bw * .02)
    soft = cv2.GaussianBlur(low.astype(np.float32), (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-3)
    w = w.copy(); w[Y0:Y1, X0:X1] = np.where(m > 0, soft, c)
    return w


if __name__ == "__main__":
    for name in sys.argv[1:]:
        stage, cam = name.split("/"); d = ROOT / "out/stages" / stage; f, j, mark = d / f"{cam}.depth.npz", d / f"{cam}.depth.json", d / f".{cam}.one_piece"
        if not f.exists() or not j.exists(): continue
        o = json.loads(j.read_text()); b, back = o.get("pieces") or [], o.get("backdrop")
        for g in d.glob(f"{cam}.back*.depth.npz") if back else []:
            m = d / f".{g.name[:-10]}.one_piece"
            if m.exists() and m.stat().st_mtime >= g.stat().st_mtime: continue
            w = np.load(g)["w"]; far = (w > 1e-6) & (w < 1 / back);              # 0: nothing was rendered there, that stays
            w[far] = 1 / (2 * back); tmp = d / f".{g.name[:-10]}.tmp.npz"; np.savez_compressed(tmp, w=w); tmp.replace(g); m.touch()
        if not (b or back) or (mark.exists() and mark.stat().st_mtime >= f.stat().st_mtime): continue
        w = np.load(f)["w"]; t = w.dtype; v = w.astype(np.float32)
        for q in b: v = one_piece(v, q)
        if back: v[(v > 1e-6) & (v < 1 / back)] = 1 / (2 * back)
        tmp = d / f".{cam}.tmp.npz"; np.savez_compressed(tmp, w=v.astype(t)); tmp.replace(f); mark.touch(); print("one piece each:", name, len(b), "lamps,", int((np.abs(v - w) > 1e-4).sum()), "samples")
