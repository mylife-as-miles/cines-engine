#!/usr/bin/env python3
"""Lyria 3.5 takes for the Ep02 score: pop-test/tools/lyria.py (imported, not copied) on this folder's plan, as Ep01's
tools/lyria_ep01.py, with a stricter stop.

    python3 tools/lyria_ep02.py [--only N1,N2] [--dry-run] [--force]     (run from claude-youtube/brain-dose/ep02)

Reads audio/score_plan.json; writes audio/score/<id>.mp3 and <id>.json; counts every request sent, kept or not, in
audio/score/requests.json against the plan's budget_requests (10 for the episode, retakes included). The key is the
environment's network secret for generativelanguage.googleapis.com, added by the proxy: never seen or written here.
Stops the whole run, with no retry, on any refusal for quota, billing, payment or a cap (HTTP 402/403/429 or such a
message); a server error (500/502/503/504) is retried once, inside the budget; a blocked prompt is reported and skipped.
"""
import json, os, re, sys, time, urllib.error

EP02 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.normpath(os.path.join(EP02, '..', '..', 'pop-test', 'tools')))
import lyria   # noqa: E402

lyria.ROOT = EP02
lyria.D = os.path.join(EP02, 'audio', 'score')
lyria.LEDGER = os.path.join(lyria.D, 'requests.json')
STOP = re.compile(r'quota|billing|payment|exhaust|cap\b|limit|credit|insufficient', re.I)


def main():
    a = sys.argv[1:]
    only = set(a[a.index('--only') + 1].split(',')) if '--only' in a else None
    plan = json.load(open(os.path.join(EP02, 'audio', 'score_plan.json')))
    takes = [c for c in plan['takes'] if 'prompt' in c and (not only or c['id'] in only)]
    os.makedirs(lyria.D, exist_ok=True)
    ledger = json.load(open(lyria.LEDGER)) if os.path.exists(lyria.LEDGER) else []
    budget = plan['budget_requests']
    if '--dry-run' in a:
        for c in takes: print(f"{c['id']:4s} {c.get('role', ''):8s} {c['prompt'][:100]}...")
        print(f"{len(takes)} takes; {len(ledger)} of {budget} requests used"); return
    failed = []
    for c in takes:
        dst = os.path.join(lyria.D, c['id'] + '.mp3')
        if os.path.exists(dst) and '--force' not in a: print(f"{c['id']}: have it"); continue
        resp = None
        for attempt in range(2):
            if len(ledger) >= budget: print(f"{c['id']}: budget of {budget} requests used up, not sent"); break
            if attempt: time.sleep(15)
            ledger.append({'id': c['id'], 'at': time.strftime('%Y-%m-%dT%H:%M:%S')}); json.dump(ledger, open(lyria.LEDGER, 'w'), indent=1)
            try: resp = lyria.post({'model': c['model'], 'input': c['prompt']}, None); break
            except urllib.error.HTTPError as e:
                msg = e.read().decode('utf-8', 'replace')[:500]
                ledger[-1].update(status=e.code, refused=msg[:300]); json.dump(ledger, open(lyria.LEDGER, 'w'), indent=1)
                if e.code in (402, 403, 429) or STOP.search(msg):
                    print(f"{c['id']}: REFUSED HTTP {e.code}: {msg}\nstopping: no retry, no further request"); print(f"{len(ledger)} of {budget} requests used"); sys.exit(2)
                if e.code in (500, 502, 503, 504): print(f"{c['id']}: HTTP {e.code}, one retry"); continue
                print(f"{c['id']}: HTTP {e.code}: {msg}"); break
            except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as e:
                ledger[-1].update(error=type(e).__name__); json.dump(ledger, open(lyria.LEDGER, 'w'), indent=1)
                print(f"{c['id']}: {type(e).__name__} {getattr(e, 'reason', '')}: not retried (it may have been billed)"); break
        if resp is None: failed.append(c['id']); continue
        data, mime, text = lyria.audio_of(resp)
        if not data:
            print(f"{c['id']}: no audio returned (blocked or empty): {text[:300] or json.dumps(resp)[:300]}"); failed.append(c['id']); continue
        ext = '.wav' if 'wav' in (mime or '') else '.mp3'
        with open(dst[:-4] + ext, 'wb') as fh: fh.write(data)
        json.dump({'id': c['id'], 'role': c.get('role'), 'model': c['model'], 'prompt': c['prompt'], 'mime_type': mime, 'model_text': text},
                  open(os.path.join(lyria.D, c['id'] + '.json'), 'w'), indent=1)
        print(f"{c['id']}: {len(data) // 1024} KB {mime}", flush=True)
    print(f"{len(ledger)} of {budget} requests used")
    if failed: print('failed:', ' '.join(failed)); sys.exit(1)


if __name__ == '__main__':
    main()
