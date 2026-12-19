"""Lay the real-video inserts (out/inserts.json, from tools/inserts.js) into the rendered picture.

  python3 tools/inserts.py PICTURE.mp4 OUT.mp4 [--crf 18] [--maxrate 12M]
Each insert's source is cut from srcIn for its span, scaled to fill its rect (cropped to its aspect), and overlaid for
exactly t0..t1. Done in one ffmpeg pass (the filter graph goes in a script file, so the command stays short; one encode
keeps the picture at a single generation). --batch N splits it into passes of N inserts if memory runs short. Picture only (no sound):
the inserts' sound is placed by the mix.
"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    a = sys.argv[1:]
    pic, out = a[0], a[1]
    crf = a[a.index('--crf') + 1] if '--crf' in a else '18'
    cap = ['-maxrate', a[a.index('--maxrate') + 1], '-bufsize', '24M'] if '--maxrate' in a else []
    I = json.load(open(os.path.join(ROOT, 'out/inserts.json')))['inserts']
    plen = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', pic]))
    I = [dict(it, t1=min(it['t1'], plen)) for it in I if it['t0'] < plen - 0.05]      # a partial render takes only its own inserts
    if not I:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pic, '-c', 'copy', out], check=True); print('no inserts in this span; copied'); return
    B = int(a[a.index('--batch') + 1]) if '--batch' in a else len(I)
    cur = pic
    for k in range(0, max(1, len(I)), B):
        batch = I[k:k + B]
        if not batch:
            break
        inputs, f, last = ['-i', cur], [], '[0:v]'
        for j, it in enumerate(batch):
            x, y, w, h = [int(round(v)) for v in it['rect']]
            w -= w % 2; h -= h % 2
            d = it['t1'] - it['t0']
            inputs += (['-stream_loop', '-1'] if it.get('loop') else []) + ['-ss', f"{it['srcIn']:.3f}", '-t', f'{d + 0.2:.3f}', '-i', os.path.join(ROOT, it['src'])]
            f.append(f"[{j + 1}:v]fps=24,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1,"
                     f"setpts=PTS-STARTPTS+{it['t0']:.4f}/TB[c{j}]")
            f.append(f"{last}[c{j}]overlay={x}:{y}:enable='between(t,{it['t0']:.4f},{it['t1'] - 1 / 48:.4f})':eof_action=pass[v{j}]")
            last = f'[v{j}]'
        dst = out if k + B >= len(I) else os.path.join(os.path.dirname(out), f'_inserts_pass{k // B}.mp4')
        fscript = os.path.join(os.path.dirname(os.path.abspath(out)), f'_inserts_graph{k // B}.txt')
        open(fscript, 'w').write(';\n'.join(f))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex_script', fscript, '-map', last, '-c:v', 'libx264', '-preset', 'medium',
                        '-tune', 'animation', '-crf', crf, *cap, '-pix_fmt', 'yuv420p', '-r', '24', dst], check=True)
        os.remove(fscript)
        if cur != pic:
            os.remove(cur)
        cur = dst
        print(f'pass {k // B + 1}: {len(batch)} inserts')
    print('wrote', out)


if __name__ == '__main__':
    main()
