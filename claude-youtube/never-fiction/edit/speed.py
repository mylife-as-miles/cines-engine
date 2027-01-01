#!/usr/bin/env python3
"""How fast the picture moves, in pixels a second at 1920 wide: the number that says whether a shot reads as filmed or as a still.

    <gfx python> edit/speed.py FILM.mp4 [--from 0.01] [--to 0.07] [--as-planned] [--cuts]      a finished film, shot by shot (--cuts: any film, it finds the cuts itself)
    <gfx python> edit/speed.py --ours [--only 0.01a,0.05b]                                      our moves, before anything is rendered: every still that has its depth
    <gfx python> edit/speed.py --over PICTURE CAM [PICTURE CAM ...]                             the same for every move of the film over these pictures: reckoned from their
                                                                                                depth, so it also answers for shots whose own picture is not there yet

Measured with optical flow between pictures half a second apart, at 480 wide, where there is something to see (bare dark walls tell nothing),
outside the captions. One shot: the median over the picture and over its length. A film: the median of its shots, and the middle half of them.

The last film, "521 Days Missing", is not on this machine. Its typical move is known from its own files: 6 % closer and 3 degrees round the subject
(the medians of its design/edit/moves.json) in 3.25 seconds (the median length of its 115 shots). --ours and --over run exactly that over our
pictures as well. So the number to reach is measured on our pictures with 521's settings, not on the 521 film itself.
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cv2  # noqa: E402
import numpy as np  # noqa: E402

import cut as C  # noqa: E402
import moves as M  # noqa: E402

FPS, W, H, GAP = C.FPS, 480, 270, 12
LAST = dict(zoom=6.0, x=0.0, y=0.0, arc=3.0, exact=True)
LAST_SECONDS = 3.25
SEEN = 3e-5                                                            # about one step of grey from point to point, both ways
WORDS = (0.0, 0.62, 1.0, 1.0)                                         # where the words of a real voice and their wave stand (left, top, right, bottom)


def flow(a, b, gap, hide=None):
    """Two grey pictures (480x270), gap frames apart -> pixels a second at 1920 wide, or None where there is nothing to hold on to."""
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(0); d.setVariationalRefinementIterations(8)
    f = d.calc(a, b, None); back = d.calc(b, a, None)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    there = np.dstack([cv2.remap(back[..., i], x + f[..., 0], y + f[..., 1], cv2.INTER_LINEAR) for i in (0, 1)])
    g = cv2.GaussianBlur(a, (0, 0), 1.0); seen = cv2.cornerMinEigenVal(g, 7) > SEEN
    ok = seen & (np.abs(f + there).max(2) < .35)                     # there and back again: the same place
    ok[:4] = ok[-4:] = False; ok[:, :4] = ok[:, -4:] = False
    if hide: ok[int(hide[1] * H):int(hide[3] * H), int(hide[0] * W):int(hide[2] * W)] = False
    if ok.sum() < .01 * ok.size: return None
    return float(np.median(np.hypot(f[..., 0], f[..., 1])[ok])) * (1920 / W) / (gap / FPS)


def grey(rgb): return cv2.cvtColor(cv2.resize(rgb, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)


def shot(frame, n, hide=None, parts=4):
    """frame(i) -> RGB for i in 0..n-1. The speed of one shot."""
    gap = min(GAP, n - 1)
    if gap < 3: return None
    at = sorted({int(round(v)) for v in np.linspace(0, n - 1 - gap, parts)})
    v = [flow(grey(frame(i)), grey(frame(i + gap)), gap, hide) for i in at]; v = [q for q in v if q is not None]
    return float(np.median(v)) if v else None


def said(name, v):
    v = sorted(q for q in v if q is not None)
    if v: print(f"{name}: {np.median(v):.1f} px/s (the middle half of {len(v)} shots: {v[len(v) // 4]:.1f} to {v[(3 * len(v)) // 4]:.1f})")
    return float(np.median(v)) if v else None


def pictures(only=None):
    """Every still of today's cut that has its depth: shot number, the shot, what the table says."""
    cut = C.load(os.path.join(HERE, "cut.json")); hand = M.settings()
    return cut, [(k, s, M.of(hand, s)) for k, s in enumerate(cut["shots"]) if s["picture"].get("depth") and s["place"] != "photo" and (not only or s["id"] in only)]


def ours(only=None, size=(960, 540)):
    """Our moves against 521's, on the same pictures."""
    import film as F
    cut, take = pictures(only); mine, last = [], []
    for k, s, how in take:
        sp = M.spec(cut["shots"], k); frame, _, note = F.still(s, sp, size, how); a = shot(frame, s["frames"])
        n = round(LAST_SECONDS * FPS); u = dict(LAST, n=n, at=0, soft_start=True, soft_end=True); u["arc"] *= np.sign(sp["arc"]) or 1
        frame, _, _ = F.still({**s, "frames": n}, u, size, {q: v for q, v in how.items() if q not in ("arc", "push")}); b = shot(frame, n)
        mine.append(a); last.append(b); show = lambda v: "   -" if v is None else f"{v:4.1f}"
        print(f"{s['id']:7s} {s['place']}/{s['cam']}: ours {show(a)}, 521's move {show(b)} px/s{'   ' + note if note else ''}", flush=True)
    a, b = said("ours", mine), said("521's settings on our pictures", last)
    if a and b: print(f"ours is {a / b:.0%} of it ({'within' if .8 <= a / b <= 1.2 else 'NOT within'} 20 %)")


def reckoned(m, z, lens, seen, size):
    """The same number without making a picture: where the places that one can see go, from their depth."""
    move, zoom, kept = M.rig(m, z, lens, size); q, _ = M.stand(z, lens, move); q.zoom = zoom; n = m["n"]; gap = min(GAP, n - 1); u = M.curve(n)
    y, x = np.nonzero(seen); d = cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST)[y, x]; d = np.where(d > 0, d, 1e5); xy = np.stack([(x + .5) * q.w / W, (y + .5) * q.h / H], 1); v = []
    for i in sorted({int(round(t)) for t in np.linspace(0, n - 1 - gap, 4)}):
        a, b = q.points(u[i], xy, d), q.points(u[i + gap], xy, d); ok = (a > 0).all(1) & (b > 0).all(1) & (a < (q.w, q.h)).all(1) & (b < (q.w, q.h)).all(1)
        v.append(np.median(np.hypot(*(b - a)[ok].T)) * 1920 / q.w / (gap / FPS))
    return float(np.median(v)), kept


def over(pairs, planned=False):
    """Every move of the film that is not a finished clip's own business, over each of these pictures, against 521's typical move over the same picture."""
    import depth as D
    import film as F
    cut = C.load(C.P("out/edit/cut_planned.json") if planned else os.path.join(HERE, "cut.json")); S = cut["shots"]; hand = M.settings()
    take = [k for k, s in enumerate(S) if s["place"] not in ("photo", "evidence_table", "real") and any(w in (s["move"] or "") for w in ("push", "pull", "drift", "track", "slide", "rise"))]
    all_ = {k: [] for k in take}
    for pic, cam in pairs:
        z, lens = D.load(D.find(os.path.abspath(pic), cam), (960, 540)); a = grey(F.see(os.path.abspath(pic), (960, 540))); seen = cv2.cornerMinEigenVal(cv2.GaussianBlur(a, (0, 0), 1.0), 7) > SEEN
        last = np.mean([reckoned({**LAST, "arc": w * LAST["arc"], "n": round(LAST_SECONDS * FPS)}, z, lens, seen, (960, 540))[0] for w in (1, -1)]); mine = []
        for k in take:
            v, kept = reckoned({**M.spec(S, k, hand), "n": S[k]["frames"]} if not S[k].get("goes_on") and not (k + 1 < len(S) and S[k + 1].get("goes_on")) else M.spec(S, k, hand), z, lens, seen, (960, 540)); mine.append(v); all_[k].append(v / last)
        print(f"{os.path.basename(pic)} ({lens['lens_mm']:.0f} mm): 521's move {last:.1f} px/s, ours {np.median(mine):.1f} ({np.median(mine) / last:.0%}), the middle half {np.percentile(mine, 25):.1f} to {np.percentile(mine, 75):.1f}", flush=True)
    share = {k: float(np.mean(v)) for k, v in all_.items()}
    for kind in ("push", "pull", "drift", "track", "slide", "rise"):
        v = [q for k, q in share.items() if kind in S[k]["move"]]
        if v: print(f"   {kind:6s} {len(v):3d} shots, {np.median(v):4.0%} of 521's speed ({min(v):.0%} to {max(v):.0%})")
    low = sorted(share, key=share.get); print("   slowest: " + ", ".join(f"{S[k]['id']} {share[k]:.0%}" for k in low[:6]) + "   fastest: " + ", ".join(f"{S[k]['id']} {share[k]:.0%}" for k in low[-6:]))
    a = float(np.median(list(share.values()))); print(f"all {len(take)} moves together: {a:.0%} of 521's speed ({'within' if .8 <= a <= 1.2 else 'NOT within'} 20 %)")


def film(f, a, b, planned, cuts):
    from check import grab
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.strip().strip(","))
    r = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.strip().strip(",").split("/")]
    raw = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", f, "-vf", f"fps={FPS},scale={W}:{H}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    P_ = np.frombuffer(raw.stdout.read(), np.uint8); P_ = P_[:len(P_) // (W * H) * W * H].reshape(-1, H, W)
    if cuts:
        small = P_[:, ::6, ::6].astype(np.int16); d = np.abs(np.diff(small, axis=0)).mean((1, 2)); rest = np.array([np.median(d[max(0, i - 8):i + 9]) for i in range(len(d))])
        at = [0] + [int(i) + 1 for i in np.nonzero((d > 6) & (d > 4 * rest + 2))[0]] + [len(P_)]; S = [(f"{i / FPS:7.2f} s", i, j, None) for i, j in zip(at, at[1:]) if j - i >= 16]
    else:
        import film as F
        cut = C.load(C.P("out/edit/cut_planned.json") if planned else os.path.join(HERE, "cut.json")); take = F.shots_of(cut, a, b); t = cut["shots"][take[0]]["start"]
        S = [(cut["shots"][k]["id"], cut["shots"][k]["start"] - t, cut["shots"][k]["end"] - t, WORDS if cut["shots"][k].get("captions") else None) for k in take]
    v = []
    for name, i, j, hide in S:
        g = min(GAP, j - i - 1); q = [flow(P_[x], P_[x + g], g, hide) for x in sorted({int(round(y)) for y in np.linspace(i, j - 1 - g, 5)})] if g >= 3 and j <= len(P_) else []
        q = [x for x in q if x is not None]; v.append(float(np.median(q)) if q else None); print(f"{name:8s} {(j - i) / FPS:5.2f} s  {'   -' if v[-1] is None else '%4.1f' % v[-1]} px/s")
    said(os.path.basename(f), v)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film", nargs="?"); p.add_argument("--from", dest="a"); p.add_argument("--to", dest="b"); p.add_argument("--only")
    for k in ("as-planned", "cuts", "ours"): p.add_argument("--" + k, action="store_true")
    p.add_argument("--over", nargs="+", metavar="PICTURE CAM")
    p = p.parse_args(); only = set(p.only.split(",")) if p.only else None
    if p.film: film(p.film, p.a, p.b, p.as_planned, p.cuts)
    elif p.over: over(list(zip(p.over[::2], p.over[1::2])), p.as_planned)
    elif p.ours: ours(only)
    else: raise SystemExit(__doc__)
