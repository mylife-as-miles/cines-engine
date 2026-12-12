#!/usr/bin/env python3
"""Intake of a Weave take, before any fix (ai-film-d-word.md, "Intake of a take").

  python3 tools/intake.py IN.mp4 [--name V05_t1]

Writes out/intake/<name>/: info.json (size, rate, frames, duration, sound), sheet.jpg (16 frames, the
handbook's contact_sheet.py), first.png and last.png at full size, and cuts.txt (cut points found from
64x36 thumbnails, mean change over 22, as on The D-Word). Prints a one-screen summary.
"""
import argparse, json, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
SHEET = os.path.join(REPO, ".claude", "skills", "cines-engine", "scripts", "contact_sheet.py")


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-count_frames", "-of", "json",
                          path], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = [s for s in j["streams"] if s["codec_type"] == "audio"]
    num, den = map(int, v["r_frame_rate"].split("/"))
    return {"width": v["width"], "height": v["height"], "fps": num / den, "frames": int(v.get("nb_read_frames", 0)),
            "duration": float(j["format"]["duration"]), "pix_fmt": v.get("pix_fmt"), "codec": v.get("codec_name"),
            "audio": bool(a), "audio_rate": int(a[0]["sample_rate"]) if a else None}


def thumbs(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 36, 64).astype(np.float32)


def frame(path, which, out):
    if which == "first":
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", path, "-frames:v", "1", out]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-sseof", "-0.5", "-i", path, "-update", "1", "-q:v", "1", out]
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("--name")
    a = ap.parse_args()
    name = a.name or os.path.splitext(os.path.basename(a.inp))[0]
    d = os.path.join(ROOT, "out", "intake", name)
    os.makedirs(d, exist_ok=True)
    info = probe(a.inp)
    t = thumbs(a.inp)
    diff = np.abs(np.diff(t, axis=0)).mean(axis=(1, 2))
    cuts = [int(i + 1) for i in np.where(diff > 22)[0]]
    info["cuts_at_frames"] = cuts
    info["motion_mean"] = float(diff.mean()) if len(diff) else 0.0
    json.dump(info, open(os.path.join(d, "info.json"), "w"), indent=1)
    with open(os.path.join(d, "cuts.txt"), "w") as f:
        for c in cuts:
            f.write(f"{c}\t{c / info['fps']:.3f} s\n")
    frame(a.inp, "first", os.path.join(d, "first.png"))
    frame(a.inp, "last", os.path.join(d, "last.png"))
    subprocess.run([sys.executable, SHEET, a.inp, os.path.join(d, "sheet.jpg"), "--n", "16"], check=False)
    print(f"{name}: {info['width']}x{info['height']} {info['fps']:.3f} fps, {info['frames']} frames, "
          f"{info['duration']:.3f} s, sound {'yes' if info['audio'] else 'no'}; cuts at {cuts or 'none'}; -> {d}")


if __name__ == "__main__":
    main()
