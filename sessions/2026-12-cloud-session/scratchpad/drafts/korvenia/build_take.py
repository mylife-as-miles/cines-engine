import json, re
from pathlib import Path
D = Path('/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/drafts/korvenia')

CU_UNUSED = "the close-up of the First Frame: 85 mm, level at her seated eye height, locked; she in the left third facing screen right, the horn from the right just below her lips, the great window soft behind."

take = {
 "title": "CROWNFALL: PRINCES WITHOUT KINGDOMS · KORVENIA · SHOTS 02, 05, 11, 14, 17",
 "format": "5 shots with cuts. 24 seconds, 21:9, 24 fps. Photoreal live action, spoken in English by a recorded voice only. Begins on the First Frame. Opens mid-action. No title card.",
 "scene_intent": "A woman of sixty-five plays an old recording of one man's voice and keeps time with her wedding band on the brass horn. His laugh ages over three takes. On the last groove she stops her tap a hair short and answers with one low note of her own.",
 "global_locks": {
  "identities": {
   "LOVER": {
    "name": "THE LOVER, about sixty-five, left third of frame, three-quarter profile facing screen right, eyes lowered to the horn. She never speaks.",
    "face": "Exactly as in the First Frame: long oval face, high cheekbones, hooded eyes, small moles on the lamp-side cheekbone, lined unretouched skin.",
    "hair_and_dress": "Exactly as in the First Frame: silver-threaded braids coiled at the back, one loose braid by the ear at screen left; umber wool, soft pleated ivory collar; no other jewellery. On the left ring finger one plain worn gold band with a small nick in its top edge.",
    "wardrobe_override": "none"
   }
  },
  "location": "The Korvenia listening room exactly as in the First Frame: dark stone; she sits at the round table; the gramophone's brass horn enters from screen right; behind her the colossal round stone window and the eclipsed sun in a night sky. The camera stays on the room side of the table.",
  "props_and_state": "The gramophone runs; its horn carries an old recording of one man. The band's edge rests on the horn's brass lip at the start. The nick stays on top of the band, at twelve o'clock, in every shot; the band never spins. Nothing else moves."
 },
 "movie_color": {
  "palette": "Brown-black shadow, umber, lamp gold, ivory, one cold violet. Never neon, never teal-and-orange.",
  "light": "One plan, two sources. Key: an oil lamp low at screen right, out of frame, warm gold, weak; it reaches her near cheek, lips, left hand and the brass, and dies before the far side of her face. The eclipse behind her gives only a violet edge on braids and shoulder. No daylight, nothing from above or from the camera's side, no fill.",
  "camera_package": "Large-format digital cinema camera printed to film, spherical primes, 85 mm close-ups and a 100 mm insert, level, locked. Shallow focus; the window still reads as one great stone circle. Fine grain, unretouched skin.",
  "grammar": "A face held at the threshold of a reaction. One small object gathers tension by being touched, then withheld. Every cut lands on stillness."
 },
 "voice_dna": {
  "LOVER": "About sixty-five, a low warm alto worn soft. Her only vocal sound is a hum through closed lips: one low sustained note, quiet, close, dry, steady, no vibrato, no words.",
  "REC_MAN": "One man, never seen, heard only as an old recording from the horn: the same voice at three ages. At twenty-five a light baritone, quick, teasing, a bright laugh. At forty-five the same timbre lower and slower, the laugh in his chest. At seventy thin, short of breath, the laugh a breathy chuckle. Plain soft English, warm. Small and boxed by the horn, under hiss; never clean."
 },
 "audio_design": "No background music. Immersive environmental sound design only. A small stone room at night, near silent. The one strong source is the gramophone at screen right: the recorded man's speech and laugh from the horn under surface hiss. The hiss changes with each take of the record: bright in shot 02, darker in shot 05, thin and worn in shot 11, bare in shot 14, the run-out tick in shot 17. Close sounds: gold on brass, a dry tick; her breath through her nose. Her hum in shot 17 is live, close and dry. The recording carries speech and laughter only: no singing, no humming, no instruments.",
 "first_frame": "Close-up, 85 mm. She is in the left third in three-quarter profile facing screen right. The brass horn enters from the right, its lip just below her lips. Her left hand is raised, the edge of the nicked band resting on the brass lip. Eyes lowered to the horn, lips closed on a held-back smile. Lamp gold from low right, a violet edge on her braids, the window soft behind. The clip continues from it without a jump.",
 "timeline": [
  {
   "seconds": [0.00, 5.50], "shot": "02",
   "cam": "Cut to nothing: open on the close-up of the First Frame: 85 mm, level at her seated eye height, locked; she in the left third facing screen right, the horn from the right just below her lips, the window soft behind.",
   "block": "Left hand raised, the band's edge on the brass lip, a hand's width from her mouth.",
   "act": "0.00-0.60 still. 0.70 her ring finger lets the band tick once on the brass. 2.20-2.90 her closed lips shape the end of the joke just before he says it, soundless. 3.10-4.40 as he laughs she presses her lips and bites her own laugh back; her cheek lifts, a short breath leaves her nose. 4.50-5.50 still.",
   "dialogue": [{"at": 1.30, "until": 3.00, "who": "REC_MAN", "line": "That ring's louder than you are.", "delivery": "Young, quick, teasing, from the horn."}],
   "sfx": "Bright hiss from the horn. 0.70 one tick of gold on brass. 3.10-4.40 his young laugh from the horn, breaking upward.",
   "state_out": "Band resting on the brass, nick on top. Lips pressed, eyes on the horn. Still."
  },
  {
   "seconds": [5.50, 10.00], "shot": "05",
   "cam": "Cut to a tighter close-up, 85 mm, same height and side, locked: her mouth and chin upper left, her left hand and the brass lip centre, the nick sharp on top of the band.",
   "block": "Hand and horn as before. Only her thumb moves.",
   "act": "5.50-6.00 still. 6.10 the needle skips; she does not react. 8.00-9.00 her left thumb slides up the band and settles on the nick; the band does not turn. 9.00-10.00 still.",
   "dialogue": [{"at": 7.50, "until": 8.70, "who": "REC_MAN", "line": "Still got that ring?", "delivery": "The same voice years deeper, slower, fond, from the horn."}],
   "sfx": "6.10 a soft thump as the needle skips; the hiss turns darker. 6.40-7.30 the same laugh, deeper, from the horn.",
   "state_out": "Thumb resting on the nick, band's edge on the brass. Lips closed. Still."
  },
  {
   "seconds": [10.00, 15.50], "shot": "11",
   "cam": "Cut to the close-up of shot 02: 85 mm, level at her eye height, same side, locked.",
   "block": "As in shot 02. Her thumb has left the band.",
   "act": "10.00-10.60 still, the smile gone. 11.00-12.10 she waits through his failed first try; her eyes close and open. 14.10-14.70 after the line she lifts the band a finger's width above the brass. 14.70-15.50 poised, still.",
   "dialogue": [{"at": 12.30, "until": 14.00, "who": "REC_MAN", "line": "Give us the beat, love.", "delivery": "Old, thin, short of breath, gentle, from the horn."}],
   "sfx": "Thin worn hiss with a slow tick. 11.00-11.60 the old man's first try: a breath and a dry croak, not a word. 11.70-12.10 he breathes again.",
   "state_out": "Band poised a finger's width above the brass, nick on top. Lips closed. Still."
  },
  {
   "seconds": [15.50, 18.50], "shot": "14",
   "cam": "Cut to an insert, 100 mm, level with the brass lip, same side, locked: the horn's lip fills the right half, her left hand the centre, the band sharp, lamp gold on brass and skin, dark behind.",
   "block": "Only the left hand and the horn's lip. Four fingers and a thumb, an old woman's hand.",
   "act": "15.50-16.30 poised, still. 16.50 she taps the band on the brass. 17.13 she taps again, the same weight. 17.40-17.80 the band lifts a finger's width. 17.80-18.50 still.",
   "dialogue": [],
   "sfx": "Bare hiss from the horn, no voice. 16.50 and 17.13 two dry ticks of gold on brass.",
   "state_out": "Band poised a finger's width above the brass, nick on top. Still."
  },
  {
   "seconds": [18.50, 24.00], "shot": "17",
   "cam": "Cut to the close-up of shot 02: 85 mm, level at her eye height, same side, locked.",
   "block": "As in shot 02, the band poised above the brass.",
   "act": "18.50-19.20 still. 19.30 the needle runs off the record; she hears it. 19.70-20.40 she brings the band down for one more tap and stops a hair short of the brass. 20.63-24.00 lips closed, she hums one low sustained note, quietly; her throat moves, her lips tremble with it, her eyes stay lowered. She is still humming on the last frame.",
   "dialogue": [],
   "sfx": "18.50-19.30 bare hiss, then the slow run-out tick, no voice. The tap never lands. 20.63-24.00 her low hum, live and close, alone.",
   "state_out": "Band a hair above the brass, not touching. Lips closed, humming, eyes on the horn."
  }
 ],
 "performance_arc": {
  "LOVER": "Amused and ahead of the joke; stiller with each older voice; at the end she stops the tap short and answers with her breath."
 },
 "structural_logic": "Three ages of one laugh, then a gap. She withholds the tap she has always given and gives a note. The note stands alone.",
 "physics_locks": [
  "A real hand, four fingers and a thumb, light contact with the brass; the band sits snug and never spins or changes shape.",
  "The horn does not move. Skin moves over bone when she presses her lips. No morphing."
 ],
 "audio_locks": [
  "The three recorded lines come from the horn only, each spoken once, exactly as written.",
  "Nobody on screen speaks. Her lips never part. Breaths, laughs and the hum are sounds, not syllables.",
  "No background music.",
  "No added lines, no narrator, no sound without a source.",
  "Dry stone room, close and quiet. The recorded voice stays small in the horn, under hiss."
 ],
 "continuity_locks": {
  "positive": [
   "Face, hair, wool and ivory collar as in the First Frame in every shot.",
   "The nick on top of the band; the band on the left ring finger.",
   "Horn at screen right, window behind her, lamp out of frame; lamp gold from the right and a violet edge from behind, unchanged.",
   "Her eyes lowered to the horn."
  ],
  "negative": [
   "No look into the lens.",
   "No text, captions, subtitles, logos or watermarks.",
   "No cuts except those in the timeline. No fades or dissolves.",
   "No identity drift, wardrobe change or extra people.",
   "No extra hands or fingers, no duplicated objects.",
   "No jump in the light. No glossy commercial look. No skin smoothing.",
   "The recorded man is never seen. No singing or instruments from the horn. No camera move."
  ]
 },
 "generation_priority_order": [
  "1. Her identity as in the First Frame",
  "2. The room and its two lights",
  "3. Performance truth and its timing",
  "4. The hand, the band and its nick",
  "5. Locked camera, five cuts",
  "6. The recorded lines; her hum alone"
 ],
 "final_state": "She has stopped keeping time for a dead voice and sung back. The note is still sounding when we leave her."
}

pretty = json.dumps(take, ensure_ascii=False, indent=1)
txt = json.dumps(take, ensure_ascii=False)
(D / 'TAKE_readable.json').write_text(pretty)
print('pretty', len(pretty))
(D / 'TAKE.json').write_text(txt)

t = json.loads((D / 'TAKE.json').read_text())
tl = t['timeline']
assert tl[0]['seconds'][0] == 0 and tl[-1]['seconds'][1] == 24
for a, b in zip(tl, tl[1:]): assert a['seconds'][1] == b['seconds'][0], (a['shot'], b['shot'])
for w in tl:
    assert w['cam'].startswith('Cut to')
    for d in w['dialogue']:
        assert w['seconds'][0] <= d['at'] < d['until'] <= w['seconds'][1], (w['shot'], d)
def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)
bad = [s for s in strings(t) if '[' in s or ']' in s]
assert not bad, bad
assert t['audio_design'].startswith("No background music. Immersive environmental sound design only.")
assert "No background music." in t['audio_locks']
assert list(t.keys()) == ["title","format","scene_intent","global_locks","movie_color","voice_dna","audio_design","first_frame","timeline","performance_arc","structural_logic","physics_locks","audio_locks","continuity_locks","generation_priority_order","final_state"]
names = re.findall(r'(?i)interstellar|no country|nolan|villeneuve|coen|deakins|persona|dune|whiplash|prestige|blade runner|kubrick|bergman', txt)
print('chars', len(txt), 'windows', [w['seconds'] for w in tl], 'names', names)
print('lines', [d['line'] for w in tl for d in w['dialogue']])

md = """# Korvenia take (draft): shots 02, 05, 11, 14, 17 in one 24 s Kling 4.5 take, 21:9, start_image = the Korvenia first frame, 480p test; no last frame
| Film shot | Window in take (s) | Film length |
| --- | --- | --- |
| 02 | 0.00-5.50 | 5.00 s (0.25 s handle each end) |
| 05 | 5.50-10.00 | 3.75 s (use about 5.90-9.65) |
| 11 | 10.00-15.50 | 5.00 s (0.25 s handle each end) |
| 14 | 15.50-18.50 | 2.50 s (taps at 16.50 and 17.13, one beat apart) |
| 17 | 18.50-24.00 | 5.00 s (film shot starts 18.75; hum enters 20.63 = 01:11:21 and runs to the end) |

**Choices:** the recording's hummed notes are left out (score in the edit); the old man's first try is a wordless croak so his line is said once; shot 05 is a tighter close-up holding mouth and hand; ring on the left hand; his accent written as plain soft English; her hum is "one low note", no pitch; `last_frame` key omitted. **Risks:** Kling may voice her when her closed lips "shape" the joke (delete that sentence if so); the hum will not be A3 and needs tuning in the mix; three ages of one voice may come back as three men; the nick may not hold in the insert; cuts may drift from the windows; `first_frame` is written from the still's prompt, not the still.
"""
(D / 'TAKE.md').write_text(md)
print('md lines', len(md.splitlines()))
