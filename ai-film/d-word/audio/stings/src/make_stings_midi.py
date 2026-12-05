"""Write the D-Word stings as MIDI (Eb major / C minor, 120 BPM, swing) and render them with fluidsynth."""
import sys, os, subprocess, mido
OUT = sys.argv[1]          # midi + raw render dir (scratch)
TPB = 480; BPM = 120
# GM programs
TPT, TBN, TUBA, MUTE, HORN, BRASS, TSAX, BASS, PIANO, TIMP = 56, 57, 58, 59, 60, 61, 66, 32, 0, 47
N = {n: i for i, n in enumerate(['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'])}
def p(s):  # 'Eb4' -> midi
    name, octv = s[:-1], int(s[-1]); return 12 * (octv + 1) + N[name]

class Song:
    def __init__(s):
        s.ev = []   # (tick, msg)
        s.chan = {}
    def prog(s, ch, prog):
        s.ev.append((0, mido.Message('program_change', channel=ch, program=prog)))
    def cc(s, ch, beat, ctl, val):
        s.ev.append((int(beat * TPB), mido.Message('control_change', channel=ch, control=ctl, value=int(val))))
    def bend(s, ch, beat, val):
        s.ev.append((int(beat * TPB), mido.Message('pitchwheel', channel=ch, pitch=int(val))))
    def note(s, ch, beat, dur, notes, vel):
        if isinstance(notes, (str, int)): notes = [notes]
        for n in notes:
            m = p(n) if isinstance(n, str) else n
            s.ev.append((int(beat * TPB), mido.Message('note_on', channel=ch, note=m, velocity=int(vel))))
            s.ev.append((int((beat + dur) * TPB) - 1, mido.Message('note_off', channel=ch, note=m, velocity=0)))
    def save(s, path, tail_beats=4):
        mf = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mf.tracks.append(tr)
        tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
        for ch in range(16):
            if ch != 9: tr.append(mido.Message('control_change', channel=ch, control=91, value=40))  # reverb send
        ev = sorted(s.ev, key=lambda e: (e[0], 0 if e[1].type in ('program_change', 'control_change') else (1 if e[1].type == 'note_off' else 2)))
        last = 0
        for t, m in ev:
            tr.append(m.copy(time=t - last)); last = t
        tr.append(mido.MetaMessage('end_of_track', time=int(tail_beats * TPB)))
        mf.save(path)

SW = 2/3  # swung eighth offset within a beat
D = 9     # drum channel

def button():
    # classic band button: "ba-da ... ba-DAH ... BAAAH" - three hits then a held Eb6/9 with crash and timp
    s = Song()
    for ch, pr in [(0, TPT), (1, TBN), (2, BRASS), (3, BASS), (4, PIANO), (5, TIMP), (6, TSAX)]: s.prog(ch, pr)
    hits = [(0.0, 0.3, 'Ab'), (SW, 0.3, 'Ab'), (1.5, 0.35, 'Bb'), (2.0, 4.0, 'Eb')]
    vo = {'Ab': (['C5', 'Eb5', 'F5', 'Ab5'], ['Ab3', 'C4', 'Eb4'], 'Ab1'),
          'Bb': (['D5', 'F5', 'Ab5', 'Bb5'], ['Bb3', 'D4', 'Ab3'], 'Bb1'),
          'Eb': (['G5', 'Bb5', 'C6', 'Eb6'], ['Eb3', 'G3', 'Bb3', 'C4'], 'Eb1')}
    for b, d, c in hits:
        t, tb, bs = vo[c]; v = 118 if c == 'Eb' else 104
        s.note(0, b, d, t, v); s.note(2, b, d, t[:3], v - 10); s.note(1, b, d, tb, v); s.note(6, b, d, [x[:-1] + str(int(x[-1]) - 1) for x in t[1:3]], v - 20)
        s.note(3, b, min(d, 2.0), bs, 110); s.note(4, b, min(d, 0.25), t[:2] + tb[:2], 100)
        s.note(D, b, 0.1, 36, 110)
        if c != 'Eb': s.note(D, b, 0.1, 38, 100)
    s.note(D, 2.0, 0.1, 49, 120); s.note(D, 2.0, 0.1, 57, 110)
    # trumpet fall-off on the held chord: bend down at the very end
    for i in range(10): s.bend(0, 4.6 + i * 0.08, -i * 600)
    s.cc(0, 5.6, 7, 0); s.bend(0, 5.9, 0)
    s.note(5, 1.75, 0.25, 'Bb1', 90); s.note(5, 2.0, 2.0, 'Eb2', 120)
    return s, 4

def wahwah():
    # descending "wah-wah-wah-waaah" trombone, the deflating joke (Bb A Ab G, the last one wobbling)
    s = Song(); s.prog(0, TBN); s.prog(1, BASS)
    notes = [('Bb3', 0.0, 0.85), ('A3', 1.0, 0.85), ('Ab3', 2.0, 0.85), ('G3', 3.0, 2.4)]
    for n, b, d in notes:
        s.note(0, b, d, n, 100)
        # the "wah": expression swells open then closes on each note
        for k in range(8):
            fr = k / 7
            s.cc(0, b + fr * d * (0.5 if n != 'G3' else 0.25), 11, 60 + 60 * fr)
        s.cc(0, b + d * 0.8, 11, 70)
    # vibrato wobble on the last note
    import math
    for k in range(60):
        t = 3.3 + k * 0.035
        s.bend(0, t, int(700 * math.sin(2 * math.pi * 5.5 * (t - 3.3) / 2 * 2 / 2 * 1) * min(1, k / 10)))
    s.bend(0, 5.45, 0)
    s.cc(0, 5.0, 11, 50)
    s.note(1, 3.0, 1.5, 'C2', 70)
    return s, 2

def dundun():
    # dark reveal: "dun dun DUNNN" in C minor - low brass, timpani, then a held C minor (b9 on top) with timp roll and crash
    s = Song()
    for ch, pr in [(0, TBN), (1, TUBA), (2, BRASS), (3, TIMP), (4, PIANO), (5, HORN), (6, TPT)]: s.prog(ch, pr)
    for b in (0.0, 0.5):
        s.note(0, b, 0.3, ['C3', 'G3'], 112); s.note(1, b, 0.3, ['C2'], 115); s.note(2, b, 0.3, ['C4', 'G4'], 100)
        s.note(3, b, 0.3, 'C2', 125); s.note(4, b, 0.3, ['C1', 'C2'], 110); s.note(5, b, 0.3, ['C4', 'Eb4'], 100)
    b = 1.25
    s.note(0, b, 3.2, ['C3', 'Gb3', 'C4'], 125); s.note(1, b, 3.2, ['C2'], 125); s.note(2, b, 3.2, ['C4', 'Eb4', 'Gb4'], 118)
    s.note(5, b, 3.2, ['Eb4', 'Gb4'], 115); s.note(6, b, 3.2, ['C5', 'Db5'], 105); s.note(4, b, 0.6, ['C1', 'C2', 'Gb2'], 125)
    for k in range(20):  # timpani roll swelling and dying
        v = 120 - k * 4
        s.note(3, b + k * 0.125, 0.12, 'C2', max(40, v))
    s.note(D, b, 0.1, 49, 120); s.note(D, b, 0.1, 36, 120)
    for k in range(10): s.cc(2, b + 2.0 + k * 0.12, 11, 127 - k * 12); s.cc(0, b + 2.0 + k * 0.12, 11, 127 - k * 12)
    return s, 2.5

def mutetag():
    # cheeky Harmon-mute trumpet tag over pizz bass and brushes: "da, da-da, dah... da-DAH" ending Eb
    s = Song()
    for ch, pr in [(0, MUTE), (1, BASS), (2, PIANO)]: s.prog(ch, pr)
    line = [('Bb4', 0.0, 0.3), ('G4', SW, 0.25), ('Ab4', 1.0, 0.25), ('A4', 1 + SW, 0.25), ('Bb4', 2.0, 0.45),
            ('C5', 3.0, 0.2), ('Eb5', 3.5, 1.2)]
    for n, b, d in line: s.note(0, b, d, n, 105)
    for i in range(12): s.bend(0, 4.0 + i * 0.05, int(350 * ((-1) ** i)))  # little shake at the end
    s.bend(0, 4.65, 0)
    for n, b in [('Eb2', 0), ('G2', 1), ('Ab2', 2), ('Bb1', 3), ('Eb2', 3.5)]: s.note(1, b, 0.45, n, 105)
    s.note(2, 3.5, 0.3, ['G3', 'Bb3', 'C4', 'Eb4', 'Eb2'], 100)
    for b in [0, 1, 2]:
        s.note(D, b, 0.1, 51, 75); s.note(D, b + SW, 0.1, 51, 60)
    for b in [1, 3]: s.note(D, b, 0.1, 40, 55)   # rim/electric snare light backbeat
    s.note(D, 3.5, 0.1, 38, 90); s.note(D, 3.5, 0.1, 55, 85)  # splash
    return s, 2

def transition():
    # a short swing transition (two beats of walk plus a hit) that leads on: walking bass, ride, a rising brass riff into the IV (Ab6)
    s = Song()
    for ch, pr in [(0, TPT), (1, TBN), (2, BASS), (3, PIANO), (4, TSAX)]: s.prog(ch, pr)
    for n, b, d in [('Bb2', 0, 0.9), ('B2', 1, 0.9), ('C3', 2, 1.2)]: s.note(2, b, d, n, 105)
    riff = [('Bb4', 0.0, 0.3), ('C5', SW, 0.3), ('Eb5', 1.0, 0.3), ('F5', 1 + SW, 0.3), ('Ab5', 2.0, 1.0)]
    for n, b, d in riff:
        s.note(0, b, d, n, 100); s.note(4, b, d, p(n) - 12, 85)
    s.note(1, 2.0, 1.0, ['Ab3', 'C4', 'Eb4'], 108)
    s.note(3, 2.0, 0.25, ['Ab3', 'C4', 'Eb4', 'G4'], 100)
    for b in range(2):
        s.note(D, b, 0.1, 51, 80); s.note(D, b + SW, 0.1, 51, 65)
    s.note(D, 1, 0.1, 42, 70); s.note(D, 1 + SW, 0.1, 38, 80)
    s.note(D, 2.0, 0.1, 49, 105); s.note(D, 2.0, 0.1, 36, 100)
    for k in range(8): s.cc(0, 2.4 + k * 0.08, 11, 127 - k * 14); s.cc(4, 2.4 + k * 0.08, 11, 127 - k * 14); s.cc(1, 2.4 + k * 0.08, 11, 127 - k * 14)
    return s, 1.5

def rollhit():
    # snare roll crescendo straight into one brass + piano stab on Eb6, crash, short ring ("ba-dum ... BAH")
    s = Song()
    for ch, pr in [(0, TPT), (1, TBN), (2, BRASS), (3, BASS), (4, PIANO)]: s.prog(ch, pr)
    for k in range(16):
        s.note(D, k * 0.125, 0.06, 38, 40 + k * 5)
    b = 2.0
    s.note(0, b, 0.7, ['G5', 'Bb5', 'C6', 'Eb6'], 120); s.note(1, b, 0.7, ['Eb3', 'G3', 'Bb3', 'C4'], 118)
    s.note(2, b, 0.7, ['G4', 'Bb4', 'Eb5'], 110); s.note(3, b, 1.0, 'Eb1', 115); s.note(4, b, 0.6, ['Eb3', 'G3', 'Bb3', 'C4', 'Eb5', 'G5'], 115)
    s.note(D, b, 0.1, 49, 125); s.note(D, b, 0.1, 36, 120)
    for k in range(6): s.cc(0, b + 0.3 + k * 0.08, 11, 127 - k * 20); s.cc(1, b + 0.3 + k * 0.08, 11, 127 - k * 20); s.cc(2, b + 0.3 + k * 0.08, 11, 127 - k * 20)
    return s, 2.5

os.makedirs(OUT, exist_ok=True)
for name, fn in [('button', button), ('wahwah', wahwah), ('dundun', dundun), ('mutetag', mutetag), ('transition', transition), ('rollhit', rollhit)]:
    song, tail = fn()
    mid = os.path.join(OUT, name + '.mid'); song.save(mid, tail)
    wav = os.path.join(OUT, name + '_raw.wav')
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.7', '-r', '48000', '-R', '1', '-C', '0', '-F', wav,
                    '/usr/share/sounds/sf2/FluidR3_GM.sf2', mid], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(name, os.path.getsize(wav))
