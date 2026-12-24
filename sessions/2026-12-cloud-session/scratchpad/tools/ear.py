"""describe / match many files with one model load.
python ear.py describe f1 f2 ...      |  python ear.py match "text" --alts "a" "b" -- f1 f2 ...  | python ear.py real f1 ..."""
import sys, json, os
os.environ.setdefault('EARSHOT_THREADS', '2')
from earshot import api
mode = sys.argv[1]
if mode == 'describe':
    for f in sys.argv[2:]:
        r = api.describe(f, top=6)
        def short(v):
            if isinstance(v, dict): return {k: short(x) for k, x in list(v.items())[:8]}
            if isinstance(v, list): return [short(x) for x in v[:6]]
            if isinstance(v, float): return round(v, 3)
            return v
        print('==', os.path.basename(f)); print(json.dumps(short(r), ensure_ascii=False)[:1800])
elif mode == 'match':
    text = sys.argv[2]; rest = sys.argv[3:]
    alts, files = [], rest
    if '--alts' in rest:
        i = rest.index('--alts'); j = rest.index('--')
        alts = rest[i + 1:j]; files = rest[j + 1:]
    for f in files:
        r = api.match(f, text, alts=alts or None)
        keep = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if not isinstance(v, (list, dict))}
        ch = r.get('choice') or r.get('forced_choice') or r.get('alts')
        print('==', os.path.basename(f), json.dumps(keep, ensure_ascii=False)[:600], json.dumps(ch, ensure_ascii=False)[:600] if ch else '')
elif mode == 'real':
    for f in sys.argv[2:]:
        r = api.realness(f)
        keep = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if not isinstance(v, (list, dict))}
        print('==', os.path.basename(f), json.dumps(keep, ensure_ascii=False)[:700])
