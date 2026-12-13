#!/usr/bin/env python3
"""Cut the author's song to the RUN:TIME film's clock.

    python3 tools/make_music.py <song.mp3> [out/music] [--cut A:B] [--film SECONDS] [--name NAME]

The song ("L'Échiquier de Sang", 2:33) carries the film from its first second
to the captain's line, then stops at its own drop. The opening verse (song
0:00 to 0:23.63, a section boundary on a bar line) is joined to the build
(song 0:52.00, the next section boundary on a bar line), and the song plays on
through its peak to the drop (song 1:43.55). The song enters at film 0:00.70,
so the drop lands at film 1:16.0, where the author wants the music to end.
The second verse (song 0:23.63 to 0:52.00) is left out. The join is an 80 ms
equal-power crossfade; the end is a 0.30 s fade into the drop's breath.

--cut A:B takes a second stretch out of the build (song seconds), with the
same crossfade, and the drop comes that much earlier. Cut v5 (the ward shot
removed, 13 December) uses --cut 89.74:96.49 --film 83.25: the French line
"Saurez-vous aimer un miroir friné" goes, from the tail of "pain" to the
breath before "We'd". 6.75 s is four bars by the drums' own period (measured
three ways: 6.73 to 6.75 s); the song's tracked beats say 6.88 s and the
onsets 6.81 s, so the join must be heard.

Writes NAME.wav (48 kHz stereo, the film's full length with silence after
the drop) and NAME.mp3 for listening. The times were found by measuring
section boundaries, beats and the vocal band (librosa), not by ear; a join
must be heard before the picture is locked to it.
"""
import argparse
import subprocess
from pathlib import Path

LEAD = 0.70                    # film time at which the song starts
A_END = 23.63                  # end of the opening verse (song time)
B_START, B_END = 52.00, 103.55 # the build through the peak, to the drop
XF = 0.08                      # crossfade at each join
FADE_OUT = 0.30
FILM = 90.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song")
    ap.add_argument("out", nargs="?", default="out/music")
    ap.add_argument("--cut", metavar="A:B", help="a second stretch of the build to leave out (song seconds)")
    ap.add_argument("--film", type=float, default=FILM, help="the film's length in seconds")
    ap.add_argument("--name", default="music_edit")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    wav = out / f"{a.name}.wav"

    # The song's stretches, in order; each joins the next with an XF crossfade centred on the join.
    parts = [(0.0, A_END), (B_START, B_END)]
    if a.cut:
        c0, c1 = (float(v) for v in a.cut.split(":"))
        assert B_START < c0 < c1 < B_END, "the cut must fall inside the build"
        parts = [(0.0, A_END), (B_START, c0), (c1, B_END)]
    n = len(parts)
    fc = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit={n}" + "".join(f"[s{i}]" for i in range(n))]
    for i, (s, e) in enumerate(parts):
        s0 = max(0.0, s - (XF / 2 if i else 0.0))
        e0 = e + (XF / 2 if i < n - 1 else 0.0)
        chain = f"[s{i}]atrim={s0}:{e0},asetpts=PTS-STARTPTS"
        if i == n - 1:
            chain += f",afade=t=out:st={e0 - s0 - FADE_OUT}:d={FADE_OUT}"
        fc.append(chain + f"[p{i}]")
    last = "p0"
    for i in range(1, n):
        fc.append(f"[{last}][p{i}]acrossfade=d={XF}:c1=qsin:c2=qsin[j{i}]")
        last = f"j{i}"
    fc.append(f"[{last}]adelay={int(LEAD * 1000)}|{int(LEAD * 1000)},apad=whole_dur={a.film}[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.song, "-filter_complex", ";".join(fc),
                    "-map", "[o]", "-t", str(a.film), "-c:a", "pcm_s24le", str(wav)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-t", str(a.film - 11),
                    "-c:a", "libmp3lame", "-b:a", "256k", str(out / f"{a.name}.mp3")], check=True)
    t, joins = LEAD, []
    for i, (s, e) in enumerate(parts):
        t += e - s
        if i < n - 1:
            joins.append(t)
    print(f"{wav}: song in at {LEAD:.2f} s, joins at " + ", ".join(f"{j:.2f}" for j in joins) +
          f" s, drop at {t:.2f} s (film)")


if __name__ == "__main__":
    main()
