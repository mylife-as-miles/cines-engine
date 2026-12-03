"""Finish BGS's Fish Audio takes for the game: trim to the speech, a light broadcast chain, one loudness, MP3.

usage: finish_voice.py TAKES_DIR OUT_DIR [--lufs -19] [--tp -3] [--wav WAV_DIR]

Each take TAKES_DIR/<id>.mp3 becomes OUT_DIR/<id>.mp3 (mono, 48 kHz, LAME VBR q2) and, with --wav, a 48 kHz float WAV
for checks. The chain: high-pass 75 Hz, a gentle compressor (threshold -24 dB, 2.5:1), +1.5 dB presence at 3.2 kHz,
then a static gain to the target integrated loudness (EBU R128) and a 1 ms limiter at the true-peak ceiling. The
speech is trimmed to 15 ms before its first sound and 90 ms after its last (10 ms RMS frames within 34 dB of the
loudest; the takes' room tails sit about 40 dB under the words), with a
4 ms fade in and a 60 ms fade out, so a line starts when the game asks for it."""
import argparse, json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument('takes'); ap.add_argument('out')
ap.add_argument('--lufs', type=float, default=-19.0); ap.add_argument('--tp', type=float, default=-3.0)
ap.add_argument('--wav')
a = ap.parse_args()
SR = 48000
os.makedirs(a.out, exist_ok=True)
if a.wav: os.makedirs(a.wav, exist_ok=True)

def ff(*args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], check=True)

def loudness(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); p = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
    return i, p

report = {}
for name in sorted(os.listdir(a.takes)):
    if not name.endswith('.mp3'): continue
    key = name[:-4]
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, 'raw.wav'); chain = os.path.join(tmp, 'chain.wav'); final = os.path.join(tmp, 'final.wav')
        ff('-i', os.path.join(a.takes, name), '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_f32le', raw)
        y, _ = sf.read(raw, dtype='float32')
        hop = int(.01 * SR); n = len(y) // hop
        rms = np.sqrt(np.mean(y[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9
        on = np.where(20 * np.log10(rms / rms.max()) > -34)[0]
        s0 = max(0, on[0] * hop - int(.015 * SR)); s1 = min(len(y), (on[-1] + 1) * hop + int(.09 * SR))
        y = y[s0:s1].copy()
        fi, fo = int(.004 * SR), int(.06 * SR)
        y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo) ** 2
        y = np.concatenate([y, np.zeros(int(.03 * SR), np.float32)])
        sf.write(raw, y, SR, subtype='FLOAT')
        ff('-i', raw, '-af', 'highpass=f=75:poles=2,acompressor=threshold=-24dB:ratio=2.5:attack=4:release=90:knee=4,'
           'equalizer=f=3200:t=q:w=1.0:g=1.5', '-c:a', 'pcm_f32le', chain)
        i, _ = loudness(chain)
        gain = a.lufs - i
        lim = 10 ** ((a.tp - .3) / 20)
        ff('-i', chain, '-af', f'volume={gain:.3f}dB,alimiter=limit={lim:.4f}:attack=1:release=40:level=disabled:latency=1',
           '-c:a', 'pcm_f32le', final)
        fi_, fp = loudness(final)
        out = os.path.join(a.out, key + '.mp3')
        ff('-i', final, '-ac', '1', '-ar', str(SR), '-c:a', 'libmp3lame', '-q:a', '2', out)
        mi, mp = loudness(out)
        if a.wav: sf.write(os.path.join(a.wav, key + '.wav'), sf.read(final, dtype='float32')[0], SR, subtype='FLOAT')
        report[key] = dict(trim_s=[round(s0 / SR, 3), round(s1 / SR, 3)], length_s=round(len(y) / SR, 3),
                           lufs=round(mi, 1), peak_dbfs=round(mp, 1), gain_db=round(gain, 1))
        print(key, report[key], flush=True)
json.dump(report, open(os.path.join(a.out, 'finish.json'), 'w'), indent=1)
