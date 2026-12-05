# Review: preview_v2.mp4 (independent)

Reviewed `out/preview_v2.mp4` (1920×1080, 24 fps, 251.6 s). I watched the picture alone first: a frame every 2 s on 6×5 contact sheets at 480 px, then full-size frames and 12 fps strips. Then I checked it against `audio/vo/words.json` and listened through the mix and its stems with earshot. Frames and strips are in the scratchpad (`mumreview2/`).

## Scores

| # | Criterion | Score | Why |
|---|---|---|---|
| 1 | Beat clarity, picture alone | 8 | The chapter cards, the growing thread and the gag devices read with the sound off. Three beats misread: the finger presses hang-up on "call her first", the slump happens on nothing, and card 5 barely glows. |
| 2 | Sync to the words | 9 | 30 of 31 key words land within 0.3 s, several on the frame. Only the rice bubble misses (0.9 s early); the first "Call me" arrives 2.4 s before the words, arguably on purpose. |
| 3 | The picture adds to the words | 8 | The boss bar, "192 BPM · NEW RECORD!", "Breaths taken: 0", MUM ⇄ ENGLISH and the deleted paragraph that becomes "OK" all add jokes. The topic cards and flip bubbles only print the words. |
| 4 | Character consistency and acting | 7 | The models match the sheets and the faces act well. But the stranger's brows float on his hat brim, the hero sits on nothing and loses his phone, Mum holds one sandwich pose for about 30 s, and her hands knot round the phone at 0:48–0:52. |
| 5 | Staging and composition | 7 | Clean, readable frames, spoiled by tight crops, flip-bubble tails driven into Mum's mouth, the gallery panel running off the frame, and the office chair that isn't there. |
| 6 | Motion and liveliness | 8 | A visible change at least every 5 s (measured) and constant idle motion. Some held poses. |
| 7 | Text legibility on a phone | 8 | Big, high-contrast type holds at 480 px. "Breaths taken: 0", "Share with everyone you love", the viewer comment and the yellow-on-pink "Have a Blessed Day" are small or low-contrast. |
| 8 | Pacing and variety | 7 | Lots of different devices, but seven stretches of 5–10 s without a person. The hook (0:08–0:18) is the slowest of them, and the voice-note chapter sits on one pose. |
| 9 | Tone | 8 | Loving throughout; the jokes are on the habits, never on Mum. The last third is genuinely tender. "Keep one" itself is underplayed, and bright music arrives 1.1 s after it. |
| 10 | Polish (with sound) | 6 | The floating slump (and its freeze-frame), brows through the hat, the ghost panel, the crops and borrowed app details. The sound is clean, but the music never breathes. |

**Mean: 7.6. Lowest: 6. PASS, narrowly.** Fixes 1–4 are what lift it from scraping through to solid.

## Fixes (most damaging first)

1. **0:07.9–0:18.0: the hook has 10 s without a person.** Cards fan over a blurred room, then the MESSAGE 1 card and phone. Card 5's "gets you" glow (0:14.7) is a few faint sparkles, and card 3 stays red and outshines it. **Fix:** keep the hero on the sofa in the left third while the cards fan out across the right two-thirds. He clutches his chest on "stops your heart" (0:11.9) and softens into a smile on "gets you" (0:14.7). Give card 5 a clear warm bloom and a lift, and fade card 3 back to cream after its thump.
2. **1:37.2–1:41.0: the hero sits, then slumps, on nothing.** He sits in mid-air beside the desk, then leans back at 45° on nothing, his legs across the desk leg. The 1:40.2 freeze-frame holds that pose, and the phone from the call has vanished. **Fix:** place the office chair (the `slump_chair` pose is on SHEET_mum §10). Slump him forward onto the desk with the phone still in his hand, and re-freeze on that frame.
3. **3:47.6–3:50.0: "Keep one" lands on a phone close-up with a "success" ting.** About 1.1 s later the brighter end take enters 7 dB louder (earshot flags a swell at 3:49.8), which wipes out the air. **Fix:** on "Keep one", cut to the hero's face, thumb resting on the starred note, with a slow push-in. Swap `star_ting` for one soft celesta or music-box note in E-flat. Keep the tender bed through "…a single one" (3:55.9) and start the end take on "Now tell me" (3:56.9). If the VO edit allows, add about 0.8 s of air after "one."
4. **3:34.2–3:34.6: "call her first" reads as hanging up on Mum.** A finger presses the red hang-up button on the "Calling…" screen. **Fix:** show the contact screen, have the finger tap a green call button, then cut to "Calling…" with no finger.
5. **0:46–1:08, 1:12–1:14, 2:01–2:05, 2:28: borrowed app details.** The italic "↪ Forwarded" label is WhatsApp's own wording and styling, and "×999" is a riff on "Forwarded many times". The voice-note player borrows the sender avatar with a mic badge and the "1x" speed pill. **Fix:** replace the label with an upright "Shared ×999" and a stacked-arrows icon (or a chain-letter sticker). Drop the mic badge and the 1x pill. The rest of the UI is generic and safe: blue, no ticks, called "Chat".
6. **0:38.7–0:41.3: the stranger's eyebrows sit on top of his hat brim.** It's a layer-order fault, and the hat crown is cropped by the top of the frame. **Fix:** draw the brows under the brim (or hide them), and leave about 60 px of headroom.
7. **Stretches without a person, and a static Mum.** There's no person at 1:52.3–1:58.7 (boss bar and MESSAGE 4, 6.4 s), 3:15–3:21 (notebook and heart), 3:23–3:29 (step cards and the rose phone), 0:55.6–1:00.4 and 1:03.2–1:08.1. From 1:58.7 to 2:32, Mum holds one sandwich pose. **Fix:** add a corner reaction inset: the hero gulping at the boss bar, Mum writing beside the notebook, the hero beside the step cards. Give Mum two or three acting changes during the voice note: pacing, stirring a pot, a free hand waving on each "bye".
8. **Small polish and sound.**
   - **Picture:**
     - At 3:51.3–3:52.4 an empty translucent panel ghosts over the room before the gallery tiles arrive, and from 3:52 to 3:56 the gallery runs off the right edge. Scale the panel in with its tiles, inside a 64 px margin.
     - At 2:56–3:12 the flip-bubble tails cut across Mum's cheek into her mouth. End them just short of her face, or aim them at her phone.
     - At 1:16–1:23 the hero's head touches the top of the frame.
     - At 2:48–2:51 the header on Mum's screen is cropped.
     - The rice bubble (2:08.8) should wait for "rice" (2:09.8).
   - **Sound:**
     - The MESSAGE chime is the same file every time, which is good. But it plays on top of the word "Message" and drifts from −12.5 to −15 dB relative to the voice by card 5. There is 1.0–1.4 s of clear air before every card, so move the card pop and chime about 0.35 s earlier into that gap, at one fixed level of about −11 dB.
     - The whole film is ducked as one region (LRA 3.7 LU; the music sits near −30 LUFS short-term, about 15.5 dB under the voice). Let the music bloom 3–4 dB in gaps over 0.6 s and on the chapter cards.

## Sound notes

- **Music under the voice:**
  - It sits a median 15.5 dB under the voice, so every line is clear. The mix is −14.0 LUFS with −1.8 dBTP true peak and no clipping.
  - The beds suit their sections: playful ukulele and pizzicato for the comedy, warm strings for the translation.
  - The comic stop-downs work: dead air into "Quick pause", and silence after "Okay." with the tender bed entering under Mum's deleted paragraph at 2:49.5.
- **Effects:** earshot finds an onset within 100 ms of 98% of the 135 cuts, and the story effects (kettle, door, monitor beeps, whistle and cheer, bye pops, the bar's fast-forward) land with their pictures. Nothing is harsh. The sad trombone at 2:47 is a cliché, but it is aimed at "you".
- **MESSAGE chime:** the same sound on cards 1, 2, 4 and 5 (waveform match 0.88), with a siren added on card 3, which is right. Fix 8 covers its placement and level.
- **Typing hold (2:33–2:45):**
  - It is consonant and in E-flat major, with a wood-block tick-tock and a climbing pizzicato. It reads as game-show suspense, playful rather than spooky.
  - It leans tense: a CLAP check scores "dark and tense" (2.13) level with "celebratory" (2.12).
  - It is quiet, at about −33 LUFS. A cheeky bassoon or clarinet answer on "You sit up" and "it is going to be big" would tip it clearly into comedy.

## Strongest moments: keep these

- 0:00–0:02: Mum squinting at the phone at arm's length, then delighted, with "Welcome! Chat". A strong hook frame.
- 0:36.8: Mum frowning at "+44 7700 900461 ?". Then the blessed stranger, with a god-ray right on "blessed" (0:40.0).
- 1:30–1:32: the heart monitor becomes a "192 BPM · LIVE · NEW RECORD!" scoreboard with a referee's whistle and a cheer, exactly on "sport".
- 2:20–2:23: the BREATH meter at 100%, "Breaths taken: 0", with a 99% blip.
- 2:28: the voice-note bar leaps from 7:52 to 8:53, with "bye ×100".
- 2:46–2:51: Mum's own screen, "My darling, I am so proud of you…", deleting letter by letter down to "OK". The best beat in the film. Then MUM ⇄ ENGLISH.
- 3:14–3:16: the PHONE STEPS notebook, "4. heart = I love you".
- 3:38: the hero records his voice note in Mum's own sandwich pose.
- 3:41–3:44: Mum with the phone to her heart, eyes closed.
- 3:45.8: "Love you, Mum" already sits in the thread.
- 3:54–3:56: the hero hugs the phone.
- Throughout: the running MESSAGE-card system and the thread that grows across the film.

## Sync spot-check (12 fps)

Offsets are picture minus word.

| Word | Offset | Word | Offset |
|---|---|---|---|
| discovered 1.12 | +0.25 | sport 91.44 | 0.00 |
| buzzes 19.76 | +0.08 | picks up 93.74 | −0.1 |
| picture 21.18 | −0.15 | emergency 98.62 | +0.16 |
| font 27.36 | −0.03 | pause 100.32 | +0.08 |
| have 30.64 | +0.02 | subscribe 104.50 | +0.1 |
| That (man) 38.60 | +0.08 | final boss 112.50 | −0.16 |
| waving cat 43.44 | −0.17 | 40 123.34 | ≈0 |
| Everything? 53.12 | 0.00 | kettle 126.76 | −0.25 |
| cures it 59.30 | +0.2 | door 127.52 | −0.09 |
| 10 people 70.96 | −0.30 | **rice 129.76** | **−0.93** |
| call me 77.04 | +0.12 | minute 148.16 | 0.00 |
| question mark 78.64 | +0.2 | Okay 164.64 | 0.00 |
| translate 171.72 | −0.1 | means 177.08 | +0.1 |
| heart 208.16 | +0.1 | Keep 227.66 | −0.09 |
| roses 232.48 | 0.00 | | |
