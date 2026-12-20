"""Render Mutant World master v3: master v2 -> fixes -> drawn shade pass -> x264.

usage: python3 -I render.py OUT.mov --shader tools/shade/shade.py
                            [--fix tools/framefix/fix_hole/fix_hole.py ...]
                            [--post tools/shade/ink/flash_only.py ...]
                            [--range A B] [--chunks 4] [--crf 16]

Splits the frame range into chunks rendered in parallel (one process each),
streams frames through pipes (nothing written but the encoded chunks), then
joins the chunks by stream copy and muxes master v2's PCM audio unchanged
(full-range renders only). A drawing that is held (same drawing_id as the frame
before and the input practically unchanged) reuses the previous output exactly,
so the pass cannot crawl on holds. Subtitles are put back with subs.protect2.
A --post module (FRAMES, apply(idx, fixed_rgb)) replaces the shaded frame on its
FRAMES with its own drawing of the fixed (pre-shader) frame: the ink impact frames.
"""
import argparse, importlib.util, os, subprocess, sys, time
import numpy as np

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'framefix', 'lib')
sys.path.insert(0, LIB)
import frames, subs  # noqa: E402

W, H = frames.W, frames.H


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def render_chunk(a, b, out, shader_path, fix_paths, crf, log, post_paths=()):
    fixes = [load(p, f'fix{i}') for i, p in enumerate(fix_paths)]
    posts = [load(p, f'post{i}') for i, p in enumerate(post_paths)]
    shader = load(shader_path, 'shade').Shader() if shader_path else None
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{max(0, a / 24 - 0.001):.4f}',
                            '-i', frames.MASTER, '-frames:v', str(b - a), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation',
                            '-crf', str(crf), '-profile:v', 'high', '-level:v', '4.1', '-g', '48', '-pix_fmt', 'yuv420p',
                            '-x264-params', 'threads=2', '-an', out], stdin=subprocess.PIPE)
    prev_in = prev_out = None; prev_id = None; prev_post = False; reused = 0; t0 = time.time()
    for idx in range(a, b):
        buf = dec.stdout.read(W * H * 3)
        assert len(buf) == W * H * 3, ('short read', idx)
        src = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        x = src
        for f in fixes:
            if idx in f.FRAMES:
                x = f.apply(idx, x.copy())
        did = frames.drawing_id(idx)
        inpost = any(idx in pm.FRAMES for pm in posts)
        if (prev_out is not None and did == prev_id and inpost == prev_post and
                np.abs(x.astype(np.int16) - prev_in.astype(np.int16)).mean() < 0.8):
            y = prev_out; reused += 1
        else:
            y = shader(idx, x.copy()) if shader else x
            for pm in posts:
                if idx in pm.FRAMES:
                    y = pm.apply(idx, x.copy())
            y = subs.protect2(idx, x, y)
        enc.stdin.write(np.ascontiguousarray(y, np.uint8).tobytes())
        prev_in, prev_out, prev_id, prev_post = x, y, did, inpost
        if (idx - a) % 50 == 0:
            print(f'[{a}-{b}] {idx} {time.time() - t0:.0f}s reused {reused}', file=log, flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f'[{a}-{b}] done {time.time() - t0:.0f}s reused {reused}', file=log, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--shader'); ap.add_argument('--fix', action='append', default=[])
    ap.add_argument('--post', action='append', default=[])
    ap.add_argument('--range', nargs=2, type=int, default=[0, frames.N_FRAMES]); ap.add_argument('--chunks', type=int, default=4)
    ap.add_argument('--crf', type=float, default=16); ap.add_argument('--_chunk', nargs=3)
    args = ap.parse_args()
    if args._chunk:
        a, b, out = int(args._chunk[0]), int(args._chunk[1]), args._chunk[2]
        render_chunk(a, b, out, args.shader, args.fix, args.crf, sys.stdout, args.post); return
    a, b = args.range
    work = os.path.splitext(args.out)[0] + '_chunks'; os.makedirs(work, exist_ok=True)
    edges = np.linspace(a, b, args.chunks + 1).round().astype(int)
    # start every chunk on a new drawing, so a held drawing is never split across two chunks
    for k in range(1, args.chunks):
        e = max(frames.drawing_id(int(edges[k])), int(edges[k - 1]) + 1)
        edges[k] = e
    procs, parts = [], []
    for k in range(args.chunks):
        part = f'{work}/part{k}.mp4'; parts.append(part)
        cmd = ['nice', '-n', '5', sys.executable, '-I', __file__, args.out, '--_chunk', str(edges[k]), str(edges[k + 1]), part,
               '--crf', str(args.crf)] + (['--shader', args.shader] if args.shader else []) + sum([['--fix', f] for f in args.fix], []) + sum([['--post', f] for f in args.post], [])
        procs.append(subprocess.Popen(cmd, stdout=open(f'{work}/log{k}.txt', 'w'), stderr=subprocess.STDOUT))
    rc = [p.wait() for p in procs]
    assert not any(rc), ('chunk failed', rc)
    lst = f'{work}/list.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    full = (a, b) == (0, frames.N_FRAMES)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst]
    if full:
        cmd += ['-i', frames.MASTER, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'copy']
    else:
        cmd += ['-c', 'copy']
    subprocess.run(cmd + ['-movflags', '+faststart', args.out], check=True)
    for p in parts: os.remove(p)
    print('wrote', args.out)


if __name__ == '__main__':
    main()
