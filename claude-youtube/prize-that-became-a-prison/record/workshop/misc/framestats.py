import subprocess, sys, numpy as np
W, H = 320, 180
for clip in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
    yel = np.clip((v[..., 0] + v[..., 1]) / 2 - v[..., 2] - 20, 0, None).mean(axis=(1, 2))
    red = np.clip(v[..., 0] - (v[..., 1] + v[..., 2]) / 2 - 30, 0, None).mean(axis=(1, 2))
    lum = v.mean(axis=(1, 2, 3))
    d = np.r_[0, np.abs(np.diff(v, axis=0)).mean(axis=(1, 2, 3))]
    print('==', clip.split('/')[-1], len(v), 'frames')
    for name, s in [('yellow', yel), ('red', red), ('lum', lum), ('diff', d)]:
        print(f' {name}:', ' '.join(f'{i}:{x:.2f}' for i, x in enumerate(s)))
