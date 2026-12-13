"""Steps 6+7 for edit3 (with the station lines painted out in shot 2, paint_lines.py): shot 1 (frames 0-96) from fix_streak's npy, shot 2 from the stage2c video,
then crop=1438:616:16:7,scale=1470:630 on all frames, mux the ORIGINAL take's audio.
usage: assemble3.py stage2c_video.mp4 streak_frames.npy audio_src out.mp4"""
import sys, subprocess, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import read_video, W, H
from paint_lines import paint
vid, npy, aud, out = sys.argv[1:5]
V = read_video(vid)
S = np.load(npy)
assert S.shape == (97, H, W, 3), S.shape
print('frames', len(V))
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                        '-i', aud,
                        '-map', '0:v', '-map', '1:a',
                        '-vf', 'crop=1438:616:16:7,scale=1470:630',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for t in range(len(V)):
    fr = S[t] if t < 97 else paint(V[t], t)[0]
    enc.stdin.write(np.ascontiguousarray(fr).tobytes())
enc.stdin.close(); enc.wait()
print('done', enc.returncode)
