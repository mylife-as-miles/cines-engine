"""Load the Crybaby transcription (music/crybaby/data/notes.py, not in git) as a flat list of timed notes."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), 'data', 'notes.py')
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(name):
    """'F#5' -> 78"""
    s = STEP[name[0]]
    i = 1
    while i < len(name) and name[i] in '#b':
        s += 1 if name[i] == '#' else -1
        i += 1
    return 12 * (int(name[i:]) + 1) + s


def load(path=DATA):
    spec = importlib.util.spec_from_file_location('crybaby_notes', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def notes(m=None):
    """-> list of dicts: bar, hand, beat (from the start, in crotchets), beats, midi, chord (all pitches struck
    together), rolled (bool), idx (position in its chord, low to high)"""
    m = m or load()
    out = []
    for b in range(1, m.NBARS + 1):
        bar = m.BARS.get(b, {'R': [], 'L': []})
        rolls = bar.get('roll', [])
        for hand in ('L', 'R'):
            for beat, dur, names in bar.get(hand, []):
                ps = sorted(midi(n) for n in names.split())
                for k, p in enumerate(ps):
                    out.append(dict(bar=b, hand=hand, beat=(b - 1) * 4 + float(beat), beats=float(dur), midi=p,
                                    chord=ps, idx=k, rolled=any(abs(beat - r) < 1e-6 for r in rolls)))
    out.sort(key=lambda e: (e['beat'], e['midi']))
    return out


if __name__ == '__main__':
    m = load()
    ns = notes(m)
    print(len(ns), 'notes;', 'range', min(n['midi'] for n in ns), max(n['midi'] for n in ns))
    for b in range(1, m.NBARS + 1):
        for h in 'RL':
            tot = max([bt + d for bt, d, _ in m.BARS.get(b, {}).get(h, [])] or [0])
            if tot > 4.01 and b not in (33, 61, 69):
                print('bar', b, h, 'runs past the bar:', tot)
