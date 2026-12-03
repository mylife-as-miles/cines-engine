"""Write audio/cues_draft.json: Your Mum Discovers WhatsApp's beds and cues on the narration clock, drafted from
design/SEQUENCES.md under the Engine's cue names (film/seq/*.js) and anchored to spoken words (audio/vo/words.json), so the
mix can be built when out/cuesheet.json is missing or stale. (I Told One Person's tool, re-written for this video.)

  python3 tools/cues_draft.py          -> audio/cues_draft.json (the same shape as out/cuesheet.json)
  uv run tools/build_mix.py --sheet audio/cues_draft.json

The shape is the engine's cue-sheet dump (tools/cuesheet.js): {total, seqs:[{id,title,start,end}], beds:[{seq,name,t0,t1,p}],
cues:[{seq,name,t,x,word,p}], silences:[], ducks:[{seq,t0,t1,level}]}, in global seconds; x is the source across the frame
(0 left, 0.5 centre, 1 right). Every time below is a phrase looked up in words.json near the time the plan gives (so a
re-timed take re-times the draft), plus an offset in seconds. The list follows the Engine's first full cue sheet (154 cues,
13 beds, 6 ducks), so one sound map serves both. The music's variations and stop-downs are the sound map's timeline, not
this file: here the music is the Engine's beds per chapter.
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, 'audio', 'vo', 'words.json')))['words']
NORM = [re.sub(r"[^a-z0-9']", '', w['w'].lower()) for w in W]
NARR = os.path.join(ROOT, 'out', 'vo', 'narration.wav')
END = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', NARR]))  # 243.6 s
TOTAL = round(END + 8.0, 1)                           # the 8 s end screen: 251.6 s
SEQS = [('Q01', 'Mum discovers the app'), ('Q02', 'Message one: the rose'), ('Q03', 'Message two: the forward'), ('Q04', 'Message three: call me'), ('Q05', 'A quick pause'), ('Q06', 'Message four: the voice note'), ('Q07', 'Message five: typing'), ('Q08', 'Let me translate'), ('Q09', 'Three small things'), ('Q10', 'Keep one'), ('Q11', 'End screen')]


def at(phrase, near, off=0.0):
    """t0 of the first word of `phrase` (words.json, punctuation ignored), the occurrence nearest `near`, plus off"""
    p = [re.sub(r"[^a-z0-9']", '', x.lower()) for x in phrase.split()]
    hits = [i for i in range(len(W) - len(p) + 1) if NORM[i:i + len(p)] == p]
    if not hits: raise SystemExit(f'phrase not found: {phrase!r}')
    i = min(hits, key=lambda i: abs(W[i]['t0'] - near))
    if abs(W[i]['t0'] - near) > 4: raise SystemExit(f'{phrase!r} is at {W[i]["t0"]}, not near {near}')
    return round(W[i]['t0'] + off, 3)


def main():
    st = {
        'Q01': 0.0,
        'Q02': at('Message one', 16.64),
        'Q03': at('two a', 45.38),
        'Q04': at('Message 3', 72.72),
        'Q05': at('Quick pause', 100.2),
        'Q06': at('Okay back', 110.74),
        'Q07': at('Message five', 152.3),
        'Q08': at('But now', 170.82),
        'Q09': at('So here', 203.1),
        'Q10': at('So your', 229.02),
        'Q11': round(END, 3),
    }
    order = [s[0] for s in SEQS]
    seqs = [{'id': sid, 'title': title, 'start': st[sid], 'end': (st[order[k + 1]] if k + 1 < len(order) else TOTAL)}
            for k, (sid, title) in enumerate(SEQS)]
    seq_of = lambda t: [s['id'] for s in seqs if s['start'] <= t + 1e-6][-1]
    B, D, C = [], [], []
    def bed(name, seq, t0, t1, p=None): B.append({'seq': seq, 'name': name, 't0': t0, 't1': t1, 'p': p or {}})
    def duck(seq, t0, t1, level): D.append({'seq': seq, 't0': t0, 't1': t1, 'level': level})
    def add(name, t, x=None, **p): C.append((name, round(t, 3), x, p))

    # ---- beds (the music's beds per chapter; the sound map's timeline decides what plays) and the Engine's ducks ----
    bed('music_comedy_a', 'Q01', 0.0, at('Message one', 16.64))
    bed('music_comedy_a', 'Q02', at('Message one', 16.64), at('two a', 45.38))
    bed('dawn_birds', 'Q02', at('six in', 18.0), at('It is', 20.84), {'level': -26})
    bed('music_comedy_b', 'Q03', at('two a', 45.38), at('Message 3', 72.72))
    bed('music_comedy_a', 'Q04', at('Message 3', 72.72), at('Quick pause', 100.2))
    bed('music_comedy_b', 'Q05', at('Quick pause', 100.2), at('Okay back', 110.74))
    bed('music_comedy_b', 'Q06', at('Okay back', 110.74), at('Message five', 152.3))
    bed('kitchen_room', 'Q06', at('Then there', 125.06), at('Then she', 131.08), {'level': -28})
    bed('music_comedy_a', 'Q07', at('Message five', 152.3), at('But now', 170.82))
    bed('clock_tick_loop', 'Q07', at('four minutes', 155.74), at('wait You', 157.5, 0.1), {'level': -22})
    bed('music_turn', 'Q08', at('But now', 170.82), at('So here', 203.1))
    bed('music_tender', 'Q09', at('So here', 203.1), at('So your', 229.02))
    bed('music_close', 'Q10', at('So your', 229.02), TOTAL)
    duck('Q02', at('six in', 18.0), at('It is', 20.84), -6)
    duck('Q04', at('says have', 94.82, 0.54), at('emergency Quick', 98.62, 0.6), -10)
    duck('Q05', at('Quick pause', 100.2), at('If your', 101.02), -8)
    duck('Q06', at('Then there', 125.06), at('Then she', 131.08), -8)
    duck('Q07', at('One word', 163.48), at('Okay Four', 164.64, 0.6), -10)
    duck('Q09', at('Keep one', 227.66), at('So your', 229.02), -4)

    # ---- effects: (name, time, x on screen, params) ----
    add('app_welcome', at('discovered WhatsApp', 1.12, 0.25), 0.781)
    add('buzz', at('Your phone', 2.88, 0.1), 0.615)
    add('phone_hop', at('never be', 3.7), 0.615)
    add('phone_hop', at('same again', 4.4), 0.615)
    add('notif_flood', at('again Stay', 4.56, 0.04), 0.615)
    add('sofa_flop', at('with me', 6.12, 0.06), 0.438)
    add('card_fan', at('five messages', 8.42), 0.5)
    add('heartbeat', at('stops your', 11.92, 0.08), 0.5)
    add('heartbeat', at('heart and', 12.54), 0.5)
    add('soft_glow', at('end that', 14.12), 0.703)
    add('msg_card', at('Message one', 16.64, 0.08), 0.313)
    add('msg_in', at('one six', 16.9, 0.64), 0.729)
    add('clock_tick', at('six in', 18.0), 0.656)
    add('buzz', at('buzzes It', 19.76), 0.156)
    add('groan', at('buzzes It', 19.76, 0.5), 0.323)
    add('sparkle', at('sparkling pink', 22.2, 0.1), 0.5)
    add('glitter_fall', at('glitter falling', 24.08), 0.5)
    add('wordart_pop', at('1998 good', 27.88), 0.5)
    add('wordart_pop', at('have a', 30.64), 0.5)
    add('tick', at('you she', 32.9), 0.292)
    add('group_ping', at('family group', 34.2), 0.729)
    add('group_ping', at('group and', 34.44, 0.26), 0.729)
    add('question', at('not sure', 37.02), 0.292)
    add('glitter_fall', at('That man', 38.6), 0.516)
    add('angelic_chord', at('blessed And', 40.04), 0.516)
    add('clock_tick', at('tomorrow it', 41.5), 0.656)
    add('buzz', at('comes again', 42.02), 0.156)
    add('meow', at('cat Message', 43.64), 0.5)
    add('msg_card', at('two a', 45.38, 0.08), 0.313)
    add('msg_in', at('forwarded health', 46.38), 0.729)
    add('card_whoosh', at('warm lemon', 48.42), 0.5)
    add('angelic_chord', at('cures everything', 49.44), 0.5)
    add('sparkle', at('everything Share', 49.84), 0.5)
    add('hearts_float', at('Share with', 51.0), 0.5)
    add('blink_beat', at('Everything Everything', 53.12, 0.545), 0.5)
    add('nod', at('Everything Last', 54.4, 0.1), 0.417)
    add('card_land', at('Last week', 55.6), 0.292)
    add('thunder_small', at('destroys your', 57.2), 0.292)
    add('card_land', at('This week', 58.5), 0.708)
    add('strike', at('cures it', 59.3), 0.292)
    add('sip', at('same phone', 61.16), 0.469)
    add('sip', at('forward And', 62.26, 0.08), 0.469)
    add('scroll', at('And at', 63.42), 0.5)
    add('ominous_sting', at('bad luck', 66.74), 0.5)
    add('cat_hiss', at('luck Mum', 66.98, 0.06), 0.698)
    add('contacts_pop', at('10 people', 70.96), 0.5)
    add('shrink', at('people Message', 71.12, 0.1), 0.5)
    add('msg_card', at('Message 3', 72.72, 0.08), 0.313)
    add('alarm', at('3 This', 72.9, 0.12), 0.313)
    add('msg_in', at('dangerous one', 74.42), 0.729)
    add('msg_in', at('Two words', 75.82), 0.396)
    add('strike', at('question mark', 78.64, 0.3), 0.755)
    add('strike', at('reason no', 79.68, 0.3), 0.755)
    add('strike', at('high just', 80.44, 0.25), 0.755)
    add('thump', at('call me', 81.32, 0.06), 0.396)
    add('thinking_whirr', at('your brain', 83.38), 0.292)
    add('thought_pop', at('someone sick', 85.12), 0.599)
    add('thought_pop', at('the house', 86.14), 0.833)
    add('thought_pop', at('Did I', 87.34), 0.599)
    add('thought_pop', at('Did someone', 88.6), 0.833)
    add('monitor_beeps', at('Your heart', 90.34), 0.5, n=10)
    add('referee_whistle', at('sport You', 91.44), 0.5)
    add('crowd_cheer', at('sport You', 91.44, 0.2), 0.5)
    add('dial', at('You call', 92.6), 0.25)
    add('mobile_ring', at('call she', 92.8, 0.05), 0.75)
    add('pickup', at('picks up', 93.74), 0.75)
    add('deflate', at('That was', 97.24), 0.677)
    add('thud', at('emergency Quick', 98.62, 0.2), 0.677)
    add('freeze_frame', at('Quick pause', 100.2), 0.5)
    add('pause_click', at('pause If', 100.32, 0.03), 0.5)
    add('sparkle', at('glitter rose', 102.64), 0.313)
    add('sticker_pop', at('morning subscribe', 103.86, 0.04), 0.703)
    add('button_press', at('subscribe Then', 104.5, 0.1), 0.703)
    add('ding', at('subscribe Then', 104.5, 0.2), 0.703)
    add('whoosh', at('forward this', 105.84), 0.365)
    add('notify', at('her Do', 106.78), 0.677)
    add('wink_ting', at('bad luck', 109.56), 0.469)
    add('cushion_creak', at('Okay back', 110.74, 0.2), 0.438)
    add('boss_slam', at('final boss', 112.5), 0.5)
    add('boss_rumble', at('boss is', 112.76, 0.2), 0.5)
    add('boss_sting', at('coming Message', 113.2), 0.5)
    add('msg_card', at('four the', 114.6, 0.04), 0.313)
    add('msg_in', at('nine minutes', 117.02), 0.729)
    add('mic_bump', at('with Hello', 118.94, 0.56), 0.5)
    add('mic_bump', at('me Hello', 120.82, 0.8), 0.5)
    add('progress_tick', at('40 seconds', 123.34), 0.5)
    add('kettle_whistle', at('A kettle', 126.5, 0.15), 0.208)
    add('door_slam', at('a door', 127.38, 0.12), 0.885)
    add('door_creak', at('door someone', 127.52, 0.54), 0.885)
    add('rice_bubble', at('asking about', 129.06, 0.2), 0.781)
    add('card_whoosh', at("Your cousin's", 132.72), 0.677)
    add('card_whoosh', at("the neighbor's", 134.02), 0.677)
    add('card_whoosh', at('why you', 135.36), 0.677)
    add('card_whoosh', at('a tomato', 137.06), 0.677)
    add('sparkle', at('still thinking', 139.32), 0.677)
    add('meter_hold', at('six topics', 140.78), 0.651)
    add('tick', at('six topics', 140.78, 0.1), 0.651)
    add('bye_pop', at('bye bye', 146.16), 0.625)
    add('bye_pop', at('bye bye', 146.28), 0.625)
    add('bye_pop', at('bye bye', 146.38), 0.625)
    add('bye_pop', at('bye bye', 146.54), 0.625)
    add('bye_pop', at('bye That', 146.66), 0.625)
    add('chat_flurry', at('bye That', 146.66, 0.292), 0.5)
    add('fast_forward', at('a minute', 148.0), 0.5)
    add('alarm_short', at('call me', 150.78), 0.729)
    add('msg_card', at('Message five', 152.3, 0.08), 0.313)
    add('typing_blip', at('Mum is', 153.46), 0.729)
    add('timer_ding', at('wait You', 157.5), 0.729)
    add('cushion_creak', at('You sit', 158.16, 0.1), 0.438)
    add('suspense_riser', at('Whatever it', 159.18), 0.5)
    add('drum_roll', at('And finally', 161.78), 0.5, until=at('Okay Four', 164.64, 0.0))
    add('msg_in', at('Okay Four', 164.64), 0.5)
    add('deflate', at('Four minutes', 166.04), 0.438)
    add('sad_trombone', at('letters Mum', 167.44), 0.438)
    add('keyboard_delete', at('Mum what', 168.46, 0.1), 0.5, until=at('delete But', 169.74, 0.362))
    add('send_whoosh', at('delete But', 169.74, 0.512), 0.5)
    add('card_land', at('translate Because', 171.72), 0.5)
    add('soft_chimes', at('hiding in', 174.38), 0.5)
    add('flip', at('means I', 177.08), 0.693)
    add('flip', at('means please', 180.42), 0.693)
    add('flip', at('means I', 183.84), 0.693)
    add('flip', at('means I', 188.7), 0.693)
    add('tap', at('world at', 194.36), 0.5)
    add('pen_scratch', at('at her', 194.96), 0.5)
    add('tap', at('reach you', 196.1), 0.5)
    add('gather_whoosh', at('Every glittery', 197.0), 0.5)
    add('heart_glow', at('I am', 200.96), 0.5)
    add('card_land', at('Three small', 204.7), 0.292)
    add('card_land', at('small things', 204.94, 0.04), 0.5)
    add('card_land', at('things One', 205.2, 0.06), 0.708)
    add('tap', at('heart It', 208.16), 0.526)
    add('heart_pop', at('heart It', 208.16, 0.05), 0.526)
    add('family_aww', at('will tell', 210.14, 0.08), 0.5)
    add('msg_in', at('call me', 213.48), 0.599)
    add('dial', at('call her', 214.2, 0.1), 0.5)
    add('ringback', at('her first', 214.44, 0.16), 0.5)
    add('pickup', at('ask what', 215.46), 0.75)
    add('soft_gasp', at('surprised 3', 217.04), 0.5)
    add('record_start', at('voice note', 219.6, 0.1), 0.5)
    add('record_stop', at('It does', 220.82), 0.5)
    add('heartbeat_soft', at('It just', 222.38), 0.5)
    add('scroll', at('looking for', 225.66), 0.5)
    add('star_ting', at('Keep one', 227.66, 0.1), 0.625)
    add('soft_pop', at('roses lemons', 232.48), 0.5)
    add('soft_pop', at('roses lemons', 232.48, 0.15), 0.5)
    add('soft_pop', at('lemons and', 232.78), 0.5)
    add('soft_pop', at('and call', 233.4), 0.5)
    add('soft_pop', at('call me', 233.54, 0.21), 0.5)
    add('soft_pop', at('me And', 233.78, 0.22), 0.5)
    add('hug_rustle', at('you would', 234.6, 0.06), 0.438)
    add('card_drop', at('Drop it', 240.42), 0.677)
    add('card_drop', at('collecting them', 241.42), 0.677)
    add('whoosh_soft', at('See you', 242.6), 0.365)
    add('msg_in', round(END + 2.73, 3), 0.219)

    cues = []
    for n, t, x, p in sorted(C, key=lambda c: c[1]):
        k = min(range(len(W)), key=lambda i: abs(W[i]['t0'] - t))
        cues.append({'t': t, 'name': n, 'seq': seq_of(t), 'x': x, 'word': W[k]['w'], 'word_t': W[k]['t0'], 'p': p})
    sheet = {'about': 'audio/cues_draft.json, written by tools/cues_draft.py from design/SEQUENCES.md under the Engine cue names, used when out/cuesheet.json is missing',
             'total': TOTAL, 'narration_end': W[-1]['t1'], 'seqs': seqs, 'beds': B, 'cues': cues, 'silences': [], 'ducks': D}
    json.dump(sheet, open(os.path.join(ROOT, 'audio', 'cues_draft.json'), 'w'), indent=1)
    names = {}
    for c in cues: names[c['name']] = names.get(c['name'], 0) + 1
    print(f"{TOTAL} s, {len(seqs)} seqs, {len(B)} beds, {len(D)} ducks, {len(cues)} cues -> audio/cues_draft.json")
    print('cues: ' + ' '.join(f'{k}({v})' for k, v in sorted(names.items())))


if __name__ == '__main__':
    main()
