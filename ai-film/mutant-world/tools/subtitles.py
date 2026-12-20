"""English subtitles for part 1: one transparent PNG per line, an .srt, and the ffmpeg overlay chain.

The author, 19 December 2026: "And add English subtitle to our joined part 1". The film has two lines, both in Japanese,
spoken in take A. Times are where Whisper (medium) hears them in the final mix (audio/CUES.md), each held at least 1.5 s:
LUCY 聞こえたよ 9.28-10.20 s and GAKU まだ立つ気か 26.74-28.04 s.

Look (my choice, after Crownfall Runtime and the motion-graphics handbook): one line, white Inter SemiBold at 54 px for
1080p, a dark warm outline and a soft shadow, low centre, no box, no speaker names (each line is spoken by the one face
in its cut, and The D-Word's rule of naming speakers was for scenes with several people talking).

Part 2's take A2 (20 December) adds Gaku's 「今ので、一割だ。」 right after the join (90.083 s). Measured in A2's own
audio: the voice starts at A2 0.92 s (the first voiced energy, about 110 Hz; Whisper small and medium still hear 今 in
a clip cut from 0.85 s, lose it from 1.20 s) and ends at about 2.50 s (だ dies away; small 2.46, medium 2.50-2.70). On
the film WAV: small 今ので1割だ ending 92.54 s, medium ending 92.72 s. Held 90.90-92.90 s (film time).

Usage: subtitles.py OUTDIR [FIRST_INPUT] [--film]  -> OUTDIR/sub_1.png, sub_2.png, part1_en.srt, and prints the overlay
filter for an ffmpeg whose PNG inputs start at index FIRST_INPUT (default 1) and whose picture is labelled [sub_in].
--film: the film so far (part 1 + A2): all three lines, sub_1..sub_3.png and MW_film_en.srt.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
SIZE = 54
BASELINE = H - 92  # the bottom of the text sits this far down: clear of the lower edge on a phone
LINES = [  # (start, end, text): start a little before the voice, end at least 1.5 s later
    (9.20, 10.80, "I heard you."),
    (26.70, 28.30, "Still want to get up?"),
]
FILM_LINES = LINES + [  # part 2 from A2, on the film clock (A2 starts at 90.083)
    (90.90, 92.90, "That was ten percent."),
]


def draw(text):
    font = ImageFont.truetype(FONT, SIZE)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0, x1, y1 = ImageDraw.Draw(img).textbbox((0, 0), text, font=font)
    x = (W - (x1 - x0)) // 2 - x0
    y = BASELINE - y1
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((x + 2, y + 4), text, font=font, fill=(10, 6, 4, 170),
                                stroke_width=6, stroke_fill=(10, 6, 4, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    img = Image.alpha_composite(img, shadow)
    ImageDraw.Draw(img).text((x, y), text, font=font, fill=(255, 255, 255, 255),
                             stroke_width=3, stroke_fill=(28, 18, 14, 235))
    return img


def srt_time(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    film = "--film" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--film"]
    out = args[0]
    first = int(args[1]) if len(args) > 1 else 1
    lines = FILM_LINES if film else LINES
    os.makedirs(out, exist_ok=True)
    srt = []
    chain, last = [], "[sub_in]"
    for i, (a, b, text) in enumerate(lines, 1):
        draw(text).save(os.path.join(out, f"sub_{i}.png"))
        srt += [str(i), f"{srt_time(a)} --> {srt_time(b)}", text, ""]
        tag = f"[s{i}]" if i < len(lines) else "[subbed]"
        chain.append(f"{last}[{i}:v]overlay=0:0:enable='between(t,{a},{b})'{tag}".replace(f"[{i}:v]", f"[{first + i - 1}:v]"))
        last = tag
    with open(os.path.join(out, "MW_film_en.srt" if film else "part1_en.srt"), "w", encoding="utf-8") as f:
        f.write("\n".join(srt))
    print(json.dumps({"lines": lines, "filter": ";".join(chain)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
