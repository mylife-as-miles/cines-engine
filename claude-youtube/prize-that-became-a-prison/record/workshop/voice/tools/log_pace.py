import json, re, sys
V = sys.argv[1]
L = json.load(open(V + '/lines_parsed.json')); W = {'%s_%02d' % (l['chapter'], l['index']): l for l in L}
d = {}
for ln in [x for f in ('/full_run.log', '/part2_run.log') for x in open(V + f)]:
    m = re.match(r'^(\d\d)_(\d\d)\s+([\d.]+)s', ln)
    if m: d['%s_%s' % (m.group(1), m.group(2))] = float(m.group(3))
T = {'00': 160, '01': 160, '02': 160, '03': 157, '04': 157, '05': 153, '06': 150, '07': 130, '08': 126, '09': 128}
for ch in sorted({k[:2] for k in d}):
    ks = [k for k in W if k[:2] == ch]
    if any(k not in d for k in ks): print(ch, 'partial', sum(k in d for k in ks), '/', len(ks)); continue
    sp = sum(d[k] for k in ks); w = sum(len(W[k]['text'].split()) for k in ks)
    g = 0.35 * sum(1 for k in ks[:-1] if W[k]['pause_after'] == 0.35)
    print(ch, 'speech', round(sp, 1), 'words', w, 'paced wpm', round(60 * w / (sp + g), 1), 'target', T[ch])
