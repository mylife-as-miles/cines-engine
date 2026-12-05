"""Shape the film's dialogue/effects bus so the music leads where it should (free, local; 2 December 2026).

The author, on final v1: "the background voice or effect outshadowed the music ... they are competing ... Especially
the part whereby Stan is lonely ... the music is supposed to be driven, but the sound effects keeps distracting."

Applied to the takes' own sound (dialogue, effects, room, background chatter), before the music is mixed in:
- The lonely stretch, from just after Karen's "That's depressing." (K08) to the alarm (the start of K13): -14 dB,
  except inside each line's window (padded 0.4 s), where the take's sound stays at full level so every line is as
  clear as before: Karen "No, I said the blue one." (K09), Stan "Never mind." (K10), the five lines of K11.
- The end of K14, from just after "I don't know." to the credits: -12 dB (Chaz and Ron's laughter, the typing), so the
  theme carries the last hold.
- Under each comedy sting (K02, K03, K05, K06, K07; they start after the scene's last line): -6 dB while it plays.
All moves are smooth ramps (0.6 s), so nothing is heard switching. Times are absolute film seconds (intro 30.0 s,
takes 30.0417 s each), measured with Whisper word timings on the assembled sound.

Usage: shape_bed.py IN.wav OUT.wav
"""
import sys

import numpy as np
import soundfile as sf

LONELY = (266.4, 390.5)
LINES = [(285.2, 287.4), (324.3, 326.4), (350.2, 359.0)]
END14 = (441.6, 450.42)
STINGS = [(88.44, 91.64), (119.48, 121.10), (178.37, 181.18), (208.81, 211.81), (239.15, 241.45)]
LONELY_DB, END14_DB, STING_DB, RAMP = -14.0, -12.0, -6.0, 0.6


def main():
    x, sr = sf.read(sys.argv[1], always_2d=True)
    rate = 1000                                   # gain curve at 1 kHz, then interpolated to the audio rate
    n = int(len(x) / sr * rate) + 1
    t = np.arange(n) / rate
    db = np.zeros(n)
    db[(t >= LONELY[0]) & (t < LONELY[1])] = LONELY_DB
    for a, b in LINES:
        db[(t >= a - 0.4) & (t < b + 0.4)] = 0.0
    db[(t >= END14[0]) & (t < END14[1])] = END14_DB
    for a, b in STINGS:
        db[(t >= a) & (t < b)] = np.minimum(db[(t >= a) & (t < b)], STING_DB)
    k = int(RAMP * rate)
    db = np.convolve(np.pad(db, (k, k), mode="edge"), np.ones(k) / k, mode="same")[k:-k]   # linear ramps
    g = 10 ** (db / 20)
    ga = np.interp(np.arange(len(x)) / sr, t, g)[:, None]
    sf.write(sys.argv[2], (x * ga).astype(np.float32), sr, subtype="PCM_24")
    for name, a, b in [("lonely, between lines", 300, 320), ("K11 lines", 351, 358), ("K14 end", 444, 450)]:
        print(f"{name}: gain {20 * np.log10(np.mean(g[int(a * rate):int(b * rate)])):.1f} dB")
    print("wrote", sys.argv[2])


if __name__ == "__main__":
    main()
