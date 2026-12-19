#!/usr/bin/env python3
"""Rough cut 1 of the Crownfall trailer, from the footage recorded so far.

    python3 tools/roughcut.py            # writes out/rough/crownfall-rough-01.mp4

The edit decision list (EDL below) is the cut: each shot is a video source with an in point, a still with a slow
push or pull, or black. Shots are rendered as exact frame counts at 1920x1080 24 fps, joined, and laid over the
soundtrack: *Sanguis et Terra* from 23.30 s (its drop at 63.30 s lands on the wyvern at 40.00 s), a hard stop
before the title, the bell, *Le Roi Muet*'s slam (112.65 s) under the title, and the v5 voice lines, which duck the
music. Loudness -16 LUFS, true peak -1.5 dBTP. Deterministic: no randomness, no clock.

Grade: look A (Chronicle) until the author picks one. Footage from November (out/footage/captures) carries the
arena HUD, so it is cropped in by 10%; it is a placeholder for the new takes.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import looks  # noqa: E402

OUT = os.path.join(ROOT, "out", "rough")
CAP = os.path.join(ROOT, "out", "capture")
NOV = os.path.join(ROOT, "out", "footage", "captures")
GAME = "/home/user/crownfall"
FPS = 24
W, H = 1920, 1080


def nov(take):
    return os.path.join(NOV, take, "take.mp4")


# (kind, source, in seconds or move, duration, options). Stills: move > 0 pushes in, < 0 pulls out.
FILM = os.path.join(ROOT, "out", "footage", "films")
PROLOGUE = os.path.join(FILM, "crownfall-prologue.mp4")
OPENING = os.path.join(FILM, "crownfall-opening.mp4")
BACUCH_FILM = os.path.join(GAME, "..", "crownfall-legacy", "main game", "public", "legacy-film", "my-legacy-ealdholt.mp4")

# (kind, source, in seconds or move, duration, options). Stills: move > 0 pushes in, < 0 pulls out.
# hud: November takes, cropped in past the arena HUD. subs: the films' burned-in subtitles cropped off.
EDL = [
    # Cold open: a Pawn duel, cut before the blow lands.
    ("vid", nov("02b-a2-second-pawn-duel"), 1.30, 1.55, {"hud": True}),
    # Hook. Cael: "They told me I was born without a name. I wasn't. They buried it." The pyre.
    ("vid", nov("01-a1-opening-position-wide"), 0.50, 3.40, {"hud": True}),
    ("still", "chess/stills-look/08-hero-shoulder.png", 0.07, 2.10, {}),
    ("still", "chess/stills-look/01c-master-eclipse.png", 0.06, 3.77, {}),
    # "When the crown fell, the Seven turned war into a game."
    ("vid", nov("02-a2-pawn-duel"), 9.167, 0.83, {"hud": True}),
    ("still", "chess/stills/01b-opening-versus.png", 0.07, 3.47, {}),
    ("vid", "chess/moves/move-push-in.mp4", 0.0, 1.50, {}),
    # "Every capture is a battle." / "Every spell, a storm."
    ("vid", nov("02-a2-pawn-duel"), 0.70, 2.00, {"hud": True}),
    ("still", "chess/stills/02d-duel-knight-wings.png", 0.08, 1.93, {}),
    ("vid", nov("03-a3-bishop-spell"), 1.458, 2.00, {"hud": True}),
    ("still", "chess/stills-look/03b-spell-burning.png", 0.07, 2.30, {}),
    ("vid", "chess/test-clip.mp4", 0.0, 2.00, {}),
    ("vid", "chess/moves/move-orbit-low.mp4", 0.0, 1.50, {}),
    ("still", "chess/stills-look/03-spell-sun.png", 0.07, 1.95, {}),
    # Master wide in Violet Night; the dragon rider; the Queen: "And when the Queen calls, the sky answers."
    ("vid", nov("06-a6-violet-night-wide"), 0.50, 2.70, {"hud": True}),
    ("vid", nov("04-a4-queen-summon"), 8.25, 1.20, {"hud": True}),
    ("still", "chess/stills/08c-hero-solforiz-king.png", 0.08, 1.00, {}),
    ("still", "chess/stills/08d-hero-queen.png", 0.10, 3.40, {}),
    ("black", None, 0, 1.40, {}),
    # The drop (40.00 s): the wyvern.
    ("vid", nov("04-a4-queen-summon"), 2.167, 2.00, {"hud": True}),
    ("vid", nov("04-a4-queen-summon"), 0.917, 0.90, {"hud": True}),
    ("vid", "chess/test-clip-wyvern.mp4", 0.0, 1.60, {}),
    ("still", "chess/stills/04-summon-wyvern.png", 0.08, 1.30, {}),
    # The war.
    ("still", "chess/stills/06d-downfall-armies.png", 0.08, 1.40, {}),
    ("still", "chess/stills/02c-duel-strike.png", 0.08, 1.30, {}),
    ("still", "chess/stills/05b-midwar-game.png", 0.08, 1.40, {}),
    ("still", "chess/stills/02-duel-knight.png", 0.08, 1.40, {}),
    ("still", "chess/stills/03c-spell-frost.png", 0.08, 1.30, {}),
    ("still", "chess/stills/05c-midwar-top.png", 0.08, 1.30, {}),
    ("still", "chess/stills/05-midwar-wide.png", 0.05, 2.20, {}),
    ("still", "chess/stills/06c-downfall-skull.png", 0.08, 0.90, {}),
    # Between the wars: "Between the wars, build a house that outlives you." Chronicles and My Legacy (Bacúch).
    ("vid", "chronicles/library-entrance.mp4", 2.0, 2.60, {}),
    ("vid", BACUCH_FILM, 4.5, 2.80, {}),
    ("vid", "chronicles/chronicles-atlas.mp4", 0.40, 1.60, {}),
    ("vid", "chronicles/library-book.mp4", 2.2, 1.80, {}),
    ("vid", BACUCH_FILM, 17.0, 1.70, {}),
    ("still", "mobile/pixel-7-33-match-in-play.png", 0.04, 1.69, {"contain": True, "card": "PLAY IN YOUR BROWSER  ·  DESKTOP & MOBILE"}),
    # Checkmate: the face-off, the kneel; the awakening; hard cut to silence.
    ("vid", nov("05-a5-checkmate-downfall-result"), 2.167, 1.20, {"hud": True}),
    ("vid", nov("05-a5-checkmate-downfall-result"), 3.333, 2.90, {"hud": True}),
    ("vid", nov("05-a5-checkmate-downfall-result"), 7.60, 2.50, {"hud": True}),
    ("vid", nov("05-a5-checkmate-downfall-result"), 10.417, 2.30, {"hud": True}),
    ("black", None, 0, 0.60, {}),
    # Title: "This time, I won't stay buried." Bell, slam, CROWNFALL.
    ("title", None, 0.02, 6.50, {}),
]

# Voice lines (file, start in the cut, gain).
VO = [("v01", 1.70, 1.0), ("v02", 10.95, 1.0), ("v04", 17.00, 1.0), ("v05", 20.75, 1.0),
      ("v06", 35.10, 1.0), ("v07", 57.40, 1.0), ("v08", 79.40, 1.0)]
MUSIC = os.path.join(GAME, "main game/public/audio/soundtrack/sanguis-et-terra.mp3")
SLAM = os.path.join(GAME, "main game/public/audio/soundtrack/le-roi-muet.mp3")
BELL = os.path.join(GAME, "web/src/assets/audio/gambit/check_toll.mp3")
MUSIC_IN = 23.30
GRADE = "eq=contrast=1.06:saturation=0.96:gamma=0.98,vignette=angle=PI/5"


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def frames(seconds):
    return int(round(seconds * FPS))


def prepare_still(index, path, opts):
    """Fit a still to 16:9 (cover, or contain on black), crop first if asked, and bake any card line in."""
    im = Image.open(os.path.join(CAP, path)).convert("RGB")
    if "crop" in opts:
        x, y, w, h = opts["crop"]
        im = im.crop((x, y, x + w, y + h))
    if opts.get("contain"):
        scale = min(W / im.width, H / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        bg = Image.new("RGB", (W, H), (8, 7, 6))
        bg.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        im = bg
    else:
        scale = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        left, top = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((left, top, left + W, top + H))
    if "card" in opts:
        im = looks.to_img(looks.card_line(np.asarray(im).astype(np.float32) / 255.0, "A", opts["card"]))
    out = os.path.join(OUT, "stills", f"{index:02d}.png")
    im.save(out)
    return out


def render_shot(index, shot):
    kind, src, a, dur, opts = shot
    n = frames(dur)
    out = os.path.join(OUT, "segs", f"{index:02d}.mp4")
    enc = ["-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", out]
    if kind == "black":
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}"] + enc)
    elif kind == "vid":
        path = src if os.path.isabs(src) else os.path.join(CAP, src)
        crop = ("crop=iw/1.42:ih/1.42:(iw-iw/1.42)*0.42:(ih-ih/1.42)*0.6," if opts.get("hud")
                else "crop=ih*0.78*16/9:ih*0.78:(iw-ih*0.78*16/9)/2:ih*0.02," if opts.get("subs") else "")
        vf = f"fps={FPS},{crop}scale={W}:{H}:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=2,{GRADE}"
        run(["ffmpeg", "-y", "-ss", f"{a:.3f}", "-i", path, "-vf", vf] + enc)
    else:
        if kind == "title":
            path = os.path.join(OUT, "stills", f"{index:02d}.png")
            looks.to_img(looks.title_card("A", None)).save(path)
            grade, fade = "", f",fade=t=in:st=0:d=0.6"
        else:
            path = prepare_still(index, src, opts)
            grade, fade = "," + GRADE, ""
        z = f"1+{a}*on/{n}" if a >= 0 else f"{1 - a}+{a}*on/{n}"
        vf = (f"scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d=1:s={W}x{H}:fps={FPS},setsar=1{grade}{fade}")
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", path, "-vf", vf] + enc)
    return out, n


def main():
    for sub in ("segs", "stills"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    segs, total, cuts = [], 0, []
    for i, shot in enumerate(EDL):
        path, n = render_shot(i, shot)
        cuts.append({"shot": i, "kind": shot[0], "source": shot[1], "start": round(total / FPS, 3), "frames": n})
        segs.append(path)
        total += n
        print(f"{i:02d} {shot[0]:5s} {total / FPS:7.2f}s  {shot[1] or ''}", flush=True)
    with open(os.path.join(OUT, "concat.txt"), "w") as f:
        f.writelines(f"file '{p}'\n" for p in segs)
    picture = os.path.join(OUT, "picture.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "concat.txt"), "-c", "copy", picture])
    length = total / FPS
    title_at = sum(frames(s[3]) for s in EDL[:-2]) / FPS  # the hard stop: start of the black before the title

    inputs = ["-i", picture, "-ss", f"{MUSIC_IN}", "-i", MUSIC, "-ss", "112.60", "-i", SLAM, "-i", BELL]
    for name, _, _ in VO:
        inputs += ["-i", os.path.join(ROOT, "audio", "vo-v5", f"{name}.mp3")]
    vo_labels = []
    graph = [
        f"[1:a]atrim=0:{title_at:.3f},afade=t=out:st={title_at - 0.04:.3f}:d=0.04,volume=0.80,aformat=sample_rates=48000:channel_layouts=stereo[music]",
        f"[2:a]atrim=0:7,afade=t=out:st=3.5:d=3.5,volume=0.85,adelay={int((title_at + 0.65) * 1000)}|{int((title_at + 0.65) * 1000)},aformat=sample_rates=48000:channel_layouts=stereo[slam]",
        f"[3:a]volume=0.9,adelay={int((title_at + 0.06) * 1000)}|{int((title_at + 0.06) * 1000)},aformat=sample_rates=48000:channel_layouts=stereo[bell]",
    ]
    for k, (name, at, gain) in enumerate(VO):
        ms = int(at * 1000)
        graph.append(f"[{4 + k}:a]volume={gain * 1.6},adelay={ms}|{ms},aformat=sample_rates=48000:channel_layouts=stereo[vo{k}]")
        vo_labels.append(f"[vo{k}]")
    graph.append(f"{''.join(vo_labels)}amix=inputs={len(VO)}:normalize=0,asplit=2[vo][key]")
    graph.append("[music][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[ducked]")
    graph.append(f"[ducked][slam][bell][vo]amix=inputs=4:normalize=0,apad,atrim=0:{length:.3f},aresample=48000[mix]")
    raw = os.path.join(OUT, "mix-raw.wav")
    run(["ffmpeg", "-y"] + inputs + ["-filter_complex", ";".join(graph), "-map", "[mix]", "-c:a", "pcm_s24le", raw])
    # Two steps to -16 LUFS: measure, then a fixed gain into a true-peak limiter at -1.5 dBTP.
    meter = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    measured = float(meter.rsplit("I:", 1)[1].split("LUFS")[0])
    mix = os.path.join(OUT, "mix.wav")
    run(["ffmpeg", "-y", "-i", raw, "-af", f"volume={-16 - measured:.2f}dB,alimiter=limit=0.82:attack=1:release=60:level=false",
         "-c:a", "pcm_s24le", mix])
    final = os.path.join(OUT, f"crownfall-rough-{os.environ.get('CUT', '02')}.mp4")
    run(["ffmpeg", "-y", "-i", picture, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20",
         "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
         "-t", f"{length:.3f}", final])
    with open(os.path.join(OUT, "cuts.json"), "w") as f:
        json.dump({"length": round(length, 3), "titleStop": round(title_at, 3), "cuts": cuts}, f, indent=1)
    print(final, f"{length:.2f}s")


if __name__ == "__main__":
    main()
