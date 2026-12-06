#!/usr/bin/env python3
"""The pilot's foley (00:00-00:45): a small, dry library, made by earshot and chosen by earshot.

    /home/user/leonxlnx/earshot/.venv/bin/python tools/foley_ep01.py cand [names]   -> audio/gen/cand_<name>__<variant>.wav
    /home/user/leonxlnx/earshot/.venv/bin/python tools/foley_ep01.py rank [names]   -> audio/gen/rank.json
    /home/user/leonxlnx/earshot/.venv/bin/python tools/foley_ep01.py final [names]  -> audio/sfx/<name>.flac, audio/sfx/plan.json

Every candidate is an earshot design (`earshot sounds`: procedural, or learned from CC0 recordings; no network, no paid
generation), in two to six variants (seeds and axes). `rank` gives each name a forced choice per candidate: what the
sound should be against what it must not be heard as (ALTS), and keeps the best. `final` finishes the chosen take the
pop-test way (onset trimmed, faded, peak -1 dBFS; beds only normalised) and writes its loudest 10 ms as `peak_s`, which
the mixer aligns hits by. CHOICE overrides the ranking, with the reason.
"""
import json, os, sys
import numpy as np
import soundfile as sf

EP01 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
GEN = os.path.join(EP01, 'audio', 'gen'); SFX = os.path.join(EP01, 'audio', 'sfx')
SR = 48000

# name: (what it should be, what it must not be, [candidates: (variant, kwargs for api.make)], bed?)
LIB = {
    'hush': ("the hushed room tone of a large, empty marble museum gallery: still air and a faint, distant ventilation hum",
             ['an apartment room tone', 'wind blowing outdoors', 'an electrical hum', 'a crowd murmuring'],
             [('words1', dict(want='the hushed room tone of a large empty marble museum gallery, still air and a faint distant ventilation hum (loop)', dur=20, seed=1)),
              ('words2', dict(want='the hushed room tone of a large empty marble museum gallery, still air and a faint distant ventilation hum (loop)', dur=20, seed=2)),
              ('rt_big', dict(sound='room_tone/quiet', dur=20, seed=1, size=1.0, space=1.0)),
              ('rt_big2', dict(sound='room_tone/quiet', dur=20, seed=2, size=0.8, space=0.8))], True),
    'room': ("the quiet room tone of a small bedroom with the windows closed",
             ['a large empty hall', 'wind blowing outdoors', 'an electrical hum', 'a crowd murmuring'],
             [('rt1', dict(sound='room_tone/quiet', dur=20, seed=1)), ('rt2', dict(sound='room_tone/quiet', dur=20, seed=2, size=-0.5))], True),
    'heel': ("a small, hard heel click on a marble floor in a large hall",
             ['a door knock', 'a wooden tick', 'a gunshot', 'a drum hit'],
             [('stone1', dict(sound='step/stone', seed=1)), ('stone2', dict(sound='step/stone', seed=2)),
              ('stone3', dict(sound='step/stone', seed=3, size=-0.5)), ('heels1', dict(sound='step/heels', seed=1)),
              ('heels2', dict(sound='step/heels', seed=2, size=-0.5)), ('tile1', dict(sound='step/tile', seed=1)),
              ('heels3', dict(sound='step/heels', seed=3, size=-0.5)), ('heels4', dict(sound='step/heels', seed=4, size=-0.5)),
              ('heels5', dict(sound='step/heels', seed=5, size=-0.5, hard=0.4)), ('heels6', dict(sound='step/heels', seed=6, size=-0.7, hard=0.4)),
              ('fs118984a', dict(cc0=118984, a=2.32, b=2.62)), ('fs118984b', dict(cc0=118984, a=4.43, b=4.70)),
              ('fs118984c', dict(cc0=118984, a=5.42, b=5.81)), ('fs118984d', dict(cc0=118984, a=3.85, b=4.21)),
              ('fs452532a', dict(cc0=452532, a=1.29, b=1.53)), ('fs452532b', dict(cc0=452532, a=1.77, b=2.02)),
              ('fs452532c', dict(cc0=452532, a=2.29, b=2.47)), ('fs452532d', dict(cc0=452532, a=2.79, b=3.04)),
              ('fs452532e', dict(cc0=452532, a=3.31, b=3.49)), ('fs452532f', dict(cc0=452532, a=5.37, b=5.60))], False),
    'switch': ("a light switch on a wall flipped off, one crisp plastic click",
               ['a gunshot', 'a camera shutter', 'a door knock', 'a keyboard key'],
               [('wall1', dict(sound='switch/wall', seed=1)), ('wall2', dict(sound='switch/wall', seed=2)),
                ('wall3', dict(sound='switch/wall', seed=3)), ('small1', dict(sound='switch/small', seed=1)),
                ('lamp1', dict(sound='switch/lamp', seed=1))], False),
    'fold': ("a big sheet of stiff card folding flat: a papery whoosh and a soft cardboard thump",
             ['a door slamming', 'a gust of wind', 'paper being torn', 'a drum hit'],
             [('bookclose1', dict(sound='book/close', seed=1)), ('bookclose2', dict(sound='book/close', seed=2, size=0.6)),
              ('page1', dict(sound='paper/page', seed=1, size=0.6)), ('page1_low', dict(sound='paper/page', seed=1, size=0.6, st=-4)),
              ('page3_low', dict(sound='paper/page', seed=3, size=0.8, st=-3)), ('words1', dict(want='a large sheet of stiff card folded flat, a papery whoosh and a soft cardboard thump', seed=1)),
              ('words2', dict(want='a large sheet of stiff card folded flat, a papery whoosh and a soft cardboard thump', seed=2))], False),
    'card': ("a stiff paper card sliding past, a soft papery whoosh",
             ['a sword swing', 'paper being torn', 'a gust of wind', 'a playing card slapped on a table'],
             [('flick1', dict(sound='flick/paper', seed=1)), ('flick2', dict(sound='flick/paper', seed=2)),
              ('page1', dict(sound='paper/page', seed=1)), ('page2', dict(sound='paper/page', seed=2)),
              ('soft1', dict(sound='whoosh/soft', seed=1)), ('card1', dict(sound='paper/card', seed=1)),
              ('page3', dict(sound='paper/page', seed=3)), ('page4', dict(sound='paper/page', seed=4))], False),
    'hook': ("a small brass hook clipped onto a metal ring, a light metal click",
             ['keys jingling', 'a coin dropped on a table', 'a door latch', 'a bell ringing'],
             [('latch1', dict(sound='lock/latch', seed=1)), ('latch2', dict(sound='lock/latch', seed=2, size=-0.5)),
              ('clip1', dict(sound='clip/snap', seed=1)), ('tick1', dict(sound='tick/metal', seed=1)),
              ('words1', dict(want='a small brass hook clipped onto a metal ring, a light metal click', seed=1)),
              ('words2', dict(want='a small brass hook clipped onto a metal ring, a light metal click', seed=2))], False),
    'box': ("a cardboard shoe box lid pressed shut, a soft papery snap",
            ['a door closing', 'a book slammed shut', 'a drum hit', 'a wooden drawer shut'],
            [('book1', dict(sound='book/close', seed=3, size=-0.6)), ('book2', dict(sound='book/close', seed=4, size=-0.8)),
             ('cupboard1', dict(sound='cupboard/shut', seed=1, size=-0.6)),
             ('words1', dict(want='a cardboard shoe box lid pressed shut, a soft papery snap', seed=1)),
             ('words2', dict(want='a cardboard shoe box lid pressed shut, a soft papery snap', seed=2)),
             ('words3', dict(want='a cardboard shoe box lid pressed shut, a soft papery snap', seed=3)),
             # CC0 recordings (tools/fetch_cc0_ep01.py; audio/sfx/sources.json), cut where earshot's `find` heard a lid shut
             ('fs495914a', dict(cc0=495914, a=22.49, b=23.62)), ('fs495914b', dict(cc0=495914, a=5.89, b=6.92)),
             ('fs495914c', dict(cc0=495914, a=9.20, b=9.91)), ('fs711721a', dict(cc0=711721, a=1.15, b=2.19)),
             ('fs711721b', dict(cc0=711721, a=11.02, b=12.30)), ('fs443043a', dict(cc0=443043, a=9.37, b=10.44)),
             ('fs443043b', dict(cc0=443043, a=2.62, b=3.70))], False),
    # ---- pilot revision 2: the restaged wardrobe gags
    'popup': ("a paper pop-up card springing open, a quick papery snap and unfold",
              ['a gunshot', 'a door closing', 'a drum hit', 'a balloon popping'],
              [('page_fast', dict(sound='paper/page', seed=5, size=-0.6)), ('card1', dict(sound='paper/card', seed=2)),
               ('card2', dict(sound='paper/card', seed=3, size=-0.4)), ('swipe1', dict(sound='swipe/paper', seed=1)),
               ('words1', dict(want='a paper pop-up card springing open, a quick papery snap', seed=1)),
               ('words2', dict(want='a paper pop-up card springing open, a quick papery snap', seed=2))], False),
    'confetti': ("a tiny confetti puff: a small soft pop and a sprinkle of paper",
                 ['a gunshot', 'a balloon popping', 'a drum hit', 'a cork popping out of a bottle'],
                 [('popper1', dict(sound='party_popper/pop', seed=1, size=-0.7)), ('popper2', dict(sound='party_popper/pop', seed=2, size=-0.7, hard=-0.5)),
                  ('popper3', dict(sound='party_popper/pop', seed=3, size=-1.0, hard=-0.8)),
                  ('words1', dict(want='a tiny confetti puff, a small soft pop and a sprinkle of paper confetti', seed=1)),
                  ('words2', dict(want='a tiny confetti puff, a small soft pop and a sprinkle of paper confetti', seed=2))], False),
    'cloth': ("a small tablecloth flapping open once",
              ['a flag in a strong wind', 'a bird flapping its wings', 'paper being torn', 'a whip crack'],
              [('wcloth1', dict(sound='whoosh/cloth', seed=1, size=-0.5)), ('wcloth2', dict(sound='whoosh/cloth', seed=2, size=-0.5)),
               ('swipe1', dict(sound='swipe/cloth', seed=1)), ('swipe2', dict(sound='swipe/cloth', seed=2)),
               ('words1', dict(want='a small tablecloth flapping open once', seed=1))], False),
    'slide': ("a small wooden table pushed across a floor, a short smooth slide",
              ['a drawer opening', 'a door creaking', 'a car skidding', 'a gust of wind'],
              [('panel1', dict(sound='slide/panel', seed=1)), ('panel2', dict(sound='slide/panel', seed=2, size=-0.4)),
               ('glide1', dict(sound='swipe/glide', seed=1)), ('glide2', dict(sound='swipe/glide', seed=2)),
               ('words1', dict(want='a small wooden table pushed across a wooden floor, a short smooth slide', seed=1)),
               ('words2', dict(want='a small wooden table pushed across a wooden floor, a short smooth slide', seed=2))], False),
    'loom': ("a big sheet of paper swelling toward you, a slow rising whoosh",
             ['an aeroplane passing', 'thunder', 'a car passing', 'a gust of wind'],
             [('in1', dict(sound='swoosh/in', seed=1)), ('in2', dict(sound='swoosh/in', seed=2, size=0.5)),
              ('deep1', dict(sound='whoosh/deep', seed=1)), ('long1', dict(sound='whoosh/long', seed=1, size=-0.3)),
              ('words1', dict(want='a big sheet of paper swelling toward the listener, a slow rising papery whoosh', seed=1)),
              ('words2', dict(want='a big sheet of paper swelling toward the listener, a slow rising papery whoosh', seed=2))], False),
    'zip': ("a sheet of paper zipping away fast, a quick papery swish",
            ['a sword swing', 'a zipper pulled', 'an arrow flying', 'a whip crack'],
            [('swish1', dict(sound='swish/fast', seed=1)), ('swish2', dict(sound='swish/fast', seed=2)),
             ('fast1', dict(sound='whoosh/fast', seed=1, size=-0.3)), ('airy1', dict(sound='whoosh/airy', seed=1)),
             ('page1', dict(sound='paper/page', seed=6, size=-0.8)),
             ('words1', dict(want='a sheet of paper zipping away fast, a quick papery swish', seed=1))], False),
    'sock': ("a soft footstep in socks on a wooden floor, a muffled pad",
             ['a door knock', 'a drum hit', 'a footstep in hard shoes', 'a heartbeat'],
             [('board1', dict(sound='step/floorboard', seed=1, hard=-0.9, size=-0.5)), ('board2', dict(sound='step/floorboard', seed=2, hard=-0.9, size=-0.5)),
              ('wood1', dict(sound='step/wood', seed=1, hard=-0.9)), ('soft1', dict(sound='thump/soft', seed=1)),
              ('words1', dict(want='a soft footstep in socks on a wooden floor, a muffled pad', seed=1)),
              ('words2', dict(want='a soft footstep in socks on a wooden floor, a muffled pad', seed=2))], False),
    'shoe_on': ("an old leather shoe pulled on, a soft leather creak",
                ['a door creaking', 'a chair creaking', 'paper rustling', 'a zipper'],
                [('grab1', dict(sound='leather/grab', seed=1)), ('grab2', dict(sound='leather/grab', seed=2)),
                 ('rustle1', dict(sound='cloth/rustle', seed=1, size=-0.5)),
                 ('words1', dict(want='an old leather shoe pulled onto a foot, a soft leather creak', seed=1)),
                 ('words2', dict(want='an old leather shoe pulled onto a foot, a soft leather creak', seed=2))], False),
    'salute': ("a crisp military salute: a quick swish and a snap of a hand to a cap",
               ['a gunshot', 'a whip crack', 'a door slamming', 'a slap in the face'],
               [('slap1', dict(sound='hit/slap', seed=1, size=-0.7)), ('slap2', dict(sound='hit/slap', seed=2, size=-0.7, hard=-0.3)),
                ('swish1', dict(sound='swish/fast', seed=3, size=-0.5)), ('rustle1', dict(sound='cloth/rustle', seed=2, size=-0.8)),
                ('words1', dict(want='a crisp military salute, a quick swish of a sleeve and a snap of a hand to a cap', seed=1)),
                ('words2', dict(want='a crisp military salute, a quick swish of a sleeve and a snap of a hand to a cap', seed=2)),
                ('wcloth3', dict(sound='whoosh/cloth', seed=3, size=-0.8)), ('wcloth4', dict(sound='whoosh/cloth', seed=4, size=-1.0, hard=0.5)),
                ('flick1', dict(sound='flick/paper', seed=3, size=-0.3)),
                ('words3', dict(want='a quick sleeve swish ending in a soft cloth snap', seed=3))], False),
    'bounce': ("a cardboard box lid bouncing once, a light hollow tap",
               ['a door knock', 'a drum hit', 'a ball bouncing', 'a book dropped'],
               [('fs711721c', dict(cc0=711721, a=1.70, b=1.95)), ('fs495914d', dict(cc0=495914, a=1.06, b=1.24)),
                ('fs495914e', dict(cc0=495914, a=1.60, b=1.85)), ('fs443043c', dict(cc0=443043, a=3.46, b=3.70)),
                ('fs364740a', dict(cc0=364740, a=0.37, b=0.50)), ('fs364740b', dict(cc0=364740, a=0.50, b=0.75)),
                ('knock1', dict(sound='knock/hollow', seed=1, size=-0.6, hard=-0.5))], False),
    'settle': ("a cardboard lid settling into place, a tiny soft tick",
               ['a clock ticking', 'a door knock', 'a drum hit', 'a coin dropped'],
               [('fs364740c', dict(cc0=364740, a=0.84, b=1.00)), ('fs711721d', dict(cc0=711721, a=1.42, b=1.62)),
                ('fs443043d', dict(cc0=443043, a=1.46, b=1.62)), ('tick1', dict(sound='tick/wood', seed=1, size=-0.5)),
                ('tick2', dict(sound='tick/wood', seed=2, size=-0.5, hard=-0.5))], False),
}
# the library the mixer reads: sound name -> (LIB entry, variant, why). Repeated sounds get different takes.
FINAL = {
    'hush': ('hush', 'words1', "earshot's first choice (98 %): a big still room, no hum, no voices"),
    'room': ('room', 'rt1', "the wardrobe's bedroom (95 %); quieter and smaller than the museum"),
    'heel_1': ('heel', 'fs118984a', 'a real step on marble (97 %); the designed heels read as a wooden tick 15-88 %'),
    'heel_2': ('heel', 'fs118984b', 'a second step from the same recording (93 %), so repeats differ'),
    'switch': ('switch', 'wall1', 'a wall switch with its own two-part click-clack (100 %)'),
    'fold': ('fold', 'page1_low', 'a big sheet of card: a page turn slowed 4 semitones (100 %, z +3.6); the thumps read as a drum hit'),
    'card_1': ('card', 'page3', 'a card passing (100 %, z +4.6)'),
    'card_2': ('card', 'page4', 'the second card, another take (100 %, z +4.6)'),
    'card_3': ('card', 'page1', 'the third card (100 %, z +4.1)'),
    'hook': ('hook', 'tick1', 'a small metal click (99 %); the latches read as a door latch'),
    'box': ('box', 'fs711721a', 'a real box lid shut (94 %, z +5.0), one clean snap; every designed lid read as a drawer or a drum'),
    # pilot revision 2
    'popup_1': ('popup', 'page_fast', 'the party card springs open (100 %, z +2.8)'),
    'popup_2': ('popup', 'words2', 'the restaurant card springs open: another take (100 %, z +2.6)'),
    'popup_3': ('popup', 'card1', 'the calendar card opens (99 %, z +2.6)'),
    'confetti': ('confetti', 'popper3', 'the smallest, softest popper (100 %, z +3.3); the worded designs read as a drum hit'),
    'cloth': ('cloth', 'swipe1', 'the tablecloth flaps open (92 %, z +3.1)'),
    'slide': ('slide', 'panel1', 'the table slid off by a fingertip (98 %, z +3.7); the glides read as wind'),
    'loom': ('loom', 'words2', 'the calendar page swelling toward him: a papery rising whoosh (100 %, z +2.8); the deep designs are too big for paper'),
    'zip': ('zip', 'page1', 'the page zips off (100 %, z +3.4); every swish design read as a sword swing'),
    'sock_1': ('sock', 'words2', 'a sock step (88 %, z +3.0)'),
    'sock_2': ('sock', 'board2', 'a second sock step, another design (84 %, z +2.6)'),
    'shoe_on': ('shoe_on', 'grab1', 'the battered shoe pulled on: soft leather (98 %, z +2.3)'),
    'salute': ('salute', 'words1', 'the salute: a sleeve swish and snap; the best of ten, read half as a whip crack (48 %, z +2.4), so it sits under the proud click'),
    'bounce': ('bounce', 'fs364740b', 'the lid bounces: a real cardboard tap (88 %, z +2.5), next to the real lid shut'),
    'settle': ('settle', 'fs711721d', 'the lid settles: from the same recording as the shut (100 %, z +3.4)'),
}


def mono(p):
    x, sr = sf.read(p, always_2d=True); x = x.mean(axis=1)
    if sr != SR:
        import soxr; x = soxr.resample(x, sr, SR)
    return x


def undb(d): return 10 ** (d / 20)


def fade(x, fin=0.0, fout=0.0):
    x = x.copy()
    for n, up in ((int(fin * SR), True), (int(fout * SR), False)):
        n = min(n, len(x))
        if n > 1:
            r = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
            if up: x[:n] *= r
            else: x[-n:] *= r[::-1]
    return x


def onset_index(x):
    m = np.abs(x); f = int(0.001 * SR)
    fr = m[: len(m) // f * f].reshape(-1, f).max(axis=1)
    return max(0, int(np.argmax(fr > fr.max() * undb(-40))) * f - int(0.003 * SR))


def finish(x, bed=False):
    if bed: return x * undb(-1.0) / (np.abs(x).max() + 1e-12)
    i0 = onset_index(x); y = fade(x[i0:].copy(), fin=0.002)
    while len(y) > SR // 10 and np.abs(y[-int(0.01 * SR):]).max() < undb(-70) * np.abs(y).max(): y = y[:-int(0.01 * SR)]
    y = fade(y, fout=min(0.15, len(y) / SR * 0.12))
    return y * undb(-1.0) / (np.abs(y).max() + 1e-12)


def peak_time(x, win=0.01):
    n = int(win * SR); e = np.convolve(x ** 2, np.ones(n) / n, 'same')
    return float(np.argmax(e) / SR)


def cand(names):
    from earshot import api
    os.makedirs(GEN, exist_ok=True)
    for name in names:
        for var, kw in LIB[name][2]:
            p = os.path.join(GEN, f'cand_{name}__{var}.wav')
            kw = dict(kw)
            if 'cc0' in kw:                       # a cut of a CC0 recording, 4 ms in and 40 ms out
                x = mono(os.path.join(GEN, f"cc0_{kw['cc0']}.wav"))
                sf.write(p, fade(x[int(kw['a'] * SR):int(kw['b'] * SR)], 0.004, 0.04), SR, subtype='PCM_24')
                print(name, var, 'cut', flush=True); continue
            st = kw.pop('st', 0)
            try:
                api.make(out=p, mono=True, **kw)
                if st:                             # varispeed: a bigger, slower sheet
                    import soxr
                    sf.write(p, soxr.resample(mono(p), SR, SR / 2 ** (st / 12)), SR, subtype='PCM_24')
                print(name, var, round(len(mono(p)) / SR, 2), 's', flush=True)
            except Exception as e:
                print(name, var, 'FAILED', str(e)[:200], flush=True)


def rank(names):
    from earshot import api
    rp = os.path.join(GEN, 'rank.json'); R = json.load(open(rp)) if os.path.exists(rp) else {}
    for name in names:
        want, alts, cands, bed = LIB[name]
        rows = []
        for var, _ in cands:
            p = os.path.join(GEN, f'cand_{name}__{var}.wav')
            if not os.path.exists(p): continue
            m = api.match(p, want, alts=alts)
            rows.append({'variant': var, 'p': round(float(m['p_vs_alts']), 3), 'z': round(float(m['z']), 2),
                         'alts': {a['query']: round(float(a['p']), 3) for a in m['alts']}})
            print(name, var, f"{100 * rows[-1]['p']:.0f} %", f"z {rows[-1]['z']:+.1f}", rows[-1]['alts'], flush=True)
        rows.sort(key=lambda r: -(r['p'] + 0.05 * r['z']))
        R[name] = {'want': want, 'alts': alts, 'ranked': rows}
    json.dump(R, open(rp, 'w'), indent=1)


def final(names):
    R = json.load(open(os.path.join(GEN, 'rank.json')))
    pp = os.path.join(SFX, 'plan.json'); plan = json.load(open(pp)) if os.path.exists(pp) else {}
    os.makedirs(SFX, exist_ok=True)
    for name in names:
        lib, var, why = FINAL[name]
        want, alts, cands, bed = LIB[lib]
        kw = dict(cands)[var]
        y = finish(mono(os.path.join(GEN, f'cand_{lib}__{var}.wav')), bed)
        out = os.path.join(SFX, f'{name}.flac'); sf.write(out, y, SR, subtype='PCM_24')
        r = next(r for r in R[lib]['ranked'] if r['variant'] == var)
        plan[name] = {'file': os.path.relpath(out, EP01), 'variant': f'{lib}/{var}', 'made_by': {k: v for k, v in kw.items()},
                      'source': (f"Freesound {kw['cc0']} (CC0; audio/sfx/sources.json), {kw['a']}-{kw['b']} s" if 'cc0' in kw
                                 else 'earshot make (no network, no paid generation)'), 'want': want,
                      'earshot': f"{100 * r['p']:.0f} %, z {r['z']:+.1f} against {', '.join(alts)}", 'why': why,
                      'dur_s': round(len(y) / SR, 3), 'peak_s': round(peak_time(y), 3), 'bed': bed}
        print(name, var, plan[name]['earshot'][:12], plan[name]['dur_s'], 's peak', plan[name]['peak_s'], flush=True)
    json.dump(plan, open(pp, 'w'), indent=1)


if __name__ == '__main__':
    cmd = sys.argv[1]; names = sys.argv[2:] or (list(FINAL) if cmd == 'final' else list(LIB))
    {'cand': cand, 'rank': rank, 'final': final}[cmd](names)
