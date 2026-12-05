#!/usr/bin/env python3
"""TWELVE: our own score under take 1 (the corridor), solo piano, written here note by note and rendered with
FluidSynth. Free.

    python tools/score_take1.py <out.mid> <out.wav>

The author gave Ligeti's Musica ricercata (No. VI) as the sheet to use. That music is still under copyright, so
this cue does not take its notes; it takes its methods: a dry, staccato piano; a pianissimo pulse of two low notes
a fifth apart, una corda; a four-note descending cell played again and again; sudden silences; one fortissimo
martellato chord in both extreme registers. Its own material:
  - the pulse: D2 and A1 alternating in quavers (0.15 s each), the station's clock;
  - the count: A5, G5, F5, D5, staccato, then a rest where a fifth note would fall. It is heard three times in the
    evidence room, once for each of the boxes we have just seen counted; the fifth note (C5) is kept back for the
    end of the film;
  - the push: a hard chord, D1-A1-D2 under D6-E6-A6-F7, on the white at the doors, ringing into take 2's flashes.
Times are the take's own (30.04 s): the pulse goes quiet under the bulletin, stops dead as the camera turns into
the evidence room, comes back at the doors, and steps aside twice for the phone buzzing in his coat.
"""
import sys
import mido

TPB = 1000                      # ticks per beat; at 60 bpm one tick is one millisecond


def ms(t):
    return int(round(t * 1000))


def build():
    ev = []                     # (time_s, note, velocity, duration_s)
    q = 0.15
    def pulse(t0, t1, v0, v1, step=q):
        t = t0; k = 0
        while t < t1 - 1e-6:
            f = (t - t0) / max(t1 - t0, 1e-6)
            v = int(v0 + (v1 - v0) * f)
            ev.append((t, 38 if k % 2 == 0 else 33, v, step * 0.55))     # D2, A1
            t += step; k += 1
    # under the bulletin: in from nothing, very low
    pulse(2.0, 8.9, 10, 26)
    # the radio is off: the pulse alone, a little firmer
    pulse(8.9, 11.6, 28, 38)
    # the evidence room: silence, then the count, three times
    cell = [81, 79, 77, 74]                                             # A5 G5 F5 D5
    for start, v in [(12.3, 34), (14.5, 30), (16.7, 26)]:
        for j, n in enumerate(cell):
            ev.append((start + j * 0.26, n, v, 0.12))
    ev.append((17.9, 26, 20, 2.0))                                      # a low D1 held under the last count
    # the doors: the pulse comes back, and steps aside for the phone (23.4-24.4, 26.3-27.5)
    pulse(19.8, 23.4, 22, 40)
    pulse(24.4, 26.3, 40, 48)
    t = 27.5; step = q
    while t < 29.3:                                                     # pressing, quickening, louder
        f = (t - 27.5) / 1.8
        ev.append((t, 38 if int((t - 27.5) / 0.001) % 2 == 0 else 33, int(50 + 40 * f), step * 0.5))
        t += step; step = max(0.10, step - 0.004)
    # alternate properly in the quickening run
    run = [e for e in ev if 27.5 <= e[0] < 29.3]
    for k, e in enumerate(run):
        ev[ev.index(e)] = (e[0], 38 if k % 2 == 0 else 33, e[2], e[3])
    # the push through the doors: fortissimo, both extremes, martellato
    for n in (26, 33, 38, 86, 88, 93, 101):                             # D1 A1 D2 / D6 E6 A6 F7
        ev.append((29.34, n, 118, 0.70))
    return ev


def write_mid(ev, path):
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=1000000, time=0))
    tr.append(mido.Message('program_change', program=0, channel=0, time=0))
    tr.append(mido.Message('control_change', control=91, value=40, channel=0, time=0))   # reverb send
    tr.append(mido.Message('control_change', control=67, value=0, channel=0, time=0))
    msgs = []
    for t, n, v, d in ev:
        msgs.append((ms(t), 1, mido.Message('note_on', note=n, velocity=max(1, min(127, v)), channel=0)))
        msgs.append((ms(t + d), 0, mido.Message('note_off', note=n, velocity=0, channel=0)))
    msgs.sort(key=lambda m: (m[0], m[1]))
    now = 0
    for t, _, m in msgs:
        m.time = t - now; now = t; tr.append(m)
    tr.append(mido.MetaMessage('end_of_track', time=ms(30.1) - now if ms(30.1) > now else 0))
    mid.save(path)


if __name__ == '__main__':
    mid, wav = sys.argv[1], sys.argv[2]
    ev = build(); write_mid(ev, mid)
    import subprocess
    subprocess.run(['fluidsynth', '-ni', '-g', '0.9', '-r', '48000', '-R', '1', '-C', '0',
                    '-F', wav, '/usr/share/sounds/sf2/FluidR3_GM.sf2', mid], check=True, capture_output=True)
    print('notes %d, wrote %s and %s' % (len(ev), mid, wav))
