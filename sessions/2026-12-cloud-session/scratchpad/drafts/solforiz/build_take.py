import json, re
OUT = '/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/drafts/solforiz/TAKE.json'
W = "the left half is dark wing"
d = {
 "title": "CROWNFALL: PRINCES WITHOUT KINGDOMS · SOLFORIZ / THEATRE WING / SHOTS 03, 06, 07, 12, 15, 18, 21",
 "format": "8 shots with cuts. 35 seconds, 21:9, 24 fps. Photoreal live action, spoken in English. Begins on the First Frame. Opens mid-action. No title card.",
 "scene_intent": "An old actor gets ready to go on without the partner who used to whisper in his ear. A bristle catches, a breath will not come, a word will not start. By the last frame he leaves room for her anyway, and is still listening after the house has laughed.",
 "global_locks": {
  "identities": {"ACTOR": {
   "name": "THE ACTOR, about seventy-five, seated in the right half of the frame, turned a little toward screen left, eyes down",
   "face": "Exactly as in the First Frame. Long lean face, aged olive skin with deep lines, high cheekbones, narrow nose bridge, heavy-lidded dark eyes, wide thin-lipped mouth, clean-shaven.",
   "hair_and_dress": "Exactly as in the First Frame. A loose grey wave swept back to the collar; an ash linen shirt open at the throat; no jewellery. From 2.50 on: one ivory-white paint stroke under his right eye (the eye nearer screen left), broken once, and ivory paint on the pad of his right thumb.",
   "wardrobe_override": "none"}},
  "location": "The theatre wing exactly as in the First Frame. His wooden table and stool at screen right against dark banded rock. At screen left: worn boards, the tall red velvet curtain, its gap, and the post with six small brass flame lamps one above another; footlights beyond. The camera stays on the room side of his table. Evening. One light: flame, brass-gold, low, from screen left.",
  "props_and_state": "A fine brush tipped with ivory-white paint, and a small pot of it on the table. His old cloth-bound playbook with a small worn photograph fixed inside. At the start there is no paint on his face."},
 "movie_color": {
  "palette": "Wine-black shadow, dried-blood red, velvet red, old brass gold, ivory. Felt, never neon, never teal-and-orange.",
  "light": "One plan: flame from the footlights and the six lamps, from below and from screen left, grazing cheekbone, jaw and throat. The velvet absorbs the spill; the rock at screen right stays dark. Nothing from above, nothing cold, no electric light, no fill from the camera's side.",
  "camera_package": "Large-format digital cinema camera printed to film, spherical primes, 100 mm, level at his seated eye height, every shot locked. Shallow focus falling off to soft points of flame. Fine grain, unretouched skin.",
  "grammar": "He is held at the extreme right so the empty left half has weight: the place of someone who is not there. Each extreme close-up isolates one small failure of the body. An insert reveals a second face by moving a thumb."},
 "voice_dna": {
  "ACTOR": "About seventy-five. A trained stage voice gone dry with age: low baritone, unhurried, clear consonants, a small breath before he speaks. Feeling shows as dryness, never volume.",
  "PROMPTER": "A middle-aged stagehand, unseen behind the curtain at screen left. Low, flat, a whisper pitched to carry three metres.",
  "HOUSE": "An unseen audience of a few hundred beyond the curtain: a low waiting murmur and one warm burst of laughter, muffled by velvet, with a stone hall's tail. No words, no applause."},
 "audio_design": "No background music. Immersive environmental sound design only. A stone theatre wing before an entrance, close and dry: six small lamp flames fluttering at screen left, boards ticking, his sleeve, his breath, all very near. Far beyond the velvet a house waits and murmurs. No piano, no instrument. The murmur thins before the last shot; after the laugh, only flames.",
 "first_frame": "Close-up, 100 mm, level. The old Actor sits at his table before the first stroke, filling the right half; the frame cuts into his forehead. A fine brush tipped with ivory-white paint is low in his right hand, not yet raised. Eyes down, away from the lens. The left half is the empty wing: the red velvet curtain and the ladder of six brass flame lamps, soft but readable. Flame light grazes his face from below and from screen left; the right side of the frame is dark. The clip continues from it without a jump.",
 "timeline": [
  {"seconds": [0.0, 2.0], "shot": "ANCHOR, not used in the film",
   "cam": "Close-up, 100 mm, level, locked. Exactly the First Frame.",
   "block": "He sits at his table, the brush low in his right hand. Nobody else is here.",
   "act": "0.00-1.00 still, eyes down. 1.00-2.00 the right hand lifts the brush toward his right eye, the eye nearer screen left.",
   "dialogue": [],
   "sfx": "Flames flutter, close at screen left. Far house murmur.",
   "state_out": "Brush tip a finger's width below his right eye. No paint on his face."},
  {"seconds": [2.0, 6.5], "shot": "03",
   "cam": "Cut to an extreme close-up, 100 mm, level, locked: his right eye and cheekbone just right of centre; " + W + " with soft points of flame.",
   "block": "The brush enters from the lower right, in the thumb and two fingers of his right hand.",
   "act": "2.00-2.50 the brush waits. At 2.50 the tip touches under the inner corner of the right eye and draws one ivory-white line outward, toward screen left. At 3.60 a bristle catches and the brush skips: the line breaks, leaving a small gap. 3.80-4.60 he finishes the line and does not mend it. 4.60-5.20 the brush leaves frame. 5.20-6.50 the eye holds still, lowered; one slow blink at 5.60.",
   "dialogue": [],
   "sfx": "Dry drag of bristles on skin, very close, 2.50-4.60; a tiny tick at 3.60. Flames.",
   "state_out": "One ivory stroke under his right eye, broken once. Ivory paint on his right thumb."},
  {"seconds": [6.5, 13.5], "shot": "06",
   "cam": "Cut to an insert, 100 mm, looking down at 45 degrees, locked: the open playbook on the table fills the frame.",
   "block": "Fixed to the right-hand page, a small worn photograph, waist-up: this same man at twenty, same cheekbones, narrow bridge and wave of hair, dark then, grinning, head tipped toward screen left. His right thumb, ivory paint on its pad, covers the left part of the photograph. The margin beside it is plain paper; the facing page is soft and unreadable.",
   "act": "6.50-7.00 the thumb is still. 7.00-8.25 it slides slowly up and uncovers a young woman at screen left, her lips at his right ear, whispering. 8.25-9.75 it settles just above her hair. 9.75-13.50 nothing moves; both young faces are sharp and still.",
   "dialogue": [],
   "sfx": "A thumb rubbing old photographic paper, close, 7.00-9.75. Flames.",
   "state_out": "Book open, both faces uncovered, thumb above her hair."},
  {"seconds": [13.5, 19.0], "shot": "07",
   "cam": "Cut to an extreme close-up, 100 mm, level, locked: his throat and jaw, chin to open collar, in the right half; " + W + ".",
   "block": "The throat is lit from below and from screen left.",
   "act": "13.50-14.30 still. At 14.30 he begins a full breath through the nose; the throat rises. At 15.50 it catches halfway: the throat stops, the tendons stand. 15.50-19.00 he holds it and does not breathe out. At 16.60 a muscle in his jaw answers the cough once.",
   "dialogue": [],
   "sfx": "His inhale, close, 14.30-15.50, cut short. One dry cough from a stranger beyond the curtain at screen left, far and muffled, at 16.60. Flames.",
   "state_out": "Breath held high in the chest; throat tight and still."},
  {"seconds": [19.0, 24.5], "shot": "12",
   "cam": "Cut to an extreme close-up, 100 mm, level, locked: his mouth and chin, from the tip of the nose down, in the right half; " + W + ".",
   "block": "Lips closed. He does not turn toward the voice.",
   "act": "19.00-20.00 still. At 21.30 his lips begin to part and stop a few millimetres open. At 22.20 the tongue clicks once against the upper teeth. No word comes. 23.20-23.90 the lips close. 23.90-24.50 still.",
   "dialogue": [{"at": 20.0, "until": 20.7, "who": "PROMPTER", "line": "Places.", "delivery": "one flat low word from off screen left, behind the curtain"}],
   "listener": "He hears it without turning: one small swallow at 20.90.",
   "sfx": "The wet click of tongue on teeth at 22.20, very close. After 20.70 the murmur thins to almost nothing.",
   "state_out": "Lips closed. He has said nothing."},
  {"seconds": [24.5, 26.5], "shot": "15",
   "cam": "Cut to an insert, 100 mm, looking down at 45 degrees, locked: his right hand on the open playbook, the photograph soft at the top edge.",
   "block": "His right index finger is poised a centimetre above the plain margin, the painted thumb beside it.",
   "act": "24.50-24.90 poised. The finger taps the paper three times in even time, at 24.90, 25.53 and 26.15, small, from the knuckle. 26.15-26.50 it rests on the page.",
   "dialogue": [],
   "sfx": "Three soft taps of a fingertip on paper over wood, close, at 24.90, 25.53 and 26.15.",
   "state_out": "Finger resting on the page; book open."},
  {"seconds": [26.5, 29.5], "shot": "18",
   "cam": "Cut to a tight close-up, 100 mm, level, locked: his lower face and upper chest, nose to breastbone, in the right half; " + W + ".",
   "block": "He holds the open playbook in both hands just under his chin, the photograph facing him.",
   "act": "26.50-27.30 still. At 27.30 both hands close the book on the photograph, gently. 27.80-29.00 he draws the full breath he could not take before, through the nose, slowly; chest and linen rise. 29.00-29.50 he holds it.",
   "dialogue": [],
   "sfx": "The soft clap of an old book closing at 27.30. One long quiet inhale, 27.80-29.00.",
   "state_out": "Book shut under his chin; chest full."},
  {"seconds": [29.5, 35.0], "shot": "21",
   "cam": "Cut to a close-up, 100 mm, level, locked, framed as the First Frame: he fills the right half, cut into the forehead; the left half is the empty wing, curtain and lamp flames soft.",
   "block": "He is already turning as the shot begins. Nobody is in the left half and nobody enters it.",
   "act": "29.50-30.25 he finishes the turn: his head tips toward screen left and offers his right ear to the empty space, the same tilt as the young man in the photograph. 30.25-31.25 he holds and listens one full second, eyes lowered toward screen left. 31.25-32.25 he says the line, light and straight, no smile. 32.25-34.10 the laugh passes over him; he does not move or smile. 34.10-35.00 silence; the ear is still offered.",
   "dialogue": [{"at": 31.25, "until": 32.25, "who": "ACTOR", "line": "You're late.", "delivery": "dry and quiet, to the empty space, weight on the last word, no smile"}],
   "sfx": "One burst of laughter from the unseen house beyond the curtain at screen left, 32.25-34.10, far, muffled, dying into the stone. Then only flames.",
   "state_out": "Head tipped toward screen left, right ear offered, mouth closed, eyes lowered; the left half empty."}],
 "performance_arc": {"ACTOR": "He starts as routine, a hand that has done this a thousand times. The breath that will not come is the turn. He ends offering his ear to nobody, says the line plainly, and keeps listening after the laugh has gone."},
 "structural_logic": "The photograph and the last shot leave the same empty space at screen left. The breath that catches in shot 07 is taken in shot 18. Play both without pointing at them.",
 "physics_locks": [
  "Bristles bend and drag on skin; the paint is wet and opaque and stays where it was put.",
  "Paper flexes under a thumb; the book closes with a real grip. Breath moves throat, chest and linen. Flames lean and flutter. No morphing, nothing passing through anything."],
 "audio_locks": [
  "Lip-sync to the exact words only. Each line is spoken once.",
  "Only the named speaker articulates. Breaths, sniffs and laughs are sounds, not syllables.",
  "No background music.",
  "No added lines, no narrator, no sound without a source.",
  "Room acoustics as in audio_design. Voices as in voice_dna."],
 "continuity_locks": {
  "positive": [
   "Face, grey hair and ash linen shirt exactly as in the First Frame throughout.",
   "From 2.50 to the end: the broken ivory stroke under his right eye and the ivory paint on his right thumb.",
   "He stays in the right half; the left half stays the empty wing, with the curtain, the gap and six lamp flames; the light stays flame from below and from screen left."],
  "negative": [
   "No look into the lens.",
   "No text, captions, subtitles, logos or watermarks.",
   "No cuts except those in the timeline. No fades or dissolves.",
   "No identity drift, wardrobe change or extra people.",
   "No extra hands or fingers, no duplicated objects.",
   "No jump in the light. No glossy commercial look. No skin smoothing.",
   "No piano, instrument or singing. Nobody enters the empty wing. No readable writing on any page or on the photograph. No smile on his line."]},
 "generation_priority_order": [
  "1. His identity and wardrobe as in the First Frame",
  "2. The wing, its one flame light from screen left, the left half empty",
  "3. Performance and timing: the catch, the held breath, the one-second wait, the line",
  "4. Hands and props: brush, broken stroke, thumb on the photograph, book",
  "5. Locked frames and cuts at the stated seconds",
  "6. Sound and lip-sync, no music"],
 "final_state": "An old man is still listening for someone who will not come, and a house believes it was a joke."
}
s = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
# two decimals for every time value in the structure
s = re.sub(r'"seconds":\[([0-9.]+),([0-9.]+)\]', lambda m: '"seconds":[%.2f,%.2f]' % (float(m.group(1)), float(m.group(2))), s)
s = re.sub(r'"(at|until)":([0-9.]+)', lambda m: '"%s":%.2f' % (m.group(1), float(m.group(2))), s)
json.loads(s)
open(OUT, 'w', encoding='utf-8').write(s)
print('chars', len(s))
tl = d['timeline']
print('timeline chars', len(json.dumps(tl, ensure_ascii=False, separators=(',', ':'))))
