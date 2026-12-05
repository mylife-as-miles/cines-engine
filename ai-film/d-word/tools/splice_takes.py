"""Lay cuts from other takes into a base take, for free: picture frame for frame, sound swapped over the same spans with
short equal-power crossfades (or the base take's sound kept under the new picture).

The author, 1 December 2026, on take 2: "I prefer the drawer... Of the first" (take 1's drawer cut in place of take 2's),
and take 1's staging of the chatting cut, redrawn on model, in place of take 2's.

SPEC.json: {"base": "take2.mp4", "fps": 24, "segments": [
    {"from": "take1.mp4", "at": 664, "src": 664, "frames": 57, "sound": "source"},   # sound from the inserted take
    {"from": "magi.mp4",  "at": 219, "src": 0,   "frames": 132, "sound": "base"}     # base take's sound kept
]}
"at" is the first base frame replaced, "src" the first frame used from the source, "frames" how many; "src_fps" when
the source runs at another rate (frames picked by time). Sources are scaled
to the base frame size. A segment's sound crossfades over 0.06 s at each end;
"base_tail": seconds lets the base take's sound die away under the new cut instead (take 2's laughter into the drawer);
"sound_from" and "sound_src" take the segment's sound from a third file (the redrawn drawer keeps take 1's drawer sound).

Usage: splice_takes.py SPEC.json OUT.mp4 [--pix-fmt yuv444p]
"""
import json
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import soundfile as sf

SR = 48000
XF = 0.06

# Colour: every re-encode to yuv420p shifted the picture (1 Dec 2026, take 2: about -2 L each time, three times
# over: the author saw it, "I prefer the original color"). In-between files can be yuv444p (--pix-fmt yuv444p:
# no shift); the conversion uses accurate rounding and full chroma, which halves the shift on the one final 420.
SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]



def read_frames(path, size=None):
    cap = cv2.VideoCapture(path)
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if size and (f.shape[1], f.shape[0]) != size:
            f = cv2.resize(f, size, interpolation=cv2.INTER_AREA)
        out.append(f)
    return out


def read_sound(path, tmp, name):
    wav = os.path.join(tmp, name + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), wav], check=True)
    a, _ = sf.read(wav, dtype="float32", always_2d=True)
    return a


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    fps = spec.get("fps", 24)
    tmp = tempfile.mkdtemp()
    base = read_frames(spec["base"])
    h, w = base[0].shape[:2]
    sound = read_sound(spec["base"], tmp, "base")
    xf = int(XF * SR)
    for i, seg in enumerate(spec["segments"]):
        src = read_frames(seg["from"], (w, h))
        n = seg["frames"]
        assert seg["src"] + (n - 1) / fps * seg.get("src_fps", fps) < len(src), f"segment {i}: source too short"
        assert seg["at"] + n <= len(base), f"segment {i}: base has {len(base)} frames"
        sfps = seg.get("src_fps", fps)  # a generated cut at another rate (MAGI-2: 25 fps): each base frame takes the
        picks = [min(len(src) - 1, seg["src"] + int(round(k / fps * sfps))) for k in range(n)]  # source frame at its time
        base[seg["at"]:seg["at"] + n] = [src[j] for j in picks]
        if seg.get("sound", "base") == "source":
            s_snd = read_sound(seg.get("sound_from", seg["from"]), tmp, f"seg{i}")
            a0, a1 = int(seg["at"] / fps * SR), min(len(sound), int((seg["at"] + n) / fps * SR))
            b0 = int(seg.get("sound_src", seg["src"]) / fps * SR)  # sound_src in base frames when sound_from is set
            piece = s_snd[b0:b0 + (a1 - a0)]
            if len(piece) < a1 - a0:
                piece = np.concatenate([piece, np.zeros((a1 - a0 - len(piece), 2), np.float32)])
            env = np.ones(a1 - a0, np.float32)
            ramp = np.sin(np.linspace(0, np.pi / 2, xf)).astype(np.float32)
            env[:xf] = ramp
            if a1 < len(sound):
                env[-xf:] = ramp[::-1]
            keep = np.sqrt(1 - env ** 2)
            tail = int(seg.get("base_tail", 0) * SR)  # the base take's sound (a laugh) dies away under the new cut
            if tail:                                   # instead of stopping dead at it
                keep[:tail] = np.maximum(keep[:tail], np.cos(np.linspace(0, np.pi / 2, tail)).astype(np.float32))
            mixed = sound[a0:a1] * keep[:, None] + piece * env[:, None]
            sound[a0:a1] = mixed
        print(f"segment {i}: base frames {seg['at']}-{seg['at'] + n - 1} from {os.path.basename(seg['from'])} "
              f"{seg['src']}-{seg['src'] + n - 1}, sound: {seg.get('sound', 'base')}")
    need = int((len(base) / fps + 0.1) * SR)  # a little longer than the picture, so no step cuts the last frame
    if len(sound) < need:
        sound = np.concatenate([sound, np.zeros((need - len(sound), 2), np.float32)])
    wav = os.path.join(tmp, "mix.wav")
    sf.write(wav, sound, SR)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "aac", "-b:a", "256k",
                            "-t", f"{len(base) / fps + 0.05:.3f}", out], stdin=subprocess.PIPE)
    for f in base:
        enc.stdin.write(f.tobytes())
    enc.stdin.close()
    enc.wait()
    print("wrote", out, len(base), "frames")


if __name__ == "__main__":
    main()
