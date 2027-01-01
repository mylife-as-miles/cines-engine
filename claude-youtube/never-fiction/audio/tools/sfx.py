#!/usr/bin/env python3
"""Room tones and effects: made, finished, checked. What they are is in ../sfx/plan.json.

    PY=<python with numpy, scipy, numba>      EAR=<the python of earshot's own environment>
    $PY  audio/tools/sfx.py gen [id ...]      Stable Audio takes on this computer -> out/sfx/raw/<id>_<seed>.wav (heavy: one at a time)
    $EAR audio/tools/sfx.py takes             earshot's sounds -> out/sfx/raw/takes/
    $PY  audio/tools/sfx.py made [id ...]     what made.py makes -> out/sfx/raw/<id>_made.wav
    $PY  audio/tools/sfx.py finish [id ...]   -> out/sfx/<id>.flac, 48 kHz, 24 bit, and ../sfx/finished.json (lengths, levels)
    $EAR audio/tools/sfx.py check [id ...]    an ear model chooses between what it should be and four other things -> ../sfx/check.json
    $PY  audio/tools/sfx.py reel              everything once, in a row, to listen to -> out/sfx/reel.mp3 and reel.txt

A take that exists is not made again, so a stopped batch goes on where it was. For another take add 1000 to the seed in plan.json.
Room tones are finished as loops at -24 LUFS; effects start on their attack and peak at -1 dB. The mix sets the real levels.
"""
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "score")]
sys.dont_write_bytecode = True
PLAN, OUT = os.path.join(ROOT, "audio/sfx/plan.json"), os.path.join(ROOT, "out/sfx")
RAW, TAKES = os.path.join(OUT, "raw"), os.path.join(OUT, "raw/takes")
CLI = os.environ.get("AUDIOCPP_CLI", "/home/user/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli")
MODEL = os.environ.get("SA_SFX_MODEL", "/home/user/0xshug0/audio.cpp/models/Stable-Audio-3-Small-SFX-GGUF")
BED_LUFS, SEAM = -24.0, 2.0


def plan(ids, source=None):
    return [s for s in json.load(open(PLAN, encoding="utf8"))["sounds"] if (not ids or s["id"] in ids) and source in (None, s["source"])]


def raw_path(s, kind=None):
    """Where the raw sound of a plan entry lies. An entry that has both a Stable Audio prompt and a maker ("make") uses the take if
    it is there, unless it says "use": "made"."""
    take, own = os.path.join(RAW, f"{s['id']}_{s.get('seed')}.wav"), os.path.join(RAW, f"{s['id']}_made.wav")
    if s["source"] == "sa":
        return own if kind == "made" or ("make" in s and kind != "sa" and (s.get("use") == "made" or not os.path.exists(take))) else take
    if s["source"] == "made":
        return own
    name, k = s["take"].split()
    hits = sorted(glob.glob(os.path.join(TAKES, name.replace("/", "_") + "_*.wav")))
    return hits[int(k) - 1] if len(hits) >= int(k) else os.path.join(TAKES, name.replace("/", "_") + ".wav")


def gen(ids):
    os.makedirs(RAW, exist_ok=True)
    done = 0
    for s in plan(ids, "sa"):
        out = raw_path(s, "sa")
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            continue
        tmp, t0 = out + ".part.wav", time.time()
        r = subprocess.run([CLI, "--task", "gen", "--family", "stable_audio", "--model", MODEL, "--backend", "cpu", "--threads", "2",
                            "--duration-seconds", str(s["dur"]), "--seed", str(s["seed"]), "--num-inference-steps", "8", "--guidance-scale", "1.0",
                            "--text", s["prompt"], "--out", tmp], capture_output=True, text=True)
        ok = r.returncode == 0 and os.path.exists(tmp)
        if ok:
            os.replace(tmp, out)
        print(f"{s['id']} seed {s['seed']}, {s['dur']} s: {'ok' if ok else 'FAILED'} in {time.time() - t0:.0f} s", flush=True)
        if not ok:
            print((r.stderr or r.stdout)[-800:], flush=True)
            if not done:                                                  # the first one failed: the rest would too
                sys.exit(1)
        done += ok


def takes(_):
    from earshot import make
    os.makedirs(TAKES, exist_ok=True)
    want = {"cutlery/plate": 3, "plate/set": 3}
    for s in plan(None, "take"):
        n, k = s["take"].split()
        want[n] = max(want.get(n, 2), int(k))
    for n, k in want.items():
        make.make(sound=n, out=os.path.join(TAKES, n.replace("/", "_") + ".wav"), n=max(2, k), sr=48000, bits=24)
        print(n, k, flush=True)


def made(ids):
    import engine as E
    import made as D
    import numpy as np
    for s in plan(ids):
        if "make" not in s:
            continue
        r = np.random.default_rng([1601, *s["id"].encode()])
        fn = getattr(D, s["make"])
        x = fn(r, takes=TAKES) if s["make"] in ("cutlery_far", "front_door") else fn(r)
        E.write(raw_path(s, "made"), D.norm(x) * 0.5)
        print(f"{s['id']}: {len(x) / E.SR:.2f} s", flush=True)


def steady(x, k):
    """A room tone should not swell or knock: its slow level (half a second) is pulled towards the median by the factor k (1: as it
    was, 0: flat), and anything short that stands more than 5 dB over it is held down. Round the loop, so the seam still fits."""
    import numpy as np
    import engine as E

    def env(win):
        e, n = (x ** 2).mean(1), int(win * E.SR)
        cs = np.cumsum(np.concatenate([[0.0], e[-n:], e, e[:n]]))
        return 10 * np.log10((cs[2 * n:] - cs[:-2 * n])[:len(e)] / (2 * n) + 1e-14)
    a = env(0.5)
    med = float(np.median(a))
    g = (med + (a - med) * k) - a
    over = np.maximum(0.0, env(0.05) + g - (med + 5.0))
    n = int(0.02 * E.SR)
    over = np.convolve(np.concatenate([over[-n:], over, over[:n]]), np.ones(2 * n + 1) / (2 * n + 1), "same")[n:-n]
    return x * (10 ** (np.clip(g - over, -30, 12) / 20))[:, None]


def finish(ids):
    import engine as E
    import numpy as np
    log = os.path.join(ROOT, "audio/sfx/finished.json")
    rep = json.load(open(log)) if os.path.exists(log) else {}
    for s in plan(ids):
        src = raw_path(s)
        if not os.path.exists(src):
            print(f"{s['id']}: nothing made yet")
            continue
        x = E.read(src, "aresample=48000:resampler=soxr").astype(np.float64)
        x -= x.mean(0)
        if np.abs(x).max() < 10 ** (-70 / 20):
            print(f"{s['id']}: almost silent, not used")
            continue
        if "lo" in s or "hi" in s:
            from scipy import signal as sg
            for f, kind in ((s.get("lo"), "high"), (s.get("hi"), "low")):
                if f:
                    x = sg.sosfiltfilt(sg.butter(2, f, kind, fs=E.SR, output="sos"), x, axis=0)
        if s["kind"] == "bed":
            if not src.endswith("_made.wav"):                             # a take often swells in; then the end is laid over the beginning
                x = x[int(0.3 * E.SR):]
                k = int(SEAM * E.SR)
                u = np.linspace(0, np.pi / 2, k)[:, None]
                x = np.concatenate([x[:k] * np.sin(u) + x[-k:] * np.cos(u), x[k:-k]])
            if "steady" in s and not src.endswith("_made.wav"):
                x = steady(x, s["steady"])
            x = x * 10 ** ((BED_LUFS - E.lufs(x)[0]) / 20)
            x *= min(1.0, 10 ** ((-3.0 - E.true_peak(x)) / 20))
        else:
            if "cut" in s:
                x = x[int(s["cut"][0] * E.SR):int(s["cut"][1] * E.SR)]
            m = np.abs(x).max(1)
            ms = E.SR // 1000
            lv = m[:len(m) // ms * ms].reshape(-1, ms).max(1)
            a = max(0, int(np.argmax(lv >= lv.max() * 10 ** (s.get("onset", -40) / 20))) * ms - 3 * ms)
            b = min(len(x), (int(np.where(lv >= lv.max() * 1e-3)[0][-1]) + 1) * ms + 50 * ms)
            x = x[a:b].copy()
            x[:2 * ms] *= np.linspace(0, 1, 2 * ms)[:, None]
            f = min(len(x), 150 * ms)
            x[-f:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, f)))[:, None]
            x *= 10 ** (-1 / 20) / np.abs(x).max()
        E.write(os.path.join(OUT, s["id"] + ".flac"), x)
        mom = E.lufs(x)[1]
        pk = int(np.argmax(np.abs(x).max(1)))
        rep[s["id"]] = dict(kind=s["kind"], made_of=os.path.basename(src), seconds=round(len(x) / E.SR, 2), lufs=round(E.lufs(x)[0], 1), loudest=round(float(mom.max()), 1),
                            quietest=round(float(mom.min()), 1), true_peak=round(float(E.true_peak(x)), 1), **({} if s["kind"] == "bed" else {"peak_at": round(pk / E.SR, 3)}))
        print(s["id"], rep[s["id"]], flush=True)
    json.dump(dict(sorted(rep.items())), open(log, "w"), indent=1)


def check(ids):
    os.environ.setdefault("EARSHOT_THREADS", "2")
    from earshot import api
    log = os.path.join(ROOT, "audio/sfx/check.json")
    rep = json.load(open(log)) if os.path.exists(log) else {}
    for s in plan(ids):
        f = os.path.join(OUT, s["id"] + ".flac")
        if not os.path.exists(f):
            continue
        rep[s["id"]] = dict(should_be=s["check"], others=s["alts"], match=api.match(f, s["check"], alts=s["alts"]))
        print(s["id"], json.dumps(rep[s["id"]]["match"], default=str)[:420], flush=True)
        json.dump(rep, open(log, "w"), indent=1, default=str)


def reel(_):
    import engine as E
    import numpy as np
    parts, text, t = [], [], 0.0
    for s in plan(None):
        f = os.path.join(OUT, s["id"] + ".flac")
        if not os.path.exists(f):
            continue
        x = E.read(f)
        if s["kind"] == "bed":
            x = x[:int(6 * E.SR)] * 10 ** (-4 / 20)
            n = E.SR // 2
            x[:n] *= np.linspace(0, 1, n)[:, None]
            x[-n:] *= np.linspace(1, 0, n)[:, None]
        else:
            x = x * 10 ** (-9 / 20)
        text.append(f"{int(t) // 60}:{t % 60:04.1f}  {s['id']:20s} {s['check']}")
        parts += [x, np.zeros((int(0.8 * E.SR), 2), np.float32)]
        t += len(x) / E.SR + 0.8
    wav = os.path.join(OUT, "reel.part.wav")
    E.write(wav, np.concatenate(parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(OUT, "reel.mp3")], check=True)
    os.remove(wav)
    open(os.path.join(OUT, "reel.txt"), "w").write("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("gen", "takes", "made", "finish", "check", "reel"):
        raise SystemExit(__doc__)
    globals()[sys.argv[1]](sys.argv[2:])
