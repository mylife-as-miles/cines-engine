#!/usr/bin/env python3
"""SISYPHUS: the effects, made locally with Stable Audio 3.0 Small SFX (q8_0 GGUF) on CPU through audio.cpp
(Stability AI Community License), as on The Weight of Heaven (its tools/sfx_make.py is the fuller version).

  PY=/root/leonxlnx/earshot/.venv/bin/python
  $PY tools/sfx_make.py list
  $PY tools/sfx_make.py take NAME [--seed N]        one raw take -> audio/gen/ (git-ignored)
  $PY tools/sfx_make.py batch [NAME ...]            every sound's planned seeds, one at a time

The plan follows design/SOUND_BIBLE.md. Prompts say only what is wanted: the text encoder ignores negation.
Takes are judged by ear against the picture; the chosen ones are finished (48 kHz, onset trim, -1 dBFS, fade) at
the mix, and listed with their seeds in audio/CREDITS.md.
"""
import argparse, hashlib, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN = os.path.join(ROOT, "audio", "gen")
HOME = os.path.expanduser("~")
AUDIOCPP = os.environ.get("AUDIOCPP_CLI", f"{HOME}/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli")
DATA = os.environ.get("SOUNDBOX_DATA_DIR", f"{HOME}/.soundbox")
GGUF = f"{DATA}/models/audiocpp/Stable-Audio-3-Small-SFX-GGUF/stable-audio-3-small-sfx-q8_0.gguf"
THREADS = os.environ.get("SFX_THREADS", "2")
STEPS, CFG = 8, 1.0

# name: (seconds, seeds, prompt, where in the film)
PLAN = {
    "wind_bed": (11, [51, 52, 53], "steady cold wind over a high bare rocky mountainside, a soft constant airy hiss "
                 "with slow gentle gusts, distant and wide", "under the whole film, looped"),
    "rumble_low": (6, [11, 12], "a very faint deep low rumble of rock settling far away, slow and soft", "01"),
    "palm_on_stone": (3, [21, 22, 23], "two dry calloused palms pressing flat onto rough sandstone, a close dry "
                      "skin-on-grit rasp", "02, 13"),
    "grit_foot": (4, [31, 32], "a bare foot pressing into gravel and fine grit on a dusty mountain slope, close, "
                  "small stones crunching under the heel", "02, 03, 04, 12"),
    "stone_scrape": (10, [41, 42, 43], "a huge heavy boulder slowly grinding over rough rock and gravel, a low deep "
                     "scraping friction in a slow rhythm", "03, 05, and drier in 06-08"),
    "gravel_slip": (4, [61, 62, 63], "a bare foot suddenly slipping on loose gravel, a sharp slide of small stones, "
                    "then a few pebbles trickling downhill", "04"),
    "impact_roll": (9, [71, 72, 73], "a huge boulder slamming onto a rocky mountainside, one heavy deep thud of "
                    "stone on rock, then the boulder rolling away down the slope, rumbling and fading into the "
                    "distance", "09, across the cut at 0:59"),
    "dust_settle": (4, [81, 82], "very faint fine dust and tiny grains of sand pattering softly onto rock", "09-10"),
    "footsteps_bare": (8, [91, 92], "slow unhurried bare footsteps walking down a dusty gravel slope, soft soles on "
                       "dust and small stones", "11, 12"),
    "wool_rustle": (2, [101, 102], "a rough wool cloth wrapped around a man's hips shifting softly, one soft "
                    "rustle", "12"),
    "breath_effort": (8, [111, 112, 113], "a man breathing hard through his nose while pushing something very "
                      "heavy, close dry breaths in a slow strained rhythm", "03-08 (if the author does not record)"),
    "breath_inhale": (3, [121, 122, 123], "one slow deep controlled inhale through the nose by a man, close and "
                      "dry", "the motif, 02 and 13"),
    "breath_exhale": (4, [131, 132], "one long slow tired exhale through the mouth by a man, close", "06, 11"),
    "grunt": (2, [141, 142], "a short closed-mouth strained grunt in the chest of a man pushing hard", "06"),
}


def path_for(name, seed):
    dur, _, prompt, _ = PLAN[name]
    h = hashlib.sha1(f"{prompt}|{STEPS}|{CFG}".encode()).hexdigest()[:8]
    return os.path.join(GEN, f"{name}_s{seed}_d{dur}_{h}.wav")


def take(name, seed):
    dur, _, prompt, _ = PLAN[name]
    out = path_for(name, seed)
    if os.path.exists(out):
        print(f"  have {os.path.basename(out)}"); return out
    for p in (AUDIOCPP, GGUF):
        if not os.path.isfile(p):
            sys.exit(f"sfx_make: missing {p} (see sound.md section 1)")
    os.makedirs(GEN, exist_ok=True)
    tmp = out[:-4] + ".partial.wav"
    t0 = time.time()
    r = subprocess.run([AUDIOCPP, "--task", "gen", "--family", "stable_audio", "--model", GGUF, "--backend", "cpu",
                        "--threads", THREADS, "--text", prompt, "--out", tmp, "--num-inference-steps", str(STEPS),
                        "--guidance-scale", f"{CFG:.3f}", "--duration-seconds", f"{dur:.3f}", "--seed", str(seed),
                        "--out-format", "float32"], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode or not os.path.isfile(tmp):
        print("  audio.cpp failed:\n" + "\n".join((r.stdout + r.stderr).strip().splitlines()[-8:])); return None
    os.replace(tmp, out)
    print(f"  made {os.path.basename(out)} in {time.time() - t0:.0f} s", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "take", "batch"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--seed", type=int)
    a = ap.parse_args()
    if a.cmd == "list":
        for n, (d, seeds, p, where) in PLAN.items():
            print(f"{n:15s} {d:>3} s  seeds {seeds}  [{where}]\n                 {p}")
        return
    names = a.names or list(PLAN)
    for n in names:
        if n not in PLAN:
            sys.exit(f"unknown sound {n}")
        seeds = [a.seed] if (a.cmd == "take" and a.seed is not None) else PLAN[n][1][: (1 if a.cmd == "take" else None)]
        print(n, flush=True)
        for s in seeds:
            take(n, s)


if __name__ == "__main__":
    main()
