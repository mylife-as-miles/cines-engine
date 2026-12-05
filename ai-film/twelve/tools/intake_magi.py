#!/usr/bin/env python3
"""TWELVE: bring a MAGI-2 take into the cut. Free, made here.

    python tools/intake_magi.py <magi.mp4> <name> [--anna audio/dialogue/L08_anna_phone.wav --anna_at S]
                                [--grade "--preset street --festive 0.35"]

Writes out/takes/drafts/<name>_24.mp4 (24 fps by the nearest frame, MAGI gives 25), <name>_sound.wav (48 kHz stereo:
the take's own sound with held music taken out, tools/remove_held_music.py, and Anna's line laid in at anna_at if
given, the bed 7 dB down under her), <name>_graded.mp4 (tools/look_grade.py with the given options), and prints
the join measures (first and last fully dark frames, tools/join_edges.py) so the cut can start two frames before the
first lit frame and end inside the last dark.
"""
import json, subprocess, sys
import numpy as np, soundfile as sf

PY = sys.executable
D = 'out/takes/drafts/'


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(r.returncode)
    return r.stdout


def main():
    src, name = sys.argv[1], sys.argv[2]
    v24, raw, snd, gr = D + name + '_24.mp4', D + name + '_raw.wav', D + name + '_sound.wav', D + name + '_graded.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'fps=24', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast',
         '-pix_fmt', 'yuv420p', '-an', v24])
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ar', '48000', '-ac', '2', raw])
    dur = sf.info(raw).duration
    run([PY, 'tools/remove_held_music.py', raw, snd, '0', '%.2f' % dur])
    anna = opt('--anna')
    if anna:
        at = float(opt('--anna_at', 0.6))
        x, sr = sf.read(snd, always_2d=True); a, sr2 = sf.read(anna, always_2d=True); assert sr == sr2
        a = a.mean(1); p0 = int(at * sr); p1 = min(len(x), p0 + len(a))
        k = int(0.25 * sr); duck = np.ones(len(x)); g = 10 ** (-7 / 20)
        duck[max(0, p0 - k):p0] = np.linspace(1, g, p0 - max(0, p0 - k)); duck[p0:p1] = g
        duck[p1:p1 + k] = np.linspace(g, 1, len(duck[p1:p1 + k]))
        x *= duck[:, None]
        lvl = np.sqrt(np.mean(x[int(1 * sr):int(min(dur, 12) * sr)] ** 2)) + 1e-9
        a = a / (np.sqrt(np.mean(a ** 2)) + 1e-9) * lvl * 1.6
        for c in range(x.shape[1]): x[p0:p1, c] += a[:p1 - p0]
        pk = np.abs(x).max()
        if pk > 0.98: x *= 0.98 / pk
        sf.write(snd, x, sr, subtype='PCM_24')
        print('Anna laid in at %.2f-%.2f s' % (at, at + len(a) / sr))
    gopts = (opt('--grade') or '').split()
    run([PY, 'tools/look_grade.py', v24, gr] + gopts)
    n = int(run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                 'stream=nb_read_frames', '-of', 'csv=p=0', gr]).strip())
    head = run([PY, 'tools/join_edges.py', v24, '0', '48'])
    tail = run([PY, 'tools/join_edges.py', v24, str(max(0, n - 48)), str(n)])
    dark = lambda s: [int(l.split()[1]) for l in s.splitlines() if l.startswith('f ') and 'all dark' in l]
    lit = lambda s: [int(l.split()[1]) for l in s.splitlines() if l.startswith('f ') and 'all dark' not in l]
    hd, tl = dark(head), dark(tail)
    first_lit = min([f for f in lit(head) if not hd or f > max(hd)] or [0]) if hd else 0
    print(json.dumps(dict(name=name, frames=n, head_dark=hd[:3] + (['...', hd[-1]] if len(hd) > 3 else []),
                          first_lit=first_lit, first_use=max(0, first_lit - 2), tail_dark=tl[:2] + (['...', tl[-1]] if len(tl) > 2 else []))))


if __name__ == '__main__':
    main()
