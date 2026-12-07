#!/usr/bin/env python3
"""POV: Someone Says Just Say a Few Words (Starts Next Monday's score_build.py; the xylophone and the karaoke organ
added to the balance). Render and master the score: out/score.wav (48 kHz, 24-bit stereo, the video's full length) and its stems.

    /home/user/leonxlnx/earshot/.venv/bin/python -I tools/score_build.py [--no-stems] [--only-gm]

1. tools/score_compose.py writes audio/score/score_events.json and score_gm.json and runs its checks (the build
   stops if they fail).
2. tools/score_render.py plays the sampler part (upright piano, grand piano, cello) from TWELVE's bank, read in place.
3. Each GM stem in score_gm.json becomes a MIDI file, and fluidsynth plays it dry with FluidR3_GM (free, MIT).
4. The GM stems are balanced (STEM_DB), panned (PAN), each given a send to one small room (score_dsp's 'room', 0.8 s),
   summed with the sampler part and put through the master lane (the stop-downs, the cricket's room, the end). The
   sum is levelled to -20 LUFS with its true peak at or under -3 dBTP; tools/build_mix.py sets its level under the
   voice.
5. Checks on the sound itself, printed as `render checks: all clear` or the problems: dead silence through every
   stop-down, nothing after the end, the key as heard (chroma against the major and minor key profiles), and the
   voice band under speech (300 to 3400 Hz) at the mix's level, 15 LU under the voice before any ducking.

Stems go to out/score_stems/*.flac (24-bit, at the master's gain; they add up to out/score.wav). Temporary WAVs and
MIDI go to out/score_tmp/ and are deleted.
"""
import json, os, shutil, struct, subprocess, sys

import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import score_dsp as D                                                    # noqa: E402

SR = 48000
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
TARGET_LUFS = -20.0
CEIL_DBTP = -3.0
# balance of the GM stems against the sampler part (dB), their pan (-1..1) and room send
STEM_DB = {'perc': 0.0, 'bass': 0.0, 'marimba': -5.0, 'kalimba': 4.0, 'guitar': -6.0, 'pizz': -2.0,
           'celesta': 0.0, 'reeds': -1.0, 'mute': -2.0, 'brass': -9.0, 'timp': -4.0, 'chimes': 0.0, 'harp': -4.0,
           'xylo': -4.0, 'organ': -8.0}
PAN = {'perc': 0.0, 'bass': 0.0, 'marimba': -0.3, 'kalimba': 0.3, 'guitar': -0.4, 'pizz': 0.25, 'celesta': 0.35,
       'reeds': -0.15, 'mute': 0.2, 'brass': 0.0, 'timp': -0.1, 'chimes': 0.15, 'harp': 0.3, 'xylo': 0.2,
       'organ': -0.2}
SEND = {'perc': 0.10, 'bass': 0.05, 'marimba': 0.18, 'kalimba': 0.2, 'guitar': 0.15, 'pizz': 0.2, 'celesta': 0.3,
        'reeds': 0.22, 'mute': 0.2, 'brass': 0.25, 'timp': 0.2, 'chimes': 0.3, 'harp': 0.25, 'xylo': 0.15,
        'organ': 0.2}
EARSHOT_PY = '/home/user/leonxlnx/earshot/.venv/bin/python'


def P(*a):
    return os.path.join(ROOT, *a)


# ---- MIDI (a small writer: format 0, 120 BPM, 960 ticks a beat, so a tick is 1/1920 s) -----------------------------
def vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def write_midi(path, notes, length_s, pan):
    T = lambda t: int(round(t * 1920))
    progs = sorted({n['prog'] for n in notes if n['prog'] >= 0})
    chan = {p: c for p, c in zip(progs, [c for c in range(16) if c != 9])}
    chan[-1] = 9
    ev = []   # (tick, order, bytes)
    for p, c in chan.items():
        if p >= 0:
            ev.append((0, 0, bytes([0xC0 | c, p])))
        for ctl, val in [(7, 110), (10, int(np.clip(64 + pan * 63, 0, 127))), (91, 0), (93, 0), (11, 127)]:
            ev.append((0, 0, bytes([0xB0 | c, ctl, val])))
    # a later note on the same key cuts the earlier one just before it
    byk = {}
    for n in notes:
        byk.setdefault((chan[n['prog']], n['midi']), []).append(n)
    for (c, k), lst in byk.items():
        lst.sort(key=lambda n: n['t'])
        for i, n in enumerate(lst):
            on = T(n['t'])
            off = T(n['t'] + n['dur'])
            if i + 1 < len(lst):
                off = min(off, T(lst[i + 1]['t']) - 1)
            off = max(off, on + 1)
            ev.append((on, 2, bytes([0x90 | c, k, int(n['vel'])])))
            ev.append((off, 1, bytes([0x80 | c, k, 0])))
            for dt, val in n.get('bends', []):
                v = int(np.clip(val + 8192, 0, 16383))
                ev.append((T(n['t'] + dt), 0, bytes([0xE0 | c, v & 0x7F, v >> 7])))
            if n.get('bends'):
                ev.append((off + 2, 0, bytes([0xE0 | c, 0, 64])))
            for dt, ctl, val in n.get('cc', []):
                ev.append((T(n['t'] + dt), 0, bytes([0xB0 | c, ctl, val])))
    ev.sort(key=lambda e: (e[0], e[1]))
    trk = bytearray()
    trk += vlq(0) + bytes([0xFF, 0x51, 0x03]) + (500000).to_bytes(3, 'big')
    last = 0
    for t, _, b in ev:
        trk += vlq(t - last) + b
        last = t
    trk += vlq(max(0, T(length_s) - last)) + bytes([0xFF, 0x2F, 0x00])
    with open(path, 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, 960))
        f.write(b'MTrk' + struct.pack('>I', len(trk)) + trk)


def fit(y, n):
    if y.ndim == 1:
        y = np.stack([y, y], 1)
    if len(y) >= n:
        return y[:n].astype(np.float32)
    return np.concatenate([y, np.zeros((n - len(y), 2), y.dtype)]).astype(np.float32)


# ---- loudness (ITU-R BS.1770-4) -------------------------------------------------------------------------------------
KB1, KA1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
KB2, KA2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]


def lufs(x):
    x = x if x.ndim == 2 else x[:, None]
    y = signal.lfilter(KB2, KA2, signal.lfilter(KB1, KA1, x, axis=0), axis=0)
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    ms = np.array([(y[i:i + blk] ** 2).mean(0).sum() for i in range(0, len(y) - blk + 1, hop)])
    L = -0.691 + 10 * np.log10(ms + 1e-15)
    g = ms[L > -70]
    if not len(g):
        return -70.0
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g = ms[(L > -70) & (L > rel)]
    return float(-0.691 + 10 * np.log10(g.mean()))


def curve(points, n):
    pts = sorted((float(t), float(v)) for t, v in points)
    dbs = np.interp(np.arange(n) / SR, [p[0] for p in pts], [p[1] for p in pts])
    g = np.power(10.0, dbs / 20.0).astype(np.float32)
    g[dbs <= -119.0] = 0.0
    return g


KK_MAJ = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
KK_MIN = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
NAMES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']


def key_of(mono):
    import librosa
    y = librosa.resample(mono.astype(np.float32), orig_sr=SR, target_sr=22050)
    c = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=2048).mean(1)
    sc = []
    for k in range(12):
        sc.append((np.corrcoef(c, np.roll(KK_MAJ, k))[0, 1], NAMES[k] + ' major'))
        sc.append((np.corrcoef(c, np.roll(KK_MIN, k))[0, 1], NAMES[k] + ' minor'))
    return sorted(sc, reverse=True)[:3]


def main():
    a = sys.argv[1:]
    stems_out = '--no-stems' not in a
    tmp = P('out', 'score_tmp')
    os.makedirs(tmp, exist_ok=True)
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'score_compose.py'), '-q'], capture_output=True,
                       text=True)
    print(r.stdout.strip())
    if r.returncode or 'checks: all clear' not in r.stdout:
        raise SystemExit('score_build: the composition checks failed\n' + r.stderr)
    G = json.load(open(P('audio', 'score', 'score_gm.json')))
    TOTAL = G['length_s']
    N = int(round(TOTAL * SR))
    # the sampler part
    samp_wav = os.path.join(tmp, 'sampler.wav')
    sdir = os.path.join(tmp, 'sampler_stems')
    if '--only-gm' not in a or not os.path.exists(samp_wav):
        cmd = [sys.executable, '-I', os.path.join(HERE, 'score_render.py'), P('audio', 'score', 'score_events.json'),
               samp_wav, '--float'] + (['--stems', sdir] if stems_out else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit('score_render failed:\n' + r.stderr[-2000:])
        print('sampler: ' + r.stdout.strip().splitlines()[-1])
    master = fit(sf.read(samp_wav, dtype='float32')[0], N)
    # the GM band
    allg = curve(G['all'], N)[:, None]
    ir = D.reverb_ir('room')
    stems = {}
    for stem in sorted({n['stem'] for n in G['notes']}):
        notes = [n for n in G['notes'] if n['stem'] == stem]
        mid = os.path.join(tmp, stem + '.mid')
        wav = os.path.join(tmp, stem + '.wav')
        write_midi(mid, notes, TOTAL, PAN.get(stem, 0.0))
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.5', '-r', str(SR), '-R', '0', '-C', '0', '-O', 'float',
                        '-T', 'wav', '-F', wav, SF2, mid], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        y = fit(sf.read(wav, dtype='float32')[0], N) * np.float32(D.lin(STEM_DB.get(stem, 0.0)))
        wet = D.convolve(y * np.float32(SEND.get(stem, 0.15)), ir)[:N].astype(np.float32)
        y = (y + wet) * allg
        master += y
        if stems_out:
            stems[stem] = y
        os.remove(wav)
        os.remove(mid)
        print('  %-8s %4d notes  peak %6.1f dBFS' % (stem, len(notes), D.db(np.abs(y).max() + 1e-12)))
    if stems_out and os.path.isdir(sdir):
        for f in sorted(os.listdir(sdir)):
            stems['s_' + f[:-4]] = fit(sf.read(os.path.join(sdir, f), dtype='float32')[0], N)
    # level: -20 LUFS, true peak no higher than -3 dBTP
    L0 = lufs(master)
    tp0 = D.true_peak(master)
    gain = min(TARGET_LUFS - L0, CEIL_DBTP - D.db(tp0))
    master *= np.float32(D.lin(gain))
    k = int(0.01 * SR)
    master[N - k:] *= D.rcos(k)[::-1][:, None].astype(np.float32)
    out = P('out', 'score.wav')
    sf.write(out, master, SR, subtype='PCM_24')
    L1 = lufs(master)
    tp1 = D.db(D.true_peak(master))
    print('score: %.2f s, %.1f LUFS, true peak %.1f dBTP (gain %+.1f dB) -> %s' % (N / SR, L1, tp1, gain, out))
    if stems_out:
        sd = P('out', 'score_stems')
        os.makedirs(sd, exist_ok=True)
        for kname, y in stems.items():
            sf.write(os.path.join(sd, kname + '.flac'), np.clip(y * np.float32(D.lin(gain)), -1, 1), SR,
                     subtype='PCM_24')
        print('stems: %d in %s' % (len(stems), sd))
    shutil.rmtree(tmp, ignore_errors=True)

    # ---- checks on the sound ---------------------------------------------------------------------------------------
    problems = []
    mono = master.mean(1)
    fr = int(0.05 * SR)

    def peak_db(t0, t1):
        seg = mono[int(t0 * SR):int(t1 * SR)]
        if len(seg) < fr:
            return -120.0
        return D.db(np.sqrt((seg[:len(seg) // fr * fr].reshape(-1, fr) ** 2).mean(1)).max() + 1e-12)

    for st in G['stops']:
        lv = peak_db(st['cut'] + 0.08, st['resume'] - 0.03)
        print('  stop %-8s %7.2f-%7.2f  loudest 50 ms %6.1f dBFS  "%s"' % (st['name'], st['cut'], st['resume'], lv,
                                                                           st['line']))
        if lv > -60:
            problems.append('the stop "%s" is not silent (%.1f dBFS)' % (st['line'], lv))
    tail = peak_db(TOTAL - 0.1, TOTAL)
    if tail > -60 or len(master) != N:
        problems.append('sound at the very end (%.1f dBFS) or wrong length' % tail)
    keys = key_of(mono)
    print('  key heard: ' + ', '.join('%s %.2f' % (n, c) for c, n in keys))
    if keys[0][1] not in ('Eb major', 'C minor'):
        problems.append('the score is heard in %s' % keys[0][1])
    # the voice band under speech, with the score 15 LU under the voice and no ducking yet
    v, vsr = sf.read(P('out', 'vo', 'narration.wav'), dtype='float32', always_2d=True)
    v = v.mean(1)
    if vsr != SR:
        raise SystemExit('narration is not 48 kHz')
    mus = mono[:len(v)] * D.lin(lufs(v[:, None]) - 15.0 - L1)
    sos = signal.butter(4, [300, 3400], 'bandpass', fs=SR, output='sos')
    vb, mb = signal.sosfilt(sos, v), signal.sosfilt(sos, mus)
    w = int(0.4 * SR)
    margins = []
    for s0, s1 in G['speech']:
        for t in np.arange(s0, s1 - 0.4 + 1e-9, 0.2):
            i = int(t * SR)
            vv, mm = D.rms(vb[i:i + w]), D.rms(mb[i:i + w])
            if vv > 1e-4:
                margins.append(D.db(vv) - D.db(mm + 1e-9))
    margins = np.array(margins)
    p5, p50 = np.percentile(margins, 5), np.percentile(margins, 50)
    print('  voice band under speech (score 15 LU under the voice, before ducking): the voice leads by %.1f dB '
          'median, %.1f dB in the worst 5%% of %d windows' % (p50, p5, len(margins)))
    if p5 < 10.0:
        problems.append('the score is loud in the voice band under speech (worst 5%%: %.1f dB under)' % p5)
    print('render checks: ' + ('all clear' if not problems else '\n  ' + '\n  '.join(problems)))


if __name__ == '__main__':
    main()
