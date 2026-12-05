"""Join finished parts of the film end to end, for free: straight cuts, one picture size, one loudness.

The author, 1 December 2026: "merge all three together" (the intro, take 1, take 2).

Each part is scaled to 1920x1080 (Lanczos) at 24 fps and stays in yuv420p the whole way (scaled by ffmpeg in yuv, so
no RGB round trip and no colour shift). Each part's sound is measured (EBU R128) and set to -16 LUFS: by a plain gain when that
fits under -1.5 dBFS (so an approved mix is not processed again), otherwise by the same gain with a fast peak limiter
(the take's own balance of voices and chatter kept); a 15 ms fade at each join stops clicks; a limiter at -1.5 dBFS over the whole. Joins are straight cuts (no dissolves, no black).

Usage: merge_parts.py OUT.mp4 PART1.mp4 PART2.mp4 [...]
"""
import re
import subprocess
import sys

W, H, FPS, TARGET = 1920, 1080, 24, -16.0


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1])
    return i, pk


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries",
                        "stream=nb_read_frames,r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True)
    rate, n = r.stdout.strip().split(",")
    a, b = rate.split("/")
    return int(n) / (float(a) / float(b))


def main():
    out, parts = sys.argv[1], sys.argv[2:]
    inputs, chains, labels = [], [], []
    for i, p in enumerate(parts):
        (lu, pk), d = loudness(p), duration(p)
        gain = TARGET - lu
        if pk + gain <= -1.5:  # a plain gain fits (the intro: its own approved mix, not processed again)
            level = f"volume={gain:.2f}dB"
            how = f"gain {gain:+.1f} dB"
        else:  # a plain gain would clip (take 1: one loud whoosh, the dialogue at about -28): the same gain, and a fast
            # limiter takes only the peaks down. Tried first: ffmpeg's loudnorm, whose dynamic mode lifted take 2's
            # background chatter until Whisper heard words in it; the take's own balance must stay.
            level = f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=1:release=60:level=false"
            how = f"gain {gain:+.1f} dB, peaks limited ({pk + gain + 1.5:.1f} dB over)"
        print(f"{p}: {d:.2f} s, {lu:.1f} LUFS, peak {pk:.1f} dBFS, {how}")
        inputs += ["-i", p]
        chains.append(f"[{i}:v]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,format=yuv420p,"
                      f"trim=duration={d:.4f},setpts=PTS-STARTPTS[v{i}]")
        chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={d:.4f},"
                      f"asetpts=PTS-STARTPTS,apad=whole_dur={d:.4f},{level},aresample=48000,atrim=duration={d:.4f},"
                      f"afade=t=in:st=0:d=0.015,afade=t=out:st={d - 0.015:.4f}:d=0.015[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    chains.append(f"{''.join(labels)}concat=n={len(parts)}:v=1:a=1[v][a0]")
    chains.append("[a0]alimiter=limit=0.84:level=false[a]")  # 0.84 = -1.5 dBFS
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains), "-map", "[v]",
                    "-map", "[a]", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
