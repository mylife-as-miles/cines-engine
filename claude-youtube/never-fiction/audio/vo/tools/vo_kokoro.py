"""The narrator: Kokoro (hexgrad/Kokoro-82M, Apache-2.0), voice am_michael, speed 1.0. Runs on this machine, free.

    ~/venv-voice/bin/python audio/vo/tools/vo_kokoro.py                       every narrator row of script/script.json
    ~/venv-voice/bin/python audio/vo/tools/vo_kokoro.py --rows 0.01,0.03      only these rows
        --script FILE     another script file (the same "rows": id, kind, say, after)
        --out DIR         where the takes go (default out/vo/lines)
        --also 2.11,3.08  rows of kind v that the narrator must read because the real recording never reached us
        --again           record again even if nothing changed (the old take is kept in DIR/old)
        --take N          another take of the same words: same timing, a slightly different grain
        --join NAME       lay the chosen rows end to end with their real pauses: DIR/NAME.wav and DIR/NAME.timing.json
        --dry             record nothing: print the names, guessed words and numbers in the rows, and how each will be said

Carried over from 521 Days Missing, with the faults found there put right:
- It reads the live script, rows of kind n (narrator) and q (written words the narrator reads), one take per row.
- A row is recorded again only if its words, or the way one of its names is said, have changed. Its old take goes to DIR/old, never lost.
- lines.json keeps every row, not only the ones of the last run.
- The same row gives the same take, sample for sample, on the same machine: the voice's noise starts from the row's id.
- Possessives ("Maria's") take the right ending; a bare hint followed by 's would say "Marius".
- A word the front end had to guess, and digits it may misread, are printed: look at them before trusting the take.

The words are spoken exactly as the script has them. SAY changes how a name is said, never which word is said.
Files: DIR/<chapter>_<nn>.wav, 24 kHz mono 16-bit as the voice makes them (audio/tools/mix.py resamples to 48 kHz).
"""
import argparse, json, re, sys, time, warnings, zlib
from pathlib import Path
warnings.filterwarnings('ignore')
import numpy as np
import soundfile as sf
import torch
from kokoro import KModel, KPipeline

ROOT = Path(__file__).resolve().parents[3]
REPO, VOICE, SPEED, SR, GAP = 'hexgrad/Kokoro-82M', 'am_michael', 1.0, 24000, 0.45

# Every name that has been checked by ear-model, in misaki's letters (A = ay, I = eye, O = oh, ʧ = ch, ˈ before the stressed
# syllable). What each was before the hint, and what two recognisers heard, is in audio/vo/VOICE.md.
SAY = {
    'Maria': 'məɹˈiə',               # muh-REE-uh. Without the hint: MAH-ree-uh
    'Saceanu': 'səʧˈɑnˈu',           # suh-CHAH-noo. Without: say-SAH-noo. With ˌu the last sound weakened to "noh"
    'Săceanu': 'səʧˈɑnˈu',
    'Ina': 'ˈinə',                   # EE-nuh. Without: in-AY
    'Suci': 'sˈuʧ',                  # SOOCH. Without: SOO-sigh
    'Emi': 'ˈɛmi',                   # EM-ee
    'Tividale': 'tˈɪvɪdˌAl',         # TIV-i-dale
    'Redditch': 'ɹˈɛdɪʧ',            # RED-itch
    'Worcester': 'wˈʊstəɹ',          # WUSS-ter
    'Worcestershire': 'wˈʊstəɹʃəɹ',  # WUSS-ter-shur. Without: WUSS-ter-sheer
    'Wolverhampton': 'wˌʊlvəɹhˈæmptᵊn',   # wul-ver-HAMP-tun. Without: the stress falls on WUL
    'Birmingham': 'bˈɜɹmɪŋəm',       # BUR-ming-um, the English city. Without: BUR-ming-am
    'Micra': 'mˈIkɹə',               # MY-kruh. Without: MICK-ruh
    'Nissan': 'nˈɪsæn',              # NISS-an
    'Airbnb': 'ˈɛɹbˌiᵊnbˌi',         # AIR-bee-en-bee. Without: "airbnb" run together, heard as "Arabim"
    'allege': 'əlˈɛdʒ', 'alleged': 'əlˈɛdʒd',   # from 521 Days Missing: the plain reading loses its last sound
}
NOTES = json.load(open(ROOT / 'audio/vo/delivery.json', encoding='utf-8')) if (ROOT / 'audio/vo/delivery.json').exists() else {}
PAIR = re.compile(r"\b(%s)(['’]s)?(?!\w)" % '|'.join(sorted(map(re.escape, SAY), key=len, reverse=True)))


def hint(m):
    ph = SAY[m[1]]
    if m[2]:
        ph += 'ᵻz' if ph[-1] in 'szʃʒʧʤ' else 's' if ph[-1] in 'ptkfθ' else 'z'
    return f'[{m[0]}](/{ph}/)'


ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen ' \
       'eighteen nineteen'.split()
TENS = '- - twenty thirty forty fifty'.split()


def clock(m):
    """12.50am -> twelve fifty in the morning; 3.42 -> three forty-two; 1.05am -> one oh five in the morning"""
    h, mi, half = int(m[1]), int(m[2]), (m[3] or '').lower()
    if h > 23 or mi > 59:
        return m[0]
    two = ONES[mi] if mi < 20 else TENS[mi // 10] + ('-' + ONES[mi % 10] if mi % 10 else '')
    s = ONES[h] if h < 20 else TENS[2] + '-' + ONES[h - 20] if h > 20 else 'twenty'
    s += ' ' + ("o'clock" if mi == 0 and not half else '' if mi == 0 else 'oh ' + two if mi < 10 else two)
    when = {'a': ' in the morning', 'p': ' at night' if h in (10, 11) else ' in the evening' if 5 <= h < 10 else ' in the afternoon'}
    return s.strip() + when.get(half[:1], '')


def spoken(text):
    """Digits the front end reads wrongly ("twelve point five am", "nine hundred ninety-nine"), written as they are said."""
    text = re.sub(r'(?<![\w.£$€])(\d{1,2})[.:](\d\d)(?:\s?([apAP])(?:\.[mM]\.(?=\s+[a-z])|\.?[mM]\b))?'      # a full stop after it stays
                  r'(?![\w%])(?!\s?(?:kg|km|cm|mm|m|g|miles?|met|kilo|gram|percent|per cent|million|billion|pounds)\b)', clock, text)
    return re.sub(r'\b999\b', 'nine nine nine', text)


def sent_in(text):
    """exactly what the voice is given: numbers in words, names with their hints"""
    return PAIR.sub(hint, spoken(text))


def delivery(row):
    """A row's pieces: [text, seconds of silence, text...]. audio/vo/delivery.json may cut a row into pieces or change its punctuation,
    never its words: if the script's words have moved on, the note is not used. Returns (pieces, whether a note was left out)."""
    note = NOTES.get(row['id'])
    if not note:
        return [row['say']], False
    bare = lambda t: re.sub(r'\W', '', re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', t)).lower()
    same = bare(' '.join(p for p in note['pieces'] if isinstance(p, str))) == bare(row['say'])
    return (note['pieces'] if same else [row['say']]), not same


def as_sent(pieces):
    return ' '.join(sent_in(p) if isinstance(p, str) else f'({p} s)' for p in pieces)


def trim(x):
    """20 ms before and 80 ms after the sound above peak -48 dB, 10 ms edges: the last film's rule."""
    i = np.where(np.abs(x) > np.abs(x).max() * 10 ** (-48 / 20))[0]
    o = x[max(0, i[0] - int(.02 * SR)):min(len(x), i[-1] + int(.08 * SR))].copy()
    f = min(len(o) // 4, int(.01 * SR))
    o[:f] *= np.linspace(0, 1, f); o[-f:] *= np.linspace(1, 0, f)
    return o


class Narrator:
    def __init__(self):
        self.pipe = KPipeline(lang_code='a', model=KModel(repo_id=REPO).eval(), repo_id=REPO)

    def say(self, pieces, seed='0'):
        """(the trimmed audio, its phonemes, the words the front end had to guess)"""
        torch.manual_seed(zlib.crc32(seed.encode()))
        out, phon, guessed = [], [], []
        for p in pieces:
            if not isinstance(p, str):
                out.append(np.zeros(int(round(p * SR)), np.float32))
                continue
            parts = []
            for r in self.pipe(sent_in(p), voice=VOICE, speed=SPEED, split_pattern=None):
                parts.append(r.audio.detach().cpu().numpy().astype(np.float32)); phon.append(r.phonemes)
                guessed += [f'{t.text} = {t.phonemes}' for t in r.tokens if re.search(r'[A-Za-z]', t.text)
                            and getattr(t._, 'rating', None) is not None and t._.rating <= 2]
            out.append(trim(np.concatenate(parts)))
        return np.concatenate(out), ' | '.join(phon), guessed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--script', default=str(ROOT / 'script/script.json')); ap.add_argument('--out', default=str(ROOT / 'out/vo/lines'))
    ap.add_argument('--rows', default=''); ap.add_argument('--also', default=''); ap.add_argument('--again', action='store_true')
    ap.add_argument('--take', default='1'); ap.add_argument('--join'); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    split = lambda s: [x.strip() for x in s.split(',') if x.strip()]
    every = json.load(open(a.script, encoding='utf-8'))['rows']
    order = [r['id'] for r in every]
    unknown = [i for i in split(a.rows) + split(a.also) if i not in order]
    if unknown:
        sys.exit(f'not in the script: {", ".join(unknown)}')
    rows = [r for r in every if r['say'].strip() and (r['kind'] in 'nq' or r['id'] in split(a.also) + split(a.rows))
            and (not a.rows or r['id'] in split(a.rows))]
    if a.dry:
        pipe, seen = KPipeline(lang_code='a', model=False, repo_id=REPO), {}
        for r in rows:
            for g in pipe(sent_in(r['say']), voice=None, split_pattern=None):
                for t in g.tokens:
                    w = re.sub(r"['’]s$", '', t.text)
                    why = ('checked' if w in SAY else 'GUESSED' if (t._.rating or 9) <= 2 else 'digits' if re.search(r'\d', w)
                           else 'name, not checked' if t.tag in ('NNP', 'NNPS') else '')
                    if why and re.search(r'\w', w):
                        seen.setdefault((why, t.text, t.phonemes), []).append(r['id'])
        for (why, w, ph), ids in sorted(seen.items()):
            print(f'{why:18s}{w:18s}{ph:22s}{", ".join(dict.fromkeys(ids))}')
        return
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    book = out / 'lines.json'
    done = {r['id']: r for r in json.load(open(book, encoding='utf-8'))} if book.exists() else {}
    voice, look, t0, made = None, [], time.time(), 0.0
    for r in rows:
        name = r['id'].replace('.', '_') + '.wav'
        f, old = out / name, done.get(r['id'])
        pieces, stale = delivery(r)
        sent = as_sent(pieces)
        if stale:
            look.append(f"{r['id']} its words have changed, so its note in audio/vo/delivery.json was not used: rewrite it or take it out")
        if old and f.exists() and not a.again and (old['sent'], old['take'], old['voice'], old['speed']) == (sent, a.take, VOICE, SPEED):
            old['pause_after'] = r.get('after', GAP)            # a changed pause needs no new take
            continue
        if f.exists():
            (out / 'old').mkdir(exist_ok=True)
            f.rename(out / 'old' / f"{f.stem}__{time.strftime('%m%d-%H%M%S', time.localtime(f.stat().st_mtime))}.wav")
        voice = voice or Narrator()
        x, phon, guessed = voice.say(pieces, f"{r['id']}/{a.take}")
        sf.write(f, x, SR, subtype='PCM_16')
        dur, n = len(x) / SR, len(spoken(r['say']).split())
        made += dur
        done[r['id']] = {'id': r['id'], 'text': r['say'], 'file': name, 'duration': round(dur, 3), 'pause_after': r.get('after', GAP),
                         'words': n, 'take': a.take, 'voice': VOICE, 'speed': SPEED, 'spoken': spoken(r['say']), 'sent': sent, 'phonemes': phon}
        print(f"{r['id']:6s}{dur:6.2f} s +{r.get('after', GAP):<5}{r['say'][:84]}", flush=True)
        look += [f"{r['id']} guessed: {g}" for g in guessed]
        if spoken(r['say']) != r['say']:
            look.append(f"{r['id']} reads as: {spoken(r['say'])}")
        elif re.search(r'\d', r['say']):
            look.append(f"{r['id']} has digits, said as: {phon}")
    json.dump(sorted(done.values(), key=lambda r: order.index(r['id']) if r['id'] in order else 10 ** 6), open(book, 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    mine = [done[r['id']] for r in rows]
    speech, gaps, words = sum(r['duration'] for r in mine), sum(r['pause_after'] for r in mine[:-1]), sum(r['words'] for r in mine)
    print(f'{len(mine)} rows, {words} words: {speech:.1f} s of speech, {words / speech * 60:.0f} words a minute; with pauses '
          f'{speech + gaps:.1f} s, {words / (speech + gaps) * 60:.0f} a minute' + (f'. Recorded {made:.1f} s in {time.time() - t0:.0f} s' if made else '. Nothing had changed'))
    gone = [i for i in done if i not in order]
    if gone:
        print('takes whose row is no longer in the script (left alone):', ', '.join(gone))
    for l in look:
        print('LOOK', l)
    if a.join:
        t, chunks, times = 0, [], []
        for k, r in enumerate(mine):
            x = sf.read(out / r['file'], dtype='float32')[0]
            g = np.zeros(int(round(r['pause_after'] * SR)) if k < len(mine) - 1 else 0, np.float32)
            times.append({'id': r['id'], 't0': round(t / SR, 3), 'dur': r['duration'], 'pause_after': r['pause_after'], 'words': r['words'], 'text': r['text']})
            chunks += [x, g]; t += len(x) + len(g)
        sf.write(out / f'{a.join}.wav', np.concatenate(chunks), SR, subtype='PCM_16')
        json.dump(times, open(out / f'{a.join}.timing.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print(f'joined: {out / a.join}.wav  {t / SR:.2f} s')


if __name__ == '__main__':
    main()
