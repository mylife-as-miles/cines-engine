"""Everything that is finished, as one video on one clock: the opening, chapter one to 1.05, and the later scenes with the author's recordings.
    <gfx python> edit/sofar.py [check]        -> out/film/sofar.mp4 and sofar_phone.mp4
A scene of gfx/story or a finished clip follows the other, straight cuts. Narrator and recordings lie at -18 LUFS each, the music goes on unbroken and dips under them."""
import json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + "/edit"); sys.path.insert(0, R + "/gfx/story"); os.chdir(R)
import numpy as np, film as F, mix as X
SR, FPS, O = X.SR, F.FPS, X.O; T = R + "/out/film/sofar_"; V = "out/archive/video/"; BODY, NEWS, COURT = V + "sky_bodycam_nov.mp4", V + "sky_report_dec.mp4", V + "sky_judge_sentence.mp4"
take = lambda row, at=0.0, a=0.0, z=None: dict(k="n", f=f"out/vo/lines/{row.replace('.', '_')}.wav", at=at, a=a, z=z)
real = lambda f, a, z, at=0.0: dict(k="r", f=f, a=a, z=z, at=at)
# picture (story/<scene> or a clip), frames, voices, sounds of our own (kind, second, dB)
PLAN = [
    ("story/half_past", 127, [take("0.01", .25)], [("open", 1.25, -25)]),
    ("0.02a", 117, [take("0.02", .655)], []),
    ("story/no_idea", 90, [take("0.04", .16, 1.50)], [("slide", .6, -28), ("set", 1.75, -30)]),
    ("0.05a", 93, [take("0.05", .01)], []), ("0.05b", 46, [], []),
    ("story/check_out", 102, [real(BODY, 50.2, 53.5, .35)], [("pluck", .0, -31)]),
    ("0.07a", 156, [], []),
    ("story/maria", 153, [take("1.01", .15)], [("pluck", 1.95, -33), ("pluck2", 3.5, -34)]),
    ("story/sisters", 208, [take("1.02", .01)], [("pluck", 2.3, -33)]),
    ("story/the_night_she_died", 157, [take("1.03")], [("papers", .0, -24), ("sweep", 4.05, -22)]),
    ("story/better_life", 174, [take("1.04", .01)], []),
    ("story/her_father", 284, [take("1.05", .01)], [("pluck2", 10.5, -33)]),
    ("2.06a", 142, [take("2.06", .02)], []),
    ("story/locker", 206, [take("2.08")], [("shot", 1.7, -25), ("shot", 3.6, -25), ("shot", 5.9, -25)]),
    ("2.10a", 95, [take("2.10", .01)], []),
    ("story/tape", 199, [real(BODY, 29.98, 38.25)], []),
    ("story/attacked", 411, [real(BODY, 40.98, 57.95)], [("slide", 13.3, -31)]),
    ("story/under_arrest", 358, [take("3.17"), take("3.18", 7.5), real(BODY, 60.76, 66.0, 9.55)], [("slide", 1.9, -30), ("slide", 4.6, -31)] + [("tick", 8.3 + .135 * i, -27) for i in range(7)] + [("open", 9.45, -23)]),
    ("3.20a", 59, [take("3.20")], []), ("3.22a", 119, [take("3.22", .02)], []), ("3.22b", 119, [], []),
    ("4.02a", 80, [take("4.02", .02, 0, 3.28)], []),
    ("story/no_comment", 447, [real(NEWS, 0, 18.6)], [("relay", .0, -28)]),
    ("4.06a", 157, [take("4.06")], []),
    ("story/stand_up", 77, [real(COURT, 10.9, 14.1)], []),
    ("story/nightmare", 463, [real(NEWS, 138.62, 157.9)], [("slide", 13.4, -32)]),
    ("story/life", 226, [real(COURT, 104.6, 114.0)], [("slide", 3.5, -30)]),
    ("story/take_down", 34, [real(COURT, 178.45, 179.78)], []),
    ("story/the_rest_of_their_lives", 390, [real(NEWS, 88.93, 104.75)], []),
    ("4.14a", 204, [take("4.14")], []),
    ("4.20a", 141, [take("4.20")], []),
]
frames = [p[1] for p in PLAN]; start = np.r_[0, np.cumsum(frames)]; N = int(start[-1]) * SR // FPS; at = {p[0]: start[i] / FPS for i, p in enumerate(PLAN)}


# ------------------------------------------------------------------------------------------------ small sounds, made here
def band(x, lo, hi):
    f = np.fft.rfft(x, axis=0); w = np.fft.rfftfreq(len(x), 1 / SR); g = 1 / np.sqrt(1 + (lo / np.maximum(w, 1)) ** 6) / np.sqrt(1 + (w / hi) ** 6); return np.fft.irfft(f.T * g, len(x)).T
def made(kind, r):
    n = lambda s: int(s * SR); t = lambda s: np.arange(n(s)) / SR; noise = lambda s: r.standard_normal((n(s), 2))
    if kind in ("slide", "sweep"): L = 1.0 if kind == "slide" else 1.6; u = t(L) / L; e = np.sin(np.pi * np.clip(u, 0, 1)) ** 2 * (1 - u) ** .6; x = band(noise(L), 260, 2600) * e[:, None] + .5 * band(noise(L), 1800, 6500) * (e ** 2)[:, None]; return x
    if kind == "set": q = t(.35); return (np.sin(2 * np.pi * 92 * q) * np.exp(-q * 26) + .25 * np.sin(2 * np.pi * 173 * q) * np.exp(-q * 40))[:, None] * np.ones(2) + band(noise(.35), 300, 1800) * np.exp(-q * 70)[:, None] * .8
    if kind == "shot": q = t(.3); x = np.zeros((n(.3), 2)); x += band(noise(.3), 900, 5200) * np.exp(-q * 95)[:, None]; k = n(.07); x[k:] += .7 * (band(noise(.3), 700, 4200) * np.exp(-q * 80)[:, None])[:-k]; return x
    if kind == "tick": q = t(.12); return (np.sin(2 * np.pi * 1900 * q) * np.exp(-q * 190) + .6 * np.sin(2 * np.pi * 720 * q) * np.exp(-q * 110))[:, None] * np.ones(2) + band(noise(.12), 1500, 6000) * np.exp(-q * 260)[:, None] * .6
    if kind in ("pluck", "pluck2"):
        f, L = (146.8 if kind == "pluck" else 220.0), 2.6; q = t(L); x = sum(np.sin(2 * np.pi * f * k * (1 + .00011 * k * k) * q + k) * np.exp(-q * (1.5 + .9 * k)) / k ** 1.5 for k in range(1, 9)); return (x * np.minimum(q / .004, 1))[:, None] * np.ones(2)
    if kind == "open": L = 1.3; u = t(L) / L; e = np.minimum(u / .55, 1) ** 2 * np.where(u > .55, np.exp(-(u - .55) * 9), 1); return band(noise(L), 60, 520) * e[:, None] * 1.4 + band(noise(L), 700, 2600) * (e ** 2)[:, None] * .22
    if kind == "relay": q = t(.2); return band(noise(.2), 500, 3600) * np.exp(-q * 150)[:, None] + (np.sin(2 * np.pi * 120 * q) * np.exp(-q * 45))[:, None]
    if kind == "papers":
        x = np.zeros((n(3.9), 2))
        for k in range(54): s = made("slide", r)[: n(.34)] * np.hanning(n(.34))[:, None]; i = n(.02 + 3.05 * (k / 54) ** .8); p = r.uniform(.3, .7); x[i:i + len(s)] += s * np.array([1 - p, p]) * r.uniform(.5, 1.1)
        return x
    raise SystemExit(kind)


def seconds(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)


def sound():
    nar, rec, own, told = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32), []; r = np.random.default_rng(12); rows = []
    for i, (name, n, voices, fx) in enumerate(PLAN):
        t0 = start[i] / FPS
        for v in voices:
            L = seconds(v["f"]) - v["a"] if v.get("z") is None else v["z"] - v["a"]; x = O.ff_read(R + "/" + v["f"], v["a"], L, ch=2); told.append([round(t0 + v["at"], 2), round(t0 + v["at"] + len(x) / SR, 2), v["k"], name])
            if v["k"] == "r": k = int(.03 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; k = int(.10 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]; O.put(rec, x * O.db2(-18 - X.loud(x)), t0 + v["at"])
            else: O.put(nar, O.edges(x), t0 + v["at"])
        for kind, t, db in fx: s = made(kind, r).astype(np.float32); s *= O.db2(db) / (np.sqrt((s[np.abs(s).max(1) > np.abs(s).max() * .1] ** 2).mean()) + 1e-9); O.put(own, s, t0 + t)
    nar *= O.db2(-18 - X.loud(nar))
    sys.path.insert(0, "audio/vo/tools"); from deess import deess; m = deess(nar.mean(1).astype(np.float32), SR)[0].astype(np.float32); nar = np.repeat(m[:, None], 2, 1)
    # the music: silent till the title, then one long piece; for her people and the last candle the end of the film's own music
    bed = np.zeros((N, 2), np.float32); a = at["0.07a"]; b = at["story/the_rest_of_their_lives"] - .6; g = int(2.2 * SR)
    def lay(part, src, t0, t1, db, fin, fout):
        i, j = int(t0 * SR), min(int(t1 * SR), N); x = O.ff_read(f"out/score/stems_voice/{part}.wav", src, (j - i) / SR, ch=2)[: j - i].copy(); x *= O.db2(db)
        if fin: k = int(fin * SR); x[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None]
        if fout: k = int(fout * SR); x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]
        bed[i:i + len(x)] += x
    end = N / SR
    for p in ("music", "tune"): lay(p, 860 / FPS, a, b + 2.2, 0, 0, 2.2); lay(p, 13287 / FPS - (end - b), b, end, 0, 2.2, 0)
    lay("rooms", 0.0, 0, at["0.07a"], 0, 0, .3); lay("rooms", 860 / FPS, a - .3, end, -4, .3, 0)
    cut = {s["id"]: s for s in json.load(open("edit/cut.json"))["shots"]}
    for i, (name, n, *_) in enumerate(PLAN):                          # the sounds that belong to a finished shot go with it
        ids = {"story/half_past": "0.01a", "story/sisters": "1.02a", "story/better_life": "1.04a", "story/her_father": "1.05a"}.get(name, name)
        if ids in cut: x = O.ff_read("out/score/stems_voice/effects.wav", cut[ids]["start"] / FPS, n / FPS, ch=2).copy(); k = int(.02 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; O.put(own, x, start[i] / FPS)
    e = np.zeros(N, np.float32)
    for t0, t1, k, _ in told: e[max(0, int((t0 - .25) * SR)):int((t1 + .3) * SR)] = 1.0 if k == "n" else 1.5
    w = int(.5 * SR); c = np.cumsum(np.r_[np.zeros(w // 2), e, np.zeros(w - w // 2)]); d = ((c[w:] - c[:-w])[:N] / w).astype(np.float32); bed *= O.db2(-3.5 * d)[:, None]
    voice = nar + rec; x = voice + bed + own; f = int(1.4 * SR); x[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5).astype(np.float32)[:, None]
    raw, wav = T + "s.f32", T + "s.wav"; x.astype(np.float32).tofile(raw); gain = -14 - O.measure(x)[0]
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=.79:attack=3:release=60:level=false:asc=true:latency=true,aresample={SR}", "-c:a", "pcm_s24le", wav], check=True); m = O.measure_file(wav)
        if abs(m[0] + 14) < .15: break
        gain += -14 - m[0]
    h = int(.4 * SR); q = N // h; rms = lambda a: 10 * np.log10((a[: q * h].reshape(q, -1).astype(np.float64) ** 2).mean(1) + 1e-12); s_, o_ = rms(voice), rms(bed + own); on = s_ > s_.max() - 20
    print("sound: LUFS, range, peak", [round(float(v), 1) for v in m], "gain", round(gain, 1), "music under voices dB", round(float(np.median(s_[on] - o_[on])), 1)); json.dump(told, open(T + "voices.json", "w")); return wav


def main():
    files = []
    for i, (name, n, *_) in enumerate(PLAN):
        src = f"out/{name}.mp4" if name.startswith("story/") else f"out/clips/{name}.mp4"; have = F.frames_in(src)
        if have < n: print("too short", name, have, n); sys.exit(4)
        f = f"{T}{i:02d}.mp4"; key = f"{name} {n} {os.path.getmtime(src)}"; k = f + ".key"
        if not (os.path.exists(f) and os.path.exists(k) and open(k).read() == key):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", str(n), "-an", *F.encoder((1920, 1080)), "-video_track_timescale", "12288", f], check=True); open(k, "w").write(key)
        files.append(f)
    wav = sound(); out = R + "/out/film/sofar.mp4"; F.join(files, wav, out); print(out, F.frames_in(out), int(start[-1]), "%.1f s" % (start[-1] / FPS)); F.phone(out, out[:-4] + "_phone.mp4")
    json.dump([[p[0], int(s)] for p, s in zip(PLAN, start)], open(T + "order.json", "w"))


if __name__ == "__main__": (sound if sys.argv[1:] == ["sound"] else main)()
