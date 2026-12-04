"""Captions and chapters for upload, from the script and the timed words.

  python3 tools/make_captions.py
      -> publish/how_we_make_films.en.srt and .vtt (one caption per spoken line, split in two where a line is long),
         publish/chapters.txt (YouTube chapters: the cold open at 0:00, then each chapter at its first word).
      The films' own lines that play with their sound in the clips are captioned too, the speaker named first (CLIP_LINES,
      by source film and source seconds, placed from out/inserts.json).

The script (audio/vo/script.json) has the words as written; audio/vo/words.json has the words as heard, with times.
Each chapter's script words are lined up with its heard words (difflib on lowered words); a script word with no heard
partner takes its time from its neighbours. So a caption shows the script's spelling at the voice's timing.
"""
import difflib, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAXLEN, MINDUR = 84, 1.2


def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))


def ts(t, sep=','):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h:02d}:{m:02d}:{int(s):02d}{sep}{int(round((s - int(s)) * 1000)):03d}'


def split(text):
    """One caption, or two where the line is long: at the punctuation nearest the middle, else at the middle space."""
    if len(text) <= MAXLEN:
        return [text]
    mid = len(text) / 2
    cuts = [m.end() for m in re.finditer(r'[,;:.!?] ', text)] or [m.end() for m in re.finditer(r' ', text)]
    c = min(cuts, key=lambda i: abs(i - mid))
    return [text[:c].strip(), text[c:].strip()]


# The films' own lines that play with their own sound (out/inserts.json, audio: true), with the speaker named first, as film
# subtitles do: (clip name, the line's start and end in the clip's source, the caption). A caption is shown only where its line
# falls inside a sounding insert of that clip, so the same line played twice is captioned twice.
# the films' own lines and sounds, by source film and source seconds: any clip that plays that span with its sound gets the caption
FINAL, VOICES = 'D-WORD_final_v4_old-voices.mp4', 'D-WORD_voices_before_after.mp4'
CLIP_LINES = [
    (FINAL, 20.85, 21.75, '♪ The D-Word! ♪'),
    (FINAL, 116.44, 119.99, 'Announcer: We sincerely apologize for the continued survival of humanity.'),
    (FINAL, 175.58, 176.43, 'Stan: Fuck you both.'),
    (FINAL, 176.75, 178.30, '[laughter]'),
    (FINAL, 178.36, 181.17, '[muted trumpet sting]'),
    (FINAL, 263.60, 264.55, 'Karen: Jesus Christ.'),
    (FINAL, 265.20, 266.15, "Karen: That's depressing."),
    (FINAL, 274.38, 278.59, '♪ solo piano ♪'),
    (FINAL, 440.50, 441.00, "Stan: I don't know."),
    (VOICES, 12.65, 13.78, 'Stan (new voice): Anything that needs doing?'),
    (VOICES, 10.58, 11.53, 'Stan (old voice): Anything that needs doing?'),
]


def clip_captions():
    p = os.path.join(ROOT, 'out/inserts.json')
    if not os.path.exists(p):
        print('no out/inserts.json (node tools/inserts.js): the films\' own lines are not captioned'); return []
    out = []
    for ins in json.load(open(p))['inserts']:
        if not ins['audio']:
            continue
        for src, s0, s1, text in CLIP_LINES:
            a, b = ins['t0'] + s0 - ins['srcIn'], ins['t0'] + s1 - ins['srcIn']
            if ins['src'].endswith(src) and a < ins['t1'] and b > ins['t0']:
                if min(b, ins['t1']) - max(a, ins['t0']) < 0.6 * (s1 - s0) and not text.startswith(('♪', '[')):
                    continue                                   # a line mostly cut off is not captioned
                out.append([max(a, ins['t0']), min(b, ins['t1']), text])
    return out


def main():
    S = json.load(open(os.path.join(ROOT, 'audio/vo/script.json')))
    W = json.load(open(os.path.join(ROOT, 'audio/vo/words.json')))['words']
    L = json.load(open(os.path.join(ROOT, 'audio/vo/lines.json')))['lines']
    caps, chapters = [], [(0.0, 'Two films')]
    for ch in L:
        heard = [w for w in W if w['chapter'] == ch['id']]
        lines = [l for l in S['lines'] if 'C%02d' % l['chapter'] == ch['id']]
        want, owner = [], []
        for k, l in enumerate(lines):
            for w in l['text'].replace('—', ' ').split():
                want.append(w); owner.append(k)
        t0 = [None] * len(want); t1 = [None] * len(want)
        sm = difflib.SequenceMatcher(a=[norm(h['w']) for h in heard], b=[norm(w) for w in want], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    t0[j1 + k], t1[j1 + k] = heard[i1 + k]['t0'], heard[i1 + k]['t1']
            elif tag == 'replace' and i2 > i1 and j2 > j1:           # "$102" heard for "a hundred and two dollars": share the span
                a, b = heard[i1]['t0'], heard[i2 - 1]['t1']
                for k in range(j2 - j1):
                    t0[j1 + k] = a + (b - a) * k / (j2 - j1); t1[j1 + k] = a + (b - a) * (k + 1) / (j2 - j1)
        for j in range(len(want)):                                    # fill the gaps from the neighbours
            if t0[j] is None:
                p = next((t1[i] for i in range(j - 1, -1, -1) if t1[i] is not None), ch['start'])
                n = next((t0[i] for i in range(j + 1, len(want)) if t0[i] is not None), ch['end'])
                t0[j], t1[j] = p, n
        title = lines[0].get('chapter_title', ch['id'])
        chapters.append((t0[0], title))
        for k, l in enumerate(lines):
            idx = [j for j in range(len(want)) if owner[j] == k]
            a, b = t0[idx[0]], t1[idx[-1]]
            parts = split(l['text'])
            if len(parts) == 1:
                caps.append([a, b, parts[0]])
            else:
                n1 = len(parts[0].split()); m = t0[idx[min(n1, len(idx) - 1)]]
                caps.append([a, m, parts[0]]); caps.append([m, b, parts[1]])
    caps += clip_captions(); caps.sort(key=lambda c: c[0])
    for i, c in enumerate(caps):                                      # hold at least MINDUR, never into the next caption
        nxt = caps[i + 1][0] if i + 1 < len(caps) else c[1] + 2
        c[1] = min(max(c[1] + 0.15, c[0] + MINDUR), nxt - 0.04)

    def rows(text):
        if len(text) <= 42:
            return text
        mid = len(text) / 2; sp = [m.start() for m in re.finditer(' ', text)]
        c = min(sp, key=lambda i: abs(i - mid))
        return text[:c] + '\n' + text[c + 1:]
    os.makedirs(os.path.join(ROOT, 'publish'), exist_ok=True)
    with open(os.path.join(ROOT, 'publish/how_we_make_films.en.srt'), 'w') as f:
        for i, (a, b, t) in enumerate(caps, 1):
            f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{rows(t)}\n\n')
    with open(os.path.join(ROOT, 'publish/how_we_make_films.en.vtt'), 'w') as f:
        f.write('WEBVTT\n\n')
        for a, b, t in caps:
            f.write(f'{ts(a, ".")} --> {ts(b, ".")}\n{rows(t)}\n\n')
    with open(os.path.join(ROOT, 'publish/chapters.txt'), 'w') as f:
        for t, title in chapters:
            f.write(f'{int(t // 60)}:{int(t % 60):02d} {title}\n')
    short = [(b - a) for a, b, _ in caps if b - a < 1.0]
    print(f'{len(caps)} captions ({len(short)} under 1 s), {len(chapters)} chapters')


if __name__ == '__main__':
    main()
