#!/usr/bin/env python3
"""The author's v4 trailer (2:05.67) with every Meta Quest shot, sound and word replaced.

    python3 tools/v4browser.py /path/to/crownfall-meta-vr-start-2026-final-v4.mp4

The master stays as it was except for four places (v4 timings from SHOT_LIST.md at Crownfall commit deebe336):
- 0:22.00-0:30.00, Q01, the Prologue on Quest's in-world screen: the Prologue film itself, full frame, at the same
  moment (182.0 s), so lines L24 and L25 stay in sync with its subtitles.
- 0:30.00-0:37.08, Q02/Q03, Quest Home and the tracked hand: chess footage from today's captures. The Quest UI tones
  under it are replaced by Le Roi Muet itself, gain-matched to the mix by least squares.
- 1:05.67-1:45.50, the Quest table-top village and every Elderbloom shot: My Legacy's Bacúch (the valley capture
  and the game's own Bacúch film) and the Chronicles library (entrance, nave, the Atlas, a book in hand).
- The end card's META QUEST · WEBXR line is replaced by PLAY FREE IN YOUR BROWSER · DESKTOP & MOBILE.
Encoded under 100 MB for Open Game Jam.
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = sys.argv[1]
OUT = os.path.join(ROOT, "out", os.environ.get("OUTDIR", "v6"))
UP = os.path.join(ROOT, "out", "uploads")
CAP = os.path.join(ROOT, "out", "capture")
PROLOGUE = os.path.join(ROOT, "out", "footage", "films", "crownfall-prologue.mp4")
BACUCH_FILM = "/home/user/crownfall-legacy/main game/public/legacy-film/my-legacy-ealdholt.mp4"
MUSIC = "/home/user/crownfall/main game/public/audio/soundtrack/le-roi-muet.mp3"
FONT = os.path.join(ROOT, "out", "fonts", "Cinzel-var.ttf")
FPS, W, H, SR = 24, 1920, 1080, 48000
GRADE = "eq=contrast=1.06:saturation=0.96:gamma=0.98,vignette=angle=PI/5"


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def seg(name, inputs, vf, n):
    out = os.path.join(OUT, name + ".mp4")
    run(["ffmpeg", "-y"] + inputs + ["-vf", vf, "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "14",
                                     "-preset", "veryfast", "-pix_fmt", "yuv420p", out])
    return out


def still(name, path, n, push=0.06):
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},scale={W * 2}:{H * 2}:flags=lanczos,"
          f"zoompan=z='1+{push}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1,{GRADE}")
    return seg(name, ["-loop", "1", "-framerate", str(FPS), "-i", os.path.join(CAP, path)], vf, n)


def clip(name, path, start, n, extra=""):
    pre = extra if extra.startswith(",crop") else ""
    post = "" if pre else extra
    vf = f"fps={FPS}{pre},scale={W}:{H}:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=2{post}"
    return seg(name, ["-ss", f"{start:.3f}", "-i", path], vf, n)


def main():
    os.makedirs(OUT, exist_ok=True)
    # Picture: (source, first frame, frame count). v4 frames: 528 = 0:22, 720 = 0:30, 890 = 0:37.08,
    # 1576 = 1:05.67, 1691 = 1:10.46, 3016 = the end.
    cards = os.path.join(UP, "match-intro-cards.mp4")  # the game's own match-intro titles (author's capture)
    crop_cards = ",crop=1220:686:30:0,scale=1920:1080:flags=lanczos"
    parts = [
        ("v4", 0, 528),
        (clip("q01-prologue", PROLOGUE, 182.0, 192), 0, 192),
        # 0:30-0:37: the match is announced: ECLIPSE, AETHELGARD, SOLFORIZ, AETHELGARD VS SOLFORIZ.
        (clip("c-eclipse", cards, 2.0, 42, crop_cards), 0, 42),
        (clip("c-aethelgard", cards, 4.55, 40, crop_cards), 0, 40),
        (clip("c-solforiz", cards, 7.5, 42, crop_cards), 0, 42),
        (clip("c-versus", cards, 10.0, 46, crop_cards), 0, 46),
        ("v4", 890, 75),  # A02, the duel
        # A01 (the plain Eclipse wide) -> the fire phoenix rising over the board.
        (clip("phoenix", os.path.join(UP, "phoenix-summon.mp4"), 2.6, 72,
              ",crop=760:428:250:215,scale=1920:1080:flags=lanczos," + GRADE), 0, 72),
        ("v4", 1037, 1576 - 1037),
        # 1:05.67-1:45.50: My Legacy's Bacúch and the Chronicles library in place of Quest and Elderbloom.
        (clip("leg-valley", os.path.join(CAP, "legacy/bacuch-valley.mp4"), 0.0, 120, f",{GRADE},fade=t=in:st=0:d=0.35"), 0, 120),
        (clip("leg-film-a", BACUCH_FILM, 3.5, 192, "," + GRADE), 0, 192),
        (clip("leg-film-b", BACUCH_FILM, 13.5, 198, "," + GRADE), 0, 198),
        (clip("lib-entrance", os.path.join(CAP, "chronicles/library-entrance.mp4"), 0.0, 164, "," + GRADE), 0, 164),
        (clip("lib-nave", os.path.join(CAP, "chronicles/library-nave.mp4"), 0.0, 108, "," + GRADE), 0, 108),
        (clip("lib-atlas", os.path.join(CAP, "chronicles/chronicles-atlas.mp4"), 0.4, 64, "," + GRADE), 0, 64),
        (clip("lib-book", os.path.join(CAP, "chronicles/library-book.mp4"), 0.0, 110, "," + GRADE), 0, 110),
        # W04 (the Blender war table) -> the game's crown shattering into THE FOUR KINGDOMS, on the same lines.
        (clip("four-kingdoms", os.path.join(UP, "four-kingdoms.mp4"), 0.6, 180,
              ",crop=1130:636:20:0,scale=1920:1080:flags=lanczos"), 0, 180),
        ("v4", 2712, 3016 - 2712),
    ]
    assert sum(p[2] for p in parts) == 3016
    # Cut each piece of the master to its own file first (one decoder at a time keeps memory low), then join.
    files = []
    for k, (src, first, n) in enumerate(parts):
        if src == "v4":
            src = seg(f"v4-{first}", ["-ss", f"{first / FPS:.4f}", "-i", SRC], "setsar=1", n)
        files.append(src)
    with open(os.path.join(OUT, "concat.txt"), "w") as f:
        f.writelines(f"file '{p}'\n" for p in files)
    inputs = ["-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "concat.txt")]
    # End card: cover the Quest line (y 712-752 at 1080p, from the title strike at 2:00.46) and set the new one.
    t0 = 2891 / FPS
    text = "PLAY FREE IN YOUR BROWSER  ·  DESKTOP & MOBILE"
    card = (f"drawbox=x=120:y=700:w=1680:h=64:color=black@1:t=fill:enable='gte(t,{t0:.3f})',"
            f"drawtext=fontfile='{FONT}':text='{text}':fontsize=27:fontcolor=0xd8c9a8:x=(w-tw)/2:y=718:"
            f"alpha='if(lt(t,{t0 + 0.4:.3f}),0,min(1,(t-{t0 + 0.4:.3f})/0.8))'")
    graph = f"[0:v]{card}[v]"

    # Sound: the master's own mix, with the Quest UI tones (0:31.83, 0:34.17, 0:36.00) replaced by the music under them.
    raw = os.path.join(OUT, "v4.f32")
    run(["ffmpeg", "-y", "-i", SRC, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", raw])
    mix = np.fromfile(raw, np.float32).reshape(-1, 2).copy()
    mus_raw = os.path.join(OUT, "music.f32")
    run(["ffmpeg", "-y", "-ss", "0.5", "-i", MUSIC, "-ac", "2", "-ar", str(SR), "-t", "60", "-f", "f32le", mus_raw])
    mus = np.fromfile(mus_raw, np.float32).reshape(-1, 2)
    a, b = int(31.70 * SR), int(36.95 * SR)
    # Align (the mix may sit a few ms off) and gain-match by least squares, then crossfade 40 ms each side.
    best = max(range(-2400, 2401, 24), key=lambda lag: float(np.sum(mix[a:b, 0] * mus[a + lag:b + lag, 0])))
    seg_m = mus[a + best:b + best]
    g = float(np.sum(mix[a:b] * seg_m) / np.sum(seg_m * seg_m))
    patch = seg_m * g
    fade = int(0.04 * SR)
    w = np.ones(b - a, np.float32)
    w[:fade] = np.linspace(0, 1, fade)
    w[-fade:] = np.linspace(1, 0, fade)
    mix[a:b] = mix[a:b] * (1 - w[:, None]) + patch * w[:, None]
    print(f"music patch: lag {best / SR * 1000:.1f} ms, gain {g:.3f}")
    fixed = os.path.join(OUT, "mix.wav")
    mix.tofile(raw)
    run(["ffmpeg", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw, "-c:a", "pcm_s24le", fixed])

    final = os.path.join(OUT, "crownfall-trailer-browser-v6.mp4")
    run(["ffmpeg", "-y"] + inputs + ["-i", fixed, "-filter_complex", graph, "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-threads", "3", "-b:v", "5600k", "-maxrate", "8000k", "-bufsize", "12000k",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{3016 / FPS:.4f}", final])
    print(final)


if __name__ == "__main__":
    main()
