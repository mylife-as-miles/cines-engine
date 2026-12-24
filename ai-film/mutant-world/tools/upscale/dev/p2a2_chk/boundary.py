"""Frame-alignment check: downscale chosen frames of the upscale to the source size and match each against
nearby source frames. python3 boundary.py SRC UP n1 n2 ...  (prints PSNR / mean abs diff vs source n-3..n+3)"""
import subprocess, sys
import numpy as np

W, H = 848, 480
CONV = "scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=rgb24"


def grab(video, idx, down):
    sel = "+".join(f"eq(n\\,{i})" for i in idx)
    pre = f"select='{sel}',"
    if down:
        pre += f"scale={W}:{H}:flags=area+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', video, '-map', '0:v:0', '-vf', pre + CONV,
                          '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
    assert len(a) == len(idx), (len(a), idx)
    return dict(zip(sorted(idx), a))


def main():
    src, up = sys.argv[1], sys.argv[2]
    ns = [int(v) for v in sys.argv[3:]]
    last = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                               'stream=nb_read_frames', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout) - 1
    need = sorted({j for n in ns for j in range(n - 3, n + 4) if 0 <= j <= last})
    S = grab(src, need, False)
    U = grab(up, ns, True)
    ok = True
    for n in ns:
        res = []
        for j in range(n - 3, n + 4):
            if j not in S:
                continue
            d = U[n] - S[j]
            mad = float(np.abs(d).mean())
            mse = float((d * d).mean())
            psnr = 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
            res.append((j, mad, psnr))
        best = min(res, key=lambda r: r[1])[0]
        ok &= best == n
        line = "  ".join(f"src{j}:{p:5.2f}dB/{m:4.2f}" + ("*" if j == n else "") for j, m, p in res)
        print(f"up{n} best=src{best} {'OK' if best == n else 'MISMATCH'} | {line}")
    print("ALL OK" if ok else "SOME MISMATCH")


if __name__ == '__main__':
    main()
