#!/usr/bin/env python3
"""Frame-locked pencil edit and decoded delivery checks. See references/animatics.md."""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess as sp
import tempfile
import wave

from PIL import Image, ImageOps
from storyboard import read_plan, require


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def schedule(film, sequences, timing):
    shots = {s["id"]: s for s in film["shots"]}
    plan = [p for seq in sequences for p in seq["panels"]]
    require(len(plan) == len(timing), "Missing or extra panel intervals")
    result = []
    cursor = 0
    for p, r in zip(plan, timing):
        key, s = p["key"], shots[p["shot"]]
        a, b = int(r["in_frame"]), int(r["out_frame_exclusive"])
        require((r["shot"], r["panel"]) == (s["id"], key), f"Expected panel {key}")
        require(s["in"] <= a == cursor < b <= s["out"], f"Bad interval at {key}")
        for field in ("lens", "camera"):
            require(field not in r or r[field] == s.get(field, ""), f"{field} drift at {key}")
        result.append((key, a, b, s.get("kind", "drawing")))
        cursor = b
    require(cursor == film["frames"], "Incomplete timeline")
    return result


def stamp(ms):
    minutes, rest = divmod(ms, 60000)
    return f"{minutes//60:02}:{minutes%60:02}:{rest//1000:02},{rest%1000:03}"


def subtitles(film, cues):
    script = [(s, name, line) for s in film["shots"] for name, line in s["dialogue"]]
    require(len(script) == len(cues), "Supply one cue per spoken line")
    result = []
    for i, ((s, speaker, line), row) in enumerate(zip(script, cues)):
        require(int(row["Shot"]) == int(s["id"]) and
                (speaker, line) == (row["Speaker"], row["Line"]), f"Changed cue {i+1}")
        a, b = float(row["In"]), float(row["Out"])
        require(s["in"]/film["fps"] <= a < b <= s["out"]/film["fps"],
                f"Cue {i+1} outside shot {s['id']}")
        if i+1 < len(cues):
            b = min(b, float(cues[i+1]["In"]))
        start, end = round(a*1000), round(b*1000)
        require(start < end, f"Indistinguishable starts at cue {i+1}")
        result.append(f"{i+1}\n{stamp(start)} --> {stamp(end)}\n{line}\n\n")
    return "".join(result)


def ff(*args):
    return sp.check_output(["ffmpeg", "-nostdin", "-v", "error", "-xerror", *args])


def audit(path, film, captions, size, quiet):
    meta = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams",
                                       "-of", "json", path]))["streams"]
    v = next(s for s in meta if s["codec_type"] == "video")
    fps, total = film["fps"], film["frames"]
    require([v["width"], v["height"]] == size and v["avg_frame_rate"] == f"{fps}/1",
            "Wrong canvas or rate")
    num, den = map(int, v["time_base"].split("/"))
    pts = sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                           "-show_entries", "packet=pts", "-of", "default=nk=1:nw=1", path])
    times = sorted(map(int, pts.split()))
    require(len(times) == total and all(t*num*fps == i*den for i, t in enumerate(times)),
            "Dropped, repeated or shifted video timestamps")
    a = next(s for s in meta if s["codec_type"] == "audio")
    require(a["channels"] == 2 and int(a["sample_rate"]) == 48000 and
            float(a["start_time"]) == 0 and abs(float(a["duration"])-total/fps) < .000022,
            "Expected a full-length 48 kHz stereo mix")
    pcm = ff("-i", path, "-map", "0:a:0", "-f", "s16le", "-")
    require(len(pcm) >= round(total*48000/fps)*4, "Short audio decode")
    for start, end in quiet:
        lo, hi = [round(i*48000/fps)*4 for i in (start, end)]
        require(not any(pcm[lo:hi]), f"Sound in silence [{start}, {end})")
    sub = [s for s in meta if s["codec_type"] == "subtitle"]
    require(len(sub) == bool(captions), "Missing or extra subtitle stream")
    if captions:
        require(not sub[0]["disposition"]["forced"],
                "Subtitles must be optional")
        actual = ff("-i", path, "-map", "0:s:0", "-f", "srt", "-").decode()
        require(actual.replace("\r\n", "\n").rstrip("\n") == captions.rstrip("\n"),
                "Encoded caption text or timing differs")
    # Decode every frame, examine full-resolution luma maxima for black holds.
    stats = ff("-i", path, "-an", "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YMAX:file=-",
               "-f", "null", "-").decode()
    peaks = [int(x.split("=")[1]) for x in stats.splitlines() if x.startswith("lavfi.signalstats.YMAX=")]
    require(len(peaks) == total, "Incomplete picture decode")
    black = {i for s in film["shots"] if s.get("kind") == "black" for i in range(s["in"], s["out"])}
    limit = 0 if v.get("color_range") == "pc" else 16
    for i, peak in enumerate(peaks):
        require((i in black) == (peak <= limit), f"Black hold mismatch at {i}")
    return dict(subtitle_default=bool(sub and sub[0]["disposition"]["default"]), frames=total, fps=fps, seconds=total/fps, size=size, shots=len(film["shots"]),
                dialogue=len(captions.split(" --> "))-1, black_frames=len(black),
                silence=quiet, bytes=path.stat().st_size)


def plate(folder, name, alpha=False):
    path = (folder / name).resolve()
    require(path.is_relative_to(folder.resolve()), "Keep plates under the art folder")
    with Image.open(path) as im:
        if alpha:
            require("A" in im.getbands(), f"Expected transparent cutout {name}")
        return im.convert("RGBA" if alpha else "RGB")


def frames(folder, item, move, size):
    key, a, b, kind = item
    w, h = size
    if kind == "black":
        for _ in range(b-a):
            yield bytes(w*h*3)
        return
    image = plate(folder, move.get("base", key+".png"))
    if kind == "title":
        still = ImageOps.pad(image, (w, h), color="black").tobytes()
        for _ in range(b-a):
            yield still
        return
    layers = [(image, 1, [0, 0])]
    for spec in move.get("layers", []):
        cut = plate(folder, spec["file"], True)
        require(cut.size == image.size, f"Register layers to {key}")
        layers.append((cut, spec["depth"], spec.get("travel", [0, 0])))
    keys = move.get("keys", [[0, .5, .5, 1]])
    require(keys and keys[0][0] == 0 and all(type(k[0]) is int and len(k) == 4 and
            0 <= k[0] < b-a and k[3] >= 1 for k in keys) and
            all(x[0] < y[0] for x, y in zip(keys, keys[1:])), f"Bad camera keys on {key}")
    hit, length, kick, flash = move.get("impact", [0, 1, 0, 0])
    require(0 <= hit < b-a and length > 0 and 0 <= flash <= 1, f"Bad impact on {key}")
    scale = min(image.width/w, image.height/h)
    j = 0
    for f in range(b-a):
        while j+1 < len(keys) and f >= keys[j+1][0]:
            j += 1
        left, right = keys[j], keys[min(j+1, len(keys)-1)]
        t = (f-left[0])/max(1, right[0]-left[0])
        if move.get("ease", True):
            t = t*t*(3-2*t)
        x, y, zoom = [u+(v-u)*t for u, v in zip(left[1:], right[1:])]
        power = 1-(f-hit)/length if hit <= f < hit+length else 0
        x += power*kick*math.cos(2.7*f)
        y += power*kick*math.sin(3.7*f)
        progress = f/max(1, b-a-1)
        for n, (im, depth, travel) in enumerate(layers):
            step = scale/(1+(zoom-1)*depth)
            u = (.5+(x-.5)*depth-progress*travel[0])*im.width-w*step/2
            v = (.5+(y-.5)*depth-progress*travel[1])*im.height-h*step/2
            if not n:
                require(min(u, v, im.width-u-w*step, im.height-v-h*step) >= -1e-5,
                        f"Outside painted area on {key}, frame {a+f}. Extend the plate.")
            view = im.transform((w, h), Image.Transform.AFFINE, (step, 0, u, 0, step, v),
                                Image.Resampling.BILINEAR)
            if n:
                canvas.paste(view, mask=view.getchannel("A"))
            else:
                canvas = view
        if power*flash:
            canvas = Image.blend(canvas, Image.new("RGB", (w, h), "white"), power*flash)
        yield canvas.tobytes()


def render(args, film, timeline, config, captions, size, quiet):
    w, h = size
    with wave.open(str(args.mix), "rb") as mix:
        require((mix.getnchannels(), mix.getframerate(), mix.getsampwidth()) == (2, 48000, 2)
                and mix.getnframes() == round(film["frames"]*48000/film["fps"]),
                "Provide a full-length 48 kHz stereo PCM16 WAV")
    out = args.out
    require(not out.exists(), "Use a new output directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp)
        movie, sub = work/"animatic.mp4", work/"dialogue.srt"
        cmd = ["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
               "-r", str(film["fps"]), "-i", "-", "-i", str(args.mix)]
        if captions:
            sub.write_text(captions, encoding="utf8")
            cmd += ["-i", str(sub), "-c:s", "mov_text", "-disposition:s:0", "0"]
        cmd += ["-metadata", "title="+film["title"], "-c:v", "libx264", "-crf", "17",
                "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k",
                "-movflags", "+faststart", str(movie)]
        with sp.Popen(cmd, stdin=sp.PIPE) as proc:
            for item in timeline:
                for raw in frames(args.art, item, config.get("moves", {}).get(item[0], {}), size):
                    proc.stdin.write(raw)
            proc.stdin.close()
            require(proc.wait() == 0, "Encoding failed")
        report = audit(movie, film, captions, size, quiet)
        report["panels"] = len(timeline)
        (work/"checks.json").write_text(json.dumps(report, indent=2)+"\n")
        work.rename(out)
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("shots", "panels", "timing", "edit"):
        cli.add_argument(arg, type=Path)
    for arg in ("cues", "mix", "art"):
        cli.add_argument("--"+arg, type=Path)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--audit", type=Path)
    mode.add_argument("--out", type=Path)
    args = cli.parse_args()
    film, sequences, _ = read_plan(args.shots, args.panels)
    timeline = schedule(film, sequences, rows(args.timing))
    captions = subtitles(film, rows(args.cues) if args.cues else [])
    config = json.loads(args.edit.read_text(encoding="utf8"))
    size = config.get("size", [1596, 684])
    require(len(size) == 2 and all(type(x) is int and x > 0 and x%2 == 0 for x in size), "Bad size")
    quiet = config.get("silence", [])
    for a, b in quiet:
        require(type(a) is type(b) is int and 0 <= a < b <= film["frames"], "Bad silence interval")
    require(not set(config)-{"size", "moves", "silence"}, "Unknown edit option")
    require(set(config.get("moves", {})) <= {k for k, _, _, kind in timeline if kind == "drawing"},
            "Moves require existing drawings")
    if args.audit:
        report = audit(args.audit, film, captions, size, quiet)
        report["panels"] = len(timeline)
    else:
        if not args.art or not args.mix:
            cli.error("Rendering requires --art and --mix")
        report = render(args, film, timeline, config, captions, size, quiet)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
