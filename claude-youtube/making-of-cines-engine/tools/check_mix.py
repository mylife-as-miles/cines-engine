# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""Check the mix by measurement (Claude cannot hear it; the author's ears decide).

  uv run tools/check_mix.py [--name making_mix]          -> out/mix/check.json (and out/mix/<name>_aac.m4a)

1. Loudness: ffmpeg ebur128 (integrated, LRA, true peak, sample peak) on the WAV master, and again after an AAC 256 kbps
   encode, the way YouTube receives it (true peak must stay at or under -1.5 dBTP there).
2. Joins: at every music turn, fade, stop-down and bar-line splice in out/mix/report.json, on the music stem and on the
   mix: the largest sample-to-sample step within 20 ms against the largest elsewhere in the second around it, and the
   energy above 7 kHz in 2 ms frames against the median there (a click is a step and a burst of top end at once).
   Then a scan of the whole music stem for isolated sample jumps (a second difference 25 times its local level).
3. Film clips: for each insert with its own sound, its loudness on the clips stem, the music stem under it (only the
   air floor should be there), and whether it clears the voice: the narration's speaking time inside it (10 ms frames
   over -45 dBFS), any word overlapping it, and the gaps to the words either side.
4. The voice/music gap by chapter and by bed, the effects by class, from report.json.
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MIX = os.path.join(ROOT, 'out', 'mix'); SR = 48000
SOS_K = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1.0, -1.69065929318241, 0.73248077421585],
                  [1.0, -2.0, 1.0, 1.0, -1.99004745483398, 0.99007225036621]])


def ebur(path):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true+sample', '-f', 'null', '-'], capture_output=True, text=True).stderr
    def grab(key, after):
        i = r.rfind(after); j = r.find(key, i); return float(r[j + len(key):].split()[0])
    return {'integrated_lufs': grab('I:', 'Integrated loudness'), 'lra_lu': grab('LRA:', 'Loudness range'),
            'true_peak_dbtp': grab('Peak:', 'True peak'), 'sample_peak_dbfs': grab('Peak:', 'Sample peak')}


def tp_fine(path):
    """true peak (4x oversampled, 0.01 dB) of any file ffmpeg can decode, and where it is"""
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2); best, where, C = 0.0, 0.0, SR * 20
    for a in range(0, len(x), C):
        up = np.abs(signal.resample_poly(x[a:a + C + 256].astype(np.float64), 4, 1, axis=0)).max(axis=1); m = up.max()
        if m > best: best, where = m, a / SR + np.argmax(up) / 4 / SR
    return round(float(20 * np.log10(best)), 2), round(float(where), 2)


def seg(path, t0, t1):
    i0 = max(0, int(t0 * SR)); return sf.read(path, start=i0, stop=max(i0 + 1, int(t1 * SR)), dtype='float64')[0]


def loud(x):
    if len(x) < 2: return -99.0
    k = signal.sosfilt(SOS_K, x, axis=0); p = (k ** 2).sum(axis=1).mean() if k.ndim > 1 else (k ** 2).mean()
    return float(-0.691 + 10 * np.log10(p + 1e-12))


def click_at(path, t, win=0.02, ctx=1.0):
    x = seg(path, t - ctx, t + ctx); c = int(ctx * SR); w = int(win * SR)
    if len(x) < 2 * c: return None
    d = np.abs(np.diff(x, axis=0)).max(axis=1)
    inner = d[c - w:c + w]; outer = np.concatenate([d[:c - w], d[c + w:]])
    step_db = 20 * np.log10((inner.max() + 1e-9) / (outer.max() + 1e-9))
    hp = signal.sosfilt(signal.butter(4, 7000, 'highpass', fs=SR, output='sos'), x.mean(axis=1))
    f = int(0.002 * SR); n = len(hp) // f; e = (hp[: n * f] ** 2).reshape(n, f).mean(axis=1)
    ci = c // f; wi = w // f
    burst_db = 10 * np.log10((e[ci - wi:ci + wi].max() + 1e-15) / (np.median(e) + 1e-15))
    return {'t': round(t, 3), 'step_db': round(float(step_db), 1), 'hf_burst_db': round(float(burst_db), 1),
            'level_db': round(float(20 * np.log10(np.abs(x[c - w:c + w]).max() + 1e-9)), 1)}


def jump_scan(path, chunk_s=30):
    """isolated sample jumps: |second difference| over 25x its 20 ms RMS, where the signal is above -60 dBFS"""
    info = sf.info(path); hits = []
    for a in range(0, info.frames, chunk_s * SR):
        x = sf.read(path, start=a, stop=min(info.frames, a + chunk_s * SR + 2), dtype='float64')[0].mean(axis=1)
        d2 = np.abs(np.diff(x, 2)); rms = np.sqrt(uniform_filter1d(d2 ** 2, int(0.02 * SR)) + 1e-18)
        lvl = np.sqrt(uniform_filter1d(x[1:-1] ** 2, int(0.02 * SR)))
        idx = np.where((d2 > 25 * rms) & (lvl > 1e-3))[0]
        if len(idx):
            keep = [idx[0]] + [i for p, i in zip(idx[:-1], idx[1:]) if i - p > SR // 10]
            hits.extend(round((a + i + 1) / SR, 3) for i in keep)
    return hits


def main():
    A = sys.argv[1:]; name = A[A.index('--name') + 1] if '--name' in A else 'making_mix'
    wav = os.path.join(MIX, name + '.wav'); R = json.load(open(os.path.join(MIX, 'report.json')))
    st = {k: os.path.join(MIX, 'stems', k + '.flac') for k in ('voice', 'music', 'fx', 'clips')}
    out = {'mix': name}
    out['master_wav'] = ebur(wav)
    aac = os.path.join(MIX, name + '_aac.m4a')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', wav, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', aac], check=True)
    out['after_aac_256k'] = ebur(aac)
    out['after_aac_256k']['true_peak_fine_dbtp'], out['after_aac_256k']['true_peak_at_s'] = tp_fine(aac)
    print('master', out['master_wav'], '\nafter AAC', out['after_aac_256k'], flush=True)
    # joins
    ev = []
    for m in R['music']:
        ev += [('turn in', m['bed'], m['t0']), ('fade start', m['bed'], m['a']), ('fade end', m['bed'], m['b'])]
        ev += [('splice', m['bed'], t) for t in m.get('splices_at', [])]
    T = R['total']; rows = []
    for kind, bed, t in sorted(ev, key=lambda e: e[2]):
        if t < 1.0 or t > T - 1.0: continue
        cm = click_at(st['music'], t); cx = click_at(wav, t)
        if cm: rows.append({'kind': kind, 'bed': bed, **cm, 'mix_step_db': cx['step_db'] if cx else None, 'mix_hf_burst_db': cx['hf_burst_db'] if cx else None})
    sus = [r for r in rows if r['step_db'] > 3 and r['hf_burst_db'] > 12]
    out['joins'] = {'checked': len(rows), 'suspect': sus, 'max_step_db': max(r['step_db'] for r in rows), 'max_hf_burst_db': max(r['hf_burst_db'] for r in rows),
                    'rows': rows}
    print(f"joins: {len(rows)} checked, {len(sus)} suspect; largest step {out['joins']['max_step_db']} dB, largest top-end burst {out['joins']['max_hf_burst_db']} dB", flush=True)
    jumps = jump_scan(st['music'])
    near = [t for t in jumps if any(abs(t - e[2]) < 0.05 for e in ev)]
    out['music_sample_jumps'] = {'count': len(jumps), 'at_joins': near, 'first_50': jumps[:50]}
    print(f'music stem: {len(jumps)} isolated sample jumps, {len(near)} of them at a join', flush=True)
    # clips
    cl = []
    W = json.load(open(os.path.join(ROOT, 'audio', 'vo', 'words.json')))['words']
    nar = os.path.join(ROOT, 'out', 'vo', 'narration.wav')
    for c in R.get('clips', []):
        a, b = c['t0'], c['t1']
        v = seg(nar, a, b); v = v if v.ndim == 1 else v.mean(axis=1); h = SR // 100; nv = len(v) // h
        talk = (10 * np.log10((v[: nv * h] ** 2).reshape(nv, h).mean(axis=1) + 1e-12) > -45).sum() * 0.01 if nv else 0.0
        before = max([w['t1'] for w in W if w['t1'] <= a + 0.3] or [0.0]); after = min([w['t0'] for w in W if w['t0'] >= b - 0.3] or [R['total']])
        inside = [w['w'] for w in W if w['t0'] < b and w['t1'] > a]
        cl.append({'name': c['name'], 'seq': c.get('seq'), 'made_sound': bool(c.get('made_sound')), 't0': a, 't1': b, 'clip_lufs': round(loud(seg(st['clips'], a, b)), 1),
                   'level_re_voice_in_mix_db': c.get('level_re_voice_in_mix_db'),
                   'music_under_lufs': round(loud(seg(st['music'], a + 0.05, b - 0.05)), 1),
                   'narration_speaking_s': round(float(talk), 2), 'words_overlapping': inside,
                   'gap_after_last_word_s': round(a - before, 2), 'gap_before_next_word_s': round(after - b, 2),
                   'clears_the_voice': bool(talk <= 0.05 and not inside), 'mix_lufs': round(loud(seg(wav, a, b)), 1)})
    out['clips'] = cl
    for c in cl: print('clip', c)
    out['voice_music_gap'] = {'median': R['master']['music_minus_voice_in_speech_db'], 'by_chapter': R['master']['music_minus_voice_by_chapter_db'],
                              'by_bed': R['master']['music_minus_voice_by_bed_db']}
    out['effects_by_class'] = R['effects']['heard_re_voice_db_by_class']
    json.dump(out, open(os.path.join(MIX, 'check.json'), 'w'), indent=1)
    print('wrote out/mix/check.json')


if __name__ == '__main__':
    main()
