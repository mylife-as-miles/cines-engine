#!/usr/bin/env python3
"""King of Kings, RUN:TIME cut: assemble the 90 s film from the two beats.

    python3 tools/make_cut.py --b1 out/takes/B1/B1_t1.mp4 --b2 out/takes/B2/B2_t1.mp4 \
        [--music out/music/music_edit.wav] [--out out/cut/crownfall_runtime.mp4]

The clock (design/CUT.md and tools/approval_sheet.py SHOTS):

    0:00.0 - 0:44.0   Beat 1, the war at night      take 0 - 44.0 s
    0:44.0 - 1:26.5   Beat 2, the fleet at dawn     take 0 - 42.5 s
    1:26.5 - 1:30.0   the title                     0.75 s of black, then the card

Hard cuts. Everything here is a free, local edit: nothing is generated.

Picture: each take is scaled with Lanczos to the delivery width and centre-cropped to 2.35:1
(1920x816 by default), then a fine, even grain is laid over the whole film. The subtitle
*Burn the sky!* sits low in the picture under the cry "Vael-bryna!" (film 1:21.8).

Sound: the song (tools/make_music.py: in at 0:00.7, stops dead at 1:16.0) over the takes' own
effects, which play under it; when the song stops the take comes up to full for the three
spoken lines and the banners. The mix is brought to -14 LUFS with the true peak held under
-1 dBTP. The numbers are a starting point: listen to the join at 1:16 and the lines before
sending anything.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FPS = 24
B1_S, B2_S, TITLE_S = 44.0, 42.5, 3.5          # seconds on screen; they sum to 90
SONG_STOP_B2 = 32.0                            # the song stops here on Beat 2's clock (film 1:16.0)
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


def subtitle_png(path, W, H):
    """The one subtitle, bone italics with a soft dark edge, on a transparent frame."""
    f_path = FONT_ITALIC if os.path.exists(FONT_ITALIC) else FONT
    f = ImageFont.truetype(f_path, round(H * 0.052))
    try:
        f.set_variation_by_axes([500])
    except Exception:
        pass
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    w = ImageDraw.Draw(img).textlength(SUB_TEXT, font=f)
    x, y = (W - w) / 2, H * 0.855
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((x, y), SUB_TEXT, font=f, fill=(0, 0, 0, 230))
    shadow = shadow.filter(ImageFilter.GaussianBlur(max(2, H * 0.006)))
    img = Image.alpha_composite(img, shadow)
    img = Image.alpha_composite(img, shadow)
    ImageDraw.Draw(img).text((x, y), SUB_TEXT, font=f, fill=BONE + (255,))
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
    ap.add_argument("--b1", required=True)
    ap.add_argument("--b2", required=True)
    ap.add_argument("--music", default=os.path.join(ROOT, "out", "music", "music_edit.wav"))
    ap.add_argument("--out", default=os.path.join(ROOT, "out", "cut", "crownfall_runtime.mp4"))
    ap.add_argument("--size", default="1920x816")
    ap.add_argument("--grain", type=int, default=5, help="0 turns the grain off")
    ap.add_argument("--fx-under", type=float, default=-9.0, help="dB, the takes' sound while the song plays")
    ap.add_argument("--fx-full", type=float, default=0.0, help="dB, Beat 2's sound after the song stops")
    ap.add_argument("--music-gain", type=float, default=0.0, help="dB")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--b1-start", type=float, default=0.0, help="seconds into the Beat 1 take")
    ap.add_argument("--b2-start", type=float, default=0.0, help="seconds into the Beat 2 take")
    ap.add_argument("--no-subtitle", action="store_true")
    ap.add_argument("--crf", type=int, default=17)
    a = ap.parse_args()

    W, H = (int(v) for v in a.size.split("x"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="cut_")
    title = os.path.join(tmp, "title.mp4")
    run([sys.executable, os.path.join(HERE, "make_title.py"), title, "--size", a.size,
         "--seconds", str(TITLE_S), "--black", "0.75"])
    sub = os.path.join(tmp, "sub.png")
    subtitle_png(sub, W, H)

    n1, n2 = round(B1_S * FPS), round(B2_S * FPS)
    fit = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
    fc = [
        f"[0:v]trim=start={a.b1_start},setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={n1},setpts=PTS-STARTPTS,{fit}[v1]",
        f"[1:v]trim=start={a.b2_start},setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={n2},setpts=PTS-STARTPTS,{fit}[v2]",
        f"[2:v]fps={FPS},setsar=1[v3]",
        "[v1][v2][v3]concat=n=3:v=1:a=0[vc]",
    ]
    last = "vc"
    if a.grain > 0:
        fc.append(f"[{last}]noise=alls={a.grain}:allf=t+u[vg]"); last = "vg"
    if not a.no_subtitle:
        fc.append(f"[{last}][4:v]overlay=0:0:enable='between(t,{SUB_IN},{SUB_OUT})'[vs]"); last = "vs"
    fc.append(f"[{last}]format=yuv420p[vout]")

    # Sound. Short fades at every edge so a hard picture cut never clicks.
    under, full = 10 ** (a.fx_under / 20), 10 ** (a.fx_full / 20)
    up0, up1 = SONG_STOP_B2 - 0.35, SONG_STOP_B2      # Beat 2's sound rises into the silence the song leaves
    mixes = []
    if has_audio(a.b1):
        fc.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={a.b1_start},asetpts=PTS-STARTPTS,"
                  f"atrim=0:{B1_S},volume={under:.4f},afade=t=in:d=0.25,afade=t=out:st={B1_S - 0.04}:d=0.04[a1]")
        mixes.append("[a1]")
    if has_audio(a.b2):
        vol = (f"if(lt(t,{up0}),{under:.4f},if(lt(t,{up1}),{under:.4f}+({full:.4f}-{under:.4f})*(t-{up0})/{up1 - up0},{full:.4f}))")
        fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={a.b2_start},asetpts=PTS-STARTPTS,"
                  f"atrim=0:{B2_S},volume='{vol}':eval=frame,afade=t=in:d=0.04,afade=t=out:st={B2_S - 0.25}:d=0.25,"
                  f"adelay={int(B1_S * 1000)}:all=1[a2]")
        mixes.append("[a2]")
    fc.append(f"[3:a]aresample=48000,aformat=channel_layouts=stereo,volume={10 ** (a.music_gain / 20):.4f}[m]")
    mixes.append("[m]")
    fc.append(f"{''.join(mixes)}amix=inputs={len(mixes)}:normalize=0:duration=longest,apad=whole_dur=90,atrim=0:90[amix]")

    mix = os.path.join(tmp, "mix.wav")
    silent = os.path.join(tmp, "picture.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", a.b1, "-i", a.b2, "-i", title, "-i", a.music, "-loop", "1", "-i", sub,
           "-filter_complex", ";".join(fc),
           "-map", "[vout]", "-t", "90", "-r", str(FPS), "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-an", silent,
           "-map", "[amix]", "-t", "90", "-c:a", "pcm_s24le", mix]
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
    p = probe(a.out)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    print(f"{a.out}: {v['width']}x{v['height']}, {v['nb_frames']} frames, {float(p['format']['duration']):.3f} s")
    print(f"sound: mix {i:.1f} LUFS / {tp:.1f} dBTP -> delivered {i2:.1f} LUFS / {tp2:.1f} dBTP "
          f"(takes {a.fx_under:+.0f} dB under the song, {a.fx_full:+.0f} dB after it stops)")


if __name__ == "__main__":
    main()
