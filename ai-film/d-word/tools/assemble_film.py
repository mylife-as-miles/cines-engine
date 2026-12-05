#!/usr/bin/env python3
"""THE D-WORD: put the film together from edit/cut_final.json, with the stings and the score. Free, made here.

    python tools/assemble_film.py edit/cut_final.json OUT.mp4 [--preset veryfast] [--crf 16] [--audio-only]
                                  [--report OUT.json]

Built on ../twelve/tools/assemble_film.py (sound in numpy, one mix, one mux) and tools/merge_parts.py (the picture
and the per-part levels). The cut file lists the parts in order:

  {"kind": "video", "id": "K05", "candidates": ["out/takes/K05_cel_v3.mp4", "out/takes/K05_cel_v2.mp4",
                                                  "out/takes/K05_cel.mp4"]}
      the first candidate that exists and opens is used (a file another job is still writing does not open);
  "status": "pending" skips a part (takes 13 and 14 until the author's takes are in and checked: set "ready");
  {"kind": "black", "id": "black", "dur": 4.04, "only_if_missing": "K14"}
      black, silent, only while K14 is not in the cut (the preview);
  "full_music": true on the parts where the score plays at full level (the black, the title and the credits).

Picture: every part scaled to 1920x1080 (Lanczos, accurate rounding, full chroma), 24 fps, yuv420p, straight cuts,
tagged BT.709; the takes keep their own colours (no grade).

Sound, all at 48 kHz in float:
  * each part's own sound set to -16 LUFS as merge_parts.py does: a plain gain when it fits under -1.5 dBFS, else
    the same gain with a fast peak limiter; 15 ms fades at every join. This is the dialogue bus.
  * the stings (audio/stings/placements.json): each at its take's start + "at", "gain_db", the first "play_s"
    seconds with a "fade_out" at the end.
  * the score cues ("score" in the cut file), anchored to a part's start; "cut_at_end_of" cuts a cue at that part's
    end (30 ms); "not_before_part" trims a cue's head to that part's start when the part is in the cut (fade in).
  * the score is ducked under the dialogue bus: a simple voice detector (energy in 300-3400 Hz above the take's own
    floor, and voicing: autocorrelation peak at 80-400 Hz), smoothed; about 25 dB under full while anyone speaks
    (gaps under 2.5 s held there), about 17 dB under between lines, 0 dB only over the full-music parts; every move
    is a 1.2 s ramp that is complete before the line starts (no pumping).
  * the whole to -16 LUFS integrated, sample peaks limited at -2.0 dBFS (so the true peak stays under -1 dBTP).
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import minimum_filter1d, maximum_filter1d, uniform_filter1d, median_filter

SR, FPS, W, H = 48000, 24, 1920, 1080
FR = 100  # envelope frames per second


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def probe(path):
    """(frames, has_audio) or None when the file does not open (missing, or still being written)."""
    if not os.path.exists(path):
        return None
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,nb_frames', '-of', 'csv=p=0', path],
                       capture_output=True, text=True)
    if r.returncode != 0 or 'video' not in r.stdout:
        return None
    n, aud = None, False
    for line in r.stdout.split():
        k = line.split(',')
        if k[0] == 'video' and len(k) > 1 and k[1].isdigit():
            n = int(k[1])
        if k[0] == 'audio':
            aud = True
    if n is None:
        q = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                            'stream=nb_read_frames', '-of', 'csv=p=0', path], capture_output=True, text=True)
        n = int(q.stdout.strip())
    return n, aud


def lufs_file(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); p = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)
    return (float(i[-1]) if i else -70.0), (float(p[-1]) if p else -99.0)


def lufs_arr(x, td, name='m'):
    p = '%s/%s.wav' % (td, name); sf.write(p, x, SR, subtype='FLOAT'); r = lufs_file(p); os.remove(p); return r


def decode(path, n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    return x[:n] if len(x) >= n else np.vstack([x, np.zeros((n - len(x), 2), np.float32)])


def limit(x, thr, attack_ms=1.5, release_ms=60.0):
    """Look-ahead peak limiter: the gain is down before each peak and comes back over release_ms."""
    a = max(1, int(attack_ms / 1000 * SR)); r = int(release_ms / 1000 * SR)
    pk = np.abs(x).max(axis=1)
    g = np.minimum(1.0, thr / np.maximum(pk, 1e-9)).astype(np.float32)
    g = minimum_filter1d(g, size=2 * a + 1 + r, origin=r // 2)   # covers the peak (+-a) and holds for r after
    g = uniform_filter1d(g, size=a + 1)                              # smooth without letting the peak through
    return x * g[:, None]


def vad(mono, floor_pct=15.0):
    """Voice mask at FR per second: band energy above the floor and voiced (80-400 Hz periodicity)."""
    sos = signal.butter(4, [300, 3400], btype='band', fs=SR, output='sos')
    b = signal.sosfiltfilt(sos, mono).astype(np.float32)
    hop = SR // FR; win = 2 * hop; n = len(mono) // hop
    pad = np.concatenate([b, np.zeros(win, np.float32)])
    idx = np.arange(n)[:, None] * hop + np.arange(win)[None, :]
    E = np.empty(n, np.float32); V = np.empty(n, np.float32)
    for s in range(0, n, 4000):
        fr = pad[idx[s:s + 4000]] * np.hanning(win).astype(np.float32)
        E[s:s + 4000] = 10 * np.log10((fr ** 2).mean(axis=1) + 1e-12)
        F = np.fft.rfft(fr, 2 * win, axis=1); ac = np.fft.irfft(np.abs(F) ** 2, axis=1)[:, :win]
        lo, hi = SR // 400, SR // 80
        V[s:s + 4000] = ac[:, lo:hi].max(axis=1) / (ac[:, 0] + 1e-12)
    floor = np.percentile(E, floor_pct)
    m = (E > floor + 9.0) & (V > 0.40) & (E > -62)
    m = median_filter(m.astype(np.uint8), size=7).astype(bool)
    m = maximum_filter1d(minimum_filter1d(m.astype(np.uint8), 1), 1).astype(bool)
    # close gaps under 0.35 s, drop runs under 0.12 s
    m = minimum_filter1d(maximum_filter1d(m.astype(np.uint8), 35), 35).astype(bool)
    m = maximum_filter1d(minimum_filter1d(m.astype(np.uint8), 12), 12).astype(bool)
    return m


def runs(mask):
    d = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def main():
    root = os.getcwd()
    cut = json.load(open(sys.argv[1])); out = sys.argv[2]
    preset, crf = opt('--preset', 'veryfast'), opt('--crf', '16')
    target = float(cut.get('target_lufs', -16.0))
    # ---- which parts, which files
    parts, have = [], set()
    for p in cut['parts']:
        if p.get('kind', 'video') == 'video':
            if p.get('status') == 'pending':
                print('%s: pending, skipped' % p['id']); continue
            for c in p.get('candidates', [p.get('file')]):
                pr = probe(c)
                if pr:
                    parts.append(dict(p, file=c, frames=pr[0], has_audio=pr[1])); have.add(p['id']); break
                print('%s: %s not usable (missing or still being written)' % (p['id'], c))
            else:
                print('%s: no usable file, skipped' % p['id'])
        else:
            parts.append(dict(p))
    parts = [p for p in parts if not (p.get('kind') == 'black' and p.get('only_if_missing') in have)]
    t = 0.0
    for p in parts:
        p['dur'] = p['frames'] / FPS if p.get('kind', 'video') == 'video' else round(float(p['dur']) * FPS) / FPS
        p['frames'] = int(round(p['dur'] * FPS)); p['t0'] = t; t += p['dur']; p['t1'] = t
    total = t; N = int(round(total * SR)); start = {p['id']: p for p in parts}
    for p in parts:
        print('%-8s %-45s %7.3f s  at %8.3f' % (p['id'], p.get('file', 'black'), p['dur'], p['t0']))
    report = {'parts': [{k: p[k] for k in ('id', 't0', 't1', 'dur') if k in p} | {'file': p.get('file', 'black')}
                        for p in parts], 'total_s': total}
    with tempfile.TemporaryDirectory(dir=opt('--tmp', None)) as td:
        # ---- dialogue bus: each part's own sound at -16 LUFS
        dia = np.zeros((N, 2), np.float32); xf = int(0.015 * SR)
        for p in parts:
            n = int(round(p['dur'] * SR)); s0 = int(round(p['t0'] * SR)); n = min(n, N - s0)
            if p.get('kind', 'video') != 'video' or not p.get('has_audio'):
                continue
            x = decode(p['file'], n); lu, pk = lufs_file(p['file'])
            if lu < -60:
                print('%s: silent' % p['id']); continue
            g = target - lu; x *= 10 ** (g / 20)
            how = 'gain %+.1f dB' % g
            if pk + g > -1.5:
                x = limit(x, 10 ** (-1.5 / 20)); how += ', peaks limited (%.1f dB over)' % (pk + g + 1.5)
            w = np.ones(n, np.float32); w[:xf] = np.linspace(0, 1, xf); w[-xf:] = np.linspace(1, 0, xf)
            dia[s0:s0 + n] = x * w[:, None]
            p['level'] = how; print('%s: %.1f LUFS, peak %.1f dBFS, %s' % (p['id'], lu, pk, how))
        # ---- voice detection on the takes' own sound
        nf = int(np.ceil(total * FR)); speech = np.zeros(nf, bool)
        for p in parts:
            if p.get('kind', 'video') == 'video' and p['id'].startswith('K'):
                a, b = int(round(p['t0'] * SR)), int(round(p['t1'] * SR))
                m = vad(dia[a:b].mean(axis=1)); f0 = int(round(p['t0'] * FR))
                speech[f0:f0 + len(m)] |= m[:nf - f0]
        lines = [(a / FR, b / FR) for a, b in runs(speech)]
        report['speech'] = [[round(a, 2), round(b, 2)] for a, b in lines]
        # ---- the score bus, ducked
        dk = cut.get('duck', {})
        sp_db, bw_db = float(dk.get('speech_db', -25)), float(dk.get('between_db', -17))
        full_gain = float(dk.get('full_gain_db', 2.0)); ramp = float(dk.get('ramp_s', 1.2)); hold = float(dk.get('hold_gap_s', 2.5))
        held = maximum_filter1d(speech.astype(np.uint8), 1).astype(bool)
        sp = minimum_filter1d(maximum_filter1d(held.astype(np.uint8), int(hold * FR)), int(hold * FR)).astype(bool)
        tgt = np.full(nf, bw_db, np.float32); tgt[sp] = sp_db
        for p in parts:
            if p.get('full_music'):
                tgt[int(p['t0'] * FR):int(np.ceil(p['t1'] * FR))] = 0.0
        L = int(ramp * FR) | 1
        env_db = uniform_filter1d(minimum_filter1d(tgt, size=L), size=L) + full_gain
        env = np.interp(np.arange(N) / SR, np.arange(nf) / FR, 10 ** (env_db / 20)).astype(np.float32)
        score = np.zeros((N, 2), np.float32); report['score'] = []
        for c in cut.get('score', []):
            if c['part'] not in start:
                print('score %s: part %s not in the cut, skipped' % (c['file'], c['part'])); continue
            x, sr = sf.read(c['file'], always_2d=True, dtype='float32'); assert sr == SR
            at = start[c['part']]['t0'] + float(c.get('at', 0.0)); head = 0.0
            nb = c.get('not_before_part')
            if nb in start and at < start[nb]['t0']:
                head = start[nb]['t0'] - at; at = start[nb]['t0']
                x = x[int(round(head * SR)):]
                fi = int(float(c.get('fade_in', 2.0)) * SR); x[:fi] *= (np.sin(np.linspace(0, np.pi / 2, fi)) ** 2)[:, None]
            end = at + len(x) / SR
            ce = c.get('cut_at_end_of')
            if ce in start and start[ce]['t1'] < end:
                end = start[ce]['t1']; x = x[:int(round((end - at) * SR))]
                k = int(0.03 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
            s0 = int(round(at * SR)); s1 = min(N, s0 + len(x)); score[s0:s1] += x[:s1 - s0]
            report['score'].append({'file': c['file'], 'film_start': round(at, 3), 'film_end': round(end, 3), 'file_from': round(head, 3)})
            print('score %s: %.2f-%.2f s (from file %.2f s)' % (os.path.basename(c['file']), at, end, head))
        score *= env[:, None]
        # ---- stings
        st = np.zeros((N, 2), np.float32); report['stings'] = []
        for s in json.load(open(cut['stings'])) if cut.get('stings') else []:
            s = dict(s, **cut.get('sting_overrides', {}).get(s['take'], {}))
            if s['take'] not in start:
                continue
            x, sr = sf.read(os.path.join(os.path.dirname(cut['stings']), s['file']), always_2d=True, dtype='float32')
            assert sr == SR
            x = x[:int(float(s.get('play_s', len(x) / SR)) * SR)] * 10 ** (float(s.get('gain_db', 0)) / 20)
            k = int(0.005 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]
            fo = int(float(s.get('fade_out', 0.5)) * SR); x[-fo:] *= np.linspace(1, 0, fo)[:, None]
            at = start[s['take']]['t0'] + float(s['at']) + float(s.get('shift', 0.0))
            s0 = int(round(at * SR)); s1 = min(N, s0 + len(x)); st[s0:s1] += x[:s1 - s0]
            over = [(a, b) for a, b in lines if b > at and a < at + len(x) / SR]
            report['stings'].append({'take': s['take'], 'file': s['file'], 'film_at': round(at, 3), 'end': round(at + len(x) / SR, 3),
                                     'voice_overlaps': [[round(a, 2), round(b, 2)] for a, b in over],
                                     'last_voice_before': round(max([b for a, b in lines if b <= at + 0.05] or [0]), 2)})
            print('sting %s %s at %.2f s; voice before ends %.2f; voice overlaps %s' % (
                s['take'], s['file'], at, report['stings'][-1]['last_voice_before'], report['stings'][-1]['voice_overlaps']))
        # ---- the mix
        mix = dia + score + st
        sf.write(td + '/dia.wav', dia, SR, subtype='FLOAT') if '--stems' in sys.argv else None
        mi, _ = lufs_arr(mix, td); g = target - mi; mix *= 10 ** (g / 20)
        mix = limit(mix, 10 ** (-2.0 / 20))
        mix[-int(0.015 * SR):] *= np.linspace(1, 0, int(0.015 * SR))[:, None]
        wav = opt('--wav', td + '/mix.wav'); sf.write(wav, mix, SR, subtype='PCM_24')
        if '--stems' in sys.argv:
            stem = os.path.splitext(out)[0]
            sf.write(stem + '_dia.wav', dia * 10 ** (g / 20), SR, subtype='PCM_16')
        del dia, score, st
        if '--audio-only' in sys.argv:
            print('audio only: %s' % wav); json.dump(report, open(opt('--report', '/dev/null'), 'w'), indent=1); return
        # ---- picture: each part encoded once into the segment folder (kept, and reused while the source is unchanged),
        # then joined with no re-encode and the mix laid on
        seg = opt('--segments', os.path.join(os.path.dirname(os.path.abspath(out)), 'parts_cache'))
        os.makedirs(seg, exist_ok=True); lst = []
        for p in parts:
            name = '%s/%s__%s_%d.mp4' % (seg, p['id'], os.path.splitext(os.path.basename(p.get('file', 'black')))[0], p['frames'])
            fresh = os.path.exists(name) and (p.get('kind', 'video') != 'video' or os.path.getmtime(name) > os.path.getmtime(p['file']))
            if not fresh:
                if p.get('kind', 'video') == 'video':
                    src = ['-i', p['file']]
                    vf = ('scale=%d:%d:flags=lanczos+accurate_rnd+full_chroma_int,fps=%d,setsar=1,format=yuv420p,'
                          'tpad=stop_mode=clone:stop=2' % (W, H, FPS))
                else:
                    src = ['-f', 'lavfi', '-i', 'color=black:s=%dx%d:r=%d:d=%.4f' % (W, H, FPS, p['dur'] + 0.5)]
                    vf = 'format=yuv420p,setsar=1'
                subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, '-vf', vf, '-frames:v', str(p['frames']), '-an',
                                '-c:v', 'libx264', '-crf', crf, '-preset', preset, '-tune', 'animation', '-pix_fmt', 'yuv420p',
                                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                                '-r', str(FPS), name + '.tmp.mp4'], check=True)
                os.replace(name + '.tmp.mp4', name)
                print('encoded %s' % os.path.basename(name))
            lst.append(name)
        open(td + '/list.txt', 'w').write(''.join("file '%s'\n" % x for x in lst))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', td + '/list.txt', '-i', wav,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                        '-movflags', '+faststart', '-t', '%.4f' % total, out], check=True)
        fi, fp = lufs_file(out)
        report['out'] = out; report['lufs'] = fi; report['peak'] = fp
        print('wrote %s: %.3f s (%d frames), %.1f LUFS, peak %.1f dBFS' % (out, total, int(round(total * FPS)), fi, fp))
        if opt('--report', None):
            json.dump(report, open(opt('--report', None), 'w'), indent=1)


if __name__ == '__main__':
    main()
