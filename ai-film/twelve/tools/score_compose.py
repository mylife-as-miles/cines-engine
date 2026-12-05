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
    call_end=76.75,            # Daniel's call ends
    warning=78.5,              # the loudspeaker warning begins
    corner=82.71,              # the cut at the corner: take 3 ends on frame 514 inside the wall's dark (the author: cut where he walks into the wall)
    # ---- takes 4 to 6: PLANNED, not measured. Every event and line below hangs off these keys; re-time them here. ----
    t4=82.75,                  # take 4's first frame: the snowy street, on the phone (take 4 runs about 30 s)
    anna_street=82.8,          # Anna's line from the phone over take 4's opening (about 4.2 s)
    twelve_days=93.0,          # "All twelve days?"
    on_three=95.0,             # "She's on three. Listen."
    phone_song=97.0,           # the CHILD sings through the phone, to "...partridge in a pear tree" (about 6 s)
    hear_her=103.0,            # "I can hear her."
    gate=104.0,                # the red box on the gatepost
    window_song=106.0,         # the CHILD sings at the window, to the chink
    present=108.0,             # "Somebody's left us a present."
    who=110.0,                 # "Who?"
    card_v=110.5,              # the V on the card
    just_v=114.0,              # "...just a V."
    dont_know_v=116.5,         # "We don't know a V."
    chink=119.0,               # something chinks in the box (the CHILD has just finished the fourth day)
    fifth_day=123.0,           # the CHILD sings "On the fifth day..." (about 4.5 s)
    face=128.0,                # take 5: Daniel's face as he understands (128 to 135)
    listen_anna=135.0,         # "Anna. Listen to me."
    garden=137.0,              # the camera crosses the garden past the snowman
    promise=142.5,             # "He can promise what he likes..." to 148.0
    soft_sound=148.5,          # a soft sound at the gate: the score is gone 0.2 s before it
    wall_black=151.0,          # take 6: the house wall's black
    count=153.0,               # the CHILD whispers the count (to 166)
    anna_snow=161.0,           # Anna, from the snow (to 165)
    glove=167.0,               # the gloved hand comes down (2:47)
    ring_seated=170.6,         # the fifth ring pressed home: the withheld note (snap to that frame)
    music_end=176.0,           # nothing at all from here
    five_rings=179.0,          # the CHILD: "Five... gold... rings!" (about 2.8 s), then 7 s of silence and the title
)
# ---- the real takes: edit/beats.json gives each take's first film second (t4, t5, t6), from the cut; every beat of
# takes 4 to 6 is placed at its time inside its take (from the take prompts, checked against the takes) ----------------
import os as _os
if _os.path.exists('edit/beats.json'):
    _T = json.load(open('edit/beats.json'))
    if 't4' in _T:
        _a = _T['t4']; _o = _T.get('t4_anna', 0.0)   # seconds Anna's laid-in line adds before the take's own first line
        BEAT.update(t4=_a, anna_street=_a + 0.3, twelve_days=_a + _o + 1.0, on_three=_a + _o + 3.0, phone_song=_a + _o + 5.0,
                    hear_her=_a + _o + 11.2, gate=_a + 13.0, window_song=_a + 14.0, present=_a + 16.0, who=_a + 18.0,
                    card_v=_a + 19.5, just_v=_a + 22.0, dont_know_v=_a + 24.5, chink=_a + 27.5)
    if _T.get('no_t4') and 't5' in _T:
        # no take 4 in the cut (the fallback: take 3 runs on through its street to the tree trunk): the street's
        # events sit in take 3's street, the hinge (the chink) just before take 5's dark
        _z = _T['t5']
        BEAT.update(anna_street=_z - 6.0, twelve_days=_z - 3.0, on_three=_z - 2.8, phone_song=_z - 2.6, hear_her=_z - 2.4,
                    gate=_z - 6.5, window_song=_z - 2.2, present=_z - 2.0, who=_z - 1.9, card_v=_z - 4.5, just_v=_z - 1.8,
                    dont_know_v=_z - 1.7, chink=_z - 1.0)
    if 't5' in _T:
        _b = _T['t5']
        BEAT.update(fifth_day=_b + 1.0, face=_b + 6.0, listen_anna=_b + 13.0, garden=_b + 15.0, promise=_b + 20.5,
                    soft_sound=_b + 26.5, wall_black=_b + 28.9)
    if 't6' in _T:
        _c = _T['t6']
        BEAT.update(count=_c + 1.0, anna_snow=_c + 9.0, glove=_c + 15.0, ring_seated=_c + 17.5, music_end=_c + 24.0,
                    five_rings=_c + 27.0)
B = BEAT

# Spoken and sung lines, for the checks and the ducking (start, end, who).
VOICES = [
    (2.0, 10.6, 'TV bulletin'), (32.0, 38.0, 'press shouts'), (40.0, 42.0, 'the question'),
    (51.8, 59.2, 'the Mother'), (70.75, B['call_end'], 'Daniel, phone'), (B['warning'], 82.7, 'loudspeaker warning'),
]
for key, dur, who in [('anna_street', 4.2, 'Anna, from the phone (take 4 opening)'), ('twelve_days', 1.2, '"All twelve days?"'),
                      ('on_three', 1.6, '"She\'s on three. Listen."'), ('phone_song', 6.0, 'CHILD sings, phone'),
                      ('hear_her', 1.0, '"I can hear her."'), ('window_song', B['chink'] - B['window_song'], 'CHILD sings, window'),
                      ('present', 1.6, '"Somebody\'s left us a present."'), ('who', 0.6, '"Who?"'), ('just_v', 2.0, '"...just a V."'),
                      ('dont_know_v', 1.3, '"We don\'t know a V."'), ('fifth_day', 4.5, 'CHILD sings, fifth day'),
                      ('listen_anna', 1.8, '"Anna. Listen to me"'), ('promise', 5.5, 'the promise'),
                      ('count', 13.0, 'CHILD whispers the count'), ('anna_snow', 4.0, 'Anna, from the snow'),
                      ('five_rings', 2.8, 'CHILD "Five... gold... rings!"')]:
    VOICES.append((B[key], B[key] + dur, who))
CHILD_LINES = [v for v in VOICES if v[2].startswith('CHILD')]

# note names to midi
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
def n(name):
    p, o = name[:-1], int(name[-1])
    return 12 * (o + 1) + NOTE[p]

EVENTS, BEDS = [], []
def ev(t, dur, inst, note, vel, attack, release, gain_db, pan, rs, **kw):
    EVENTS.append(dict(t=round(t, 3), dur=round(dur, 3), inst=inst, midi=n(note), vel=vel, attack=attack,
                       release=release, gain_db=gain_db, pan=pan, reverb_send=rs, **kw))
def bed(inst, t0, t1, gain_db, fade_in, fade_out, note=None, reverse=None, rate=None, **kw):
    b = dict(inst=inst)
    if note: b['midi'] = n(note)
    b.update(t0=round(t0, 3), t1=round(t1, 3), gain_db=gain_db, fade_in=fade_in, fade_out=fade_out)
    if reverse is not None: b['reverse'] = reverse
    if rate is not None: b['rate'] = rate
    b.update(kw)
    BEDS.append(b)

# ======================================================================================================================
# 1  INSTITUTIONAL DREAD  0:00-0:31.3  the corridor, the evidence room, the street doors
# ======================================================================================================================
bed('radio_band', 0.0, B['radio_off'], -31, 0.4, 0.03)   # far under the bulletin: it masked the words at -20              # the carol on a cheap radio, stopped mid-line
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
# The lament bass IS the partridge cell, one note every 8.6 s: G A F E. It stops on mi; do never comes. The low E1
# leaves before Daniel speaks: E1 under the sub's F#1 beat five times a second, a propeller's throb (earshot heard "an
# airplane overhead"); the bass takes the same mi an octave up, E2, a bowed string you can hear as one.
# Bowed, not faded: 1.2 s attacks and the recorded bow lift (1.0 s), a dry-ish send (0.3), so each change is a bow
# stroke you can place, not a wash (earshot heard the old 3 s fades and 0.5 sends as "ambient synth pad").
for t, d, note in [(38.0, 8.3, 'G1'), (46.8, 8.0, 'A1'), (55.2, 8.0, 'F1'), (63.6, 3.4, 'E1')]:
    ev(t, d, 'contrabass', note, 0.30, 1.2, 1.0, -4, -0.10, 0.3)
# Under Daniel's call the mi is BOWED, in two strokes with a bow change between (a held, fading drone under the sub
# read as "an airplane overhead"); the second stroke is softer, the bow nearly stopped.
ev(67.4, 4.8, 'contrabass', 'E2', 0.30, 1.2, 0.8, -6, -0.15, 0.3)
ev(72.9, B['corner'] - 72.9, 'contrabass', 'E2', 0.24, 0.7, 0.15, -8, -0.15, 0.3)
# in the breath between his call and the loudspeaker, the bottom of a piano: F#1 and G1 together (RINGS, the semitone,
# at the floor of the instrument), una corda, struck once and damped before the warning speaks
for note in ['F#1', 'G1']:
    ev(B['call_end'] + 0.2, B['warning'] - B['call_end'] - 0.75, 'piano', note, 0.16, 0.005, 0.35, -13, -0.05, 0.3)
# the organ under the basses: a church organ's pedal, registered 16' + 8' + a soft 4' (the renderer adds the 16' an
# octave under each note), that SPEAKS at each change like an organist moving his foot (attack 0.25 s, lifted 0.9 s,
# less church). The old 4 s swells under a 0.8 send read as a synth pad; an organ never swells.
# Second pass (earshot still heard a pad): the organ now SPEAKS an octave over the bass (8' on G3, its 16' on G2), not
# at the unison where it fused with the double bass into a beating drone; pipe speech 0.1 s, the key lifted 0.3 s, and
# the organist's foot leaves a breath of 0.6 s before each new note. Less church (send 0.3, dry 0.8).
org = [(38.5, 'G'), (47.3, 'A'), (55.7, 'F'), (64.1, 'E')]
for k, (t, note) in enumerate(org):
    d = (org[k + 1][0] if k + 1 < len(org) else 69.9) - t - 0.9
    ev(t, d, 'organ', note + '3', 0.30, 0.10, 0.3, -16, -0.05, 0.3, dry=0.8)     # 8' (and the 16' under it)
    ev(t + 0.02, d, 'organ', note + '4', 0.20, 0.10, 0.3, -31, 0.10, 0.3, dry=0.8)  # a soft 4': the pipe's edge
# the cello above in contrary motion: the cell INVERTED (E D F# G). F#3 over F1 under "Mine was the second". Full-bow
# samples, darkened: the soft-bow ones swell 12 dB by themselves in their first 2 s (earshot heard an "orchestral stab").
for t, d, note in [(40.5, 9.5, 'E3'), (48.5, 9.0, 'D3'), (56.5, 8.5, 'F#3'), (63.5, 10.5, 'G3')]:
    ev(t, d, 'cello', note, 0.62, 1.5, 1.1, -21, -0.25, 0.3, lp_hz=2400)
# along the rope: a child's voice, half speed, from nowhere; gone before Daniel speaks
bed('child_ghost_partridge', 61.5, 70.6, -26, 3.5, 3.0, reverse=False, rate=0.5)
# Daniel's bare hand, his hammered band: RINGS the right way up, fi to sol
ev(B['hand'] + 0.2, 2.5, 'piano', 'F#4', 0.20, 0.005, 2.0, -10, 0.15, 0.6)
ev(B['hand'] + 1.6, 2.5, 'piano', 'G4', 0.18, 0.005, 2.5, -10, 0.15, 0.6)
# the eerie layer under his call (the author approved it, 1 December): a cloud of her dissolved voice, a felt F#1 and
# a high bowed F#6 (fi, the film's dissonance) creep in while he smiles into the phone; the corner cuts all three dead
APPROVED_OVER_LINES = {('child_smear_partridge', round(B['hand'] + 1.25, 3))}
bed('child_smear_partridge', B['hand'] + 1.25, B['corner'], -28, 5.0, 0.03)
bed('sub', 70.5, B['corner'], -27, 4.0, 0.03, note='F#1')
ev(72.5, B['corner'] - 72.5, 'bowed_metal', 'F#6', 0.25, 5.0, 0.03, -24, 0.30, 0.6)

# ======================================================================================================================
# 3  FALSE SECURITY  take 4 (from B['t4']): the snowy street on the phone, to the gate
# ======================================================================================================================
# The corner cut everything. The street's snow hush, wind and his steps are the take's own; the score adds only what
# makes that quiet wrong (the Get Out opening's suburban night), and only in the gaps between the lines.
end = lambda key: next(v1 for v0, v1, _ in VOICES if abs(v0 - B[key]) < 1e-6)
# a felt swell in the sub, C#1: a tritone under the far church's G. It breathes in and out once under Anna's call.
bed('sub', B['t4'] + 1.0, B['twelve_days'] - 0.6, -29, 4.5, 4.0, note='C#1')
# a church a long way off, between Anna and "All twelve days?": G major, the carol's dominant, with the PARTRIDGE cell
# as its top line, G A F E, stopping on mi. Organ speech (0.3 s), far: almost all church, no dry sound.
g0, g1 = end('anna_street') + 0.15, B['twelve_days'] - 0.15
for note, pan in [('G2', 0.40), ('D3', 0.30), ('B3', 0.45)]:
    ev(g0, g1 - g0 - 0.9, 'organ', note, 0.25, 0.1, 0.4, -19, pan, 0.75, dry=0.22)
step = (g1 - 0.8 - 1.0 - (g0 + 0.3)) / 3
for k, note in enumerate(['G4', 'A4', 'F4', 'E4']):
    ev(g0 + 0.3 + k * step, step - 0.25 if k < 3 else 1.0, 'organ', note, 0.22, 0.08, 0.4, -21, 0.35, 0.75, dry=0.2)
# her phrase as breath only, far off, under the church: the partridge she is about to sing
bed('child_whisper_partridge', g0 + 0.4, g1 - 0.2, -33, 1.5, 1.2, reverb_send=0.8, dry=0.4, hp_hz=300)
# a second felt swell, C#1 again, from "She's on three" through her phone song to the gate: under her C major a
# tritone nobody hears and everybody feels; it hands over to the gate's F#1
bed('sub', B['on_three'], B['gate'] + 2.0, -31, 3.5, 3.5, note='C#1')
# in the two short breaths after "All twelve days?" and after "She's on three. Listen.", a bowed F#6 so high and far
# it is more the cold than a note (Get Out's suburb: the quiet is wrong before anything happens)
ev(end('twelve_days') + 0.05, B['on_three'] - end('twelve_days') - 0.45, 'bowed_metal', 'F#6', 0.16, 0.25, 0.3, -27, 0.45, 0.8)
# the gate, between "I can hear her." and her singing at the window: a bowed cymbal breathes once, far
bed('bowed_metal', end('hear_her') + 0.05, B['window_song'] - 0.05, -26, 0.9, 0.8, reverb_send=0.7, dry=0.6)

# ======================================================================================================================
# 4  RECOGNITION  the gate, the box, the card, the chink, his face
# ======================================================================================================================
bed('sub', B['gate'], B['soft_sound'] - 0.2, -21, 10.0, 0.3, note='F#1')   # -21, not -16: louder read as trailer   # felt more than heard; fi under her C major
# the V: a needle far above her voice, in the breath between "Who?" and "...just a V."
ev(end('who') + 0.05, B['just_v'] - end('who') - 1.05, 'bowed_metal', 'F#6', 0.20, 1.0, 0.9, -21, -0.35, 0.35)
# THE HINGE: she ends the fourth day, the box chinks, and the box plays her turn back, winding down, close and dry;
# the slot where do would fall is left empty, and she breathes in for "On the fifth day"
for dt, d, note in [(0.5, 0.9, 'G5'), (1.15, 0.9, 'A5'), (1.85, 1.0, 'F5'), (2.65, 0.9, 'E5')]:
    ev(B['chink'] + dt, d, 'music_box', note, 0.32, 0.005, 0.8, -10, 0.10, 0.15)
# his face: the reversed "five gold rings" swells into his understanding (the reversed-liturgy method)
bed('child_reverse_rings', B['face'] + 0.2, B['listen_anna'] - 0.1, -24, 2.0, 0.8, reverse=False, rate=0.75)
ev(B['face'], 4.5, 'cello', 'G2', 0.30, 2.5, 2.0, -6, -0.25, 0.6)          # RINGS inverted, falling: sol to fi
ev(B['face'] + 3.6, 6.0, 'cello', 'F#2', 0.30, 2.0, 3.0, -6, -0.25, 0.6)   # the felt F#1 becomes heard
for dt, note, v in [(0.6, 'G3', 0.25), (2.3, 'F#3', 0.24), (3.5, 'G3', 0.26), (4.4, 'F#3', 0.27), (5.1, 'F#3', 0.22)]:
    ev(B['face'] + dt, 1.8, 'piano', note, v, 0.005, 1.5, -8, 0.15, 0.5)   # two notes, insisted on, then silence

# ======================================================================================================================
# 5  INEVITABLE TRAGEDY  the garden, the window, the promise
# ======================================================================================================================
bed('child_ghost_partridge', end('listen_anna') + 0.1, B['promise'] - 0.2, -27, 2.5, 1.2, reverse=True, rate=0.5)
cut = B['soft_sound'] - 0.2
for note, pan in [('G2', 0.40), ('D3', 0.30)]:
    ev(B['garden'], cut - B['garden'], 'organ', note, 0.28, 0.3, 0.05, -18, pan, 1.0, dry=0.2)   # the far church, no third
ev(B['garden'], cut - B['garden'], 'contrabass', 'G1', 0.30, 4.5, 0.05, -5, -0.10, 0.5)   # G1 on the F#1 sub: a rub
ev(B['garden'] + 2.5, cut - B['garden'] - 2.5, 'bowed_metal', 'G6', 0.18, 5.0, 0.05, -20, 0.35, 0.5)
ev(B['garden'] + 4.5, cut - B['garden'] - 4.5, 'bowed_metal', 'F#6', 0.17, 4.0, 0.05, -21, -0.35, 0.5)
ev(B['garden'] + 4.0, cut - B['garden'] - 4.0, 'cello', 'F3', 0.28, 4.0, 0.05, -8, -0.30, 0.6)    # fa (the partridge)
ev(B['promise'], cut - B['promise'], 'cello', 'F#3', 0.26, 3.5, 0.05, -9, -0.15, 0.6)   # ... and fi (the rings): the peak
# soft_sound - 0.2: everything stops, tails and all, before the soft sound at the gate. Then nothing.

# ======================================================================================================================
# 6  FIVE GOLD RINGS  the empty gate, the count, the glove, the rings; then silence
# ======================================================================================================================
bed('sub', B['wall_black'], B['music_end'], -18, 12.0, 4.0, note='F#1')    # the gate's tone, creeping back
# the glove: the box plays its turn a last time, running down, and this time reaches do as the ring is seated
for t, d, note, v in [(B['glove'], 0.9, 'G5', 0.30), (B['glove'] + 0.75, 0.95, 'A5', 0.30), (B['glove'] + 1.6, 1.0, 'F5', 0.30),
                      (B['glove'] + 2.5, 1.2, 'E5', 0.29), (B['ring_seated'], 3.5, 'C5', 0.34)]:
    ev(t, d, 'music_box', note, v, 0.005, 1.2, -10, 0.05, 0.15)
# music_end to the end: nothing. Her "Five... gold... rings!" is alone; the black and the title are silent.

# ---- slow moves under the voices (whole score), and the cuts -------------------------------------------------------
ALL = [[0.0, -10], [10.6, -10], [11.8, 0],                                   # under the TV bulletin
       [B['white'] - 0.16, 0], [B['white'], -120], [37.9, -120], [38.0, -6],                # the white: silence through the flashbulbs
       [42.4, -6], [44.6, 0],                                              # his silence is the score's (a slow rise)
       [50.4, 0], [51.6, -7], [59.4, -7], [60.8, 0],                       # the Mother
       [69.6, 0], [70.6, -7], [B['corner'] - 0.15, -7], [B['corner'], -120], [B['t4'] - 0.01, -120], [B['t4'], -4],   # Daniel, the warning, the corner
       [B['chink'] - 0.1, -4], [B['chink'] + 0.4, 0],                      # the street and the gate: the score is only in the gaps
       [B['fifth_day'] - 0.4, 0], [B['fifth_day'], -5], [end('fifth_day') + 0.1, -5], [B['face'] + 0.4, 0],   # her fifth day
       [B['listen_anna'] - 1.1, 0], [B['listen_anna'] - 0.1, -7], [end('listen_anna'), -7], [B['garden'] + 0.9, 0],
       [B['promise'] - 1.2, 0], [B['promise'] - 0.1, -6], [cut - 0.15, -6], [cut, -120], [B['wall_black'] - 0.01, -120], [B['wall_black'], -4],
       [B['glove'] - 0.4, -4], [B['glove'] - 0.1, 0], [B['music_end'] - 1.0, 0], [B['music_end'], -120], [190.0, -120]]
HUM = [[0.0, 0], [25.0, 0], [25.3, -8], [26.4, -8], [26.8, 0], [28.0, 0], [28.3, -8], [29.4, -8], [29.8, 0], [B['white'], 0]]
# the designed cuts also cut every instrument's own church tail, until that instrument next plays (the ALL cut alone
# let the corner's and the peak's reverb come back up when the score returned)
CUTS = [B['white'], B['corner'], cut]
PER_INST = {}
for inst in sorted(set(e['inst'] for e in EVENTS) | set(b['inst'] for b in BEDS)):
    if inst == 'fluorescent_hum':
        continue
    starts = sorted([e['t'] for e in EVENTS if e['inst'] == inst] + [b['t0'] for b in BEDS if b['inst'] == inst])
    pts = [[0.0, 0]]
    for c in CUTS:
        if not any(s < c for s in starts):
            continue
        nxt = next((s for s in starts if s >= c), 190.0)
        pts += [[c - 0.12, 0], [c, -120], [max(c + 0.01, nxt - 0.02), -120], [max(c + 0.02, nxt - 0.01), 0]]
    if len(pts) > 1:
        PER_INST[inst] = pts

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
         "automation": [{"inst": "ALL", "points": ALL}, {"inst": "fluorescent_hum", "points": HUM}] +
                       [{"inst": k, "points": v} for k, v in PER_INST.items()],
         "reverb": {"default": "church", "dry_insts": ["radio_band", "fluorescent_hum", "winter_wind", "sub"]}}

# ---- checks ---------------------------------------------------------------------------------------------------------
problems = []
end_t = lambda e: e['t'] + e['dur'] + e['release']
last = max([end_t(e) for e in EVENTS] + [b['t1'] for b in BEDS])
if last > B['music_end'] + 1e-6: problems.append('sound after 2:56: %.2f' % last)
for lo, hi in [(B['buzz1'] - 0.5, B['buzz1'] + 1.0), (B['buzz2'] - 0.5, B['buzz2'] + 1.0)]:
    for e in EVENTS:
        if e['midi'] < 59 and e['t'] < hi and end_t(e) > lo: problems.append('low note under the phone: %s' % e)
    for b in BEDS:
        if b['inst'] == 'sub' and b['t0'] < hi and b['t1'] > lo: problems.append('sub under the phone: %s' % b)
for b in BEDS:
    if b['inst'].startswith('child_') and (b['inst'], b['t0']) not in APPROVED_OVER_LINES:
        for v0, v1, who in VOICES:
            if b['t0'] < v1 and b['t1'] > v0: problems.append('%s %.1f-%.1f overlaps %s' % (b['inst'], b['t0'], b['t1'], who))
home = (0 + KEY) % 12
cs = [e for e in EVENTS if e['midi'] % 12 == home]
if len(cs) != 1 or cs[0]['inst'] != 'music_box': problems.append('the home note sounds %d times: %s' % (len(cs), cs))
for e in EVENTS:
    for v0, v1, who in CHILD_LINES:
        if e['inst'] == 'music_box' and e['t'] < v1 - 0.6 and end_t(e) > v0 + 0.6:
            problems.append('music box under the child (%s) at %.2f' % (who, e['t']))

# from take 4 on, under a SPOKEN line only the felt and the very high may sound: notes under G3 (196 Hz) or from F#6
# (1480 Hz) up, and the sub; no texture, no bowed cymbal, nothing in the voice's band
for v0, v1, who in VOICES:
    if v0 < B['t4'] - 0.1 or who.startswith('CHILD'):
        continue
    for e in EVENTS:
        if e['t'] < v1 and end_t(e) > v0 and 55 < e['midi'] - KEY < 90:
            problems.append('%s %s at %.2f sounds under %s' % (e['inst'], e['midi'], e['t'], who))
    for b in BEDS:
        if b['t0'] < v1 and b['t1'] > v0 and b['inst'] != 'sub' and not b['inst'].startswith('child_'):
            problems.append('%s bed %.2f-%.2f under %s' % (b['inst'], b['t0'], b['t1'], who))

with open(OUT, 'w') as f:
    json.dump(score, f, indent=1)
from collections import Counter
print('key %+d; %d events (%s); %d beds; last sound %.2f s (2:56 = 176.0)' % (
    KEY, len(EVENTS), ', '.join('%s %d' % kv for kv in sorted(Counter(e['inst'] for e in EVENTS).items())), len(BEDS), last))
print('checks: ' + ('all clear' if not problems else '\n  ' + '\n  '.join(problems)))
print('wrote', OUT)
