"""One-time: put the sound plan on the edit's clock (design/edit/EDL.json, animatic v1).

Adds an `edl` anchor to every cue, bed span and silence of audio/cues.json, re-splits the bed spans to the edit's
shots (following the EDL's Sound column where the edit added shots), adds the graphics moments' sounds from the CC0
sfx-kit (copied to audio/sfx/kit/ as FLAC), writes audio/edit_rows.json. retime.py --edl then resolves the times.
"""
import json, os, copy, hashlib, shutil
import numpy as np, soundfile as sf

P = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
KIT = '/home/user/wyzowl/sfx-kit'
SCR = os.path.dirname(os.path.abspath(__file__))
S = {s['id']: s for s in json.load(open(f'{KIT}/sounds.json'))['sounds']}
sheet = json.load(open(f'{P}/audio/cues.json'))
if any('edl' in c for c in sheet['cues']):
    raise SystemExit('cues.json already carries edl anchors: start from the committed version')
json.dump(sheet, open(f'{SCR}/cues_script_clock.json', 'w'), indent=1)     # the before, for the report
edl = json.load(open(f'{P}/design/edit/EDL.json'))
SH = {s['id']: s for s in edl['shots']}
V = {v['id']: v for v in edl['voice']}

def shot(i, off=0.0, at=None):
    assert i in SH, i
    a = {'shot': i}
    if off: a['offset_s'] = round(off, 4)
    if at: a['at'] = at
    return a

def voice(i, at=None, off=0.0, word=None):
    assert i in V, i
    a = {'voice': i}
    if at: a['at'] = at
    if word is not None: a['word_s'] = word
    if off: a['offset_s'] = round(off, 4)
    return a

# ---------------------------------------------------------------- rows -> shots (informational; items carry anchors)
ROWS = {
 '00.01': '00-01', '00.02': '00-02', '00.03': ['00-03', '00-05'], '00.04': '00-06', '00.05': ['00-07', '00-08'],
 '00.06': ['00-09', '00-11'], '00.07': '00-12', '00.08': ['00-13', '00-15'], '00.09': '00-16', '00.10': ['00-17', '00-18'],
 '00.11': ['00-19', '00-21'], '00.12': ['00-22', '00-24'], '00.13': '00-25', '00.14': '00-26', '00.15': ['00-27', '00-28'],
 '00.16': '00-29', '00.17': '00-30',
 '01.01': ['01-01', '01-03'], '01.02': ['01-04', '01-05'], '01.03': ['01-06', '01-07b'], '01.04': ['01-08', '01-09'],
 '01.05': ['01-10', '01-11'], '01.06': ['01-12', '01-14'], '01.07': '01-15', '01.08': ['01-16', '01-17'],
 '02.01': ['02-01', '02-02'], '02.02': '02-03', '02.03': '02-11', '02.04': '02-10', '02.05': ['02-05', '02-07'],
 '02.06': ['02-12', '02-14'],
 '03.01': ['03-01', '03-04'], '03.02': ['03-05', '03-07'], '03.03': ['03-08', '03-09'], '03.04': ['03-14', '03-15'],
 '03.05': ['03-10', '03-13'], '03.06': '03-16',
 '04.01': '04-01', '04.02': ['04-02', '04-03'], '04.03': ['04-04', '04-07'], '04.04': '04-08', '04.05': ['04-09', '04-10'],
 '04.06': ['04-11', '04-16'], '04.07': ['04-17', '04-18'], '04.08': ['04-19', '04-20'],
 '05.01': ['05-01', '05-02'], '05.02': ['05-03', '05-08'], '05.03': ['05-09a', '05-10'], '05.04': '05-11',
 '06.01': '06-01', '06.02': ['06-02', '06-05'], '06.03': '06-03', '06.04': '06-11', '06.05': '06-07',
 '06.06': ['06-12', '06-13'], '06.07': '06-14',
 '07.01': ['07-01', '07-02'], '07.02': ['07-03', '07-04'], '07.03': '07-05', '07.04': ['07-06', '07-07'],
 '07.05': ['07-08', '07-09'], '07.06': '07-15', '07.07': ['07-10', '07-14'],
 '08.01': ['08-01', '08-02'], '08.02': '08-07a', '08.03': '08-07', '08.04': '08-07', '08.05': '08-08',
 '09.01': '09-01', '09.02': ['09-02', '09-03'], '09.03': '09-04', '09.04': '09-05', '09.05': '09-06',
 '09.06': ['09-07', '09-08'], '09.07': '09-09', '09.08': ['09-10', '09-16'], '09.09': '09-17', '09.10': '09-18',
}
rows_doc = {'_about': 'Each direction row of SCRIPT_V2 (audio/cues.json rows[]) -> the shots of design/edit/EDL.json that '
            'carry it (first and last). Used by audio/tools/retime.py --edl; every item in the cue sheet also carries its '
            'own edl anchor (a shot, a narration segment or a word), which is what places it. Rows may nest or run out '
            'of order where the edit re-ordered the script (chapter 3\'s seam now follows the scale; chapter 6\'s ministry '
            'sheet precedes the bench).', '_edl': 'design/edit/EDL.json (animatic_v1, 17495 frames)'}
rows_doc.update(ROWS)
json.dump(rows_doc, open(f'{P}/audio/edit_rows.json', 'w'), indent=1)

# ---------------------------------------------------------------- the plan's 26 cues: anchors and decisions
C = {c['id']: c for c in sheet['cues']}
A = {
 '00.01-scale_beep': (shot('00-01', 1.292), 'OVERWEIGHT\'s first lit frame (frame 31: gfx/scale.html lights it once t > 1.25 s)'),
 '00.02-booklet': (shot('00-02', 0.6), None),
 '00.03-tannoy_far': (shot('00-03', 1.2), None),
 '00.04-tannoy_near': (shot('00-06', 0.2), None),
 '00.05-door_inspection': (shot('00-07', 0.5), None),
 '00.10-zip_tote': (shot('00-18', 0.1), 'on the push in on the tote, just after the red flash leaves with the cut (the flash now lands on "sewn into the linings")'),
 '00.13-impact_sentence_open': (shot('00-25'), None),
 '01.02-pencil_entries': (voice('01.03', word=4.72), '"liked to enter sweepstakes" (word time from the scratch read), on evidence_table motifs'),
 '01.02-paper_entries': (voice('01.03', word=9.26), '"every entry was a small possibility", on evidence_table entries'),
 '01.04-mail_chime': (voice('01.07', 'speech_end', 0.29), 'in the beat after "It looked like she had won.", 0.5 s before the cut to the email: the chime rings out before "The message said..." begins'),
 '01.06-keys_search': (shot('01-12'), None),
 '01.07-paper_tickets': (voice('01.11'), '"The tickets." (the cut to the tickets is 16 ms later)'),
 '01.08-boarding_chime': (shot('01-11', 1.5), None),
 '03.02-shutter_market': (shot('03-05', 2.0), None),
 '03.03-zip_pack_1': (shot('03-08', 0.3), '"Dawn packed the handbags herself", on hotel_room pack'),
 '03.03-zip_pack_2': (shot('03-08a', 0.2), '"Two pieces of luggage", on the packed case and duffel from above (the edit moved "Both checked in her name" onto the belt)'),
 '03.04-seam_click': (shot('03-15', 4.05), 'the cut-away\'s gap closes: gfx/seam.html closes the lining over 3.6-4.05 s; the sound meets the close'),
 '03.05-scale_beep_again': (shot('03-11', 1.292), 'OVERWEIGHT\'s first lit frame, with "Overweight." (the voice starts 2 ms earlier)'),
 '04.01-tannoy_muffled': (shot('04-01', 0.8), None),
 '04.02-door_inspection_again': (shot('04-02', 0.8), None),
 '04.08-door_far': (voice('04.11', word=7.48), 'on the corridor shot (04-19, where the EDL puts "A door closes far down the corridor"), right after "arrested"'),
 '05.02-paper_envelope': (shot('05-05', 0.3), 'on the envelope ("It wasn\'t enough."); the statement page before it has its marker stroke'),
 '06.02-impact_sentence': (shot('06-02'), None),
 '06.05-paper_ministry': (shot('06-07', 1.0), None),
 '07.04-pen_letters': (voice('07.03', word=5.56), '"Tim wrote to officials", on tim_desk letters'),
 '07.06-paper_testimony': (shot('07-15', 0.4), 'the page, 0.8 s before its marker stroke'),
}
for cid, (a, why) in A.items():
    C[cid]['edl'] = a
    if why: C[cid]['edl_note'] = why

# swaps and mutes (the film's sound rules, lead, 28 Nov)
C['01.08-boarding_chime'].update(mute=True, mute_why='The film\'s rule (lead, 28 Nov): the only chime is the mail chime. Also flagged "made; wants the ear"; the edit moved the gate to 01-11, where a far tannoy is placed instead (the EDL\'s Sound column).')
C['01.06-keys_search'].update(mute=True, mute_why='Replaced by one sfx-kit keypress per letter on the search\'s own typing rhythm (gfx/screen.html QT), group search-typing.')
kitdir = f'{P}/audio/sfx/kit'
def kitfile(i): return f'audio/sfx/kit/{i}.flac'
C['01.04-mail_chime'].update(sound=kitfile('notification-message-in-soft'), source='wyzowl/sfx-kit', kit_id='notification-message-in-soft',
    align='sync', sync_at=S['notification-message-in-soft']['sync']['at'], lp_hz=2500, level_re_voice_db=-22,
    was='audio/sfx/sfx_mail_chime.flac (made; wants the ear: earshot heard it as "a success chime", z +4.5)',
    why='One muted chime: the kit\'s message-arriving note (warm marimba A5), low-passed at 2.5 kHz. Of six candidates it is the least like a success chime to earshot (forced choice 0.44 against 0.88-1.00).')
C['03.04-seam_click'].update(sound=kitfile('mechanical-switch-heavy'), source='wyzowl/sfx-kit', kit_id='mechanical-switch-heavy',
    align='sync', sync_at=S['mechanical-switch-heavy']['sync']['at'], lp_hz=4000,
    was='audio/sfx/sfx_seam_click.flac (a small metallic tink, spectral centroid 7.9 kHz)',
    why='A low, dry click as the gap closes (lead, 28 Nov): a heavy switch\'s deep, solid clack (centroid 0.85 kHz), low-passed at 4 kHz; passes "a small dry click" (forced choice 85 %).')

# ---------------------------------------------------------------- new cues from the sfx-kit
def kc(cid, kid, a, level, chapter, why, group=None, rate=1.0, lp=None, hp=None, align='sync', gain_db=0.0, center=None, note=None, weight='support'):
    s = S[kid]
    d = {'id': cid, 't': 0.0, 'sound': kitfile(kid), 'source': 'wyzowl/sfx-kit', 'kit_id': kid, 'weight': weight,
         'align': align, 'sync_at': s['sync']['at'], 'chapter': chapter, 'edl': a, 'level_re_voice_db': level, 'why': why}
    if rate != 1.0: d['rate'] = rate
    if lp: d['lp_hz'] = lp
    if hp: d['hp_hz'] = hp
    if gain_db: d['gain_db'] = gain_db
    if group: d['group'] = group
    if center: d['center_in_s'] = center          # centre the sound in a span this long after t (a stroke)
    if note: d['edl_note'] = note
    return d

new = []
# Search: one key per letter on gfx/screen.html's own rhythm (QT), the space bar on the spaces, Enter at QENTER.
Q = 'prize contest organizers'; R = [2, 3, 2, 2, 4, 2, 3, 2, 6, 2, 3, 2]; t = 0.0; QT = []
for i in range(len(Q)):
    t += (R[i % 12] + (4 if i > 0 and Q[i - 1] == ' ' else 0)) / 24; QT.append(t)
rng = np.random.default_rng(1206)
for i, (ch, tt) in enumerate(zip(Q, QT)):
    kid = 'keyboard-space-soft' if ch == ' ' else 'keyboard-letter-soft'
    new.append(kc(f'01.12-key_{i:02d}', kid, shot('01-12', tt), -24, '01',
                  f'the search: "{ch}" appears (gfx/screen.html QT[{i}] = {tt:.4f} s)', group='search-typing',
                  rate=round(float(rng.uniform(0.95, 1.05)), 3), gain_db=round(float(rng.uniform(-1.5, 1.5)), 2)))
new.append(kc('01.12-key_enter', 'keyboard-return-soft', shot('01-12', QT[-1] + 0.45), -22, '01',
              'Enter: the results page replaces the home page at QENTER = QDONE + 0.45 s (frame 85, measured on the clip)', group='search-typing'))
# Statement pages: one soft highlighter stroke per line of each mark (gfx/doc_composite.py: d per line, eased in-out;
# the line count from the PDF's own word boxes), centred in the stroke.
STROKES = [('01-07', 0.955, 0.7, 2, 'S1 p. 2, Gene\'s service (doc_gene)'), ('03-13', 0.916, 0.8, 2, 'S1 p. 1, the fee line (doc_fee)'),
           ('04-04', 1.0, 0.55, 1, 'S1 p. 1, the first "yes" (doc_yes; the second mark at 3.4 s falls after the cut)'),
           ('05-03', 3.248, 1.2, 1, 'S1 p. 2, the emails line (doc_emails)'), ('07-15', 1.2, 0.8, 1, 'S1 p. 2, "not going to live long enough to see his daughter free" (father)')]
for sid, t0, d, n, what in STROKES:
    for k in range(n):
        new.append(kc(f'{sid}-marker_{k + 1}', 'writing-highlighter', shot(sid, t0 + k * d), -24, SH[sid]['chapter'],
                      f'the marker stroke, line {k + 1} of {n}: {what}; {d} s a line', group=f'marker-{sid}', rate=0.85, center=d))
# The fee: a quiet card payment, its beep as "She paid the fee." ends (shot 03-12, her hand paying).
new.append(kc('03.12-card_payment', 'money-card-tap', voice('03.08', 'speech_end'), -22, '03',
              'a quiet card payment under "She paid the fee.": the reader\'s beep as the line ends, the tap 0.11 s before it, before the cut to the fee line', lp=6000))
# YES: one low hit when YES lands; the second, on the tighter frame, a touch heavier. Tuned to D2 (73.4 Hz, the drone's D).
for sid, which in [('00-12', 1), ('00-13', 2), ('04-05', 1), ('04-06', 2)]:
    new.append(kc(f'{sid}-yes_hit_{which}', 'impact-heavy-soft', shot(sid), -21 if which == 1 else -18.5, SH[sid]['chapter'],
                  ('YES lands (gfx/type.html yes: land at t0, 0 s)' if which == 1 else 'the second YES: a straight cut to the tighter frame at 3.0 s into the piece; a touch heavier (+2.5 dB, darker)')
                  + '; tuned to D2 (73.4 Hz) by rate 1.028, low-passed so it is felt more than heard', rate=1.028, lp=1200 if which == 1 else 900,
                  weight='hero'))
# The title: one low boom under the score's peak on the title's first frame; boom-hit-medium sits on A1 at rate 1.028 (the score's D minor fifth).
new.append(kc('00-30-title_boom', 'boom-hit-medium', shot('00-30'), -13, '00',
              'THE PRIZE THAT lands on the shot\'s first frame with the score\'s title peak: a deep rounded boom (A1, 55 Hz at rate 1.028) under the music, low-passed at 2.5 kHz so it adds weight, not an edge',
              rate=1.028, lp=2500, weight='hero'))
# The counter (07-05): a quiet mechanical tick on each year's roll; the roll is 5 frames, eased: the tick meets its second frame.
ticks = [1.2]
for k in range(1, 12): ticks.append(ticks[k - 1] + 0.55 + 0.45 * (k - 1) / 10)
rng = np.random.default_rng(705)
for k, tt in enumerate(ticks):
    new.append(kc(f'07-05-year_{2015 + k}', 'click-latch-soft', shot('07-05', tt + 2 / 24), -24, '07',
                  f'the counter rolls {2014 + k} -> {2015 + k} at {tt:.3f} s (gfx/type.html counter ticks[{k}])', group='counter-years',
                  rate=round(float(rng.uniform(0.97, 1.03)), 3), gain_db=round(float(rng.uniform(-1.0, 1.0)), 2), lp=5000))
# The calendar (05-10): 1.7 s a year from t = 0; rolls at 1.7, 3.4, 5.1 s.
for k in (1, 2, 3):
    new.append(kc(f'05-10-year_{2014 + k}', 'click-latch-soft', shot('05-10', 1.7 * k + 2 / 24), -25, '05',
                  f'the calendar rolls {2013 + k} -> {2014 + k} at {1.7 * k:.1f} s (gfx/type.html calendar)', group='calendar-years', lp=5000))
# The red seam: a soft, tense air-pull under the trace, its stop on the line's completion.
new.append(kc('00-17-seam_air', 'reverse-whoosh-medium-soft', shot('00-17', 0.6), -22, '00',
              'the red flash: the seam draws in 0.6 s (gfx/seam.html flash, sm(t / 0.6)); the air-pull stops as the line completes, 0.4 s before the cut',
              align='sync', weight='hero'))
new.append(kc('03-14-seam_air', 'reverse-whoosh-long-soft', shot('03-14', 1.8), -20, '03',
              'the red trace draws in 1.8 s (gfx/seam.html trace, sm(t / 1.8)); the long soft air-pull, slowed to rate 0.85 (1.23 s), stops as the line completes',
              rate=0.85, align='sync', weight='hero'))
# The cell door: the far door in the detention corridor (2014) closes with no latch; a deadbolt locking, far.
new.append(kc('04.08-door_far_lock', 'mechanical-lock-heavy', voice('04.11', word=7.48, off=0.35), -24, '04',
              'the far cell door locks: a deadbolt\'s clunk 0.35 s after the far door\'s slam (sfx_door_far has a shut and a slam, no latch), low-passed at 1.4 kHz like the door, in a long room',
              lp=1400, weight='support', note='with 04.08-door_far'))
for d in new:
    d['room'] = {'decay_s': 1.2, 'wet_db': -8} if d['id'] == '04.08-door_far_lock' else None
    if d['room'] is None: del d['room']
# The gate (01-11, "A far tannoy" in the EDL): the cold open's far tannoy, in place of the boarding chime.
new.append({'id': '01-11-tannoy_far', 't': 0.0, 'sound': 'audio/sfx/sfx_tannoy_far.flac', 'weight': 'support', 'align': 'start',
            'chapter': '01', 'edl': shot('01-11', 1.0), 'level_re_voice_db': -24,
            'why': 'The departure gate (01-11): the EDL\'s Sound column asks for a far tannoy; the cold open\'s, at its level (no words, a far loudspeaker).'})
sheet['cues'] += new

# ---------------------------------------------------------------- beds: the edit's spans
B = {b['id']: b for b in sheet['beds']}
def bed(bid, t0, t1, level=None, fi=None, fo=None, sound=None, note=None, base=None):
    if bid in B:
        b = B[bid]
    else:
        src = B[base] if base else None
        b = copy.deepcopy(src) if src else {'id': bid, 'loop': True, 'offset_in_s': 0, 'offset_out_s': 0}
        b['id'] = bid; b['added_in_edit'] = True
        b.pop('note', None)
        sheet['beds'].append(b); B[bid] = b
    if sound: b['sound'] = sound
    if level is not None: b['level_re_voice_db'] = level
    if fi is not None: b['fade_in_s'] = fi
    if fo is not None: b['fade_out_s'] = fo
    b['edl'] = {'t0': t0, 't1': t1}
    if note: b['edl_note'] = note
    return b

AMB = lambda n: f'audio/sfx/amb_{n}.flac'
# cold open
bed('terminal_hall.0', shot('00-01'), shot('00-07'))
bed('checkin_belt.0', shot('00-01'), shot('00-03'))
bed('inspection_room.0', shot('00-07'), shot('00-15'), fo=0.1, note='through the hotel flash (00-14); out for the belt flash')
bed('fluorescent_hum.0', shot('00-07'), shot('00-15'), fo=0.1)
bed('baggage_belt.f0', shot('00-15'), voice('00.sil1'), base='baggage_belt.0', fi=0.1, fo=0.0, note='the EDL: "Belt rollers, cut off for the silence"')
bed('inspection_room.0b', shot('00-16'), shot('00-17'), base='inspection_room.0', fi=0.3)
bed('fluorescent_hum.0b', shot('00-16'), shot('00-17'), base='fluorescent_hum.0', fi=0.3)
bed('evidence_room.0', shot('00-17'), shot('00-19'))
bed('void_air.0', shot('00-19'), shot('00-22'))
bed('drone.0', shot('00-19'), voice('00.12', 'speech_end'), fo=0.0, note='cut dead with the score at "were not."')
bed('inspection_room.1', shot('00-22'), shot('00-23'), fo=0.05, note='vanishes with the room on the match cut to the void')
bed('fluorescent_hum.1', shot('00-22'), shot('00-23'), fo=0.05)
bed('void_air.1', shot('00-23'), shot('00-24'))
bed('courtroom.e0', shot('00-24'), shot('00-25'), base='courtroom.0', note='added shot (courtroom wide, "Three years later, a court"); the EDL: room tone')
bed('void_air.1b', shot('00-25'), shot('00-26'), base='void_air.1')
bed('rain_concrete.0', shot('00-26'), shot('00-27'))
bed('hearing_room.0', shot('00-27'), voice('00.sil3'), fo=0.3)
bed('hearing_room.0b', voice('00.sil3'), shot('00-29'), base='hearing_room.0', level=-40, fi=0.3, fo=0.2, note='near silence after "answer" (-40 re voice)')
bed('void_air.2', shot('00-30'), shot('00-30', 4.0), note='out for the last second: all but the decaying score tail')
# chapter 1
bed('chicago_night.0', shot('01-01'), shot('01-04'))
bed('evidence_room.1', shot('01-04'), shot('01-06'))
bed('home_room.0', shot('01-06'), shot('01-10'), fo=0.3, note='under the doc_gene page, Tim\'s desk, the kitchen and its laptop')
bed('clock.0', shot('01-06'), shot('01-08'), note='a clock at the warm dining table (01-06 to 01-07b), out on the cut to the kitchen')
bed('evidence_room.2', shot('01-10'), shot('01-11'))
bed('terminal_hall.1', shot('01-11'), shot('01-12'), note='the gate moved to 01-11 (departure_gate wide)')
bed('evidence_room.2b', shot('01-12'), shot('01-14'), base='evidence_room.2')
bed('chicago_night.e1', shot('01-14'), shot('01-15'), base='chicago_night.0', fi=0.4, fo=0.3, note='added shot: back in her apartment ("City through glass")')
bed('evidence_room.2c', shot('01-15'), shot('01-16'), base='evidence_room.2')
bed('aircraft_cabin.e0', shot('01-16'), shot('01-17'), base='aircraft_cabin.0', level=-28, note='added shot: the cabin aisle ("Engine hum, low")')
bed('hk_street.e0', shot('01-17'), shot('02-01'), base='hk_street.0', level=-28, note='added shot: a Hong Kong shop window; the 1.5 s silence keeps the street\'s air')
# chapter 2
bed('aircraft_cabin.0', shot('02-01'), shot('02-03'), note='under the route map too ("Engine hum")')
bed('hk_street.0', shot('02-03'), shot('02-05'))
bed('train.e0', shot('02-05'), shot('02-06'), base='train.0', level=-32, note='the route map: "Rails, far"')
bed('train.0', shot('02-06'), shot('02-08'))
bed('evidence_room.e0', shot('02-08'), shot('02-10'), base='evidence_room.2', fi=0.15, fo=0.15, note='the email and the passport, cut on each noun')
bed('hotel_room.0', shot('02-10'), shot('02-11'), fi=0.15, fo=0.15)
bed('hk_street.0b', shot('02-11'), shot('02-12'), base='hk_street.0', fi=0.15)
bed('train.0b', shot('02-13'), shot('02-14'), base='train.0')
bed('evidence_room.e1', shot('02-14'), shot('03-01'), base='evidence_room.2')
# chapter 3
bed('hotel_room.1', shot('03-01'), shot('03-03'))
bed('aircraft_cabin.e1', shot('03-03'), shot('03-04'), base='aircraft_cabin.0', level=-30, note='added shot: "Engine hum, far"')
bed('hotel_room.1b', shot('03-04'), shot('03-05'), base='hotel_room.1')
bed('market.0', shot('03-05'), shot('03-08'))
bed('hotel_room.2', shot('03-08'), shot('03-09'))
bed('baggage_belt.e1', shot('03-09'), shot('03-10'), base='baggage_belt.0', level=-24, note='added shot: the two bags on the belt from above')
bed('terminal_hall.2', shot('03-10'), shot('03-13'))
bed('checkin_belt.1', shot('03-11'), shot('03-13'))
bed('evidence_room.3', shot('03-13'), shot('03-16'), note='the fee line, the trace and the cut-away')
bed('baggage_belt.0', shot('03-16'), shot('04-01'))
# chapter 4
bed('terminal_hall.3', shot('04-01'), shot('04-02'))
bed('inspection_room.2', shot('04-02'), voice('04.07', 'speech_end'), fo=0.0, note='hard stop on "...inside the linings."')
bed('fluorescent_hum.2', shot('04-02'), voice('04.07', 'speech_end'), fo=0.0)
bed('inspection_room.3', shot('04-09'), shot('04-15'), fi=0.6, note='the room returns on the two-shot, with "Think about the two conversations"')
bed('fluorescent_hum.3', shot('04-09'), shot('04-15'), fi=0.6)
bed('terminal_hall.e4', shot('04-15'), shot('04-16'), base='terminal_hall.3', note='added shot: the aircraft at the gate')
bed('evidence_room.e2', shot('04-16'), shot('04-17'), base='evidence_room.3')
bed('inspection_room.3b', shot('04-18'), shot('04-19'), base='inspection_room.3', fi=0.3)
bed('fluorescent_hum.3b', shot('04-18'), shot('04-19'), base='fluorescent_hum.3', fi=0.3)
bed('fluorescent_hum.4', shot('04-19'), shot('04-20'), note='the detention corridor (2014)')
bed('inspection_room.e5', shot('04-20'), shot('05-01'), base='inspection_room.3', note='"The trip ended in that room": room tone, then the 1.5 s silence')
bed('fluorescent_hum.e5', shot('04-20'), shot('05-01'), base='fluorescent_hum.3')
# chapter 5
bed('fluorescent_hum.4b', shot('05-01'), shot('05-07'), base='fluorescent_hum.4', note='the corridor, under the statement page, the email and the envelope')
bed('hearing_room.e1', shot('05-07'), shot('05-09a'), base='hearing_room.1', note='added shots: Tim\'s hands, the dais ("A large quiet room")')
bed('evidence_room.e3', shot('05-09a'), shot('05-09'), base='evidence_room.3')
bed('void_air.3', shot('05-09'), shot('05-11'))
bed('clock.1', shot('05-09a'), voice('05.07', word=0.84), note='very low, from the blank sheet through the calendar; it stops on "worse", between ticks')
bed('fluorescent_hum.5', shot('05-11'), shot('06-01'))
# chapter 6
bed('courtroom.0', shot('06-01'), shot('06-02'))
bed('void_air.4', shot('06-02'), shot('06-03'))
bed('courtroom.1', shot('06-03'), shot('06-04'))
bed('void_air.4b', shot('06-04'), shot('06-06'), base='void_air.4')
bed('rain_concrete.e1', shot('06-06'), shot('06-07'), base='rain_concrete.0', level=-26, note='added shot: the prison wall')
bed('evidence_room.4', shot('06-07'), shot('06-08'))
bed('rain_concrete.e2', shot('06-08'), shot('06-09'), base='rain_concrete.0', note='added shot: the tower ("Rain, wind")')
bed('hk_street.e1', shot('06-09'), shot('06-10'), base='hk_street.0', level=-30, note='added shot: the organisers ("Street, far")')
bed('baggage_belt.e2', shot('06-10'), shot('06-11'), base='baggage_belt.0', level=-26, note='added shot: the bags on the belt')
bed('courtroom.1b', shot('06-11'), shot('06-12'), base='courtroom.1')
bed('void_air.5', shot('06-12'), shot('07-01'))
# chapter 7
bed('rain_concrete.1', shot('07-01', -1.0), shot('07-03'), note='leads the cut by 1 s')
bed('phone_line.0', shot('07-03'), shot('07-05'))
bed('void_air.6', shot('07-05'), shot('07-06'))
bed('home_room.1', shot('07-06'), shot('07-08'))
bed('hearing_room.1', shot('07-08'), shot('07-10'))
bed('home_room.2', shot('07-10'), shot('07-11'), fo=0.3)
bed('hearing_room.1b', shot('07-11'), shot('07-11b'), base='hearing_room.1')
bed('rain_concrete.e3', shot('07-11b'), shot('07-12'), base='rain_concrete.0', note='added shot: the tower ("Rain, wind")')
bed('home_room.2b', shot('07-12'), shot('07-13'), base='home_room.2', fo=0.3)
bed('fluorescent_hum.e6', shot('07-13'), shot('07-14'), base='fluorescent_hum.5', note='added shot: the detention door')
bed('void_air.6b', shot('07-14'), shot('07-15'), base='void_air.6')
bed('evidence_room.5', shot('07-15'), shot('08-01'))
# chapter 8
bed('home_room.3', shot('08-01'), shot('08-04'), fo=0.3, note='the cold house, under Dawn in the light too (08-03): his house, his clock')
bed('hearing_room.e2', shot('08-04'), shot('08-05'), base='hearing_room.1', level=-34, note='added shot: Tim at the witness table ("A large quiet room, far")')
bed('home_room.3b', shot('08-05'), shot('08-07'), base='home_room.3', fi=0.4, fo=0.0, note='cuts out with the clock on the cut to the empty chair (on "died")')
bed('clock.2', shot('08-01'), shot('08-07'), note='runs through the chapter and stops dead on the cut to the empty chair (612.458, on "died"), between ticks')
bed('void_air.7', voice('08.06', 'speech_end', 2.0), shot('09-01'), fi=0.5, fo=0.3,
    note='the void\'s air returns 2 s after "He never saw Dawn come home." (the plan\'s 2 s), with the chair alone in its pool')
# chapter 9
bed('rain_concrete.2', shot('09-01'), shot('09-02'), note='no 1 s lead into chapter 9 here: it would land on the void\'s air returning (08.sil2)')
bed('hearing_room.e3', shot('09-02'), shot('09-03'), base='hearing_room.2', note='added shot: "He told lawmakers" on Tim\'s hands')
bed('phone_line.1', shot('09-03'), shot('09-04'), note='the line\'s hiss cuts out on the cut to the glass, for the question')
bed('hearing_room.2', shot('09-06'), shot('09-07'))
bed('home_room.4', shot('09-07'), shot('09-09'), note='the empty chair and Tim\'s desk')
bed('hearing_room.3', shot('09-09'), shot('09-10'))
bed('void_air.8', shot('09-10'), voice('09.sil2'), note='the status line and the advice over the void\'s air (the plan), to the last 2 s')
bed('rain_concrete.e4', shot('09-11'), shot('09-12'), base='rain_concrete.0', level=-30, fi=0.8, fo=0.8, note='added: the status line moved onto the prison wall ("Rain"); kept under the void\'s air, low')
bed('inspection_room.4', shot('09-16'), shot('09-18'), fo=0.05, note='vanishes on the match cut to the void\'s bags')
bed('drone.1', shot('09-17'), voice('09.16'), fi=2.5, fo=1.5, note='returns quietly under YES -> WHEN?; gives way before the last line (the score\'s one warm note, SC09c, is the score session\'s)')
assert all('edl' in b for b in sheet['beds']), [b['id'] for b in sheet['beds'] if 'edl' not in b]

# the clock: the plan's own clock, cut into its 1 s cells (its ticks fall at 0.028 + k s; the file's 24.556 s loop
# has a short 0.55 s interval at its seam), so the mix can lay ticks exactly a second apart and stop between them.
for bid, phase, why in [('clock.0', 0.0, 'clear of the two marker strokes at 126.3-127.7 s'),
                        ('clock.1', 0.816, 'at least 0.2 s from the calendar\'s three year ticks; the last tick 0.21 s before "worse"'),
                        ('clock.2', 0.0, 'the last tick 0.46 s before the cut to the empty chair')]:
    B[bid].update(kind='clock', cells={'first_tick_s': 0.028, 'period_s': 1.0, 'count': 22}, phase_s=phase, phase_why=why)

# ---------------------------------------------------------------- silences
SI = {s['id']: s for s in sheet['silences']}
def sil(sid, t0, t1, note=None):
    SI[sid]['edl'] = {'t0': t0, 't1': t1}
    if note: SI[sid]['edl_note'] = note
sil('no_music_open', shot('00-01'), shot('00-01', 2.0))
sil('after_yes', shot('00-12'), voice('00.10'), note='from YES landing on "she says yes." to "Inside the luggage..."')
sil('linings_drop', voice('00.sil1'), voice('00.sil1', 'end'))
sil('were_not', voice('00.sil2'), voice('00.sil2', 'end'))
sil('after_answer', voice('00.sil3'), voice('00.sil3', 'end'))
sil('title_decay', shot('00-30', 4.0), shot('01-01'))
sil('ch01_end', voice('01.sil1'), voice('01.sil1', 'end'))
sil('ch02_end', voice('02.sil1'), voice('02.sil1', 'end'))
sil('fee_drop', shot('03-11', 1.292 - 2.0), shot('03-11', 1.292), note='2 s, ending on the beep and "Overweight."')
sil('yes_stop_1', voice('04.03', off=-0.6), voice('04.03'))
sil('yes_stop_2', voice('04.05', off=-0.6), voice('04.05'))
sil('discovery', voice('04.07', 'speech_end'), shot('04-09'), note='the edit\'s silence is 1 s (04.sil1); the room returns on the two-shot')
sil('ch04_end', voice('04.sil2'), voice('04.sil2', 'end'))
sil('clock_stop', voice('05.07', word=0.84), voice('05.07', word=0.84))
sil('ch05_end', voice('05.sil1'), voice('05.sil1', 'end'))
sil('sentence_drop', shot('06-02', -1.5), shot('06-02'))
sil('deceived_drop', voice('06.07', off=-1.5), voice('06.07'))
sil('deceived_after', voice('06.sil1'), voice('06.sil1', 'end'))
sil('ch07_end', voice('07.sil1'), voice('07.sil1', 'end'))
sil('gene_drop', voice('08.05', off=-1.5), voice('08.05'))
sil('gene_total', shot('08-07'), voice('08.06', 'speech_end', 2.0),
    note='from the cut to the empty chair (on "died") through "He was ninety-two.", the Void chair and its 2 s silence (08.sil1), "He never saw Dawn come home." and 2 s more: 9.26 s; the plan\'s 6.5 s (2 s, the line, 2 s) is its last part, on 08-08')
sil('gene_room_returns', voice('08.06', 'speech_end', 2.0), voice('08.06', 'speech_end', 2.0))
sil('question', shot('09-04'), shot('09-05'), note='the hiss cuts on the cut to the glass; silence under the three lines to "Tim could not give her a date."')
sil('hers_drop', voice('09.10', off=-1.0), voice('09.10'))
sil('hers_after', voice('09.sil1'), voice('09.sil1', 'end'))
sil('status_line', voice('09.11'), shot('09-17'), note='the status line and the State Department\'s advice, to the match cut where the drone returns')
sil('very_end', voice('09.sil2'), shot('09-18', at='end'))
assert all('edl' in s for s in sheet['silences'])

# ---------------------------------------------------------------- the sheet's own notes
sheet['voice_note'] = ('Placed by audio/tools/mix.py from design/edit/EDL.json voice[] (each narration segment at its EDL start; '
                       'a later line waits for the earlier one to end plus 0.2 s). The read is chosen with --voice (scratch now: '
                       'audio/vo/scratch/lines.json and <chapter>_<nn>.wav).')
sheet['duck_note'] = ('audio/tools/mix.py side-chains the score (8 dB) and the beds (3 dB) under the voice: lines closer than 0.8 s '
                      'are one duck, 0.25 s look-ahead, 0.8 s release. Effects are not ducked (their levels are set re voice). '
                      'Stop-downs (silences with "stop-down") beat ducking at the YES lines.')
sheet['kit_note'] = ('Graphics moments use the CC0 sfx-kit (wyzowl/sfx-kit 1.0.0, copied to audio/sfx/kit/ as FLAC): placed at '
                     'their moment minus sync.at (align "sync"), divided by rate where the rate changes; centre_in_s centres a '
                     'shorter sound in a stroke. See audio/sfx/INDEX.md (sfx-kit) and provenance.json.')
json.dump(sheet, open(f'{P}/audio/cues.json', 'w'), indent=1)

# ---------------------------------------------------------------- copy the kit sounds used
used = sorted({c['kit_id'] for c in sheet['cues'] if c.get('kit_id') and not c.get('mute')})
os.makedirs(kitdir, exist_ok=True)
for kid in used:
    src = f"{KIT}/{S[kid]['file']}"
    h = hashlib.sha256(open(src, 'rb').read()).hexdigest()
    assert h == S[kid]['sha256'], (kid, h)
    x, sr = sf.read(src, always_2d=False)
    sf.write(f'{kitdir}/{kid}.flac', x, sr, subtype='PCM_24', format='FLAC')
print('kit sounds:', used)
print('cues', len(sheet['cues']), 'beds', len(sheet['beds']), 'silences', len(sheet['silences']))
