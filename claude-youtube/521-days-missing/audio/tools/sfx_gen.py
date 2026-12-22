#!/usr/bin/env python3
"""The film's beds and effects: Stable Audio takes on CPU, finished as sound.md section 3 says, then checked.

    <python with numpy+soundfile> audio/tools/sfx_gen.py gen [id ...]      one take each -> out/audio/gen/<id>_<seed>.wav
    <python with numpy+soundfile> audio/tools/sfx_gen.py finish [id ...]   -> audio/sfx/<id>.flac (48 kHz, 24-bit)
    <earshot venv python>         audio/tools/sfx_gen.py check [id ...]    earshot match + measures -> audio/sfx/check.json
    <python with numpy>           audio/tools/sfx_gen.py synth_tick        the clock, made in numpy (plan.json "source": "numpy")
    <python>                      audio/tools/sfx_gen.py clean             delete the raw takes in out/audio/gen

The prompts, seeds and lengths are audio/sfx/plan.json. A take that exists is skipped, so a killed batch resumes.
audio.cpp writes 44.1 kHz and generates past the asked length; finishing resamples and trims. One process at a time,
two threads, niced: other agents' Blender renders share the machine's four cores.
A retake moves the seed by +1000 (edit plan.json's seed, then gen and finish that id again).
"""
import glob
import json
import os
import re
import subprocess
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAN = os.path.join(ROOT, "audio/sfx/plan.json")
GEN = os.path.join(ROOT, "out/audio/gen")
SFX = os.path.join(ROOT, "audio/sfx")
CLI = os.environ.get("AUDIOCPP_CLI", "/home/user/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli")
MODEL = os.environ.get("SA_SFX_MODEL", "/home/user/0xshug0/audio.cpp/models/Stable-Audio-3-Small-SFX-GGUF")
SR = 48000
BED_LUFS = -24.0
XF = 2.0


def plan(ids):
    p = json.load(open(PLAN))
    return [s for s in p["sounds"] if not ids or s["id"] in ids]


def raw_path(s):
    if s.get("source") == "numpy":
        return os.path.join(GEN, f"{s['id']}_synth.wav")
    return os.path.join(GEN, f"{s['id']}_{s['seed']}.wav")


def gen(ids):
    os.makedirs(GEN, exist_ok=True)
    for s in plan(ids):
        out = raw_path(s)
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            continue
        tmp = out + ".part.wav"
        cmd = ["nice", "-n", "10", CLI, "--task", "gen", "--family", "stable_audio", "--model", MODEL, "--backend", "cpu",
               "--threads", "2", "--duration-seconds", str(s["dur"]), "--seed", str(s["seed"]), "--num-inference-steps", "8",
               "--guidance-scale", "1.0", "--text", s["prompt"], "--out", tmp]
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True)
        ok = r.returncode == 0 and os.path.exists(tmp)
        if ok:
            os.replace(tmp, out)
        print(f"{s['id']} seed {s['seed']} {s['dur']} s: {'ok' if ok else 'FAILED'} in {time.time() - t0:.0f} s", flush=True)
        if not ok:
            print(r.stderr[-800:], flush=True)


def read48(path):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", "aresample=48000:resampler=soxr", "-ac", "2",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32).reshape(-1, 2).astype(np.float64)


def lufs_tp(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "ebur128=framelog=quiet:peak=true", "-f", "null", "-"],
                       input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True)
    e = r.stderr.decode(errors="ignore")
    s = e[e.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+)", s)
    tp = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+)", s)
    return (float(i.group(1)) if i else -70.0), (float(tp.group(1)) if tp else -99.0)


def write_flac(x, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "flac",
                    "-sample_fmt", "s32", "-bits_per_raw_sample", "24", path],
                   input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)


def finish_shot(x):
    m = np.abs(x).max(1)
    pk = m.max()
    fr = int(0.001 * SR)
    nfr = len(m) // fr
    lv = m[:nfr * fr].reshape(nfr, fr).max(1)
    first = int(np.argmax(lv >= pk * 10 ** (-40 / 20)))
    a = max(0, first * fr - int(0.003 * SR))
    above = np.where(lv >= pk * 10 ** (-60 / 20))[0]
    b = min(len(x), (int(above[-1]) + 1) * fr + int(0.05 * SR))
    x = x[a:b].copy()
    d = int(0.002 * SR)
    x[:d] *= np.linspace(0, 1, d)[:, None]
    x *= 10 ** (-1 / 20) / np.abs(x).max()
    f = min(len(x), int(0.15 * SR))
    x[-f:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, f)))[:, None]
    return x


sid_src = {}


def finish_bed(x, sid):
    x = x[int(0.3 * SR):]                      # the first moments of a take often swell in
    if sid == "sfx_clock_tick" and "synth" in sid_src.get(sid, ""):
        x = x[int(round(SR - 0.3 * SR)) % SR:]                          # back on the whole seconds
        return x[: (len(x) // (2 * SR)) * 2 * SR], 0.0               # an even count: tick, tock
    if sid == "sfx_clock_tick":                # whole tick periods, so the ticks stay evenly spaced across the seam
        m = np.abs(x).mean(1)
        fr = int(0.005 * SR)
        e = m[:len(m) // fr * fr].reshape(-1, fr).max(1)
        thr = np.percentile(e, 99) * 0.5
        on = np.where((e[1:] >= thr) & (e[:-1] < thr))[0] + 1
        if len(on) > 3:
            per = float(np.median(np.diff(on))) * fr
            k = int((len(x) - on[0] * fr) // per)
            a = on[0] * fr - int(0.02 * SR)
            x = x[max(0, a):max(0, a) + int(round(k * per))]
        return x, 0.0
    xf = int(XF * SR)
    t = np.linspace(0, np.pi / 2, xf)[:, None]
    head = x[:xf] * np.sin(t) + x[-xf:] * np.cos(t)        # equal power: the tail fades into the head
    y = np.concatenate([head, x[xf:-xf]])
    return y, XF


def steady(x, k):
    """Ride a loop-ready bed's level toward its median (circularly, so the seam still matches): the slow envelope
    (0.5 s) is pulled in by the factor k (0: flat, 1: as made), and any short event (50 ms) more than 5 dB over the
    median is held down to it. Room tones should not swell or knock; wind, water and waves keep more of their life."""
    def env(win):
        e = (x ** 2).mean(1)
        n = int(win * SR)
        c = np.concatenate([e[-n:], e, e[:n]])
        cs = np.cumsum(np.concatenate([[0.0], c]))
        sm = (cs[2 * n:] - cs[:-2 * n])[:len(e)] / (2 * n)
        return 10 * np.log10(sm + 1e-14)
    slow = env(0.5)
    med = float(np.median(slow))
    g = (med + (slow - med) * k) - slow
    fast = env(0.05) + g
    over = np.maximum(0.0, fast - (med + 5.0))
    n = int(0.02 * SR)
    over = np.convolve(np.concatenate([over[-n:], over, over[:n]]), np.ones(2 * n + 1) / (2 * n + 1), "same")[n:-n]
    g = np.clip(g - over, -30, 12)
    return x * (10 ** (g / 20))[:, None]


def between(x, lo, hi, guard=0.10, xf=0.35, seed=5):
    """A take with a sound in the band lo..hi Hz that nobody asked for (a monitor that beeps): only the stretches between
    are used, each at the same level, forwards and backwards, joined softly into one even air of about the same length."""
    from scipy.signal import butter, sosfiltfilt
    b = sosfiltfilt(butter(4, [lo, hi], "band", fs=SR, output="sos"), x.mean(1)); w = int(0.02 * SR); n = len(b) // w
    e = 20 * np.log10(np.sqrt((b[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-9); on = e > np.percentile(e, 25) + 8
    g = int(guard / 0.02); on = np.convolve(on, np.ones(2 * g + 1), "same") > 0; parts, i = [], 0
    while i < n:
        if on[i]: i += 1; continue
        j = i
        while j < n and not on[j]: j += 1
        if (j - i) * 0.02 > 3 * xf: parts.append(x[i * w:j * w])
        i = j
    if len(parts) < 3: return x
    rms = [np.sqrt((p ** 2).mean()) for p in parts]; m = np.median(rms); parts = [p * (m / r) for p, r in zip(parts, rms)]
    parts += [p[::-1] for p in parts]; order = np.random.default_rng(seed).permutation(len(parts)); k = int(xf * SR); up = np.sin(np.linspace(0, np.pi / 2, k))[:, None]; out = parts[order[0]].copy()
    for q in order[1:]:
        p = parts[q]; out = np.concatenate([out[:-k], out[-k:] * up[::-1] + p[:k] * up, p[k:]])
        if len(out) >= len(x): break
    return out


def finish(ids):
    rep = {}
    for s in plan(ids):
        src = raw_path(s)
        if not os.path.exists(src):
            print(f"{s['id']}: no take yet")
            continue
        x = read48(src)
        sid_src[s["id"]] = os.path.basename(src)
        if 20 * np.log10(np.abs(x).max() + 1e-12) < -70:
            print(f"{s['id']}: near silent take, rejected")
            continue
        if s["kind"] == "shot":
            y = finish_shot(x)
        else:
            y, _ = finish_bed(between(x, *s["between"]) if "between" in s else x, s["id"])
            if "steady" in s:
                y = steady(y, s["steady"])
            i, tp = lufs_tp(y)
            y = y * 10 ** ((BED_LUFS - i) / 20)
            i, tp = lufs_tp(y)
            if tp > -3.0:
                y *= 10 ** ((-3.0 - tp) / 20)
        out = os.path.join(SFX, s["id"] + ".flac")
        write_flac(y, out)
        i, tp = lufs_tp(y)
        rep[s["id"]] = {"len_s": round(len(y) / SR, 2), "lufs": round(i, 1), "true_peak": round(tp, 1)}
        print(s["id"], rep[s["id"]], flush=True)
    return rep


def check(ids):
    """earshot's forced choice for each finished sound against its alternatives, plus a speech/music tag check."""
    os.environ.setdefault("EARSHOT_THREADS", "2")
    from earshot import api
    out = os.path.join(SFX, "check.json")
    rep = json.load(open(out)) if os.path.exists(out) else {}
    for s in plan(ids):
        f = os.path.join(SFX, s["id"] + ".flac")
        if not os.path.exists(f):
            continue
        r = api.match(f, s["check"], alts=s["alts"])
        try:
            d = api.describe(f)
        except Exception as e:                  # describe is a nicety; the match is the check
            d = {"error": str(e)}
        rep[s["id"]] = {"check": s["check"], "alts": s["alts"], "match": r, "describe": d}
        print(s["id"], json.dumps(r, default=str)[:400], flush=True)
        json.dump(rep, open(out, "w"), indent=1, default=str)


def synth_tick():
    """The kept room's clock, made in numpy (the Stable Audio take had no clear tick): a small wooden escapement
    click once a second, tick and tock a little different, two short body resonances and a small room. 12 s, whole
    seconds, so it loops in time. Written as out/audio/gen/sfx_clock_tick_synth.wav for finish()."""
    rng = np.random.default_rng(6001)
    L = 12
    y = np.zeros((L * SR + SR, 2))
    for i in range(L):
        tock = i % 2
        n = int(0.06 * SR)
        t = np.arange(n) / SR
        burst = rng.standard_normal(n) * np.exp(-t / 0.0018)
        X = np.fft.rfft(burst)
        f = np.fft.rfftfreq(n, 1 / SR)
        X *= np.exp(-((f - (3100 if tock else 3600)) / 1800) ** 2)
        click = np.fft.irfft(X, n)
        click /= np.abs(click).max()
        body = (np.sin(2 * np.pi * (1180 if tock else 1320) * t) * np.exp(-t / 0.012) * 0.35
                + np.sin(2 * np.pi * (620 if tock else 700) * t) * np.exp(-t / 0.02) * 0.2)
        c = (click + body) * (0.9 if tock else 1.0) * rng.uniform(0.95, 1.05)
        a = i * SR
        y[a:a + n, 0] += c
        y[a:a + n, 1] += c * 0.92
    ir_n = int(0.35 * SR)
    ir = rng.standard_normal((ir_n, 2)) * np.exp(-np.arange(ir_n) / SR / 0.06)[:, None] * 0.03
    ir[0] = 1.0
    out = np.stack([np.convolve(y[:, ch], ir[:, ch])[:len(y)] for ch in range(2)], 1)
    w = out[:L * SR]
    w[:len(out) - L * SR] += out[L * SR:]                    # the room's tail folded onto the head: a clean loop
    p = os.path.join(GEN, "sfx_clock_tick_synth.wav")
    os.makedirs(GEN, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", p],
                   input=np.ascontiguousarray(w / np.abs(w).max() * 0.5).tobytes(), check=True)
    print("wrote", p)


def clean():
    for f in glob.glob(os.path.join(GEN, "*.wav")):
        os.remove(f)


if __name__ == "__main__":
    cmd, ids = sys.argv[1], sys.argv[2:]
    {"gen": gen, "finish": finish, "check": check, "synth_tick": lambda _: synth_tick(), "clean": lambda _: clean()}[cmd](ids)
