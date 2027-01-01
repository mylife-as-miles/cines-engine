#!/usr/bin/env python3
"""Looks at a finished cut before anybody else does.

    <gfx python> edit/check.py FILM.mp4 [--from 0.01 --to 0.07] [--as-planned] [--spare] [--without 0.06] [--lead-in 1] [--no-sheet]

Give it the same --from, --to, --as-planned, --spare and --without that film.py had. It says what is wrong and ends with "ALL GOOD" or the number of faults.
Faults      a wrong length, size, frame rate, colour tag or number of frames; times that do not run on evenly; decode errors; black or frozen
            frames; a cut that is not where the list has it; a shot with a mean luma under 30 or over 120 (clip_check.py; real footage is only reported, it is never changed); the border of a picture in the
            frame; a voice line that is cut short, runs into the next one or is not where it should be; loudness other than -14 LUFS, a true
            peak above -1.5 dBTP; music in a silence; grain that beats because the encoder starves it (clip_check.py, full size only).
To look at  a jump inside a shot (a light that goes out is one); sound that is not there yet; everything in out/film/missing.txt.
The first, middle and last frame of every shot go to <film>_sheet_1.jpg, _2.jpg ... beside the film, two shots to a row, in the order of the cut;
<film>_sheets.txt says which row holds which shot. Nothing is written on the pictures.
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cv2  # noqa: E402
import numpy as np  # noqa: E402
import clip_check  # noqa: E402

FPS = 24
LUMA = np.array([.2126, .7152, .0722], np.float32)
P = lambda *a: os.path.join(ROOT, *a)
DB = lambda x: 10 * np.log10(np.maximum(x, 1e-12))


def grab(f, k, size):
    """Picture k of a film (0 is the first) as RGB. Seeking goes to half a picture before it: a time on the picture or just after it gives the next one."""
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{max((k - .5) / FPS, 0):.4f}", "-i", f, "-frames:v", "1", "-vf", f"scale={size[0]}:{size[1]}:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(size[1], size[0], 3) if len(r.stdout) == size[0] * size[1] * 3 else np.zeros((size[1], size[0], 3), np.uint8)


def sheet(rows, out, gap=6):
    """Rows of pictures on one grey sheet. Nothing is written on it: the order is the cut's."""
    h, w = rows[0][0].shape[:2]; n = max(map(len, rows))
    a = np.full((len(rows) * (h + gap) + gap, n * (w + gap) + gap, 3), 96, np.uint8)
    for y, r in enumerate(rows):
        for x, p in enumerate(r): a[gap + y * (h + gap):][:h, gap + x * (w + gap):][:, :w] = p
    cv2.imwrite(out, a[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90] if out.endswith("jpg") else [])


def border(a):
    """A straight line along a whole side of the picture, up to 2 % in: what the edge of a picture in the frame looks like. a: float luma, full size."""
    h, w = a.shape; found = []
    for name, b in (("left", a.T), ("right", a[:, ::-1].T), ("top", a), ("bottom", a[::-1])):
        n = max(8, len(b) // 50); d = np.diff(cv2.blur(b[:n * 3], (9, 1)), axis=0)          # from row to row, grain averaged along the side
        one_way = np.abs(np.sign(d) * (np.abs(d) > 2.5)).mean(1) * np.abs(np.sign(d).mean(1)); step = np.abs(d.mean(1)); k = int(np.argmax(step[:n]))
        if step[k] > 6 and one_way[k] > .8 and step[k] > 5 * np.median(step): found.append(f"{name} ({k + 1} px in)")
    return found


def watch(film, w, h):
    """Every frame once: mean luma, and how much changed since the frame before. Pictures are thinned, not averaged, so the grain still counts."""
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", film, "-an", "-vf", f"scale={w}:{h}:flags=neighbor:in_color_matrix=bt709:in_range=tv:out_range=pc,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    luma, moved, last = [], [], None
    while True:
        b = ff.stdout.read(w * h)
        if len(b) < w * h: break
        a = np.frombuffer(b, np.uint8).reshape(h, w).astype(np.float32); luma.append(float(a.mean())); moved.append(0.0 if last is None else float(np.abs(a - last).mean())); last = a
    err = ff.stderr.read().decode(errors="replace").strip(); ff.wait()
    return np.array(luma), np.array(moved), err


def pictures(film, info, cut, take, bad, see):
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if not v: bad("there is no picture"); return None
    shots = [cut["shots"][k] for k in take]; f0, n = shots[0]["start"], shots[-1]["end"] - shots[0]["start"]
    W, H = v["width"], v["height"]
    if abs(W / H - 16 / 9) > .01: bad(f"the picture is {W}x{H}, not 16:9")
    if W < 1920: see(f"a test: {W}x{H}")
    if v["r_frame_rate"] != f"{FPS}/1": bad(f"{v['r_frame_rate']} pictures a second instead of {FPS}")
    if v["codec_name"] != "h264" or v.get("pix_fmt") != "yuv420p": bad(f"{v['codec_name']} {v.get('pix_fmt')} instead of h264 yuv420p")
    tags = [v.get(k) for k in ("color_primaries", "color_transfer", "color_space", "color_range")]
    if tags != ["bt709"] * 3 + ["tv"]: bad(f"colour tags {tags} instead of bt709, tv")
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", film], capture_output=True, text=True).stdout
    t = np.sort(np.array([float(x.strip(",")) for x in r.split() if x.strip(",")]))
    if len(t) > 1 and np.abs(np.diff(t) - 1 / FPS).max() > .002: bad(f"the pictures do not come evenly: a gap of {np.diff(t).max() * 1000:.0f} ms near {t[np.diff(t).argmax()]:.2f} s")
    luma, moved, err = watch(film, 480, 270)
    if err: bad("decode errors: " + err.splitlines()[0])
    if len(luma) != n: bad(f"{len(luma)} pictures, the cut has {n}")
    for s in shots:
        a, b = s["start"] - f0, min(s["end"] - f0, len(luma)); l, m = luma[a:b], moved[a + 1:b]
        if not len(l): bad(f"{s['id']} is not in the film"); continue
        if l.min() < 6: bad(f"{s['id']} is black from {(a + int(np.argmax(l < 6))) / FPS:.2f} s")
        elif l.mean() < clip_check.LIGHT[0]: (see if s["picture"]["source"] == "real" else bad)(f"{s['id']} is too dark: mean luma {l.mean():.0f}")
        elif l.mean() > clip_check.BRIGHTER.get(s["id"], clip_check.LIGHT[1]): (see if s["picture"]["source"] == "real" else bad)(f"{s['id']} is too bright: mean luma {l.mean():.0f}")
        same, run, most = m < .02, 0, 3 if H >= 1080 else 1e9 if re.match("still|$", s["move"]) else 16       # a small test loses its grain in the encoder: there a slow move may rest a while
        for i, q in enumerate(same):
            run = run + 1 if q else 0
            if run == most: bad(f"{s['id']} stands still from {(a + i + 2 - most) / FPS:.2f} s"); break
        if len(m) > 4:
            usual = np.median(m); j = int(m.argmax())
            if m[j] > 4 * usual + 3: see(f"{s['id']}: a jump inside the shot at {(a + 1 + j) / FPS:.2f} s" + (f" (its moments: {s['marks']})" if s.get("marks") else ""))
    for s, q in zip(shots, shots[1:]):
        k = q["start"] - f0
        if k >= len(moved) or q.get("goes_on") == "same camera": continue
        near = np.r_[moved[max(1, k - 4):k], moved[k + 1:k + 5]]
        if moved[k] < 2 * np.median(near) + .5: (see if q["picture"]["file"] == s["picture"]["file"] else bad)(f"no cut to be seen between {s['id']} and {q['id']} at {k / FPS:.2f} s")
    if H >= 1080:                                                     # does the grain stay even, or does the encoder starve it?
        see(f"{os.path.getsize(film) * 8 / (len(luma) / FPS) / 1e6:.0f} Mbit/s")
        for s in shots:
            if s["frames"] < 24: continue
            r, g = clip_check.grain(film, (s["start"] - f0) / FPS, min(s["frames"], 48))
            if r < clip_check.STEADY: (see if s["picture"]["source"] == "real" else bad)(f"{s['id']}: the grain beats, {r:.2f} (0.85 or more is steady), its strength {g:.2f}")
    for s in shots:                                                   # borders, at full size
        for i in (0, s["frames"] - 1):
            a = grab(film, s["start"] - f0 + i, (W, H)).astype(np.float32) @ LUMA; b = border(a)
            if b: (see if s["picture"]["source"] in ("a", "real") else bad)(f"{s['id']}: perhaps the border of the picture, {', '.join(b)}, in its {'last' if i else 'first'} frame"); break
    return f0


def sounds(film, info, cut, take, bad, see):
    import mix
    O, SR = mix.O, mix.SR; a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not a: see("there is no sound"); return
    if a["codec_name"] != "aac" or a["sample_rate"] != "48000" or a["channels"] != 2: bad(f"sound: {a['codec_name']} {a['sample_rate']} Hz, {a['channels']} channels instead of AAC 48000 Hz stereo")
    t0, t1 = cut["shots"][take[0]]["start"] / FPS, cut["shots"][take[-1]]["end"] / FPS
    if abs(float(a["duration"]) - (t1 - t0)) > .06: bad(f"the sound is {float(a['duration']):.2f} s long, the picture {t1 - t0:.2f} s")
    i, lra, tp = O.measure_file(film); rows = [r for r in cut["rows"] if r["t"] < t1 - .01 and r["end"] > t0 + .01]
    gone = [r["id"] for r in rows if r["kind"] in "nqv" and r.get("voice") not in ("take", "real")]; whole = not gone and len(take) == len(cut["shots"])
    print(f"sound: {i:.1f} LUFS, true peak {tp:.1f} dBTP, range {lra:.0f} LU")
    if tp > mix.PEAK + .05: bad(f"true peak {tp:.2f} dBTP, above {mix.PEAK}")
    if whole and abs(i - mix.FILM) > .5: bad(f"{i:.1f} LUFS instead of {mix.FILM}")
    if gone: see(f"{len(gone)} voices are not recorded yet")
    x = O.ff_read(film); spoken = [r for r in rows if r.get("voice") in ("take", "real")]
    for r, q in zip(spoken, spoken[1:] + [None]):
        v = O.ff_read(P(r["file"])) if r["voice"] == "take" else O.ff_read(P(r["clip"]["file"]), r["clip"]["from"], r["clip"]["to"] - r["clip"]["from"])
        e = r["t"] + len(v) / SR
        if q and e > q["t"] + .002: bad(f"{r['id']} runs {e - q['t']:.2f} s into {q['id']}")
        k = int(.04 * SR); loud = DB(np.percentile(np.convolve(v ** 2, np.ones(960) / 960, "same")[::480], 90)); end = DB((v[-k:] ** 2).mean()) - loud
        if r["voice"] == "take" and end > -22: bad(f"{r['id']} ends in the middle of a sound ({end:.0f} dB)")
        i0 = int((r["t"] - t0) * SR); m = min(len(v), len(x) - i0)
        if i0 < 0 or m < SR // 4: continue
        n = 1 << int(np.ceil(np.log2(2 * m))); c = np.fft.irfft(np.fft.rfft(x[i0:i0 + m], n) * np.conj(np.fft.rfft(v[:m], n)), n); j = int(np.abs(c).argmax()); j -= n if j > n // 2 else 0
        like = abs(c[j]) / (np.linalg.norm(x[i0:i0 + m]) * np.linalg.norm(v[:m]) + 1e-9)
        if abs(j) > .025 * SR or like < .35: bad(f"{r['id']} is not where it should be: {j / SR:+.3f} s, likeness {like:.2f}")
    d = mix.folder(cut); f = [os.path.join(d, p + ".wav") for p in ("music", "tune")]
    if all(map(os.path.exists, f)):
        for z in cut.get("silences", []):
            if z["to"] <= t0 or z["from"] >= t1: continue
            lev = max(DB((O.ff_read(q, z["from"] + .05, z["to"] - z["from"] - .1, ch=2) ** 2).mean()) for q in f)
            if lev > -66: bad(f"music in the silence at {z['from']:.2f} s ({lev:.0f} dB): {z['why']}")
    else: see("no music yet")


def sheets(film, cut, take, size=(320, 180), a_page=20):
    """Two shots to a row, three frames each."""
    f0, rows, told = cut["shots"][take[0]]["start"], [], []; base = os.path.splitext(film)[0]
    for k in take:
        s = cut["shots"][k]; rows.append([grab(film, s["start"] - f0 + i, size) for i in (0, s["frames"] // 2, s["frames"] - 1)])
    for old in range(1, 40):
        if os.path.exists(f"{base}_sheet_{old}.jpg"): os.remove(f"{base}_sheet_{old}.jpg")
    for p in range(0, len(rows), a_page):
        page, ids = rows[p:p + a_page], [cut["shots"][k]["id"] for k in take[p:p + a_page]]; f = f"{base}_sheet_{p // a_page + 1}.jpg"
        sheet([sum(page[i:i + 2], []) for i in range(0, len(page), 2)], f); told += [os.path.basename(f)] + [f"  row {i // 2 + 1}: " + "   ".join(ids[i:i + 2]) for i in range(0, len(ids), 2)]
    open(base + "_sheets.txt", "w", encoding="utf8").write("\n".join(told) + "\n"); print(f"{-(-len(rows) // a_page)} sheet(s): {base}_sheet_1.jpg ...")


def main():
    a = argparse.ArgumentParser(); a.add_argument("film"); a.add_argument("--from", dest="a"); a.add_argument("--to", dest="b")
    a.add_argument("--as-planned", action="store_true"); a.add_argument("--no-sheet", action="store_true"); a.add_argument("--spare", action="store_true"); a.add_argument("--without", default=""); a.add_argument("--lead-in", type=float, default=0); a = a.parse_args()
    import film as F
    cut = json.load(open(P("out/edit/cut_planned.json") if a.as_planned else os.path.join(HERE, "cut.json"), encoding="utf8")); take = F.shots_of(cut, a.a, a.b)
    silent = [x for x in a.without.split(",") if x]
    if a.spare: cut, _, late = F.spare(cut, take[-1]); silent += late
    if a.lead_in and take[0]:                                         # the last moment of the shot before stands in front, as film.py --lead-in puts it there
        k = take[0] - 1; n = min(round(a.lead_in * FPS), cut["shots"][k]["frames"]); s = cut["shots"][k]; cut = dict(cut, shots=cut["shots"][:k] + [dict(s, start=s["end"] - n, frames=n)] + cut["shots"][k + 1:]); take = [k, *take]
    cut = dict(cut, rows=[r for r in cut["rows"] if r["id"] not in silent])
    faults, notes = [], []; bad = lambda x: (faults.append(x), print("WRONG  " + x, flush=True)); see = lambda x: (notes.append(x), print("look   " + x, flush=True))
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", a.film], capture_output=True, text=True, check=True).stdout)
    pictures(a.film, info, cut, take, bad, see); sounds(a.film, info, cut, take, bad, see)
    if not a.no_sheet: sheets(a.film, cut, take)
    print(f"{'ALL GOOD' if not faults else str(len(faults)) + ' fault(s)'}, {len(notes)} to look at: {a.film}"); sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main()
