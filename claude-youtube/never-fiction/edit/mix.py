#!/usr/bin/env python3
"""The sound of the film: the narrator and the real voices over the four parts that audio/tools/parts.py makes, one last gain, the limiter.

    import mix; wav, notes = mix.make(cut, t0, t1, "out/film/sound/name")   48 kHz, 24 bit, exactly as long as the frames from t0 to t1
    <gfx python> edit/mix.py [--as-planned]                            only the sound of the whole film -> out/film/sound/whole.m4a

The narrator      his takes where edit/cut.json puts them: 70 Hz high-pass, the de-esser of audio/vo/tools, one gain for all lines (-18 LUFS, from
                  both speakers).
                  Never stretched, compressed or equalised. A line that is not recorded yet is silence of its length.
Real recordings   as they are: one gain each (-18 LUFS), a soft start and end.
The parts         out/score/stems/{music,tune,effects,rooms}.wav, laid at their own levels. The dips under the voices, the silences and the
                  rises in the pauses are in them already; nothing is dipped here. What belongs to an older cut is reported.
The last gain     -14 LUFS over the whole film, true peak in the AAC not above -1.5 dBTP. As long as voices are missing it is the gain the
                  finished film will have (+4 dB), so that music alone is not blown up to the loudness of a film.
The whole film is mixed once and kept; a part of it is cut out of that, so a test sounds as the film does.
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import numpy as np  # noqa: E402

SR, FPS = 48000, 24
VOICE, FILM, PEAK = -18.0, -14.0, -1.5                               # LUFS, LUFS, dBTP
PARTS = ("rooms", "effects", "music", "tune")
VERSION = 3
P = lambda *a: os.path.join(ROOT, *a)


def earlier():
    """The measuring and limiting of the film before this one."""
    f = P("..", "521-days-missing/audio/tools/mix.py"); s = importlib.util.spec_from_file_location("mix_of_521", f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


O = earlier()


def loud(x):
    """LUFS as it is heard: a mono voice comes out of both speakers, 3 dB more than ffmpeg gives one channel."""
    return O.measure(x)[0] + (3.01 if x.ndim == 1 else 0)


def elsewhere(cut, d):
    """The rows that lie somewhere else in the cut that the parts in folder d were made for; None: no parts there."""
    f = os.path.join(d, "stems.json")
    if not os.path.exists(f): return None
    was = {q[0]: q[1:] for q in json.load(open(f, encoding="utf8")).get("rows", [])}
    return [r["id"] for r in cut["rows"] if r["id"] not in was or max(abs(a - b) for a, b in zip(was[r["id"]], (r["t"], r["said"], r["end"]))) > .021]


def folder(cut):
    """The parts that fit this cut best: out/score/stems, or another folder beside it (stems_voice: made for the recorded narrator)."""
    if os.environ.get("STEMS"): return os.environ["STEMS"]
    if cut.get("as_planned"): return P("out/score/stems_planned")
    there = [(len(off), name) for name in ("stems", "stems_voice") for off in [elsewhere(cut, P("out/score", name))] if off is not None]
    return P("out/score", min(there)[1] if there else "stems")


def spoken(cut, without=()):
    """[(row, when its first word begins, when its last word ends)] on the film's clock. A take has a little silence round its words: where they really begin is heard in the file."""
    o = []
    for r in cut["rows"]:
        if r["id"] in without or not r.get("file") or r["kind"] == "t": continue
        a, b = r["t"], r["said"]
        if r.get("voice") == "take":
            y = O.ff_read(P(r["file"])); y = y.mean(1) if y.ndim > 1 else y; w = SR // 100; e = np.sqrt((y[:len(y) // w * w].reshape(-1, w) ** 2).mean(1)); on = np.flatnonzero(e > e.max() * .01)
            if len(on): a, b = r["t"] + on[0] / 100, r["t"] + (on[-1] + 1) / 100
        o.append((r["id"], a, b))
    return o


def gentle(cut, t0, t1, start, end, without=()):
    """The soft start and end of a piece from t0 to t1, made so short that no word lies in them (5 ms is left, against a click), and what was changed."""
    told = []
    for i, a, b in spoken(cut, without):
        if b <= t0 or a >= t1: continue
        room = max(.005, round(float(a - t0) - .01, 3))
        if start > room: told.append(f"soft start {start:.3g} s cut to {room:.3g} s: the first word of {i} begins {max(a - t0, 0):.2f} s into the piece"); start = room
        room = max(.005, round(float(t1 - b) - .01, 3))
        if end > room: told.append(f"soft end {end:.3g} s cut to {room:.3g} s: the last word of {i} ends {max(t1 - b, 0):.2f} s before the end of the piece"); end = room
    return start, end, told


def narrator(cut, n, say, without=()):
    """All takes on one mono track, or None."""
    x, had = np.zeros(n, np.float32), 0
    for r in cut["rows"]:
        if r.get("voice") != "take": continue
        if r["id"] in without: say(f"{r['id']}: silent in this copy"); continue
        y = O.ff_read(P(r["file"]))
        if abs(len(y) / SR - (r["said"] - r["t"])) > .05: say(f"{r['id']}: the take is {len(y) / SR:.2f} s long, its list says {r['said'] - r['t']:.2f} s")
        O.put(x, O.edges(y), r["t"]); had += 1
    if not had: return None
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "highpass=f=70:poles=2", "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True).stdout, np.float32)[:n]
    sys.path.insert(0, P("audio/vo/tools"))
    from deess import deess
    x = deess(x, SR)[0].astype(np.float32)
    return x * O.db2(VOICE - loud(x))


def without_room(cut, d, late):
    """{part: (from, gain)}: what gives the music and the rooms back the level they give up for the rows in `late`. A piece that is shown on its own ends
    before those words: nothing has to make room for them there. Reckoned with the sound lane's own curves (audio/tools/parts.py), so it is exact."""
    s = importlib.util.spec_from_file_location("sound_parts", P("audio/tools/parts.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    cues = json.load(open(P("audio/cues.json"), encoding="utf8")); book = json.load(open(os.path.join(d, "stems.json"), encoding="utf8"))
    quiet = m.dip(dict(cut, rows=[r for r in cut["rows"] if r["id"] not in late]), cues["dip"]) - m.dip(cut, cues["dip"]); t0 = next(r["t"] for r in cut["rows"] if r["id"] in late)
    now = max((c for c in book.get("cues") or [] if c["start"] <= t0 < c["end"]), key=lambda c: c["start"], default=None)
    db = {"rooms": -cues["dip"]["rooms_db"], "effects": -cues["dip"]["effects_db"]}
    if now: loud_, low = cues["music"][now["cue"]]; db["music"] = db["tune"] = low - loud_
    return {p: O.db2(v * quiet) for p, v in db.items()}, m.CR


def parts(cut, n, say, late=()):
    """The four parts together, and what is wrong with them."""
    d, bus = folder(cut), np.zeros((n, 2), np.float32); f = os.path.join(d, "stems.json")
    made = json.load(open(f, encoding="utf8")) if os.path.exists(f) else None
    if made is None: say(f"no music, effects and rooms yet ({os.path.relpath(d, ROOT)})"); return bus
    off = elsewhere(cut, d)
    if off: say(f"music, effects and rooms were made for an older cut: {len(off)} rows lie elsewhere now, the first is {off[0]}. Run audio/tools/parts.py --out out/score/stems_voice")
    for w in made.get("wrong", []): say("the sound lane's own check: " + w)
    if made.get("not_made_yet"): say("sounds that are not made yet: " + ", ".join(made["not_made_yet"]))
    back, rate = without_room(cut, d, late) if late else ({}, 1)
    for p in PARTS:
        f = os.path.join(d, p + ".wav")
        if not os.path.exists(f): say(f"no {p}.wav"); continue
        x = O.ff_read(f, ch=2); m = min(n, len(x))
        if p in back:
            g = back[p]; on = np.flatnonzero(np.abs(g - 1) > 1e-6)
            if len(on): a, b = on[0] * SR // rate, min(m, (on[-1] + 1) * SR // rate); x = x.copy(); x[a:b] *= np.interp(np.arange(a, b) * (rate / SR), np.arange(len(g)), g).astype(np.float32)[:, None]
        bus[:m] += x[:m]
        if abs(len(x) - n) > 2 and not off: say(f"{p}.wav is {len(x) / SR:.2f} s long, the film {n / SR:.2f} s")
        if not np.abs(x).max() > 1e-5: say(f"{p}.wav is silent")
    return bus


def key(cut, without=(), late=()):
    def st(f):                                                        # what is in them, not when they were written: parts that come out the same need no new mix
        if not os.path.exists(f): return [f]
        with open(f, "rb") as h: return [os.path.basename(f), hashlib.file_digest(h, "sha1").hexdigest()]
    files = [P(r["file"]) for r in cut["rows"] if r.get("file")] + [P(r["clip"]["file"]) for r in cut["rows"] if r.get("clip")] + [os.path.join(folder(cut), x) for x in [p + ".wav" for p in PARTS] + ["stems.json"]]
    return hashlib.sha1(json.dumps([VERSION, VOICE, FILM, PEAK, cut["frames"], [[r["id"], r["t"], r["said"], r.get("voice"), r.get("clip")] for r in cut["rows"]], [st(f) for f in files], sorted(without), *([["nothing makes room for", *sorted(late)]] if late else [])], sort_keys=True).encode()).hexdigest()


def whole(cut, without=(), late=()):
    """The film's sound from its first to its last frame -> wav, and a report beside it. Made again only if something in it has changed."""
    d = P("out/film/sound"); os.makedirs(d, exist_ok=True); name = ("whole_planned" if cut.get("as_planned") else "whole") + "".join("_without_" + i for i in sorted(without)) + ("_piece" if late else "")
    wav, rep, k = os.path.join(d, name + ".wav"), os.path.join(d, name + ".json"), key(cut, without, late)
    if os.path.exists(wav) and os.path.exists(rep) and json.load(open(rep)).get("key") == k: return wav, json.load(open(rep))
    notes = []; say = notes.append; n = cut["frames"] * SR // FPS
    bus = parts(cut, n, say, late); v = narrator(cut, n, say, without); told = {"parts_lufs": round(O.measure(bus)[0], 1)}
    speech = np.zeros((n, 2), np.float32)
    if v is not None: speech += v[:, None]; told["narrator_lufs"] = round(loud(v), 1)
    for r in cut["rows"]:
        if r.get("voice") != "real": continue
        c = r["clip"]; x = O.edges(O.ff_read(P(c["file"]), c["from"], c["to"] - c["from"], ch=2), .012, .045); l = loud(x); g = VOICE - l
        if g > 20: say(f"{r['id']}: the recording is very quiet ({l:.0f} LUFS); raised by 20 dB, not {g:.0f}"); g = 20.0
        O.put(speech, x * O.db2(g), r["t"])
    missing = [r["id"] for r in cut["rows"] if r["kind"] in "nqv" and r.get("voice") not in ("take", "real")]
    bus += speech; told["under_the_voices_db"] = None
    if speech.any():                                                  # how far everything else lies under the words
        h = int(.4 * SR); m = n // h; rms = lambda a: 10 * np.log10((a[:m * h].reshape(m, -1).astype(np.float64) ** 2).mean(1) + 1e-12); s, a = rms(speech), rms(bus - speech); on = s > s.max() - 20
        told["under_the_voices_db"] = round(float(np.median(s[on] - a[on])), 1)
    del speech, v
    tmp = wav + ".f32"; bus.tofile(tmp); before = O.measure(bus)[0]; del bus
    gain, lim = (FILM - VOICE) if missing else FILM - before, .79
    for again in range(8):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp, "-af", f"volume={gain:.2f}dB,alimiter=limit={lim}:attack=3:release=60:level=false:asc=true:latency=true,aresample=192000,alimiter=limit={lim}:attack=1:release=30:level=false:latency=true,aresample={SR}", "-c:a", "pcm_s24le", wav], check=True)
        i, lra, tp = O.measure_file(wav)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-movflags", "+faststart", wav[:-3] + "m4a"], check=True)
        _, _, ta = O.measure_file(wav[:-3] + "m4a"); good = missing or abs(i - FILM) <= .2
        if good and ta <= PEAK: break
        if not good: gain += FILM - i
        if ta > PEAK: lim *= O.db2(PEAK - ta - .2)
    os.remove(tmp)
    told.update(key=k, lufs=round(i, 1), range_lu=round(lra, 1), true_peak_aac=round(ta, 2), gain_db=round(gain, 2), voices_missing=len(missing), notes=notes)
    if not missing and abs(i - FILM) > .2: notes.append(f"{i:.1f} LUFS instead of {FILM}")
    json.dump(told, open(rep, "w"), indent=1)
    return wav, told


def make(cut, t0, t1, out, without=(), late=()):
    """The sound of the frames from t0 to t1 -> file, and what is not right about it yet. `late`: rows that the piece ends before, so nothing makes room for them."""
    os.makedirs(os.path.dirname(out), exist_ok=True); src, told = whole(cut, without, late); n = round((t1 - t0) * FPS) * SR // FPS; a = round(t0 * FPS) * SR // FPS
    print("sound: " + ", ".join(f"{k} {v}" for k, v in told.items() if k not in ("key", "notes")) + "".join(f"\n   {x}" for x in told["notes"]), flush=True)
    if a == 0 and n == cut["frames"] * SR // FPS: return src, told["notes"]
    f = out + ".wav"; fade = f"afade=t=in:d=0.01,afade=t=out:st={n / SR - .03:.4f}:d=0.03"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"atrim=start_sample={a}:end_sample={a + n},asetpts=PTS-STARTPTS,{fade}", "-c:a", "pcm_s24le", f], check=True)
    return f, told["notes"]


if __name__ == "__main__":
    planned = "--as-planned" in sys.argv
    subprocess.run([sys.executable, os.path.join(HERE, "cut.py")] + (["--as-planned"] if planned else []), check=True)
    c = json.load(open(P("out/edit/cut_planned.json") if planned else os.path.join(HERE, "cut.json")))
    print(make(c, 0, c["frames"] / FPS, P("out/film/sound/whole"))[0])
