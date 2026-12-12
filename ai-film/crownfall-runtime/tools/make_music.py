#!/usr/bin/env python3
"""Cut the author's song to the RUN:TIME film's clock.

    python3 tools/make_music.py <song.mp3> [out/music]

The song ("L'Échiquier de Sang", 2:33) carries the film from its first second
to the captain's line, then stops at its own drop. The opening verse (song
0:00 to 0:23.63, a section boundary on a bar line) is joined to the build
(song 0:52.00, the next section boundary on a bar line), and the song plays on
through its peak to the drop (song 1:43.55). The song enters at film 0:00.70,
so the drop lands at film 1:16.0, where the author wants the music to end.
The second verse (song 0:23.63 to 0:52.00) is left out. The join is an 80 ms
equal-power crossfade; the end is a 0.30 s fade into the drop's breath.

Writes music_edit.wav (48 kHz stereo, the film's full 90 s with silence after
the drop) and music_edit.mp3 for listening. The times were found by measuring
section boundaries, beats and the vocal band (librosa), not by ear; the join
must be heard before the picture is cut to it.
"""
import subprocess
import sys
from pathlib import Path

LEAD = 0.70                    # film time at which the song starts
A_END = 23.63                  # end of the opening verse (song time)
B_START, B_END = 52.00, 103.55 # the build through the peak, to the drop
XF = 0.08                      # crossfade at the join
FADE_OUT = 0.30
FILM = 90.0

def main():
    song = sys.argv[1]
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "out/music"); out.mkdir(parents=True, exist_ok=True)
    wav = out / "music_edit.wav"
    fc = (
        f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[s1][s2];"
        f"[s1]atrim=0:{A_END + XF/2},asetpts=PTS-STARTPTS[a];"
        f"[s2]atrim={B_START - XF/2}:{B_END},asetpts=PTS-STARTPTS,"
        f"afade=t=out:st={B_END - B_START + XF/2 - FADE_OUT}:d={FADE_OUT}[b];"
        f"[a][b]acrossfade=d={XF}:c1=qsin:c2=qsin[ab];"
        f"[ab]adelay={int(LEAD*1000)}|{int(LEAD*1000)},apad=whole_dur={FILM}[o]"
    )
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", song, "-filter_complex", fc,
                    "-map", "[o]", "-t", str(FILM), "-c:a", "pcm_s24le", str(wav)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-t", "79",
                    "-c:a", "libmp3lame", "-b:a", "256k", str(out / "music_edit.mp3")], check=True)
    drop = LEAD + A_END + (B_END - B_START)
    print(f"{wav}: song in at {LEAD:.2f} s, join at {LEAD + A_END:.2f} s, drop at {drop:.2f} s (film)")

if __name__ == "__main__":
    main()
