"""chap.py OUT.mp4 T0 T1 [--dry]: the finished film shots of a part of the film with the film's own mix (voice, music, rooms), a short fade at the end"""
import json, os, subprocess, sys
R = "/home/user/cines-engine/claude-youtube/521-days-missing/"; os.chdir(R); sys.path.insert(0, R + "tools"); import assemble as A
out, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); dry = "--dry" in sys.argv
e = json.load(open("design/edit/EDL_v2.json")); part = [s for s in e["shots"] if t0 - .02 <= s["start"] < t1 - .02]
old = [s["id"] for s in part if not A.is_current(s)]; n = sum(s["frames"] for s in part); T = n / 24; a0 = part[0]["start"]
print(len(part), "shots", part[0]["id"], "to", part[-1]["id"], round(T, 2), "s; not ready:", old)
if dry or old: sys.exit(1 if old else 0)
lst = out + ".txt"; open(lst, "w").write("".join(f"file '{R}out/film/shots/{s['id']}.mp4'\n" for s in part))
last = e["shots"][-1]["id"] == part[-1]["id"]; fade = "" if last else f",afade=t=out:st={T - .6:.3f}:d=0.6"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ss", f"{a0:.6f}", "-t", f"{T:.6f}", "-i", "out/audio/mix_v2.m4a", "-map", "0:v", "-map", "1:a", "-af", f"aresample=48000,asetpts=PTS-STARTPTS{fade}",
                "-vf", __import__("finish_lut").FILTER, "-fps_mode", "passthrough", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-aq-mode", "3", "-profile:v", "high", "-pix_fmt", "yuv420p",
                *A.TAGS, "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
os.remove(lst); os.replace(out + ".tmp.mp4", out)
p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,nb_frames,duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.split(); print(out, p, os.path.getsize(out) // 10**6, "MB")
