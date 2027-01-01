#!/usr/bin/env python3
"""One finished clip on its own, to be looked at: its whole length, one unbroken stretch of Maria's tune (version A, the violin) and the room or night air
of that place, soft in and out. No narrator, no effects. This sound is only for the piece on its own; the film's own stays as it is.

    <gfx python> edit/single.py 4.20a [NAME]       -> out/send/The candle.mp4, The candle - phone.mp4, The candle.png

In the film a piece of music may end or change under a shot; alone, that sounds like a fault. So the tune comes from its own recording (out/score/
sketch_A2_carol.wav, a bar is 4.545 s, the tune begins at 9.09 s). "from": the stretch begins there. "to": it ends there, on the long note of a phrase.
"""
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cut as C  # noqa: E402
import film as F  # noqa: E402

P, TUNE = C.P, "out/score/sketch_A2_carol.wav"
LOUD, ROOM, PEAK = -20.0, -41.0, .79                                 # LUFS of the whole piece and of the room in it
IN, OUT = .8, 1.4                                                     # seconds in which the sound comes and goes
NAMES = {"4.20a": "The candle", "3.08c": "The car window"}
WHERE = {"4.20a": ("from", 76.35), "3.08c": ("to", 18.15)}           # the last four notes, the last one ringing out; the first phrase


def main():
    import mix
    import numpy as np
    O, SR = mix.O, mix.SR
    sid = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else NAMES.get(sid, f"Shot {sid}"); clip = P(f"out/clips/{sid}.mp4")
    if not os.path.exists(clip): raise SystemExit(f"{clip} is not there yet")
    subprocess.run([sys.executable, os.path.join(HERE, "cut.py"), "--quiet"], check=True)
    cut = C.load(os.path.join(HERE, "cut.json")); s = next((x for x in cut["shots"] if x["id"] == sid), None)
    if s is None: raise SystemExit(f"{sid} is not in the cut")
    n = F.frames_in(clip); t0 = s["start"] / F.FPS; sec = n / F.FPS; t1 = t0 + sec; m = n * SR // F.FPS
    for r in cut["rows"]:                                             # nobody speaks here, so the room does not duck
        if r["kind"] in "nqv" and r["t"] < t1 and r["said"] > t0: r["kind"] = "b"
    for x in cut["shots"]:                                            # a clip longer than its shot keeps its own room
        if s["start"] < x["start"] < t1 * F.FPS: x.update({k: s.get(k) for k in ("place", "cam", "state")})
    cut["silences"] = [q for q in cut["silences"] if q["to"] <= t0 or q["from"] >= t1]
    d = P("out/score/stems_single"); os.makedirs(d, exist_ok=True); own = os.path.join(d, "cut.json"); json.dump(cut, open(own, "w"))
    subprocess.run([sys.executable, P("audio/tools/parts.py"), "--cut", own, "--out", d, "--only", "rooms"], check=True, stdout=subprocess.DEVNULL)
    room = O.ff_read(os.path.join(d, "rooms.wav"), t0, sec, ch=2)[:m]; how, at = WHERE.get(sid, ("to", 18.15)); a = at if how == "from" else max(0.0, at - sec)
    tune = O.ff_read(P(TUNE), a, sec, ch=2)[:m]
    if min(len(room), len(tune)) < m - 64: raise SystemExit(f"{sid}: the clip is {sec:.1f} s long, the room has {len(room) / SR:.1f} s and the tune {len(tune) / SR:.1f} s from {a:.1f} s on")
    fit = lambda x: np.pad(x, ((0, m - len(x)), (0, 0)))
    x = fit(tune) * O.db2(LOUD - O.measure(tune)[0]) + fit(room) * O.db2(ROOM - O.measure(room)[0])
    i, o = round(IN * SR), round(OUT * SR); g = np.ones(m, np.float32); up = np.linspace(0, np.pi / 2, i, dtype=np.float32); g[:i] = np.sin(up) ** 2; g[-o:] *= np.cos(np.linspace(0, np.pi / 2, o, dtype=np.float32)) ** 2
    wav = P("out/film/sound", f"single_{sid}.wav"); os.makedirs(os.path.dirname(wav), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"alimiter=limit={PEAK}:attack=3:release=60:level=false:latency=true", "-c:a", "pcm_s24le", wav], input=(x * g[:, None]).astype(np.float32).tobytes(), check=True)
    out = P("out/send", name + ".mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
    F.join([clip], wav, out); F.phone(out, out[:-4] + " - phone.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sec * .5:.3f}", "-i", out, "-frames:v", "1", out[:-4] + ".png"], check=True)
    l, _, tp = O.measure_file(out); print(f"{out}: {F.frames_in(out)} frames, {sec:.2f} s, sound {l:.1f} LUFS, peak {tp:.1f} dBTP, the tune from {a:.2f} to {a + sec:.2f} s")


if __name__ == "__main__": main()
