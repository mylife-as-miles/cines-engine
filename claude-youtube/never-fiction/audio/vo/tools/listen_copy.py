"""A copy to listen to: 48 kHz 24-bit WAV and an MP3 that plays on a phone, from any take or joined read.

    ~/venv-voice/bin/python audio/vo/tools/listen_copy.py IN.wav OUT_BASE [--lufs -16] [--title "..."]

The last film's voice chain and one thing more: high-pass at 70 Hz, the de-esser (deess.py), one gain for the whole file, a look-ahead
peak limiter at 48 and 192 kHz. No stretching, no compression, no equaliser. 0.3 s of silence in front and 0.7 s behind, so a phone
does not clip the edges. Both files are two equal channels: that is how a phone plays them, and it is what the loudness number means.
Prints what it measured in the finished files.
"""
import argparse, re, subprocess, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from deess import deess, sting


def ff(*a):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *map(str, a)], capture_output=True, text=True, check=True).stderr


def measure(f, af=''):
    s = ff('-i', f, '-af', af + 'ebur128=framelog=quiet:peak=true', '-f', 'null', '-')
    s = s[s.rfind('Summary:'):]
    g = lambda p: float(re.search(p, s)[1])
    return g(r'I:\s+(-?[\d.]+)'), g(r'LRA:\s+(-?[\d.]+)'), g(r'Peak:\s+(-?[\d.]+)')


ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('base'); ap.add_argument('--lufs', type=float, default=-16.0)
ap.add_argument('--title', default=''); a = ap.parse_args()
wav, mp3 = Path(a.base + '.wav'), Path(a.base + '.mp3')
wav.parent.mkdir(parents=True, exist_ok=True)
tmp = tempfile.TemporaryDirectory(); pre = Path(tmp.name) / 'voice.wav'
ff('-i', a.src, '-af', 'aresample=48000:resampler=soxr:precision=28,highpass=f=70,pan=mono|c0=c0', '-c:a', 'pcm_f32le', pre)
x, sr = sf.read(pre); y, cut = deess(x, sr); sf.write(pre, y, sr, subtype='FLOAT'); a.src = pre
front = 'pan=stereo|c0=c0|c1=c0,adelay=300:all=1,apad=pad_dur=0.7,'
lim, tp_max = 0.79, -1.5
gain = a.lufs - measure(a.src, front)[0]
for _ in range(10):
    ff('-i', a.src, '-af', front + f'volume={gain:.3f}dB,alimiter=limit={lim}:attack=3:release=60:level=false:asc=true,aresample=192000,'
       f'alimiter=limit={lim}:attack=1:release=30:level=false,aresample=48000', '-c:a', 'pcm_s24le', wav)
    ff('-i', wav, '-c:a', 'libmp3lame', '-b:a', '192k', '-id3v2_version', '3', *(['-metadata', f'title={a.title}'] if a.title else []), mp3)
    i, lra, tp = measure(wav); im, _, tm = measure(mp3)
    if abs(i - a.lufs) <= 0.1 and max(tp, tm) <= tp_max:
        break
    gain += a.lufs - i
    if max(tp, tm) > tp_max:
        lim *= 10 ** ((tp_max - max(tp, tm) - 0.1) / 20)
raw = measure(a.src, front + f'volume={gain:.3f}dB,')[2]
print(f'{wav}  {i:.1f} LUFS, true peak {tp:.1f} dBTP, range {lra:.1f} LU\n{mp3}  {im:.1f} LUFS, true peak {tm:.1f} dBTP')
print(f'gain {gain:+.1f} dB; the loudest peak would have reached {raw:+.1f} dBTP, so the limiter took off at most {max(0.0, raw - tp):.1f} dB')
for f in (wav, mp3):
    ff('-i', f, '-af', 'pan=mono|c0=c0', '-ar', '48000', '-c:a', 'pcm_f32le', pre); q = sting(*sf.read(pre)); under = q['vowels'] - q['loudest'][0][0]
    print(f"{f.suffix[1:]}: the loudest s is {under:.1f} dB under the vowels, at {q['loudest'][0][1]:.2f} s{'' if under >= 6 else '   LOOK: it may sting on a phone'}")
print(f'the de-esser worked {100 * np.mean(cut > .5):.0f}% of the time, {cut.max():.1f} dB at most')
