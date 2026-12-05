#!/usr/bin/env python3
"""A preview of how Q14 joins the hall, in the film's own format: the end of cut v31, then the two shots of Q14 that
exist (the fleet comes down; the ports). Editing only. Not a cut of the film: three of the scene's five shots are not made.

    /root/leonxlnx/earshot/.venv/bin/python tools/join_q14_preview.py [--take | --haze]
        ->  out/review/Q14_join_preview_clear.mp4   the fleet shot with the two small ships painted out (tools/paint_out_q14b.py)
        --take  ->  out/review/Q14_join_preview.mp4        the fleet shot as the take came
        --haze  ->  out/review/Q14_join_preview_haze.mp4   painted out, and haze through the ranks (tools/haze_q14b.py)
        --shot4 ->  out/review/Q14_join_preview_shot4.mp4  the cleared fleet shot, the ports, then shot 4 (the gunners
                                                           at the port, take Q14C). Shot 3 is not made: this shows how
                                                           shot 4 sits after the ports, not the scene's final order
        --four  ->  out/review/Q14_join_preview_four.mp4   four of the shots, in the scene's order: the fleet
                                                           (cleared), the ports, the gunners (Q14C), the armies look up
                                                           (Q14D); made before shot 3 was
        --five  ->  out/review/Q14_join_preview_five.mp4   all five, in the scene's order: the fleet (cleared), the
                                                           ports, the signal (Q14E, the lamp laid in), the gunners,
                                                           the armies. Still a preview: stand-in sound, no grade

  picture   cut v31a from her silence (4:39.7) to its end, copied frame for frame; then take Q14B (154 frames) and take
            Q14A with its sky moved (130 frames). MAGI-2's takes are 25 frames a second: every frame is shown, at the
            film's 24 a second, so nothing is dropped and each runs 4 % longer (6.4 s and 5.4 s). Scaled to the film's
            height, the film's matte on them. No grade.
  sound     the film's own to its end; then each take's own sound (slowed by the same 4 %), and the string theme as a
            stand-in under both, from where cut v31a leaves it. Not mixed.
"""
import os, subprocess, sys
import cv2
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
from stretch import tape

W, H, FPS, SR, T0 = 992, 432, 24, 48000, 279.667


def frames(path, w, h, ss=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + ['-i', P(path), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w, 3)


def fit(a):
    """a MAGI-2 frame in the film's frame: scaled to its height, the sides trimmed, the film's matte on it"""
    w = int(round(a.shape[1] * H / a.shape[0])); im = cv2.resize(a, (w, H), interpolation=cv2.INTER_AREA); x = (w - W) // 2; im = im[:, x:x + W].copy()
    band = int(round(W / 2.39 / 2) * 2); top = (H - band) // 2; im[:top] = 0; im[top + band:] = 0; return im


def sound(path, ss=None, slow=False):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + ['-i', P(path), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return tape(x, 12 * np.log2(24 / 25)) if slow else x                    # 25 frames a second played at 24: the sound goes with it


def main():
    fleet, name = ('out/takes/Q14B_t1.mp4', 'Q14_join_preview.mp4') if '--take' in sys.argv else \
                  ('out/edits/Q14B_t1_clear_haze.mp4', 'Q14_join_preview_haze.mp4') if '--haze' in sys.argv else \
                  ('out/edits/Q14B_t1_clear.mp4', 'Q14_join_preview_clear.mp4')
    hall = frames('out/review/film_v31a.mp4', W, H, ss=T0)
    b = [fit(f) for f in frames(fleet, 2206, 946)]; a = [fit(f) for f in frames('out/edits/Q14A_t1_cloud.mp4', 2206, 946)]
    five = '--five' in sys.argv; four = '--four' in sys.argv or five
    c = [fit(f) for f in frames('out/takes/Q14C_t1.mp4', 2206, 946)] if ('--shot4' in sys.argv or four) else []
    e = [fit(f) for f in frames('out/takes/Q14D_t1.mp4', 2206, 946)] if four else []
    d = [fit(f) for f in frames('out/edits/Q14E_t1_lamp.mp4', 2206, 946)] if five else []
    if c: name = 'Q14_join_preview_five.mp4' if five else 'Q14_join_preview_four.mp4' if four else 'Q14_join_preview_shot4.mp4'
    seq = list(hall) + b + a + d + c + e; n = len(seq); tmp = P('out/edits/_q14_join_v.mp4'); wav = P('out/edits/_q14_join.wav'); out = P('out/review/' + name)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an',
                            '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in seq:
        enc.stdin.write(np.ascontiguousarray(f).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    N = int(n / FPS * SR); mix = np.zeros((N, 2), np.float32); nh = len(hall)
    x = sound('out/review/film_v31a.mp4', ss=T0); L = min(len(x), int(nh / FPS * SR)); mix[:L] += x[:L]
    for path, at in (('out/takes/Q14B_t1.mp4', nh), ('out/takes/Q14A_t1.mp4', nh + len(b))) + ((('out/takes/Q14E_t1.mp4', nh + len(b) + len(a)),) if d else ()) + ((('out/takes/Q14C_t1.mp4', nh + len(b) + len(a) + len(d)),) if c else ()) + ((('out/takes/Q14D_t1.mp4', nh + len(b) + len(a) + len(d) + len(c)),) if e else ()):
        t = sound(path, slow=True) * 10 ** (-6 / 20); i = int(at / FPS * SR); t = t[:N - i]; k = int(0.04 * SR); t[:k] *= np.linspace(0, 1, k)[:, None]; t[-k:] *= np.linspace(1, 0, k)[:, None]; mix[i:i + len(t)] += t
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P('audio/score/THEME_demo1.mp3'), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    th = tape(np.frombuffer(raw, np.float32).reshape(-1, 2), -1.0); i0 = int((nh / FPS - 1.4) * SR); m = th[int(86.0 * SR):int(86.0 * SR) + N - i0] * 10 ** (-12 / 20)
    k = int(2.0 * SR); m[:k] *= np.linspace(0, 1, k)[:, None]; k2 = int(1.5 * SR); m[-k2:] *= np.linspace(1, 0, k2)[:, None]; mix[i0:i0 + len(m)] += m
    sf.write(wav, np.clip(mix, -0.98, 0.98), SR, subtype='PCM_16')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); os.remove(wav)
    print('wrote', os.path.relpath(out, HERE), n, 'frames,', round(n / FPS, 2), 's: the hall', nh, '· the fleet', len(b), '· the ports', len(a), '· the signal', len(d), '· the gunners', len(c), '· the armies', len(e), '| peak', round(float(np.abs(mix).max()), 3))


if __name__ == '__main__':
    main()
