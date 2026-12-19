#!/usr/bin/env python3
"""Mutant World, FOOTHOLD part 1: take A's vocal stem, for keeping its two lines.

Run with earshot's Python (it has demucs 4.1, torch, soundfile, scipy):

    /root/leonxlnx/earshot/.venv/bin/python -I audio/separate_voice.py TAKE_A.mp4 audio/gen/A_vocals.flac

Hybrid Transformer Demucs (htdemucs_ft, MIT; weights from the Hugging Face repo adefossez/HTDemucs-ft, already in
~/.cache/huggingface). Only the vocals specialist of the fine-tuned bag is run (as in ai-film/d-word/tools/
separate_dialogue.py): shifts 2, overlap 0.5, two threads. The take's sound is read at 44.1 kHz (the model's rate);
the vocals are brought to 48 kHz and written as 24-bit FLAC, the take's full length. Nothing else of the take is kept.
"""
import os, random, subprocess, sys, time
os.environ.setdefault('HF_HUB_OFFLINE', '1')
import numpy as np, soundfile as sf, torch
from scipy.signal import resample_poly

torch.set_num_threads(2); torch.set_num_interop_threads(1)


def decode(path, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-af',
                          f'aresample={sr}:resampler=soxr:precision=28', '-f', 'f32le', '-acodec', 'pcm_f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, '<f4').reshape(-1, 2).copy()


def main(src, out):
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    bag = get_model('htdemucs_ft')
    vi = bag.sources.index('vocals')
    model = next(m for m, w in zip(bag.models, bag.weights) if w[vi] > 0 and sum(v > 0 for v in w) == 1)
    model.eval()
    t0 = time.time()
    x = decode(src, 44100)
    wav = torch.from_numpy(x.T.copy()); ref = wav.mean(0); mu, sd = ref.mean(), ref.std() + 1e-8
    random.seed(0)
    with torch.no_grad():
        y = apply_model(model, ((wav - mu) / sd)[None], shifts=2, split=True, overlap=0.5, progress=False)[0]
    v = (y * sd + mu)[vi].numpy().T.astype(np.float64)
    v48 = resample_poly(v, 160, 147, axis=0)
    n = int(round(len(x) / 44100 * 48000))
    v48 = np.pad(v48, ((0, max(0, n - len(v48))), (0, 0)))[:n]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sf.write(out, v48, 48000, subtype='PCM_24', format='FLAC')
    print(f'{src} -> {out}: {n / 48000:.3f} s, peak {20 * np.log10(np.abs(v48).max() + 1e-12):.1f} dBFS, '
          f'{time.time() - t0:.0f} s')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
