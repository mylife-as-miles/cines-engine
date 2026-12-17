#!/usr/bin/env python3
"""CC0 recordings for Ep02 (the child's laugh) (Freesound HQ previews): pop-test/tools/fetch_cc0.py (imported) with this
folder's paths. Run with `python3 -I` from claude-youtube/brain-dose/ep02.

    python3 -I tools/fetch_cc0_ep02.py search "shoe box lid" [N]
    python3 -I tools/fetch_cc0_ep02.py add ID [ID ...]      -> audio/sfx/sources.json, audio/gen/cc0_<id>.wav
"""
import os, sys

EP02 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.normpath(os.path.join(EP02, '..', '..', 'pop-test', 'tools')))
import fetch_cc0 as fc   # noqa: E402

fc.ROOT = EP02
fc.SRC = os.path.join(EP02, 'audio', 'sfx', 'sources.json')
fc.GEN = os.path.join(EP02, 'audio', 'gen')
fc.CACHE = os.path.join(fc.GEN, 'fs_search.json')

if __name__ == '__main__':
    import json, time
    a = sys.argv[1:]
    if a and a[0] == 'search':
        fc.search(a[1], int(a[2]) if len(a) > 2 else 15)
    elif a and a[0] == 'add':
        fc.add([int(x) for x in a[1:]])
        src = json.load(open(fc.SRC)); today = time.strftime('%Y-%m-%d')
        for e in src:                       # the pop-test fetcher dates its check 2026-12-05; this one is today's
            if int(e['id']) in {int(x) for x in a[1:]}:
                e['licence'] = f'CC0 1.0 (Creative Commons 0, as listed on its Freesound page on {today})'
        json.dump(src, open(fc.SRC, 'w'), indent=1)
    else:
        fc.fetch_all()
