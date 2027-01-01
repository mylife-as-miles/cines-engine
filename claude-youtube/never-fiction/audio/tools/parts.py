#!/usr/bin/env python3
"""The film's sound without its voices, in four parts that lie ready for the edit's mixer (edit/mix.py).

    /root/venv-gfx/bin/python audio/tools/parts.py [--cut edit/cut.json] [--out out/score/stems_voice] [--tune carol|lullaby] [--only rooms,effects]
        -> music.wav     the clock, the low line, strings: everything but her tune
           tune.wav      Maria's tune, and the soft piano under it
           effects.wav   what happens in the picture
           rooms.wav     how every place sounds when nothing happens
           stems.json    the cut they were made for (frames, and every row as [id, t, said, end]), levels, what is missing, what is wrong

All four: 48 kHz, 24 bit, stereo, from the film's first frame, exactly as long as the cut. They are at their last levels against
voices at -18 LUFS and already dipped wherever a row speaks (also where it is not recorded yet), so the mixer adds the voices, one
gain and the limiter, and moves nothing. Everything comes from the cut: times, places, lights, marks; what happens inside a finished clip is
read in out/clips/marks.json. Levels, room tones and effects are in ../cues.json; the music is ../score/score.py; the sounds are
../sfx/plan.json and sfx.py. Music that has not moved is not played again. Under a gigabyte; a minute if only a few times have moved.

It keeps to the cut's silences: "no music" has neither music nor tune, "room" has only the rooms. In the last half second before the
cut to gold (4.12) there is nothing at all. Under a real recording there is never music and never an effect.
"""
import argparse
import json
import os
import re
import resource
import subprocess
import sys
import time

import numpy as np
from scipy import signal as sg

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "audio/score"), HERE]
sys.dont_write_bytecode = True
import engine as E
import made
import score
import timing

SR, CR = E.SR, 500                                                        # samples a second, and steps a second of every gain curve
SFX = os.path.join(ROOT, "out/sfx")
ease = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))


def steps(cut):
    return int(cut["frames"] / cut["fps"] * CR) + 1


def spoken(cut, merge):
    """[(from, to)]: where somebody speaks; what follows within `merge` seconds belongs together."""
    out = []
    for a, b in sorted((r["t"], r["said"]) for r in cut["rows"] if r["kind"] in "nqv" and r["said"] > r["t"] + 0.05):
        if out and a - out[-1][1] < merge:
            out[-1][1] = max(b, out[-1][1])
        else:
            out.append([a, b])
    return out


def dip(cut, d):
    """0 where nobody speaks, 1 under the words, and the way between. In a short pause it comes up only a part of the way, all of it
    from a pause of d["full"] seconds on: a breath between two sentences must not pump."""
    t, y = np.arange(steps(cut)) / CR, np.zeros(steps(cut))
    s = spoken(cut, d["merge"])
    for a, b in s:
        i, j = max(0, int((a - 1) * CR)), int((b + 1) * CR)
        y[i:j] = np.maximum(y[i:j], ease((t[i:j] - a + d["before"]) / d["down"]) * (1 - ease((t[i:j] - b) / d["up"])))
    for (_, b), (a, _) in zip(s, s[1:]):
        i, j = int(b * CR), int(a * CR) + 1
        y[i:j] = np.maximum(y[i:j], 1 - ease((a - b - d["merge"]) / (d["full"] - d["merge"])))
    return y


def gate(n, spans, out=0.15, back=0.05):
    """1, and 0 inside the spans [(from, to)]: it has closed when a span begins and opens when it is over."""
    t, y = np.arange(n) / CR, np.ones(n)
    for a, b in spans:
        y = np.minimum(y, np.maximum(1 - ease((t - a + out) / out), ease((t - b) / back)))
    return y


def times(x, curve, at=0):
    """x (from sample `at` of the film) times a gain curve, in place, piece by piece."""
    for i in range(0, len(x), 1 << 20):
        k = np.arange(at + i, at + min(len(x), i + (1 << 20))) * (CR / SR)
        x[i:i + (1 << 20)] *= np.interp(k, np.arange(len(curve)), curve).astype(np.float32)[:, None]
    return x


def put(part, x, i):
    a, b = max(0, i), min(len(part), i + len(x))
    if b > a:
        part[a:b] += x[a - i:b - i]


class Cut:
    """The cut, and what the sound wants to know about it."""

    def __init__(self, file):
        self.c = json.load(open(file, encoding="utf8"))
        self.T = timing.from_cut(self.c)
        self.n = self.c["frames"] * SR // self.c["fps"]
        self.shots = {s["id"]: s for s in self.c["shots"]}
        self.rows = {r["id"]: r for r in self.c["rows"]}
        fps, s = self.c["fps"], self.c["silences"]
        gold = self.T["at"]["gold"]
        said = self.rows["4.03"]["said"]
        self.nothing = [(gold - float(np.clip(gold - said, 0.5, 1.5)), gold)]
        self.recordings = [(r["t"], r["said"]) for r in self.c["rows"] if r["kind"] == "v"]
        self.no_music = [(x["from"], x["to"]) for x in s] + self.recordings + self.nothing
        self.room_only = [(x["from"], x["to"]) for x in s if x["kind"] == "room"] + self.recordings + self.nothing
        self.start = lambda i: self.shots[i]["start"] / fps
        self.end = lambda i: self.shots[i]["end"] / fps
        clips = os.path.join(ROOT, "out/clips")                           # what happens inside a clip, written by the tool that made it
        told = json.load(open(f)) if os.path.exists(f := os.path.join(clips, "marks.json")) else {}
        for i, s in self.shots.items():
            s["marks"] = {**s.get("marks", {}), **(told.get(i, {}) if os.path.exists(os.path.join(clips, i + ".mp4")) else {})}

    def when(self, shot, mark, plus):
        """second of the film of a mark of a shot; without that mark, so many seconds from the shot's start (below 0: from its end)"""
        if shot not in self.shots:
            return None
        hit = self.shots[shot]["marks"].get(mark)
        t = plus if not isinstance(hit, (int, float)) else hit
        return self.start(shot) + t if t >= 0 else self.end(shot) + t

    def lamps(self, shot, them):
        """[(metres away, click, hum)] of the tubes that wake in a shot: the clip's own times, if it has as many"""
        own = self.shots[shot]["marks"].get("lamps", [])
        return [(m, o["click"], o.get("hum", o["click"] + 0.22)) for (m, _, _), o in zip(them, own)] if len(own) == len(them) else [tuple(q) for q in them]


# ------------------------------------------------------------------------------------------------ long files, a piece at a time
def measure(x):
    """LUFS of the whole, the 0.4 s and the 3 s curve (every 0.1 s), the true peak: as in engine.py, but a film needs no gigabytes."""
    hop, piece = SR // 10, SR * 10
    a = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585])
    b = ([1, -2, 1], [1, -1.99004745483398, 0.99007225036621])
    za, zb, e, top = np.zeros((2, 2)), np.zeros((2, 2)), [], [float(np.abs(x[i:i + piece]).max()) for i in range(0, len(x), piece)]
    for i in range(0, len(x), piece):
        y, za = sg.lfilter(*a, x[i:i + piece].astype(np.float64), axis=0, zi=za)
        y, zb = sg.lfilter(*b, y, axis=0, zi=zb)
        y = (y ** 2).sum(1)
        e.append(np.add.reduceat(y, np.arange(0, len(y), hop)))
    c = np.concatenate([[0], np.cumsum(np.concatenate(e))])
    curve = lambda k: -0.691 + 10 * np.log10((c[k:] - c[:-k]) / (k * hop) + 1e-12)
    mom, short = curve(4), curve(30)
    g, back = mom[mom > -70], lambda v: float(-0.691 + 10 * np.log10(np.mean(10 ** ((v + 0.691) / 10))))
    tp = max(E.true_peak(x[i * piece:(i + 1) * piece]) for i, v in enumerate(top) if v >= 0.5 * max(top))
    return (back(g[g > back(g) - 10]) if len(g) else -99.0), mom, short, tp


def clicks(x):
    p, lap, out = SR * 20, SR // 5, []
    for i in range(0, len(x), p):                                         # what the filter does at a piece's own beginning is not a click
        j = max(0, i - lap)
        out += [round(j / SR + t, 2) for t in E.clicks(x[j:i + p]) if t > 0.1 or j == 0]
    return out


def save(f, x):
    """24-bit WAV, sent in pieces and put in its place when it is complete."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", "-f", "wav", f + ".part"], stdin=subprocess.PIPE)
    for i in range(0, len(x), SR * 10):
        p.stdin.write(x[i:i + SR * 10].tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"{f}: not written")
    os.replace(f + ".part", f)


# ------------------------------------------------------------------------------------------------ the four parts
def music(C, cues, which, talk):
    """music and tune. Each cue has its own two levels: where nobody speaks, and under the words."""
    parts = dict(music=np.zeros((C.n, 2), np.float32), tune=np.zeros((C.n, 2), np.float32))
    shut, rep = gate(steps(C.c), C.no_music), []
    for c, me, stems, i, r in score.play(C.T, which, cues["music"]):
        loud, low = cues["music"][c["name"]]
        g = E.amp((low - loud) * talk) * shut
        for s, x in stems.items():
            put(parts["tune" if s == "melody" else "music"], times(x, g, i), i)
        rep.append(r)
        print(f"  {r['cue']:12s} {r['start']:6.1f}-{r['end']:6.1f}  {loud} / {low}   loudest 3 s {r['loudest_3s']}" + (f"   CLICKS {r['clicks']}" if r["clicks"] else ""), flush=True)
    return parts, rep


def sound(name, lack):
    f = os.path.join(SFX, name + ".flac")
    if os.path.exists(f):
        return E.read(f)
    lack.add(name)
    return None


def rooms(C, cues, talk, lack):
    """Every shot has the room tones of its place and light; at a cut one goes over into the other at equal power."""
    n, level = steps(C.c), {}
    under = np.zeros(n)
    for s in C.c["shots"]:
        a, b = int(round(C.start(s["id"]) * CR)), int(round(C.end(s["id"]) * CR))
        if s["place"] == "real":
            continue
        row = next(({} if len(x) < 4 else x[3] for x in cues["rooms"] if len(x) == 4 and x[0] == s["place"] and re.search(x[1], s.get("state") or "") and re.search(x[2], s["cam"])), None)
        if row is None:
            print(f"  no room tone for {s['place']} / {s['cam']} ({s['id']}): write one in cues.json")
            row = {"amb_record": -44}
        for bed, db in row.items():
            level.setdefault(bed, np.zeros(n))[a:b] = E.amp(db)
    for a, b in C.recordings:
        under[int(a * CR):int(b * CR)] = 1
    w = np.hanning(int(0.4 * CR) + 2)[1:-1]
    w /= w.sum()
    under = np.convolve(under, w, "same")
    all_ = E.amp(-cues["dip"]["rooms_db"] * talk * (1 - under) - cues["dip"]["rooms_under_a_recording_db"] * under) * gate(n, C.nothing, 0.04, 0.01)
    part, used = np.zeros((C.n, 2), np.float32), {}
    for bed, g in level.items():
        x = sound(bed, lack)
        if x is None:
            continue
        x = x * np.float32(E.amp(-E.lufs(x)[0]))                          # now it is at 0 LUFS, and the curve says how loud
        g = np.sqrt(np.convolve(np.concatenate([np.full(len(w), g[0]), g, np.full(len(w), g[-1])]) ** 2, w, "same")[len(w):-len(w)])
        for shot, maker, _, them in (q for q in cues["live"] if len(q) == 4):
            if maker == "lamps" and bed == "amb_tubes" and shot in C.shots:       # the hum comes with the lamps
                i, j = int(round(C.start(shot) * CR)), int(round(C.end(shot) * CR))
                t, own = np.arange(j - i) / CR, C.lamps(shot, them)
                g[i:j] *= np.sqrt(sum(ease((t - h) / 0.5) / m for m, _, h in own) / sum(1 / m for m, _, _ in own))
        for shot, mark, plus, name in (q for q in cues["stops"] if len(q) == 4):
            if name == bed and (t := C.when(shot, mark, plus)) is not None:
                g *= gate(n, [(t, C.end(shot) + 0.25)], 0.008, 0.01)
        on = np.flatnonzero(np.diff(np.concatenate([[0], g > 1e-6, [0]])))
        used[bed] = round(float((g > 1e-6).sum() / CR), 1)
        for a, b in zip(on[::2], on[1::2]):
            i, j = a * SR // CR, min(C.n, b * SR // CR)
            y = x[np.arange(i, j) % len(x)].astype(np.float32)
            put(part, times(y, g * all_, i), i)
    r = np.random.default_rng(1601)                                       # and air, so that it is never the silence of a file with nothing in it
    air = r.standard_normal((SR * 20, 2)).astype(np.float32)
    air = E.sg.sosfilt(E.sg.butter(1, [60, 1600], "bandpass", fs=SR, output="sos"), air, axis=0).astype(np.float32)
    air *= np.float32(E.amp(cues["air"] - E.lufs(air)[0]))
    own = gate(n, C.nothing + [(C.start(s["id"]), C.end(s["id"])) for s in C.c["shots"] if s["place"] == "real"], 0.04, 0.01)
    for i in range(0, C.n, len(air)):
        put(part, times(air[:C.n - i].copy(), own, i), i)
    for e in (slice(0, SR // 8), slice(C.n - 1, C.n - 1 - SR // 4, -1)):  # the film's first and last moment
        part[e] *= ease(np.linspace(0, 1, len(part[e]))).astype(np.float32)[:, None]
    return part, used


def live(C, shot, maker, them):
    """A sound that is made for the cut, because the picture sets its times. -> samples, second of the film of its first one"""
    r, T = np.random.default_rng([1601, *shot.encode()]), C.end(shot) - C.start(shot)
    if maker == "lamps":
        return made.lamps(r, C.lamps(shot, them), T), C.start(shot)
    if maker == "car_arrive":                                             # the shares of the shot: arrive() in scenes/stages/drive_night_move.py
        return made.car_arrive(r, 0.676 * T, 0.845 * T, before=1.3), C.start(shot) - 1.3
    raise SystemExit(f"cues.json: no live sound {maker}")


def effects(C, cues, talk, lack):
    part, placed = np.zeros((C.n, 2), np.float32), []
    g = E.amp(-cues["dip"]["effects_db"] * talk) * gate(steps(C.c), C.room_only, 0.12, 0.01)
    todo = [(shot, None, None, maker, db, them) for shot, maker, db, them in (q for q in cues["live"] if len(q) == 4)] + [q for q in cues["effects"] if len(q) == 6]
    for shot, mark, plus, name, db, lies in todo:
        if shot not in C.shots:
            continue
        x, t = live(C, shot, name, lies) if plus is None else (sound(name, lack), C.when(shot, mark, plus))
        if x is None:
            continue
        pad = np.concatenate([x, np.zeros((max(0, SR // 2 - len(x)), 2), x.dtype)])
        x = x * np.float32(E.amp(db - float(E.lufs(pad)[1].max())))
        x = E.limiter(x, cues["effects_peak"])[0].astype(np.float32)      # a strike is heard by its body, not by its first sample
        i = int(round(t * SR)) - (int(np.argmax(np.abs(x).max(1))) if lies == "peak" else 0)
        hit = [(round(a, 2), round(b, 2)) for a, b in C.room_only if i / SR < b and (i + len(x)) / SR > a + 0.02]
        put(part, times(x.copy(), g, i), i)
        placed.append(dict(sound=name, shot=shot, at=round(t, 3), by="the cut" if plus is None else mark if mark in C.shots[shot]["marks"] else "cues.json", **({"cut_short_by": hit} if hit else {})))
    return part, placed


# ------------------------------------------------------------------------------------------------ checks
def peak(x, a, b):
    y = x[int(a * SR):int(b * SR)]
    return round(float(E.db(np.abs(y).max())), 1) if len(y) else -200.0


def look(name, x, C):
    """What is heard where nothing should be."""
    bad = []
    spans = dict(music=C.no_music, tune=C.no_music, effects=C.room_only, rooms=C.nothing)[name]
    for a, b in spans:
        p = peak(x, a + 0.02, b - 0.02)
        if p > (-66 if name != "rooms" else -80):
            bad.append(f"{name}: {p} dB between {a:.2f} and {b:.2f} s, where there should be none")
    c = clicks(x)
    if c and name != "effects":
        bad.append(f"{name}: clicks at {c[:6]} s")
    return bad


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--cut", default=os.path.join(ROOT, "edit/cut.json"))
    a.add_argument("--out", default=os.path.join(ROOT, "out/score/stems_voice"))
    a.add_argument("--tune", default="carol", choices=["carol", "lullaby"])
    a.add_argument("--only", help="some of the parts: music (with the tune), effects, rooms; the others stay as they are, if they belong to this cut")
    a = a.parse_args()
    t0, C, cues, lack = time.time(), Cut(a.cut), json.load(open(os.path.join(ROOT, "audio/cues.json"), encoding="utf8")), set()
    os.makedirs(a.out, exist_ok=True)
    book = os.path.join(a.out, "stems.json")
    rows = [[r["id"], r["t"], r["said"], r["end"]] for r in C.c["rows"]]
    old = json.load(open(book)) if os.path.exists(book) else {}
    same = old.get("rows") == rows and old.get("frames") == C.c["frames"]
    only = set(a.only.split(",")) if a.only and same else {"music", "effects", "rooms"}
    now = dict(film=C.c["film"], frames=C.c["frames"], fps=C.c["fps"], rate=SR, tune=a.tune if "music" in only else old["tune"], cut=os.path.relpath(a.cut, ROOT), rows=rows,
               parts=dict(old.get("parts", {})), cues=old.get("cues"), effects=old.get("effects"), rooms=old.get("rooms"), wrong=[w for w in old.get("wrong", []) if w.split(":")[0] not in
               (only | {"tune"} if "music" in only else only)] if same else [])
    talk = dip(C.c, cues["dip"])

    def keep(name, x):
        save(os.path.join(a.out, name + ".wav"), x)
        I, _, short, tp = measure(x)
        now["parts"][name] = dict(file=name + ".wav", start=0, seconds=round(len(x) / SR, 4), lufs=round(I, 1), loudest_3s=round(float(short.max()), 1), true_peak=round(tp, 1))
        now["wrong"] += look(name, x, C)
        print(f"{name}.wav  {now['parts'][name]}", flush=True)
    if "music" in only:
        p, now["cues"] = music(C, cues, a.tune, talk)
        for name in ("music", "tune"):
            keep(name, p.pop(name))
    if "rooms" in only:
        x, now["rooms"] = rooms(C, cues, talk, lack)
        keep("rooms", x)
    if "effects" in only:
        x, now["effects"] = effects(C, cues, talk, lack)
        keep("effects", x)
    now["not_made_yet"] = sorted(lack)
    with open(book + ".part", "w", encoding="utf8") as f:
        f.write("{\n" + ",\n".join(f" {json.dumps(k)}: " + ("[\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in v) + "\n ]" if isinstance(v, list) and v else json.dumps(v, ensure_ascii=False)) for k, v in now.items()) + "\n}\n")
    os.replace(book + ".part", book)
    print(f"{a.out}: {C.c['frames']} frames, {time.time() - t0:.0f} s, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB at most" + (f"; not made yet: {', '.join(sorted(lack))}" if lack else "") + ("\nWRONG\n  " + "\n  ".join(now["wrong"]) if now["wrong"] else "; nothing where nothing should be"))


if __name__ == "__main__":
    main()
