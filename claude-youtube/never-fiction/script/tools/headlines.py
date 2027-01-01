#!/usr/bin/env python3
"""The count behind row 4.14. Usage: python3 script/tools/headlines.py design/headlines.json design/HEADLINES.md

headlines.json holds every English news headline about the case that came up in the searches made for this film, each wording
once, as [headline, [sites]]. This counts how many have the name of the television show in them and how many have Maria's name,
and writes the list out so that anybody can check it."""
import json, re, sys
rows = json.load(open(sys.argv[1], encoding='utf8'))
show = re.compile(r'dexter', re.I); her = re.compile(r'maria|saceanu', re.I)
S = [r for r in rows if show.search(r[0])]; M = [r for r in rows if her.search(r[0])]
both = [r for r in M if show.search(r[0])]; neither = [r for r in rows if r not in S and r not in M]
n = len(rows); pc = lambda a: '%.1f%%' % (100 * a / n)
out = ['# The headline count (row 4.14)', '',
       '**%d English headlines. %d name the show (%s). %d name Maria (%s).** %d name both, %d name neither.' % (n, len(S), pc(len(S)), len(M), pc(len(M)), len(both), len(neither)), '',
       'How it was made: every result of every web search done for this film, up to 1 January 2027, was collected by script. Kept:',
       'news headlines in English about this case, each wording counted once however many sites carried it. Left out: videos and social',
       'posts, pages of the police, the court, the prosecutors, the barristers and campaign groups, other languages, other cases,',
       'general pieces about the show whose headline does not mention this murder (three of them, all with the show in the headline), and',
       'any page whose headline we only know from its address. Small sites that rewrite the news are in; without them her share is',
       'lower still. Count again before release: `python3 script/tools/headlines.py design/headlines.json design/HEADLINES.md`', '',
       '| Headline | The show | Maria | Seen on |', '| --- | --- | --- | --- |']
for r in sorted(rows, key=lambda r: (not her.search(r[0]), re.sub(r'[^a-z0-9 ]', '', r[0].lower()))):
    out.append('| %s | %s | %s | %s |' % (r[0].replace('|', '/'), 'yes' if show.search(r[0]) else '', '**yes**' if her.search(r[0]) else '', ', '.join(r[1][:2]) + (' and %d more' % (len(r[1]) - 2) if len(r[1]) > 2 else '')))
open(sys.argv[2], 'w', encoding='utf8').write('\n'.join(out) + '\n'); print(out[2])
