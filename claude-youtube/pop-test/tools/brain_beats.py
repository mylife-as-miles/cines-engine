#!/usr/bin/env python3
"""Read the Brain Dose sample's and the Short's clocks from the Look agent's page, so the sound is placed from data.

  python3 tools/brain_beats.py [--page src/SF_pop.html]   -> audio/brain_beats.json

Loads the page in headless Chromium (Node + Playwright, as tools/ident_beats.py), waits for window.READY, draws one
frame of the sample and of the Short (the page builds its layouts on a draw) and reads:
  TL_BRAIN / TL_BRAIN_X   the sample's events in seconds, and the screen x (px of 1920, through the camera) of each
                          sound's source; TB, the same clock in drawings (12 a second), checked: TL_BRAIN = TB / 12
  TL_SHORT / TL_SHORT_X   the 9:16 Short's events and x (px of 1080); TS in drawings
Drawing d is on 24 fps frames 2d and 2d+1, from d / 12 s.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)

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
    try { window.draw('brain', 1.0); } catch (e) {}
    try { window.draw('short', 1.0); } catch (e) {}
    return { TL_BRAIN: window.TL_BRAIN, TL_BRAIN_X: window.TL_BRAIN_X, TL_SHORT: window.TL_SHORT, TL_SHORT_X: window.TL_SHORT_X,
             TB: (typeof TB !== 'undefined') ? TB : null, TS: (typeof TS !== 'undefined') ? TS : null };
  });
  res.errors = errs;
  console.log(JSON.stringify(res));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def main():
    a = sys.argv[1:]
    page = A(a[a.index('--page') + 1]) if '--page' in a else A('src', 'SF_pop.html')
    r = subprocess.run(['node', '-e', JS, os.path.abspath(page)], capture_output=True, text=True, cwd=ROOT, timeout=180)
    if r.returncode != 0 or not r.stdout.strip():
        print('could not read the page; keeping the last audio/brain_beats.json\n', r.stderr[-2000:]); sys.exit(1)
    P = json.loads(r.stdout.strip().splitlines()[-1])
    TB, TS = P['TB'], P['TS']
    checks = []
    pairs = {'fadeHand': 'fade1', 'fadeLegs': 'fade2', 'fadeAllButMouth': 'fade3', 'forkReach': 'reach', 'fork': 'spear', 'forkLift': 'lift',
             'crunch': 'chomp', 'dogSnap': 'snap', 'lean': 'lean', 'question': 'ask', 'lookUp': 'lookUp', 'phoneToss': 'toss', 'bowlDrop': 'bowl',
             'squash': 'squash', 'pop': 'pop', 'headTurnSmear': 'turnSmear', 'headTurn': 'turn', 'lookToCamera': 'look',
             'dessertPush': 'push', 'dessertSlide': 'dessert', 'end': 'end'}
    for k, d in pairs.items():
        v = P['TL_BRAIN'].get(k)
        if v is not None and abs(v - TB[d] / 12) > 1e-3:
            checks.append(f'TL_BRAIN.{k} {v} != TB.{d}/12 {TB[d] / 12:.4f}')
    # the Short: every event the mix uses, in seconds, straight from TS (TL_SHORT leaves out a few, e.g. the chomp)
    short = dict(P['TL_SHORT'] or {})
    for k, d in (('crunch', 'chomp'), ('fadeHand', 'fade1'), ('handDrop', 'drop'), ('buzz', 'buzz'), ('spudApex', 'spudApex'), ('squint', 'squint')):
        if TS and d in TS and TS[d] >= 0:
            short.setdefault(k, round(TS[d] / 12, 4))
    out = {'page': os.path.relpath(page, ROOT), 'brain': P['TL_BRAIN'], 'brain_x': P['TL_BRAIN_X'], 'TB': TB,
           'short': short, 'short_x': P['TL_SHORT_X'], 'TS': TS, 'checks': checks or 'every TL_BRAIN value is TB / 12',
           'errors': P['errors']}
    json.dump(out, open(A('audio', 'brain_beats.json'), 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('brain_x', 'short_x', 'checks', 'errors')}))
    print('brain', {k: v for k, v in out['brain'].items() if k not in ('lines',)})
    print('short', short)


if __name__ == '__main__':
    main()
