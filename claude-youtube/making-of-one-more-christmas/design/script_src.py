# The script as data: (id, text, say-or-None, pause_after, SCREEN). Writes design/SCRIPT.md and audio/vo/script.json.
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = [
 (0, 'Cold open', []),
 (1, 'The hook', [
  ('C01_01', "Ninety seconds of new, hand-drawn-style animation, made in one early morning, against a deadline.", None, 0.4,
   "The studio. On the dark monitor, the film plays: the bakery window, his face at the glass. A wall clock reads 05:08."),
  ('C01_02', "Twelve reference sheets. Two prompts. Two takes of forty-five seconds, made with Seedance 2.5 4K in CapCut. And a score written in code.", None, 0.3,
   "Counters drop onto the desk as each is said: 12 sheets (the twelve clean sheets fan out), 2 prompts (K04, K05 pages), 2 × 45 s (two film strips)."),
  ('C01_04', "The first finished cut ended the wrong way. A reviewer caught it, with about twenty minutes to go.", None, 0.3,
   "The clock spins to 07:36. The monitor shows the old last frame: him walking toward the gate. A red FAIL stamp lands on a review card."),
  ('C01_05', "Here's how it was made, step by step, so you can make your own.", None, 0.6,
   "The title lock-up: How I Made One More Christmas."),
 ]),
 (2, 'The brief', [
  ('C02_01', "The contest gave everyone the same thirty-second 3D trailer, and one job: show what happens next.", None, 0.3,
   "The monitor plays the trailer's last seconds (source/trailer.mp4), ending on the snow cloud."),
  ('C02_02', "Osita answered with a screenplay and a visual bible: a gingerbread man who finds out he's the centrepiece of a Christmas feast.", "Oh-SEE-tah answered with a screenplay and a visual bible: a gingerbread man who finds out he's the centrepiece of a Christmas feast.", 0.3,
   "The bible's pages are pinned on the corkboard (design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf, text pages only); the logline lights."),
  ('C02_03', "Is he dessert, or a guest?", None, 0.5,
   "One card on the author's chair: the bible's dramatic question."),
  ('C02_04', "The rules: made in CapCut Video Studio, at least thirty seconds of new footage, and in by one minute to midnight, Pacific time.", None, 0.3,
   "A rules card ticks three boxes (design/COMPETITION.md quotes)."),
 ]),
 (3, 'From 3D to 2D', [
  ('C03_01', "The bible's biggest choice: when the trailer's snow cloud fills the screen, the film becomes 2D cel animation.", None, 0.3,
   "Split screen: the trailer's snow-cloud frame (29.5 s) on the left wipes into the film's first 2D frame on the right."),
  ('C03_03', "It's made the way The D-Word was made: described in 2D words, never camera words.", None, 0.3,
   "A word card: 'layout' replaces 'shot', 'held' replaces 'camera', crossed-out lens words."),
  ('C03_04', "A clean brown line. Flat colour with one shadow tone. Painted backgrounds. Drawn on twos.", None, 0.3,
   "Four swatches, one per phrase, from the bible's colour script: line #2B1B17, cookie #B77745, snow #E1E7EC, night #16283F."),
  ('C03_05', "Cold outside, warm inside. And one rule in every prompt: never pink.", None, 0.3,
   "The trailer's hot-pink police glow (#953063) gets a red 'never pink' stamp; beside it the film's police red #C64B58."),
  ('C03_06', "Klaus, The Snowman and Wolfwalkers lend their grammar, never their look.", None, 0.6,
   "Three blank cards with the titles only (no frames from other films), each with its purpose underneath: winter light, wordless wonder, chase movement."),
 ]),
 (4, 'Twelve reference sheets', [
  ('C04_01', "Before any footage: twelve reference sheets. Four characters, four places, four props.", None, 0.3,
   "The corkboard fills with the twelve clean sheets (ai-film/one-more-christmas/refs/clean/), on cream prints, in three rows."),
  ('C04_02', "Each one made on GPT Image 2.6, at two credits a sheet. Twenty-four credits for all twelve.", None, 0.3,
   "A small meter counts 2, 4 ... 24."),
  ('C04_04', "The line-up came back with everyone too big: the officer's cap at nought point eight seven of his height, not three quarters.", None, 0.3,
   "refs/C00_lineup_drawn.png with a height bar: 0.87 against a dashed line at 0.75."),
  ('C04_05', "So instead of paying for a retake, the figures were cut out and pasted back to size. Free.", None, 0.3,
   "The figures lift off, shrink, and land on one baseline: refs/clean/C00 (0.75, 0.45, 0.80)."),
  ('C04_06', "The hall came back with four steps, not five. So the prompts stopped counting steps.", None, 0.3,
   "A crop of E03's steps; on the prompt page, 'five broad steps' is struck out and becomes 'broad stone steps'."),
  ('C04_07', "Then Osita called it: no more image generations. Every fix after that was by hand.", "Then Oh-SEE-tah called it: no more image generations. Every fix after that was by hand.", 0.6,
   "The decision lands on the author's chair as a card: No more image generations."),
 ]),
 (5, 'The prompt', [
  ('C05_01', "Each beat gets one prompt, written like a director's shot sheet.", None, 0.3,
   "The prompt document (prompts/K04_wanted.md, the text block) slides onto the desk."),
  ('C05_02', "Fifteen sections, always in the same order.", None, 0.3,
   "Section names light down the page: SCENE INTENT, GLOBAL LOCKS, COLOUR KEY ... CUT-BY-CUT BREAKDOWN ... FINAL STATE. (Voiced as '..., ending with every cut and its time.' That clause was cut from the reading: the cut-by-cut breakdown is section 8 of 15, not the last.)"),
  ('C05_03', "The locks are blunt. Exactly three buttons. No fingers. No toes. Mouths stay closed.", None, 0.3,
   "The ANIMATION LOCKS line, word by word."),
  ('C05_04', "Nine sheets go in as numbered images, and one line says how to use them: take the designs and the places, never the layout.", None, 0.3,
   "@Image 1 to 9: the nine sheets of K04 in order (C01, C02, C03, C00, E01, E02, E03, P04, P02) in a strip; the 'Reference use' line lit."),
  ('C05_05', "The cut times have to add up to the exact length of the take.", None, 0.3,
   "A 45 s bar divides into K04's nine cuts: 5, 5, 3, 6, 5, 4, 6, 5, 6."),
  ('C05_06', "And every fault already seen goes into the negatives, by name: the scowl, the pink wash.", None, 0.6,
   "The NEGATIVE list scrolls; two items light. (Voiced with ', a fourth button' at the end, cut from the reading: a fourth button is in the negatives as a guard, but no record shows one was ever seen.)"),
 ]),
 (6, 'Takes in CapCut', [
  ('C06_01', "Who pressed the button? Osita did, in CapCut Video Studio, with Seedance 2.5 4K.", "Who pressed the button? Oh-SEE-tah did, in CapCut Video Studio, with Seedance 2.5 4K.", 0.3,
   "A package (prompt and nine images) goes out of the studio; the hero waits; the author's chair is turned to the screen."),
  ('C06_02', "The plan changed three times in an hour, and came back to CapCut, because the rules say made in CapCut.", None, 0.3,
   "A route line: K01–K03 → H01 (HappyWan, 45 s, never made) → K04 and K05 in CapCut."),
  ('C06_03', "Then Claude made a mistake. Osita wanted forty-five seconds a beat. Claude split it into twenty-six and nineteen.", "Then Claude made a mistake. Oh-SEE-tah wanted forty-five seconds a beat. Claude split it into twenty-six and nineteen.", 0.3,
   "A bar split 26 s | 19 s."),
  ('C06_04', "Osita's answer: follow my forty-five second line. So each beat became forty-five seconds. The author's numbers are law.", "Oh-SEE-tah's answer: follow my forty-five second line. So each beat became forty-five seconds. The author's numbers are law.", 0.3,
   "The bar is struck out and replaced by 45 s | 45 s; the card lands on the author's chair."),
  ('C06_06', "Each beat came back as two clips, joining almost exactly where the prompt planned a cut.", None, 0.6,
   "Two strips per beat: 24.06 + 21.04 s, 22.08 + 23.07 s; the joins line up with the planned cuts at 24.0 and 22.0 s."),
 ]),
 (7, 'The edit, and the review', [
  ('C07_02', "Join the clips. Pull the police glow back from pink to red.", None, 0.3,
   "Before and after at 6.5 s of beat 1: the pink glow, then the red."),
  ('C07_03', "Then three agents at once: one for the picture, one for the sound, one for the entry text.", None, 0.3,
   "Three reviewer cards slide in side by side: Picture · Sound · Entry text."),
  ('C07_04', "The picture reviewer judged it on the picture alone, and failed it.", None, 0.3,
   "The Picture card stamps FAIL."),
  ('C07_05', "In the last second, he turns his back and walks toward the gate. That reads as escape: the opposite of the story.", None, 0.3,
   "The old ending plays on the monitor (out/media/film/OMC_beat1_before_recut.mp4, 43.8–45.1 s): him turning to the gate."),
  ('C07_06', "So the cut holds on the frame where he faces us, and the officer points to the hall.", None, 0.3,
   "Frame 1048 freezes and holds."),
  ('C07_07', "Push in on the bakery and the gate. Give the platter one more second. Bring the sound up to target.", None, 0.3,
   "Three quick before/afters: the bakery wide and pushed in, the gate wide and pushed in; a loudness meter moves from −17.1 to −16.2."),
  ('C07_08', "From the clips arriving to the fixed cut: eight and a half minutes.", None, 0.6,
   "The clock: 07:27 → 07:36."),
 ]),
 (8, 'A score written in code', [
  ('C08_01', "The music is written in Python, every note.", None, 0.3,
   "The terminal: tools/score_beat1.py, the line 'TH=[F5, A5, C6, Bb5, A5, G5, A5, F5]'."),
  ('C08_02', "A celesta theme for him, in F major. Plucked strings for the chase, in D minor. A soft bed of strings underneath.", None, 0.3,
   "A piano roll: the theme's eight notes; then the chase's repeating eighths; then a long pad."),
  ('C08_03', "Every cue is pinned to the picture. The chase stops dead when the gift falls.", None, 0.3,
   "Timeline lanes under the film strip: the chase lane ends exactly at the gift (about 30 s)."),
  ('C08_04', "Later, the music goes silent, so the chair's scrape lands alone.", None, 0.3,
   "Beat 2's waveform: a gap from 15.0 s, then one spike at 17.08 s: the scrape."),
  ('C08_05', "The theme comes back when he gives the gift away, and swells when he takes his seat.", None, 0.3,
   "The theme's notes light again at 33.5 s of beat 1 and at 30.0 s of beat 2."),
 ]),
 (9, "What we'd keep", [
  ('C09_01', "What we'd keep: references before footage. Locks in plain words. Fresh eyes on the picture. Music on the picture's clock.", None, 0.4,
   "A checklist fills, one line per phrase."),
  ('C09_02', "What fell short: the 4K is an upscale of 1080p clips, and one officer still runs past too tall.", None, 0.4,
   "Two honest cards: '4K = upscale of 1080p' and the tall officer's frame (beat 1, about 6.5 s)."),
  ('C09_03', "The last commit landed twelve minutes before the deadline.", None, 0.4,
   "The clock: 07:46:43, and 07:59 marked."),
  ('C09_04', "He was wanted as a cookie. He was welcomed as a guest.", None, 1.0,
   "The film's last image on the monitor: the golden window in the falling snow (beat 2, 37–43 s), with its own score."),
 ]),
 (10, 'End card', [
  ('C10_01', "One More Christmas. A film by Osita Miles.", "One More Christmas. A film by Oh-SEE-tah Miles.", 0.0,
   "The end card: One More Christmas · a film by Osita Miles · made with Seedance 2.5 4K in CapCut Video Studio, and Claude. Held about 8 s."),
 ]),
]
lines = []; md = ['# How I Made One More Christmas: the script', '',
  'About 5 minutes. Narrated by Gemini TTS, voice Leda. Every fact is from `research/01_one_more_christmas.md` and '
  '`ai-film/one-more-christmas/design/REVIEWS.md`. SCREEN says what the picture shows; real material plays on the dark '
  'monitor (moving) or on cream prints (stills). "Osita" is sent as "Oh-SEE-tah".', '']
words = 0
for n, title, L in CH:
    md.append(f'## {n}. {title}'); md.append('')
    if not L:
        md.append('*About 10 s, no voice.* SCREEN: four moments of the finished film with its own sound and score: the platter and picture card (beat 1, 17.5 s), his face at the glass (beat 1, 21 s), the gift given back (beat 1, 36 s), him sitting beside the child (beat 2 clip 2, 8 s). Hard cuts; the last cut lands on the title.'); md.append('')
        continue
    cw = sum(len(re.findall(r"[\w'.-]+", t)) for _, t, *_ in L); words += cw
    md.append(f'*{cw} words, about {cw/2.45:.0f} s*'); md.append('')
    for lid, text, say, pause, screen in L:
        md.append(f'- **{lid}** {text}  \n  SCREEN: {screen}')
        d = {'id': lid, 'chapter': n, 'text': text, 'pause_after': pause}
        if say: d['say'] = say
        if lid == L[0][0]: d['chapter_title'] = title           # the chapter's first line: YouTube chapters (tools/make_captions.py)
        lines.append(d)
    md.append('')
md.insert(4, f'Spoken words: {words}, about {words/2.45/60:.1f} minutes at Leda\'s measured pace in the earlier explainer (about 2.45 words a second), plus a 10 s cold open and an 8 s end card.'); md.insert(5, '')
open(os.path.join(ROOT, 'design/SCRIPT.md'), 'w').write('\n'.join(md) + '\n')
os.makedirs(os.path.join(ROOT, 'audio/vo'), exist_ok=True)
json.dump({'voice': 'Leda', 'lead_s': 10.0,
           # air: silence put into a chapter at its own time (seconds from its first sound) so the film's score is heard alone:
           # 2 s after 'when the gift falls' (C08: in the pause before 'Later'), 4 s on the film's last image after
           # 'welcomed as a guest' (C09)
           'air': {'C08': [[18.05, 2.0]], 'C09': [[26.42, 4.0]]},
           # cut: spans taken out of a chapter's reading (its own time), two clauses that were not true (see C05_02, C05_06)
           'cut': {'C05': [[7.072, 9.192], [34.152, 99.0]]},
           'style': 'warm, clear, friendly explainer narration; unhurried; a smile in the voice on the lighter lines',
           'lines': lines}, open(os.path.join(ROOT, 'audio/vo/script.json'), 'w'), indent=1, ensure_ascii=False)
print(words, 'words', len(lines), 'lines', round(words/2.45/60 + 18/60, 2), 'min est')
