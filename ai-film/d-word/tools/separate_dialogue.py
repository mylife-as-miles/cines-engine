"""Split each take's sound into voice and background, for free, here (Demucs, run locally on the CPU).

For the voice pass (edit/voice/LINES.md): every line to be re-spoken is later laid back over exactly its span, so the
old line has to come out without taking the take's own background (room tone, keys, chimes, footsteps) with it.
Every voice counts as voice: the floor's chatter, laughs and breaths go to the voice stem with the lines.

Method: Hybrid Transformer Demucs (Meta's htdemucs family, MIT licence; weights from the Hugging Face repo
adefossez/HTDemucs-ft, fetched once into ~/.cache/huggingface). Only the vocals specialist of the fine-tuned bag
(htdemucs_ft model 4 of 4, the one whose weight is on "vocals") is run, which gives the same vocals as the full bag at a
quarter of the cost. The take's sound is read at 44.1 kHz (the model's rate), separated (shifts=2, overlap 0.5, the
input normalised as Demucs's own separate does), the vocals brought to 48 kHz, and the background is the take's own
48 kHz sound MINUS the voice, so that, sample for sample,

    K0N_voice.wav + K0N_bg.wav == the take's sound at 48 kHz (ffmpeg, soxr resampler)

and nothing that is not voice is lost anywhere. Both are 48 kHz stereo 32-bit float WAV, the take's full length.
Taking a line out (and putting back the room under it): tools/voice_bed.py. Measures: tools/check_separation.py.
Write-up: audio/voices/SEPARATION.md.

Usage:
    separate_dialogue.py [--model htdemucs_ft|htdemucs] [--takes K01,K11,...] [--out DIR]
Default: all fourteen takes (plus K13_raw, take 13 before the PA treatment) into out/voice/.
"""
import argparse
import os
import random
import subprocess
import sys
import time

import numpy as np
import soundfile as sf
import torch
from scipy.signal import resample_poly

torch.set_num_threads(2)
torch.set_num_interop_threads(1)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
MODEL_SR = 44100

# The takes as they stand in the film (edit/cut_final.json), and take 13 before its PA treatment.
TAKES = {f"K{n:02d}": f"out/takes/K{n:02d}_cel.mp4" for n in range(1, 15)}
TAKES["K13_raw"] = "out/takes/K13_quickclean.mp4"


def decode(path, sr):
    """The file's sound as float32 stereo at sr (ffmpeg, soxr resampler), shape (n, 2)."""
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2",
           "-af", f"aresample={sr}:resampler=soxr:precision=28", "-f", "f32le", "-acodec", "pcm_f32le", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).copy()


def load_vocals_model(name):
    from demucs.pretrained import get_model
    bag = get_model(name)
    vi = bag.sources.index("vocals")
    if len(bag.models) > 1:
        # the fine-tuned bag: one specialist per source; take the one weighted on vocals
        for m, w in zip(bag.models, bag.weights):
            if w[vi] > 0 and sum(1 for v in w if v > 0) == 1:
                return m, vi
    return bag.models[0], vi


def vocals_44k(model, vi, x44, shifts=2, overlap=0.5, seed=0):
    from demucs.apply import apply_model
    random.seed(seed)
    wav = torch.from_numpy(x44.T.copy())            # (2, n)
    ref = wav.mean(0)
    mean, std = ref.mean(), ref.std() + 1e-8
    inp = ((wav - mean) / std)[None]
    with torch.no_grad():
        out = apply_model(model, inp, shifts=shifts, split=True, overlap=overlap, progress=False)[0]
    out = out * std + mean
    return out[vi].numpy().T.astype(np.float64)      # (n, 2)


def separate(model, vi, src, shifts=2, overlap=0.5):
    mix48 = decode(src, SR).astype(np.float64)
    mix44 = decode(src, MODEL_SR)
    v44 = vocals_44k(model, vi, mix44, shifts=shifts, overlap=overlap)
    v48 = resample_poly(v44, 160, 147, axis=0)       # 44100 * 160 / 147 = 48000, linear phase, delay compensated
    n = len(mix48)
    if len(v48) < n:
        v48 = np.pad(v48, ((0, n - len(v48)), (0, 0)))
    v48 = v48[:n]
    bg48 = mix48 - v48
    return mix48, v48, bg48


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="htdemucs_ft")
    ap.add_argument("--takes", default=",".join(TAKES))
    ap.add_argument("--out", default=os.path.join(ROOT, "out/voice"))
    ap.add_argument("--shifts", type=int, default=2)
    ap.add_argument("--overlap", type=float, default=0.5)
    ap.add_argument("--suffix", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    model, vi = load_vocals_model(a.model)
    model.eval()
    for take in a.takes.split(","):
        src = os.path.join(ROOT, TAKES[take])
        t0 = time.time()
        mix, v, bg = separate(model, vi, src, shifts=a.shifts, overlap=a.overlap)
        sf.write(os.path.join(a.out, f"{take}_voice{a.suffix}.wav"), v.astype(np.float32), SR, subtype="FLOAT")
        sf.write(os.path.join(a.out, f"{take}_bg{a.suffix}.wav"), bg.astype(np.float32), SR, subtype="FLOAT")
        err = np.max(np.abs((v.astype(np.float32) + bg.astype(np.float32)) - mix.astype(np.float32)))
        print(f"{take}: {TAKES[take]} -> {take}_voice{a.suffix}.wav / {take}_bg{a.suffix}.wav  "
              f"{len(mix) / SR:.3f} s  sum error {err:.1e}  {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    sys.exit(main())
