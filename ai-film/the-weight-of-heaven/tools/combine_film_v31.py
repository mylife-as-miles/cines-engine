#!/usr/bin/env python3
"""Cut v31: cut v29's picture, then Q13, the truce, playing whole; the string theme under the hall in cut v30's two ways.
Editing only: every picture is from takes the film already has.

    /root/leonxlnx/earshot/.venv/bin/python tools/combine_film_v31.py
        ->  out/review/film_v31a.mp4, film_v31b.mp4 (the whole film, each), film_v31a_full.mp4 (a smaller copy),
            film_v31b_hall.mp4 (from the end of the descent to the end),
            out/review/Q13_scene.mp4 (the scene as it stands in cut v31a, from her silence before it),
            out/review/Q13_scene_alt.mp4 (the same with two edits, to compare: see below),
            out/edits/film_v31a.wav, film_v31b.wav, edit/film_v31.edl.json
    ... tools/combine_film_v31.py --alt     makes only Q13_scene_alt.mp4 again

PICTURE
  Cut v29, frame for frame (its picture stream is copied), to the end of Serath's silence. Then Q13's three takes, each
  whole and in the film's order:
    take A   Karst: "A truce." ... "No hand raised against anyone who comes down unarmed, until the harvest is in."
             the new sheet: its grey seals and the empty place
             Karst: "Ten." ... "The eleventh is in the courtyard, handing out spears."
    take B   Serath: "Give me time." ... "I will put it to the Council."
             Karst: "We gave you time once." ... "You are still spending it."
             Serath, silent
    take C   her gloved hand takes the shard
  No shot is shortened, slowed, re-framed or re-graded, and every line is on the one who says it.

SOUND
  Cut v29's sound without its song, to the sample; each take's own sound, whole, its voices set to the level of the
  voices before it; the room's air, made from take A's own, across the joins. The music is cut v30's, in its two ways
  (A: the strings enter on her hand, 3:21; B: the strings carry the whole hall from 2:34), carried on under this scene
  by the same rule: down under each line, up a little between lines, up where nobody speaks and something is seen (the
  seals; her silence and the gloved hand at the end). Nothing is added: no effect, no made sound.

THE OTHER VERSION (Q13_scene_alt.mp4), for the author to accept or refuse, each edit by itself:
  1  the seals are framed closer (1.42 times), so that the row runs out of the left of the frame and the lantern at
     the right is out of it. The take shows five seals whole and the empty place, and Karst then says "Ten."; and its
     lantern is not the film's lamp (a wire-caged lantern; the film's is a brass lamp with a glass chimney).
  2  his answer cuts across her: twelve frames (half a second) of closed mouths are taken out at the cut from
     "I will put it to the Council." to "We gave you time once.", as the package said it would be shown.
"""
import io, json, os, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image
from scipy.signal import butter, sosfiltfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import combine_film_v30 as v30                                              # its main() is not run
from stretch import tape

v29 = v30.v29; v28, v25 = v29.v28, v29.v25
FPS, SR, W, H = v29.FPS, v29.SR, v29.W, v29.H
S, T, rms, db = v29.S, v29.T, v29.rms, v29.db
TAKE_A, TAKE_B, TAKE_C = 'out/takes/Q13A_t1.mp4', 'out/takes/Q13B_t1.mp4', 'out/takes/Q13C_t1.mp4'
N_A, CUTS_A = 481, (221, 293)                                              # take A: frames, and its two cuts (measured)
N_B, CUTS_B = 337, (135, 256)
N_C = 121
LINES_A = ((1.10, 2.15), (3.90, 8.25), (13.10, 13.50), (15.85, 18.55))     # who speaks when in each take, in seconds (measured)
LINES_B = ((1.45, 2.15), (3.65, 4.95), (6.70, 7.95), (9.20, 10.40))
PUSH_IN = (150.0, 95.0, 850.0, 95.0 + 700.0 * 432 / 992)                   # the other version's framing of the seals: this part of the frame, enlarged 1.42 times
TRIM_B = (129, 141)                                                        # the other version's cut-across: these frames of take B are left out (her mouth closed to 134, his from 135)
MUSIC = {'a': dict(t0=200.95, fade_in=1.6, song_out=(198.4, 201.0), talk_from=199.0),      # cut v30's two ways, its own numbers
         'b': dict(t0=153.6, fade_in=2.6, song_out=(150.0, 155.2), talk_from=152.0)}


def take_sound(path, frames):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P(path), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'wav', '-'], capture_output=True, check=True).stdout
    t, _ = sf.read(io.BytesIO(raw), always_2d=True); t = t.astype(np.float32); L = S(frames)
    return np.concatenate([t, np.zeros((max(0, L - len(t)), 2), np.float32)])[:L]


def main():
    run, grab = v25.run, v25.grab
    band = int(round(W / 2.39 / 2) * 2); top = (H - band) // 2
    def matte(fr):
        fr = np.array(fr); fr[:, :top] = 0; fr[:, top + band:] = 0; return fr
    edl = json.load(open(P('edit/film_v29.edl.json'))); n29 = edl['frames']; N29 = S(n29)
    talk29 = [tuple(x) for x in edl['for_the_next_cut']['talk_spans_s']]; seen29 = [tuple(x) for x in edl['for_the_next_cut']['seen_spans_s']]
    lines29 = [tuple(x) for x in edl['spoken_at_s']]                         # Q12's own lines, one by one

    # ---------------- the takes
    a = matte(grab(TAKE_A, 0, N_A)); b = matte(grab(TAKE_B, 0, N_B)); c = matte(grab(TAKE_C, 0, N_C))
    def pushed(frames):
        return matte(np.stack([np.asarray(Image.fromarray(fr).resize((W, H), Image.LANCZOS, box=PUSH_IN)) for fr in frames]))
    ca = (0,) + CUTS_A + (N_A,); cb = (0,) + CUTS_B + (N_B,)
    names = ['Karst: "A truce." "No hand raised against anyone who comes down unarmed, until the harvest is in."', 'the new sheet: its seals and the empty place',
             'Karst: "Ten." "The eleventh is in the courtyard, handing out spears."', 'Serath: "Give me time." "I will put it to the Council."',
             'Karst: "We gave you time once." "You are still spending it."', 'Serath, silent', 'her gloved hand takes the shard']

    # ---------------- cut v29 without its song; the voices' level; the theme
    old, sr = sf.read(P('out/edits/film_v29.wav'), always_2d=True); assert sr == SR and len(old) == N29, (sr, len(old), N29); old = old.astype(np.float32)
    ix, song29, _ = v28.song_under(n29, talk29, seen29)
    bare = old.copy(); bare[ix:] -= song29
    sp = butter(4, [300, 3400], btype='bandpass', fs=SR, output='sos')
    def voice_db(x, spans):
        y = sosfiltfilt(sp, x.mean(1)); return float(20 * np.log10(np.sqrt(np.mean(np.concatenate([y[int(s * SR):int(e * SR)] for s, e in spans]) ** 2)) + 1e-9))
    before = voice_db(bare, lines29)                                          # Q12's nine phrases, as they stand in the film
    ta, tb, tc = take_sound(TAKE_A, N_A), take_sound(TAKE_B, N_B), take_sound(TAKE_C, N_C)
    gain_a = float(np.clip(before - voice_db(ta, LINES_A), -8.0, 6.0)); gain_b = float(np.clip(before - voice_db(tb, LINES_B), -8.0, 6.0))
    ta = ta * db(gain_a); tb = tb * db(gain_b)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P(v30.THEME), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    th = tape(np.frombuffer(raw, np.float32).reshape(-1, 2), -1.0)
    th_mid = sosfiltfilt(sp, th[:int(100 * SR)].mean(1)); talk_db = v30.UNDER_VOICE_DB - float(20 * np.log10(np.sqrt((th_mid ** 2).mean()) + 1e-9))
    x9 = ta[int(18.75 * SR):int(20.0 * SR)]; nfft = 4096                       # the room's air: take A's last second and a quarter, where nobody speaks
    spec = np.mean([np.abs(np.fft.rfft(x9[i:i + nfft, 0] * np.hanning(nfft))) for i in range(0, len(x9) - nfft, nfft // 4)], axis=0)

    def build(tag, alt):
        """the film's sound with this music; with alt, take B loses TRIM_B's frames. Returns the mix, the frame count, where each shot starts, what is said when."""
        m = MUSIC[tag]; cut = (TRIM_B[1] - TRIM_B[0]) if alt else 0
        b1 = (TRIM_B[0] if alt else cb[1]) - cb[0]; b2 = cb[2] - (TRIM_B[1] if alt else cb[1])
        lens = [ca[1] - ca[0], ca[2] - ca[1], ca[3] - ca[2], b1, b2, cb[3] - cb[2], N_C]
        starts = np.cumsum([0] + lens); n = n29 + int(starts[-1]); at = [n29 + int(s) for s in starts[:-1]]; N = S(n)
        mix = np.zeros((N, 2), np.float32); mix[:N29] += bare
        def lay(x, tm, fin=0.03, fout=0.03):
            x = x.copy(); i0, i1 = int(fin * SR), int(fout * SR)
            if i0: x[:i0] *= np.linspace(0, 1, i0)[:, None]
            if i1: x[-i1:] *= np.linspace(1, 0, i1)[:, None]
            i = int(round(tm * SR)); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x
        t_a, t_b, t_c = T(at[0]), T(at[3]), T(at[6])
        lay(ta, t_a, fin=0.04, fout=0.25)
        if alt:                                                               # take B's sound without the half second, joined over 12 ms
            x0, x1 = S(TRIM_B[0]), S(TRIM_B[1]); k = int(0.012 * SR); head = tb[:x0 + k].copy(); tail = tb[x1:].copy()
            head[-k:] *= np.linspace(1, 0, k)[:, None]; tail[:k] *= np.linspace(0, 1, k)[:, None]
            tb2 = np.concatenate([head[:-k], head[-k:] + tail[:k], tail[k:]])
            lines_b = [(x, y) if y < TRIM_B[0] / FPS else (x - cut / FPS, y - cut / FPS) for x, y in LINES_B]
        else:
            tb2, lines_b = tb, list(LINES_B)
        lay(tb2, t_b, fin=0.04, fout=0.25); lay(tc, t_c, fin=0.04, fout=0.05)
        rng = np.random.default_rng(31)
        def tone(need):
            wn = rng.standard_normal(need + 2 * nfft).astype(np.float32); o = np.zeros(need + 3 * nfft, np.float32); win = np.hanning(nfft).astype(np.float32)
            for i in range(0, need + nfft, nfft // 2):
                o[i:i + nfft] += np.fft.irfft(np.fft.rfft(wn[i:i + nfft] * win) * spec, nfft).astype(np.float32) * win
            return o[nfft:nfft + need]
        for tm in (t_a, t_b, t_c):                                            # the room's air across the three joins
            need = int(0.47 * SR); r = np.stack([tone(need), tone(need)], 1); r *= rms(x9) / rms(r); lay(r, tm - 0.35, fin=0.25, fout=0.12)
        said = [(t_a + x, t_a + y) for x, y in LINES_A] + [(t_b + x, t_b + y) for x, y in lines_b]
        # the song as cut v30 has it: it leaves where the strings come
        tsong = np.arange(N29 - ix) / SR + (v29.HIT + 0.02)
        mix[ix:N29] += song29 * v30.ramp(tsong, m['song_out'][0], m['song_out'][1], False)[:, None].astype(np.float32)
        # the strings
        t0 = m['t0']; i0 = int(round(t0 * SR)); L = min(len(th), N - i0); tt = np.arange(L) / SR + t0
        talk_all = [s for s in talk29 if s[1] > m['talk_from'] and s[1] - s[0] < 20] + lines29 + said
        seen_all = ([(201.45, 204.95)] if tag == 'a' else list(seen29)) + [(lines29[-1][1] + 0.7, T(n29)), (T(at[1]) + 0.1, T(at[2]) - 0.1), (said[-1][1] + 0.7, T(n))]
        env = (v30.levels(tt, talk_all, seen_all, talk_db) + 20 * np.log10(np.maximum(v30.ramp(tt, t0, t0 + m['fade_in'], True), 1e-4))
               + 20 * np.log10(np.maximum(v30.ramp(tt, T(n) - 1.6, T(n) - 0.05, False), 1e-4)))
        mix[i0:i0 + L] += th[:L] * db(env)[:, None].astype(np.float32)
        return mix, n, at, said, env, t0

    def pictures(alt):
        a2 = pushed(a[ca[1]:ca[2]]) if alt else a[ca[1]:ca[2]]
        b1 = b[cb[0]:(TRIM_B[0] if alt else cb[1])]; b2 = b[(TRIM_B[1] if alt else cb[1]):cb[2]]
        return [a[ca[0]:ca[1]], a2, a[ca[2]:ca[3]], b1, b2, b[cb[2]:cb[3]], c]

    def encode(frames, path, crf='13'):
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an',
                                '-c:v', 'libx264', '-crf', crf, '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                                '-color_trc', 'bt709', '-video_track_timescale', '12288', path], stdin=subprocess.PIPE)
        for fr in frames:
            enc.stdin.write(np.ascontiguousarray(fr).tobytes())
        enc.stdin.close(); assert enc.wait() == 0
    def count(path):
        return int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', path],
                                  capture_output=True, text=True).stdout.strip())

    # ---------------- the film, twice (one picture, two musics)
    only_alt = '--alt' in sys.argv
    seq = pictures(False); n = n29 + sum(len(s) for s in seq)
    def scene_file(mix_, seq_, n_, path):
        first = n29 - 80; sc = P('out/edits/_v31_scene.mp4'); sw = P('out/edits/_v31_scene.wav')
        encode([matte(grab('out/takes/Q12B_t1.mp4', 377, 457))] + seq_, sc, '15'); sf.write(sw, mix_[S(first):], SR, subtype='PCM_24')
        run('ffmpeg', '-v', 'error', '-y', '-i', sc, '-i', sw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-t', f'{(n_ - first) / FPS:.4f}', '-movflags', '+faststart', P(path))
        os.remove(sc); os.remove(sw); return n_ - first
    def other_version():
        mix2, n2, at2, said2, _, _ = build('a', True); seq2 = pictures(True); assert n2 == n29 + sum(len(s) for s in seq2), (n2, [len(s) for s in seq2])
        return {'file': 'out/review/Q13_scene_alt.mp4', 'frames': scene_file(mix2, seq2, n2, 'out/review/Q13_scene_alt.mp4'), 'seals_framed_from': [round(v, 1) for v in PUSH_IN],
                'frames_of_take_B_left_out': list(TRIM_B), 'spoken_at_s': [[round(x, 2), round(y, 2)] for x, y in said2]}
    if only_alt:
        rec = json.load(open(P('edit/film_v31.edl.json'))); rec['scene_other_version'] = other_version()
        json.dump(rec, open(P('edit/film_v31.edl.json'), 'w'), indent=1); print(json.dumps(rec['scene_other_version'])); return
    a_mp4, b_mp4, lst, silent = P('out/edits/_v31_a.mp4'), P('out/edits/_v31_b.mp4'), P('out/edits/_v31.txt'), P('out/edits/_v31_silent.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-i', P('out/review/film_v29.mp4'), '-map', '0:v', '-c:v', 'copy', '-an', a_mp4)
    encode(seq, b_mp4)
    open(lst, 'w').write(f"file '{a_mp4}'\nfile '{b_mp4}'\n")
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', silent)
    rec = {'frames': n, 'seconds': round(n / FPS, 4), 'is': 'cut v29 (frames 0 to %d), then Q13 take A, take B and take C, each whole' % (n29 - 1),
           'take_gain_db': {'A': round(gain_a, 2), 'B': round(gain_b, 2), 'C': 0.0}, 'theme_gain_under_a_voice_db': round(talk_db, 1), 'versions': {}}
    for tag in ('a', 'b'):
        mix, n_, at, said, env, t0 = build(tag, False); assert n_ == n
        peak = float(np.abs(mix).max())
        if peak > 0.89:
            sys.exit(f'{tag}: peak {20 * np.log10(peak):.2f} dBFS')
        ref, _ = sf.read(P(f'out/edits/film_v30{tag}.wav'), always_2d=True); same_to = int((T(n29) - 3.6) * SR)   # before her last silence it is cut v30's sound
        dif = float(np.abs(mix[:same_to] - ref[:same_to].astype(np.float32)).max())
        wav = P(f'out/edits/film_v31{tag}.wav'); sf.write(wav, mix, SR, subtype='PCM_24')
        out = P(f'out/review/film_v31{tag}.mp4')
        run('ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', f'{n / FPS:.4f}', '-movflags', '+faststart', out)
        got = count(out)
        if got != n:
            sys.exit(f'{tag}: frame count {got}, expected {n}')
        at_db = lambda s: round(float(env[int((s - t0) * SR)]), 1)
        rec['versions'][tag] = {'file': os.path.relpath(out, HERE), 'theme_starts_at_s': t0, 'song_leaves_between_s': list(MUSIC[tag]['song_out']), 'peak_dbfs': round(20 * np.log10(peak), 2),
                                'same_as_cut_v30_before_s': round(same_to / SR, 2), 'largest_difference_there': dif,
                                'theme_db_at_s': {f'{s:.1f}': at_db(s) for s in (T(at[0]) + 0.3, T(at[0]) + 6.0, T(at[1]) + 1.5, T(at[2]) + 4.5, T(at[3]) + 3.0, T(at[5]) + 2.0, T(at[6]) + 2.5, T(n) - 0.3)}}
        if tag == 'a':
            rec['shots_added'] = [{'name': nm, 'starts_at_s': round(T(k), 3), 'frames': len(fr)} for nm, fr, k in zip(names, seq, at)]
            rec['spoken_at_s'] = [[round(x, 2), round(y, 2)] for x, y in said]
            run('ffmpeg', '-v', 'error', '-y', '-i', out, '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                P('out/review/film_v31a_full.mp4'))
            rec['scene'] = {'file': 'out/review/Q13_scene.mp4', 'frames': scene_file(mix, seq, n, 'out/review/Q13_scene.mp4'), 'starts_at_film_s': round(T(n29 - 80), 3)}
            rec['scene_other_version'] = other_version()
        else:
            run('ffmpeg', '-v', 'error', '-y', '-ss', '137.0', '-i', out, '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '224k',
                '-movflags', '+faststart', P('out/review/film_v31b_hall.mp4'))
    for p_ in (a_mp4, b_mp4, lst, silent):
        os.remove(p_)
    json.dump(rec, open(P('edit/film_v31.edl.json'), 'w'), indent=1); print(json.dumps(rec))


if __name__ == '__main__':
    main()
