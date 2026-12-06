#!/usr/bin/env python3
"""The Shorts' effects: Ep01's library where it fits, and new earshot designs for what it lacks. Free sources only.

    $EP tools/foley_shorts.py cand [names]    -> audio/gen/cand_<name>__<variant>.wav   (earshot make: no network, no paid generation)
    $EP tools/foley_shorts.py rank [names]    -> audio/gen/rank.json                     (earshot's forced choice, as on Ep01)
    $EP tools/foley_shorts.py final [names]   -> audio/sfx/<name>.flac, audio/sfx/plan.json (with the Ep01 sounds reused, by reference)

$EP is the earshot venv python. Run from claude-youtube/brain-dose/ep01-shorts. The machinery is Ep01's
(ep01/tools/foley_ep01.py, imported: candidates, ranking, the finish (onset trimmed, faded, peak -1 dBFS; beds only
normalised) and each sound's `peak_s`). The mixer (tools/mix_shorts.py) looks a sound up here first, then in Ep01's
library (ep01/audio/sfx), so a reused sound is never copied.
"""
import json, os, sys

SH = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
EP01 = os.path.normpath(os.path.join(SH, '..', 'ep01'))
sys.path.insert(0, os.path.join(EP01, 'tools'))
import foley_ep01 as F                 # noqa: E402

W, S = F.W, F.S
F.EP01 = SH                            # plan.json paths relative to ep01-shorts
F.GEN = os.path.join(SH, 'audio', 'gen'); F.SFX = os.path.join(SH, 'audio', 'sfx')


def L(*layers):
    """a candidate built in code from layers: each an earshot make (sound= or want=, seed, size, dur) or one of Ep01's
    finished sounds (ep01='<name>'), cut at `b` seconds (40 ms fade), placed at `at` seconds, `db` relative to its own peak,
    `rev`ersed if asked"""
    return dict(layers=[dict(x) for x in layers])


def make_layers(p, layers):
    import numpy as np, soundfile as sf
    from earshot import api
    parts = []
    for i, l in enumerate(layers):
        l = dict(l); at = l.pop('at', 0.0); db = l.pop('db', 0.0); rev = l.pop('rev', False); b = l.pop('b', None)
        if 'ep01' in l:
            x = F.mono(os.path.join(EP01, 'audio', 'sfx', l['ep01'] + '.flac'))
        else:
            tmp = p[:-4] + f'.layer{i}.wav'; api.make(out=tmp, mono=True, **l); x = F.mono(tmp); os.remove(tmp)
        if b: x = F.fade(x[:int(b * F.SR)], 0.0, 0.04)
        if rev: x = x[::-1]
        parts.append((int(at * F.SR), x * F.undb(db) / (np.abs(x).max() + 1e-12)))
    y = np.zeros(max(a + len(x) for a, x in parts))
    for a, x in parts: y[a:a + len(x)] += x
    sf.write(p, y * F.undb(-1.0) / (np.abs(y).max() + 1e-12), F.SR, subtype='PCM_24')


def cand(names):
    """Ep01's cand, plus the layered candidates"""
    os.makedirs(F.GEN, exist_ok=True); plain = {}
    for n in names:
        want, alts, cands, bed = LIB[n]
        for var, kw in cands:
            if 'layers' in kw:
                p = os.path.join(F.GEN, f'cand_{n}__{var}.wav'); make_layers(p, kw['layers'])
                print(n, var, 'layered', round(len(F.mono(p)) / F.SR, 2), 's', flush=True)
        plain[n] = (want, alts, [(v, k) for v, k in cands if 'layers' not in k], bed)
    F.LIB = plain; F.cand(names); F.LIB = LIB

# name: (what it should be, what it must not be heard as, [candidates], bed?)
LIB = {
    # ---- Short 01
    'unroll': ("a long strip of paper unrolling from a roll and spilling across a floor, a long dry papery rustle",
               ['paper being torn', 'a gust of wind', 'a zipper', 'rain falling'],
               [('words1', W('a long strip of paper unrolling from a roll and spilling across a wooden floor, a long dry papery rustle')),
                ('words2', W('a long strip of paper unrolling from a roll and spilling across a wooden floor, a long dry papery rustle', 2)),
                ('words3', W('a roll of paper unrolled quickly along a floor, a continuous papery rustle', 3)),
                ('page_low', S('paper/page', 2, st=-5)), ('slide1', S('slide/paper', 1, st=-3)), ('peel1', S('tape/peel', 1, st=-4)),
                # the directors' unroll runs 4.9 s, from the pen to the zip out of the window (s01.paper.unroll to s01.paper.zip)
                ('long1', W('a long strip of paper unrolling from a roll and spilling across a wooden floor, a long dry papery rustle', dur=5.0)),
                ('long2', W('a long strip of paper unrolling from a roll and spilling across a wooden floor, a long dry papery rustle', 2, dur=5.0)),
                ('long3', W('a roll of paper unrolled quickly along a floor, a continuous papery rustle', 3, dur=5.0))], False),
    'key': ("a small key turned slowly in a stiff old lock, a grudging metal click",
            ['keys jingling', 'a door knock', 'a light switch', 'a gunshot'],
            [('key1', S('lock/key', 1)), ('key2', S('lock/key', 2)), ('key3', S('lock/key', 3, size=-0.4)),
             ('key4', S('lock/key', 4, size=-0.6)), ('words1', W('a small key turned slowly and reluctantly in a stiff old lock, a grudging metal click')),
             ('words2', W('a small key turned slowly and reluctantly in a stiff old lock, a grudging metal click', 2))], False),
    # the PDF's "glass clink" is the cases landing (the directors' s01.glass.clink1-3), so a clink is the target here, not
    # a confusion: these two are ranked against Ep01's glass-dome alternatives (bell, breaking glass, coin, keys)
    'glass_lift': ("a glass case lifted off a wooden base, a faint glass tink and a soft lift of air",
                   ['a bell ringing', 'a glass breaking', 'a door opening', 'a gust of wind'],
                   [('words1', W('a glass display case lifted off its wooden base, a light glassy ring and a soft lift of air')),
                    ('words2', W('a glass display case lifted off its wooden base, a light glassy ring and a soft lift of air', 2)),
                    ('words3', W('a glass lid lifted, a faint glassy shimmer', 3)),
                    ('tap1', S('glass/tap', 1, size=0.4)), ('knock1', S('glass/knock', 1, size=0.6)),
                    ('tock1', S('tock/glass', 1)), ('tock2', S('tock/glass', 2)),
                    ('tink_out', L(dict(sound='tick/glass', seed=1), dict(sound='swoosh/out', seed=1, size=-0.4, at=0.03, db=-9))),
                    ('tock_out', L(dict(sound='tock/glass', seed=1), dict(sound='swoosh/out', seed=2, size=-0.4, at=0.02, db=-10))),
                    ('glint_up', L(dict(ep01='dome', db=-4), dict(ep01='dome_whoosh', rev=True, at=0.03, db=-8))),
                    ('glint', L(dict(ep01='glint'))), ('air_glint', L(dict(ep01='dome_whoosh', rev=True), dict(ep01='glint', at=0.22, db=-6))),
                    ('in_glint', L(dict(sound='swoosh/in', seed=1, size=-0.4), dict(ep01='glint', at=0.32, db=-8))),
                    ('breath1', S('rise/breath', 1, size=-0.6)),
                    ('tink_air', L(dict(ep01='dome', db=-4), dict(ep01='dome_whoosh', at=0.02, db=-6)))], False),
    'case_down': ("a glass case set down over a box on a wooden dresser, a small glass clink",
                  ['a bell ringing', 'a glass breaking', 'a coin dropped', 'keys jingling'],
                  [('set1', S('glass/set', 1, size=0.5)), ('set2', S('glass/set', 2, size=0.5)), ('set3', S('glass/set', 3, size=0.7)),
                   ('knock2', S('glass/knock', 2, size=0.6)),
                   ('words1', W('a glass display case set down on its wooden base, a small glassy clink and a soft knock')),
                   ('words2', W('a glass display case set down on its wooden base, a small glassy clink and a soft knock', 2)),
                   ('dome_air', L(dict(ep01='dome_whoosh', db=-10), dict(ep01='dome', at=0.24))),
                   ('ep_dome', L(dict(ep01='dome'))), ('ep_clink', L(dict(ep01='clink_2'))),
                   ('knock_clink', L(dict(sound='glass/knock', seed=2, size=0.6), dict(ep01='clink_2', db=-8))),
                   # glass/knock is a run of five knocks 0.29 s apart: the first alone
                   ('knock2_one', L(dict(sound='glass/knock', seed=2, size=0.6, b=0.28)))], False),
    'glass_tap': ("a fingertip tapping once on a glass case, a tiny glassy tap",
                  ['a bell ringing', 'a coin dropped', 'a door knock', 'a keyboard key'],
                  [('tick1', S('tick/glass', 1)), ('tick2', S('tick/glass', 2)), ('tock1', S('tock/glass', 1, size=-0.4)),
                   ('tap2', S('glass/tap', 2, size=-0.6))], False),
    'whip': ("a sleeve snapped back quickly, a small cloth whip",
             ['a sword swing', 'a whip crack', 'a gust of wind', 'a bird flapping its wings'],
             [('cloth1', S('whoosh/cloth', 1, size=-0.5)), ('cloth2', S('whoosh/cloth', 2, size=-0.6)), ('swipe1', S('swipe/cloth', 1)),
              ('words1', W('a sleeve snapped back quickly, a small cloth whip'))], False),
    'shoes_down': ("a pair of leather shoes set down on a wooden floor, two soft taps",
                   ['a door knock', 'a drum hit', 'a clock ticking', 'high heels'],
                   [('words1', W('a pair of leather shoes set down side by side on a wooden floor, two soft taps')),
                    ('words2', W('a pair of leather shoes set down side by side on a wooden floor, two soft taps', 2)),
                    ('wood2', L(dict(sound='step/wood', seed=2, size=-0.5), dict(sound='step/wood', seed=3, size=-0.5, at=0.11, db=-3)))], False),
    # ---- Short 02
    'birds': ("soft birdsong outside an open window on a calm morning, a few small birds, distant",
              ['a busy jungle full of birds', 'a squeaky door', 'someone whistling', 'insects buzzing'],
              [('forest1', S('forest/morning', 1, dur=20)), ('forest2', S('forest/morning', 2, dur=20)),
               ('forest3', S('forest/morning', 3, dur=20, size=-0.5)),
               ('words1', W('soft birdsong outside an open window on a calm morning, a few small birds, distant (loop)', dur=20)),
               ('words2', W('soft birdsong outside an open window on a calm morning, a few small birds, distant (loop)', 2, dur=20))], True),
    'cloud_down': ("a soft, slow, gentle downward shimmer, a subtle descending sweep",
                   ['a bomb falling', 'a plane flying past', 'a slide whistle', 'wind blowing'],
                   [('airfall1', S('downlifter/air_fall', 1)), ('tape1', S('downlifter/tape', 1)), ('fall1', S('fall/air', 1)),
                    ('flange1', S('downlifter/flange_air', 1)), ('shepard1', S('downlifter/shepard_fall', 1)),
                    ('words1', W('a soft, slow, gentle downward shimmer, a subtle descending sweep, airy and calm'))], False),
    'phone_ring': ("a plain phone ringing, a generic electronic ring",
                   ['a doorbell', 'an alarm clock', 'a bird chirping', 'a bicycle bell'],
                   [('ring1', S('phone/ring', 1)), ('ring2', S('phone/ring', 2)), ('ring3', S('phone/ring', 3)), ('ring4', S('phone/ring', 4))], False),
    'book_open': ("a book opened quietly and a page turned, a soft papery flap",
                  ['a door opening', 'a book slammed shut', 'paper being torn', 'a bird flapping its wings'],
                  [('open1', S('book/open', 1)), ('open2', S('book/open', 2)), ('open3', S('book/open', 3, size=0.4)),
                   ('words1', W('a hardback book opened quietly, the cover lifting and a soft flutter of pages')),
                   ('words2', W('a hardback book opened quietly, the cover lifting and a soft flutter of pages', 2)),
                   ('page1', S('paper/page', 1)), ('page3', S('paper/page', 3, size=-0.3)),
                   ('words3', W('opening a paperback book and turning to a page, a soft papery swish and flap', 3)),
                   ('open_page', L(dict(sound='book/open', seed=1, db=-6), dict(sound='paper/page', seed=1, at=0.10))),
                   ('turn1', S('page/turn', 1)), ('turn2', S('page/turn', 2, size=-0.3)), ('next1', S('next/page', 1)),
                   ('close_rev', L(dict(sound='book/close', seed=1, rev=True))),
                   ('open_turn', L(dict(sound='book/open', seed=2, db=-8), dict(sound='page/turn', seed=1, at=0.12)))], False),
    'book_land': ("a paperback book tossed onto a pile, a soft papery thump",
                  ['a punch', 'a door closing', 'a drum hit', 'a body falling'],
                  [('place1', S('book/place', 1)), ('place2', S('book/place', 2)), ('place3', S('book/place', 3, size=0.4)),
                   ('words1', W('a paperback book tossed onto a pile of things, a soft papery thump'))], False),
    # ---- Short 03
    # a single tick reads as a drip (96 % for the best); a tick and a tock read as a clock
    'clock_tick': ("a clock ticking quietly in a still room",
                   ['a wooden knock', 'a finger snap', 'a drip of water', 'a typewriter key'],
                   [('tick1', S('clock/tick', 1)), ('tick2', S('clock/tick', 2)), ('tick3', S('clock/tick', 3)), ('soft1', S('tick/soft', 1)),
                    ('mech1', S('clock/mechanical', 1)), ('mech2', S('clock/mechanical', 2)),
                    ('tt1', S('clock/ticktock', 1, dur=2.0)), ('tt2', S('clock/ticktock', 2, dur=2.0)),
                    ('words1', W('a clock ticking quietly in a still room, tick, tock', dur=1.2)),
                    ('ticktock', L(dict(sound='clock/tick', seed=1), dict(sound='clock/tick', seed=2, at=0.5, db=-3),
                                   dict(sound='clock/tick', seed=1, at=1.0, db=-1))),
                    ('tt3', S('clock/ticktock', 3, dur=2.0)), ('tt4', S('clock/ticktock', 4, dur=2.0, size=-0.4))], False),
    'rush': ("a quick soft whoosh of something rushing away",
             ['a car passing', 'a jet plane', 'a sword swing', 'wind blowing'],
             [('out1', S('swoosh/out', 1)), ('out2', S('swoosh/out', 2)), ('pass1', S('whoosh/pass', 1, size=-0.4)),
              ('soft2', S('whoosh/soft', 2)), ('words1', W('a quick soft whoosh of something rushing away into the distance'))], False),
    'scurry': ("tiny cartoon feet scurrying quickly across a floor, a quick light patter",
               ['rain falling', 'a drum roll', 'a horse galloping', 'fingers typing on a keyboard'],
               [('words1', W('tiny cartoon feet scurrying quickly across a floor, a quick light patter')),
                ('words2', W('tiny cartoon feet scurrying quickly across a floor, a quick light patter', 2)),
                ('words3', W('a mouse scampering quickly across a wooden floor, tiny pattering feet', 3)),
                ('patter', L(*[dict(sound='step/wood', seed=1 + i % 3, size=-0.9, at=0.065 * i, db=-(i % 2) * 3) for i in range(8)]))], False),
    'zip_in': ("a quick tiny comic zip back into place ending in a small bright ping",
               ['a sword swing', 'a slide whistle', 'a phone notification', 'a laser gun'],
               [('up1', S('pro_zip/up', 1)), ('uphi1', S('pro_zip/up_hi', 1)),
                ('words1', W('a quick tiny comic zip back into place ending in a small bright ping')),
                ('up_ping', L(dict(sound='pro_zip/up', seed=1), dict(sound='hover_tick/ping', seed=1, at=0.24, db=-4)))], False),
    'drawer': ("a metal filing cabinet drawer pulled open, a short rolling metal slide",
               ['a train braking', 'a door creaking', 'a sword drawn', 'a skateboard rolling'],
               [('open1', S('open/drawer', 1)), ('open2', S('open/drawer', 2)), ('slide1', S('drawer/slide', 1)),
                ('words1', W('a metal filing cabinet drawer pulled open, a short rolling metal slide')),
                ('words2', W('a metal filing cabinet drawer pulled open, a short rolling metal slide', 2))], False),
    'office': ("the quiet room tone of a small windowless filing office: still air and a faint ventilation hum",
               ['a busy office with people talking', 'rain falling', 'an air conditioner roaring', 'traffic outside'],
               [('quiet1', S('room_tone/quiet', 1, dur=20)),
                ('words1', W('the quiet room tone of a small windowless filing office: still air and a faint ventilation hum (loop)', dur=20)),
                ('words2', W('the quiet room tone of a small windowless filing office: still air and a faint ventilation hum (loop)', 2, dur=20))], True),
    'pupil_slip': ("a tiny quick cartoon slip, a small rubbery squeak sliding away",
                   ['a door creaking', 'a balloon squeaking', 'someone whistling', 'a mouse squeaking'],
                   [('glide1', S('swipe/glide', 1)), ('flick1', S('swipe/flick', 1)), ('panel1', S('slide/panel', 1, size=-0.6)),
                    ('words1', W('a tiny quick cartoon slip, a small rubbery squeak sliding away')),
                    ('words2', W('a tiny quick cartoon slip, a small rubbery squeak sliding away', 2)),
                    ('words3', W('a quick, tiny comic zip as something small slips out of sight', 3))], False),
    'shuffle': ("a deck of playing cards riffle shuffled",
                ['paper being torn', 'a bird flapping its wings', 'rain on a roof', 'a zipper'],
                [('shuffle1', S('cards/shuffle', 1)), ('shuffle2', S('cards/shuffle', 2)), ('shuffle3', S('cards/shuffle', 3)),
                 ('words1', W('a deck of playing cards riffle shuffled once on a table'))], False),
    'bubble_snap': ("a speech bubble snapping into place, a crisp, light cartoon pop",
                    ['a gunshot', 'a cork popping', 'a finger snap', 'a balloon bursting'],
                    [('soft1', S('pop/soft', 1)), ('soft2', S('pop/soft', 2)), ('boop1', S('ui_pop/boop', 1)), ('bubble1', S('pop/bubble', 1)),
                     ('pluck1', S('pop/pluck', 1)), ('words1', W('a speech bubble snapping into place, a crisp light cartoon pop'))], False),
}

# the chosen take of each name, with the reason (name: (lib, variant, why)). Scores are earshot's forced choice alone,
# against the alternatives in LIB; four kinds stay low however they are made (a glass tink reads as glass breaking, a
# page or a cover as paper torn or a slam, one tick as a drip), as Ep01's tissue and lid did: they are kept small, and the
# in-context check (tools/mix_shorts.py --listen) is the one that counts. `rush` is not used: every whoosh read as a
# sword swing (as on Ep01), so the Shorts reuse Ep01's whoosh_soft (90 %, z +3.2, against the same four).
FINAL = {
    # short01
    'unroll': ('unroll', 'long2', 'the form unrolls out of the clip and through the window: 3.1 s (100 %, z +4.9)'),
    'unroll_2': ('unroll', 'long1', 'the unroll carried on to the zip, so the 4.9 s run never repeats itself (99 %, z +4.7)'),
    'key': ('key', 'key2', 'the reluctant key turn, the longer of the two best (100 %, z +4.3): the turn before the click'),
    'glass_lift': ('glass_lift', 'tink_air', 'the case lifted: Ep01\'s dome clink, 4 dB down, then its air whoosh (10 %, z +1.6: '
                                             'alone it reads as glass breaking, 90 %; every glass tink did): kept small'),
    'case_down': ('case_down', 'dome_air', 'a glass case descends and lands over the box: Ep01\'s dome whoosh, 10 dB down, into its clink '
                                           '(15 %, z +2.2; 65 % a coin dropped): the PDF\'s glass clink; the mixer plays it a size bigger '
                                           'for cases 2 and 3 (rate)'),
    'glass_tap': ('glass_tap', 'tick1', 'his fingertips stop on the glass (100 %, z +3.4)'),
    'whip': ('whip', 'cloth1', 'Sam snaps his hand back, a small cloth whip (96 %, z +2.7)'),
    'shoes_down': ('shoes_down', 'wood2', 'the pair set on the floor by the bench, two soft taps (65 %, z +2.8; 30 % a drum hit)'),
    # short02
    'birds': ('birds', 'forest3', 'soft birdsong outside the window (96 %, z +4.3)'),
    'cloud_down': ('cloud_down', 'words1', 'the cloud descends: a soft downward shimmer (100 %, z +3.5)'),
    'phone_ring': ('phone_ring', 'ring2', 'the phone rings: a plain electronic ring, earshot\'s own design, no real app\'s tone (100 %, z +5.3)'),
    'book_open': ('book_open', 'turn2', 'he opens his book: a page turned, quiet (4 %, z +2.1; 96 % paper torn, as every page and cover did): small'),
    'book_land': ('book_land', 'place2', 'a book lands on the pile (60 %, z +2.4; 32 % a punch)'),
    # short03
    'clock_tick': ('clock_tick', 'tick3', 'the blink\'s quiet tick (0 %, z +0.3; 97 % a drip of water, as every single tick did): very low, in the room tone'),
    'clock_tt': ('clock_tick', 'tt2', 'a tick-tock through the arithmetic hold, if one tick is not enough (13 %, z +2.3; 82 % a drip)'),
    'pupil_slip': ('pupil_slip', 'words3', 'the pupils pop out and hop away (100 %, z +6.6)'),
    'scurry': ('scurry', 'patter', 'two pupils scurry in on tiny feet: eight small wooden steps 65 ms apart (84 %, z +4.5)'),
    'zip_in': ('zip_in', 'up_ping', 'the pupils zip back in, a little ping (100 %, z +3.8)'),
    'shuffle': ('shuffle', 'shuffle1', 'the examiner\'s card shuffle (86 %, z +2.4)'),
    'drawer': ('drawer', 'open2', 'a worker pulls a filing drawer (100 %, z +5.6)'),
    'office': ('office', 'quiet1', 'the filing room\'s tone inside Sam\'s head (96 %, z +4.2)'),
    'bubble_snap': ('bubble_snap', 'boop1', 'the speech bubble snaps into place: 323 (98 %, z +3.5)'),
}

# Ep01's library, reused as it is (the mixer reads ep01/audio/sfx/<name>.flac): name -> what it is for here
REUSE = {
    'stamp': 'short01: the guard stamps the form', 'slam': 'short01: the weight under the form slammed down',
    'slap_1': 'short01: the form slammed down; short02: paperwork lands', 'slap_2': 'short02: paperwork lands',
    'slap_3': 'short02: a duller landing', 'card_1': 'short01: the guard flicks the three invitation cards',
    'card_2': 'short01: the second card', 'card_3': 'short01: the third card', 'pat': 'short01: a card lands, soft',
    'pen': 'short01: Sam rings Tuesday; short03: a word circled', 'zip': 'short01: the paper whips out of the window',
    'tissue': 'short01: the pair out of and back into its tissue', 'lace_1': 'short01: the shoelace pull', 'lace_2': 'short01: the other lace',
    'bow': 'short01: the bow pulled tight', 'creak': 'short01: the bench as Sam stands', 'step_shoe': 'short01: Sam walks out',
    'heel_1': 'short01: the guard', 'heel_2': 'short01: the guard', 'hat': 'short01: the guard fixes his hat',
    'clink_1': 'short01: a glass clink, if a case reads better as a ring', 'dome': 'short01: the case lowered over the empty box, soft',
    'room': 'short01 and short03: the room tone', 'hush': 'short01: the crown jewels\' hall',
    'teacup': 'short02: the one teacup clink', 'sip': 'short02: Future Sam sips',
    'thunk': 'short02: a prop lands', 'bounce': 'short02: a prop lands', 'laundry': 'short02: the gym bag lands',
    'flutter': 'short02: the mock tickets flutter down', 'paper_slide': 'short02: the calendar square cleared; short03: a card to the done pile',
    'cal_pop': 'short02: the book placed in the square', 'deflate': 'short02: the cloud settles lower', 'buzz': 'short02: the phone buzzes',
    'whoosh_soft': 'short03: the eyes rush away; the pupils duck; the giant eyes withdraw',
    'tick_1': 'short03: a tiny tick', 'tick_2': 'short03: another tick', 'flip': 'short03: the board flips to GAZE AVERSION',
    'cork_squeak': 'short03: Sam grabs his bubble (a soft squeak)', 'bump': 'short03: the cabinets rattle as the eyes loom closer',
    'pluck_D5': 'short03: the first of the three dots falls (in R2\'s C minor)', 'pluck_C5': 'short03: the second dot',
    'pluck_Bb4': 'short03: the third dot',
}


def reuse_plan():
    """the reused Ep01 sounds, recorded in this plan by reference, with Ep01's own record of each"""
    ep = json.load(open(os.path.join(EP01, 'audio', 'sfx', 'plan.json')))
    out = {}
    for k, why in REUSE.items():
        e = dict(ep[k]); e['file'] = os.path.relpath(os.path.join(EP01, e['file']), SH); e['reused_from'] = 'ep01/audio/sfx'
        e['why_here'] = why; out[k] = e
    return out


if __name__ == '__main__':
    F.LIB = LIB; F.FINAL = FINAL
    cmd = sys.argv[1]; names = sys.argv[2:] or (list(FINAL) if cmd == 'final' else list(LIB))
    {'cand': cand, 'rank': F.rank, 'final': F.final}[cmd](names)
    if cmd == 'final':
        pp = os.path.join(F.SFX, 'plan.json'); plan = json.load(open(pp))
        plan.update(reuse_plan()); json.dump(plan, open(pp, 'w'), indent=1)
        print('plan:', len(plan), 'sounds,', len(REUSE), 'of them Ep01\'s')
