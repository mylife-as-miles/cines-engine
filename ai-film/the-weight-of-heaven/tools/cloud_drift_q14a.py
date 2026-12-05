#!/usr/bin/env python3
"""Q14A, the ports: make the still sky move, by editing. Nothing generated; the take itself is untouched.

    /root/leonxlnx/earshot/.venv/bin/python tools/cloud_drift_q14a.py
        ->  out/edits/Q14A_t1_cloud.mp4    the take with its cloud drifting (its own size, 25 frames a second, its own sound)
            out/review/Q14A_t1_cloud.mp4   a copy for the author, beside out/review/Q14A_t1_magi2.mp4 (the take as it came)

The author, 29 November: "the cloud is not moving. You just feel like pictures and this moving. I don't know whether
you can use edit to fix that." It was asked for that way: the take runs between two frames with the same sky, and its
prompt told the cloud to hold its place.

Measured first, over the whole frame (lesson 98): through the shot each pixel of the sky changes by half a level
(grain) and no patch of it shifts by a fifth of a pixel. The ten ports and the two banners are alive; the ship, the far
ships and the camera are still. So the sky is one frozen layer behind a ship that does not move.

How (the method of tools/cloud_drift.py, lessons 98 to 100):
  matte    the ship, drawn by hand from a measuring grid (hull and bow, bowsprit, signal post with its arm and
           lantern, tower with the banners' whole sweep, church) and the two far ships. The cloud's movement comes in
           over fourteen pixels outside it, so there is no line where it starts.
  plate    the sky: the mean of the shot's frames, with cloud painted in under the ship from the cloud beside it, so
           that there is cloud to come out from behind its edges; and with the thin things that stand in the sky
           outside the drawn ship (the post's stays, the anchor's stock) painted out, or a faint copy of each slides
           with the cloud (seen in the first build, at the stays).
  motion   the plate is resampled every frame along a slow flow: the cloud drifts from left to right, faster at the
           top of the frame (overhead, nearer) than at the bottom (toward the horizon, farther), and two slowly
           changing fields push it about so that it billows instead of sliding. The flow is zero at the middle of the
           shot, so no pixel travels far.
  grain    only the CHANGE in the cloud's shapes (moved plate minus still plate, both a little blurred) is added to
           the take's own frame: its fine pattern, its ports, its banners and its ship stay exactly as generated.
"""
import os, subprocess
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
TAKE, W, H, FPS = 'out/takes/Q14A_t1.mp4', 2206, 946, 25
SHIP = [[(405, 418), (640, 438), (1103, 455), (1445, 490), (2206, 560), (2206, 918), (1103, 850), (1000, 834), (850, 812), (805, 800), (720, 742), (640, 652), (560, 572), (480, 502), (410, 428)],   # hull and bow
        [(1425, 180), (1470, 160), (1470, 20), (1530, 0), (1614, 0), (1682, 240), (1674, 343), (2206, 428), (2206, 580), (1425, 500)],   # tower, the banners' sweep, church
        [(104, 316), (132, 308), (650, 436), (650, 486), (420, 436), (112, 344)],                                # bowsprit
        [(838, 130), (878, 130), (882, 442), (834, 442)],                                                          # signal post
        [(604, 266), (700, 270), (850, 288), (940, 260), (987, 278), (987, 374), (928, 374), (924, 302), (862, 332), (852, 374), (798, 362), (758, 302), (608, 286)],   # its arm, bracket and lantern
        [(50, 596), (110, 584), (150, 558), (172, 566), (176, 598), (254, 618), (257, 656), (230, 670), (100, 642)],   # the nearer far ship
        [(313, 782), (360, 774), (372, 753), (382, 774), (432, 790), (432, 814), (338, 812)]]                      # the farther one
DRIFT, RISE, BILLOW = 13.0, -1.5, 8.0                                        # pixels a second to the right at mid height; upward; the billow's reach in pixels


def frames():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', P(TAKE), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


def main():
    fr = list(frames()); n = len(fr); T = n / FPS
    ship = np.zeros((H, W), np.uint8)
    for pts in SHIP:
        cv2.fillPoly(ship, [np.array(pts, np.int32)], 1)
    ship = cv2.dilate(ship, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    dist = cv2.distanceTransform(1 - ship, cv2.DIST_L2, 5); a = np.clip(dist / 14.0, 0, 1); sky = (a * a * (3 - 2 * a)).astype(np.float32)[..., None]
    mean = np.mean(np.stack(fr[::5]).astype(np.float32), 0)
    s = 0.5; small = cv2.resize(mean, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA).astype(np.uint8)
    hole = cv2.dilate(cv2.resize(ship, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST), np.ones((9, 9), np.uint8))
    fill = cv2.resize(cv2.inpaint(small, hole * 255, 7, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    big = cv2.GaussianBlur(cv2.dilate(ship, np.ones((13, 13), np.uint8)).astype(np.float32), (0, 0), 4)[..., None]
    clean = np.clip(mean * (1 - big) + fill * big, 0, 255)
    # thin things that stand in the sky outside the drawn ship (the post's stays, a finial, the anchor's stock): if they stayed in
    # the plate a faint copy of each would slide with the cloud. They are darker or lighter than the cloud round them over a few pixels.
    g8 = cv2.cvtColor(clean.astype(np.uint8), cv2.COLOR_RGB2GRAY); thin = (cv2.absdiff(g8, cv2.medianBlur(g8, 31)) > 5).astype(np.uint8)
    thin = cv2.dilate(cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((7, 7), np.uint8))
    near = (cv2.distanceTransform(1 - ship, cv2.DIST_L2, 5) < 260).astype(np.uint8); thin &= near
    clean = cv2.inpaint(clean.astype(np.uint8), thin * 255, 6, cv2.INPAINT_TELEA).astype(np.float32)
    plate = cv2.GaussianBlur(clean, (0, 0), 2.0)                               # the sky alone, a little blurred: its shapes travel, the take's fine pattern does not
    print('thin things taken out of the sky plate:', int(thin.sum()), 'pixels')
    rng = np.random.default_rng(14)
    def field(seed, cell):
        r = np.random.default_rng(seed); g = r.standard_normal((H // cell + 3, W // cell + 3)).astype(np.float32)
        f = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC); return f / np.abs(f).max()
    b1x, b1y, b2x, b2y = field(1, 260), field(2, 260), field(3, 150), field(4, 150)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); speed = DRIFT * (1.30 - 0.60 * yy / H)                         # faster overhead, slower toward the horizon
    out = P('out/edits/Q14A_t1_cloud.mp4'); tmp = P('out/edits/_q14a_cloud_v.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an',
                            '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i, f in enumerate(fr):
        tc = i / FPS - T / 2
        dx = speed * tc + BILLOW * (b1x * np.sin(0.55 * tc) + 0.6 * b2x * np.sin(0.9 * tc + 1.0))
        dy = RISE * tc + BILLOW * (b1y * np.sin(0.55 * tc + 0.7) + 0.6 * b2y * np.sin(0.9 * tc))
        moved = cv2.remap(plate, (xx - dx).astype(np.float32), (yy - dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        enc.stdin.write(np.clip(f.astype(np.float32) + sky * (moved - plate), 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', P(TAKE), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); subprocess.run(['cp', out, P('out/review/Q14A_t1_cloud.mp4')], check=True)
    print('wrote', os.path.relpath(out, HERE), n, 'frames; the cloud travels', round(float(DRIFT * 1.30 * T), 1), 'px at the top and', round(float(DRIFT * 0.70 * T), 1), 'at the bottom over the shot')


if __name__ == '__main__':
    main()
