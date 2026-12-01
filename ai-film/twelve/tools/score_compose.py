#!/usr/bin/env python3
"""TWELVE: the original score, written note by note. Writes audio/score/score_events.json for tools/score_render.py.
Free, made here. The plan, section by section, is audio/score/SCORE_PLAN.md; the methods borrowed from the reference
scores are in design/SCORE_REFERENCES.md.

    python tools/score_compose.py [--key N] [out.json]

--key N moves every pitched note N semitones (default 0: the carol in C major, the child's "Five" on G4). Set it once
her real take is measured, so that the score's withheld note is her home note.

All times are FILM seconds (0:00 is the first frame of black). The beats are in BEAT below: change a time there and
everything tied to it moves.

The material, all of it from the carol's own tune (Frederic Austin's, 1909), none of it from the reference scores:
  PARTRIDGE  sol la fa mi (G A F E): "a par-tridge in a ..."; its fifth note, do (C), is WITHHELD. No instrument plays a
             C anywhere in the score until the music box sounds it once, as the gloved hand seats the fifth ring.
  RINGS      sol / fi (G / F#): the semitone in "five gold rings". The piano turns it round like a ring; under the
             recognition it becomes the dissonance (F# against the carol's F and G); in the last second of the film
             the child sings it herself, and it was the carol all along.
"""
import json, sys

KEY = 0
OUT = 'audio/score/score_events.json'
args = sys.argv[1:]
if '--key' in args:
    i = args.index('--key'); KEY = int(args[i + 1]); del args[i:i + 2]
if args:
    OUT = args[0]

# ---- the beats (film time, seconds). Takes 4 to 6 are planned: re-time these to the real takes. ---------------------
BEAT = dict(
    radio_off=10.87,           # the young officer's hand on the switch: the click in take 1 at 8.87 s
    evidence_in=13.6, evidence_out=21.8,
    buzz1=25.4, buzz2=28.4,    # the phone in his coat: under 250 Hz, keep clear
    white=31.71,               # the white at the street doors: take 1 frame 713
    press_quiet=38.0,          # the flashbulbs and shouts are over
    swing=49.5,                # the camera swings to the families
    coat_black=61.46,          # take 2 frame 706 (edit/JOINS.md)
   
    hand=67.75,                # Daniel's bare hand: take 3 about 6.5 s (take 3 enters at frame 7, film 61.54)
    corner=82.71,              # the cut at the corner: take 3 ends on frame 514 inside the wall's dark (the author: cut where he walks into the wall)
    gate=104.0,                # the red box on the gatepost
    card_v=110.5,              # the V on the card (111 to 116)
    chink=119.0,               # something chinks in the box
    face=128.0,                # Daniel's face as he understands (128 to 135)
    garden=137.0,              # the camera crosses the garden past the snowman
    promise=142.5,             # "He can promise what he likes..." to 148.0
    soft_sound=148.5,          # a soft sound at the gate: the score is gone 0.15 s before it
    wall_black=151.0,
    glove=167.0,               # the gloved hand comes down (2:47)
    ring_seated=170.6,         # the fifth ring pressed home: the withheld note (snap to that frame)
    music_end=176.0,           # 2:56: nothing at all from here (3 s before "Five... gold... rings!" at 2:59)
)
B = BEAT

# Spoken and sung lines, for the checks and the ducking (start, end, who).
VOICES = [
    (2.0, 10.6, 'TV bulletin'), (32.0, 38.0, 'press shouts'), (40.0, 42.0, 'the question'),
    (51.8, 59.2, 'the Mother'), (70.75, 76.75, 'Daniel, phone'), (78.5, 82.7, 'loudspeaker warning'),
    (82.8, 87.0, 'Anna, from the phone: moved to the start of take 4 (planned)'), (93.0, 94.2, '"All twelve days?"'), (95.0, 96.6, '"She\'s on three. Listen."'),
    (97.0, 103.0, 'CHILD sings, phone'), (103.0, 104.0, '"I can hear her."'), (106.0, 119.0, 'CHILD sings, window'),
    (108.0, 109.6, '"Somebody\'s left us a present."'), (110.0, 110.6, '"Who?"'), (114.0, 116.0, '"...just a V."'),
    (116.5, 117.8, '"We don\'t know a V."'), (123.0, 127.5, 'CHILD sings, fifth day'), (135.0, 136.8, '"Anna. Listen to me"'),
    (142.5, 148.0, 'the promise'), (153.0, 166.0, 'CHILD whispers the count'), (161.0, 165.0, 'Anna, from the snow'),
    (179.0, 181.8, 'CHILD "Five... gold... rings!"'),
]
CHILD_LINES = [v for v in VOICES if v[2].startswith('CHILD')]

# note names to midi
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
def n(name):
    p, o = name[:-1], int(name[-1])
    return 12 * (o + 1) + NOTE[p]

EVENTS, BEDS = [], []
def ev(t, dur, inst, note, vel, attack, release, gain_db, pan, rs):
    EVENTS.append(dict(t=round(t, 3), dur=round(dur, 3), inst=inst, midi=n(note), vel=vel, attack=attack,
                       release=release, gain_db=gain_db, pan=pan, reverb_send=rs))
def bed(inst, t0, t1, gain_db, fade_in, fade_out, note=None, reverse=None, rate=None):
    b = dict(inst=inst)
    if note: b['midi'] = n(note)
    b.update(t0=round(t0, 3), t1=round(t1, 3), gain_db=gain_db, fade_in=fade_in, fade_out=fade_out)
    if reverse is not None: b['reverse'] = reverse
    if rate is not None: b['rate'] = rate
    BEDS.append(b)

# ======================================================================================================================
# 1  INSTITUTIONAL DREAD  0:00-0:31.3  the corridor, the evidence room, the street doors
# ======================================================================================================================
bed('radio_band', 0.0, B['radio_off'], -20, 1.2, 0.03)              # the carol on a cheap radio, stopped mid-line
bed('fluorescent_hum', 1.5, B['white'], -34, 2.5, 0.12)               # the strip lights, gone in the white
bed('sub', 3.0, 24.6, -24, 7.0, 2.0, note='A1')                       # felt, not heard; clear of the phone by 24.6
ev(4.0, 14.2, 'contrabass', 'A1', 0.25, 4.5, 0.6, -6, -0.10, 0.5)     # barely audible low strings
ev(6.5, 7.0, 'cello', 'E3', 0.22, 3.5, 2.5, -8, -0.25, 0.6)
ev(12.6, 5.6, 'cello', 'B2', 0.22, 3.0, 0.6, -8, -0.25, 0.6)          # a cold ninth as the camera looks in
# the evidence room: four boxes, four notes of PARTRIDGE, far off; then the slot where do would fall (18.2): nothing
bed('child_reverse_rings', 13.9, 18.3, -36, 2.5, 0.5, reverse=False, rate=0.5)   # subliminal, under the doves
for k, (t, note) in enumerate([(14.6, 'G5'), (15.5, 'A5'), (16.4, 'F5'), (17.3, 'E5')]):
    ev(t, 1.6 if k < 3 else 1.2, 'music_box', note, 0.30, 0.005, 1.0, -14, 0.35, 0.9)
# 18.2 to 19.8: silence (hum and the room's own doves only)
ev(19.8, 4.2, 'contrabass', 'G1', 0.25, 2.5, 0.6, -6, -0.10, 0.5)     # a step down: the lament's first note
# the street doors: his thumb turns the ring. RINGS, sol/fi, round and round, una corda; all above 250 Hz
for t, note, v in [(22.4, 'G4', 0.22), (23.5, 'F#4', 0.21), (24.5, 'G4', 0.22),
                   (26.7, 'F#4', 0.20), (27.6, 'G4', 0.21), (29.7, 'F#4', 0.19)]:
    ev(t, 2.0 if t < 29 else 1.5, 'piano', note, v, 0.005, 1.5 if t < 29 else 0.1, -9, 0.15, 0.55)
ev(26.0, B['white'] - 26.0, 'bowed_metal', 'A5', 0.20, 4.5, 0.05, -18, 0.40, 0.5)   # pressure; cut by the white

# ======================================================================================================================
# 2  COLLECTIVE GRIEF  0:32-1:23  the steps, the families, the rope, Daniel, the warning
# ======================================================================================================================
# The lament bass IS the partridge cell, one note every 8.6 s: G A F E. It stops on mi; do never comes.
for t, d, note, rel in [(38.0, 10.0, 'G1', 3.0), (46.8, 9.6, 'A1', 3.0), (55.2, 9.6, 'F1', 3.0),
                        (63.6, B['corner'] - 63.6, 'E1', 0.15)]:
    ev(t, d, 'contrabass', note, 0.30, 3.0, rel, -4, -0.10, 0.5)
# the organ under the basses at the unison, a pedal you feel rather than name (the Prisoners method)
for t, d, note in [(38.5, 9.5, 'G1'), (47.3, 9.1, 'A1'), (55.7, 9.1, 'F1'), (64.1, 9.0, 'E1')]:
    ev(t, d, 'organ', note, 0.30, 4.0, 3.0, -16, 0.0, 0.8)
# the cello above in contrary motion: the cell INVERTED (E D F# G). F#3 over F1 under "Mine was the second".
for t, d, note in [(40.5, 9.5, 'E3'), (48.5, 9.0, 'D3'), (56.5, 8.5, 'F#3'), (63.5, 10.5, 'G3')]:
    ev(t, d, 'cello', note, 0.30, 3.5, 3.5, -7, -0.25, 0.6)
# along the rope: a child's voice, half speed, from nowhere; gone before Daniel speaks
bed('child_ghost_partridge', 61.5, 70.6, -26, 3.5, 3.0, reverse=False, rate=0.5)
# Daniel's bare hand, his hammered band: RINGS the right way up, fi to sol
ev(B['hand'] + 0.2, 2.5, 'piano', 'F#4', 0.20, 0.005, 2.0, -10, 0.15, 0.6)
ev(B['hand'] + 1.6, 2.5, 'piano', 'G4', 0.18, 0.005, 2.5, -10, 0.15, 0.6)
# under Daniel's call and the loudspeaker only the low E1 (41 Hz): the warning has a clear lane. The corner cuts all.

# ======================================================================================================================
# 3  FALSE SECURITY  1:23-1:44  the hushed street
# ======================================================================================================================
bed('winter_wind', B['corner'] + 0.3, 104.5, -30, 3.0, 4.0)
# a church a long way off: G major, the carol's dominant, waiting for a home chord that never comes
for note, pan in [('G2', 0.40), ('D3', 0.30), ('B3', 0.45)]:
    ev(86.0, 9.0, 'organ', note, 0.25, 3.5, 2.0, -20, pan, 1.0)
# its top voice, hymn-slow: the PARTRIDGE cell again, G A F E (F over the G chord: a dominant seventh, unresolved)
for t, d, note in [(86.5, 2.6, 'G4'), (88.9, 2.2, 'A4'), (90.9, 2.0, 'F4'), (92.7, 2.3, 'E4')]:
    ev(t, d, 'organ', note, 0.22, 1.0, 2.0, -21, 0.35, 1.0)
# 97 to 104: the child sings "...and a partridge in a pear tree" through the phone, and reaches do. Nothing under her.

# ======================================================================================================================
# 4  RECOGNITION  1:44-2:15  the gate, the box, the card, the chink, his face
# ======================================================================================================================
bed('sub', B['gate'], B['soft_sound'] - 0.2, -16, 10.0, 0.3, note='F#1')   # felt more than heard; fi under her C major
ev(B['card_v'], 9.0, 'bowed_metal', 'F#6', 0.18, 4.5, 2.0, -20, -0.35, 0.5)   # a needle far above her voice
# THE HINGE: she ends the fourth day, the box chinks, and the box plays her turn back, winding down, close and dry;
# the slot where do would fall is left empty, and she breathes in for "On the fifth day"
for t, d, note in [(119.5, 0.9, 'G5'), (120.15, 0.9, 'A5'), (120.85, 1.0, 'F5'), (121.65, 0.9, 'E5')]:
    ev(t, d, 'music_box', note, 0.32, 0.005, 0.8, -10, 0.10, 0.15)
# his face: the reversed "five gold rings" swells into his understanding (the reversed-liturgy method)
bed('child_reverse_rings', 128.2, 134.9, -24, 2.0, 0.8, reverse=False, rate=0.75)
ev(B['face'], 4.5, 'cello', 'G2', 0.30, 2.5, 2.0, -6, -0.25, 0.6)          # RINGS inverted, falling: sol to fi
ev(131.6, 6.0, 'cello', 'F#2', 0.30, 2.0, 3.0, -6, -0.25, 0.6)             # the felt F#1 becomes heard
for t, note, v in [(128.6, 'G3', 0.25), (130.3, 'F#3', 0.24), (131.5, 'G3', 0.26), (132.4, 'F#3', 0.27), (133.1, 'F#3', 0.22)]:
    ev(t, 1.8, 'piano', note, v, 0.005, 1.5, -8, 0.15, 0.5)                # two notes, insisted on, then silence

# ======================================================================================================================
# 5  INEVITABLE TRAGEDY  2:15-2:28.3  the garden, the window, the promise
# ======================================================================================================================
bed('child_ghost_partridge', 136.9, 142.3, -27, 2.5, 1.2, reverse=True, rate=0.5)   # the carol backwards, to the glass
cut = B['soft_sound'] - 0.2
for note, pan in [('G2', 0.40), ('D3', 0.30)]:
    ev(136.5, cut - 136.5, 'organ', note, 0.28, 4.5, 0.05, -16, pan, 1.0)      # the far church again, no third now
ev(B['garden'], cut - B['garden'], 'contrabass', 'G1', 0.30, 4.5, 0.05, -5, -0.10, 0.5)   # G1 on the F#1 sub: a rub
ev(139.5, cut - 139.5, 'bowed_metal', 'G6', 0.18, 5.0, 0.05, -20, 0.35, 0.5)
ev(141.5, cut - 141.5, 'bowed_metal', 'F#6', 0.17, 4.0, 0.05, -21, -0.35, 0.5)
ev(141.0, cut - 141.0, 'cello', 'F3', 0.28, 4.0, 0.05, -8, -0.30, 0.6)     # fa (the partridge) ...
ev(B['promise'], cut - B['promise'], 'cello', 'F#3', 0.26, 3.5, 0.05, -9, -0.15, 0.6)   # ... and fi (the rings): the peak
# 148.3: everything stops before the soft sound at the gate. Then nothing.

# ======================================================================================================================
# 6  FIVE GOLD RINGS  2:28.3-3:02  the empty gate, the count, the glove, the rings; then silence
# ======================================================================================================================
bed('sub', B['wall_black'], B['music_end'], -18, 12.0, 4.0, note='F#1')    # the gate's tone, creeping back
# the glove: the box plays its turn a last time, running down, and this time reaches do as the ring is seated
for t, d, note, v in [(B['glove'], 0.9, 'G5', 0.30), (B['glove'] + 0.75, 0.95, 'A5', 0.30), (B['glove'] + 1.6, 1.0, 'F5', 0.30),
                      (B['glove'] + 2.5, 1.2, 'E5', 0.29), (B['ring_seated'], 3.5, 'C5', 0.34)]:
    ev(t, d, 'music_box', note, v, 0.005, 1.2, -10, 0.05, 0.15)
# 2:56 to the end: nothing. Her "Five... gold... rings!" at 2:59 is alone; the black and the title are silent.

# ---- slow moves under the voices (whole score), and the cuts -------------------------------------------------------
ALL = [[0.0, -5], [10.6, -5], [11.8, 0],                                   # under the TV bulletin
       [B['white'] - 0.16, 0], [B['white'], -120], [37.9, -120], [38.0, -6],                # the white: silence through the flashbulbs
       [42.4, -6], [43.6, 0],                                              # his silence is the score's
       [50.4, 0], [51.6, -7], [59.4, -7], [60.8, 0],                       # the Mother
       [69.6, 0], [70.6, -7], [B['corner'] - 0.15, -7], [B['corner'], -120], [B['corner'] + 0.2, -120], [B['corner'] + 0.25, -7],   # Daniel, the warning, the corner
       [118.9, -7], [119.4, 0],                                            # the street and the gate are all voices
       [122.6, 0], [123.0, -5], [127.6, -5], [128.4, 0],                   # her fifth day
       [133.9, 0], [134.9, -7], [136.9, -7], [137.9, 0],                   # "Anna. Listen to me"
       [141.3, 0], [142.4, -6], [148.0, -6], [148.3, -120], [150.95, -120], [151.0, -4],   # the promise; the cut
       [166.6, -4], [166.9, 0], [175.0, 0], [176.0, -120], [190.0, -120]]
HUM = [[0.0, 0], [25.0, 0], [25.3, -8], [26.4, -8], [26.8, 0], [28.0, 0], [28.3, -8], [29.4, -8], [29.8, 0], [B['white'], 0]]

for k, (b_t, _) in enumerate(ALL[:-1]):
    assert ALL[k + 1][0] >= b_t, 'automation out of order at %s' % b_t

# ---- key ------------------------------------------------------------------------------------------------------------
LOWEST = {'contrabass': 24, 'cello': 36, 'sub': 24}
def tr(m, inst):
    m += KEY
    if inst in LOWEST and m < LOWEST[inst]: m += 12
    return m
for e in EVENTS: e['midi'] = tr(e['midi'], e['inst'])
for b in BEDS:
    if 'midi' in b: b['midi'] = tr(b['midi'], b['inst'])

EVENTS.sort(key=lambda e: (e['t'], e['midi']))
BEDS.sort(key=lambda b: b['t0'])
score = {"sr": 48000, "length_s": 190.0, "events": EVENTS, "beds": BEDS,
         "automation": [{"inst": "ALL", "points": ALL}, {"inst": "fluorescent_hum", "points": HUM}],
         "reverb": {"default": "church", "dry_insts": ["radio_band", "fluorescent_hum", "winter_wind", "sub"]}}

# ---- checks ---------------------------------------------------------------------------------------------------------
problems = []
end = lambda e: e['t'] + e['dur'] + e['release']
last = max([end(e) for e in EVENTS] + [b['t1'] for b in BEDS])
if last > B['music_end'] + 1e-6: problems.append('sound after 2:56: %.2f' % last)
for lo, hi in [(B['buzz1'] - 0.5, B['buzz1'] + 1.0), (B['buzz2'] - 0.5, B['buzz2'] + 1.0)]:
    for e in EVENTS:
        if e['midi'] < 59 and e['t'] < hi and end(e) > lo: problems.append('low note under the phone: %s' % e)
    for b in BEDS:
        if b['inst'] == 'sub' and b['t0'] < hi and b['t1'] > lo: problems.append('sub under the phone: %s' % b)
for b in BEDS:
    if b['inst'].startswith('child_'):
        for v0, v1, who in VOICES:
            if b['t0'] < v1 and b['t1'] > v0: problems.append('%s %.1f-%.1f overlaps %s' % (b['inst'], b['t0'], b['t1'], who))
home = (0 + KEY) % 12
cs = [e for e in EVENTS if e['midi'] % 12 == home]
if len(cs) != 1 or cs[0]['inst'] != 'music_box': problems.append('the home note sounds %d times: %s' % (len(cs), cs))
for e in EVENTS:
    for v0, v1, who in CHILD_LINES:
        if e['inst'] == 'music_box' and e['t'] < v1 - 0.6 and end(e) > v0 + 0.6:
            problems.append('music box under the child (%s) at %.2f' % (who, e['t']))

with open(OUT, 'w') as f:
    json.dump(score, f, indent=1)
from collections import Counter
print('key %+d; %d events (%s); %d beds; last sound %.2f s (2:56 = 176.0)' % (
    KEY, len(EVENTS), ', '.join('%s %d' % kv for kv in sorted(Counter(e['inst'] for e in EVENTS).items())), len(BEDS), last))
print('checks: ' + ('all clear' if not problems else '\n  ' + '\n  '.join(problems)))
print('wrote', OUT)
