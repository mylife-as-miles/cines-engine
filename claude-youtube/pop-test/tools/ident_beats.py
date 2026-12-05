"""Read the ident's own clock from the Look agent's page, so the sound is placed from data, never by hand.

  python3 tools/ident_beats.py [--page src/SF_pop.html]   -> audio/ident_beats.json

Round 2 (Sunday lunch, then the title). Adapted from claude-youtube/stitch-test/tools/ident_beats.py. Loads the page in
headless Chromium (Node + Playwright, as tools/shoot.js does), waits for window.READY, draws one ident frame (the page
builds its layout, and so window.TL_X, on its first draw) and reads:
  TL      every event in seconds (design/LOOK.md copies it): the buzz, the three fades, the fork, the chomp and the
          dog's snap, the question, the toss, the bowl, the squash, the POP, the head-turn, the dessert, the cut, the
          ten letters, the shadow pop, the dog, Mo and the end
  TL_D    the same in drawings (12 a second); every TL value is checked to be TL_D / 12 (drawing d is on screen, on
          24 fps frames 2d and 2d+1, from d / 12 s)
  TL_X    the screen x of each person, plate, the bowl and the dessert (px of 1920), for pan
  the title's span, from POPW.title on an offscreen canvas with the page's own TITLE arguments, so each letter is
          panned where it lands (letters spaced by character across the span, the space included)
If the page cannot be read, the last audio/ident_beats.json is kept and the script says so.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
FPS = 12

JS = r"""
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await page.goto('file://' + process.argv[1]);
  await page.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  const res = await page.evaluate(() => {
    window.draw('ident', 0);
    const out = { TL: window.TL, TL_D: window.TL_D, TL_X: window.TL_X || null };
    try {
      const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; const g = c.getContext('2d');
      const r = POPW.title(g, TITLE.text, TITLE.x, TITLE.y, TITLE.size, { colours: TITLE.colours, stripes: 1, tilt: TITLE.tilt });
      out.title = { text: TITLE.text, x0: r.x0, x1: r.x1, width: r.width };
    } catch (e) { out.title = { error: String(e) }; }
    return out;
  });
  res.errors = errs;
  console.log(JSON.stringify(res));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def main():
    a = sys.argv[1:]
    page = A(a[a.index('--page') + 1]) if '--page' in a else A('src', 'SF_pop.html')
    dst = A('audio', 'ident_beats.json')
    r = subprocess.run(['node', '-e', JS, os.path.abspath(page)], capture_output=True, text=True, cwd=ROOT, timeout=180)
    if r.returncode != 0 or not r.stdout.strip():
        print('could not read the page; keeping the last audio/ident_beats.json\n', r.stderr[-2000:]); sys.exit(1)
    P = json.loads(r.stdout.strip().splitlines()[-1])
    TL, TD, TX = P['TL'], P['TL_D'], P['TL_X']
    # TL (seconds) against TL_D (drawings): every named event must be on a drawing
    D = {'buzz': 'buzz', 'handDrop': 'drop', 'fadeHand': 'fade1', 'fadeLegs': 'fade2', 'forkReach': 'reach', 'fork': 'spear',
         'forkLift': 'lift', 'crunch': 'chomp', 'dogSnap': 'snap', 'fadeAllButMouth': 'fade3', 'lean': 'lean', 'question': 'ask',
         'phoneToss': 'toss', 'bowlDrop': 'bowl', 'squash': 'squash', 'pop': 'pop', 'headTurnSmear': 'turnSmear', 'headTurn': 'turn',
         'dessertPush': 'push', 'dessertSlide': 'dessert', 'cut': 'cut', 'shadowPop': 'stackPop', 'dogIn': 'dogIn', 'dogLand': 'dogLand',
         'tagline': 'tagline', 'moIn': 'moIn', 'moSee': 'moSee', 'end': 'end'}
    checks = []
    for k, d in D.items():
        if k in TL and d in TD: checks.append({'tl': k, 's': TL[k], 'drawing': TD[d], 'ok': abs(TL[k] - TD[d] / FPS) < 1e-3})
    for i, d in enumerate(TD['letters']): checks.append({'tl': f'letter{i + 1}', 's': TL[f'letter{i + 1}'], 'drawing': d, 'ok': abs(TL[f'letter{i + 1}'] - d / FPS) < 1e-3})
    for i, d in enumerate(TD['mmhm']): checks.append({'tl': f'mmhm{i + 1}', 's': TL[f'mmhm{i + 1}'], 'drawing': d, 'ok': abs(TL[f'mmhm{i + 1}'] - d / FPS) < 1e-3})
    bad = [c for c in checks if not c['ok']]
    beats = dict(TL)
    for k in ('windup', 'spudApex', 'back', 'squint', 'dogSit'):                  # drawn but not in TL: from TL_D
        if k in TD: beats[k] = round(TD[k] / FPS, 4)
    beats['letters'] = [TL[f'letter{i + 1}'] for i in range(len(TD['letters']))]
    tt = P.get('title') or {}
    if 'x0' in tt:
        n = len(tt['text']); idx = [i for i, ch in enumerate(tt['text']) if ch != ' ']
        letters_x = [round(tt['x0'] + (i + 0.5) / n * (tt['x1'] - tt['x0']), 1) for i in idx]
    else: letters_x = [TX.get('title', 960)] * len(beats['letters'])
    out = {'about': 'The Pop Test ident clock (round 2), read from the page by tools/ident_beats.py: `beats` is window.TL in seconds '
                    '(plus a few drawn moments from window.TL_D), `x` is window.TL_X (screen px of 1920, for pan), `letters_x` each title '
                    'letter where it lands. Drawing d is on screen, on 24 fps frames 2d and 2d+1, from d / 12 s.',
           'page': os.path.relpath(page, ROOT), 'page_mtime': round(os.path.getmtime(page), 1), 'page_errors': P.get('errors', []),
           'fps_drawings': FPS, 'beats': beats, 'x': TX, 'title': tt, 'letters_x': letters_x,
           'checks': {'tl_vs_drawings': 'all on a drawing' if not bad else bad, 'n': len(checks)}}
    json.dump(out, open(dst, 'w'), indent=1)
    print(f"{len(beats)} beats from {out['page']} ({'no page errors' if not out['page_errors'] else out['page_errors']}); "
          f"TL vs TL_D: {out['checks']['tl_vs_drawings']}")
    print({k: beats[k] for k in ('fadeHand', 'fadeLegs', 'fadeAllButMouth', 'pop', 'headTurn', 'cut', 'shadowPop', 'moSee', 'end')})
    print('letters', beats['letters']); print('letters_x', letters_x); print('x', TX)


if __name__ == '__main__':
    main()
