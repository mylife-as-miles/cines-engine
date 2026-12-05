# Research 09: giving Claude a video to learn its style

For the explainer "How We Make Films with Claude", by Osita Miles.
Written 4 December 2026. Facts only, each with its source.

- **Reference state:** `origin/main` (tip `44ad09fb`, 1 Dec 2026) for the YouTube series. The film cases are on unmerged branches, named with each case:
  - `origin/ccr-0244e8fe-7z8rbw`: *The Weight of Heaven*, *The D-Word*, *TWELVE*
  - `origin/ccr-a1ca9fd6-0m96vq`: *My Name Is Oren*
  - `origin/ccr-1ecbd2a4-3qp65v`: *The Prize That Became a Prison*
- **Skill references:** `.claude/skills/cines-engine/references/research.md` on main ("research ref"); `references/ai-film.md` at `ad7c474c` on the Oren branch ("AI Film ref"); `references/claude-youtube.md` on main ("YouTube ref").
- "(measured here)" marks a number I measured in this container on 4 Dec 2026.
- "(memory)" marks a fact from the user's Claude Code memory notes, not from the repo.
- Scratch folder used below, called `$X`:
  `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/style-from-video`

---

## 0. Ten lines

- Claude does not watch a video the way a person does. It takes the video apart and measures it: frames at set times or at each cut, the cuts counted, the words transcribed with times, the colour and loudness measured.
- Then it writes the style down in words and numbers, with frame numbers as evidence. That written page, not the video, is what the new work is built from.
- The clearest case is the YouTube series. For *Seven Days of No*, Osita sent 12 stills and a 45 s animatic. The animatic was laid out as a 16-frame contact sheet (very likely with the skill's own script), its colours were sampled, and the look was rebuilt as a drawing kit in code.
- Nothing from those references is in the picture. The rule was written on day one: the references are "style targets; nothing generated goes into the picture."
- After that, the cheapest way to keep a style is to keep its code. Each later video in the series, and this explainer, copied the kits.
- Four more real cases: two true-crime documentaries studied cut by cut (334 and 198 shots); two breakdown videos of film openings, at 24 frames each; 144 StillsLab frames from *Arcane* and the Spider-Verse films; eight StillsLab galleries for *The D-Word*.
- The video has to reach the session as a file. A YouTube link fails from the cloud. Two 33 MB videos on Drive gave only their words over the Drive connector, until they were downloaded directly.
- The rules: borrow the method, never a frame. Frames from other people's films stay out of git and never go to a generator. No illustrator-signed pictures.
- The limits: frames are samples, so motion is measured (strips, frame differences), not felt. Numbers say what a style does, not why it works. A filter cannot make drawing decisions.
- It can miss. A study that left out what made the films distinctive came back as "a pleasant, natural golden-hour painting", and Osita asked again. A style test got "No not like this....". Osita decides.

---

## 1. What "giving Claude a video" means here

### 1.1 How a video reaches Claude

| Route | Worked? | Case | Source |
| --- | --- | --- | --- |
| A file the author shares in the session | yes | the *Seven Days* animatic; the Odyssey and "Art of Composition" reels; *The Sounds of Dune* | `seven-days-of-no/design/DECISIONS.md` line 10; WoH `LESSONS.md` lines 455–477 |
| A copy on the author's Google Drive | yes, by direct download | the two Prize documentaries; the two TWELVE breakdown videos | Prize `design/REFERENCES.md`; commit `a8b985bc` |
| The same Drive file through the Drive connector's reader | words only | TWELVE, first pass: "I could read what is said in the two videos, not see them (33 MB each, over what the Drive connector passes here)" | TWELVE `design/DECISIONS.md` line 26 |
| A YouTube link | **no** | the first Prize link was "not watched: YouTube blocks cloud servers" | Prize `design/REFERENCES.md`; research ref line 38 |
| YouTube subtitles through Agent Reach | **no**, from the cloud | "YouTube subtitles are blocked here ('Sign in to confirm you're not a bot')" | research ref line 38 |
| A paid "watch" service (vidIQ, 25 credits) | declined | Prize | Prize `design/REFERENCES.md` |
| A gallery of stills (StillsLab) | yes, as downloaded frames | Oren, D-Word, TWELVE (Prisoners) | sections 2.4–2.6 |

- (memory) The Drive videos came down "in seconds" from a direct download link once tried. Claude had first told the author they could not be pulled. The author: "since when can't you pull files from drive".
- (memory) Asking a Gemini model to watch or listen costs money on the author's key, which hit its spending cap on 28 Nov. The note says: measure locally first.
- The research ref lists paid analysis tools (Higgsfield `video_analysis_create`, earshot `critique`) for "a specific video's structure or sound" (line 9). None of the cases below used a paid service to study another film.

### 1.2 What Claude actually does with the file

| Step | Tool | What it gives | Used in |
| --- | --- | --- | --- |
| Look at it | a **contact sheet**: frames spaced evenly or at chosen times, each labelled with its time (`.claude/skills/cines-engine/scripts/contact_sheet.py`) | the whole video on one page | the *Seven Days* animatic (16 frames); every series review (108 frames, one every 2 s) |
| Find the cuts | scene-change detection | shot count, median shot, cuts a minute | Prize (334 and 198 shots) |
| One frame per shot | a frame at each cut, plus one every 6 s inside long shots | a numbered board of every shot | Prize |
| Hear the words | Whisper, locally, free | a transcript with word times, words a minute, gaps | Prize; *The Sounds of Dune* ("I transcribed it locally and read it whole") |
| See motion | 12 fps strips around chosen moments; frame differences; freezedetect | what moves, and how much | series reviews; Prize ("in 14 of 16 sampled 3D shots … the figure does not move at all") |
| Measure colour and light | pixel arithmetic: palette coverage, luma levels, CIE Lab a*/b* | numbers a tool can hit | *Seven Days* palette; TWELVE `look_grade.py` |
| Measure sound | ebur128 loudness; earshot (a local ear model) | loudness, and what a sound "is" | series reviews |
| Write it down | a study file | the style in words, each claim pinned to a frame number | `REFERENCES.md`, `STYLE_STUDY_environments.md`, `BIBLE.md` |

### 1.3 What Claude cannot do

- **It does not watch in real time.** It sees the frames it samples. Between them it sees nothing, unless it samples more densely (a 12 fps strip) or measures the difference between frames.
- **It does not feel pacing.** It counts it: shot lengths, cuts a minute, words a minute, gaps in the narration.
- **It cannot reach every video.** YouTube refuses cloud servers. A large file over the Drive connector gave only its words (1.1).
- **Words about a video are not the video.** TWELVE's first pass wrote the influences from what the videos *say*. The bible was rewritten after the frames were seen (`a8b985bc`).
- **A filter is not a drawing.** From the *Weight of Heaven* style test: "Simplified, graphic faces … **not there, and no filter gets there**: those are drawing decisions." (`ai-film/the-weight-of-heaven/prompts/refs/STYLE_TEST.md`)
- (memory) Local Whisper "cannot tell whose voice it is or how it sounds".

---

## 2. Every real case

### 2.1 *Seven Days of No*: Osita's own references, rebuilt in code (28 Nov)

**Given:** `design/refs/`, 12 stills (each 1376×768) and a 45 s "reference animatic" (`design/DECISIONS.md` line 10). The animatic is not in the repo. Committed in the first commit, `5009c02c`: "the author's voice-over and style references".

**How it was studied:**
- **A contact sheet of the animatic:** `design/refs/ref_video_sheet.jpg`, 1920×1080, 16 frames. Its time labels (0:01.41, 0:04.22 … 0:43.59) are exactly what the skill's `contact_sheet.py` prints for 16 frames of a 45.0 s video (measured here, with `$X/scripts/sheet_times.py`). So it was very likely made with that script. The commit does not say so: that part is an inference.
- **Colours sampled:** `kit/pov.js`: `// palette (sampled from design/refs)`. Measured here: the hoodie's `#3A8594` covers 6.82% of `02_poses.jpg` (±10 per channel); the skin `#FCEBCB` 4.68%; the friend's, Mum's and the stranger's colours about 1.5% each of `12_cast.jpg`.
- **The kit cites the references in its code:** 15 times in `kit/pov.js`, 23 times in `kit/sets.js` (measured here). For example `// ref 01 'scared': a wide open mouth, top lip arched up, the upper teeth showing` and `// a run: long strides, a flight phase, arms pumping with bent elbows, leaning in (the reference animatic's 0:26)`.
- **Each set matched to its references:** office (04, 06, 09, 11), living room (03, 07), street (05), the plain ground (08) (`design/SEQUENCES.md` line 5).
- **Checked side by side:** `src/SHEET_fix3.html` draws reference 01's scared face next to the kit's.
- **Beyond the picture:** the music bed follows "the reference animatic's register" (`design/DECISIONS.md` line 12; `audio/README.md` line 35: "warm, playful and music-box"). No captions burned in, because "the reference has none" (line 13).

**What came out:** `kit/pov.js`, `kit/sets.js`, three style frames (`frames/SF1_office.png`, `SF2_living.png`, `SF3_street.png`), and the finished video.

**What went into the picture from the references:** nothing. "The reference stills are style targets; nothing generated goes into the picture." (`design/DECISIONS.md` line 11)

**Later:** *Firstborn*, *You've Changed* and *I Told One Person* copied the kits, so the style travelled as code (research 08, 3.5). *Firstborn* keeps a copy of the references (`firstborn/design/refs_seven_days/`).

**How the references were made:** not recorded in the repo. Each of the 12 stills carries C2PA Content Credentials naming Google's generative AI (`trainedAlgorithmicMedia`), measured here in the file bytes. They are Osita's references either way; ask before showing them.

### 2.2 *The Prize That Became a Prison*: two documentaries, cut by cut (26 Nov)

Branch `origin/ccr-1ecbd2a4-3qp65v`, `claude-youtube/prize-that-became-a-prison/design/REFERENCES.md` (commit `5fcd0cb0`). Research 05 covers this film in full.

**Given:** two animated true-crime films from the author's Drive: fern's *The Kids Who Hacked The CIA* (23:05) and *The Hunt for the King of the Dark Web* (18:50).

**How:** "Every cut detected (334 shots), a frame at each cut and every 6 s inside long shots, full transcript with word times." The same for the second film: 198 shots.

**What came out, as numbers:**

| | CIA | Dark Web | Our script |
| --- | --- | --- | --- |
| Narration pace | 163 words/min | 157 words/min | 138 (slower on purpose) |
| Median shot | 2.4 s | 1.8 s | |
| Fastest minute | 44 cuts | 41 cuts | |
| Narration gaps of 2 s or more | 21 | 23 | |

And in words: the cold open, faceless mannequins for real people, documents shot on paper with a highlighter, dark maps with glowing routes, restraint at the worst moment. Then a table: what goes into our script, and what does **not** (labels: "ruled out for our films by the author").

**Motion, measured:** asked "Pls watch those my reference videos and give me a decision", Claude found that "in 14 of 16 sampled 3D shots of fern's film, the figure does not move at all. Only the camera moves." (`design/REFERENCE_DECISION.md`, `ad9428e3`; research 05 line 313)

**The frames:** "the frame board made from them was sent to the author and is not committed (third-party frames)."

**Did it work?** The targets were honest, and the cut missed them: 16 cuts a minute against 30–35. "Measuring a reference gives honest targets. Missing them is a fact you can see, not a feeling." (research 05 line 434)

### 2.3 *TWELVE*: two breakdown videos, then a grade from measurements (1 Dec)

Branch `origin/ccr-0244e8fe-7z8rbw`, `ai-film/twelve/`.

**Given:** two breakdown videos (the openings of *Athena* and *Get Out*) and a text on *Prisoners*. The author: "Athena for the police part / Get out for Daniel's part / These are your inspiration for the movie... Then use prisoner" and "I want you to learn and understand this..." (`design/DECISIONS.md` line 26)

**First pass, words only:** "I could read what is said in the two videos, not see them (33 MB each …)".

**Second pass, frames:** `a8b985bc` (1 Dec 00:15): "Both videos were downloaded from the author's Drive and watched (24 frames each)". The bible then describes each opening as camera grammar in words. For *Get Out*: "an ordinary pavement at night, pools of light under street lamps and true darkness between them; the man starts small and far, heard before he is seen, on the phone …" (`design/BIBLE.md`).

**Measured into a tool:** `tools/look_grade.py` grades the film's own takes. Its presets are "tuned on measurements … of 48 Prisoners stills from stillslab.com and of the night street in the author's Get Out breakdown". For example: Prisoners night exteriors, "black 2-3 (never 0), middle 8, 74% of the frame below code 15 … lamps warm (b* +15 to +23)". The breakdown was "filmed off a TV, so its blacks are lifted by the room; only its colours and the lamp-to-street ratio are used."

### 2.4 *My Name Is Oren*: 144 StillsLab frames, and what "boring" taught (30 Nov)

Branch `origin/ccr-a1ca9fd6-0m96vq`, `ai-film/my-name-is-oren/`.

**Given:** the author asked Claude to study the StillsLab frames of *Arcane*, *Into the Spider-Verse* and *Across the Spider-Verse*, because our environments "look boring".

**How:** "144 frames, 48 per title … studied as contact sheets. They stay out of the repository and are **never given to the generator**. We take how those films work, in words, never their images, designs or places." (`design/STYLE_STUDY_environments.md`, `ff69913b`)

**What came out:** principles with frame numbers as evidence. "Light is a shape … a shaft through a workshop window (A01)". "Shadows have colour … violet, teal or deep blue, never grey". "Two temperatures and one accent".

**What went wrong (lesson 72):** "my v2 kept the study's light plan but banned their signatures (saturated colour, teal against orange, flat colour-shapes of light) … It came back as a pleasant, natural golden-hour painting, and the author re-sent the request." v3 asked for bold saturated colour, hard flat light shapes, halftone and hatching. The lesson's title: "When the author names films to learn from, take what makes them those films." (`LESSONS.md` line 81)

**The film's own video as a style reference (lesson 73):** MAGI-2 (paid, 75 credits) was given the film's *own* first 30 s as a video reference, with "only the way the picture is drawn and coloured changes". It returned the same ten shots, "every cut within one frame of the film's", in the illustrated style. That video was Osita's own film, not anyone else's. (`LESSONS.md` line 82)

**Style pictures:** "six of the author's references" were sent to the image model as style only (`004aee6c`; `prompts/refs/CHAR_oren_style_v1.txt`, whose negative says "No signatures, watermarks, handles or artist names"). They are committed in `refs/style_test/`. Do not show them (section 6.3).

### 2.5 *The D-Word*: eight StillsLab galleries (1 Dec)

Branch `origin/ccr-0244e8fe-7z8rbw`, `ai-film/d-word/design/REFERENCES_STILLSLAB.md`.

- Eight galleries: *Perfect Blue* (88 frames), *Arcane* (1,825), *Into the Spider-Verse* (385), *Across the Spider-Verse* (478), *Paperman* (58), *Fantastic Mr. Fox* (263), *Your Name* (359), *My Neighbor Totoro* (244).
- "Frames downloaded from these galleries are kept out of git (they are the films' own frames, for study only); this file keeps the links and which frame serves which take. They are references for staging and composition, never attached to a generation."

### 2.6 *The Weight of Heaven*: reels and a featurette (28–29 Nov), and a style test (30 Nov)

Branch `origin/ccr-0244e8fe-7z8rbw`, `ai-film/the-weight-of-heaven/`.

- **The Odyssey reel:** "a 58-second reel … 73 frames of Christopher Nolan's *The Odyssey* … sorted under five headings with guide lines drawn over them … I looked at every frame. The frames are laid out, numbered, in `out/review/odyssey_compositions_study_1.jpg` to `_4.jpg`, which are outside the repository." (`LESSONS.md` line 477). The lesson it gave: "Name each shot's composition in its package." (line 362)
- **Two "Art of Composition" reels** (29 Nov), studied the same way. (memory: nine shots in one, eight rules in the other)
- ***The Sounds of Dune*:** a 29-minute featurette. "I transcribed it locally and read it whole." (`LESSONS.md` line 457)
- **The style test (pictures, not a video):** Osita sent seven pictures of illustrated portraits, "Three of them carry an illustrator's signature". One paid take (2.5 credits) used three of them as style only, "their bottom strips cropped away so that no signature or app icon went to the model". It got "about half" the style. Then free edits on the pixels, built here. The author's verdict: **"No not like this...."**, then "Let's hold on this for now." (`prompts/refs/STYLE_TEST.md`; `97ca19ca` to `d0f65c0f`, 30 Nov)

### 2.7 This explainer: the style carried by code (3 Dec)

- The brief asked for "great animation similar to the videos we have made in Claude YouTube" (`claude-youtube/making-of-cines-engine/design/DECISIONS.md` line 7).
- So the kits, engine and tools were copied from `claude-youtube/i-told-one-person` (line 9; `d6566114`). Style frames followed in `d40d8679`.
- No video was studied. Once a style is in code, copying the code copies the style.

---

## 3. The method, step by step

What the cases above have in common. Each step names its source.

1. **Get the file itself.** A file in the session, or a direct download from Drive. Not a YouTube link. (1.1)
2. **Measure the whole.** Length, frame size, frame rate. The cuts: shot count, median shot, cuts a minute. The words: a local Whisper transcript with times, words a minute, gaps. The loudness. (Prize `REFERENCES.md`)
3. **Look at it as a page.** A contact sheet: one frame per cut, or evenly spaced (`contact_sheet.py video.mp4 out.jpg --n 16`). Number every frame. (2.1, 2.2)
4. **Look at the motion separately.** 12 fps strips around key moments; frame differences. Count what moves. (2.2; series reviews)
5. **Measure colour and light.** Palette coverage, luma levels, Lab a* and b*. (2.1, 2.3)
6. **Write the style down.** In words, each claim pinned to a frame number or a timecode, and the numbers as targets. (`STYLE_STUDY_environments.md`, `REFERENCES.md`)
7. **Sort grammar from content.** What we take, and what we don't. Include what makes the reference *itself*, or the result is generic. (research ref line 46; Oren lesson 72)
8. **Build to the page, not to the frames.** In code: a kit, a palette, rules. In prompts: style words. Never the other film's frames. (2.1; AI Film ref lines 167, 182)
9. **Check your own work with the same tools.** The same contact sheets and counts on your preview. Missed targets are facts. (research 05 line 434)
10. **Let the author judge.** Claude's reading is marked as a reading. (WoH `LESSONS.md` line 477: "my reading, not the author's instruction")

---

## 4. The house rules, and where each is written

| Rule | Where |
| --- | --- |
| "**Grammar, not content**: a reference lends pace, cut rhythm, framing habits, palette logic, prompt structure — never shots, characters, text, music or footage. No recreation of a specific film, game, trailer or character." | research ref line 46 |
| "What we borrow is grammar (pace, framing habits, labelling, palette logic), never shots, characters, text, music or footage." | Prize `design/REFERENCES.md` line 3 |
| "Frames from other films are never attached to a generation." | AI Film ref line 182 (Oren branch) |
| "**No style frames:** a MOVIE COLOR block … is copied unchanged into every prompt" | AI Film ref line 167 (Oren branch) |
| Study frames "stay out of the repository and are **never given to the generator**" | Oren `design/STYLE_STUDY_environments.md` |
| "kept out of git … never attached to a generation" | D-Word `design/REFERENCES_STILLSLAB.md` |
| The frame board "is not committed (third-party frames)" | Prize `design/REFERENCES.md` |
| Signatures cropped away before a style picture went to a model; "No signatures, watermarks, handles or artist names" in the prompt | WoH `STYLE_TEST.md`; Oren `CHAR_oren_style_v1.txt` |
| Not on screen without the author's say-so: "frames from other films (the Villeneuve and Odyssey study sheets, StillsLab and FrameThrower frames), the illustrator-signed style pictures" | `claude-youtube/making-of-cines-engine/design/OUTLINE.md` lines 36–37 |
| "The reference stills are style targets; nothing generated goes into the picture." | `seven-days-of-no/design/DECISIONS.md` line 11 |

---

## 5. Not found

- **The *Seven Days* animatic.** Not in the repo. Nor is any record of how it reached the session, who made it, or how Osita made the 12 stills (the C2PA markers are in 2.1).
- **Who made `ref_video_sheet.jpg`.** The commit does not say. Its timestamps match the skill's script exactly (2.1).
- **The Prize frame board, the Odyssey study sheets, the StillsLab downloads, the TWELVE breakdown videos.** All kept outside the repo on purpose.
- **A case where Claude was given a video and asked to copy its style for a new video in the series.** It did not happen after *Seven Days*. The later videos copied the code.
- **A case where Osita gave a YouTube link that worked.** None. The one recorded link was not watched.
- **A measured comparison of the finished *Seven Days* against its animatic** (pace, cuts). Not made.
- **The author's verdict on the drawn cathedral.** "No verdict of its own" (`STYLE_TEST.md`).

---

## 6. What can be shown

### 6.1 Osita's own material (safe to show)

| Path | What it shows |
| --- | --- |
| `origin/main:claude-youtube/seven-days-of-no/frames/SF1_office.png`, `SF2_living.png`, `SF3_street.png` | The look rebuilt in code: the result of the study |
| `origin/main:claude-youtube/seven-days-of-no/frames/SHEET_cast.png`, `SHEET_poses2.png` | The kit's cast and poses |
| `origin/main:claude-youtube/seven-days-of-no/kit/pov.js` (lines with `ref` and `animatic`) | The references cited in code. Good on screen as text. |
| `origin/main:claude-youtube/youve-changed/frames/SHEET_cameos.png` | The style carried forward: the same faces, video after video |
| `origin/main:claude-youtube/i-told-one-person/frames/SHEET_heroine.png` | A new character in the same style |
| The two stills rendered for research 08: `.../scratchpad/extra/youtube-series/frames/seven_days_w-photo.png`, `i_told_one_person_w-vault.png` | The look, in finished frames |

**Ask Osita first** (theirs, not Claude's work; research 03 line 505):
- `seven-days-of-no/design/refs/*.jpg` and `ref_video_sheet.jpg`. These would show the "before" of the study best: a reference beside the kit's version. They carry Google's AI credentials (2.1).
- `seven-days-of-no/frames/SHEET_fix3.png`: reference 01 beside the kit's face.

### 6.2 Made here, for free

No frame was rendered for this note (research 08 used the two stills the brief allowed). Two text checks ran here and **worked**:

```sh
X=/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/style-from-video
R=/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/youtube-series/refs
python3 -I $X/scripts/palette_check.py $R/02_poses.jpg 3A8594 FCEBCB
#   #3A8594  6.82 % of pixels within +-10
#   #FCEBCB  4.68 % of pixels within +-10
python3 -I $X/scripts/sheet_times.py 45.0 16
#   0:01.41 0:04.22 0:07.03 … 0:43.59   (the labels on ref_video_sheet.jpg)
```

- `$R` holds the 13 reference files, copied out of `origin/main` for measuring. Not for showing without Osita's say-so.
- Both scripts are mine, about 20 lines each, in `$X/scripts/`.

**Commands for later** (not run here, to spare the shared cores):
- A contact sheet of one of Osita's own finished videos, the way a reviewer sees it:
  `python3 .claude/skills/cines-engine/scripts/contact_sheet.py out/i_told_one_person_1080p.mp4 sheet.jpg --n 16`
  (needs the master, which is not in git; render it first, or use any preview Osita has).
- A strip of one sequence from the code, no video needed: `node tools/strip.js Q02 1 out.jpg` in any of the four series folders.

### 6.3 Must not be shown (may be named)

- Frames from the Prize reference films (fern's and the Dark Web film), and the frame board.
- StillsLab frames (*Arcane*, the Spider-Verse films, *Prisoners*, the D-Word galleries) and any FrameThrower frame.
- The Odyssey and "Art of Composition" reels, and their study sheets.
- The *Athena* and *Get Out* breakdown videos.
- The illustrator-signed style pictures: the seven sent for *The Weight of Heaven* (outside the repo), and Oren's `refs/style_test/STYLE_1` to `STYLE_6` (committed). Also the takes made from them (`STYLE_C01_t1` and the edits), since they were built on those pictures.

### 6.4 Ideas for the picture

- A video sliding into a machine and coming out as a contact sheet, then as numbers: 334 shots, 2.4 s, 163 words a minute.
- The hoodie's teal pulled from a reference with an eyedropper: `#3A8594`, 6.82%.
- A code line on screen: `// a run … (the reference animatic's 0:26)`.
- The rule as a card: "borrow the method, never the frame".

---

## 7. Draft narration

*About 250 words. Plain, for Osita to rewrite.*

> Can you hand Claude a video and say: make it like this?
>
> Sort of.
>
> Claude doesn't watch a video the way you do. It can't sit back and feel the pace. So it takes the video apart. It pulls out frames, one at every cut or one every few seconds, and lays them on a single page. It counts the cuts. It writes down every word, and when it was said. It measures the colours. Then it writes the style down, in plain words and numbers.
>
> For *Seven Days of No*, Osita sent twelve stills and a forty-five-second animatic. The animatic was laid out as sixteen frames on one sheet. It took the teal of the hoodie straight from the pixels. Then it built a kit in code to hit those targets. No frame of the references is in the video itself.
>
> For a documentary, Osita sent two films. Claude cut them into 334 shots and 198 shots, and came back with targets: about two seconds a shot, about a hundred and sixty words a minute.
>
> There are rules. Borrow the method, never the frame. Someone else's frames can be studied. They never go into a generator. And a picture signed by an illustrator is not ours to take.
>
> And there are limits. Numbers tell you what a style does. They don't tell you why it works. Once, Claude played it safe and left out the very things that made the style. Another time, Osita looked at a test and said: no, not like this.
>
> That part is still Osita's job.

---

## 8. Sources

**On `origin/main`:**
- `claude-youtube/seven-days-of-no/design/DECISIONS.md` lines 10–13, `design/SEQUENCES.md` line 5, `design/refs/`, `kit/pov.js`, `kit/sets.js`, `src/SHEET_fix3.html`, `audio/README.md` line 35
- `claude-youtube/i-told-one-person/design/REVIEW_preview1.md` lines 4–9
- `.claude/skills/cines-engine/references/research.md` lines 3, 8–9, 38, 46
- `.claude/skills/cines-engine/scripts/contact_sheet.py` line 33
- `claude-youtube/making-of-cines-engine/design/DECISIONS.md` lines 7–9, `design/OUTLINE.md` lines 36–37
- Commits `5009c02c`, `d6566114`, `d40d8679`

**On `origin/ccr-1ecbd2a4-3qp65v`:** `claude-youtube/prize-that-became-a-prison/design/REFERENCES.md`, `design/REFERENCE_DECISION.md`; commits `5fcd0cb0`, `0c982032`, `ad9428e3`.

**On `origin/ccr-0244e8fe-7z8rbw`:**
- `ai-film/twelve/design/DECISIONS.md` line 26, `design/BIBLE.md`, `tools/look_grade.py`; commit `a8b985bc`
- `ai-film/d-word/design/REFERENCES_STILLSLAB.md`
- `ai-film/the-weight-of-heaven/LESSONS.md` lines 362, 455–477; `prompts/refs/STYLE_TEST.md`; commits `97ca19ca` to `d0f65c0f`

**On `origin/ccr-a1ca9fd6-0m96vq`:** `ai-film/my-name-is-oren/design/STYLE_STUDY_environments.md` (`ff69913b`), `LESSONS.md` lines 81–82, `prompts/refs/CHAR_oren_style_v1.txt` (`004aee6c`); `.claude/skills/cines-engine/references/ai-film.md` at `ad7c474c` lines 167, 182.

**Other research notes:** 01 (The Weight of Heaven), 03 (what may be shown, line 505), 05 (the Prize, lines 313 and 434), 08 (the series).

**Memory (read only):** `reference_cloud_session_drive_upload_limit.md` (Drive direct download), `reference_gemini_key_checks_monthly_cap.md` (paid watching checks; Whisper cannot tell whose voice), `reference_ai_film_composition_odyssey_reel.md` (the two "Art of Composition" reels).

**Measured here (4 Dec 2026):** the palette coverage; the contact-sheet timestamps; the C2PA markers in `design/refs/*.jpg`; the count of reference citations in the kit.
