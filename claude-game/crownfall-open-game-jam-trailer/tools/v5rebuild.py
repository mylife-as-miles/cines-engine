#!/usr/bin/env python3
"""The delivered v5 trailer (2:10.38, 18 Nov 2026), rebuilt without Meta Quest.

    python3 tools/v5rebuild.py        # writes out/v5/crownfall-trailer-v5-browser.mp4

v5's timeline is kept frame for frame (Crownfall repo, branch ccr-f35f8eef-j0bu6t, films/crownfall-meta-vr-2026/
src/edl.mjs, d1dd03fb), with its narration, music and sound effects at their original times and gains. Changes:
- Q01-Q03 (the Prologue on Quest's in-world screen, Quest Home, the tracked hand) are replaced: Q01 by the Prologue
  film itself, in sync with its own lines; Q02-Q03 by chess footage. The Quest UI tones are dropped.
- L11-L1Z (the Quest table-top village) is replaced by Elderbloom's Overview, which fades out the same way.
- The end card says PLAY FREE IN YOUR BROWSER instead of META QUEST · WEBXR · HAND-TRACKED.
- v5's Blender shots were never kept and Blender is not installed here, so each is replaced by the game's own film
  at the moment its narration speaks the same line (the Crown shattering, the King's Gambit, the four powers), or
  by a chess still for the lone King, and black for the embers behind the title.
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import looks  # noqa: E402
import roughcut as rc  # noqa: E402

OUT = os.path.join(ROOT, "out", "v5")
rc.OUT = OUT
FPS, W, H = 24, 1920, 1080
GAME = "/home/user/crownfall"
CG = "/home/user/cines-engine/claude-game"
FILM = os.path.join(ROOT, "out", "footage", "films")
PROLOGUE, OPENING, EALDHOLT = (os.path.join(FILM, f"crownfall-{n}.mp4") for n in ("prologue", "opening", "ealdholt-opening"))
nov = rc.nov

# (kind, source, in, frames, options). Frame counts are v5's own (SHOT_LIST.md), so every sound lands where it did.
EDL = [
    ("vid", PROLOGUE, 1.40, 144, {"subs": True, "card": "YEAR 33 · ASH & AETHER INTERREGNUM", "card_at": (22, 142), "fadein": 0.8}),  # Y01
    ("vid", OPENING, 23.70, 84 + 96, {"subs": True}),  # B01+B02: up to the Crown shattering, on its own line
    ("vid", OPENING, 139.85, 120 + 84, {"subs": True}),  # B03+B04: the King's Gambit, on its own lines
    ("vid", PROLOGUE, 182.00, 192, {"subs": True}),  # Q01 -> the Prologue on desktop, in sync with L24/L25
    ("vid", "chess/moves/move-orbit-low.mp4", 0.0, 36, {}),  # Q02/Q03 -> chess
    ("still", "chess/stills-look/03b-spell-burning.png", 0.06, 44, {}),
    ("vid", "chess/test-clip.mp4", 0.0, 46, {}),
    ("still", "chess/stills-look/01c-master-eclipse.png", 0.06, 44, {}),
    ("vid", nov("02-a2-pawn-duel"), 0.75, 75, {"hud": True, "card": "EVERY MOVE DEMANDS A PRICE", "card_at": (4, 61)}),  # A02
    ("vid", nov("01-a1-opening-position-wide"), 0.0, 120, {"hud": True}),  # A01
    ("vid", nov("02b-a2-second-pawn-duel"), 0.0, 99, {"hud": True}),  # A2B
    ("vid", nov("03-a3-bishop-spell"), 0.0, 151, {"hud": True}),  # A03
    ("vid", nov("04-a4-queen-summon"), 0.0, 22, {"hud": True}),  # A4A
    ("vid", nov("04-a4-queen-summon"), 2.25, 35, {"hud": True}),  # A4W
    ("vid", nov("06-a6-violet-night-wide"), 0.0, 132, {"hud": True}),  # A06
    ("vid", nov("05-a5-checkmate-downfall-result"), 88 / 24, 69, {"hud": True}),  # A5D
    ("vid", nov("05-a5-checkmate-downfall-result"), 332 / 24, 49, {"hud": True}),  # A5W
    ("vid", nov("05-a5-checkmate-downfall-result"), 416 / 24, 39, {"hud": True}),  # A5R
    ("vid", nov("07-b1-overview"), 6.5, 115, {"legacy": True, "fadeout": 0.4}),  # L11/L1Z -> Elderbloom Overview
    ("vid", EALDHOLT, 4.60, 86, {"speed": 0.8, "fadein": 0.35}),  # E02
    ("vid", nov("08-b1-churchyard"), 3.0, 120, {"legacy": True}),  # L08
    ("vid", nov("10-b2-people-follow-a-villager"), 3.5, 168, {"legacy": True}),  # L10
    ("vid", nov("07-b1-overview"), 1.0, 120, {"legacy": True}),  # L07
    ("vid", nov("09-b1-village-pond"), 2.0, 120, {"legacy": True}),  # L09
    ("vid", EALDHOLT, 17.20, 227, {"speed": 0.8}),  # E03
    ("vid", OPENING, 38.12, 180, {"subs": True}),  # W04 -> the four powers, on their own lines
    ("still", "chess/stills/08c-hero-solforiz-king.png", 0.07, 84, {"card": "THE KING CANNOT BE CAPTURED"}),  # M06
    ("black", None, 0, 95, {}),  # T01: the last line in the dark
    ("title", None, 0.02, 133, {}),  # T01: bell, boom, CROWNFALL
]

V = os.path.join(CG, "crownfall-intro", "narration", "final")
P = os.path.join(CG, "crownfall-prologue", "narration", "final")
SI = os.path.join(CG, "crownfall-intro", "audio", "sfx_sa")
SP = os.path.join(CG, "crownfall-prologue", "audio", "sfx_sa")
MUS = os.path.join(GAME, "main game", "public", "audio", "soundtrack")
GB = os.path.join(GAME, "web", "src", "assets", "audio", "gambit")


def tc(m, s, f):
    return m * 60 + s + f / 24


# (file, at, gain, from, dur, fadein, fadeout, bus). v5's sound events, Quest tones removed.
AUDIO = [
    (f"{MUS}/le-roi-muet.mp3", 0.0, 0.55, 0.5, 70.042, 1.5, 2.6, "music"),
    (f"{SP}/P01_bell.wav", tc(0, 0, 4), 0.36, 0, None, 0, 0, "sfx"),
    (f"{P}/C00.mp3", tc(0, 1, 5), 1, 0, None, 0, 0, "vox"),
    (f"{V}/L05.mp3", tc(0, 9, 22), 1, 0, None, 0, 0, "vox"),
    (f"{SI}/E09_shatter.wav", tc(0, 11, 6), 0.55, 0, None, 0, 0, "sfx"),
    (f"{V}/L30.mp3", tc(0, 15, 5), 1, 0, None, 0, 0, "vox"),
    (f"{V}/L31.mp3", tc(0, 18, 7), 1, 0, None, 0, 0, "vox"),
    (f"{SI}/E17_strike.wav", tc(0, 22, 0), 0.55, 0, None, 0, 0, "sfx"),
    (f"{P}/L24.mp3", tc(0, 22, 13), 1, 0, None, 0, 0, "vox"),
    (f"{P}/L25.mp3", tc(0, 26, 12), 1, 0, None, 0, 0, "vox"),
    (f"{SI}/E17_strike.wav", tc(0, 37, 15), 0.5, 0, None, 0, 0, "sfx"),
    (f"{SI}/E13_blade.wav", tc(0, 39, 1), 0.55, 0, None, 0, 0, "sfx"),
    (f"{SI}/E17_strike.wav", tc(0, 46, 19), 0.5, 0, None, 0, 0, "sfx"),
    (f"{SI}/E13_blade.wav", tc(0, 48, 2), 0.5, 0, None, 0, 0, "sfx"),
    (f"{SI}/E10_shards.wav", tc(0, 49, 15), 0.45, 0, None, 0, 0, "sfx"),
    (f"{V}/L37.mp3", tc(0, 49, 18), 1, 0, None, 0, 0, "vox"),
    (f"{GB}/rite_wyvern_wingbeat_1.mp3", tc(0, 55, 15), 0.7, 0, None, 0, 0, "sfx"),
    (f"{GB}/rite_wyvern_screech_1.mp3", tc(0, 55, 20), 0.65, 0, None, 0, 0, "sfx"),
    (f"{GB}/rite_wyvern_strike_1.mp3", tc(0, 56, 8), 0.7, 0, None, 0, 0, "sfx"),
    (f"{GB}/rite_wyvern_wingbeat_2.mp3", tc(0, 56, 15), 0.65, 0, None, 0, 0, "sfx"),
    (f"{GB}/rite_wyvern_screech_2.mp3", tc(0, 57, 1), 0.55, 0, None, 0, 0, "sfx"),
    (f"{V}/L38.mp3", tc(1, 0, 14), 1, 0, None, 0, 0, "vox"),
    (f"{P}/A03.mp3", tc(1, 4, 0), 1, 0, None, 0, 0, "vox"),
    (f"{SI}/E28_fall.wav", tc(1, 6, 11), 0.55, 0, None, 0, 0, "sfx"),
    (f"{SI}/E14_wind.wav", tc(1, 9, 15), 0.35, 0, 7.0, 1.0, 2.0, "sfx"),
    (f"{MUS}/la-felure-demure.mp3", tc(1, 10, 13), 0.6, 114.707, 50.333, 2.5, 0.08, "music"),
    (f"{V}/L44.mp3", tc(1, 10, 15), 1, 0, None, 0, 0, "vox"),
    (f"{V}/L46.mp3", tc(1, 13, 6), 1, 0, None, 0, 0, "vox"),
    (f"{SI}/E04_whoosh_up.wav", tc(1, 14, 6), 0.4, 0, None, 0, 0, "sfx"),
    (f"{V}/L47.mp3", tc(1, 41, 22), 1, 0, None, 0, 0, "vox"),
    (f"{V}/L08.mp3", tc(1, 50, 3), 1, 0, None, 0, 0, "vox"),
    (f"{V}/L09.mp3", tc(1, 56, 7), 1, 0, None, 0, 0, "vox"),
    (f"{SI}/E14_wind.wav", tc(2, 0, 22), 0.03, 0, 9.4, 0.5, 1.5, "sfx"),
    (f"{V}/L48.mp3", tc(2, 1, 5), 1, 0, None, 0, 0, "vox"),
    (f"{SP}/P01_bell.wav", tc(2, 4, 10), 0.95, 0, 5.6, 0, 2.0, "sfx"),
    (f"{SI}/E33_title_boom.wav", tc(2, 4, 19), 0.75, 0, 5.5, 0, 2.5, "sfx"),
]


def card_overlay(text):
    path = os.path.join(OUT, "stills", f"card-{abs(hash(text)) % 10000}.png")
    looks.to_img(looks.card_line(np.zeros((H, W, 3), np.float32), "A", text)).save(path)
    return path


def render(i, shot):
    kind, src, a, n, opts = shot
    out = os.path.join(OUT, "segs", f"{i:02d}.mp4")
    enc = ["-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", out]
    if kind != "vid":
        dur = n / FPS
        rc.render_shot(i, (kind, src, a, dur, opts))
        return out
    path = src if os.path.isabs(src) else os.path.join(rc.CAP, src)
    crop = ("crop=iw/1.42:ih/1.42:(iw-iw/1.42)*0.42:(ih-ih/1.42)*0.6," if opts.get("hud")
            else "crop=iw/1.36:ih/1.36:(iw-iw/1.36)*0.5:(ih-ih/1.36)*0.35," if opts.get("legacy")
            else "crop=ih*0.78*16/9:ih*0.78:(iw-ih*0.78*16/9)/2:ih*0.02," if opts.get("subs") else "")
    speed = f"setpts=PTS/{opts['speed']}," if "speed" in opts else ""
    fades = ""
    if "fadein" in opts:
        fades += f",fade=t=in:st=0:d={opts['fadein']}"
    if "fadeout" in opts:
        fades += f",fade=t=out:st={n / FPS - opts['fadeout']:.3f}:d={opts['fadeout']}"
    vf = f"{speed}fps={FPS},{crop}scale={W}:{H}:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=3,{rc.GRADE}{fades}"
    cmd = ["ffmpeg", "-y", "-ss", f"{a:.3f}", "-i", path]
    if "card" in opts:
        f0, f1 = opts["card_at"]
        cmd += ["-loop", "1", "-i", card_overlay(opts["card"])]
        t0, t1 = f0 / FPS, f1 / FPS
        graph = (f"[0:v]{vf}[v];[1:v]format=rgba,fade=t=in:st={t0}:d=0.4:alpha=1,fade=t=out:st={t1 - 0.4}:d=0.4:alpha=1,"
                 f"colorchannelmixer=aa=1[c];[v][c]blend=all_mode=screen:shortest=1[o]")
        # Screen-blend the gold line over the picture; the alpha fade is applied by darkening the card itself.
        graph = (f"[0:v]{vf}[v];[1:v]fps={FPS},fade=t=in:st={t0}:d=0.4,fade=t=out:st={t1 - 0.4:.3f}:d=0.4,"
                 f"trim=end_frame={n + 2},setpts=PTS-STARTPTS,format=yuv420p[c];[v]format=yuv420p[v2];"
                 f"[v2][c]blend=all_mode=screen:shortest=1[o]")
        cmd += ["-filter_complex", graph, "-map", "[o]"]
    else:
        cmd += ["-vf", vf]
    rc.run(cmd + enc)
    return out


def main():
    for sub in ("segs", "stills"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    segs, total = [], 0
    for i, shot in enumerate(EDL):
        segs.append(render(i, shot))
        total += shot[3]
        print(f"{i:02d} {total / FPS:7.3f}s {os.path.basename(str(shot[1]))}", flush=True)
    assert total == 3129, total
    with open(os.path.join(OUT, "concat.txt"), "w") as f:
        f.writelines(f"file '{p}'\n" for p in segs)
    picture = os.path.join(OUT, "picture.mp4")
    rc.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "concat.txt"), "-c", "copy", picture])
    length = total / FPS
    inputs, graph, buses = [], [], {"music": [], "vox": [], "sfx": []}
    for k, (f, at, gain, frm, dur, fi, fo, bus) in enumerate(AUDIO):
        assert os.path.exists(f), f
        inputs += ["-ss", f"{frm}", "-i", f]
        chain = [f"aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"]
        if dur:
            chain.append(f"atrim=0:{dur}")
        if fi:
            chain.append(f"afade=t=in:st=0:d={fi}")
        if fo and dur:
            chain.append(f"afade=t=out:st={dur - fo:.3f}:d={fo}")
        ms = int(round(at * 1000))
        chain += [f"volume={gain}", f"adelay={ms}|{ms}"]
        graph.append(f"[{k}:a]{','.join(chain)}[a{k}]")
        buses[bus].append(f"[a{k}]")
    for b, labels in buses.items():
        graph.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0[{b}]")
    graph.append("[vox]asplit=2[vox1][key]")
    graph.append("[music][key]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=400[ducked]")
    graph.append(f"[ducked][vox1][sfx]amix=inputs=3:normalize=0,apad,atrim=0:{length:.3f}[mix]")
    raw = os.path.join(OUT, "mix-raw.wav")
    rc.run(["ffmpeg", "-y"] + inputs + ["-filter_complex", ";".join(graph), "-map", "[mix]", "-c:a", "pcm_s24le", raw])
    meter = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    measured = float(meter.rsplit("I:", 1)[1].split("LUFS")[0])
    mix = os.path.join(OUT, "mix.wav")
    rc.run(["ffmpeg", "-y", "-i", raw, "-af", f"volume={-16 - measured:.2f}dB,alimiter=limit=0.82:attack=1:release=60:level=false",
            "-c:a", "pcm_s24le", mix])
    final = os.path.join(OUT, "crownfall-trailer-v5-browser.mp4")
    rc.run(["ffmpeg", "-y", "-i", picture, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "21",
            "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
            "-t", f"{length:.3f}", final])
    print(final, f"{length:.3f}s")


if __name__ == "__main__":
    main()
