#!/usr/bin/env python3
"""The shot plan. The words and their times come from script/script.json; this file says what is seen on each row.

    python3 script/tools/shots.py            # writes design/shotplan.json and design/SHOTPLAN.md, checks itself

A row's shots share its time by weight. Places are scenes/stages/<place>.py, cameras their CAMERAS. "state" is the light and
time of day that place has to offer. "who" are the people of scenes/cast, always from behind or hands. "real" is footage or the
real photograph; "alt" is what stands there if the footage never comes."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
S = {
# ------------------------------------------------------------------------------------------------ the opening
'0.01': [(1, 'hospital_bay', 'him', 'night', 'student', 'Through the gap in the curtain: his back on the trolley, the phone lighting the cloth. Over him the clock, 3.35.', 'push 5%')],
'0.02': [(1, 'evidence_table', 'owner_phone', 'lamp', '', "The owner's phone, face up on the dark oak. It lights. The whole message arrives as it is read, and we stop on “thank you”.", 'slow drift right')],
'0.03': [(1, 'photo', 'first', 'gold', '', 'Her photograph, whole, lying in gold light.', 'push 3%')],
'0.04': [(1, 'shared_hall', 'landing', 'police', 'officer_a', "The landing from two steps down: a shut door with white light under it, an officer's back.", 'rise 4%')],
'0.05': [(.5, 'student_room', 'wall', 'tv', '', 'Television light going over a bare wall. We never see what is on.', 'still, the light moves'),
         (.5, 'her_kitchen', 'phone', 'night', '', 'Hard cut to gold: a phone on a kitchen table, dark. A place is still set.', 'push 3%')],
'0.06': [(1, 'her_kitchen', 'phone', 'night', '', "The same shot goes on. The officer's words and their sound wave over a phone that isn't ringing.", 'push goes on')],
'0.07': [(1, 'drive_night', 'title', 'mist', '', 'Her car from low by the kerb on a damp street: mist on the windows, gold in the glass. His rented car, small and dull red, is only a shape behind it. The title sits small and low.', 'track left 6%')],
# ------------------------------------------------------------------------------------------------ 1 Maria
'1.01': [(1, 'photo', 'name', 'gold', '', 'Her photograph again, closer to the paper, her name set beside it in small quiet type.', 'slide 3%')],
'1.02': [(.55, 'her_kitchen', 'cups', 'dusk', '', 'Two cups on the same table at the end of an afternoon, steam, a thread of smoke from a saucer.', 'push 4%'),
         (.45, 'her_kitchen', 'cups_close', 'dusk', '', 'Lower and closer: the two cups against the window as the blue comes up outside.', 'drift left')],
'1.03': [(1, 'her_kitchen', 'cups_close', 'dusk', '', 'The same shot goes on. The steam thins out.', 'drift goes on')],
'1.04': [(1, 'her_kitchen', 'maria_window', 'dusk', 'maria', 'Maria from behind at the window, her hair down her back, the lamp beside her.', 'push 4%')],
'1.05': [(.26, 'her_kitchen', 'place', 'dusk', '', 'The table set for two, one plate turned over another.', 'push 2%'),
         (.34, 'romania_table', 'window', 'blue hour', '', 'Snow coming down past a small-paned window, a candle in front of it.', 'still, the snow moves'),
         (.4, 'romania_table', 'wide', 'blue hour', '', 'The table behind it, laid for a family, candles lit. Nobody has come yet.', 'pull back 5%')],
'1.06': [(.6, 'suitcase_hall', 'coat_on', 'night', 'maria', 'Maria from behind in the hall: the camel coat already on, she lifts her hair out over the scarf.', 'push 3%'),
         (.4, 'suitcase_hall', 'door_open', 'night', 'maria', 'The door open on a damp blue street, her back in the gold of the hall. The suitcase stays where it is.', 'still')],
'1.07': [(1, 'her_kitchen', 'partner_window', 'night', 'partner', 'Her partner from behind at the gold window.', 'push 3%')],
'1.08': [(.45, 'drive_night', 'upstairs', 'mist', '', 'The house from across the road: one dark window upstairs, another car already in the driveway.', 'push 3%'),
         (.55, 'drive_night', 'arrive', 'mist', '', "Headlights swing over the brick and stop. They go out. We don't see her get out.", 'still, the light moves')],
# ------------------------------------------------------------------------------------------------ 2 A student
'2.00': [(1, 'student_room', 'wall', 'tv', '', "Blue television light crossing a wall. The chapter's name in it.", 'still, the light moves')],
'2.01': [(1, 'student_room', 'him', 'tv', 'student', 'Him from behind, half the height of the picture. The light slides over his shoulders.', 'push 3%')],
'2.02': [(.5, 'student_room', 'arm', 'tv', 'student', 'Closer: a sleeve, the arm of a chair, the light changing on it.', 'drift right'),
         (.5, 'student_room', 'shelf', 'tv', '', 'A plain shelf of ordinary things with the same light going over them.', 'drift right')],
'2.03': [(1, 'drive_night', 'neighbours', 'evening', '', "A row of houses. Four windows with the same moving light. They go dark one by one. One doesn't.", 'still, the windows change')],
'2.04': [(.55, 'teaching_lab', 'him', 'day', 'student', 'A teaching lab in cold daylight: many stools, one of them taken. His back is small.', 'track 6%'),
         (.45, 'teaching_lab', 'bench', 'day', '', 'Along the bench: a row of microscopes, the tubes coming on one after another.', 'track goes on')],
'2.05': [(1, 'student_room', 'day', 'day', '', "His room by day: a mug, a duvet, a rucksack. It could be anybody's.", 'drift left')],
'2.06': [(1, 'evidence_table', 'sheet_decision', 'lamp', '', 'A plain sheet with one line on it. The lamp moves along the words: “murder a stranger without getting caught”.', 'the light moves')],
'2.07': [(1, 'evidence_table', 'face_down', 'lamp', 'hand', 'A phone on the oak. A hand turns it face down and leaves.', 'still')],
'2.08': [(.68, 'lockers', 'wide', 'night', 'student', 'A dark corridor of plain doors, nobody in it. The lamps wake one after another, away from us, as if someone were passing under them. The last one finds him far down, still, his back to us, at his door.', 'still, the lamps move'),
         (.32, 'lockers', 'door', 'night', '', 'A metal door comes down. Nothing is said over it.', 'still')],
'2.10': [(1, 'student_room', 'wall', 'tv', '', 'The light on the wall stops dead, as if somebody had pressed pause.', 'still')],
'2.11': [(1, 'real', 'judge_5', '', '', 'The judge, filmed in court. His words and their sound wave.', '', 'court', 'bench')],
'2.12': [(.5, 'evidence_table', 'calendar', 'lamp', '', 'A paper calendar. The lamp moves to the 20th.', 'the light moves'),
         (.5, 'drive_night', 'grey', 'afternoon', '', 'The house on a grey afternoon, the driveway empty.', 'push 4%')],
'2.13': [(1, 'plain_room', 'back_out', 'afternoon', '', 'A plain bedroom: a made bed, a lamp, a curtain. The camera backs out of the door, and the door closes.', 'pull back, door closes')],
'2.14': [(.5, 'shared_hall', 'door_line', 'evening', '', 'The same door, shut, a line of light under it.', 'still'),
         (.5, 'her_kitchen', 'phone_lights', 'night', '', 'Her kitchen. The phone on the table lights up, the one cold light in the gold.', 'push 3%')],
'2.15': [(.5, 'her_kitchen', 'maria_reaches', 'night', 'maria', 'Maria from behind at the table, her hand on the phone. The lamp is on her hair.', 'push 3%'),
         (.5, 'drive_night', 'step', 'mist', '', "On “a stranger's door”: the front door of the house from the path, a small porch light, nobody.", 'push 2%')],
'2.17': [(.65, 'drive_night', 'car_sharp', 'mist', '', 'Her car, sharp. The house behind it out of focus.', 'push 3%'),
         (.35, 'drive_night', 'far_window', 'mist', '', 'Past the roof of the car, far off between the houses, one gold window.', 'focus goes to it')],
'2.18': [(1, 'drive_night', 'glass', 'mist grows', '', 'Mist climbs her windscreen. The gold in the glass stays.', 'the mist moves')],
'2.19': [(1, 'shared_hall', 'front_door', 'night', '', 'The hall from inside. The front door is swinging shut. Nobody, and we never show a wound.', 'still, the door moves')],
'2.20': [(1, 'pavement', 'empty', 'one in the morning', '', 'An empty road under a street lamp, a hedge moving in the wind.', 'push 3%')],
'2.21': [(1, 'pavement', 'hedge', 'one in the morning', '', 'The hedge. His own voice, its words and its sound wave. Nothing comes out of it.', 'still, the leaves move')],
'2.22': [(1, 'evidence_table', 'owner_phone', 'lamp', '', "The owner's phone again: 1.05am, and only the words we have, “at least 2 or 3 days”.", 'slow drift right')],
'2.23': [(.3, 'her_kitchen', 'phone', 'night', '', 'On “missing”: the dark phone on her table.', 'push 2%'),
         (.3, 'teaching_lab', 'stool', 'day', '', 'On “student”: his stool in the lab, empty.', 'push 2%'),
         (.4, 'drive_night', 'upstairs', 'mist', '', 'On “the house”: the house from across the road, quiet, its windows dark.', 'push 2%')],
'2.24': [(1, 'real', 'bodycam_a', '', '', "The police's own film, as it is. Where it goes close on his hand, we only hear it.", '', 'pavement', 'police')],
'2.25': [(1, 'real', 'bodycam_b', '', '', 'It goes on after a cut you can see. We have heard the last sentence before.', '', 'pavement', 'police')],
'2.26': [(1, 'real', 'bodycam_c', '', '', 'The police film ends here.', '', 'pavement', 'police')],
'2.27': [(.5, 'hospital_bay', 'nurse', 'night', 'nurse,student', 'A nurse from behind, her hand still on the curtain she has just drawn. The cloth swings and settles. Past her, his back is a quarter of the picture.', 'the curtain settles'),
         (.5, 'hospital_bay', 'him', 'night', 'student', 'The first shot of the film again, from further away. The clock is bigger than he is.', 'push 3%')],
'2.28': [(1, 'shared_hall', 'landing', 'police', 'officer_a', "The picture from the opening: the shut door, the white light under it, an officer's back. He thinks he's going back there.", 'still')],
'2.29': [(.5, 'student_room', 'chair', 'tv goes off', '', 'The light on his wall clicks off. An empty chair, a street lamp through the blind.', 'still'),
         (.25, 'hospital_bay', 'clock', 'night', '', 'The hospital clock, full frame.', 'still'),
         (.25, 'her_kitchen', 'clock', 'night', '', 'Match cut: a kitchen clock the same size in the same place, gold, at ten fifteen.', 'still')],
# ------------------------------------------------------------------------------------------------ 3 the same night
'3.00': [(1, 'her_kitchen', 'wide', 'night', '', "Her kitchen, the gold lamp, a place still set. The chapter's name.", 'push 4%')],
'3.01': [(1, 'her_kitchen', 'ceiling', 'night', '', 'Headlights cross the kitchen wall and ceiling, and are gone.', 'still, the light moves')],
'3.02': [(1, 'her_kitchen', 'phone', 'night', '', 'The phone on the table. Nothing happens to it. Two seconds more of nothing after the words.', 'push 2%')],
'3.03': [(1, 'her_kitchen', 'partner_stands', 'night', 'partner', 'Her partner from behind, on his feet now, the phone at his ear, the set table in front of him.', 'push 3%')],
'3.04': [(1, 'friend_room', 'friend', 'night', 'friend', 'Her friend from behind, a big cardigan, one lamp, a phone at her ear.', 'push 4%')],
'3.05': [(.55, 'friend_room', 'past', 'night', 'friend', 'She keeps her back to us. The camera goes past her to the dark window.', 'slide past 8%'),
         (.45, 'evidence_table', 'no_time', 'lamp', '', 'The record. A gold pin goes in, and the slip of paper on it is blank.', 'the pin goes in')],
'3.06': [(1, 'drive_night', 'car_back', 'mist', '', 'The back of her car in the dark. The plate is too dim to read.', 'push 3%')],
'3.07': [(1, 'her_kitchen', 'from_street', 'night', 'partner', 'The kitchen from the street: one lit window, somebody standing in it.', 'push 3%')],
'3.08': [(.3, 'real', 'detective', '', '', 'The detective, if the recording is hers on film; her words and their sound wave.', '', 'her_kitchen', 'from_street'),
         (.3, 'her_kitchen', 'place', 'night', '', 'The place still set: a plate turned over another plate to keep it warm.', 'push 2%'),
         (.4, 'drive_night', 'glass_gold', 'mist', '', 'On “she had been killed at that location”: her car, mist on the glass, gold in it.', 'push 2%')],
'3.08b': [(1, 'evidence_table', 'three_phones', 'lamp', '', 'Three plain phones in a row. The first lights, white: him. The second lights, gold: her friend. On “the third” the last one wakes, gold.', 'track right 8%')],
'3.09': [(1, 'shared_hall', 'key', 'night', '', 'The front door from inside. A key turns in it.', 'still, the lock moves')],
'3.10': [(1, 'shared_hall', 'guest', 'night', 'guest', 'The guest from behind at the foot of the stairs, coat on, standing still. We see his back, never what he sees.', 'push 3%')],
'3.11': [(.55, 'drive_night', 'step', 'mist', 'guest', "The guest from behind on the front step, his breath in the damp air, the phone's light on his sleeve.", 'the breath moves'),
         (.45, 'shared_hall', 'mat', 'night', '', 'The dark hall from inside. A key drops on the mat and lies still.', 'still, the key falls')],
'3.12': [(1, 'evidence_table', 'owner_picks_up', 'lamp', 'hand', "The third phone lights and shakes on the oak. It doesn't ring. A hand picks it up.", 'the phone moves')],
'3.13': [(1, 'drive_night', 'officers', 'blue', 'officer_a,officer_b', 'Two officers from behind at the front door. The camera stays in the street.', 'push 2%')],
'3.14': [(1, 'drive_night', 'glass_gold', 'blue', '', 'Her car. Blue light goes round the brick, and the gold in the glass stays.', 'still, the light moves')],
'3.15': [(1, 'drive_night', 'officer_car', 'blue', 'officer_a', 'Her car from behind. A navy jacket with silver bands stops beside it.', 'push 2%')],
'3.16': [(1, 'evidence_table', 'two_pins', 'lamp', '', 'Two gold pins side by side: the blank slip, and 2.40am.', 'slide 3%')],
'3.16b': [(1, 'her_kitchen', 'phone', 'night', '', 'Her kitchen table. The phone, still dark. We stay on it after the words.', 'push 2%')],
'3.17': [(.5, 'drive_night', 'every_window', 'blue', '', 'Every window of the house lit, a patrol car outside.', 'pull back 4%'),
         (.5, 'evidence_table', 'owner_reads', 'lamp', 'hand', "The owner's phone in the owner's hand, the right way up for the person reading it: “thank you”.", 'push 3%')],
'3.18': [(1, 'hospital_bay', 'clock_342', 'night', '', 'The hospital clock: 3.42.', 'still')],
'3.19': [(1, 'real', 'arrest', '', '', "The police's own film of the arrest. Patients and staff are kept out of it.", '', 'hospital_bay', 'corridor_police')],
'3.20': [(1, 'evidence_table', 'custody', 'lamp', '', 'His police photograph as it is, small, one paper among others, at the edge of the light.', 'slide past it')],
'3.22': [(.5, 'evidence_table', 'threads', 'lamp', '', 'The whole record from above: his white pins in a row, four gold ones under them, the thread pulled tight at 3.42.', 'rise 6%'),
         (.5, 'evidence_table', 'gold_row', 'lamp', '', 'Close along the gold row. The lamp goes from pin to pin, one for each of the four as they are named.', 'track right 6%, the light moves')],
'3.23': [(1, 'her_kitchen', 'phone_him', 'night', 'partner', 'The picture from the opening, the dark phone and the set place. This time there is somebody in it.', 'push 3%')],
# ------------------------------------------------------------------------------------------------ 4 twelve pages
'4.00': [(1, 'evidence_table', 'twelve', 'lamp', '', "Twelve pages, closed, squared up under the lamp. The chapter's name.", 'push 3%')],
'4.01': [(1, 'evidence_table', 'turn_1', 'lamp', 'hand', 'A hand lifts the cover sheet. From here, every line about him turns a page.', 'the page turns')],
'4.04': [(.45, 'drive_night', 'morning', 'low gold sun', '', 'The same street in low winter sun. Police tape moves in the wind. The driveway is out of the frame.', 'track 5%'),
         (.55, 'drive_night', 'flowers', 'low gold sun', '', 'A low wall: a pot of flowers, a clear folder with cards in it. Nobody can read them.', 'push 3%')],
'4.05': [(.5, 'pavement', 'hedge', 'winter day', '', 'On his first story: the same hedge in plain daylight. There is nothing in it.', 'push 3%'),
         (.5, 'court', 'wide', 'winter day', '', 'On his second: an empty courtroom, tall cold windows.', 'push 5%')],
'4.06': [(1, 'evidence_table', 'sheet_protect', 'lamp', '', 'A plain sheet with one line on it: “attempts to protect herself”.', 'the light moves')],
'4.07': [(.45, 'court', 'door', 'winter day', '', 'The small door behind the dock, open on a dark stair.', 'push 3%'),
         (.55, 'evidence_table', 'sheet_homicide', 'lamp', 'hand', 'A plain sheet with his words to the psychiatrist. It turns.', 'the page turns')],
'4.08': [(.34, 'court', 'reports', 'winter day', '', "Two bound reports on the judge's bench, plain covers.", 'slide 4%'),
         (.26, 'court', 'bench', 'winter day', '', 'The bench and the clock over it, dust in the light.', 'push 4%'),
         (.4, 'student_room', 'wall', 'day', '', 'On “the decision to kill was his own”: his room in plain daylight, the wall bare where the television light used to be.', 'still')],
'4.10': [(.55, 'court', 'dock', 'winter day', '', 'The dock, empty. The light goes off the glass.', 'still, the light moves'),
         (.45, 'evidence_table', 'folder', 'lamp', 'hand', 'A hand closes the folder on him.', 'the folder closes')],
'4.02': [(1, 'evidence_table', 'monitor', 'lamp', 'hand', 'The far end of the table. A small screen is switched on. It stands turned away from us.', 'push 3%')],
'4.03': [(1, 'evidence_table', 'monitor_voice', 'lamp', '', 'The back of the small screen, its light on the oak. We hear it and never see him: his two words, then the question, with their words and their sound wave. Half a second of nothing.', 'still')],
'4.12': [(1, 'suitcase_hall', 'hook', 'morning', '', "Hard cut to gold. Maria's hall in the morning: the hook where her coat was.", 'push 3%')],
'4.12b': [(1, 'suitcase_hall', 'parcel', 'morning', '', 'On the shelf under it, a parcel in brown paper, ready to go.', 'push goes on')],
'4.13': [(1, 'suitcase_hall', 'case', 'morning', '', 'The suitcase by the door. Two seconds of nothing after the words.', 'push goes on')],
'4.14': [(1, 'evidence_table', 'slips', 'gold window', '', 'A hundred and seventy-four blank slips of paper, one for every headline, until they cover the oak. Twenty-nine of them catch the gold.', 'the slips fall, the light moves')],
'4.15': [(1, 'evidence_table', 'this_film', 'gold window', '', 'One more phone is laid on the table. On it is the first shot of this film.', 'push 4%')],
'4.16': [(1, 'evidence_table', 'dark_glass', 'gold window', '', "The phone goes dark. In the black glass there's a gold window.", 'focus goes to it')],
'4.18': [(1, 'evidence_table', 'page_six', 'gold window', '', 'The foot of a page: 6 of 12.', 'still')],
'4.19': [(.27, 'real', 'judge_32', '', '', 'The judge for the first words.', '', 'evidence_table', 'page_six'),
         (.22, 'romania_table', 'window', 'evening', '', 'On “Romania”: snow at a window.', 'still, the snow moves'),
         (.24, 'romania_table', 'wide_two', 'evening', '', 'The Christmas table, lit, and now laid for two. Nobody sits at it.', 'push 4%'),
         (.27, 'romania_table', 'place', 'evening', '', 'On “her father”: one of the two places, close, a glass, folded cloth, candlelight.', 'push 3%')],
'4.20': [(1, 'romania_table', 'candle', 'evening', '', 'The table, closer. Nobody. A candle moves.', 'push 2%')],
'4.21': [(1, 'romania_table', 'chair', 'evening', '', 'The other chair, with a place laid in front of it. Nothing is said for five seconds.', 'push 2%')],
'4.17': [(1, 'photo', 'tune', 'gold', '', 'Her photograph, whole and unaltered, in gold light.', 'still')],
'4.22': [(1, 'photo', 'tune', 'gold', '', 'Her photograph, held, to the last note of the tune.', 'still')],
'4.23': [(1, 'romania_table', 'wide_two', 'night', '', 'The table, later. One candle left. Only the sound of the room.', 'still, the candle moves')],
}
def main():
    d = json.load(open(f'{ROOT}/script/script.json', encoding='utf8')); t = 0; out = []; need = {}
    rows = [r['id'] for r in d['rows']]; miss = [r for r in rows if r not in S]; extra = [r for r in S if r not in rows]
    m = lambda s: '%d:%04.1f' % (int(s) // 60, s % 60)
    md = ['# Shot plan', '', 'Made from `script/script.json` and `script/tools/shots.py`; change those, not this page. Shots %d, %s.', '']
    for r in d['rows']:
        if r.get('chapter_start'): md += ['', '## ' + r['chapter_start'], '', '| Shot | At | Lasts | Place | Camera | Light | Who | Seen | Moves |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
        sh = S.get(r['id'], []); W = sum(x[0] for x in sh) or 1; u = t
        for i, x in enumerate(sh):
            sec = round(r['sec'] * x[0] / W, 2); sid = r['id'] + 'abcdef'[i]
            e = dict(id=sid, row=r['id'], t=round(u, 2), sec=sec, place=x[1], cam=x[2], state=x[3], who=[w for w in x[4].split(',') if w], see=x[5], move=x[6])
            if len(x) > 7: e['alt'] = dict(place=x[7], cam=x[8])
            out.append(e); u += sec
            for pl, cm, st in [(x[1], x[2], x[3])] + ([(x[7], x[8], 'if the footage never comes')] if len(x) > 7 else []): need.setdefault(pl, {}).setdefault(cm, set()).add((st, x[4] if pl == x[1] else ''))
            md.append('| %s | %s | %.1f | %s | %s | %s | %s | %s | %s |' % (sid, m(e['t']), sec, x[1], x[2], x[3], x[4].replace(',', ', '), x[5], x[6]))
        t += r['sec']
    md[2] = md[2] % (len(out), '%d:%02d' % (int(t) // 60, int(t) % 60))
    md += ['', '## What each place has to offer', '', '| Place | Camera | Light and people |', '| --- | --- | --- |']
    for pl in sorted(need):
        for cm in sorted(need[pl]): md.append('| %s | %s | %s |' % (pl, cm, '; '.join(sorted((a + (' (' + b.replace(',', ', ') + ')' if b else '')).strip() for a, b in need[pl][cm]))))
    json.dump(dict(name='never-fiction', shots=out), open(f'{ROOT}/design/shotplan.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    open(f'{ROOT}/design/SHOTPLAN.md', 'w', encoding='utf8').write('\n'.join(md) + '\n')
    long = [(e['id'], e['sec']) for e in out if e['sec'] > 7.5 and e['place'] != 'real']; short = [(e['id'], e['sec']) for e in out if e['sec'] < 1.7]
    print(len(out), 'shots', m(t), '| rows without a picture:', miss, '| pictures without a row:', extra); print('longer than 7.5 s:', long); print('shorter than 1.7 s:', short)
    print({k: len(v) for k, v in sorted(need.items())}); same = [(a['id'], b['id']) for a, b in zip(out, out[1:]) if (a['place'], a['cam']) == (b['place'], b['cam'])]; print('same camera twice running:', same)
if __name__ == '__main__': main()
