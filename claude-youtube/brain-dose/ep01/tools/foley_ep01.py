#!/usr/bin/env python3
"""The pilot's foley (00:00-00:45): a small, dry library, made by earshot and chosen by earshot.

    /home/user/leonxlnx/earshot/.venv/bin/python tools/foley_ep01.py cand [names]   -> audio/gen/cand_<name>__<variant>.wav
    /home/user/leonxlnx/earshot/.venv/bin/python tools/foley_ep01.py rank [names]   -> audio/gen/rank.json
    /home/user/leonxlnx/earshot/.venv/bin/python tools/foley_ep01.py final [names]  -> audio/sfx/<name>.flac, audio/sfx/plan.json
    (the word 'episode' in place of names means every Ep01 sound: EP_LIB / EP_FINAL)
    /home/user/leonxlnx/earshot/.venv/bin/python tools/foley_ep01.py notes          -> audio/sfx/pluck_<note>.flac (section 6's spiral)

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

# ---- the whole episode (sections 3-19): the acts' locked cues (design/cues_act2-5.json). W: a worded design, seeded
def W(want, seed=1, **kw): return dict(want=want, seed=seed, **kw)
def S(sound, seed=1, **kw): return dict(sound=sound, seed=seed, **kw)


EP_LIB = {
    # act 2: the dinners, the study, the spiral, the wing, the cake, the voucher
    'cork_squeak': ("a cork twisted in the neck of a wine bottle, a small rubbery squeak",
                    ['a mouse squeaking', 'a door creaking', 'a bird chirping', 'a rubber duck squeaked'],
                    [('toy1', S('toy/squeak', size=-0.6)), ('cork1', S('cork/bottle')), ('creak1', S('swing/creak', size=-0.8)),
                     ('words1', W('a cork twisted in the neck of a wine bottle, a small rubbery squeak')),
                     ('words2', W('a cork twisted in the neck of a wine bottle, a small rubbery squeak', 2))], False),
    'cork_pop': ("a wine cork pulled out of a bottle, a soft hollow pop",
                 ['a gunshot', 'a balloon popping', 'a champagne cork flying', 'a drum hit'],
                 [('pop1', S('cork/pop')), ('pop2', S('cork/pop', 2, size=-0.4)), ('bottle1', S('cork/bottle', 2)),
                  ('open1', S('bottle/open')), ('mouth1', S('pop/mouth'))], False),
    'pour': ("red wine poured into a glass, a short gentle glug",
             ['a toilet flushing', 'rain falling', 'a tap running', 'a kettle boiling'],
             [('drink1', S('drink/pour', dur=1.6)), ('drink2', S('drink/pour', 2, dur=1.6)), ('water1', S('water/pour', dur=1.6)),
              ('words1', W('red wine poured into a wine glass, a short gentle glug', dur=1.6))], False),
    'bottle_hop': ("a glass bottle hopping onto a wooden table, a small glassy knock",
                   ['a door knock', 'a drum hit', 'a bell ringing', 'a coin dropped'],
                   [('knock1', S('glass/knock')), ('set1', S('glass/set')), ('set2', S('glass/set', 2)), ('tap1', S('glass/tap')),
                    ('words1', W('a glass bottle set down with a hop on a wooden table, a small glassy knock'))], False),
    'clink': ("two wine glasses clinking in a toast, one bright short ring",
              ['a bell ringing', 'a coin dropped', 'keys jingling', 'a glass breaking'],
              [('cheers1', S('glass/cheers')), ('cheers2', S('glass/cheers', 2)), ('clink1', S('glass/clink')), ('clink2', S('glass/clink', 2))], False),
    'chair': ("a wooden chair pulled out from a dinner table, a short scrape on the floor",
              ['a door creaking', 'a car skidding', 'a cello note', 'a pig squealing'],
              [('drawer1', S('drawer/wood')), ('panel3', S('slide/panel', 3)),
               ('words1', W('a wooden chair pulled out from a dinner table, a short scrape on a wooden floor')),
               ('words2', W('a wooden chair pulled out from a dinner table, a short scrape on a wooden floor', 2))], False),
    'fork_tap': ("a fork tapping a dinner plate, a small ceramic tink",
                 ['a bell ringing', 'a coin dropped', 'a glass breaking', 'a keyboard key'],
                 [('plate1', S('cutlery/plate')), ('plate2', S('cutlery/plate', 2)), ('set1', S('plate/set', size=-0.6)), ('tick1', S('tick/glass'))], False),
    'pea': ("a fork nudging a pea across a plate, a tiny scrape",
            ['a mouse squeaking', 'a door creaking', 'paper tearing', 'a record scratch'],
            [('plate3', S('cutlery/plate', 3, size=-0.8)), ('words1', W('a fork nudging a pea across a china plate, a tiny scrape')),
             ('words2', W('a fork nudging a pea across a china plate, a tiny scrape', 2))], False),
    'cushion': ("a velvet cushion plumping up, a soft muffled fabric puff",
                ['a gust of wind', 'a drum hit', 'a door closing', 'a balloon popping'],
                [('soft1', S('thump/soft', 2)), ('sofa1', S('sofa/sit', size=-0.5)), ('puff1', S('blow/puff')),
                 ('rustle3', S('cloth/rustle', 3, size=-0.5)), ('words1', W('a velvet cushion plumping up, a soft muffled fabric puff'))], False),
    'cushion_slide': ("a velvet cushion sliding under a bottle, a soft fabric slide",
                      ['wind blowing', 'a car passing', 'paper tearing', 'a whip crack'],
                      [('wcloth5', S('whoosh/cloth', 5, size=-0.6)), ('swipe3', S('swipe/cloth', 3)), ('rustle4', S('cloth/rustle', 4)),
                       ('words1', W('a velvet cushion sliding across a table, a soft fabric slide'))], False),
    'drill': ("a small cordless drill rattling for a moment",
              ['a dentist drill', 'a motorbike', 'a bee buzzing', 'a lawn mower'],
              [('drill1', S('drill/electric', dur=0.6)), ('drill2', S('drill/electric', 2, dur=0.6)),
               ('words1', W('a small cordless drill rattling for a moment', dur=0.6))], False),
    'hammer': ("a hammer knocking on a wooden scaffold",
               ['a door knock', 'a gunshot', 'a drum hit', 'a clock ticking'],
               [('nail1', S('hammer/nail')), ('nail2', S('hammer/nail', 2)), ('wood1', S('hit/wood')),
                ('words1', W('a hammer knocking twice on a wooden scaffold'))], False),
    'thunk': ("a heavy stone block set down on a stone floor, a dull thunk",
              ['a door slamming', 'a drum hit', 'an explosion', 'a car crash'],
              [('floor1', S('heavy_drop/floor', size=-0.4)), ('wood1', S('land/wood')), ('concrete1', S('land/concrete')),
               ('words1', W('a heavy stone block set down on a stone floor, a dull thunk'))], False),
    'flutter': ("a tiny paper invitation fluttering down onto a desk",
                ['a bird flapping its wings', 'wind blowing', 'a moth', 'paper tearing'],
                [('flick4', S('flick/paper', 4)), ('card4', S('paper/card', 4)), ('wings1', S('wings/flap', size=-0.9)),
                 ('words1', W('a tiny paper card fluttering down onto a desk'))], False),
    'stamp': ("a rubber stamp pressed down hard on paper, a firm muffled thump",
              ['a door knock', 'a drum hit', 'a gunshot', 'a stapler'],
              [('press1', S('stamp/press')), ('press2', S('stamp/press', 2)), ('press3', S('stamp/press', 3)),
               ('words1', W('a rubber stamp pressed down hard on paper, a firm muffled thump'))], False),
    'trolley': ("a small cake trolley rolling across a stone floor, rattling little wheels",
                ['a skateboard', 'a train passing', 'a car driving past', 'a shopping cart crash'],
                [('skate1', S('skateboard/roll', dur=1.3)), ('chair1', S('office_chair/roll', dur=1.3)),
                 ('words1', W('a small cake trolley rolling across a stone floor, rattling little wheels', dur=1.3)),
                 ('words2', W('a small cake trolley rolling across a stone floor, rattling little wheels', 2, dur=1.3))], False),
    'bump': ("a small trolley bumping to a stop, a light rattle and knock",
             ['a door knock', 'a car crash', 'a drum hit', 'a gunshot'],
             [('table1', S('knock/table')), ('wood2', S('hit/wood', 2, size=-0.4)), ('rattle1', S('chain/rattle', size=-0.8)),
              ('words1', W('a small metal trolley bumping to a stop, a light rattle and knock'))], False),
    'dome_whoosh': ("a glass dome lowered from above, a soft airy whoosh",
                    ['wind blowing', 'a jet plane', 'a sword swing', 'a car passing'],
                    [('soft1', S('whoosh/soft')), ('airy2', S('whoosh/airy', 2)), ('swin3', S('swoosh/in', 3))], False),
    'dome': ("a glass cake dome set down over a plate, a delicate glass clink",
             ['a bell ringing', 'a glass breaking', 'a coin dropped', 'keys jingling'],
             [('set3', S('glass/set', 3)), ('tap2', S('glass/tap', 2)), ('cup1', S('cup/set')), ('knock2', S('glass/knock', 2))], False),
    'icing': ("soft cake icing sagging, a tiny wet squelch",
              ['a fart', 'a footstep in mud', 'a splash', 'a kiss'],
              [('mud1', S('step/mud', size=-0.9)), ('plop1', S('water/plop', size=-0.8)),
               ('words1', W('soft cake icing sagging, a tiny wet squelch')), ('words2', W('soft cake icing sagging, a tiny wet squelch', 2))], False),
    'paper_slide': ("paper cards sliding on a table, a short paper slide",
                    ['a sword swing', 'paper tearing', 'a gust of wind', 'a drawer opening'],
                    [('slide1', S('slide/paper')), ('slide2', S('slide/paper', 2)), ('card5', S('paper/card', 5))], False),
    # act 3: the café, the study's numbers, the calendar
    'puff': ("a tiny soft puff, a small cloud of thought appearing",
             ['a gunshot', 'a balloon popping', 'a drum hit', 'a sneeze'],
             [('soft1', S('pop/soft')), ('appear1', S('thump/appear')), ('puff2', S('blow/puff', 2, size=-0.6))], False),
    'bubble': ("a thought bubble popping into view, a soft round pop",
               ['a gunshot', 'a balloon bursting', 'a drum hit', 'a cork popping'],
               [('bubble1', S('pop/bubble')), ('bubble2', S('pop/bubble', 2)), ('blip1', S('blip/soft'))], False),
    'bell': ("a small bell on a café counter, one bright ding",
             ['a phone ringing', 'a church bell', 'a glass breaking', 'a microwave beep'],
             [('desk1', S('bell/desk')), ('desk2', S('bell/desk', 2)), ('shop1', S('bell/shop')), ('elev1', S('elevator/ding'))], False),
    'cal_pop': ("a paper block popping onto a calendar, a small papery pop",
                ['a gunshot', 'a balloon popping', 'a drum hit', 'a cork popping'],
                [('card6', S('paper/card', 6, size=-0.5)), ('soft2', S('pop/soft', 2)),
                 ('words1', W('a small paper block popping onto a paper calendar, a small papery pop'))], False),
    'tick': ("a small paper block ticking into place, a tiny dry tick",
             ['a clock ticking', 'a keyboard key', 'a drum hit', 'a door knock'],
             [('soft1', S('tick/soft')), ('wood3', S('tick/wood', 3, size=-0.6)), ('tock1', S('tock/wood', size=-0.6))], False),
    'shudder': ("a paper block shuddering, a quick papery rattle",
                ['a snake rattle', 'a drum roll', 'teeth chattering', 'a door knock'],
                [('crumple1', S('paper/crumple', size=-0.7)), ('shake1', S('shaker/tick')),
                 ('words1', W('a small paper block shuddering on a table, a quick papery rattle'))], False),
    'scrape': ("a paper block shoved along a floor, a short scrape",
               ['a car skidding', 'a door creaking', 'paper tearing', 'a sword swing'],
               [('slide3', S('slide/paper', 3)), ('panel2', S('slide/panel', 2)),
                ('words1', W('a small paper block shoved along a wooden floor, a short scrape'))], False),
    'tumble': ("a paper block tipping off an edge and dropping, a little falling whoosh",
               ['a bomb falling', 'a gust of wind', 'a drum hit', 'a person falling'],
               [('fall1', S('fall/air')), ('drop1', S('drop/sack', size=-0.8)),
                ('words1', W('a small paper block tipping off an edge and dropping away, a little falling whoosh'))], False),
    'flip': ("a big calendar page flipping over, a crisp paper flip",
             ['a sword swing', 'a gust of wind', 'a book slammed shut', 'paper tearing'],
             [('turn1', S('page/turn')), ('page7', S('paper/page', 7)), ('next1', S('next/page'))], False),
    'whoosh_soft': ("a picture sliding away, a soft short whoosh",
                    ['wind blowing', 'a jet plane', 'a sword swing', 'a car passing'],
                    [('soft3', S('whoosh/soft', 3)), ('pass1', S('pass/air')), ('slide4', S('slide/paper', 4))], False),
    # act 4: the phone, the chores, the cloud
    'buzz': ("a phone vibrating on a table, a short buzz",
             ['a bee buzzing', 'an electric razor', 'a fly', 'a doorbell'],
             [('vib1', S('phone/vibrate', dur=0.4)), ('vib2', S('phone/vibrate', 2, dur=0.4))], False),
    'laundry': ("a heap of laundry dropped on the floor, a soft fabric flump",
                ['a drum hit', 'a door closing', 'a body falling', 'a gust of wind'],
                [('bag1', S('bag/drop')), ('sofa2', S('sofa/sit', 2)), ('soft3', S('thump/soft', 3)),
                 ('words1', W('a heap of laundry dropped on the floor, a soft fabric flump'))], False),
    'groceries': ("paper grocery bags set down, a crinkly paper crunch",
                  ['a fire crackling', 'rain falling', 'paper tearing', 'footsteps in leaves'],
                  [('crumple2', S('paper/crumple', 2)), ('crisp1', S('crisp_packet/rustle')),
                   ('words1', W('two paper grocery bags set down, a crinkly paper crunch'))], False),
    'slap': ("an envelope slapped onto a pile of mail, a flat paper slap",
             ['a slap in the face', 'a gunshot', 'a door slamming', 'a drum hit'],
             [('card7', S('paper/card', 7)), ('place1', S('book/place')), ('slap3', S('hit/slap', 3, size=-0.8)),
              ('words1', W('an envelope slapped onto a pile of mail, a flat paper slap'))], False),
    'plate_tick': ("a small plate set down, a light ceramic tick",
                   ['a bell ringing', 'a glass breaking', 'a coin dropped', 'a keyboard key'],
                   [('set2', S('plate/set', 2, size=-0.6)), ('cer1', S('plate/ceramic')), ('tick2', S('tick/glass', 2))], False),
    'pen': ("a pen signing a card, a soft scratchy scribble",
            ['a mouse scratching', 'a saw cutting', 'a zipper', 'paper tearing'],
            [('write1', S('pencil/write', dur=1.25)), ('ball1', S('pen/ballpoint', dur=1.25)), ('write2', S('pencil/write', 2, dur=1.25))], False),
    'sip': ("a small sip of hot tea from a cup",
            ['a kiss', 'a straw slurping', 'a sneeze', 'water dripping'],
            [('straw1', S('straw/bubbles', size=-0.8)), ('words1', W('a small polite sip of hot tea from a china cup')),
             ('words2', W('a small polite sip of hot tea from a china cup', 2))], False),
    'pat': ("a small paper card dropped into a lap, a soft pat",
            ['a drum hit', 'a door knock', 'a slap', 'a heartbeat'],
            [('soft4', S('thump/soft', 4, size=-0.6)), ('place2', S('book/place', 2, size=-0.7)), ('card8', S('paper/card', 8)),
             ('words1', W('a small paper card dropped into a lap, a soft pat'))], False),
    'tea_pour': ("tea poured from a teapot into a cup, a gentle trickle",
                 ['a toilet flushing', 'rain falling', 'a tap running', 'a kettle boiling'],
                 [('drink3', S('drink/pour', 3, dur=1.6)), ('water2', S('water/pour', 2, dur=1.6)),
                  ('words1', W('tea poured from a china teapot into a cup, a gentle trickle', dur=1.6))], False),
    'teacup': ("a china teacup set back on its saucer, one small clink",
               ['a bell ringing', 'a glass breaking', 'a coin dropped', 'keys jingling'],
               [('cup2', S('cup/set', 2)), ('cup3', S('cup/set', 3)), ('words1', W('a china teacup set back on its saucer, one small clink'))], False),
    'swing_page': ("a big page swinging at you, an accelerating papery whoosh",
                   ['an aeroplane passing', 'thunder', 'a car passing', 'a gust of wind'],
                   [('swin4', S('swoosh/in', 4, dur=1.4)), ('rise1', S('rise/air', dur=1.4)),
                    ('words1', W('a big sheet of paper swinging toward the listener, an accelerating papery whoosh', dur=1.4))], False),
    'deflate': ("a soft cloud sinking and breaking into puffs, a gentle airy deflating sigh",
                ['a balloon popping', 'a person sighing', 'wind blowing', 'a tyre hissing'],
                [('fall2', S('fall/air', 2)), ('puff3', S('blow/puff', 3)),
                 ('words1', W('a soft cloud sinking and breaking into little puffs, a gentle airy deflating sigh'))], False),
    'thud': ("a bundle of papers falling into someone's arms, a soft thud",
             ['a drum hit', 'a door knock', 'a punch', 'a gunshot'],
             [('place3', S('book/place', 3)), ('bag2', S('bag/drop', 2, size=-0.6)), ('soft5', S('thump/soft', 5)), ('hurt1', S('hurt/thud'))], False),
    # act 5: the bedroom, the laces, the street
    'lid_open': ("a shoebox lid lifted off, cardboard and a tissue paper rustle",
                 ['a door opening', 'paper tearing', 'a crisp packet', 'a fire crackling'],
                 [('crisp2', S('crisp_packet/rustle', 2, size=-0.6)), ('rustle5', S('cloth/rustle', 5)),
                  ('words1', W('a cardboard shoebox lid lifted off, a soft tissue paper rustle')),
                  ('words2', W('a cardboard shoebox lid lifted off, a soft tissue paper rustle', 2))], False),
    'tissue': ("hands closing on shoes wrapped in tissue paper, a soft crinkle and leather",
               ['a fire crackling', 'rain falling', 'a crisp packet', 'paper tearing'],
               [('crumple3', S('paper/crumple', 3, size=-0.9)), ('grab3', S('leather/grab', 3)),
                ('words1', W('hands closing on new leather shoes wrapped in tissue paper, a soft crinkle'))], False),
    'creak': ("a wooden bench creaking as someone sits, a short soft creak",
              ['a door creaking', 'a ship creaking', 'a cat meowing', 'a violin note'],
              [('bed1', S('bed/creak')), ('floor1', S('floor/creak', size=-0.5)), ('sofa3', S('sofa/sit', 3)), ('swing2', S('swing/creak', 2, size=-0.6))], False),
    'lace': ("a shoelace pulled through eyelets, a short zippy friction",
             ['a zipper', 'a sword swing', 'a whip crack', 'a violin note'],
             [('zip1', S('zip_tie/pull', size=-0.6)), ('zipper1', S('zipper/pull', size=-0.8)),
              ('words1', W('a shoelace pulled through the eyelets of a leather shoe, a short zippy friction')),
              ('words2', W('a shoelace pulled through the eyelets of a leather shoe, a short zippy friction', 2))], False),
    'bow': ("a shoelace bow pulled tight, a quick soft tug of cord",
            ['a whip crack', 'a gunshot', 'a slap', 'a guitar string'],
            [('snap3', S('clip/snap', 3, size=-0.8)), ('thin1', S('flick/thin')),
             ('words1', W('a shoelace bow pulled tight, a quick soft tug of cord'))], False),
    'step_shoe': ("a footstep in leather shoes on a wooden floor",
                  ['a door knock', 'a drum hit', 'a clock ticking', 'high heels'],
                  [('wood2', S('step/wood', 2)), ('board3', S('step/floorboard', 3)), ('wood3', S('step/wood', 3))], False),
    'street_step': ("a footstep in leather shoes on a city pavement",
                    ['a door knock', 'a drum hit', 'a clock ticking', 'high heels'],
                    [('concrete2', S('step/concrete', 2)), ('concrete3', S('step/concrete', 3)), ('stone4', S('step/stone', 4))], False),
    'scuff': ("a shoe toe catching the lip of a paving stone, a tiny scuff",
              ['a car skidding', 'a match struck', 'paper tearing', 'a sword swing'],
              [('gravel1', S('step/gravel', size=-0.8)), ('words1', W('a shoe toe catching the lip of a paving stone, a tiny scuff')),
               ('words2', W('a shoe toe catching the lip of a paving stone, a tiny scuff', 2))], False),
    'hat': ("a guard straightening his peaked cap, a cloth rustle and a small click",
            ['a gunshot', 'a door knock', 'a whip crack', 'paper tearing'],
            [('rustle6', S('cloth/rustle', 6, size=-0.6)), ('click1', S('click/soft')),
             ('words1', W('a guard straightening his peaked cap, a cloth rustle and a small click'))], False),
    # beds
    'dinner_room': ("the quiet room tone of a small dining room in the evening",
                    ['a large empty hall', 'wind blowing outdoors', 'an electrical hum', 'a crowd murmuring'],
                    [('rt3', S('room_tone/quiet', 3, dur=20, size=-0.3)),
                     ('words1', W('the quiet room tone of a small dining room in the evening (loop)', dur=20))], True),
    'cafe': ("a quiet neighbourhood café: a soft murmur of a few people, cups and saucers, a coffee machine far off",
             ['a busy train station', 'a loud bar', 'rain falling', 'a crowd cheering'],
             [('busy1', S('cafe/busy', dur=20)), ('busy2', S('cafe/busy', 2, dur=20, energy=-0.5)),
              ('words1', W('a quiet neighbourhood café, a soft murmur of a few people, cups and saucers, a coffee machine far off (loop)', dur=20))], True),
    'street': ("a calm city street by day: distant traffic, a few footsteps, birds",
               ['a busy motorway', 'a crowd cheering', 'rain falling', 'wind blowing'],
               [('street1', S('city/street', dur=20)), ('distant1', S('city/distant', dur=20)),
                ('words1', W('a calm city street by day, distant traffic, a few footsteps, birds (loop)', dur=20))], True),
}
LIB.update(EP_LIB)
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
EP_LIB['glint'] = ("a tiny bright sparkle, a glint of light on glass",
                   ['a bell ringing', 'a glass breaking', 'a phone notification', 'keys jingling'],
                   [('glint1', S('shine/glint')), ('glint2', S('shine/glint', 2)), ('air1', S('shine/air'))], False)
LIB['glint'] = EP_LIB['glint']
# fix round v2: the café attendant's polish (act 3C) and the weight under NOT TODAY in its close insert (act 2)
EP_LIB['polish'] = ("a gloved hand polishing a small brass bell, a soft cloth squeak",
                    ['a door creaking', 'a bird chirping', 'a balloon squeaking', 'wind blowing'],
                    [('rub1', S('hands/rub')), ('rub2', S('hands/rub', 2)), ('swipe3', S('swipe/cloth', 3, size=-0.6)),
                     ('words1', W('a gloved hand polishing a small brass bell, a soft cloth squeak')),
                     ('words2', W('a gloved hand polishing a small brass bell, a soft cloth squeak', 2))], False)
EP_LIB['slam'] = ("a big rubber stamp slammed down hard on a wooden desk, a heavy comic thump",
                  ['a door slamming', 'a gunshot', 'an explosion', 'a drum hit'],
                  [('title1', S('slam/title')), ('title2', S('slam/title', 2)), ('impact1', S('impact/slam')),
                   ('heavy1', S('land/heavy')), ('short1', S('boom/short')),
                   ('words1', W('a big rubber stamp slammed down hard on a wooden desk, a heavy comic thump'))], False)
LIB['polish'] = EP_LIB['polish']; LIB['slam'] = EP_LIB['slam']
# the episode (sections 3-19): earshot's pick unless the reason says otherwise
EP_FINAL = {
    'cork_squeak': ('cork_squeak', 'words2', 'the cork squeaks on "borrow" (100 %, z +3.5)'),
    'cork_pop': ('cork_pop', 'bottle1', 'a wine cork out (92 %, z +3.7), not a champagne cork'),
    'pour': ('pour', 'drink2', 'wine into a glass (100 %, z +4.7)'),
    'bottle_hop': ('bottle_hop', 'set2', 'the bottle hops onto the side table (98 %, z +3.5)'),
    'bottle_hop_2': ('bottle_hop', 'set1', 'the hop back: another take (98 %, z +3.2)'),
    'clink_1': ('clink', 'clink2', 'the friend\'s toast toward us (100 %, z +5.6)'),
    'clink_2': ('clink', 'clink1', 'the second toast: another take (100 %, z +5.2)'),
    'chair': ('chair', 'panel3', 'the friend slides into the chair (100 %, z +3.4); the drawer design is a drawer'),
    'fork_tap': ('fork_tap', 'tick1', 'a fork on a plate (97 %, z +3.5); the cutlery designs read as coins'),
    'pea': ('pea', 'words2', 'the pea nudged across the plate (94 %, z +2.2)'),
    'cushion': ('cushion', 'sofa1', 'the velvet cushion plumps (99 %, z +3.3)'),
    'cushion_slide': ('cushion_slide', 'words1', 'the cushion slides under the bottle (56 %, z +1.7; the rest read as a whip or tearing): kept small'),
    'drill': ('drill', 'drill1', 'a cordless drill, short (92 %, z +5.2); its attack cuts E1 dead'),
    'hammer': ('hammer', 'nail2', 'the hammer on the scaffold (99 %, z +3.3)'),
    'thunk': ('thunk', 'wood1', 'the pediment set down (68 %, z +3.6; a third hear a drum)'),
    'flutter': ('flutter', 'card4', 'the tiny invitation flutters in (96 %, z +1.4)'),
    'stamp': ('stamp', 'press3', 'NOT TODAY: a rubber stamp (z +3.6; every stamp also reads half as a drum hit, as a thump does)'),
    'stamp_2': ('stamp', 'press2', 'the vouchers\' stamps: another take (z +3.1)'),
    'trolley': ('trolley', 'chair1', 'the cake trolley\'s little wheels (100 %, z +4.4)'),
    'bump': ('bump', 'rattle1', 'the trolley bumps to a stop (77 %, z +1.6)'),
    'dome_whoosh': ('dome_whoosh', 'swin3', 'the dome lowered (51 %, z +2.2; half read as a sword swing): kept low'),
    'dome': ('dome', 'set3', 'the glass dome set down (51 %, z +2.6)'),
    'icing': ('icing', 'mud1', 'the icing sags: a small squelch (heard as a step in mud, z +1.6; no design read as icing): texture level'),
    'paper_slide': ('paper_slide', 'card5', 'paper cards sliding (99 %, z +2.7)'),
    'bubble': ('bubble', 'bubble2', 'the thought bubble pops up (z +3.3; reads as a cork as much as a bubble)'),
    'bell_1': ('bell', 'desk2', 'the café bell (100 %, z +4.4): one bright ding'),
    'bell_2': ('bell', 'desk1', 'the café bell, another take (100 %, z +4.0)'),
    'bell_shop': ('bell', 'shop1', 'the café bell rung (100 %, z +3.9): it becomes the phone'),
    'cal_pop': ('cal_pop', 'words1', 'a block pops onto the calendar (98 %, z +2.0); also the panel\'s thought puffs'),
    'tick_1': ('tick', 'soft1', 'a paper block ticks into place (100 %, z +3.3)'),
    'tick_2': ('tick', 'wood3', 'another tick, so runs alternate (100 %, z +3.2)'),
    'shudder': ('shudder', 'crumple1', 'the café block shudders (90 %, z +3.0)'),
    'scrape': ('scrape', 'panel2', 'the block shoved to the next Saturday (98 %, z +3.8)'),
    'tumble': ('tumble', 'words1', 'the block tips off the end (100 %, z +3.1)'),
    'flip': ('flip', 'turn1', 'the chart flips like a calendar page (97 %, z +3.8)'),
    'whoosh_soft': ('whoosh_soft', 'soft3', 'a picture slides away (90 %, z +3.2)'),
    'buzz': ('buzz', 'vib1', 'the phone buzzes (100 %, z +6.1)'),
    'laundry': ('laundry', 'sofa2', 'the laundry heap lands (94 %, z +4.2)'),
    'groceries': ('groceries', 'crisp1', 'the grocery bags (87 %, z +4.3)'),
    'slap_1': ('slap', 'words1', 'an envelope slapped on the pile (100 %, z +2.9)'),
    'slap_2': ('slap', 'card7', 'another envelope (99 %, z +2.3)'),
    'slap_3': ('slap', 'place1', 'another, duller (97 %, z +2.5); also the stack falling into his arms (every soft-thud design read as a punch)'),
    'plate_tick': ('plate_tick', 'set2', 'the empty plate (99 %, z +4.2)'),
    'pen': ('pen', 'write2', 'Future Sam signs (100 %, z +5.5)'),
    'sip': ('sip', 'words2', 'a sip of tea (93 %, z +2.2)'),
    'pat': ('pat', 'words1', 'into his lap (74 %, z +1.0)'),
    'tea_pour': ('tea_pour', 'drink3', 'the tea pour (100 %, z +5.0)'),
    'teacup': ('teacup', 'words1', 'ONE teacup clink (99 %, z +4.8)'),
    'swing_page': ('swing_page', 'rise1', 'the NEXT MONTH page swings at the lens, accelerating (100 %, z +2.6)'),
    'deflate': ('deflate', 'puff3', 'the cloud sinks into puffs (36 %, z +1.4; half read as a hissing tyre): texture level'),
    'lid_open': ('lid_open', 'crisp2', 'the tissue under the lid (z +2.7; reads as a crisp packet, which tissue paper is close to)'),
    'tissue': ('tissue', 'crumple3', 'the hand on the wrapped pair (z +1.8; reads as a crisp packet): small'),
    'creak': ('creak', 'sofa3', 'the bench as he sits and stands (98 %, z +1.6)'),
    'lace_1': ('lace', 'words2', 'a lace pulled through (100 %, z +3.4)'),
    'lace_2': ('lace', 'words1', 'another pull (100 %, z +3.3)'),
    'bow': ('bow', 'snap3', 'the bow pulled tight (100 %, z +2.5)'),
    'step_shoe': ('step_shoe', 'board3', 'a step in shoes on the bedroom floor (83 %, z +2.2)'),
    'street_step_1': ('street_step', 'concrete2', 'the yellow shoes on the pavement (91 %, z +2.8)'),
    'street_step_2': ('street_step', 'concrete3', 'the other foot (z +3.2)'),
    'scuff': ('scuff', 'words1', 'the toe catches the paving lip (67 %, z +0.7)'),
    'hat': ('hat', 'rustle6', 'the guard fixes his hat (60 %, z +1.1)'),
    'dinner_room': ('dinner_room', 'rt3', 'the dinners\' small room (82 %, z +2.6)'),
    'cafe': ('cafe', 'busy2', 'the café (89 %, z +5.0): a quiet murmur, cups; nothing in it says France'),
    'street': ('street', 'street1', 'the street (89 %, z +3.2)'),
    'glint': ('glint', 'glint1', 'the bottle\'s and the cushion\'s glint (100 %, z +3.9)'),
    # fix round v2. polish: no take is used (each reads as paper tearing or a balloon); the mixer slices the guard's hat
    # rustle to one circle, which reads 91 % (z +1.3) as a cloth polishing a brass bell
    'slam': ('slam', 'short1', 'the weight under NOT TODAY: alone it reads 38 % (half a drum hit), but 3 dB under the rubber stamp '
                               'the pair reads 100 % as a slammed stamp (z +3.8), no drum; the stamp alone 99 %'),
}
# the spiral's plucked notes (section 6), earshot's pizzicato note design at each pitch; not ranked
NOTES = ['G3', 'C4', 'D4', 'Eb4', 'F4', 'G4', 'Ab4', 'Bb4', 'C5', 'D5']
SHARP = {'Eb4': 'D#4', 'Ab4': 'G#4', 'Bb4': 'A#4'}
FINAL.update(EP_FINAL)


def notes():
    from earshot import api
    pp = os.path.join(SFX, 'plan.json'); plan = json.load(open(pp))
    for n in NOTES:
        tmp = os.path.join(GEN, f'note_{n}.wav'); api.make(out=tmp, mono=True, sound='note/pizzicato', pitch=SHARP.get(n, n), seed=1)
        y = finish(mono(tmp)); out = os.path.join(SFX, f'pluck_{n}.flac'); sf.write(out, y, SR, subtype='PCM_24')
        plan[f'pluck_{n}'] = {'file': os.path.relpath(out, EP01), 'variant': f'note/pizzicato {n}', 'made_by': {'sound': 'note/pizzicato', 'pitch': n, 'seed': 1},
                              'source': 'earshot make (no network, no paid generation)', 'want': 'a plucked string note',
                              'why': "the spiral's landings and climb (section 6), in R2's C minor", 'dur_s': round(len(y) / SR, 3), 'peak_s': round(peak_time(y), 3), 'bed': False}
        print(n, plan[f'pluck_{n}']['dur_s'], flush=True)
    json.dump(plan, open(pp, 'w'), indent=1)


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
    if names == ['episode']: names = list(EP_FINAL)
    if cmd == 'notes': notes()
    else: {'cand': cand, 'rank': rank, 'final': final}[cmd](names)
