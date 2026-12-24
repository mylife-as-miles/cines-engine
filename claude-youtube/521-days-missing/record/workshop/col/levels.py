"""levels.py STEM_BASE [EDL]: how loud music and rooms are against the voice, in the pauses and under the words (K-weighted, dB relative to the voice)"""
import json, subprocess, sys, numpy as np
from scipy.signal import lfilter
base = sys.argv[1]; E = json.load(open(sys.argv[2] if len(sys.argv) > 2 else "design/edit/EDL_v2.json")); SR = 48000
def read(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
def k(x):
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    return lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], x, axis=0)
v, o = k(read(base + "_narration.flac")), k(read(base + "_without_narration.flac")); n = min(len(v), len(o))
db = lambda x: 10 * np.log10((x ** 2).sum(1).mean() + 1e-12) - 0.691
say = [(q["start"], q["start"] + q["speech"], q["id"]) for q in E["voice"] if q.get("speech")]
V = 10 * np.log10(np.mean([10 ** (db(v[int(a * SR):int(b * SR)]) / 10) for a, b, _ in say])); print(f"voice {V:.1f} LUFS while speaking; whole film without voice {db(o):.1f}")
rows = []
for (a, b, i), (c, d, j) in zip(say, say[1:] + [(E["duration"], 0, "end")]):
    gap = c - b; under = db(o[int(a * SR):int(b * SR)]) - V; mid = b + min(.35, gap * .3)
    rows.append((i, a, under, gap, db(o[int(mid * SR):int((c - .12) * SR)]) - V if gap > .44 else None))
for lo, hi, name in ((0, 30.1, "1 the call"), (30.1, 148, "2 goodnight"), (148, 222, "3 the articles"), (222, 330, "4 November first")):
    r = [q for q in rows if lo <= q[1] < hi]; p = [q[4] for q in r if q[4] is not None]; w = [q[4] for q in r if q[4] is not None and q[3] >= .7]
    print(f"{name}: under the words {np.median([q[2] for q in r]):.1f} (from {min(q[2] for q in r):.1f} to {max(q[2] for q in r):.1f}); short pauses {np.median(p):.1f}; long pauses {np.round(w, 1).tolist()}")
print("start, first second:", round(db(o[:SR]) - V, 1), " end, last 3 s:", round(db(o[n - 3 * SR:n]) - V, 1))
if "-v" in sys.argv: [print(q[0], f"{q[1]:.1f} s  under {q[2]:.1f}  pause {q[3]:.2f} s {'' if q[4] is None else round(q[4], 1)}") for q in rows]
