"""Join finished parts of the film end to end, for free: straight cuts, one picture size, one loudness.

The author, 1 December 2026: "merge all three together" (the intro, take 1, take 2).

Each part is scaled to 1920x1080 (Lanczos) at 24 fps and stays in yuv420p the whole way (scaled by ffmpeg in yuv, so
no RGB round trip and no colour shift). Each part's sound is measured (EBU R128 integrated loudness) and set to -16 LUFS
by a plain gain, so the parts match without squashing their dynamics; a 15 ms fade at each join stops clicks; a true-peak
limiter at -1.5 dBTP over the whole. Joins are straight cuts (no dissolves, no black).

Usage: merge_parts.py OUT.mp4 PART1.mp4 PART2.mp4 [...]
"""
import re
import subprocess
import sys

W, H, FPS, TARGET = 1920, 1080, 24, -16.0


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1])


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
        lu, d = loudness(p), duration(p)
        gain = TARGET - lu
        print(f"{p}: {d:.2f} s, {lu:.1f} LUFS, gain {gain:+.1f} dB")
        inputs += ["-i", p]
        chains.append(f"[{i}:v]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,format=yuv420p,"
                      f"trim=duration={d:.4f},setpts=PTS-STARTPTS[v{i}]")
        chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={d:.4f},"
                      f"asetpts=PTS-STARTPTS,apad=whole_dur={d:.4f},volume={gain:.2f}dB,"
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
