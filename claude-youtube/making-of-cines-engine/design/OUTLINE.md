# How We Make Films with Claude: the chapter plan

A long-form YouTube explainer, 1920×1080, 24 fps, about 14–15 minutes, narrated by Kokoro `am_michael` (about 2.7
words a second, so about 2,300 spoken words). The series' flat-cartoon look, with the real material (frames, clips,
prompts, sheets, commands, waveforms) shown on screens inside the drawing. Sources for every fact: `research/01–04`.

The shape (the "how I made X" shape in `references/claude-youtube.md` §3): a cold open with no voice, hard numbers and
one honest twist by 0:20, what you get with chapter times, the steps, a "where it falls short" chapter, the cost, what
we would keep, an end card held past the last word.

| # | Chapter | About | Words | On screen |
| --- | --- | --- | --- | --- |
| 0 | Cold open | 10–12 s of real cuts from both films, their own sound, no voice | 0 | D-Word: the finger (1:23), "That's depressing" (4:24), "I don't know" (7:20); Weight of Heaven: two or three of its best takes |
| 1 | The hook | Two films, the numbers (6 days, 36 takes, about $102 of video; 29 hours, 14 free CapCut takes, 174 Higgsfield credits), the twist (an assistant that can't see or hear the way we do, so we gave it eyes, ears and a handbook) | 90 | the two posters side by side; counters |
| 2 | What you'll get | The chapters, with times | 50 | chapter list card |
| 3 | What cines-engine is | One repo, six studios, one skill (the handbook), one folder per production, DECISIONS, branches, merge and update the skill | 170 | the repo as a building: six studio doors; the skill as a book; a production folder opening |
| 4 | Build your own | The 12-step recipe (research/03 §6) | 230 | a checklist that fills; real file names typed |
| 5 | The Weight of Heaven: story | The author's screenplay and bible; 42 beats, 26 generations; cut 14:05 → 6:40; "the screenplay is not law" | 120 | script pages; beat cards |
| 6 | Look and camera | Light above, heavy below; Villeneuve for the camera, Cameron for the story (method, never frames); the critics' standard; depth before symmetry; the "toy" wide | 170 | real takes; a framing diagram drawn in the kit (no frames from other films) |
| 7 | References | 64 locked images; locations on Seedream 5.5 Edit in five rounds; props on Nano Banana Pro; casting stills then sheets; one candidate each; at most 8 a take; StillsLab for study | 150 | the real sheets on a corkboard |
| 8 | The auteur prompt | The 16 sections in order; Q13C as sent; FINAL STATE is a feeling | 150 | the prompt typed, sections lighting up |
| 9 | Generating the takes | 36 takes, 489 s; Seedance 2.5 on fal ($0.22 a second), Higgsfield, MAGI-2; the package and the Go; no 1080p; about $102; the fal balance running out | 140 | takes as film strips; a price meter |
| 10 | Edit, grade, sound | 30 cuts; ASC CDL looks baked into LUTs ("Orison White"); Stable Audio effects checked by earshot; sound panels; on hold | 120 | cut versions as a stack; grade swatches |
| 11 | The D-Word: story | The author's treatment; Hell as an office; Stan; the voice bible L01–L62; proposed lines need the author's yes | 130 | the office; line cards |
| 12 | 2D look and references | "2D terms, not 3D or camera words"; one painted light plan; C/E/P references; StillsLab and FrameThrower for study, never attached; last frames become references | 150 | real reference sheets; a take's last frame becoming E07 |
| 13 | Takes in CapCut | 14 takes of 30 s on free credits, run by the author from Claude's packages; what a package holds | 110 | a package page; @Image order |
| 14 | The free clean-up | Watermark un-blend; the cel pass (strict twos, ink); 13 fix scripts; review agents; typical faults; paid only where free can't (174 credits) | 170 | before/after pairs (real) |
| 15 | Sound for the D-Word | Stings written as MIDI in Python and played through fluidsynth; two score cues from TWELVE's sampler; the music leads in the lonely stretch; ducking keyed on speech; the PA voice | 170 | piano roll; the mix as lanes |
| 16 | The voice experiment | 42 lines re-voiced on Seed Audio 1.5, measured as better, rejected by ear; back to the old voices; the lesson | 110 | the before/after reel |
| 17 | How Claude listens and makes sound | earshot (match, rank, find, describe, measure); Stable Audio 3.0 on CPU; Lyria; Kokoro, Gemini, ElevenLabs; Demucs; Whisper word times; loudness targets | 190 | commands typed; earshot verdicts; waveforms |
| 18 | Skills, agents and reviews | The skill updated after every film; agent teams; fresh reviewers on a rubric with a 7.5 bar; memory of the author's rules | 120 | reviewer cards with scores |
| 19 | Where it falls short | Claude can't hear or see the way we do; measurements miss taste (the voices); paid runs gone wrong; The Weight of Heaven on hold | 90 | |
| 20 | Cost and what we'd keep | The real totals; the rules we'd keep | 80 | |
| 21 | End card | Title, "a film by Osita Miles", held about 8 s | 15 | |

Not on screen without the author's say-so (research/01 §8): frames from other films (the Villeneuve and Odyssey study
sheets, StillsLab and FrameThrower frames), the illustrator-signed style pictures, and the Lyria music of The Weight of
Heaven.

## Added 3 December (the author's request during the build)

Two chapters after the D-Word chapters and before "How Claude listens" (the narration's chapters C22 and C23; the
sequences B01 and G01), and one line in chapter 2 naming them. The video grows to about 21.5 minutes.

| # | Chapter | About | Words | On screen |
| --- | --- | --- | --- | --- |
| 16b | A documentary built in Blender | The Prize That Became a Prison, unfinished: Blender as a Python package with no window, a scene is a script, MakeHuman statues (the author's choice), Tripo props after a go, rooms in code with cameras, Cycles on four cores, nineteen sets and seventy critiques with none passed, "I don't want this thing to be still pictures", measuring the references, moving cameras, rented graphics cards | 238 | the production's own renders and sheets from its branch; no real names, photos or archive |
| 16c | A game trailer in code | Crownfall: shooting inside the game through a hook; the stills trailer on a machine with no graphics card; then the opening film: script as data, a free working voice, the timeline from take lengths, one file per scene tied to narration lines, the paid final voice, the re-time, the author's music, thirty-three effects that were too many, the eight that ship, the headless render | 240 | frames rendered from the opening film's own code; no private game assets, no map, no game music |

## Added 4 December (the author's request during the build)

Four chapters after the game trailer and before "How Claude listens" (the narration's chapters C24 to C27, scripts in
`design/SCRIPT_C24.md` to `SCRIPT_C27.md`; sequence ids are the lead's to give), and a new chapter-2 line naming them.
Running order: 16b, 16c, 16d, 16e, 16f, 16g, then 17. The four add 887 words: about 6 minutes by the script's estimate,
nearer 6.5 at Leda's measured pace. The video grows to about 28 minutes.

| # | Chapter | About | Words | On screen |
| --- | --- | --- | --- | --- |
| 16d | Animated shorts made in code | One Too Many, Autopilot and Long Distance: the screenplay in word for word and every line numbered; three looks of the same three moments (three judges, then Osita's choice); voices early, the five-voice audition cast by ear; moving type, a child's lines kept as type, no narrator; subtitle holds from the takes; mouths twelve times a second; three reviewed rough cuts, the lock, a mix with no music, then a sparse score Osita chose | 269 | committed frames and boards from main, stills rendered from the films' own code, audition waveforms; no One Too Many frames 09 to 12, no Autopilot door frames, nothing that gives Long Distance's twist away |
| 16e | A narrated story series | Beyond the Ordinary (Osita's name for it; no file uses it), four videos: a real recorded narration, not generated, as the clock; Whisper word times; every shot and sound pinned to a word; the engine from the shorts; kits copied and added to, old drawings pixel-identical; sixteen hours of commits for the first, under two and a half for each later one; this explainer on the same engine and kits | 209 | the four thumbnails, style frames, the cameo sheet and kit code from main; the references behind a padlock card; nothing about whose voice it is |
| 16f | Motion graphics | The sixth studio, honestly small: one README and a method learned from one 84-second ad that is not in the repository; one plan file; voice first, captions from the measured speech; a page that draws any frame at time t on a see-through canvas; laid over footage, subtitled and clean in one pass; source lines and notice cards; upscale first, words last; its one use, the documentary's graphics on a branch, eight fresh reviews under the 8.5 bar | 209 | the template's own modes rendered with placeholder copy, its alpha clip, and from the branch only the route graphic and the scores; nothing of the ad, no names, no type test |
| 16g | Teach Claude a style from a video | Send the file, not a YouTube link; a page of frames stamped with their times; cuts counted, words timed, colours sampled; the style written down, each claim on a frame; Seven Days of No's references rebuilt in code; references as targets, other people's frames never sent to a generator; a miss, and Osita asking again; hands over to "How Claude listens" | 200 | drawn blank frames, measurements as numbers, kit code and code-drawn frames; the reference video, its sheet and the twelve stills never shown |

**Proposed chapter-2 line.** Replace C02_03b ("Then two more kinds of film: a documentary built in Blender, and a game
trailer.") with two lines:

- C02_03b: "Then more kinds of film: a Blender documentary, a game trailer, shorts drawn in code, and a story series." (19 words, pause 0.25)
- C02_03c: "Then motion graphics, and how to teach Claude a style from a video." (13 words, pause 0.5)

That adds 15 words (about 6 seconds). Their SCREEN: the six added chapters join the chapter card (C02_01) after "The
voice experiment", in running order: A documentary built in Blender; A game trailer in code; Animated shorts made in
code; A narrated story series; Motion graphics; Teach Claude a style from a video. The first four light on C02_03b, the
last two on C02_03c. Every time on the card from "How Claude listens" on moves later, so recompute the card from the
rendered narration. `design/SCRIPT.md` and `audio/vo/script.json` are not changed here; the lead decides.
