#!/usr/bin/env python3
"""Post checked critiques: write each to coordination/critiques/<file> and append a REPLY to coordination/lead.md.
Usage: post_crits.py <workflow output json | result list json> <HH:MM>"""
import json, sys, re, os
ROOT = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
src, hhmm = sys.argv[1], sys.argv[2]
d = json.load(open(src))
res = d['result'] if isinstance(d, dict) and 'result' in d else d
if isinstance(res, str): res = json.loads(res)
def cut(s, n):
    s = s.strip()
    if len(s) <= n: return s
    k = max(s.rfind('. ', 0, n), s.rfind('.\n', 0, n))
    return (s[:k + 1] if k > n * 0.5 else s[:n].rstrip() + '…')
NAMES = ['composition', 'lighting', 'materials', 'set_dressing', 'grounding_scale', 'cast', 'story_read', 'technical']
out = []
for r in res:
    c = r.get('critique')
    if not c: print('no critique for', r.get('id')); continue
    json.dump(c, open(os.path.join(ROOT, r['file']), 'w'), indent=1, ensure_ascii=False)
    sc = c['scores']; mean = sum(sc[k] for k in NAMES) / len(NAMES); lo = min(sc[k] for k in NAMES)
    low = ', '.join(k for k in NAMES if sc[k] == lo)
    fmt = lambda v: ('%g' % v)
    head = f"### 2026-11-28 {hhmm} UTC · REPLY {r['id']} · {r['stage']}\n"
    head += (f"Critique `{r['file']}` (checked by a second reader against the frames): **mean {round(mean, 2):g}, lowest {fmt(lo)}** ({low}); "
             f"pro level: {'yes' if c['pro_level'] else 'no'}. Scores: " + ', '.join(f"{k} {fmt(sc[k])}" for k in NAMES) + '.\n\n')
    body = cut(c['verdict'], 1800) + '\n\n'
    body += "Your questions are answered one by one in the file (`answers`). The fixes, highest priority first:\n"
    fx = sorted(c['fixes'], key=lambda f: f.get('priority', 9))
    for f in fx[:8]:
        cam = f" `{f['camera']}`" if f.get('camera') else ''
        body += f"- P{f.get('priority', '?')}{cam}: {cut(f['problem'], 420)} **Fix:** {cut(f['fix'], 520)}\n"
    if len(fx) > 8: body += f"- … {len(fx) - 8} more in the file.\n"
    out.append(head + body)
with open(os.path.join(ROOT, 'coordination/lead.md'), 'a') as fh:
    for o in out: fh.write('\n' + o)
print('posted', [r['id'] for r in res if r.get('critique')])
