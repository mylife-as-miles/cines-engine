#!/usr/bin/env python3
"""The film's sound without its voices, in four parts that lie ready for the edit's mixer (edit/mix.py).

    /root/venv-gfx/bin/python audio/tools/parts.py [--cut edit/cut.json] [--out out/score/stems] [--tune carol|lullaby] [--only rooms,effects]
        -> music.wav     the clock, the low line, strings: everything but her tune
           tune.wav      Maria's tune, and the soft piano under it
           effects.wav   what happens in the picture
           rooms.wav     how every place sounds when nothing happens
           stems.json    the cut they were made for (frames, and every row as [id, t, said, end]), levels, what is missing, what is wrong

All four: 48 kHz, 24 bit, stereo, from the film's first frame, exactly as long as the cut. They are at their last levels against
voices at -18 LUFS and already dipped wherever a row speaks (also where it is not recorded yet), so the mixer adds the voices, one
gain and the limiter, and moves nothing. Everything comes from the cut: times, places, lights, marks. Levels, room tones and effects are in
../cues.json; the music is ../score/score.py; the sounds are ../sfx/plan.json and sfx.py. Music that has not moved is not played again.

It keeps to the cut's silences: "no music" has neither music nor tune, "room" has only the rooms. In the last half second before the
cut to gold (4.12) there is nothing at all. Under a real recording there is never music and never an effect.
"""
import argparse
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "audio/score"), HERE]
sys.dont_write_bytecode = True
import engine as E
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
    """0 where nobody speaks, 1 under the words, and the way between."""
    t, y = np.arange(steps(cut)) / CR, np.zeros(steps(cut))
    for a, b in spoken(cut, d["merge"]):
        i, j = max(0, int((a - 1) * CR)), int((b + 1) * CR)
        y[i:j] = np.maximum(y[i:j], ease((t[i:j] - a + d["before"]) / d["down"]) * (1 - ease((t[i:j] - b) / d["up"])))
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

    def when(self, shot, mark, plus):
        """second of the film of a mark of a shot; without that mark, so many seconds from the shot's start"""
        if shot not in self.shots:
            return None
        m = self.shots[shot].get("marks", {})
        hit = m.get(mark, next((v for k, v in m.items() if mark and mark in k), None))
        return self.start(shot) + (plus if hit is None else hit if isinstance(hit, (int, float)) else hit[0])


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


def effects(C, cues, talk, lack):
    part, placed = np.zeros((C.n, 2), np.float32), []
    g = E.amp(-cues["dip"]["effects_db"] * talk) * gate(steps(C.c), C.room_only, 0.12, 0.01)
    for shot, mark, plus, name, db, lies in (q for q in cues["effects"] if len(q) == 6):
        t, x = C.when(shot, mark, plus), sound(name, lack)
        if t is None or x is None:
            continue
        pad = np.concatenate([x, np.zeros((max(0, SR // 2 - len(x)), 2), x.dtype)])
        x = x * np.float32(E.amp(db - float(E.lufs(pad)[1].max())))
        x = E.limiter(x, cues["effects_peak"])[0].astype(np.float32)      # a strike is heard by its body, not by its first sample
        i = int(round(t * SR)) - (int(np.argmax(np.abs(x).max(1))) if lies == "peak" else 0)
        hit = [(round(a, 2), round(b, 2)) for a, b in C.room_only if i / SR < b and (i + len(x)) / SR > a + 0.02]
        put(part, times(x.copy(), g, i), i)
        placed.append(dict(sound=name, shot=shot, at=round(t, 3), mark=mark if any(mark in k for k in C.shots[shot].get("marks", {})) else None, **({"cut_short_by": hit} if hit else {})))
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
    c = E.clicks(x)
    if c and name != "effects":
        bad.append(f"{name}: clicks at {c[:6]} s")
    return bad


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--cut", default=os.path.join(ROOT, "edit/cut.json"))
    a.add_argument("--out", default=os.path.join(ROOT, "out/score/stems"))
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
        f = os.path.join(a.out, name + ".wav")
        E.write(f + ".part.wav", x)
        os.replace(f + ".part.wav", f)
        I, mom, short = E.lufs(x)
        now["parts"][name] = dict(file=name + ".wav", start=0, seconds=round(len(x) / SR, 4), lufs=round(I, 1), loudest_3s=round(float(short.max()), 1), true_peak=round(float(E.true_peak(x)), 1))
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
    print(f"{a.out}: {C.c['frames']} frames, {time.time() - t0:.0f} s" + (f"; not made yet: {', '.join(sorted(lack))}" if lack else "") + ("\nWRONG\n  " + "\n  ".join(now["wrong"]) if now["wrong"] else "; nothing where nothing should be"))


if __name__ == "__main__":
    main()
