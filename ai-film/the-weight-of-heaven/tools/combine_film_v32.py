#!/usr/bin/env python3
"""Cut v32: cut v31, then Q14, the fleet comes down, playing whole; its sound made here; the strings carried on under it.
Editing only: every picture is from takes the film already has.

    /root/leonxlnx/earshot/.venv/bin/python tools/combine_film_v32.py
        ->  out/review/film_v32a.mp4, film_v32b.mp4 (the whole film, each), film_v32a_full.mp4 (a smaller copy),
            out/review/Q14_scene.mp4 (the scene as it stands in cut v32a, from the gloved hand before it),
            out/edits/film_v32a.wav, film_v32b.wav, out/edits/Q14_effects.wav (the scene's made sound alone),
            edit/film_v32.edl.json

PICTURE
  Cut v31, frame for frame (its picture stream is copied), to its end: her gloved hand takes the shard. A straight cut,
  then Q14's five shots, each whole, in the scene's order:
    the fleet comes down      take Q14B, its two small ships painted out (tools/paint_out_q14b.py)
    the ports                 take Q14A, its sky moved (tools/cloud_drift_q14a.py)
    the signal                take Q14E, the flagship's lamp laid in (tools/lamp_q14e.py)
    the gunners at the port   take Q14C, as it came
    the armies look up        take Q14D, as it came
  MAGI-2's takes are 25 frames a second: every frame is shown, at the film's 24 a second, so nothing is dropped and
  each runs 4 % longer. Scaled to the film's height, the sides trimmed, the film's matte on them. No shot is shortened,
  slowed further, re-framed or graded.

SOUND
  Cut v31's sound, to the sample, to where its strings begin to leave (1.6 s before its end). The takes' own sound is
  not used, with one exception: the author prefers effects made here, and the scene's sound is built from the film's
  own made sounds (audio/sfx) and those made for this scene with local Stable Audio (tools/sfx_q14.py ->
  audio/sfx/q14). The exception is the chalk. No local source gave a stroke of chalk that could be told from other
  dry scrapes, the take's own passed, and the author (29 November): "Use the take's own chalk sound".
    the plain (shots 1, 5)    the vale's wind; the armies' gear, a rank shifting; the fleet's timber, far and low in
                              shot 1, close overhead in shot 5
    the ports (shot 2)        the wind at altitude; the hull's timber; one lid for each of the ten ports, at the
                              moment each opens in the take (measured), bow to stern, left to right: three
                              different lids in turn, each a little higher or lower. (A creak of the hinge
                              into each was tried: heard alone, the row became a balloon squeaking)
    the signal (shot 3)       the wind at altitude; cloth as his hand rises; at each stroke of the chalk, the take's
                              own sound of it, half a second each, where the take has it
    the gun deck (shot 4)     the wind heard through the port; timber and rope; cloth as he leans
  The strings do not go out at cut v31's end: they carry on at the level they have where nobody speaks and something
  is seen, come up 3 dB as the fleet comes down, and go out over the last second and a half of the film as it stands.
"""
import io, json, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import combine_film_v31 as v31                                              # its main() is not run
import join_q14_preview as jq
from stretch import tape

v30, v29 = v31.v30, v31.v29
FPS, SR, W, H = v31.FPS, v31.SR, v31.W, v31.H
S, T, rms, db = v31.S, v31.T, v31.rms, v31.db
K = 25.0 / 24.0                                                             # a take's second lasts this long in the film
SHOTS = [('the fleet comes down', 'out/edits/Q14B_t1_clear.mp4', 154), ('the ports', 'out/edits/Q14A_t1_cloud.mp4', 130),
         ('the signal', 'out/edits/Q14E_t1_lamp.mp4', 130), ('the gunners at the port', 'out/takes/Q14C_t1.mp4', 106),
         ('the armies look up', 'out/takes/Q14D_t1.mp4', 130)]
LIDS = (0.96, 1.36, 1.80, 2.16, 2.44, 2.80, 3.12, 3.44, 3.88, 4.28)        # take Q14A: when each lid is half open, in the take's seconds (measured)
CHALK = ((1.92, 2.48), (3.72, 4.32))                                       # take Q14E: the stretch of its own sound that holds each chalk stroke, in the take's seconds (the strokes are drawn at 2.04-2.24 s and 3.88-4.12 s)
CHALK_DB = -9.0                                                            # the take's sound is laid this far down: its strokes then stand with the lids
HAND_UP = (1.04, 3.10)                                                     # take Q14E: when his hand rises
RISE_DB = 3.0                                                              # how far the strings come up as the fleet comes down


def flac(rel):
    x, sr = sf.read(P(rel), always_2d=True); assert sr == SR, (rel, sr); return x.astype(np.float32)


def filt(x, kind, fc, order=2):
    return sosfiltfilt(butter(order, fc, btype=kind, fs=SR, output='sos'), x, axis=0).astype(np.float32)


def speed(x, ratio):
    """played faster (ratio > 1: shorter and higher) or slower, as a tape would"""
    return tape(x, 12 * np.log2(ratio)) if abs(ratio - 1) > 1e-3 else x


def stereo(x, pan=0.0):
    """mono or stereo in, stereo out. A stereo sound with pan 0 keeps its own width; anything else is summed to one
    channel and placed: pan -1 (left) to 1 (right), equal power, unity at the centre"""
    if x.ndim == 2 and x.shape[1] == 2 and pan == 0.0:
        return x.astype(np.float32)
    m = x.mean(1) if x.ndim == 2 else x
    a = (pan + 1) * np.pi / 4
    return (np.stack([m * np.cos(a), m * np.sin(a)], 1) * np.sqrt(2)).astype(np.float32)


def tame(x, crest_db=13.0):
    """a sound that is a few sharp knocks over a quiet body, with its knocks held to crest_db above its own level, softly,
    so that it can be laid by level without its peaks standing far out of the mix"""
    thr = rms(x) * db(crest_db); return (thr * np.tanh(x / thr)).astype(np.float32)


def effects(n_scene):
    """the scene's made sound alone, from its first frame: (stereo float32, what was laid where)"""
    N = S(n_scene); out = np.zeros((N, 2), np.float32); buf = np.zeros((N, 2), np.float32); log = []
    starts = np.cumsum([0] + [n for _, _, n in SHOTS]); t = [T(int(s)) for s in starts]   # each shot's start and the scene's end, in seconds
    wind_hi, wind_lo = flac('audio/sfx/wind_altitude.flac'), flac('audio/sfx/wind_vale.flac')
    hull, gear = flac('audio/sfx/q14/hull.flac'), flac('audio/sfx/q14/gear.flac')
    lids = [flac(f'audio/sfx/q14/{n}.flac') for n in ('lid', 'lid_b', 'lid_c')]
    cloth, rope, timber = flac('audio/sfx/cloth_move.flac'), flac('audio/sfx/rope_creak.flac'), flac('audio/sfx/q07/timber.flac')

    def lay(x, at, peak=None, level=None, pan=0.0, fin=0.01, fout=0.05, what=None):
        x = stereo(x, pan).copy()
        if level is not None:
            x *= db(level) / rms(x)
        if peak is not None:
            x *= db(peak) / (np.abs(x).max() + 1e-9)
        i0, i1 = int(fin * SR), int(fout * SR)
        if i0: x[:i0] *= np.linspace(0, 1, i0)[:, None]
        if i1: x[-i1:] *= np.linspace(1, 0, i1)[:, None]
        i = int(round(at * SR)); x = x[:max(0, N - i)]; buf[i:i + len(x)] += x
        if what:
            log.append({'what': what, 'at_s': round(at, 2), 'seconds': round(len(x) / SR, 2), 'peak_dbfs': round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1)})

    def close(a, b):
        """the shot from a to b seconds is done: nothing of its sound crosses the cut into the next place"""
        ia, ib = int(round(a * SR)), int(round(b * SR)); k = int(0.04 * SR)
        buf[:ia] = 0; buf[ib:] = 0; buf[ib - k:ib] *= np.linspace(1, 0, k)[:, None]; buf[ia:ia + k // 2] *= np.linspace(0, 1, k // 2)[:, None]
        out[:] += buf; buf[:] = 0

    def bed(src, a, b, level, off, what, lp=None):
        """a stretch of a loop-safe bed from a to b seconds of the scene, starting `off` seconds into the bed"""
        L = int(round((b - a) * SR)); i = int(off * SR); x = np.concatenate([src, src, src])[i:i + L]
        if lp:
            x = filt(x, 'lowpass', lp)
        lay(x, a, level=level, fin=0.03, fout=0.03, what=what)

    # shot 1: the plain, among the armies; the fleet far overhead
    bed(wind_lo, t[0], t[1], -34.0, 2.0, 'the wind on the plain')
    bed(tame(gear), t[0], t[1], -41.0, 0.0, 'the armies, a mass of gear, far', lp=2500)
    lay(filt(speed(hull, 0.8), 'lowpass', 420, 4), t[0] + 0.9, peak=-25.0, fin=0.4, fout=0.8, what='the fleet\'s timber, far and low')
    close(t[0], t[1])
    # shot 2: beside the hull, in the air
    bed(wind_hi, t[1], t[2], -35.0, 5.0, 'the wind at altitude')
    lay(hull[:int(5.2 * SR)], t[1] + 0.15, peak=-21.0, pan=0.25, fin=0.2, fout=0.6, what='the hull\'s timber, close')
    rng = np.random.default_rng(14)
    for k, half in enumerate(LIDS):
        at = t[1] + (half - 0.15) * K; pan = -0.55 + 1.15 * k / (len(LIDS) - 1); pk = -11.0 - 0.9 * k
        lay(speed(lids[(k * 2) % 3], float(1.0 + rng.uniform(-0.09, 0.09))), at, peak=pk, pan=pan, fout=0.2, what=f'lid {k + 1}')
    close(t[1], t[2])
    # shot 3: on deck, at the ship's side
    bed(wind_hi, t[2], t[3], -34.0, 17.0, 'the wind at altitude, on deck')
    for up in HAND_UP:
        lay(cloth, t[2] + up * K, peak=-31.0, pan=-0.1, what='cloth, his hand rising')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P('out/takes/Q14E_t1.mp4'), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'wav', '-'], capture_output=True, check=True).stdout
    own, _ = sf.read(io.BytesIO(raw), always_2d=True); own = own.astype(np.float32)
    for k, (a, b) in enumerate(CHALK):                                       # the chalk: the take's own sound, at the author's word, where the take has it
        x = tape(own[int(a * SR):int(b * SR)], 12 * np.log2(24 / 25)) * db(CHALK_DB)   # played at the film's 24 frames a second, as the picture is
        lay(x, t[2] + a * K, fin=0.04, fout=0.08, what=f"chalk, stroke {k + 1} (the take's own sound)")
    close(t[2], t[3])
    # shot 4: inside the gun deck
    bed(wind_hi, t[3], t[4], -39.0, 27.0, 'the wind, heard through the port', lp=900)
    lay(timber[:int(1.9 * SR)], t[3] + 0.35, peak=-24.0, pan=-0.3, fout=0.35, what='timber, the deck')
    lay(cloth, t[3] + 0.64 * K, peak=-28.0, pan=0.3, what='cloth, he leans')
    lay(rope, t[3] + 1.7 * K, peak=-24.0, pan=0.45, what='rope, straining')
    lay(speed(timber, 0.85)[int(2.0 * SR):int(3.3 * SR)], t[3] + 3.0 * K, peak=-27.0, pan=0.1, fin=0.05, fout=0.3, what='timber, the deck')
    close(t[3], t[4])
    # shot 5: the plain again, close among the last rank; the hull overhead
    bed(wind_lo, t[4], t[5], -34.0, 9.0, 'the wind on the plain')
    lay(filt(speed(hull, 0.72), 'lowpass', 1400), t[4] + 0.25, peak=-19.0, fin=0.3, fout=1.0, what='the hull overhead, deep')
    g = tame(gear[:int(3.6 * SR)])
    lay(g, t[4] + 0.9 * K, level=-31.0, fin=0.5, fout=0.9, what='the rank\'s gear as they look up')
    lay(speed(cloth, 0.7), t[4] + 2.3, peak=-30.0, pan=-0.6, what='the banner')
    close(t[4], t[5])
    return out, log, t


def main():
    run = v31.v25.run
    edl31 = json.load(open(P('edit/film_v31.edl.json'))); n31 = edl31['frames']; N31 = S(n31)
    n_scene = sum(n for _, _, n in SHOTS); n = n31 + n_scene; N = S(n)
    # ---------------- picture
    seq = []
    for name, path, cnt in SHOTS:
        fr = jq.frames(path, 2206, 946); assert len(fr) == cnt, (path, len(fr), cnt)
        seq.append(np.stack([jq.fit(f) for f in fr]))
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
    a_mp4, b_mp4, lst, silent = P('out/edits/_v32_a.mp4'), P('out/edits/_v32_b.mp4'), P('out/edits/_v32.txt'), P('out/edits/_v32_silent.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-i', P('out/review/film_v31a.mp4'), '-map', '0:v', '-c:v', 'copy', '-an', a_mp4)
    encode([f for s in seq for f in s], b_mp4)
    open(lst, 'w').write(f"file '{a_mp4}'\nfile '{b_mp4}'\n")
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', silent)
    # ---------------- sound
    fx, log, ts = effects(n_scene)
    sf.write(P('out/edits/Q14_effects.wav'), fx, SR, subtype='PCM_24')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P(v30.THEME), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    th = tape(np.frombuffer(raw, np.float32).reshape(-1, 2), -1.0)
    sp = butter(4, [300, 3400], btype='bandpass', fs=SR, output='sos')
    th_mid = sosfiltfilt(sp, th[:int(100 * SR)].mean(1)); talk_db = v30.UNDER_VOICE_DB - float(20 * np.log10(np.sqrt((th_mid ** 2).mean()) + 1e-9))
    seen = float(db(talk_db + v30.SEEN_UP))                                   # where the strings stand at cut v31's end, before they leave
    rec = {'frames': n, 'seconds': round(n / FPS, 4), 'is': 'cut v31 (frames 0 to %d), then Q14\'s five shots, each whole' % (n31 - 1),
           'shots_added': [{'name': nm, 'file': pth, 'frames': c, 'starts_at_s': round(T(n31) + ts[i], 3)} for i, (nm, pth, c) in enumerate(SHOTS)],
           'made_sound': log, 'strings': {'gain_db_through_the_scene': [round(talk_db + v30.SEEN_UP, 1), round(talk_db + v30.SEEN_UP + RISE_DB, 1)], 'come_up_over_s': [round(T(n31) - 0.5, 2), round(T(n31) + 5.5, 2)],
           'go_out_over_s': [round(T(n) - 1.6, 2), round(T(n) - 0.05, 2)]}, 'versions': {}}
    for tag in ('a', 'b'):
        old, sr = sf.read(P(f'out/edits/film_v31{tag}.wav'), always_2d=True); assert sr == SR and len(old) == N31, (sr, len(old), N31)
        mix = np.zeros((N, 2), np.float32); mix[:N31] = old.astype(np.float32)
        mix[N31:] += fx[:N - N31]
        # the strings: cut v31 took them out over its last 1.6 s. Put back what that took, and carry them on
        t0 = v31.MUSIC[tag]['t0']; a = T(n31) - 1.6; ia = int(round(a * SR)); tt = np.arange(N - ia) / SR + a
        idx = np.round((tt - t0) * SR).astype(np.int64); assert idx[-1] < len(th), (idx[-1], len(th))
        left31 = np.where(tt < T(n31), np.maximum(v30.ramp(tt, T(n31) - 1.6, T(n31) - 0.05, False), 1e-4), 0.0)   # what cut v31 left of them
        rise = db(RISE_DB * v30.ramp(tt, T(n31) - 0.5, T(n31) + 5.5, True))
        out_ = np.maximum(v30.ramp(tt, T(n) - 1.6, T(n) - 0.05, False), 1e-4)
        mix[ia:] += th[idx] * (seen * (rise * out_ - left31))[:, None].astype(np.float32)
        peak = float(np.abs(mix).max())
        if peak > 0.89:
            sys.exit(f'{tag}: peak {20 * np.log10(peak):.2f} dBFS')
        same_to = ia; dif = float(np.abs(mix[:same_to] - old[:same_to].astype(np.float32)).max())
        wav = P(f'out/edits/film_v32{tag}.wav'); sf.write(wav, mix, SR, subtype='PCM_24')
        out = P(f'out/review/film_v32{tag}.mp4')
        run('ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', f'{n / FPS:.4f}', '-movflags', '+faststart', out)
        got = count(out)
        if got != n:
            sys.exit(f'{tag}: frame count {got}, expected {n}')
        lv = lambda x0, x1: round(float(20 * np.log10(rms(mix[int(x0 * SR):int(x1 * SR)]))), 1)
        rec['versions'][tag] = {'file': os.path.relpath(out, HERE), 'peak_dbfs': round(20 * np.log10(peak), 2), 'same_as_cut_v31_before_s': round(same_to / SR, 2), 'largest_difference_there': dif,
                                'level_dbfs': {'the hand, before the cut': lv(T(n31) - 3.0, T(n31)), **{nm: lv(T(n31) + ts[i], T(n31) + ts[i + 1]) for i, (nm, _, _) in enumerate(SHOTS)}}}
        if tag == 'a':
            run('ffmpeg', '-v', 'error', '-y', '-i', out, '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                P('out/review/film_v32a_full.mp4'))
            first = n31 - 121                                                 # from the gloved hand
            run('ffmpeg', '-v', 'error', '-y', '-ss', f'{first / FPS:.4f}', '-i', out, '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '224k',
                '-movflags', '+faststart', P('out/review/Q14_scene.mp4'))
            rec['scene'] = {'file': 'out/review/Q14_scene.mp4', 'starts_at_film_s': round(T(first), 3), 'seconds': round((n - first) / FPS, 2)}
    for p_ in (a_mp4, b_mp4, lst, silent):
        os.remove(p_)
    json.dump(rec, open(P('edit/film_v32.edl.json'), 'w'), indent=1); print(json.dumps({k: v for k, v in rec.items() if k != 'made_sound'}))


if __name__ == '__main__':
    main()
