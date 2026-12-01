#!/usr/bin/env python3
"""TWELVE take 2: the rope at the families' line came back dark red; red belongs to the boxes. Turn it to a dark
grey-blue in the frames where it is seen, free. Only dark, saturated, red-purple pixels low in the frame are touched
(never skin: skin is lighter and more orange), only between the given times.

    python tools/drain_rope.py <in.mp4> <out.mp4> <from_s> <to_s> <y_min>
"""
import subprocess, sys
import cv2, numpy as np


def main():
    src, dst, a, b, ymin = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS)
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    tmp = dst + '.video.mp4'
    out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', str(fps),
                            '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    i = 0; touched = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        t = i / fps
        if a <= t <= b:
            hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
            m = (((h >= 160) | (h <= 5)) & (s > 80) & (v < 150)).astype(np.float32)
            m[:ymin] = 0
            m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2)
            cool = hsv.copy(); cool[..., 0] = 108; cool[..., 1] = s * 0.30
            A = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
            B = cv2.cvtColor(np.clip(cool, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
            f = np.clip(A * (1 - m[..., None]) + B * m[..., None] + 0.5, 0, 255).astype(np.uint8)
            touched += 1
        out.stdin.write(f.tobytes()); i += 1
    out.stdin.close(); out.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', src, '-map', '0:v', '-map', '1:a', '-c', 'copy', dst], check=True)
    subprocess.run(['rm', '-f', tmp])
    print('frames %d, changed %d' % (i, touched))


if __name__ == '__main__':
    main()
