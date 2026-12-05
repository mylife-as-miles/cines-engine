"""Read the ident's own clock from the Look agent's page, so the sound is placed from data, never by hand.

  python3 tools/ident_beats.py [--page src/SF_stitch.html]   -> audio/ident_beats.json

Loads the page in headless Chromium (Node + Playwright, as tools/shoot.js does), calls its titleScene() and reads the
WALK table, and writes every timed op (id, kind, t0, t1, x span) plus the named beats tools/build_mix.py and
audio/cues.json use:
  ground        the ground line's running stitch (t0, t1, x0, x1)
  house_fill    the first satin fill of the house (the roof, chimney, wall ...): t0
  knob          the door knob's French knot: t0
  smoke         the chimney's running-stitch smoke: t0
  fruit_knots   the tree's fruit knots: t0
  title_start   the first letter of the title; word_2 the first letter of the second word; title_done the last t1
  letters       [t0 of each letter]
  caption       the backstitched caption (t0, t1)
  birds         [t0 of each bird]
  walk          the walker's foot contacts on the 12 fps clock (each drawing held WALK.hold steps; contacts are
                drawings 0 and 2 of the 4-drawing cycle), its x at each, and the stop (WALK.t1) and wave (waveFrom)
Every beat is moved onto the 12 fps step where the picture shows it: an op is drawn only once its progress is above 0,
so a start at t shows on the first step after t, and an end at t on the first step at or after t.
If the page cannot be read (moved, renamed, broken), the last audio/ident_beats.json is kept and the script says so.
"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
FPS = 12

JS = r"""
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.goto('file://' + process.argv[1]);
  await page.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  const res = await page.evaluate(() => {
    const ops = titleScene(); const flat = [];
    const xs = o => { const p = o.pts || (o.polys && o.polys[0]) || (o.list && o.list.map(q => [q[0], q[1]])) || null;
                      if (!p || !p.length || !Array.isArray(p[0])) return o.x != null ? [o.x, o.x] : null;
                      let a = Infinity, b = -Infinity; for (const q of p) { a = Math.min(a, q[0]); b = Math.max(b, q[0]); } return [a, b]; };
    const walk = (list) => { for (const o of list) { flat.push({ id: o.id || '', k: o.k, t0: o.t0 ?? null, t1: o.t1 ?? null, x: xs(o), needle: !!o.needle });
                                                     if (o.ops) walk(o.ops); } };
    walk(ops);
    return { ops: flat, WALK: (typeof WALK !== 'undefined') ? WALK : null, GROUND_Y: (typeof GROUND_Y !== 'undefined') ? GROUND_Y : null };
  });
  res.errors = errs; console.log(JSON.stringify(res)); await browser.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
"""


def after(t):
    """the first 12 fps step at which an op starting at t shows (the page draws nothing while its progress is 0)"""
    return round((math.floor(t * FPS + 1e-6) + 1) / FPS, 4)


def reach(t):
    """the first 12 fps step at which an op ending at t is complete"""
    return round(math.ceil(t * FPS - 1e-6) / FPS, 4)


def on_screen(b):
    """the beats as the picture shows them, on the 12 fps steps: starts move to the step after, ends to the step at or after"""
    out = json.loads(json.dumps(b))
    for k, v in out.items():
        if isinstance(v, dict) and 't0' in v:
            v['t0'] = after(v['t0']) if v['t0'] is not None else None; v['t1'] = reach(v['t1']) if v.get('t1') is not None else None
    for k in ('title_start', 'word_2'):
        if out.get(k) is not None: out[k] = after(out[k])
    if out.get('title_done') is not None: out['title_done'] = reach(out['title_done'])
    out['letters'] = [dict(l, t0=after(l['t0']), t1=reach(l['t1'])) for l in out.get('letters', [])]
    out['birds'] = [after(t) for t in out.get('birds', [])]
    if 'walk' in out:
        for st in out['walk']['steps']: st['t'] = reach(st['t'])           # the drawing shows on the first step at or after it
        out['walk']['stop'] = reach(out['walk']['stop'])
        out['walk']['wave'] = reach(out['walk']['wave']) if out['walk']['wave'] is not None else None
    return out


def beats_from(raw):
    ops = [o for o in raw['ops'] if o['t0'] is not None]
    for o in ops:
        if o['t1'] is None: o['t1'] = o['t0'] + 0.4                   # the page's default length (runOps)
    by = lambda pre: [o for o in ops if o['id'].split(':', 1)[-1].startswith(pre)]
    span = lambda L: (min(o['t0'] for o in L), max(o['t1'] for o in L)) if L else (None, None)
    b = {}
    g = by('gnd'); b['ground'] = {'t0': span(g)[0], 't1': span(g)[1], 'x0': min(o['x'][0] for o in g if o['x']), 'x1': max(o['x'][1] for o in g if o['x'])}
    fills = [o for o in ops if o['k'] == 'satin' and not o['id'].split(':', 1)[-1].startswith(('ttl', 'wbox', 'spr'))]
    b['house_fill'] = {'t0': min(o['t0'] for o in fills), 't1': max(o['t1'] for o in fills)} if fills else None
    for name, pre in (('knob', 'knob'), ('smoke', 'smoke'), ('fruit_knots', 'tree'), ('caption', 'cap'), ('sprig', 'spr')):
        L = by(pre)
        if name == 'fruit_knots': L = [o for o in L if o['k'] == 'knots']
        if L:
            t0, t1 = span(L); xx = [o['x'] for o in L if o['x']]
            b[name] = {'t0': t0, 't1': t1, 'x0': min(x[0] for x in xx) if xx else None, 'x1': max(x[1] for x in xx) if xx else None}
    # the title: letters are ttl1.<glyph>.<stroke> and ttl2.<glyph>... ; a letter starts at its first stroke
    letters = {}
    for o in by('ttl'):
        key = '.'.join(o['id'].split(':', 1)[-1].split('.')[:2])
        letters.setdefault(key, []).append(o)
    lt = sorted((min(o['t0'] for o in L), max(o['t1'] for o in L), key, min(o['x'][0] for o in L if o['x'])) for key, L in letters.items())
    b['letters'] = [{'t0': round(a, 4), 't1': round(c, 4), 'id': k, 'x': x} for a, c, k, x in lt]
    if lt:
        b['title_start'] = lt[0][0]; b['title_done'] = max(l[1] for l in lt)
        w2 = [l for l in lt if l[2].startswith('ttl2')]; b['word_2'] = w2[0][0] if w2 else None
    b['birds'] = sorted({round(o['t0'], 4) for o in ops if o['id'].split(':', 1)[-1].startswith('b') and o['id'].split(':', 1)[-1][1:2].isdigit()})
    W = raw.get('WALK')
    if W:
        steps = []; s = 0; n_total = (W['t1'] - W['t0']) * FPS
        while W['t0'] + s / FPS < W['t1'] - 1e-6:
            d = (s // W['hold']) % 4
            if s % W['hold'] == 0 and d in (0, 2):
                x = W['x0'] + (W['x1'] - W['x0']) * (s / n_total); steps.append({'t': round(W['t0'] + s / FPS, 4), 'x': round(x, 1), 'foot': 'L' if d == 0 else 'R'})
            s += 1
        b['walk'] = {'t0': W['t0'], 'stop': W['t1'], 'wave': W.get('waveFrom'), 'steps': steps}
    return b


def main():
    a = sys.argv[1:]
    page = A(a[a.index('--page') + 1]) if '--page' in a else A('src', 'SF_stitch.html')
    dst = A('audio', 'ident_beats.json')
    r = subprocess.run(['node', '-e', JS, os.path.abspath(page)], capture_output=True, text=True, cwd=ROOT, timeout=180)
    if r.returncode != 0 or not r.stdout.strip():
        print('could not read the page:', (r.stderr or r.stdout)[-600:]); print('kept', os.path.relpath(dst, ROOT) if os.path.exists(dst) else 'nothing'); sys.exit(1)
    raw = json.loads(r.stdout.strip().splitlines()[-1])
    raw_beats = beats_from(raw); beats = on_screen(raw_beats)
    mtime = os.path.getmtime(page)
    out = {'about': 'The ident clock read from the Look agent\'s page by tools/ident_beats.py; tools/build_mix.py places the sound on it. `beats` are as the picture shows them (on the 12 fps steps); `page_beats` are the page\'s own op times.',
           'page': os.path.relpath(page, ROOT), 'page_mtime': mtime, 'page_errors': raw.get('errors', []), 'beats': beats, 'page_beats': raw_beats,
           'ops': [o for o in raw['ops'] if o['t0'] is not None]}
    json.dump(out, open(dst, 'w'), indent=1)
    show = {k: v for k, v in beats.items() if k not in ('letters', 'walk')}
    print(json.dumps(show))
    print('letters:', [l['t0'] for l in beats.get('letters', [])])
    if 'walk' in beats: print('steps:', [s['t'] for s in beats['walk']['steps']], 'stop', beats['walk']['stop'], 'wave', beats['walk']['wave'])
    if raw.get('errors'): print('page errors:', raw['errors'][:3])


if __name__ == '__main__':
    main()
