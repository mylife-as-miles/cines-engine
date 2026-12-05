#!/usr/bin/env python3
"""The film so far, cut v29: cut v28, then Q12 playing whole ("That will carry you" ... "We would have you come down").
Editing only: every picture is from takes the film already has.

    /root/leonxlnx/earshot/.venv/bin/python tools/combine_film_v29.py
        ->  out/review/film_v29.mp4, out/review/film_v29_full.mp4 (a smaller copy of the whole film),
            out/review/film_v29_hall.mp4 (from the end of the descent to the end), out/edits/film_v29.wav,
            edit/film_v29.edl.json

PICTURE
  Cut v28, frame for frame (its picture stream is copied, not encoded again), to the end of Serath's look. Then Q12's
  two takes, each whole and in order:
    take A   Karst before the plain: "That will carry you." ... "It is stone." ... "It has no children."
             Serath: "And your price."
    take B   Karst: "The fleet at anchor, colours struck." ... "And the lands that carry you are no longer yours."
             Serath: "You would have us fall."
             Karst: "No. We would have you come down."
             Serath, silent
  No shot is shortened, slowed, re-framed or re-graded, and every line is on the one who says it.

SOUND
  Cut v28's sound, to the sample, as far as its last seconds. Its song no longer goes out there: it comes up a little
  over her look and the first sight of the plain, then lies 25 dB under its full level through the whole of this talk,
  without coming up between the lines. The song itself ends as the scene does (its last note is at 4:12 of the film).
  Each take's own sound carries its talk, its voices set to the level of the voices before it; the room's air, made
  from take A's own, runs across the two joins. Nothing is added: no effect, no made sound.
"""
import io, json, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import combine_film_v28 as v28                                              # for the song's arithmetic and cut v28's own numbers; its main() is not run

v25, FPS, SR, W, H, N17 = v28.v25, v28.FPS, v28.SR, v28.W, v28.H, v28.N17
S, T, rms, db, HIT = v28.S, v28.T, v28.rms, v28.db, v28.HIT
TAKE_A, TAKE_B = 'out/takes/Q12A_t1.mp4', 'out/takes/Q12B_t1.mp4'
N_A, CUT_A = 313, 188                                                      # take A: frames, and its one cut
N_B, CUTS_B = 457, (164, 254, 377)                                         # take B: frames, and its three cuts
LINES_A = ((1.2, 2.2), (3.7, 4.7), (6.2, 7.3), (10.2, 10.9))               # who speaks when in each take, in seconds (measured)
LINES_B = ((0.9, 2.8), (4.6, 6.8), (9.0, 10.0), (11.9, 12.2), (14.1, 15.3))
V28_ADDED = (190, 84, 103, 135, 53)                                        # what cut v28 added to cut v27, in frames


def spans_v28():
    """who speaks when, and where the song comes up, in cut v28: its own arithmetic, so that its song can be taken out to the sample"""
    a27 = [N17 + int(s) for s in np.cumsum((0,) + v28.V27_SHOTS)[:-1]]; n27 = N17 + sum(v28.V27_SHOTS)
    t_v1 = 147.904; t_talk = T(a27[3]); t_hall = T(a27[4]); q9 = T(a27[5]); q10 = T(a27[9])
    talk = [(t_v1, t_v1 + 2.04), (t_talk + 9.80 - 214 / FPS, t_talk + 10.88 - 214 / FPS), (q9 + 0.5, q9 + 6.1), (q9 + 6.8, q9 + 8.8), (q9 + 12.7, q9 + 14.6),
            (q9 + 17.07, q9 + 17.75)] + [(q10 + a, q10 + b) for a, b in ((1.7, 2.45), (4.0, 5.05), (6.65, 8.25), (9.75, 10.4), (16.4, 17.3))]
    seen = [(t_hall + 0.2, q9 + 0.2), (q9 + 9.9, q9 + 12.3), (q10 + 11.2, q10 + 13.6)]
    at = [n27 + int(s) for s in np.cumsum((0,) + V28_ADDED)[:-1]]; t_a, t_h, t_c = T(at[0]), T(at[1]), T(at[2]); c1 = v28.CUTS[1]
    q11 = [(t_a + a, t_a + b) for a, b in v28.LINES[:3]] + [(t_c + a - T(c1), t_c + b - T(c1)) for a, b in v28.LINES[3:]]
    return n27 + sum(V28_ADDED), talk + q11, seen + [(t_h + 0.2, t_c + 0.2)], q11


def main():
    run, grab = v25.run, v25.grab
    band = int(round(W / 2.39 / 2) * 2); top = (H - band) // 2
    def matte(fr):
        fr = np.array(fr); fr[:, :top] = 0; fr[:, top + band:] = 0; return fr
    # ---------------- picture
    n28, talk28, seen28, q11 = spans_v28()
    a = matte(grab(TAKE_A, 0, N_A)); b = matte(grab(TAKE_B, 0, N_B)); assert len(a) == N_A and len(b) == N_B, (len(a), len(b))
    cb = (0,) + CUTS_B + (N_B,)
    seq = [('Karst before the plain: "That will carry you." "It is stone." "It has no children."', a[:CUT_A]), ('Serath: "And your price."', a[CUT_A:]),
           ('Karst: "The fleet at anchor, colours struck." "And the lands that carry you are no longer yours."', b[cb[0]:cb[1]]), ('Serath: "You would have us fall."', b[cb[1]:cb[2]]),
           ('Karst: "No. We would have you come down."', b[cb[2]:cb[3]]), ('Serath, silent', b[cb[3]:cb[4]])]
    starts = np.cumsum([0] + [len(s[1]) for s in seq]); n = n28 + int(starts[-1]); at = [n28 + int(s) for s in starts[:-1]]
    out = P('out/review/film_v29.mp4'); a_mp4 = P('out/edits/_v29_a.mp4'); b_mp4 = P('out/edits/_v29_b.mp4'); lst = P('out/edits/_v29.txt'); silent = P('out/edits/_v29_silent.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-i', P('out/review/film_v28.mp4'), '-map', '0:v', '-c:v', 'copy', '-an', a_mp4)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an',
                            '-c:v', 'libx264', '-crf', '13', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                            '-color_trc', 'bt709', '-video_track_timescale', '12288', b_mp4], stdin=subprocess.PIPE)
    for _, fr in seq:
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    open(lst, 'w').write(f"file '{a_mp4}'\nfile '{b_mp4}'\n")
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', silent)

    # ---------------- sound
    N = S(n); N28 = S(n28); mix = np.zeros((N, 2), np.float32)
    old, sr = sf.read(P('out/edits/film_v28.wav'), always_2d=True); assert sr == SR and len(old) == N28, (sr, len(old), N28); old = old.astype(np.float32)
    ix, song28, _ = v28.song_under(n28, talk28, seen28)
    bare = old.copy(); bare[ix:] -= song28                                    # cut v28 without its song
    def cor(x, a_s, b_s):
        seg = slice(int(a_s * SR), int(b_s * SR)); return float(np.corrcoef(x[seg, 0], song28[seg.start - ix:seg.stop - ix, 0])[0, 1])
    checks = {f'{a_s:.0f}-{b_s:.0f} s': (round(cor(old, a_s, b_s), 3), round(cor(bare, a_s, b_s), 4)) for a_s, b_s in ((160.0, 166.0), (201.5, 204.5))}
    assert all(abs(c[1]) < 0.05 < c[0] for c in checks.values()), checks      # the song is out of it
    mix[:N28] += bare
    def take_sound(path, frames):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P(path), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'wav', '-'], capture_output=True, check=True).stdout
        t, _ = sf.read(io.BytesIO(raw), always_2d=True); t = t.astype(np.float32); L = S(frames); return np.concatenate([t, np.zeros((max(0, L - len(t)), 2), np.float32)])[:L]
    sp = butter(4, [300, 3400], btype='bandpass', fs=SR, output='sos')
    def voice_db(x, spans):
        y = sosfiltfilt(sp, x.mean(1)); return float(20 * np.log10(np.sqrt(np.mean(np.concatenate([y[int(s * SR):int(e * SR)] for s, e in spans]) ** 2)) + 1e-9))
    before = voice_db(bare, q11)                                              # Q11's six phrases, as they stand in the film
    ta = take_sound(TAKE_A, N_A); tb = take_sound(TAKE_B, N_B)
    gain_a = float(np.clip(before - voice_db(ta, LINES_A), -8.0, 6.0)); gain_b = float(np.clip(before - voice_db(tb, LINES_B), -8.0, 6.0)); ta *= db(gain_a); tb *= db(gain_b)
    def lay(x, tm, fin=0.03, fout=0.03):
        x = x.copy(); i0, i1 = int(fin * SR), int(fout * SR)
        if i0: x[:i0] *= np.linspace(0, 1, i0)[:, None]
        if i1: x[-i1:] *= np.linspace(1, 0, i1)[:, None]
        i = int(round(tm * SR)); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x
    t_a, t_b = T(at[0]), T(at[2])
    lay(ta, t_a, fin=0.04, fout=0.25); lay(tb, t_b, fin=0.04, fout=0.25)
    # the room's air, made from take A's own (its last second and a quarter, where nobody speaks), across the two joins
    x9 = ta[int(11.6 * SR):int(12.85 * SR)]; nfft = 4096
    spec = np.mean([np.abs(np.fft.rfft(x9[i:i + nfft, 0] * np.hanning(nfft))) for i in range(0, len(x9) - nfft, nfft // 4)], axis=0)
    rng = np.random.default_rng(29)
    def tone(need):
        wn = rng.standard_normal(need + 2 * nfft).astype(np.float32); o = np.zeros(need + 3 * nfft, np.float32); win = np.hanning(nfft).astype(np.float32)
        for i in range(0, need + nfft, nfft // 2):
            o[i:i + nfft] += np.fft.irfft(np.fft.rfft(wn[i:i + nfft] * win) * spec, nfft).astype(np.float32) * win
        return o[nfft:nfft + need]
    def room(a_s, b_s, fin, fout):
        need = int((b_s - a_s) * SR); r = np.stack([tone(need), tone(need)], 1); r *= rms(x9) / rms(r); lay(r, a_s, fin=fin, fout=fout)
    room(t_a - 0.35, t_a + 0.12, 0.25, 0.12); room(t_b - 0.35, t_b + 0.12, 0.25, 0.12)
    # the song: down through the whole of this talk as one stretch
    new_talk = [(t_a + LINES_A[0][0], t_b + LINES_B[-1][1])]
    talk = talk28 + new_talk; seen = seen28
    ix, song, env_db = v28.song_under(n, talk, seen)
    mix[ix:] += song
    same_to = int((q11[-1][1] - 1.5) * SR); dif = float(np.abs(mix[:same_to] - old[:same_to]).max())     # before the end of cut v28's last line nothing has changed
    peak = float(np.abs(mix).max()); wav = P('out/edits/film_v29.wav'); sf.write(wav, mix, SR, subtype='PCM_24')
    run('ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
        '-t', f'{n / FPS:.4f}', '-movflags', '+faststart', out)
    for p_ in (a_mp4, b_mp4, lst, silent):
        os.remove(p_)
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out],
                             capture_output=True, text=True).stdout.strip())
    if got != n:
        sys.exit(f'frame count {got}, expected {n}')
    run('ffmpeg', '-v', 'error', '-y', '-ss', '137.0', '-i', out, '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '224k',
        '-movflags', '+faststart', P('out/review/film_v29_hall.mp4'))
    run('ffmpeg', '-v', 'error', '-y', '-i', out, '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
        '-movflags', '+faststart', P('out/review/film_v29_full.mp4'))
    tt = lambda s: int((s - (HIT + 0.02)) * SR)
    said = [(t_a + x0, t_a + x1) for x0, x1 in LINES_A] + [(t_b + x0, t_b + x1) for x0, x1 in LINES_B]
    rec = {'file': 'out/review/film_v29.mp4', 'frames': n, 'seconds': round(n / FPS, 4), 'is': 'cut v28 (frames 0 to %d), then Q12 take A and take B, each whole' % (n28 - 1),
           'shots_added': [{'name': nm, 'starts_at_s': round(T(k), 3), 'frames': len(fr)} for (nm, fr), k in zip(seq, at)],
           'take_gain_db': {'A': round(gain_a, 2), 'B': round(gain_b, 2)}, 'spoken_at_s': [[round(x0, 2), round(x1, 2)] for x0, x1 in said],
           'song_db_at_s': {str(s): round(float(env_db[tt(s)]), 1) for s in (213.0, 215.0, 216.0, 217.0, 218.5, 225.5, 229.0, 240.0, 246.5, 248.5)},
           'song_out_of_cut_v28_check': checks, 'sound_unchanged_before_s': round(same_to / SR, 2), 'largest_difference_there': dif, 'peak_dbfs': round(float(20 * np.log10(peak + 1e-9)), 2),
           'for_the_next_cut': {'talk_spans_s': [[float(x0), float(x1)] for x0, x1 in talk], 'seen_spans_s': [[float(x0), float(x1)] for x0, x1 in seen]}}
    json.dump(rec, open(P('edit/film_v29.edl.json'), 'w'), indent=1); rec.pop('for_the_next_cut'); print(json.dumps(rec))


if __name__ == '__main__':
    main()
