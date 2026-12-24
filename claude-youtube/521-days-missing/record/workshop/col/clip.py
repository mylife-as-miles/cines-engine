"""clip.py OUT.mp4 [--bed FILE:dB] id id ... : finished film shots one after another, with the film's first music piece running straight through (no voice)"""
import os, subprocess, sys
a = sys.argv[1:]; beds = []; score = "audio/score/v2_one.flac"; at = 0.0
while "--bed" in a: i = a.index("--bed"); beds.append(a[i + 1].rsplit(":", 1)); del a[i:i + 2]
if "--at" in a: i = a.index("--at"); at = float(a[i + 1]); del a[i:i + 2]
out, ids = a[0], [x if x.startswith("v2-") else "v2-" + x for x in a[1:]]
cmd, fc, t = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"], [], 0.0
for i, s in enumerate(ids):
    f = f"out/film/shots/{s}.mp4"; n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    cmd += ["-i", f]; fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=24,format=yuv420p[v{i}]"); t += n / 24
k = len(ids); cmd += ["-ss", str(at), "-t", f"{t:.3f}", "-i", score]
q = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(at), "-t", f"{t:.3f}", "-i", score, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float([l for l in q.splitlines() if l.strip().startswith("I:")][-1].split()[1]); g = -20.0 - I
fc.append(f"[{k}:a]aformat=channel_layouts=stereo:sample_rates=48000,volume={g:.2f}dB,afade=t=in:d=0.8,afade=t=out:st={t - 1.5:.3f}:d=1.5[m]"); mix = ["[m]"]
for j, (f, db) in enumerate(beds):
    cmd += ["-stream_loop", "-1", "-t", f"{t:.3f}", "-i", f]; fc.append(f"[{k + 1 + j}:a]aformat=channel_layouts=stereo:sample_rates=48000,volume={db}dB,afade=t=in:d=0.6,afade=t=out:st={t - 1.2:.3f}:d=1.2[b{j}]"); mix.append(f"[b{j}]")
fc.append("".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0[v]"); fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,atrim=0:{t:.3f},alimiter=limit=0.84:level=false[a]")
cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-maxrate", "14M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True); print(out, round(t, 2), "s", os.path.getsize(out) // 1000, "kB; music", I, "->", -20.0, "LUFS")
