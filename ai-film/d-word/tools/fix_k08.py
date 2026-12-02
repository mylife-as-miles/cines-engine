"""Take 8's free fix (the author's CapCut take 1, 2 December 2026): Karen's exit in the last cut.

The last cut (frames 622-720) is the wide: Karen walks out at the left behind the round table, and the wall end at the
left of the doorway (its right edge at x 220) hides her as she passes behind it; from frame 680 her front is cut off
there. But from frame 682 the model also fades her out as she goes: her legs go first (682-683), her jacket and bag go
see-through (684-685), and in frames 686-687 only her blonde bob is left, opaque, floating against the doorway with no
body under it; frame 688 is empty. Her hair and jacket keep their full colour up to drawing 682 (hair B 112, G 154,
R 219-220 and the jacket L 47-49 in every drawing 660-682), so drawing 680 is her last whole drawing.

The take is already drawn on twos (every drawing held for two frames), so the fade is three drawings: 682, 684 and 686.
Each is replaced by her drawing 680 slid left at her own pace, over the empty room, so she walks on behind the wall end
instead of dissolving:
  - her pace from her face's leading edge over drawings 664-678 (350, 342, 334, 316, 289, 270, 248, 234): about 21 px
    a drawing, so the three drawings are drawing 680 moved 21, 42 and 63 px left; at 84 px (drawing 688) she would be
    entirely behind the wall end, where the take already has her gone.
  - the empty room is the median of frames 700-720 (Stan stands still there: a mean change of 0.2-0.5 in his box);
    it is laid in only where the take's own frame shows her ghost (a change of more than 10 from the room), so the rest
    of each frame is the take's own.
  - her figure in drawing 680 is what differs from the room by more than 22 (closed, holes filled), with a 1 px soft
    edge.
  - what hides her: the wall end (everything left of x 220, as in the take) and, below y 425, the red chair backs and
    the round table in front of her (their colours in the room, widened 2 px for their outlines); she shows only where
    the room behind is the doorway, the floor beyond or the wall.
One drawing slid for three drawings is a held drawing moving (0.25 s, mostly hidden by the wall end); her legs are
behind the chair and the table there.
Sound is copied as it is (her heels stop at 28.35 s in the take).

Order:
  fix_k08.py out/takes/K08_capcut_take1.mp4 out/takes/K08_fixed.mp4 --pix-fmt yuv444p
  remove_watermark.py out/takes/K08_fixed.mp4 out/takes/K08_clean.mp4 0.0 0.0 0.16 0.07 --grow 2 --pix-fmt yuv444p
  cel_look.py out/takes/K08_clean.mp4 out/takes/K08_cel.mp4 --full --no-grade

Usage: fix_k08.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
"""
import subprocess
import sys

import cv2
import numpy as np

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]

SOURCE = 680                       # Karen's last whole drawing
FADE = {682: 21, 683: 21, 684: 42, 685: 42, 686: 63, 687: 63}   # frame: px slid left from drawing 680
ROOM = range(700, 721)             # the empty room (she has gone; Stan still)
BOX = (150, 160, 345, 645)         # x0, y0, x1, y1: round her path (Stan starts at x 520)
WALL_X = 220                       # the wall end's right edge: left of it she is hidden
OCCLUDE_Y = 425                    # below it, the chair backs and the table stand in front of her
FIG_THRESH, GHOST_THRESH = 22, 10


def figure_mask(src, room):
    x0, y0, x1, y1 = BOX
    d = np.abs(src.astype(np.float32) - room).max(2)
    m = np.zeros(d.shape, np.uint8)
    m[y0:y1, WALL_X:x1] = (d[y0:y1, WALL_X:x1] > FIG_THRESH).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for k in range(1, n):
        if stats[k, cv2.CC_STAT_AREA] > 150:       # her, not the compression specks
            keep[lab == k] = 255
    inv = cv2.bitwise_not(keep)                    # fill the holes inside her
    ff = inv.copy()
    cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 0)
    return cv2.bitwise_or(keep, ff)


def occluders(room):
    """The chair backs and the table in front of her path, from the room's own colours."""
    x0, y0, x1, y1 = BOX
    b, g, r = [room[..., c] for c in range(3)]
    chair = (r > 95) & (r - g > 40) & (r - b > 25)
    table = (r > 150) & (g > 100) & (r - b > 50)
    o = np.zeros(room.shape[:2], np.uint8)
    sel = (chair | table)
    o[OCCLUDE_Y:y1, x0:x1] = sel[OCCLUDE_Y:y1, x0:x1].astype(np.uint8) * 255
    o = cv2.morphologyEx(o, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    o = cv2.dilate(o, np.ones((5, 5), np.uint8))
    o[:, :WALL_X] = 255
    return o


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    keep, i = {}, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i == SOURCE or i in ROOM:
            keep[i] = f
        i += 1
    room = np.median(np.stack([keep[k] for k in ROOM]).astype(np.float32), 0)
    src = keep[SOURCE].astype(np.float32)
    fig = figure_mask(keep[SOURCE], room)
    occ = occluders(room)
    h, w = fig.shape
    x0, y0, x1, y1 = BOX
    inbox = np.zeros((h, w), bool)
    inbox[y0:y1, x0:x1] = True

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(inp)
    i, checks = 0, {}
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = f
        if i in FADE:
            dx = FADE[i]
            M = np.float32([[1, 0, -dx], [0, 1, 0]])
            s_img = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            s_fig = cv2.warpAffine(fig, M, (w, h), flags=cv2.INTER_NEAREST)
            shown = (s_fig > 0) & (occ == 0) & inbox
            a = cv2.GaussianBlur(shown.astype(np.float32), (3, 3), 0)[..., None]
            ghost = (np.abs(f.astype(np.float32) - room).max(2) > GHOST_THRESH).astype(np.uint8) * 255
            ghost = cv2.dilate(ghost, np.ones((7, 7), np.uint8)) > 0
            ghost &= inbox
            ghost[:, :WALL_X] = False                  # the wall end and the plant are the take's own
            gb = cv2.GaussianBlur(ghost.astype(np.float32), (5, 5), 0)[..., None]
            base = f.astype(np.float32) * (1 - gb) + room * gb
            g = np.clip(base * (1 - a) + s_img * a, 0, 255).astype(np.uint8)
        if check and i in (680, 682, 684, 686, 688):
            checks[i] = (f, g)
        enc.stdin.write(np.ascontiguousarray(g).tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    if check:
        for k, (f, g) in checks.items():
            cv2.imwrite(f"{check}/fix_{k}.png", np.hstack([f, g]))
        cv2.imwrite(f"{check}/fix_fig.png", fig)
        cv2.imwrite(f"{check}/fix_occ.png", occ)
    print("fixed", i, "frames")


if __name__ == "__main__":
    main()
