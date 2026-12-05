"""Read the ident's own clock from the Look agent's page, so the sound is placed from data, never by hand.

  python3 tools/ident_beats.py [--page src/SF_pop.html]   -> audio/ident_beats.json

Adapted from claude-youtube/stitch-test/tools/ident_beats.py. Loads the page in headless Chromium (Node + Playwright,
as tools/shoot.js does), waits for window.READY, and reads:
  TL        the page's timing table (drawing numbers on the 12 fps clock; LOOK.md copies it): the cuts, the pushes,
            the ollie, the lurch and the reaction, the catch, the ding, the ten title letters, the shadow pop, the
            hero's drop and landing, the final pose and the tagline
  SKSEQ     the skate drawings, to check that TL's push and ollie drawings are the drawings the page shows there
  LXP       where each person stands in the lift (for pan)
  the props the reaction throws, from liftCrowdP's own source: each fly(..., land) gives the drawing (after the
            reaction) where a prop lands: the crisps (6 + floor(hash(i, 6) * 6), evaluated with the page's hash), the
            crisp bag, the uncle's phone, the headphones on the dog; burst and sparkle drawings likewise
  the title's span, from POPW.title on an offscreen canvas with the page's own arguments (for the letters' pan)
and writes every beat in seconds (drawing d is on screen from d / 12 s). If the page cannot be read, the last
audio/ident_beats.json is kept and the script says so; a prop it cannot parse falls back to LOOK.md's time and is
listed under `fallbacks`.
"""
import json, os, re, subprocess, sys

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
    const out = { TL: (typeof TL !== 'undefined') ? TL : window.TL };
    try { out.SKSEQ = SKSEQ; } catch (e) { out.SKSEQ = null; }
    try { out.LXP = LXP; } catch (e) { out.LXP = null; }
    try { out.lift_src = liftCrowdP.toString(); } catch (e) { out.lift_src = null; }
    try { out.skate_src = identSkateP.toString(); } catch (e) { out.skate_src = null; }
    try { out.title_src = identTitleP.toString() + '\n' + titleW.toString(); } catch (e) { out.title_src = null; }
    try { out.crisp_land = [...Array(16).keys()].map(i => 6 + Math.floor(hash(i, 6) * 6)); } catch (e) { out.crisp_land = null; }
    try { const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; const g = c.getContext('2d');
          const r = POPW.title(g, TITLE.text, 880, 600, TITLE.size, { colours: TITLE.colours, stripes: 1, shadowDepth: 50, tilt: TITLE.tilt });
          out.title = { text: TITLE.text, x0: r.x0, x1: r.x1 }; } catch (e) { out.title = null; out.title_err = String(e); }
    return out;
  });
  res.errors = errs; console.log(JSON.stringify(res)); await browser.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
"""

LOOK_FALLBACK = {'bag': 8, 'uncle_phone': 10, 'headphones': 14, 'crisps': [6, 11]}   # drawings after the reaction (LOOK.md)


def sec(d): return round(d / FPS, 4)


def fly_land(src, who):
    """the `land` drawing of fly(<who>, a, b, land) in liftCrowdP's source"""
    arg = r'(?:\[[^\]]*\]|[\w.]+)'
    m = re.search(r'fly\(' + re.escape(who) + r',\s*' + arg + r',\s*' + arg + r',\s*(\d+)\)', src or '')
    return int(m.group(1)) if m else None


def skater_x(f, TL):
    """identSkateP's X for drawing f (copied from the page: the entrance, the drift, the exit)"""
    e0, e1 = TL['skateEnter']; u = min(max(f / e1, 0), 1); eo = 1 - (1 - u) ** 2
    x = -420 + (800 + 420) * eo + (min(f - 6, 20) * 3 if f >= e1 else 0)
    if f >= TL['exit']: x += (f - TL['exit'] + 1) ** 2 * 95
    return round(x, 1)


def main():
    a = sys.argv[1:]
    page = A(a[a.index('--page') + 1]) if '--page' in a else A('src', 'SF_pop.html')
    dst = A('audio', 'ident_beats.json')
    r = subprocess.run(['node', '-e', JS, os.path.abspath(page)], capture_output=True, text=True, cwd=ROOT, timeout=180)
    if r.returncode != 0 or not r.stdout.strip():
        print('could not read the page:', (r.stderr or r.stdout)[-600:]); print('kept', os.path.relpath(dst, ROOT) if os.path.exists(dst) else 'nothing'); sys.exit(1)
    raw = json.loads(r.stdout.strip().splitlines()[-1]); TL = raw['TL']; fb = []
    react = TL['liftReact']
    # ---- the props the reaction throws
    src = raw.get('lift_src') or ''
    land = {k: fly_land(src, w) for k, w in (('bag', 'bagA'), ('uncle_phone', 'A.femi.handF'), ('headphones', 'A.bo.head'))}
    for k, v in land.items():
        if v is None: land[k] = LOOK_FALLBACK[k]; fb.append(k)
    crisps = sorted(set(raw.get('crisp_land') or [])) if 'hash(i,6)*6' in src.replace(' ', '') else None
    if not crisps: crisps = list(range(LOOK_FALLBACK['crisps'][0], LOOK_FALLBACK['crisps'][1] + 1)); fb.append('crisps')
    m = re.search(r'kk===(\d+)&&HAS_W\)POPW\.fx\.burst', src.replace(' ', '')); burst = int(m.group(1)) if m else land['bag']
    m = re.search(r'kk===(\d+)&&HAS_W\)POPW\.fx\.sparkle', src.replace(' ', '')); sparkle = int(m.group(1)) if m else land['headphones']
    # ---- check the skate drawings against TL
    S = raw.get('SKSEQ') or []; checks = []
    want = {'strike1': 'SP0', 'strike2': 'SP0', 'smear1': 'SP2', 'smear2': 'SP2', 'pop': 'POP', 'land': 'LAND', 'plant1': 'G', 'plant2': 'G', 'ollieCrouch': 'OC'}
    for k, nm in want.items():
        d = TL.get(k)
        if d is not None and d < len(S) and S[d] != nm: checks.append(f'TL.{k}={d} shows {S[d]}, not {nm}')
    # contacts of the skate: every drawing the back foot strikes (SP0), every plant (RET -> G), the pop and the landing
    strikes = [i for i, n in enumerate(S) if n == 'SP0']; smears = [i for i, n in enumerate(S) if n == 'SP2']
    plants = [i for i, n in enumerate(S) if n == 'RET']
    t_title = raw.get('title') or {}
    text = t_title.get('text', 'small chaos'); x0, x1 = t_title.get('x0', 240), t_title.get('x1', 1520)
    letters_x = [round(x0 + (x1 - x0) * (i + 0.5) / len(text), 1) for i, ch in enumerate(text) if ch != ' ']
    L = raw.get('LXP') or {'dog': [270], 'femi': [540], 'pip': [840], 'mira': [1135], 'bo': [1450]}
    b = {
        'cut1': sec(TL['cut1']), 'cut2': sec(TL['cut2']), 'end': sec(TL['end']),
        'skate': {'enter': [sec(TL['skateEnter'][0]), sec(TL['skateEnter'][1])], 'strikes': [sec(d) for d in strikes], 'smears': [sec(d) for d in smears],
                  'plants': [sec(d + 1) for d in plants], 'crouch': sec(TL['ollieCrouch']), 'pop': sec(TL['pop']), 'land': sec(TL['land']), 'exit': sec(TL['exit']),
                  'x': {str(d): skater_x(d, TL) for d in range(TL['cut1'])}},
        'lift': {'lurch': sec(TL['liftLurch']), 'react': sec(react), 'crisps': [sec(react + k) for k in crisps], 'bag': sec(react + land['bag']),
                 'burst': sec(react + burst), 'uncle_phone': sec(react + land['uncle_phone']), 'catch': sec(TL['phoneCatch']),
                 'headphones': sec(react + land['headphones']), 'sparkle': sec(react + sparkle), 'ding': sec(TL['ding']),
                 'x': {k: v[0] for k, v in L.items() if isinstance(v, list)}},
        'title': {'letters': [sec(d) for d in TL['letters']], 'letters_x': letters_x, 'x0': x0, 'x1': x1, 'stack_pop': sec(TL['stackPop']),
                  'hero_in': sec(TL['heroIn']), 'hero_land': sec(TL['heroLand']), 'final_pose': sec(TL['finalPose']), 'tagline': sec(TL['tagline'])},
    }
    out = {'about': "The ident clock read from the Look agent's page by tools/ident_beats.py (drawing d is on screen from d/12 s); tools/build_mix.py places the sound on it.",
           'page': os.path.relpath(page, ROOT), 'page_mtime': os.path.getmtime(page), 'page_errors': raw.get('errors', []), 'checks': checks,
           'fallbacks': fb, 'beats': b, 'TL': TL}
    json.dump(out, open(dst, 'w'), indent=1)
    print(json.dumps({k: v for k, v in b['skate'].items() if k != 'x'}))
    print(json.dumps({k: v for k, v in b['lift'].items() if k != 'x'}))
    print(json.dumps({k: v for k, v in b['title'].items() if k != 'letters_x'}))
    print('cuts', b['cut1'], b['cut2'], '| checks:', checks or 'all clear', '| fallbacks:', fb or 'none', '| page errors:', raw.get('errors', [])[:3] or 'none')


if __name__ == '__main__':
    main()
