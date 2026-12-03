#!/usr/bin/env python3
"""Parse the author's script PDF (out/src/script.pdf, not in git) into design/script/script.json and SCRIPT.md.

    python3 tools/parse_script.py

One narration line per script paragraph, ids CC.NN (chapter 01-12, paragraph 01..). The words are the author's,
unchanged. The survivor's name is never written: one source link in the PDF carries it in its address, so that source
is listed here by outlet, title and date only.
"""
import json, re, subprocess

PDF = 'out/src/script.pdf'
END = ('.', '?', '!', ':', '”')


def page(n):
    t = subprocess.run(['pdftotext', '-f', str(n), '-l', str(n), PDF, '-'], capture_output=True, text=True).stdout
    return [l.strip() for l in t.replace('\f', '').split('\n')]


def paras(lines):
    out, cur = [], ''
    for l in lines:
        if not l:
            continue
        cur = (cur + ' ' + l).strip()
        if l.endswith(END):
            out.append(cur); cur = ''
    if cur:
        out.append(cur)
    return out


# a wrapped line that happens to end a sentence inside a paragraph (checked against the PDF's pages): join it to the next
JOIN = {'12': ['The message reached someone who paid attention.']}


chapters = []
for pg in range(4, 16):
    L = [l for l in page(pg)]
    i = next(k for k, l in enumerate(L) if re.search(r'/ \d\d$', l))
    act, num = L[i].rsplit('/', 1)[0].strip(), L[i].rsplit('/', 1)[1].strip()
    j = next(k for k, l in enumerate(L) if l.startswith('EST.'))
    title = ' '.join(x for x in L[i + 1:j] if x)
    est = re.search(r'EST\. ([\d:]+).([\d:]+) \| (\d+)', L[j])
    v, vd, ac, sa = (L.index(x) if x in L else None for x in ('VOICEOVER', 'VISUAL DIRECTION', 'AUDIO / CUTTING', None))
    sa = next(k for k, l in enumerate(L) if l.startswith('SOURCE ANCHORS'))
    ps, merged = paras(L[v + 1:vd]), []
    for p_ in ps:
        if merged and any(merged[-1].endswith(j) for j in JOIN.get(num, [])):
            merged[-1] += ' ' + p_
        else:
            merged.append(p_)
    chapters.append({
        'chapter': num, 'act': act, 'title': title, 'est_in': est.group(1), 'est_out': est.group(2), 'words': int(est.group(3)),
        'lines': None,
        'visual_direction': ' '.join(x for x in L[vd + 1:ac] if x), 'audio_cutting': ' '.join(x for x in L[ac + 1:sa] if x),
        'source_anchors': L[sa].replace('SOURCE ANCHORS', '').strip(),
    })
    chapters[-1]['lines'] = [{'id': f'{num}.{k + 1:02d}', 'text': p_} for k, p_ in enumerate(merged)]
n = sum(len(c['lines']) for c in chapters); w = sum(len(l['text'].split()) for c in chapters for l in c['lines'])
json.dump({'title': '521 Days Missing', 'research_cutoff': '2026-11-07', 'chapters': chapters}, open('design/script/script.json', 'w'), indent=1, ensure_ascii=False)
# narration lines in the form the voice tool reads
json.dump([{'chapter': c['chapter'], 'index': k + 1, 'id': l['id'], 'text': l['text'], 'pause_after': 0.45}
           for c in chapters for k, l in enumerate(c['lines'])], open('audio/vo/lines_in.json', 'w'), indent=1, ensure_ascii=False)
md = ['# 521 Days Missing: the script', '',
      'The author\'s script (PDF of 3 December 2026; research cutoff 7 November 2026), parsed by `tools/parse_script.py`: one',
      'narration line per paragraph, words unchanged. Line ids are `chapter.paragraph`. The directions are the script\'s own;',
      'where they differ from the author\'s standing rules (`design/DECISIONS.md`), the rules win.', '']
for c in chapters:
    md += [f"## {c['chapter']} {c['title']}", '', f"*{c['act']} · est. {c['est_in']}-{c['est_out']} · {c['words']} words*", '']
    md += [f"- `{l['id']}` {l['text']}" for l in c['lines']]
    md += ['', f"**Visual direction (script):** {c['visual_direction']}", '', f"**Audio / cutting (script):** {c['audio_cutting']}", '',
           f"**Source anchors:** {c['source_anchors']}", '']
open('design/script/SCRIPT.md', 'w').write('\n'.join(md))
print(len(chapters), 'chapters', n, 'lines', w, 'words', [len(c['lines']) for c in chapters])
