"""Listen back to the takes: the words a recogniser writes down; then clicks, level, pauses and pace, measured.

    ~/venv-checks/bin/python audio/vo/tools/asr_check.py [DIR] [--rows 0.01,0.03] [--model small.en]

DIR (default out/vo/lines) is where vo_kokoro.py put the takes and lines.json. The recogniser (faster-whisper) gets no hint, so a
word it writes differently is either a name it cannot spell or a word the voice swallowed: listen to those. It cannot judge how
a number or a name was said: it writes 999 for "nine hundred ninety-nine" too, and 3.42 for "three point four two". Names and
numbers are the work of ear_check.py, which writes down sounds. Writes DIR/words.json. LOOK lines are what needs a person.
"""
import argparse, difflib, itertools, json, os, re, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = '- - twenty thirty forty fifty sixty seventy eighty ninety'.split()
ORD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth', 'twelve': 'twelfth'}


def card(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else '')
    if n < 1000: return ONES[n // 100] + ' hundred' + (' ' + card(n % 100) if n % 100 else '')
    return card(n // 1000) + ' thousand' + (' ' + card(n % 1000) if n % 1000 else '') if n < 10 ** 6 else str(n)


def readings(tok):
    """every way the digits of one written number may have been said"""
    t = tok.replace(',', '').replace('$', '').replace('£', '')
    m = re.fullmatch(r'(\d+)(st|nd|rd|th)', t)
    if m:
        w = card(int(m[1])).split(); w[-1] = ORD.get(w[-1], re.sub('y$', 'ie', w[-1]) + 'th')
        return [' '.join(w)]
    two = lambda s: 'oh ' + ONES[int(s)] if len(s) == 2 and s[0] == '0' and s != '00' else card(int(s))
    m = re.fullmatch(r'(\d{1,2})[.:](\d\d)', t)
    if m: return [card(int(m[1])) + ('' if m[2] == '00' else ' ' + two(m[2]))]
    if not t.isdigit(): return [tok]
    out = [card(int(t)), ' '.join(ONES[int(c)] for c in t)]
    if len(t) in (3, 4): out.insert(0, card(int(t[:-2])) + ' ' + ('hundred' if t[-2:] == '00' else two(t[-2:])))
    return out


def tokens(s):
    """[(word as compared, the word as written)], one entry per spoken word; numbers come as lists of readings"""
    s = s.replace('’', "'").replace('‘', "'")
    return [(w, raw) for raw in re.split(r'[\s—–]+|(?<=[A-Za-z])-(?=[A-Za-z])|…', s) if raw for w in [raw.lower().strip('.,;:?!"“”()\'…')] if re.search(r'[a-z0-9]', w)]


def flat(tk, pick):
    out, k = [], 0
    for w, raw in tk:
        if re.search(r'\d', w):
            r = readings(w); w = r[pick[k] % len(r)]; k += 1
        out += [(x, raw) for x in w.split()]
    big = ('hundred', 'thousand')                              # "a hundred and seventy" = "one hundred seventy"
    out = [('one', r) if x == 'a' and i + 1 < len(out) and out[i + 1][0] in big else (x, r) for i, (x, r) in enumerate(out)]
    return [(x, r) for i, (x, r) in enumerate(out) if not (x == 'and' and i and out[i - 1][0] in big)]


def compare(script, heard):
    a, b = tokens(script), tokens(heard)
    na, nb = (sum(bool(re.search(r'\d', w)) for w, _ in t) for t in (a, b))
    best = None
    for pick in itertools.islice(itertools.product(range(3), repeat=na + nb), 729):
        A, B = flat(a, pick[:na]), flat(b, pick[na:])
        ops = [o for o in difflib.SequenceMatcher(a=[x for x, _ in A], b=[x for x, _ in B], autojunk=False).get_opcodes()]
        e = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in ops if op != 'equal')
        if best is None or e < best[0]: best = (e, A, B, ops)
        if e == 0: break
    return best


def decode(f, sr):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-af', 'pan=mono|c0=c0', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)


def residual(x, sr, p=24):
    """What is left of the sound after predicting each sample from the 24 before it: a voice is predictable, a click is not."""
    n, hop = int(.03 * sr), int(.015 * sr); e = np.zeros(len(x)); win = np.hanning(n)
    for s in range(0, len(x) - n, hop):
        r = np.fft.irfft(np.abs(np.fft.rfft(x[s:s + n] * win, 2 * n)) ** 2)[:p + 1]
        if r[0] < 1e-9: continue
        R = r[np.abs(np.arange(p)[:, None] - np.arange(p))]; R[np.diag_indices(p)] *= 1.0001
        a = np.linalg.solve(R, r[1:]); m0, m1 = s + n // 2 - hop // 2, s + n // 2 + hop // 2 + 1; seg = x[m0 - p:m1]
        e[m0:m1] = (seg - np.convolve(seg, np.concatenate([[0], a]))[:len(seg)])[p:]
    return np.abs(e)


def click(x, sr):
    """(how far the sharpest spike stands above the sound 1.5 to 12 ms on both sides of it, when). Clean takes reach 9; a click is above 10."""
    e = residual(x, sr); w = int(.0005 * sr); N = len(e) // w; pk = e[:N * w].reshape(N, w).max(1); floor = np.abs(x).max() * 10 ** (-50 / 20); best = (0.0, 0.0)
    for i in range(24, N - 24):
        if pk[i] >= floor and pk[i] >= pk[i - 1] and pk[i] >= pk[i + 1]:
            best = max(best, (float(pk[i] / max(pk[i - 24:i - 2].max(), pk[i + 3:i + 25].max(), floor / 4)), i * w / sr))
    return best


def shape(x, sr):
    """phrases between pauses, and the pauses: [(start, end, level dB)], [(start, length)]"""
    h = sr // 100; n = len(x) // h; r = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9; d = 20 * np.log10(r)
    speech = np.percentile(d, 85); on = d > speech - 30
    runs = [(k, len(list(g))) for k, g in itertools.groupby(on)]; t = 0; ph, pa = [], []
    for k, c in runs:
        if not k and c >= 12 and 0 < t and t + c < n: pa.append((t / 100, c / 100))
        t += c
    edges = [0.0] + [v for s, l in pa for v in (s, s + l)] + [n / 100]
    for s, e in zip(edges[::2], edges[1::2]):
        q = d[int(s * 100):int(e * 100)]; q = q[q > speech - 20]
        if len(q) >= 30: ph.append((s, e, float(10 * np.log10((10 ** (q / 10)).mean()))))
    return ph, pa


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dir', nargs='?', default=str(ROOT / 'out/vo/lines')); ap.add_argument('--rows', default=''); ap.add_argument('--model', default='small.en')
    a = ap.parse_args(); D = Path(a.dir); lines = json.load(open(D / 'lines.json', encoding='utf-8')); pick = [x for x in a.rows.split(',') if x]
    lines = [l for l in lines if not pick or l['id'] in pick]
    from faster_whisper import WhisperModel
    m = WhisperModel(a.model, device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('OMP_NUM_THREADS', '2')))
    report, look, errs, total, levels = [], [], 0, 0, []
    for l in lines:
        segs, _ = m.transcribe(decode(D / l['file'], 16000), beam_size=5, language='en', vad_filter=False, condition_on_previous_text=False, word_timestamps=True)
        segs = list(segs); heard = ' '.join(s.text.strip() for s in segs); words = [w for s in segs for w in s.words]
        e, A, B, ops = compare(l['spoken'], heard); errs += e; total += len(A)
        diffs = [(' '.join(x for x, _ in A[i1:i2]), ' '.join(x for x, _ in B[j1:j2])) for op, i1, i2, j1, j2 in ops if op != 'equal']
        x = decode(D / l['file'], 24000).astype(float); c, at = click(x, 24000); ph, pa = shape(x, 24000)
        near = lambda t: min(words, key=lambda w: abs(w.end - t)).word.strip() if words else '?'      # roughly: its word times are loose
        rests = [{'at': round(t, 2), 'length': round(n, 2), 'after': near(t)} for t, n in pa]
        marks = len(re.findall(r'[.,;:?!…—–](?=[”"’)]*\s)', l['spoken']))
        lev = [p[2] for p in ph]; levels += lev
        rep = {'id': l['id'], 'heard': heard, 'differences': diffs, 'wpm': round(l['words'] / l['duration'] * 60), 'click': round(c, 1), 'pauses': rests,
               'phrase_levels_db': [round(v, 1) for v in lev], 'word_times': [[w.word.strip(), round(float(w.start), 2), round(float(w.end), 2)] for w in words]}
        report.append(rep)
        print(f"{l['id']:6s}{'word for word' if not diffs else str(len(diffs)) + ' difference(s)':16s}{rep['wpm']:4d} wpm   pauses "
              + (', '.join(f"{r['length']:.2f}" for r in rests) or 'none'), flush=True)
        look += [f"{l['id']} the script has “{p}”, heard “{q}”" for p, q in diffs]
        long = [r for r in rests if r['length'] >= .2]
        if len(long) > marks: look.append(f"{l['id']} {len(long)} pauses for {marks} marks in the text: " + ', '.join(f"{r['length']:.2f} s at {r['at']:.1f} (near “{r['after']}”)" for r in long))
        if c > 10: look.append(f"{l['id']} a click at {at:.2f} s (stands {c:.0f} times above the sound round it)")
        if max(abs(x[0]), abs(x[-1])) > .002 or np.abs(x).max() > .99: look.append(f"{l['id']} the take starts or ends abruptly, or clips")
        if lev and max(lev) - min(lev) > 5: look.append(f"{l['id']} phrase levels differ by {max(lev) - min(lev):.1f} dB")
    print(f'word error rate {errs / max(1, total):.3f} over {total} words; phrases between {min(levels):.1f} and {max(levels):.1f} dB (spread {np.std(levels):.1f})')
    for s in look: print('LOOK', s)
    json.dump({'word_error_rate': round(errs / max(1, total), 4), 'model': a.model, 'lines': report}, open(D / 'words.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
