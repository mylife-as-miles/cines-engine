#!/usr/bin/env python3
"""script.json -> a page anyone can read. Usage: python3 script/tools/script_md.py script/script.json script/THE_SCRIPT.md"""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf8')); t = 0; out = ['# %s' % d['title'], '', 'Made from `script.json` by `tools/script_md.py`; change the JSON, not this page. J is the paragraph of the',
  "judge's published remarks, PA the Press Association; the rest are named in `../design/FACTS.md`.", '']
m = lambda s: '%d:%02d' % (int(s) // 60, int(s) % 60); n = 0; cell = lambda s: s.replace('|', '/')
for r in d['rows']:
    if r.get('chapter_start'): out += ['', '## %s (%s)' % (r['chapter_start'], m(t)), '', '| | Time | Heard | Seen | From |', '| --- | --- | --- | --- | --- |']
    k = r['kind']; say = r['say']
    heard = {'n': say, 'q': '*%s:* %s' % (r.get('who', ''), say), 'v': '**REAL VOICE, %s:** “%s”' % (r.get('who', ''), say.strip('“”')) if not say.startswith('(') else '**REAL VOICE, %s:** %s' % (r.get('who', ''), say), 't': '(title) **%s**' % say, 'b': '(no words)'}[k]
    out.append('| %s | %s | %s | %s | %s |' % (r['id'], m(t), cell(heard), cell(r.get('see', '')), cell(r.get('src', '')))); t += r['sec']
    n += len(say.split()) if k in 'nq' else 0
out.insert(5, '**%s, %d narrated words, %d real voices.**' % (m(t), n, sum(r['kind'] == 'v' for r in d['rows']))); open(sys.argv[2], 'w', encoding='utf8').write('\n'.join(out) + '\n'); print(out[5])
