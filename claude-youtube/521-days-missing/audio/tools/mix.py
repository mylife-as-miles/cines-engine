#!/usr/bin/env python3
"""The mix of 521 Days Missing, from the edit's voice clock and the sound data. Ported from the last film's mixer
(../prize-that-became-a-prison/audio/tools/mix_v3.py) with its special cases removed; its accepted "v35" levels are
the defaults here (audio/cues.json "mix").

    <any python with numpy> audio/tools/mix.py [--edl design/edit/EDL.json] [--lines 01.01-02.08]
                            [--out out/audio/mix.wav] [--m4a out/audio/mix.m4a] [--voice DIR] [--beds script|picture]
                            [--stems] [--keep-wav]

The clock. design/edit/EDL.json (tools/assemble.py writes it) when it exists: its "voice" list, each narration line
with its start, speech and end, and each hold ("01.03h"). Until then (or with --lines), the same clock is built here
the assembler's way: audio/vo/scratch/lines.json laid end to end, every line followed by its pause, plus the holds,
head and tail in audio/cues.json "clock". --lines FROM-TO mixes a stretch of the film (the proof: 01.01-02.08).

Anchors (the assembler's language): "03.02" a line's start, "03.02@0.45" 45 % into its speech, "03.02$" the end of
its speech, "03.02h" a hold, any of them +/- seconds ("03.02$+1.5"); "start", "end". An anchor on a line outside
the mixed stretch resolves to the stretch's start or end, so a cue that runs past it is clipped and one that lies
wholly outside is skipped. A sound that answers the picture hangs on the shot instead: "v2-04-03" is its first frame,
"v2-04-03$" its end, "v2-04-03+2.5" 2.5 s in.

What goes in (all levels pre-master, the narration at -18 LUFS; the master then moves everything together):
- Narration: each line's take at its start (high-passed at 70 Hz, 12 ms edges), the stem set to -18 LUFS. A take
  longer than its slot waits for the one before it (0.2 s), and the drift is reported. The real people's voices are lines
  like the narrator's ("02.07r"): in the same stem, the music ducked under them in the same way. "voice_gain_db" in the
  cues ({"02.07r": 0.6}) moves one line against the others.
- Beds (audio/cues.json "beds"): one room per stretch, anchored on lines, looped from a seeded offset (the file's
  end already crossfades into its head), crossfaded at each change, each at its LUFS; ducked 3 dB under the voice.
  --beds picture instead takes each shot's room from its stage (cues.json "stage_beds"), cut with the picture.
- Effects (cues.json "effects"): each at its anchor, peak-normalised quietly (peak_db), not ducked; "from" starts it so
  many seconds into its file, "until" loops it to an anchor, "to" fades it out by one ("out_s", 0.4 s).
- Graphics (cues.json "graphics": {"dir", "gain_db", "shots": {id: dB}}): one small stereo track per moving graphic,
  <dir>/<shot id>.flac (audio/tools/foley.py makes them from gfx3/events), laid at the shot's first frame at the level
  it was made with plus the gain. It may ring a little past the cut. A shot that starts later in its clip ("in") starts
  its track there too.
- Score (audio/score/placements.json "cues"): each cue a file from an offset, placed at an anchor until another (or
  for "len" s), looped with a 2 s crossfade if the span outruns the file, set to its LUFS, or moved by a
  fixed "gain_db" (then a piece that has grown by some bars keeps the level of all its others), entering from nothing
  (fade_in, squared), out by its fade_out (or its own decay), with optional gain automation ("auto": [[anchor, dB]]; an
  anchor with "?" in front counts only if its line is in the cut).
  The whole score is raised score_gain_db and ducked duck_db under the voice with slow moves (0.8 s down, 1.2 s up,
  0.25 s look-ahead, lines closer than 0.8 s merged): well down while anyone speaks, a little up between lines,
  never pumping.
- Stop-downs (placements.json "stopdowns"): the music stops for a beat (out_s ramp), and comes back from nothing
  (in_s, squared). Silences (cues.json "silences"): kind "room" keeps the room 6 dB down and stops the effects.
- An air floor (noise 60-900 Hz at -60 LUFS in the master) under everything, so no frame is digitally dead.
- Master: gain to -14 LUFS integrated, a look-ahead limiter at 48 and 192 kHz, measured; with --m4a, encoded to AAC
  (256 kb/s, 48 kHz) and the AAC copy measured, the ceiling lowered until its true peak is at or under -1.5 dBTP.
- Report (out/audio/<name>.json): loudness, true peak (WAV and AAC), LRA, the loudness of every minute (the quietest
  and the loudest), every gap of digital silence (10 ms blocks under -90 dBFS for 0.1 s or more), the music's level
  against the voice while it speaks and between lines, and every placement.
"""
import argparse
import json
import os
import re
import subprocess
import zlib

import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EDL = os.path.join(ROOT, "design/edit/EDL.json")
LINES = os.path.join(ROOT, "audio/vo/scratch/lines.json")
CUES = os.path.join(ROOT, "audio/cues.json")
PLACE = os.path.join(ROOT, "audio/score/placements.json")
SFX = os.path.join(ROOT, "audio/sfx")
DEFAULT_MIX = {"narration_lufs": -18.0, "score_gain_db": 8.5, "duck_db": 16.5, "duck_down_s": 0.8, "duck_up_s": 1.2,
               "lookahead_s": 0.25, "merge_gap_s": 0.8, "bed_duck_db": 3.0, "bed_xfade_s": 0.4, "air_floor_lufs": -60.0,
               "lufs": -14.0, "tp_max_wav": -2.0, "tp_max_aac": -1.5, "end_fade_s": 0.0, "loop_xfade_s": 2.0}


# ------------------------------------------------------------------------------------------------ io and measures
def ff_read(path, start=0.0, dur=None, ch=1, af=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{start:.4f}"] if start > 0 else []) + (["-t", f"{dur:.4f}"] if dur else []) + ["-i", path, "-vn"]
    if af:
        cmd += ["-af", af]
    cmd += ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch).copy() if ch > 1 else x.copy()


def _summary(stderr):
    e = stderr.decode(errors="ignore")
    s = e[e.rfind("Summary:"):]
    g = lambda pat: re.search(pat, s)
    i = g(r"I:\s+(-?[\d.]+)")
    lra = g(r"LRA:\s+(-?[\d.]+)")
    tp = g(r"True peak:\s+Peak:\s+(-?[\d.]+)")
    return (float(i.group(1)) if i else -70.0), (float(lra.group(1)) if lra else 0.0), (float(tp.group(1)) if tp else -99.0)


def measure(x, peak=False):
    ch = 1 if x.ndim == 1 else x.shape[1]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "-", "-af",
                        "ebur128=framelog=quiet" + (":peak=true" if peak else ""), "-f", "null", "-"],
                       input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True)
    return _summary(r.stderr)


def measure_file(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=framelog=quiet:peak=true",
                        "-f", "null", "-"], capture_output=True)
    return _summary(r.stderr)


def db2(g):
    return 10 ** (g / 20)


def still(x, times=8.0):
    """A room is steady. A single tick in it (a crackle in the water's air, a knock in the car) gives way to the sound 40 ms beside
    it, so that a bed may begin anywhere in its file. A tick: its sharpest bend is "times" the file's usual one per 0.1 s."""
    shape, x, b, f = x.shape, x.reshape(len(x), -1).copy(), SR // 10, int(0.003 * SR)
    for _ in range(3):
        h = np.abs(np.diff(np.vstack([x, x[:2]]), 2, axis=0)).max(1)
        k = len(h) // b
        m = h[:k * b].reshape(k, b).max(1)
        hits = np.where(m > times * np.median(m))[0]
        for i in hits:
            j = i * b + int(h[i * b:(i + 1) * b].argmax())
            p, q = max(0, j - int(0.005 * SR)), min(len(x), j + int(0.016 * SR))
            d = -int(0.04 * SR) if p > int(0.04 * SR) else int(0.04 * SR)
            w = np.ones(q - p, np.float32)
            w[:f] = np.sin(np.linspace(0, np.pi / 2, f)) ** 2
            w[-f:] = w[:f][::-1]
            x[p:q] = x[p:q] * (1 - w)[:, None] + x[p + d:q + d] * w[:, None]
        if not len(hits):
            break
    return x.reshape(shape)


def edges(x, a=0.012, out=None):
    for d, tail in ((a, False), (a if out is None else out, True)):
        n = min(len(x) // 2, int(d * SR))
        if n > 0:
            r = np.linspace(1, 0, n, dtype=np.float32) if tail else np.linspace(0, 1, n, dtype=np.float32)
            x[-n if tail else 0: None if tail else n] *= r[:, None] if x.ndim > 1 else r
    return x


def put(buf, x, t):
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += x[:j - i]


# ------------------------------------------------------------------------------------------------ the clock
def build_clock(lines_sel, clock_cfg):
    """The assembler's voice clock from lines.json: each line, its pause, and any hold after it."""
    d = json.load(open(LINES))
    L = d.get("lines", d) if isinstance(d, dict) else d
    lines = {}
    for x in L:
        lid = x.get("id") or f"{int(str(x['chapter'])[:2]):02d}.{int(x['index']):02d}"
        lines[lid] = {"id": lid, "text": x["text"], "speech": float(x["duration"]), "pause": float(x.get("pause_after", 0.45)),
                      "file": os.path.relpath(os.path.join(os.path.dirname(LINES), x["file"]), ROOT)}
    ids = sorted(lines)
    if lines_sel:
        a, b = lines_sel.split("-")
        ids = [i for i in ids if a <= i <= b]
    holds = clock_cfg.get("holds", {})
    t = float(clock_cfg.get("head", 1.0))
    voice = []
    for lid in ids:
        v = lines[lid]
        voice.append({"id": lid, "start": t, "speech": v["speech"], "end": t + v["speech"] + v["pause"], "text": v["text"],
                      "file": v["file"]})
        t += v["speech"] + v["pause"]
        if lid in holds:
            h = float(holds[lid])
            voice.append({"id": lid + "h", "start": t, "speech": 0.0, "end": t + h, "hold": h})
            t += h
    tail = float(clock_cfg.get("tail_proof" if lines_sel else "tail", 3.0))
    return {"voice": voice, "duration": t + tail, "shots": [], "source": "audio/vo/scratch/lines.json + audio/cues.json clock"}


class Clock:
    # a line ("03.02"), a real voice or a part of a split line ("02.07r", "06.05t", "06.05t1"), a hold ("03.02h"), a shot
    PAT = re.compile(r"(\d\d\.\d\d(?:[a-z]{1,2}\d?)?|[a-z]\d+-\d\d-\d\d[a-z]?)(?:@(-?[0-9.]+)|(\$))?((?:[+-][0-9.]+)*)$")

    def __init__(self, voice, total, shots=()):
        self.seg = {v["id"]: v for v in voice}
        self.shots = {s["id"]: {"start": s["start"], "speech": s["duration"], "end": s["start"] + s["duration"]} for s in shots}
        self.order = [v["id"] for v in voice]
        self.total = total

    def t(self, a):
        """Seconds on the clock, and where: 'in', 'before' or 'after' the mixed stretch."""
        if a == "start":
            return 0.0, "in"
        if a == "end":
            return self.total, "in"
        m = self.PAT.match(a)
        if not m:
            raise ValueError(f"bad anchor {a}")
        sid = m.group(1)
        extra = sum(float(d) for d in re.findall(r"[+-][0-9.]+", m.group(4) or ""))
        if sid not in self.seg and "-" not in sid:                      # a line that was split later on ("06.05t" -> "06.05t1"): its first part
            sid = next((k for k in self.order if k.startswith(sid) and k[len(sid):].isdigit()), sid)
        if "-" in sid and sid not in self.shots:
            raise ValueError(f"no shot {sid} in this cut")
        if sid not in self.seg and sid not in self.shots:
            if self.order and self.order[0] <= sid <= self.order[-1]:
                raise ValueError(f"no line {sid} in this cut")          # a line that is gone must not send its sound to the end
            first = self.order[0] if self.order else "99.99"
            return (0.0, "before") if sid[:5] < first[:5] else (self.total, "after")
        v = self.seg.get(sid) or self.shots[sid]
        t = v["start"]
        span = v["speech"] if v["speech"] else v["end"] - v["start"]
        if m.group(2):
            t += float(m.group(2)) * span
        elif m.group(3):
            t += span
        return t + extra, "in"


def real_voices(voice, folder="audio/vo/scratch/v2"):
    """The ids of the sentences that real people speak: marked "real" in the edit list or in the takes' own list, or ending in "r"."""
    f = os.path.join(ROOT, folder, "lines.json")
    L = json.load(open(f)) if os.path.exists(f) else []
    marked = {x.get("id") or os.path.splitext(x["file"])[0].replace("_", ".") for x in (L if isinstance(L, list) else []) if x.get("real")}
    return {v["id"] for v in voice if v.get("real") or v["id"] in marked or v["id"].endswith("r")}


# ------------------------------------------------------------------------------------------------ envelopes
def duck_env(spk, N, down_s, up_s, depth_db, look_s, merge_s, hop=480):
    m = spk[::hop].astype(np.float32)
    g = int(merge_s * SR / hop)
    idx = np.where(m > 0)[0]
    for p, q in zip(idx[:-1], idx[1:]):
        if 1 < q - p <= g:
            m[p:q] = 1
    look = int(look_s * SR / hop)
    tgt = np.maximum(m, np.concatenate([m[look:], np.zeros(look, np.float32)]))
    ad, au = 1 - np.exp(-hop / (down_s * SR)), 1 - np.exp(-hop / (up_s * SR))
    out = np.zeros_like(m)
    cur = 0.0
    for i in range(len(m)):
        cur += (tgt[i] - cur) * (ad if tgt[i] > cur else au)
        out[i] = cur
    return np.repeat(db2(-depth_db * out), hop)[:N].astype(np.float32)


def ramp_gain(N, t0, t1, out_s, in_s):
    """1 outside [t0, t1], 0 inside; out over out_s before t0, back in over in_s after t1 (squared)."""
    g = np.ones(N, np.float32)
    a, b = int(t0 * SR), int(t1 * SR)
    o, i_ = max(1, int(out_s * SR)), max(1, int(in_s * SR))
    lo = max(0, a - o)
    if a > lo:
        g[lo:a] = np.linspace(1, 0, a - lo, dtype=np.float32)[: a - lo]
    g[max(0, a):max(0, min(N, b))] = 0.0
    hi = min(N, b + i_)
    if hi > b >= 0:
        g[b:hi] = (np.linspace(0, 1, i_, dtype=np.float32) ** 2)[: hi - b]
    return g


def loop_to(x, need, xf):
    if len(x) >= need:
        return x[:need]
    xf = min(xf, len(x) // 4)
    r = np.linspace(0, 1, xf, dtype=np.float32)
    r = r[:, None] if x.ndim > 1 else r
    y = x.copy()
    while len(y) < need:
        y = np.concatenate([y[:-xf], y[-xf:] * (1 - r) + x[:xf] * r, x[xf:]])
    return y[:need]


# ------------------------------------------------------------------------------------------------ the mix
def stage_of(shot):
    src = shot.get("source", {})
    p = src.get("image") or src.get("file") or src.get("plate") or ""
    m = re.search(r"(?:out/stages|frames/raw)/([^/]+)/", p)
    return m.group(1) if m else (src.get("stage") or src.get("kind"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--edl", default=EDL)
    ap.add_argument("--lines", help="FROM-TO: mix only these lines, on the clock built from lines.json")
    ap.add_argument("--out", default=os.path.join(ROOT, "out/audio/mix.wav"))
    ap.add_argument("--m4a", help="also encode AAC here, and hold its true peak at or under tp_max_aac")
    ap.add_argument("--cues", default=CUES, help="the sound data (audio/cues_v2.json for the V2 script)")
    ap.add_argument("--place", default=PLACE, help="the score's placements (audio/score/placements_v2.json for V2)")
    ap.add_argument("--voice", help="a folder of narration takes <ch>_<nn>.wav (another narrator drops in here)")
    ap.add_argument("--beds", choices=["script", "picture"], help="beds from cues.json spans (script) or the shots' stages")
    ap.add_argument("--stems", action="store_true", help="also write the narration and everything else (FLAC, at the master gain)")
    ap.add_argument("--mute", default="", help="comma list of beds, effects, score: left out (for checking one layer in the stems)")
    ap.add_argument("--keep-wav", action="store_true", help="keep the WAV when an m4a is written (disk is tight)")
    a = ap.parse_args()

    cues = json.load(open(a.cues))
    place = json.load(open(a.place)) if os.path.exists(a.place) else {"cues": [], "stopdowns": []}
    MX = dict(DEFAULT_MIX, **cues.get("mix", {}))
    if not a.lines and os.path.exists(a.edl):
        edl = json.load(open(a.edl))
        clock = {"voice": edl["voice"], "duration": edl["total_frames"] / edl["fps"], "shots": edl.get("shots", []),
                 "source": os.path.relpath(a.edl, ROOT)}
    else:
        clock = build_clock(a.lines, cues.get("clock", {}))
    N = int(round(clock["duration"] * SR))
    clk = Clock(clock["voice"], clock["duration"], clock["shots"])
    rep = {"clock": clock["source"], "lines": a.lines or "all", "placements": [], "skipped": [], "warnings": []}

    def span(at, to=None, length=None):
        t0, w0 = clk.t(at)
        if to is not None:
            t1, w1 = clk.t(to)
        else:
            t1, w1 = t0 + float(length), w0
        if (w0 == "after") or (w1 == "before") or t1 <= t0:
            return None
        return t0, min(t1, clock["duration"])

    # 1. narration
    voice, real = np.zeros(N, np.float32), real_voices(clock["voice"])
    prev_end, drift, spk = 0.0, [], np.zeros(N, bool)
    for v in clock["voice"]:
        if "text" not in v:
            continue
        ch, k = v["id"].split(".")
        f = os.path.join(a.voice, f"{ch}_{k}.wav") if a.voice else os.path.join(ROOT, v.get("file") or f"audio/vo/scratch/v2/{ch}_{k}.wav")
        if not os.path.exists(f):               # a take that is still being cut: its place stays silent, the music ducks as if it were there
            rep["warnings"].append(f"NO VOICE for {v['id']} ({v['speech']:.2f} s from {v['start']:.2f}): silent, ducked")
            spk[int(v["start"] * SR):min(N, int((v["start"] + v["speech"]) * SR))] = True
            prev_end = v["start"] + v["speech"]
            continue
        # a real person's sentence is cut out of running speech: its room goes out over 45 ms instead of stopping
        x = edges(ff_read(f, af="highpass=f=70"), out=0.045 if v["id"] in real else None) * db2(cues.get("voice_gain_db", {}).get(v["id"], 0.0))
        t = max(v["start"], prev_end + 0.2) if prev_end > v["start"] else v["start"]
        if t - v["start"] > 0.02:
            drift.append((v["id"], round(t - v["start"], 2)))
        put(voice, x, t)
        prev_end = t + len(x) / SR
        spk[int(t * SR):min(N, int((t + len(x) / SR) * SR))] = True
    li, _, _ = measure(voice)
    voice *= db2(MX["narration_lufs"] - li)
    rep.update(narration_lufs_in=round(li, 1), narration_drift=drift)

    # 2. beds
    beds = np.zeros(N, np.float32)
    mode = a.beds or cues.get("bed_mode", "script")
    if mode == "picture" and not clock["shots"]:
        rep["warnings"].append("--beds picture needs an EDL with shots; used the script spans")
        mode = "script"
    spans = []
    if mode == "picture":
        lv = cues.get("stage_bed_lufs", {})
        for s in clock["shots"]:
            snd = cues.get("stage_beds", {}).get(stage_of(s))
            t0, t1 = s["start"], s["start"] + s["duration"]
            if spans and spans[-1]["sound"] == snd and abs(spans[-1]["t1"] - t0) < 1e-3:
                spans[-1]["t1"] = t1
            else:
                spans.append({"id": s["id"], "sound": snd, "t0": t0, "t1": t1, "lufs": lv.get(snd, -42.0), "xf": 0.15})
    else:
        for b in cues.get("beds", []):
            sp = span(b["from"], b["to"])
            if not sp:
                rep["skipped"].append(b["id"])
                continue
            spans.append({"id": b["id"], "sound": b["sound"], "t0": sp[0], "t1": sp[1], "lufs": b.get("lufs", -42.0),
                          "xf": b.get("xfade", MX["bed_xfade_s"]), "lp": b.get("lp")})
    cache = {}
    for s in spans:
        if not s["sound"]:
            continue
        key = (s["sound"], s.get("lp"))         # lp: a room heard through a wall, a river heard from inside the water
        if key not in cache:
            f = os.path.join(SFX, s["sound"] + ".flac")
            if not os.path.exists(f):
                rep["warnings"].append(f"no bed {s['sound']}")
                cache[key] = None
                continue
            x = ff_read(f, af=f"lowpass=f={s['lp']}:poles=2,lowpass=f={s['lp']}:poles=2" if s.get("lp") else None)
            xi, _, _ = measure(x)
            cache[key] = (still(x), xi)
        if cache[key] is None:
            continue
        src, xi = cache[key]
        xf = s["xf"]
        n = int(round((s["t1"] - s["t0"] + xf) * SR))
        off = zlib.crc32(f"{s['sound']}{round(s['t0'], 1)}".encode()) % max(1, len(src) - 1)
        x = np.resize(np.roll(src, -off), n).astype(np.float32) * db2(s["lufs"] - xi)
        m = int(xf * SR)
        if m:
            r = np.sin(np.linspace(0, np.pi / 2, m, dtype=np.float32)) ** 2
            x[:m] *= r
            x[-m:] *= r[::-1]
        put(beds, x, s["t0"] - xf / 2)
        rep["placements"].append({"bed": s["id"], "sound": s["sound"], "from": round(s["t0"], 2), "to": round(s["t1"], 2), "lufs": s["lufs"]})

    # 3. effects
    fx = np.zeros((N, 2), np.float32)
    gx = cues.get("graphics", {})
    for s in clock["shots"] if gx else []:
        f = os.path.join(ROOT, gx["dir"], s["id"] + ".flac")
        if os.path.exists(f):
            g = gx.get("gain_db", 0.0) + gx.get("shots", {}).get(s["id"], 0.0)
            i = float(s.get("source", {}).get("in") or 0.0)          # the track is as long as the whole graphic: a shot that shows only
            x = ff_read(f, ch=2)[int(i * SR): int((i + s["duration"] + 0.35) * SR)]      # a part of it hears only that part
            put(fx, edges(x, 0.004) * db2(g), s["start"])
            rep["placements"].append({"graphic": s["id"], "at": round(s["start"], 2), "gain_db": g})
    for c in cues.get("effects", []):
        t0, w = clk.t(c["at"])
        if w != "in":
            rep["skipped"].append(c["id"])
            continue
        f = os.path.join(SFX, c["sound"] + ".flac")
        if not os.path.exists(f):
            rep["warnings"].append(f"no effect {c['sound']}")
            continue
        x = ff_read(f, float(c.get("from", 0.0)))
        if c.get("from"):                       # taken up in the middle of its sound: eased in, or it would knock
            k = min(len(x), int(0.25 * SR))
            x[:k] *= np.sin(np.linspace(0, np.pi / 2, k, dtype=np.float32)) ** 2
        x *= db2(c.get("peak_db", -24.0)) / (float(np.abs(x).max()) or 1.0)
        if c.get("until"):                      # a sound that runs (the clock): looped whole to its end, soft edges
            sp = span(c["at"], c["until"])
            if not sp:
                continue
            x = edges(np.resize(x, int((sp[1] - sp[0]) * SR)).astype(np.float32), 0.3)
        if c.get("to"):                         # a sound that must be gone by an anchor: faded out over "out_s" before it
            sp = span(c["at"], c["to"])
            if not sp:
                continue
            x = x[: int((sp[1] - sp[0]) * SR)].copy()
            k = min(len(x), int(c.get("out_s", 0.4) * SR))
            x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k, dtype=np.float32)) ** 2
        pan = np.pi / 4 * (1 + float(c.get("pan", 0.0)))              # -1 left, 0 middle, 1 right, equal power
        put(fx, edges(x, 0.004)[:, None] * np.float32([np.cos(pan), np.sin(pan)]) * 2 ** .5, t0)
        rep["placements"].append({"effect": c["id"], "sound": c["sound"], "at": round(t0, 2), "peak_db": c.get("peak_db", -24.0)})

    # 4. score
    score = np.zeros((N, 2), np.float32)
    for q in place.get("cues", []):
        sp = span(q["at"], q.get("to"), q.get("len"))
        if not sp:
            rep["skipped"].append(q["id"])
            continue
        t0, t1 = sp
        f = os.path.join(ROOT, q["file"])
        need = int((t1 - t0) * SR)
        x = ff_read(f, q.get("from", 0.0), None, ch=2)
        xi = measure(x)[0] if "gain_db" not in q else 0.0        # the file's own loudness, so a short span keeps the cue's level
        if q.get("loop") and len(x) < need:
            x = loop_to(x, need, int(MX["loop_xfade_s"] * SR))
        x = x[:need].copy()
        x *= db2(q["gain_db"] if "gain_db" in q else q.get("lufs", -36.0) - xi)
        n = len(x)
        fi, fo = int(q.get("fade_in", 3.0) * SR), int(q.get("fade_out", 2.0) * SR)
        if fi:
            x[:min(fi, n)] *= (np.linspace(0, 1, min(fi, n), dtype=np.float32) ** 2)[:, None]
        if fo:
            x[-min(fo, n):] *= (np.linspace(1, 0, min(fo, n), dtype=np.float32) ** 1.5)[:, None]
        else:
            x = edges(x, 0.02)
        if q.get("auto"):
            pts = [(clk.t(an.lstrip("?"))[0] - t0, g) for an, g in q["auto"] if an[0] != "?" or an[1:].split("+")[0] in clk.seg]
            tt = np.arange(n) / SR
            x *= db2(np.interp(tt, [p for p, _ in pts], [g for _, g in pts]).astype(np.float32))[:, None]
        put(score, x, t0)
        rep["placements"].append({"score": q["id"], "file": q["file"], "at": round(t0, 2), "to": round(t1, 2),
                                  **({"gain_db": q["gain_db"]} if "gain_db" in q else {"lufs": q.get("lufs", -36.0)})})

    # 5. ducks, stop-downs, silences
    score *= db2(MX["score_gain_db"])
    score *= duck_env(spk, N, MX["duck_down_s"], MX["duck_up_s"], MX["duck_db"], MX["lookahead_s"], MX["merge_gap_s"])[:, None]
    beds *= duck_env(spk, N, 0.3, 0.9, MX["bed_duck_db"], MX["lookahead_s"], MX["merge_gap_s"])
    for s in place.get("stopdowns", []):
        sp = span(s["at"], s["to"])
        if not sp:
            rep["skipped"].append(s["id"])
            continue
        score *= ramp_gain(N, sp[0], sp[1], s.get("out_s", 0.08), s.get("in_s", 2.0))[:, None]
        rep["placements"].append({"stopdown": s["id"], "from": round(sp[0], 2), "to": round(sp[1], 2)})
    for s in cues.get("silences", []):
        sp = span(s["at"], s["to"])
        if not sp:
            rep["skipped"].append(s["id"])
            continue
        g = ramp_gain(N, sp[0], sp[1], 0.05, 0.6)
        score *= g[:, None]
        fx *= g[:, None]
        if s.get("kind") == "room":
            beds *= 0.5 + 0.5 * g
        rep["placements"].append({"silence": s["id"], "kind": s.get("kind", "room"), "from": round(sp[0], 2), "to": round(sp[1], 2)})

    for k in filter(None, a.mute.split(",")):
        {"beds": beds, "effects": fx, "score": score}[k][:] = 0.0
        rep["warnings"].append(f"muted: {k}")

    # the music against the voice (400 ms RMS, dB): while the voice speaks, and between lines
    def rms_db(x):
        h = int(0.4 * SR)
        k = len(x) // h
        y = x[:k * h].reshape(k, h, -1) if x.ndim > 1 else x[:k * h].reshape(k, h, 1)
        return 10 * np.log10((y.astype(np.float64) ** 2).mean((1, 2)) + 1e-12)
    vd, sd = rms_db(voice), rms_db(score)
    on = spk[:len(vd) * int(0.4 * SR)].reshape(len(vd), -1).mean(1) > 0.6
    live = sd > -80
    if (on & live).any():
        rep["score_under_voice_db"] = round(float(np.median(vd[on & live] - sd[on & live])), 1)
    # between lines: windows at least 0.6 s from any speech, i.e. inside gaps of 1.2 s or more (holds, the head);
    # the ordinary 0.45 s pauses merge into one duck on purpose (no pumping), so the music cannot rise in them
    sp_w = spk[:len(vd) * int(0.4 * SR)].reshape(len(vd), -1).mean(1) > 0
    near = np.convolve(sp_w.astype(float), np.ones(3), "same") > 0
    off = (~near) & live
    rep["score_gap_windows"] = int(off.sum())
    if off.any() and (on & live).any():
        rep["score_between_lines_vs_under_voice_db"] = round(float(np.median(sd[off]) - np.median(sd[on & live])), 1)

    # 6. sum, air floor, master
    if a.stems:
        voice.tofile(a.out + ".narr.f32")
        rest = score + beds[:, None] + fx
        rest.astype(np.float32).tofile(a.out + ".rest.f32")
        del rest
    mono = voice + beds
    score += fx
    del beds, fx
    score += mono[:, None]
    mix = score
    del mono
    airn = np.frombuffer(subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"anoisesrc=d={N / SR + 1:.3f}:c=white:r={SR}:a=0.5:seed=521",
         "-f", "lavfi", "-i", f"anoisesrc=d={N / SR + 1:.3f}:c=white:r={SR}:a=0.5:seed=1521", "-filter_complex",
         "[0][1]amerge=inputs=2,highpass=f=60:poles=2,highpass=f=60:poles=2,lowpass=f=900:poles=2,lowpass=f=900:poles=2",
         "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:N].copy()
    ai, _, _ = measure(airn)
    mi0, _, _ = measure(mix)
    ef = int(MX["end_fade_s"] * SR) if not a.lines else int(cues.get("clock", {}).get("end_fade_proof", 2.5) * SR)
    if ef:                                    # a fade at the end of a stretch (the proof); the air floor stays under it
        mix[-ef:] *= (np.linspace(1, 0, ef, dtype=np.float32) ** 2)[:, None]
    airn *= db2(MX["air_floor_lufs"] - (MX["lufs"] - mi0) - ai)      # -60 LUFS once the master gain is applied
    mix += airn
    del airn
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    tmp = a.out + ".pre.f32"
    mix.astype(np.float32, copy=False).tofile(tmp)
    mi, _, _ = measure(mix)
    del mix, score
    gain, lim = MX["lufs"] - mi, 0.79
    tp_aac = None
    for attempt in range(8):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp, "-af",
                        f"volume={gain:.2f}dB,alimiter=limit={lim}:attack=3:release=60:level=false:asc=true,aresample=192000,"
                        f"alimiter=limit={lim}:attack=1:release=30:level=false,aresample={SR}",
                        "-c:a", "pcm_s24le", a.out], check=True)
        i, lra, tp = measure_file(a.out)
        ok_i, ok_tp = abs(i - MX["lufs"]) <= 0.3, tp <= MX["tp_max_wav"]
        if ok_i and ok_tp and a.m4a:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.out, "-c:a", "aac", "-b:a", "256k", "-ar", str(SR),
                            "-movflags", "+faststart", a.m4a], check=True)
            ia, _, tp_aac = measure_file(a.m4a)
            ok_tp = tp_aac <= MX["tp_max_aac"]
            if not ok_tp:
                lim *= db2(-(tp_aac - MX["tp_max_aac"] + 0.2))
                continue
        if ok_i and ok_tp:
            break
        if not ok_i:
            gain += MX["lufs"] - i
        if tp > MX["tp_max_wav"]:
            lim *= db2(-(tp - MX["tp_max_wav"] + 0.2))
    os.remove(tmp)
    rep.update(integrated_lufs=round(i, 2), true_peak_dbtp=round(tp, 2), lra=round(lra, 1), limit=round(lim, 3),
               gain_db=round(gain, 2), pre_master_lufs=round(mi, 1), duration_s=round(N / SR, 3))
    if a.m4a:
        ia, lra_a, tp_aac = measure_file(a.m4a)
        rep.update(aac={"file": os.path.relpath(a.m4a, ROOT), "integrated_lufs": round(ia, 2), "true_peak_dbtp": round(tp_aac, 2),
                        "lra": round(lra_a, 1)})

    # 7. the minutes, and any digital silence, measured on the master
    master = ff_read(a.out, ch=2)
    minutes = []
    for k in range(0, int(np.ceil(len(master) / (60 * SR)))):
        seg = master[k * 60 * SR:(k + 1) * 60 * SR]
        if len(seg) < 20 * SR:
            continue
        mi_, _, _ = measure(seg)
        minutes.append({"minute": k, "from_s": k * 60, "to_s": round(min(len(master), (k + 1) * 60 * SR) / SR, 1), "lufs": round(mi_, 1)})
    if minutes:
        rep["minutes"] = minutes
        rep["quietest_minute"] = min(minutes, key=lambda z: z["lufs"])
        rep["loudest_minute"] = max(minutes, key=lambda z: z["lufs"])
    blk = int(0.01 * SR)
    k = len(master) // blk
    pk = np.abs(master[:k * blk]).reshape(k, blk * 2).max(1)
    dead = pk < db2(-90)
    gaps, i0 = [], None
    for j, d in enumerate(np.append(dead, False)):
        if d and i0 is None:
            i0 = j
        elif not d and i0 is not None:
            if j - i0 >= 10:
                gaps.append([round(i0 * 0.01, 2), round(j * 0.01, 2)])
            i0 = None
    rep["digital_silence"] = gaps
    del master
    if a.stems:
        for name, ch in (("narr", 1), ("rest", 2)):
            raw = a.out + f".{name}.f32"
            p = a.out.replace(".wav", "_narration.flac" if name == "narr" else "_without_narration.flac")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", raw, "-af",
                            f"volume={gain:.2f}dB", "-c:a", "flac", "-sample_fmt", "s32", p], check=True)
            os.remove(raw)
            rep.setdefault("stems", []).append(os.path.relpath(p, ROOT))
    if a.m4a and not a.keep_wav:
        os.remove(a.out)
        rep["wav"] = "deleted after the AAC encode (--keep-wav keeps it)"
    rp = re.sub(r"\.(wav|m4a)$", "", a.m4a or a.out) + ".json"
    json.dump(rep, open(rp, "w"), indent=1)
    keys = ("integrated_lufs", "true_peak_dbtp", "lra", "aac", "quietest_minute", "loudest_minute", "digital_silence",
            "score_under_voice_db", "score_between_lines_vs_under_voice_db", "score_gap_windows", "duration_s", "skipped", "warnings")
    print(json.dumps({k: rep.get(k) for k in keys}, indent=1))
    print("report:", os.path.relpath(rp, ROOT))


if __name__ == "__main__":
    main()
