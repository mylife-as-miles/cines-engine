#!/usr/bin/env python3
"""Put seconds on a script. Usage: python3 script/tools/clock.py script/script.json [--write]

The rule was fitted on the 53 narrator takes of 521 Days Missing (same voice, same pace): it is right to about a third of a
second a line. Rows that already carry "sec" and are not narrator rows (real voices, breaths, the title) keep it. "after" is
the silence after a line; without it a line gets 0.45 s."""
import json, re, sys
p = sys.argv[1]; d = json.load(open(p, encoding='utf8'))
def read_time(s):
    s = re.sub(r'\d', 'xxxx', s); letters = len(re.sub(r'[^A-Za-z]', '', s))
    return max(0.6, -0.17 + .0758 * letters + .2077 * len(re.findall(r'[.?!…]["”’]?\s', s)) + .2039 * len(re.findall(r'[,;:]["”’]?\s', s)))
t = 0; ch = None; tot = {}; words = {'n': 0, 'v': 0}; gap = 0; longest = (0, '', '')
for r in d['rows']:
    if r.get('chapter_start'): ch = r['chapter_start']; tot[ch] = [t, 0, 0]
    k = r['kind']
    if k in 'nq': r['sec'] = round(read_time(r['say']) + r.get('after', .45), 1)
    w = len(r['say'].split()) if k in 'nqv' else 0
    words['v' if k == 'v' else 'n'] += w; tot[ch][1] += r['sec']; tot[ch][2] += w if k != 'v' else 0
    r['_t'] = t; t += r['sec']
    gap = 0 if k == 'v' else gap + r['sec']
    if gap > longest[0]: longest = (gap, r['id'], ch)
m = lambda s: '%d:%02d' % (int(s) // 60, int(s) % 60)
for c, (a, b, w) in tot.items(): print('%-20s starts %5s  runs %5s  narrator %4d words' % (c, m(a), m(b), w))
print('total %s   narrator %d words   real voices %d words' % (m(t), words['n'], words['v']))
print('longest stretch without a real voice: %.0f s, ending at row %s' % longest[:2])
if '--clock' in sys.argv:
    for r in d['rows']: print(m(r['_t']), r['id'], r['kind'], r['say'][:110])
for r in d['rows']: r.pop('_t', None)
if '--write' in sys.argv: open(p, 'w', encoding='utf8').write('{\n "title": %s,\n "by": %s,\n "note": %s,\n "rows": [\n%s\n ]\n}\n' % (json.dumps(d['title'], ensure_ascii=False), json.dumps(d['by'], ensure_ascii=False), json.dumps(d['note'], ensure_ascii=False, indent=2).replace('\n', '\n '), ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in d['rows'])))
