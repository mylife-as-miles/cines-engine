#!/usr/bin/env python3
"""Place approved mono/stereo PCM16 takes and stems on a 48 kHz film clock."""
import argparse
import json
import math
from pathlib import Path
import wave

import numpy as np
from storyboard import require


def mix(plan, fps, frames, folder, target):
    def sample(frame):
        require(type(frame) is int and 0 <= frame <= frames, f"Bad frame {frame}")
        return round(frame*48000/fps)

    bus = np.zeros((sample(frames), 2), dtype=np.float32)
    require(plan.get("clips"), "Supply clips")
    for clip in plan["clips"]:
        name = clip["file"]
        src = (folder/name).resolve()
        require(src.is_relative_to(folder.resolve()), "Keep clips in the mix folder")
        with wave.open(str(src), "rb") as wav:
            channels = wav.getnchannels()
            require(channels in (1, 2) and wav.getframerate() == 48000 and wav.getsampwidth() == 2,
                    f"Expected mono or stereo PCM16 at 48 kHz for {name}")
            take = np.frombuffer(wav.readframes(wav.getnframes()), "<i2").reshape(-1, channels)
        require(("frame" in clip) != ("sample" in clip), "Choose frame or sample")
        a = sample(clip["frame"]) if "frame" in clip else clip["sample"]
        b = a+len(take)
        require(type(a) is int and 0 <= a < b <= len(bus), f"Clip overruns timeline {name}")
        gain = 10**(float(clip.get("db", 0))/20)
        require(math.isfinite(gain), "Invalid gain")
        bus[a:b] += take*gain
    for start, end in plan.get("silence", []):
        require(start < end, "Empty silence")
        bus[sample(start):sample(end)] = 0
    require(np.abs(bus).max() <= 32767, "Mix overload. Lower clip gains.")
    require(not target.exists(), "Use a fresh output WAV")
    with wave.open(str(target), "wb") as wav:
        wav.setparams((2, 2, 48000, 0, "NONE", ""))
        wav.writeframes(np.rint(bus).astype("<i2").tobytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("shots", "mix", "out"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    film = json.loads(args.shots.read_text(encoding="utf-8-sig"))
    mix(json.loads(args.mix.read_text(encoding="utf8")), film["fps"], film["frames"],
        args.mix.parent, args.out)
