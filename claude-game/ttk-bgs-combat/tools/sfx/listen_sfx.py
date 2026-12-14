"""Listen to the BGS fight's Stable Audio takes with earshot (github.com/Leonxlnx/earshot) and log every verdict.

    EARSHOT_THREADS=2 flock $SCRATCH/audio.lock <earshot venv>/bin/python tools/sfx/listen_sfx.py [--only id,id] [--recheck]

Adapted from cines-engine claude-game/crownfall-ealdholt-opening/tools/listen_sfx.py: the same pass rule, but every
seed of a take is heard (api.describe, api.match against the plan's 'check' with its 'not' list as the alternatives) and
the seeds are ranked against the check (api.rank), all in one process so the models load once. A take passes when its
check beats every alternative in the forced choice and is 'strong' (z >= 3) or holds at least 60% of the choice and
twice the best alternative. A failure is evidence, not a veto: the design step may still use a take as a layer.
Retakes (audio/sfx/retakes.json) are heard beside the plan's seeds; a plan seed a retake 'replaces' is still heard and
logged, marked superseded, and never picked.

--designed instead hears the layered sounds (tools/sfx/design_sfx.py's build) against the 'check' and 'not' each
sound carries in audio/sfx/design.json, with the same rule, into check.json's 'designed' section.

Writes audio/sfx/check.json: per take id, every seed's verdict and the pick (passing takes by z, then share; failing
takes by how near they came). An unchanged file is not heard again unless --recheck.
"""
import argparse, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import stable_sfx as sa  # noqa: E402

CHECK = os.path.join(sa.ROOT, 'audio', 'sfx', 'check.json')
MIN_P, MIN_RATIO = 0.60, 2.0
RULE = (f"pass = the check beats every 'not' alternative in earshot's forced choice (p_vs_alts), and is 'strong' "
        f"(z >= 3) or has at least {MIN_P:.0%} of the choice and {MIN_RATIO:g}x the best alternative")


def sha1(path):
    return hashlib.sha1(open(path, 'rb').read()).hexdigest()


def judge(m):
    p, alts = m['p_vs_alts'], m.get('alts') or []
    best = max(alts, key=lambda x: x['p']) if alts else None
    won = best is None or p > best['p']
    strong = m['verdict'] == 'strong'
    clear = best is None or (p >= MIN_P and p >= MIN_RATIO * best['p'])
    if won and (strong or clear):
        return True, ('strong' if strong else 'clear margin') + f" (z {m['z']:+.1f}, {100 * p:.0f}%)"
    if not won:
        return False, f"lost to '{best['query']}' ({100 * best['p']:.0f}% against {100 * p:.0f}%; z {m['z']:+.1f})"
    return False, f"ahead without a clear margin ({100 * p:.0f}%, '{best['query']}' {100 * best['p']:.0f}%; z {m['z']:+.1f})"


def score(r):
    if r['pass']:
        return (1, r['z'], r['p_vs_alts'])
    return (0, r['p_vs_alts'] - max([a['p'] for a in r['alts']] or [0.0]), r['z'])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--only')
    ap.add_argument('--recheck', action='store_true')
    ap.add_argument('--designed', action='store_true', help='hear the layered sounds instead of the raw takes')
    a = ap.parse_args()
    from earshot import api
    if a.designed:
        return designed(api)
    plan = json.load(open(sa.PLAN))['takes']
    extra, replaced = {}, {}
    xp = os.path.join(sa.ROOT, 'audio', 'sfx', 'retakes.json')
    if os.path.exists(xp):
        for e in json.load(open(xp)):
            extra.setdefault(e['id'], []).append(e)
            for s in e.get('replaces', []):
                replaced.setdefault(e['id'], {})[s] = e.get('why', 'replaced by a retake')
    old = json.load(open(CHECK)).get('takes', {}) if os.path.exists(CHECK) else {}
    only = set(a.only.split(',')) if a.only else None
    out = dict(old)
    for t in plan:
        if only and t['id'] not in only:
            continue
        seeds = list(t['seeds']) + [e['seed'] for e in extra.get(t['id'], [])]
        rows = {r['seed']: r for r in old.get(t['id'], {}).get('seeds', [])}
        paths = []
        for s in seeds:
            p = sa.take_path(t['id'], s)
            if not os.path.exists(p):
                continue
            paths.append(p)
            h = sha1(p)
            if not a.recheck and rows.get(s, {}).get('sha1') == h:
                continue
            d = api.describe(p)
            m = api.match(p, t['check'], alts=t['not'])
            ok, why = judge(m)
            prompt = next((e['prompt'] for e in extra.get(t['id'], []) if e['seed'] == s), t['prompt'])
            rows[s] = {'seed': s, 'sha1': h, 'prompt': prompt, 'pass': ok, 'why': why, 'verdict': m['verdict'],
                       'z': round(float(m['z']), 2), 'p_vs_alts': round(float(m['p_vs_alts']), 3),
                       'alts': [{'query': x['query'], 'p': round(float(x['p']), 3)} for x in m.get('alts') or []],
                       'sounds_like': [x['term'] for x in (m.get('closest_vocab') or [])[:3]],
                       'audioset': [f"{x['label']} {float(x['p']):.2f}" for x in (d.get('audioset') or [])[:3]],
                       'describe': d.get('summary')}
            print(f"{t['id']}/{s}: {'PASS' if ok else 'fail'} {why}; sounds like {rows[s]['sounds_like'][:2]}",
                  flush=True)
        if not paths:
            continue
        rk = api.rank(paths, t['check'])
        order = [os.path.splitext(os.path.basename(x.get('path', x.get('file', ''))))[0] for x in
                 (rk.get('ranked') or rk.get('results') or [])]
        listed = [rows[s] for s in seeds if s in rows]
        for r in listed:
            if r['seed'] in replaced.get(t['id'], {}):
                r['superseded'] = True
            else:
                r.pop('superseded', None)
        pick = max([r for r in listed if not r.get('superseded')] or listed, key=score)
        out[t['id']] = {'check': t['check'], 'not': t['not'], 'rank_by_check': order,
                        'passed': sum(1 for r in listed if r['pass']), 'of': len(listed), 'pick': pick['seed'],
                        **({'superseded': sorted(replaced[t['id']]), 'superseded_why': next(iter(replaced[t['id']].values()))}
                           if t['id'] in replaced else {}),
                        'seeds': listed}
        print(f"{t['id']}: pick {pick['seed']} ({pick['why']}); rank {order}", flush=True)
        doc = {'tool': 'earshot 0.4.1 Python API: describe, match, rank (CLAP laion/larger_clap_general, AudioSet AST '
                       'tagger)', 'rule': RULE, 'takes': out}
        if os.path.exists(CHECK):
            doc.update({k: v for k, v in json.load(open(CHECK)).items() if k == 'designed'})
        tmp = CHECK + '.partial'
        json.dump(doc, open(tmp, 'w'), indent=1, ensure_ascii=False)
        os.replace(tmp, CHECK)
    tot = sum(v['of'] for v in out.values())
    ok = sum(v['passed'] for v in out.values())
    print(f'listen_sfx: {ok}/{tot} takes pass; picks: ' + ', '.join(f"{k}/{v['pick']}" for k, v in out.items()))


def designed(api):
    import design_sfx as ds
    design = json.load(open(ds.DESIGN))['sounds']
    build = json.load(open(os.path.join(ds.BUILD, 'build.json')))
    doc = json.load(open(CHECK)) if os.path.exists(CHECK) else {'takes': {}}
    out = {}
    for sid, s in design.items():
        if 'check' not in s or sid not in build:
            continue
        rows = []
        for v in build[sid]['variants']:
            path = os.path.join(ds.BUILD, v['file'])
            d = api.describe(path)
            m = api.match(path, s['check'], alts=s['not'])
            ok, why = judge(m)
            rows.append({'file': v['file'], 'sha1': sha1(path), 'pass': ok, 'why': why,
                         'sounds_like': [x['term'] for x in (m.get('closest_vocab') or [])[:3]],
                         'audioset': [f"{x['label']} {float(x['p']):.2f}" for x in (d.get('audioset') or [])[:3]]})
            print(f"{v['file']}: {'PASS' if ok else 'fail'} {why}; sounds like {rows[-1]['sounds_like']}; "
                  f"{rows[-1]['audioset'][:2]}", flush=True)
        out[sid] = {'check': s['check'], 'not': s['not'], 'passed': sum(r['pass'] for r in rows), 'of': len(rows),
                    'variants': rows}
    doc['designed'] = out
    tmp = CHECK + '.partial'
    json.dump(doc, open(tmp, 'w'), indent=1, ensure_ascii=False)
    os.replace(tmp, CHECK)
    print(f"designed: {sum(v['passed'] for v in out.values())}/{sum(v['of'] for v in out.values())} files pass")


if __name__ == '__main__':
    main()
