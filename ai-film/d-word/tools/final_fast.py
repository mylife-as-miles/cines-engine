"""THE D-WORD: the final film in one pass, for free (written 2 December 2026, against the author's deadline).

Picture: the merged intro + takes 1-12 (merge_parts.py output, already 1920x1080 at 24 fps) followed by takes 13 and 14
(scaled the same way, Lanczos) and the end credits (title card + roll), straight cuts.
Sound: the dialogue/effects bus is the merge's own levelled sound, then takes 13 and 14 each set to -16 LUFS (a plain
gain, with a fast limiter only if the gain would clip), then silence under the credits. The music bus is the scene
stings (audio/stings/placements.json, times within each take) and the two score cues (audio/score/SCORE.md: cue A at
K08 + 26.0 s to the end of K12; cue B at K14 + CUE_B_AT, chosen so cue B's file 1.0 s lands on "I don't know."). The
music is ducked under the dialogue with a sidechain keyed on the dialogue bus's speech band (300-3400 Hz): slow attack
and release so it is not heard pumping; it plays at its own level over the black, the title and the credits.
A limiter at -1.5 dBFS over the whole.

Usage: final_fast.py OUT.mp4 MERGED_1_12.mp4 K13.mp4 K14.mp4 CREDITS.mp4 [--cue-b-at 18.4] [--music-db -6] [--audio-only]
With --audio-only, OUT is an .m4a holding the whole film's mixed sound (the picture is joined separately, by stream copy,
from parts encoded at the merge's own x264 settings).
"""
import json
import re
import subprocess
import sys

HERE = __file__.rsplit("/tools/", 1)[0]
W, H, FPS = 1920, 1080, 24
INTRO, TAKE = 30.0, 721 / 24


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    return (float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1]),
            float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1]))


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries",
                        "stream=nb_read_frames,r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True)
    rate, n = r.stdout.strip().split(",")
    a, b = rate.split("/")
    return int(n) / (float(a) / float(b))


def level(path):
    lu, pk = loudness(path)
    g = -16.0 - lu
    return f"volume={g:.2f}dB" + ("" if pk + g <= -1.5 else ",alimiter=limit=0.84:attack=1:release=60:level=false")


def main():
    a = sys.argv[1:]
    cue_b_at = float(a[a.index("--cue-b-at") + 1]) if "--cue-b-at" in a else 18.4
    music_db = float(a[a.index("--music-db") + 1]) if "--music-db" in a else -6.0
    audio_only = "--audio-only" in a
    duck_thr = float(a[a.index("--duck-thr") + 1]) if "--duck-thr" in a else 0.06
    dlg_only = "--dlg-only" in a                     # write only the dialogue/effects bus (WAV) and stop
    dlg_wav = a[a.index("--dlg-wav") + 1] if "--dlg-wav" in a else None   # use a pre-shaped dialogue bus
    sting_db = float(a[a.index("--sting-db") + 1]) if "--sting-db" in a else 0.0
    skip = {a.index(k) + 1 for k in ("--dlg-wav",) if k in a}
    out, merged, k13, k14, cred = [x for i, x in enumerate(a) if i not in skip and not x.startswith("--")
                                   and not re.match(r"^-?[\d.]+$", x)][:5]
    dm, d13, d14 = dur(merged), dur(k13), dur(k14)
    try:
        dc = dur(cred)
    except Exception:  # the credits still rendering: the tool's own length (title 4.0 s + roll 70.0 s)
        dc = 74.0
    k13_at, k14_at = dm, dm + d13
    cred_at, total = dm + d13 + d14, dm + d13 + d14 + dc
    take_at = lambda k: INTRO + (int(k[1:]) - 1) * TAKE
    print(f"merged {dm:.3f} s, K13 at {k13_at:.3f}, K14 at {k14_at:.3f}, credits at {cred_at:.3f}, total {total:.3f}")

    inputs = ["-i", merged, "-i", k13, "-i", k14] + (["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=1"]
                                                       if audio_only else ["-i", cred])
    f = []
    if not audio_only:
        f.append(f"[0:v]setpts=PTS-STARTPTS,trim=duration={dm:.4f}[v0]")
        for i, d in ((1, d13), (2, d14), (3, dc)):
            f.append(f"[{i}:v]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,format=yuv420p,trim=duration={d:.4f},"
                     f"setpts=PTS-STARTPTS[v{i}]")
        f.append("[v0][v1][v2][v3]concat=n=4:v=1:a=0[v]")
    # dialogue / effects bus
    f.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={dm:.4f},asetpts=PTS-STARTPTS[d0]")
    for i, (p, d) in ((1, (k13, d13)), (2, (k14, d14))):
        f.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={d:.4f},asetpts=PTS-STARTPTS,"
                 f"apad=whole_dur={d:.4f},{level(p)},afade=t=in:st=0:d=0.015,afade=t=out:st={d - 0.015:.4f}:d=0.015[d{i}]")
    f.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={dc:.4f}[d3]")
    if dlg_wav:
        inputs += ["-i", dlg_wav]
        f.append(f"[{inputs.count('-i') - 1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={total:.4f},"
                 f"asplit=2[dlg][dk]")
        f.append("[d0]anullsink"); f.append("[d1]anullsink"); f.append("[d2]anullsink"); f.append("[d3]anullsink")
    elif dlg_only:
        f.append("[d0][d1][d2][d3]concat=n=4:v=0:a=1[dlgout]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[dlgout]",
                        "-c:a", "pcm_s24le", "-ar", "48000", out], check=True)
        print("wrote dialogue bus", out, f"{total:.2f} s"); return
    else:
        f.append("[d0][d1][d2][d3]concat=n=4:v=0:a=1,asplit=2[dlg][dk]")
    f.append("[dk]highpass=f=300,lowpass=f=3400[key]")
    # music bus
    n = inputs.count("-i")
    mus = []
    for s in json.load(open(f"{HERE}/audio/stings/placements.json")):
        at = take_at(s["take"]) + s["at"]
        inputs += ["-i", f"{HERE}/audio/stings/{s['file']}"]
        f.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={s['play_s']:.3f},"
                 f"afade=t=out:st={max(0.0, s['play_s'] - s['fade_out']):.3f}:d={s['fade_out']:.3f},"
                 f"volume={s['gain_db'] + sting_db:.1f}dB,adelay={int(at * 1000)}:all=1[m{n}]")
        mus.append(f"[m{n}]"); n += 1
    cue_a_at = take_at("K08") + 26.0
    cue_a_len = k13_at - cue_a_at
    inputs += ["-i", f"{HERE}/audio/score/cueA_somewhere-to-be.wav"]
    f.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={cue_a_len:.3f},"
             f"afade=t=out:st={cue_a_len - 0.25:.3f}:d=0.25,volume={music_db:.1f}dB,adelay={int(cue_a_at * 1000)}:all=1[m{n}]")
    mus.append(f"[m{n}]"); n += 1
    cue_b_at_abs = k14_at + cue_b_at
    cue_b_len = total - cue_b_at_abs
    inputs += ["-i", f"{HERE}/audio/score/cueB_ending-and-credits.wav"]
    f.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={cue_b_len:.3f},"
             f"afade=t=out:st={cue_b_len - 2.5:.3f}:d=2.5,volume={music_db:.1f}dB,adelay={int(cue_b_at_abs * 1000)}:all=1[m{n}]")
    mus.append(f"[m{n}]"); n += 1
    f.append(f"{''.join(mus)}amix=inputs={len(mus)}:normalize=0:duration=longest,apad=whole_dur={total:.4f},"
             f"atrim=duration={total:.4f}[mus]")
    # duck the music under speech: slow, deep, keyed on the speech band
    f.append(f"[mus][key]sidechaincompress=threshold={duck_thr}:ratio=20:attack=300:release=1500:knee=4:makeup=1[musd]")
    f.append(f"[dlg][musd]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false,"
             f"atrim=duration={total:.4f}[a]")
    if audio_only:
        cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[a]",
               "-c:a", "aac", "-b:a", "256k", "-ar", "48000", out]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]",
               "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("wrote", out, f"{total:.2f} s")


if __name__ == "__main__":
    main()
