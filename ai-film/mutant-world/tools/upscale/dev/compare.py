"""Comparison sheet: plain Lanczos | Lanczos + mild unsharp | Real-ESRGAN animevideov3, all 1920x1080, crops at full size.

Lanczos versions are encoded the same way as the model output (x264 CRF16, 1 s segment around each moment)
so the codec treats all three alike. Also prints a flicker figure per crop: mean |frame(t+1) - frame(t)| over
the 24-frame segment, in 8-bit levels.

python3 compare.py ROWSPEC_JSON OUT.jpg
"""
import json, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw

D = os.path.dirname(os.path.abspath(__file__))
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-x264-params', 'threads=2',
       '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-an']
LZ = 'scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p'
US = 'unsharp=5:5:0.7:5:5:0.0'


def frames(video, n0, n1, box, vf_pre=''):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vf = f"{vf_pre}select=between(n\\,{n0}\\,{n1 - 1}),crop={w}:{h}:{x0}:{y0},scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=rgb24"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', vf, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def lanczos_segment(src, n0, n1, out, sharpen):
    vf = f"trim=start_frame={n0}:end_frame={n1},setpts=PTS-STARTPTS,{LZ}" + (f",{US}" if sharpen else '')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-map', '0:v:0', '-vf', vf] + ENC + [out], check=True)


def flicker(fr):
    f = fr.astype(np.float32)
    return float(np.abs(np.diff(f, axis=0)).mean())


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    rows, report = [], []
    for r in spec:
        n = r['frame']
        n0, n1 = n - 12, n + 12
        segs = []
        for sh in (False, True):
            p = os.path.join(D, f"_seg_{r['name']}_{int(sh)}.mp4")
            lanczos_segment(r['src'], n0, n1, p, sh)
            segs.append(p)
        L = frames(segs[0], 0, 24, r['box'])
        U = frames(segs[1], 0, 24, r['box'])
        mo = r.get('model_offset', 0)
        M = frames(r['model'], n0 - mo, n1 - mo, r['box'])
        for p in segs:
            os.remove(p)
        assert len(L) == len(U) == len(M) == 24, (len(L), len(U), len(M))
        fl = (flicker(L), flicker(U), flicker(M))
        report.append(f"{r['name']}: frame {n}  flicker L {fl[0]:.2f}  L+US {fl[1]:.2f}  model {fl[2]:.2f}")
        rows.append((r['label'], [L[12], U[12], M[12]], fl))
    w = rows[0][1][0].shape[1]
    h = rows[0][1][0].shape[0]
    gap, lab = 8, 30
    W = 3 * w + 2 * gap
    H = len(rows) * (h + lab) + 34
    sheet = Image.new('RGB', (W, H), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    for i, t in enumerate(['Lanczos', 'Lanczos + mild unsharp (0.7)', 'Real-ESRGAN realesr-animevideov3 x4 -> Lanczos']):
        dr.text((i * (w + gap) + 8, 10), t, fill=(255, 230, 0))
    y = 34
    for label, ims, fl in rows:
        dr.text((8, y + 8), f"{label}   (frame-to-frame change: {fl[0]:.2f} / {fl[1]:.2f} / {fl[2]:.2f})", fill=(230, 230, 230))
        y += lab
        for i, im in enumerate(ims):
            sheet.paste(Image.fromarray(im), (i * (w + gap), y))
        y += h
    sheet.save(out, quality=92)
    print('\n'.join(report))
    print(f'-> {out} ({W}x{H})')


if __name__ == '__main__':
    main()
