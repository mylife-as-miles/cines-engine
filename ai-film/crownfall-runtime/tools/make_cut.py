#!/usr/bin/env python3
"""King of Kings, RUN:TIME cut: assemble the film from the six generations (90 s as planned; 83.25 s as cut in v5).

    python3 tools/make_cut.py --g1 G1.mp4 --g2 G2.mp4 --g3 G3.mp4 --g4 G4.mp4 --g5 G5.mp4 --g6 G6.mp4 \
        [--start g6b=6.04] [--music out/music/music_edit.wav] [--out out/cut/crownfall_runtime.mp4]

The clock (design/CUT.md and tools/approval_sheet.py SHOTS), as seven pieces and the title:

    piece  film               from                         take seconds
    g1     0:00.0 - 0:05.0    G1, Cael alone               0 - 5
    g2     0:05.0 - 0:11.0    G2, the war from above       0 - 6
    g3     0:11.0 - 0:15.0    G3, into the war             0 - 4 (of 5)
    g4     0:15.0 - 0:44.0    G4, the rest of Beat 1       0 - 29 (of 30)
    g6a    0:44.0 - 0:50.0    G6, they turn                0 - 6
    g5     0:50.0 - 1:00.0    G5, the ruin, then the world 0 - 10
    g6b    1:00.0 - 1:26.5    G6, the ward to the banners  6 - 32.5 (of 35)
           1:26.5 - 1:30.0    the title                    0.75 s of black, then the card

Hard cuts. Everything here is a free, local edit: nothing is generated. A model's own cut can
land a frame or two off the written time; --start piece=seconds moves where a piece begins
in its take (look at the frames either side of the G6 splice before sending anything).

Picture: each take is scaled with Lanczos to the delivery width and centre-cropped to 2.35:1
(1920x816 by default), then a fine, even grain is laid over the whole film. The subtitle
*Burn the sky!* sits low in the picture under the cry "Vael-bryna!" (film 1:21.8).

Sound: the song (tools/make_music.py: in at 0:00.7, stops dead at 1:16.0) over the takes' own
effects, which play under it; when the song stops the take comes up to full for the three
spoken lines and the banners. The mix is brought to -14 LUFS with the true peak held under
-1 dBTP. The numbers are a starting point: listen to the join at 1:16 and the lines before
sending anything.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FPS = 24
TITLE_S = 3.5
# (piece, which take, seconds into the take, seconds on screen); with the title they sum to 90
PIECES = [("g1", "g1", 0.0, 5.0), ("g2", "g2", 0.0, 6.0), ("g3", "g3", 0.0, 4.0), ("g4", "g4", 0.0, 29.0),
          ("g6a", "g6", 0.0, 6.0), ("g5", "g5", 0.0, 10.0), ("g6b", "g6", 6.0, 26.5)]
FILM_S = sum(p[3] for p in PIECES)             # 86.5: where the title begins
SONG_STOP = 76.0                               # the song stops dead here (film 1:16.0; G6 at 22.0 s)
SUB_TEXT, SUB_IN, SUB_OUT = "Burn the sky!", 81.8, 83.9
BONE = (217, 210, 194)
FONT = os.path.join(ROOT, "out", "fonts", "CormorantGaramond-wght.ttf")
FONT_ITALIC = os.path.join(ROOT, "out", "fonts", "CormorantGaramond-Italic-wght.ttf")


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,width,height,nb_frames,r_frame_rate:format=duration",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def has_audio(path):
    return any(s["codec_type"] == "audio" for s in probe(path)["streams"])


def subtitle_png(path, W, H, rgb=None):
    """The one subtitle, italics with a soft dark edge (bone, or rgb), on a transparent frame."""
    f_path = FONT_ITALIC if os.path.exists(FONT_ITALIC) else FONT
    f = ImageFont.truetype(f_path, round(H * 0.064))
    try:
        f.set_variation_by_axes([500])
    except Exception:
        pass
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w = ImageDraw.Draw(img).textlength(SUB_TEXT, font=f)
    x, y = (W - w) / 2, H * 0.845
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((x, y), SUB_TEXT, font=f, fill=(0, 0, 0, 230))
    shadow = shadow.filter(ImageFilter.GaussianBlur(max(2, H * 0.006)))
    img = Image.alpha_composite(img, shadow)
    img = Image.alpha_composite(img, shadow)
    ImageDraw.Draw(img).text((x, y), SUB_TEXT, font=f, fill=tuple(rgb or BONE) + (255,))
    img.save(path)


def loudness(path):
    """Integrated loudness (LUFS) and true peak (dBTP) of an audio file."""
    err = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-filter_complex", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = err[err.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
    return i, tp


def main():
    ap = argparse.ArgumentParser()
    for g in ("g1", "g2", "g3", "g4", "g5", "g6"):
        ap.add_argument(f"--{g}", required=True, help=f"the take of {g.upper()}")
    ap.add_argument("--tx", help="an added take (v12: the fleet coming down), used as take 'tx' in --pieces")
    ap.add_argument("--start", action="append", default=[], metavar="PIECE=SECONDS",
                    help="where a piece begins in its take, e.g. g6b=6.04 (pieces: " +
                         ", ".join(p[0] for p in PIECES) + ")")
    ap.add_argument("--pieces", metavar="NAME=TAKE:START:SECONDS,...",
                    help="replace the whole piece list, e.g. to split a take at its own cuts; with the title "
                         "the seconds must sum to --total")
    ap.add_argument("--title-seconds", type=float, default=TITLE_S, help="the title, black included")
    ap.add_argument("--title-black", type=float, default=0.75, help="black before the title card")
    ap.add_argument("--tail", type=float, default=0.0,
                    help="seconds of the last take's own sound to let run on under the black and the title")
    ap.add_argument("--sub", metavar="IN:OUT", help=f"film seconds of the subtitle (default {SUB_IN}:{SUB_OUT})")
    ap.add_argument("--music", default=os.path.join(ROOT, "out", "music", "music_edit.wav"))
    ap.add_argument("--total", type=float, default=90.0, help="the film's length in seconds, title included")
    ap.add_argument("--song-stop", type=float, default=SONG_STOP,
                    help=f"film seconds at which the song stops and the takes come up (default {SONG_STOP})")
    ap.add_argument("--out", default=os.path.join(ROOT, "out", "cut", "crownfall_runtime.mp4"))
    ap.add_argument("--size", default="1920x816")
    ap.add_argument("--grain", type=int, default=5, help="0 turns the grain off")
    ap.add_argument("--fx-under", type=float, default=-9.0, help="dB, the takes' sound while the song plays")
    ap.add_argument("--fx-full", type=float, default=0.0, help="dB, the takes' sound after the song stops")
    ap.add_argument("--music-gain", type=float, default=0.0, help="dB")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--no-subtitle", action="store_true")
    ap.add_argument("--sub-rgb", help="subtitle colour as R,G,B (default bone); v11: 245,205,66, yellow")
    ap.add_argument("--crf", type=int, default=17)
    a = ap.parse_args()

    pieces = PIECES
    if a.pieces:
        pieces = []
        def val(v):                                    # "145f" is frames; anything else is seconds
            return int(v[:-1]) / FPS if v.endswith("f") else float(v)
        for item in a.pieces.split(","):
            name, rest = item.split("=")
            take, st, secs = rest.split(":")
            assert take in ("g1", "g2", "g3", "g4", "g5", "g6", "tx"), f"no take called {take}"
            assert take != "tx" or a.tx, "piece uses take tx but --tx was not given"
            pieces.append((name, take, val(st), val(secs)))
    film_s = sum(p[3] for p in pieces)
    assert abs(film_s + a.title_seconds - a.total) < 1e-6, \
        f"the pieces run {film_s:.4f} s; with the {a.title_seconds} s title they must make {a.total}"
    for p in pieces:                                   # every piece a whole number of frames
        assert abs(p[3] * FPS - round(p[3] * FPS)) < 1e-6, f"{p[0]}: {p[3]} s is not a whole number of frames"
    sub_in, sub_out = (float(v) for v in a.sub.split(":")) if a.sub else (SUB_IN, SUB_OUT)
    starts = {p[0]: p[2] for p in pieces}
    for item in a.start:
        k, v = item.split("=")
        assert k in starts, f"no piece called {k}"
        starts[k] = float(v)
    W, H = (int(v) for v in a.size.split("x"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="cut_")
    title = os.path.join(tmp, "title.mp4")
    run([sys.executable, os.path.join(HERE, "make_title.py"), title, "--size", a.size,
         "--seconds", str(a.title_seconds), "--black", str(a.title_black)])
    sub = os.path.join(tmp, "sub.png")
    subtitle_png(sub, W, H, [int(v) for v in a.sub_rgb.split(",")] if a.sub_rgb else None)

    # One input per piece (G6 is read twice), then the title, the song and the subtitle.
    inputs, fc, vlabels, alabels = [], [], [], []
    tail = 0.0
    fit = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
    for i, (name, take, _, secs) in enumerate(pieces):
        path, n = getattr(a, take), round(secs * FPS)
        f0 = round(starts[name] * FPS)                 # the take's frame the piece begins on
        st, vst = f0 / FPS, max(0.0, (f0 - 0.5) / FPS)
        dur = float(probe(path)["format"]["duration"])
        assert dur + 0.05 >= st + secs, f"{name}: {path} is {dur:.2f} s; the piece needs {st} to {st + secs} s"
        inputs += ["-i", path]
        fc.append(f"[{i}:v]trim=start={vst:.5f},setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={n},"
                  f"setpts=PTS-STARTPTS,{fit}[v{i}]")
        if i == len(pieces) - 1 and a.tail > 0:        # the last take's sound runs on under the title
            secs = secs + min(a.tail, max(0.0, dur - st - secs))
            tail = secs - pieces[i][3]
        vlabels.append(f"[v{i}]")
        # Sound: a 30 ms fade at each edge so a hard picture cut never clicks; silence if the take has none.
        if has_audio(path):
            fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={st},asetpts=PTS-STARTPTS,"
                      f"atrim=0:{secs},afade=t=in:d=0.03,afade=t=out:st={secs - 0.03}:d=0.03,"
                      f"apad=whole_dur={secs},atrim=0:{secs}[a{i}]")
        else:
            fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{secs}[a{i}]")
        alabels.append(f"[a{i}]")
    n = len(pieces)
    ti, mi, si = n, n + 1, n + 2
    fc.append(f"[{ti}:v]fps={FPS},setsar=1[vt]")
    fc.append(f"{''.join(vlabels)}[vt]concat=n={n + 1}:v=1:a=0[vc]")
    last = "vc"
    if a.grain > 0:
        fc.append(f"[{last}]noise=alls={a.grain}:allf=t+u[vg]"); last = "vg"
    if not a.no_subtitle:
        fc.append(f"[{last}][{si}:v]overlay=0:0:enable='between(t,{sub_in},{sub_out})'[vs]"); last = "vs"
    fc.append(f"[{last}]format=yuv420p[vout]")

    # The takes' sound on the film's clock: under the song, rising into the silence it leaves at 1:16.
    under, full = 10 ** (a.fx_under / 20), 10 ** (a.fx_full / 20)
    up0, up1 = a.song_stop - 0.35, a.song_stop
    vol = (f"if(lt(t,{up0}),{under:.4f},if(lt(t,{up1}),{under:.4f}+({full:.4f}-{under:.4f})*(t-{up0})/{up1 - up0},{full:.4f}))")
    fc.append(f"{''.join(alabels)}concat=n={n}:v=0:a=1,volume='{vol}':eval=frame,"
              f"afade=t=in:d=0.25,afade=t=out:st={film_s + tail - 0.3:.4f}:d=0.3[fx]")
    fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,volume={10 ** (a.music_gain / 20):.4f}[m]")
    fc.append(f"[fx][m]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={a.total},atrim=0:{a.total}[amix]")

    mix = os.path.join(tmp, "mix.wav")
    silent = os.path.join(tmp, "picture.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-i", title, "-i", a.music, "-loop", "1", "-i", sub,
           "-filter_complex", ";".join(fc),
           "-map", "[vout]", "-t", str(a.total), "-r", str(FPS), "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-an", silent,
           "-map", "[amix]", "-t", str(a.total), "-c:a", "pcm_s24le", mix]
    run(cmd)

    i, tp = loudness(mix)
    gain = a.lufs - i
    chain = f"volume={gain:.2f}dB"
    if tp + gain > -1.0:                                  # hold the true peak under -1 dBTP
        chain += ",alimiter=limit=0.84:attack=2:release=60:level=disabled,aresample=48000"
    final = os.path.join(tmp, "final.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-af", chain, "-c:a", "pcm_s24le", final])
    i2, tp2 = loudness(final)
    run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", final, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", a.out])
    shutil.rmtree(tmp, ignore_errors=True)               # about 150 MB of intermediates per render
    p = probe(a.out)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    print(f"{a.out}: {v['width']}x{v['height']}, {v['nb_frames']} frames, {float(p['format']['duration']):.3f} s")
    print(f"sound: mix {i:.1f} LUFS / {tp:.1f} dBTP -> delivered {i2:.1f} LUFS / {tp2:.1f} dBTP "
          f"(takes {a.fx_under:+.0f} dB under the song, {a.fx_full:+.0f} dB after it stops)")


if __name__ == "__main__":
    main()
