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
    `rev`ersed if asked; `a` (Short 04): start that many seconds in (10 ms fade in), as `b` ends it"""
    return dict(layers=[dict(x) for x in layers])


def make_layers(p, layers):
    import numpy as np, soundfile as sf
    from earshot import api
    parts = []
    for i, l in enumerate(layers):
        l = dict(l); at = l.pop('at', 0.0); db = l.pop('db', 0.0); rev = l.pop('rev', False); b = l.pop('b', None); a = l.pop('a', None)
        if 'ep01' in l:
            x = F.mono(os.path.join(EP01, 'audio', 'sfx', l['ep01'] + '.flac'))
        else:
            tmp = p[:-4] + f'.layer{i}.wav'; api.make(out=tmp, mono=True, **l); x = F.mono(tmp); os.remove(tmp)
        if b: x = F.fade(x[:int(b * F.SR)], 0.0, 0.04)
        if a: x = F.fade(x[int(a * F.SR):], 0.01, 0.0)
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
    # ---- Short 04 (2026-12-14): the PDF's cup rattle, dry thud, door click, conveyor rhythm and clicks; the visitor's
    # steps, the city murmur and the belt's stop. The final cup clink, the room tone and the canvas ticks are Ep01's
    # (REUSE_S04). Ep01's own takes of the nearest sounds are ranked beside the new designs (ep01=), on the same query
    'cup_rattle': ("a teacup rattling on its saucer as the table is bumped, a quick porcelain chatter",
                   ['a glass breaking', 'a bell ringing', 'coins jingling', 'a phone vibrating on a table'],
                   [('words1', W('a teacup rattling on its saucer as the table is bumped, a quick porcelain chatter')),
                    ('words2', W('a teacup rattling on its saucer as the table is bumped, a quick porcelain chatter', 2)),
                    ('words3', W('a china cup jostled on its saucer, clattering briefly and settling', 3)),
                    ('set1', S('cup/set', 1)), ('plate1', S('plate/ceramic', 1, size=-0.5)), ('spoon1', S('spoon/stir', 1, dur=1.0)),
                    ('dice1', S('dice/roll', 1, size=-0.5)),
                    # the cup chatters: four quick clinks of the same cup, each smaller
                    ('chatter', L(dict(sound='cup/set', seed=1), dict(sound='cup/set', seed=2, at=0.065, db=-4),
                                  dict(sound='cup/set', seed=3, at=0.125, db=-8), dict(sound='cup/set', seed=1, at=0.205, db=-13))),
                    ('ep_chatter', L(dict(ep01='teacup'), dict(ep01='teacup', at=0.06, db=-4), dict(ep01='teacup', at=0.115, db=-8),
                                     dict(ep01='teacup', at=0.19, db=-13)))], False),
    'sphere_thud': ("a heavy soft clay ball landing in someone's arms, a dry muffled thud",
                    ['a punch', 'a drum hit', 'a door closing', 'a body falling'],
                    [('words1', W("a heavy clay ball caught against a person's chest, a dry muffled thud")),
                     ('words2', W("a heavy clay ball caught against a person's chest, a dry muffled thud", 2)),
                     ('words3', W('a heavy sandbag caught in both arms, a dull dry thump', 3)),
                     ('thud1', S('hurt/thud', 1)), ('thud2', S('hurt/thud', 2)), ('sack1', S('drop/sack', 1, size=-0.4)),
                     ('bag1', S('bag/drop', 1)), ('soft1', S('thump/soft', 1)), ('land1', S('land/soft', 1)),
                     ('catch', L(dict(sound='leather/grab', seed=1, db=-8), dict(sound='hurt/thud', seed=1, at=0.02))),
                     ('ep_slap3', L(dict(ep01='slap_3'))), ('ep_pat', L(dict(ep01='pat'))), ('ep_thunk', L(dict(ep01='thunk')))], False),
    'door_click': ("a door closing quietly in another room, a soft latch click",
                   ['a gunshot', 'a light switch', 'a knock on a door', 'a camera shutter'],
                   [('words1', W('a door closing quietly in another room, a soft latch click')),
                    ('words2', W('a door closing quietly in another room, a soft latch click', 2)),
                    ('close1', S('close/door', 1)), ('close2', S('close/door', 2)), ('close3', S('door/close', 1, size=-0.4)),
                    ('latch1', S('lock/latch', 1)), ('latch2', S('lock/latch', 2)), ('thump1', S('thump/door', 1)),
                    ('cupboard1', S('cupboard/shut', 1)), ('ep_hook', L(dict(ep01='hook')))], False),
    'conveyor': ("a small conveyor belt running steadily, a soft mechanical rumble and a regular clack of rollers",
                 ['a train passing', 'a washing machine', 'rain on a roof', 'a car engine idling'],
                 [('words1', W('a small conveyor belt running steadily, a soft mechanical rumble and a regular clack of rollers (loop)', dur=12)),
                  ('words2', W('a small conveyor belt running steadily, a soft mechanical rumble and a regular clack of rollers (loop)', 2, dur=12)),
                  ('words3', W('a small machine running, a steady rhythmic mechanical clatter (loop)', 3, dur=12)),
                  ('factory1', S('factory/workshop', 1, dur=12)), ('skate1', S('skateboard/roll', 1, size=-0.4)),
                  ('washer1', S('washing_machine/spin', 1, dur=12)), ('ep_trolley', L(dict(ep01='trolley'))),
                  # built belts, 4.0 s, so the mixer's loop (1 s crossfade, the right channel half a length on) keeps the
                  # rollers on one 0.25 s grid: a low hum under small dry roller clacks, every other one softer
                  ('belt_wood', L(dict(sound='fridge/hum', seed=1, dur=4.0, db=-12),
                                  *[dict(sound='tick/wood', seed=1 + i % 3, size=-0.5, at=0.25 * i, db=-6 - (i % 2) * 5) for i in range(16)])),
                  ('belt_dial', L(dict(sound='fridge/hum', seed=1, dur=4.0, db=-12),
                                  *[dict(sound='dial/click', seed=1 + i % 2, size=-0.4, at=0.25 * i, db=-8 - (i % 2) * 5) for i in range(16)])),
                  ('skate_mid', L(dict(sound='skateboard/roll', seed=1, size=-0.4, a=1.0, b=5.0)))], True),
    'conv_click': ("a single mechanical click of a machine's ratchet, a small dry metal clack",
                   ['a clock ticking', 'a camera shutter', 'a gunshot', 'a keyboard key'],
                   [('words1', W("a single mechanical click of a machine's ratchet, a small dry metal clack")),
                    ('words2', W("a single mechanical click of a machine's ratchet, a small dry metal clack", 2)),
                    ('dial1', S('dial/click', 1)), ('dial2', S('dial/click', 2)), ('key1', S('toggle/key_down', 1)),
                    ('tick1', S('tick/metal', 1, size=-0.4)), ('ratchet1', L(dict(sound='ratchet/wrench', seed=1, b=0.11))),
                    ('ep_hook', L(dict(ep01='hook')))], False),
    'conv_stop': ("a small machine winding down and stopping, a slowing mechanical whir ending in a soft clunk",
                  ['a car braking', 'a door closing', 'an engine starting', 'a gunshot'],
                  [('words1', W('a small machine winding down and stopping, a slowing mechanical whir ending in a soft clunk')),
                   ('words2', W('a small machine winding down and stopping, a slowing mechanical whir ending in a soft clunk', 2)),
                   ('words3', W('a conveyor belt slowing to a stop, the rollers clacking slower and slower, then a soft clunk', 3)),
                   ('switch1', S('switch/industrial', 1, size=-0.6)), ('shred1', S('shredder/paper', 1)),
                   # the shredder's own stop: its last 2.3 s (the run is level to 4.3 s, then it winds down)
                   ('shred_tail', L(dict(sound='shredder/paper', seed=1, a=4.25))),
                   ('shred_tail2', L(dict(sound='shredder/paper', seed=2, a=4.25))),
                   ('rocker', L(dict(sound='toggle/rocker_off', seed=1)))], False),
    'visitor_step': ("a firm footstep in hard shoes on a wooden floor",
                     ['a door knock', 'a drum hit', 'a clock ticking', 'high heels'],
                     [('words1', W('a firm footstep in hard leather shoes on a wooden floor')),
                      ('words2', W('a firm footstep in hard leather shoes on a wooden floor', 2)),
                      ('wood1', S('step/wood', 1)), ('wood2', S('step/wood', 2)), ('wood3', S('step/wood', 3)),
                      ('board1', S('step/floorboard', 1)), ('board2', S('step/floorboard', 2)), ('tile1', S('step/tile', 1)),
                      ('ep_step', L(dict(ep01='step_shoe')))], False),
    'city': ("a distant city murmur: many people talking softly far away and faint traffic, no clear words",
             ['rain falling', 'a crowd cheering', 'a busy motorway', 'a restaurant with clinking dishes'],
             [('words1', W('a distant city murmur: many people talking softly far away and faint traffic, no clear words (loop)', dur=20)),
              ('words2', W('a distant city murmur: many people talking softly far away and faint traffic, no clear words (loop)', 2, dur=20)),
              ('street1', S('city/street', 1, dur=20)), ('street2', S('city/street', 2, dur=20)), ('distant1', S('city/distant', 1, dur=20)),
              ('cafe1', S('cafe/busy', 1, dur=20)), ('ep_street', L(dict(ep01='street'))), ('ep_cafe', L(dict(ep01='cafe'))),
              ('words3', W('a quiet city square, a soft murmur of passers-by and distant traffic (loop)', 3, dur=20)),
              ('words4', W('a quiet city square, a soft murmur of passers-by and distant traffic (loop)', 4, dur=20))], True),
}
# ---- Shorts 05 and 06 (2026-12-16): what the PDF's Animation & Sound column asks for that neither library has. The
# rest is reused (REUSE_S0506): the shoe taps, the brass click and clasp (Ep01's hook), the glass squeak, the cards, the
# folds, the ticks, the page turns, the pencil scratches, the room. Ep01's nearest takes are ranked beside the new ones
LIB.update({
    'brush_rasp': ("a dry paintbrush dragged across rough paper, a short bristly rasp",
                   ['a broom sweeping', 'paper being torn', 'a zipper', 'sandpaper on wood'],
                   [('words1', W('a dry paintbrush dragged once across rough paper, a short bristly rasp')),
                    ('words2', W('a dry paintbrush dragged once across rough paper, a short bristly rasp', 2)),
                    ('words3', W('a stiff dry brush stroke on a canvas, a short scratchy swish', 3)),
                    ('pencil1', S('pencil/write', 1, dur=0.8)), ('ep_pen', L(dict(ep01='pen', b=0.7)))], False),
    'wood_clack': ("a stack of wooden picture frames turned over together onto a table, one flat wooden clack",
                   ['a gunshot', 'a door knock', 'a drum hit', 'hands clapping'],
                   [('gavel1', S('gavel/strike', 1)), ('gavel2', S('gavel/strike', 2)), ('clap1', S('clapperboard/clap', 1)),
                    ('knock1', S('knock/table', 1)), ('book1', S('book/close', 1)), ('book2', S('book/close', 2)),
                    ('words1', W('wooden picture frames all turned face down onto a table at once, one flat wooden clack')),
                    ('words2', W('wooden picture frames all turned face down onto a table at once, one flat wooden clack', 2)),
                    ('ep_thunk', L(dict(ep01='thunk')))], False),
    'pencil_click': ("a mechanical pencil clicked once, a tiny plastic click",
                     ['a light switch', 'a gunshot', 'a clock ticking', 'a door knock'],
                     [('ball1', S('pen/ballpoint', 1)), ('ball2', S('pen/ballpoint', 2)), ('ball3', S('pen/ballpoint', 3)),
                      ('cap1', S('pen/cap', 1)), ('mouse1', S('click/mouse', 1)),
                      ('words1', W('a mechanical pencil clicked once with the thumb, a tiny plastic click')),
                      ('words2', W('a mechanical pencil clicked once with the thumb, a tiny plastic click', 2))], False),
    'chime': ("a big old clock chiming once, one heavy low bell strike ringing out",
              ['a gong', 'a doorbell', 'a bicycle bell', 'a glass breaking'],
              [('words1', W('a grandfather clock striking once, one heavy low bell chime ringing out', dur=4.0)),
               ('words2', W('a grandfather clock striking once, one heavy low bell chime ringing out', 2, dur=4.0)),
               ('words3', W('a single deep clock chime, a heavy bell struck once and left to ring', 3, dur=4.0)),
               ('pan1', S('saucepan/hit', 1)), ('desk_low', S('bell/desk', 1, st=-12)), ('shop_low', S('bell/shop', 1, st=-10)),
               ('ep_bell_low', L(dict(ep01='bell_1')))], False),
})
S05_06_NAMES = ['brush_rasp', 'wood_clack', 'pencil_click', 'chime']
S04_NAMES = ['cup_rattle', 'sphere_thud', 'door_click', 'conveyor', 'conv_click', 'conv_stop', 'visitor_step', 'city']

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
# Short 04 (2026-12-14). The dry thud is Ep01's thunk, reused (REUSE_S04): it beat every new design (96 %, z +3.2; the
# worded thuds read as a door closing, the thumps as a punch, a drum hit or a body falling, as Ep01's soft thuds did)
FINAL_S04 = {
    'cup_rattle': ('cup_rattle', 'plate1', 'the sphere jostles the tea: four quick light china knocks in 0.5 s, then the ring (100 %, z +5.5)'),
    'sphere_set': ('sphere_thud', 'soft1', 'the payoff: the sphere set on the table, a soft low thump under the clink (73 %, z +3.2; 27 % a drum hit): small'),
    'door_click': ('door_click', 'words2', 'the visitor has gone: a door closing quietly off, its latch the peak at 1.0 s (99 %, z +4.4)'),
    'visitor_step': ('visitor_step', 'board2', 'the visitor walks in: a firm step on a wooden floor, heel and toe (100 %, z +3.8)'),
    'visitor_step_2': ('visitor_step', 'board1', 'the other foot, another take, so the steps alternate (100 %, z +3.5)'),
    'conveyor': ('conveyor', 'skate_mid', "the replay machine's belt: the steady middle of a roll, wheels ticking over joints, 4.0 s, so it "
                                          "loops (94 %, z +1.8; Ep01's trolley ties at 94 % but bumps at 2.75 s, which a loop would repeat)"),
    'conv_click': ('conv_click', 'ratchet1', 'the ratchet steps one tooth a pass: the first click of a socket wrench, 0.11 s, so the '
                                             'fastest passes stay apart (99 %, z +3.7)'),
    'conv_stop': ('conv_stop', 'shred_tail', "the belt winds down and stops on 'reappraisal': a shredder's own run-down, its last 2.3 s "
                                             "(99 %, z +3.3; the whole shredder 100 % but it starts and runs first)"),
    'city': ('city', 'words3', 'the contagion beat: a quiet city square, a murmur of passers-by and far traffic (62 %, z +2.9; 22 % a crowd '
                               'cheering, as every murmur read): a bed under the voice and R2'),
}
FINAL.update(FINAL_S04)
# Shorts 05 and 06 (2026-12-16). The brush rasp is Ep01's pen, reused (REUSE_S0506): cut at 0.7 s it beat every new
# design (rank.json 'brush_rasp', ep_pen 98 %, z +5.5; the worded brushes read as paper torn)
FINAL_S0506 = {
    'wood_clack': ('wood_clack', 'gavel1', "short05: all thirty frames turn over on 'All thirty': one flat wooden clack, half a "
                                           "second after the question (99 %, z +3.2; the worded clacks read as a gunshot)"),
    'pencil_click': ('pencil_click', 'ball1', "short06: Sam's mechanical pencil, at the open and again as the artist leans out "
                                              "(100 %, z +4.7)"),
    'chime': ('chime', 'words1', "short06: the giant clock's one heavy chime on 'nineteen', and the one distant chime at the end "
                                 "(79 %, z +2.2; 20 % a doorbell, as every bell did)"),
}
FINAL.update(FINAL_S0506)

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


# Short 04's reuses of Ep01's library. Every one is already in REUSE (for 01-03), so its entry is left as it was and
# gains a 'why_short04'; a name new to the Shorts would get its own entry
REUSE_S04 = {
    'thunk': "short04: the dry thud as the sphere lands in Sam's arms (it beat every new design in the ranking, rank.json "
             "'sphere_thud', 96 %, z +3.2)",
    'teacup': 'short04: the final quiet cup clink (the PDF), as the sphere is set on the table',
    'room': "short04: the tea room's soft tone, the cold open, Sam alone and the payoff",
    'tick_1': 'short04: the research canvas ticks (the password dots, source card [2], the three findings)',
    'tick_2': 'short04: the other canvas tick, so runs alternate',
    'step_shoe': 'short04: Sam steps off the belt',
    'pluck_C4': "short04: the music's button, R2's tonic as the belt halts (in R2's C minor)",
    'whoosh_soft': "short04: the memory frame grows out of the participant's head, and opens into two paths",
    'bubble': "short04: a small sphere pops up on participant A's desk as he gets angrier",
}


# Shorts 05 and 06's reuses of Ep01's library: names already in REUSE gain a 'why_short05_06'
REUSE_S0506 = {
    'step_shoe': 'short05: the guard rises on tiptoe beside HUMAN (soft shoe taps)',
    'hook': "short05: the brass click as the guard flips HUMAN to AI (2.5 s), and the rope's clasp at the end",
    'pen': "short05: the dry brush rasp (cut at 0.7 s: rank.json 'brush_rasp', 98 %, z +5.5); short06: the pencil scratches",
    'cork_squeak': "short05: one tiny squeak of the magnifying glass",
    'card_1': 'short05: the thirty frames settle like playing cards', 'card_2': 'short05: the same', 'card_3': 'short05: the same',
    'pat': 'short05: a frame lands, soft',
    'tick_1': 'short05: the two offset clicks as the labels settle; short06: the restrained ticks',
    'tick_2': 'short05: the second click; short06: the second tick',
    'fold': 'short05: BEAUTY, DEPTH and VALUE unfold, three light paper folds',
    'flip': 'short06: the page turns (campus paper, calendars)',
    'room': "short05: the gallery's tone, returning at 31.5 s; short06: the gallery",
    'hush': "short06: the endless gallery's hush in the pullback",
}


def reuse_plan():
    """the reused Ep01 sounds, recorded in this plan by reference, with Ep01's own record of each"""
    ep = json.load(open(os.path.join(EP01, 'audio', 'sfx', 'plan.json')))
    out = {}
    for k, why in REUSE.items():
        e = dict(ep[k]); e['file'] = os.path.relpath(os.path.join(EP01, e['file']), SH); e['reused_from'] = 'ep01/audio/sfx'
        e['why_here'] = why; out[k] = e
    for k, why in REUSE_S04.items():
        if k in out:
            out[k]['why_short04'] = why
        else:
            e = dict(ep[k]); e['file'] = os.path.relpath(os.path.join(EP01, e['file']), SH); e['reused_from'] = 'ep01/audio/sfx'
            e['why_here'] = why; out[k] = e
    for k, why in REUSE_S0506.items():
        if k in out:
            out[k]['why_short05_06'] = why
        else:
            e = dict(ep[k]); e['file'] = os.path.relpath(os.path.join(EP01, e['file']), SH); e['reused_from'] = 'ep01/audio/sfx'
            e['why_here'] = why; out[k] = e
    return out


if __name__ == '__main__':
    F.LIB = LIB; F.FINAL = FINAL
    cmd = sys.argv[1]; names = sys.argv[2:] or (list(FINAL) if cmd == 'final' else list(LIB))
    if names == ['short04']:                  # Short 04's names only (its finals: FINAL_S04's)
        names = list(FINAL_S04) if cmd == 'final' else S04_NAMES
    if names == ['short05_06']:               # Shorts 05 and 06's new names only (their finals: FINAL_S0506's)
        names = list(FINAL_S0506) if cmd == 'final' else S05_06_NAMES
    {'cand': cand, 'rank': F.rank, 'final': F.final}[cmd](names)
    if cmd == 'final':
        pp = os.path.join(F.SFX, 'plan.json'); plan = json.load(open(pp))
        plan.update(reuse_plan()); json.dump(plan, open(pp, 'w'), indent=1)
        print('plan:', len(plan), 'sounds,', len(REUSE), 'of them Ep01\'s')
