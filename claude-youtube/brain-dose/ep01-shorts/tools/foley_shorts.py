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

# name: (what it should be, what it must not be heard as, [candidates], bed?)
LIB = {
    # ---- Short 01
    'unroll': ("a long strip of paper unrolling from a roll and spilling across a floor, a long dry papery rustle",
               ['paper being torn', 'a gust of wind', 'a zipper', 'rain falling'],
               [('words1', W('a long strip of paper unrolling from a roll and spilling across a wooden floor, a long dry papery rustle')),
                ('words2', W('a long strip of paper unrolling from a roll and spilling across a wooden floor, a long dry papery rustle', 2)),
                ('words3', W('a roll of paper unrolled quickly along a floor, a continuous papery rustle', 3)),
                ('page_low', S('paper/page', 2, st=-5)), ('slide1', S('slide/paper', 1, st=-3)), ('peel1', S('tape/peel', 1, st=-4))], False),
    'key': ("a small key turned slowly in a stiff old lock, a grudging metal click",
            ['keys jingling', 'a door knock', 'a light switch', 'a gunshot'],
            [('key1', S('lock/key', 1)), ('key2', S('lock/key', 2)), ('key3', S('lock/key', 3, size=-0.4)),
             ('key4', S('lock/key', 4, size=-0.6)), ('words1', W('a small key turned slowly and reluctantly in a stiff old lock, a grudging metal click')),
             ('words2', W('a small key turned slowly and reluctantly in a stiff old lock, a grudging metal click', 2))], False),
    'glass_lift': ("a glass display case lifted off its wooden base, a light glassy ring and a soft lift of air",
                   ['two wine glasses clinking', 'a door opening', 'a bell ringing', 'a gust of wind'],
                   [('words1', W('a glass display case lifted off its wooden base, a light glassy ring and a soft lift of air')),
                    ('words2', W('a glass display case lifted off its wooden base, a light glassy ring and a soft lift of air', 2)),
                    ('words3', W('a glass lid lifted, a faint glassy shimmer', 3)),
                    ('tap1', S('glass/tap', 1, size=0.4)), ('knock1', S('glass/knock', 1, size=0.6))], False),
    'case_down': ("a glass display case set down on its wooden base, a small glassy clink and a soft knock",
                  ['two wine glasses clinking', 'a door knock', 'a bell ringing', 'a drum hit'],
                  [('set1', S('glass/set', 1, size=0.5)), ('set2', S('glass/set', 2, size=0.5)), ('set3', S('glass/set', 3, size=0.7)),
                   ('knock2', S('glass/knock', 2, size=0.6)),
                   ('words1', W('a glass display case set down on its wooden base, a small glassy clink and a soft knock')),
                   ('words2', W('a glass display case set down on its wooden base, a small glassy clink and a soft knock', 2))], False),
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
    'book_open': ("a hardback book opened quietly, the cover lifting and a soft flutter of pages",
                  ['a door opening', 'a book slammed shut', 'paper being torn', 'a bird flapping its wings'],
                  [('open1', S('book/open', 1)), ('open2', S('book/open', 2)), ('open3', S('book/open', 3, size=0.4)),
                   ('words1', W('a hardback book opened quietly, the cover lifting and a soft flutter of pages')),
                   ('words2', W('a hardback book opened quietly, the cover lifting and a soft flutter of pages', 2))], False),
    'book_land': ("a paperback book tossed onto a pile, a soft papery thump",
                  ['a punch', 'a door closing', 'a drum hit', 'a body falling'],
                  [('place1', S('book/place', 1)), ('place2', S('book/place', 2)), ('place3', S('book/place', 3, size=0.4)),
                   ('words1', W('a paperback book tossed onto a pile of things, a soft papery thump'))], False),
    # ---- Short 03
    'clock_tick': ("one quiet tick of a clock in a still room",
                   ['a wooden knock', 'a finger snap', 'a drip of water', 'a typewriter key'],
                   [('tick1', S('clock/tick', 1)), ('tick2', S('clock/tick', 2)), ('tick3', S('clock/tick', 3)), ('soft1', S('tick/soft', 1))], False),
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

# the chosen take of each name, with the reason; filled from rank.json once ranked (name: (lib, variant, why))
FINAL = {}

# Ep01's library, reused as it is (the mixer reads ep01/audio/sfx/<name>.flac): name -> what it is for here
REUSE = {
    'stamp': 'short01: the guard stamps the form', 'slam': 'short01: the weight under the guard\'s stamp',
    'slap_1': 'short01: the form slammed down; short02: paperwork lands', 'slap_2': 'short02: paperwork lands',
    'slap_3': 'short02: a duller landing', 'card_1': 'short01: the guard deals the three invitation cards',
    'card_2': 'short01: the second card', 'card_3': 'short01: the third card', 'pen': 'short01: Sam fills in the form, circles Tuesday',
    'lace_1': 'short01: the shoelace pull', 'lace_2': 'short01: the other lace', 'bow': 'short01: the bow pulled tight',
    'creak': 'short01: the bench as Sam sits', 'step_shoe': 'short01: Sam walks out', 'heel_1': 'short01: the guard',
    'heel_2': 'short01: the guard', 'clink_1': 'short01: a glass clink, if a case reads better as a wine-glass ring',
    'dome': 'short01: a glass case set down (Ep01\'s glass dome)', 'room': 'short01 and short03: the room tone',
    'hush': 'short01: the crown jewels\' hall', 'teacup': 'short02: the one teacup clink', 'sip': 'short02: Future Sam sips',
    'thunk': 'short02: a prop lands', 'bounce': 'short02: a prop lands', 'laundry': 'short02: the gym bag lands',
    'flutter': 'short02: the mock tickets flutter down; the note card drops', 'paper_slide': 'short02: the calendar square cleared',
    'cal_pop': 'short02: the book placed in the square', 'deflate': 'short02: the cloud settles lower', 'buzz': 'short02: the phone buzzes',
    'tick_1': 'short03: a quiet tick', 'tick_2': 'short03: another tick', 'flip': 'short03: a question card turned',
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
    {'cand': F.cand, 'rank': F.rank, 'final': F.final}[cmd](names)
    if cmd == 'final':
        pp = os.path.join(F.SFX, 'plan.json'); plan = json.load(open(pp))
        plan.update(reuse_plan()); json.dump(plan, open(pp, 'w'), indent=1)
        print('plan:', len(plan), 'sounds,', len(REUSE), 'of them Ep01\'s')
