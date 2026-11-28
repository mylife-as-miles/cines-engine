#!/usr/bin/env python3
"""Cut v30, two versions to compare: cut v29's picture, with the string theme laid under the hall in two ways.
Editing only. Cut v29 itself is not changed.

    /root/leonxlnx/earshot/.venv/bin/python tools/combine_film_v30.py
        ->  out/review/film_v30a.mp4, film_v30b.mp4 (the whole film, each)
            out/review/film_v30a_hall.mp4, film_v30b_hall.mp4 (from the end of the descent to the end)
            out/edits/film_v30a.wav, film_v30b.wav, edit/film_v30.edl.json

  A   the song as in cut v29 until Karst's "Every bell is a mountain now.", where it leaves; the strings enter on her
      hand on the shard (3:21) and carry to the end.
  B   the song leaves after its hit, as the yard ends; the strings carry the whole hall from its first wide (2:34).

THE THEME  audio/score/THEME_demo1.mp3 came back in E major. The song is in E-flat minor. The theme is played a
semitone lower by slowing it 5.6 % (tape speed: no processing of the sound itself), which puts it in E-flat major, on
the song's own key-note. It lies about 26 dB under its full level while anyone speaks, about 6 dB higher where there
is a gap in the talk, and comes up where nobody speaks and something is seen: the hand, and her silence at the end.

THE PICTURE is cut v29's stream, copied. Every other sound is cut v29's, to the sample: its song is taken out by the
same arithmetic that laid it, and put back with its new ending.
"""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import combine_film_v29 as v29                                              # its main() is not run
from stretch import tape

v28, v25, FPS, SR = v29.v28, v29.v25, v29.FPS, v29.SR
S, T, rms, db = v29.S, v29.T, v29.rms, v29.db
THEME = 'audio/score/THEME_demo1.mp3'
UNDER_VOICE_DB = -46.0                                                      # where the theme sits, 300 to 3,400 Hz, while anyone speaks (the quietest line is at -31)
GAP_UP, SEEN_UP = 6.0, 13.0                                                 # how far it comes up in a gap in the talk, and where nobody speaks and something is seen


def levels(tt, talk, seen, talk_db):
    """the theme's level over film time: down under each stretch of talk, up a little between, up more where something is seen"""
    target = np.full(len(tt), talk_db + GAP_UP, np.float32)
    for a, b in seen:
        target[(tt >= a) & (tt < b)] = talk_db + SEEN_UP
    merged = []
    for a, b in sorted(talk):
        if merged and a - merged[-1][1] < 2.6:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a, b])
    for a, b in merged:
        target[(tt >= a - 0.9) & (tt < b + 0.8)] = talk_db
    k = int(1.4 * SR); ker = np.hanning(k).astype(np.float32); ker /= ker.sum()
    return np.convolve(np.concatenate([np.full(k, target[0], np.float32), target, np.full(k, target[-1], np.float32)]), ker, 'same')[k:-k]


def ramp(tt, a, b, up):
    r = np.clip((tt - a) / (b - a), 0, 1); r = r * r * (3 - 2 * r); return r if up else 1 - r


def main():
    run = v25.run
    edl = json.load(open(P('edit/film_v29.edl.json'))); n = edl['frames']; N = S(n)
    talk = [tuple(x) for x in edl['for_the_next_cut']['talk_spans_s']]; seen = [tuple(x) for x in edl['for_the_next_cut']['seen_spans_s']]
    lines = [tuple(x) for x in edl['spoken_at_s']]                           # Q12's own lines, one by one
    old, sr = sf.read(P('out/edits/film_v29.wav'), always_2d=True); assert sr == SR and len(old) == N, (sr, len(old), N); old = old.astype(np.float32)
    ix, song29, _ = v28.song_under(n, talk, seen)
    bare = old.copy(); bare[ix:] -= song29                                    # cut v29 without its song
    def cor(x, a_s, b_s):
        seg = slice(int(a_s * SR), int(b_s * SR)); return float(np.corrcoef(x[seg, 0], song29[seg.start - ix:seg.stop - ix, 0])[0, 1])
    checks = {f'{a_s:.0f}-{b_s:.0f} s': (round(cor(old, a_s, b_s), 3), round(cor(bare, a_s, b_s), 4)) for a_s, b_s in ((160.0, 166.0), (201.5, 204.5), (224.3, 226.9))}
    assert all(abs(c[1]) < 0.06 for c in checks.values()), checks
    # the theme, a semitone down by speed alone
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P(THEME), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    th = tape(np.frombuffer(raw, np.float32).reshape(-1, 2), -1.0)
    band = sosfiltfilt(butter(4, [300, 3400], btype='bandpass', fs=SR, output='sos'), th[:int(100 * SR)].mean(1))
    th_band = float(20 * np.log10(np.sqrt((band ** 2).mean()) + 1e-9)); talk_db = UNDER_VOICE_DB - th_band
    tsong = np.arange(N - ix) / SR + (v29.HIT + 0.02)                         # film time of each sample of the song
    out = {}
    for tag, t0, fade_in, song_out, seen_x, talk_x in (
            ('a', 200.95, 1.6, (198.4, 201.0), [(201.45, 204.95)], [s for s in talk if s[1] > 199.0]),
            ('b', 153.6, 2.6, (150.0, 155.2), list(seen), [s for s in talk if s[1] > 152.0])):
        mix = bare.copy()
        mix[ix:] += song29 * ramp(tsong, song_out[0], song_out[1], False)[:, None].astype(np.float32)
        i0 = int(round(t0 * SR)); L = min(len(th), N - i0); tt = np.arange(L) / SR + t0
        seen_all = seen_x + [(lines[-1][1] + 0.7, T(n))]                     # her silence after "come down"
        talk_all = [s for s in talk_x if s[1] - s[0] < 20] + lines            # each line of the last talk by itself, not as one stretch
        env = levels(tt, talk_all, seen_all, talk_db) + 20 * np.log10(np.maximum(ramp(tt, t0, t0 + fade_in, True), 1e-4)) + 20 * np.log10(np.maximum(ramp(tt, T(n) - 1.6, T(n) - 0.05, False), 1e-4))
        mix[i0:i0 + L] += th[:L] * db(env)[:, None].astype(np.float32)
        peak = float(np.abs(mix).max())
        if peak > 0.89:
            sys.exit(f'{tag}: peak {20 * np.log10(peak):.2f} dBFS')
        wav = P(f'out/edits/film_v30{tag}.wav'); sf.write(wav, mix, SR, subtype='PCM_24')
        mp4 = P(f'out/review/film_v30{tag}.mp4')
        run('ffmpeg', '-v', 'error', '-y', '-i', P('out/review/film_v29.mp4'), '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
            '-t', f'{n / FPS:.4f}', '-movflags', '+faststart', mp4)
        run('ffmpeg', '-v', 'error', '-y', '-ss', '137.0', '-i', mp4, '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '224k',
            '-movflags', '+faststart', P(f'out/review/film_v30{tag}_hall.mp4'))
        at = lambda s: round(float(env[int((s - t0) * SR)]), 1) if s >= t0 else None
        unchanged_to = min(song_out[0], t0) - 0.2; dif = float(np.abs(mix[:int(unchanged_to * SR)] - old[:int(unchanged_to * SR)]).max())
        out[tag] = {'file': os.path.relpath(mp4, HERE), 'theme_starts_at_s': t0, 'song_leaves_between_s': list(song_out), 'theme_db_at_s': {str(s): at(s) for s in (156.0, 170.0, 203.0, 210.0, 216.0, 232.0, 244.5, 247.6)},
                    'peak_dbfs': round(20 * np.log10(peak), 2), 'sound_unchanged_before_s': round(unchanged_to, 2), 'largest_difference_there': dif}
    rec = {'frames': n, 'seconds': round(n / FPS, 4), 'picture': 'cut v29, copied', 'theme': THEME, 'theme_played': 'a semitone lower by speed (5.6 % slower): E major to E-flat major',
           'theme_gain_under_a_voice_db': round(talk_db, 1), 'comes_up_in_a_gap_db': GAP_UP, 'comes_up_where_something_is_seen_db': SEEN_UP, 'song_out_of_cut_v29_check': checks, 'versions': out}
    json.dump(rec, open(P('edit/film_v30.edl.json'), 'w'), indent=1); print(json.dumps(rec))


if __name__ == '__main__':
    main()
