# Research 08: the Claude YouTube story videos

For the explainer "How We Make Films with Claude", by Osita Miles.
Written 4 December 2026. Facts only, each with its source.

- **Reference state:** `origin/main` (tip `44ad09fb`, 1 Dec 2026). Read with `git show origin/main:<path>`.
- **The four folders:** `claude-youtube/seven-days-of-no/`, `claude-youtube/firstborn/`, `claude-youtube/youve-changed/`, `claude-youtube/i-told-one-person/`. Below, a path with no folder in front belongs to the video being discussed.
- **Skill reference:** `.claude/skills/cines-engine/references/claude-youtube.md` (188 lines on main). Cited below as "YouTube ref". Its section on these videos is lines 36–153.
- "(measured here)" marks a number I measured in this container on 4 Dec 2026.
- "(memory)" marks a fact from the user's Claude Code memory notes, not from the repo.
- Scratch folder used below, called `$X`:
  `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/youtube-series`

---

## 0. Ten lines

- Four narrated cartoon videos are on main: *Seven Days of No* (3:45), *Firstborn in an African Home* (6:50), *You've Changed* (4:39) and *I Told One Person* (3:35). All four were built on 28 and 30 November 2026.
- **The series has no name in the repo.** "Beyond the Ordinary" is in no file, commit message or branch. The files say only "the series" or "the channel's series".
- Each video starts from Osita's own recorded narration. That recording is the clock. Whisper (free, local) gives every word a time, and every shot and sound is pinned to a word.
- No voice was generated for these four. The narration is the author's recording, used whole (one spoken slate was cut from the first).
- The look came from Osita's references for the first video: 12 stills and a 45 s animatic. Claude rebuilt that look in code, as a posable figure rig and drawn sets, with colours sampled from the references.
- Nothing generated is in the picture. Every frame is drawn by Canvas 2D code, so any frame can be re-rendered here for free.
- Each video copied the last one's kits and added to them. Expressions went from 15 to 32, poses from 18 to 45, set drawings from 29 to 108. Old sheets must still render pixel for pixel the same.
- Sound: Lyria 3.5 music beds moved into one key, effects 12–15 dB under the voice and panned to their place on screen, mixed to −14 LUFS.
- A fresh reviewer scored each preview on a fixed 10-point rubric. *Seven Days* never reached the 7.5 bar (7.2, 7.0, 7.4) and Osita signed it off anyway. The other three passed at 7.7 or 7.8.
- Each shipped with captions, chapters, title options, a description, a pinned comment and three thumbnails. No Shorts or vertical cuts exist. After each, a commit called "Skill: what … taught" wrote the lessons into the skill.

---

## 1. What the series is

### 1.1 The name, exactly

I searched every branch on the remote (`git grep -i` on each `origin/*` ref) and every commit message (`git log --all -i --grep`).

| Searched for | Found |
| --- | --- |
| "Beyond the Ordinary", "beyondtheordinary", "beyond ordinary" | **nothing**, in any file on any branch. The only commit messages with "beyond" are about rain and a tote seam. |
| A channel name, handle, end-card text or playlist name | **none**. The end screens and descriptions name no channel. |
| What the files call it | "the series" and "the channel's series" (`firstborn/design/brief.md` line 3; `youve-changed/design/brief.md` line 3; `i-told-one-person/design/brief.md` line 3); "the series playlist" (the upload settings in each `publish/description.md`); "the Claude YouTube series' look" (`claude-youtube/making-of-cines-engine/design/DECISIONS.md` line 9) |
| Playlist ideas | Each later `publish/titles.md` suggests its own title as "a good playlist name". |

- So "Beyond the Ordinary" is the author's own name for it, and the repo has never heard it. If the explainer uses the name, it comes from Osita, not from the files.
- A different "channel" exists on an unmerged branch (`origin/ccr-1ecbd2a4-3qp65v`): dark investigative documentaries with a noir kit, such as *The Prize That Became a Prison*. It is separate from these four. Research 05 covers it.

### 1.2 The four videos

| | Seven Days of No | Firstborn in an African Home | You've Changed | I Told One Person |
| --- | --- | --- | --- | --- |
| Full title | *What If You Said No to Everyone for 7 Days?* | *Firstborn in an African Home* | *You've Changed* | *I Told One Person* |
| Folder | `seven-days-of-no/` | `firstborn/` | `youve-changed/` | `i-told-one-person/` |
| Place in the series | first | second | third | fourth |
| Length | 225.5 s (3:45) | 409.5 s (6:50) | 278.6 s (4:39) | 214.5 s (3:35) |
| Narration + end screen | 217.5 s + 8 s | 401.5 s + 8 s | 270.6 s + 8 s | 206.5 s + 8 s |
| Words spoken (Whisper) | 554 | 1,147 | 670 | 562 |
| Words a minute | 153 | 171 | 149 | 163 |
| Sequences | 12 | 10 | 12 (91 shots) | 9 |
| Sound cues | 136 | 163 | 182 | 161 |
| Captions | 89 | 140 | 102 | 79 |
| Chapters | 11 | 9 | 11 | 8 |
| Master | 75 MB | 242 MB | 137 MB | 108 MB |
| Picture render | about 3 min, 3 workers | about 10 min, 4 workers | about 8 min, 4 workers | about 7 min, 4 workers |

All four: 1920×1080, 24 fps, H.264 at CRF 18 capped at 12 Mbps, AAC 320 kbps stereo at −14 LUFS. The renders are not in git; each README says "it was sent to the author".

Sources: each `README.md`; the merge commits (below); YouTube ref lines 36–153. Words counted from each `audio/vo/words.json`, captions from each `publish/*.en.srt`, chapters from `publish/chapters.txt` (measured here). Words a minute = words ÷ narration length (measured here).

### 1.3 Dates and commits

All four were made in one Claude Code session and merged to main later. Times are UTC.

| Video | First commit | Last production commit | Production commits | Merge | Skill commit |
| --- | --- | --- | --- | --- | --- |
| Seven Days of No | `5009c02c` 28 Nov 14:01 | `cf49fe7e` 28 Nov 16:26 | 33 | `e2109e9f` 29 Nov 06:17 | `cf8ede1a` 29 Nov 06:18 |
| Firstborn | `bc052f4b` 28 Nov 17:55 | `66f08611` 28 Nov 20:24 | 30 | `2bbf429d` 29 Nov 08:37 | `ff28a26c` 29 Nov 08:38 |
| You've Changed | `017b96e6` 30 Nov 13:38 | `090f8b49` 30 Nov 15:53 | 22 | `f6106367` 1 Dec 14:59 | `44ad09fb` 1 Dec 15:00 (both) |
| I Told One Person | `ca20708a` 30 Nov 15:54 | `e30e2c11` 30 Nov 18:20 | 23 | `99cd4d2f` 1 Dec 14:59 | (same) |

- From first commit to last, each took about two and a half hours: 2 h 25, 2 h 29, 2 h 15, 2 h 26 (measured here, from commit times). Commits are snapshots, so this is the span of the commits, not of all the work.
- *You've Changed* and *I Told One Person* overlapped. The second was started in its own git worktree while the first was finished (YouTube ref, "Building two at once").

Source: `git log --no-merges origin/main -- claude-youtube/<folder>`.

### 1.4 What each one is about

- **Seven Days of No.** The narrator puts "you" through a week of saying no to everyone: the boss, a friend, Mom, a coworker, a stranger. On Saturday you find "a real answer". The advice: say "let me think and get back to you", and choose on purpose. (`seven-days-of-no/README.md`)
- **Firstborn in an African Home.** "You" are the firstborn of an African family: born and hired, promoted at six when a baby arrives, the family bank after the first salary, every wedding's rice at thirty. Then it turns sincere: the pressure is love said loudly. (`firstborn/README.md`)
- **You've Changed.** You said no once, politely, and now everyone says the same two words. Shock, guilt, the family committee, and the verdict: "You did not change. The ATM went offline." (`youve-changed/README.md`)
- **I Told One Person.** You told only your best friend that you might quit to start something. By six your uncle asks how the business is going. The secret travels like a parcel with a face, with a TRACKING UPDATE card at every stop. (`i-told-one-person/README.md`)

---

## 2. How the first one was made (*Seven Days of No*), step by step

The skill calls this "the *Seven Days of No* method" (YouTube ref line 36). The later three follow it.

### 2.1 The brief

- `design/brief.md`: "A POV explainer for YouTube (long-form, 16:9, about 3:38)". The voice: "the author's recording is final and sets every timing".
- `design/DECISIONS.md` records every choice: Look, Build, Sound, Captions, Music.
- The first commit, `5009c02c` (28 Nov 14:01): "production started (brief, decisions, the author's voice-over and style references)". So the voice and the references arrived together, at the start.

### 2.2 The narration: the author's voice, timed by Whisper

- **The voice is Osita's recording.** No text-to-speech was used for any of the four. (Each `design/brief.md`: "the author's recording … is final".)
- **One cut, asked about first.** The take had a slate read into it ("Take six. Day five, Friday. The stranger. Clips five and six."). `tools/vo_edit.py` cuts 108.20–113.30 s. Both cut points sit in pauses below −45 dBFS, joined with a 30 ms crossfade. Every later word moves 5.10 s earlier. The cut was confirmed in `3173655c`. The other three videos use the take whole. (`tools/vo_edit.py` docstring; each later README)
- **Word times from Whisper.** Whisper small.en, run locally for free, in overlapping windows of 25–28 s. Duplicated words at the window seams are dropped. (`youve-changed/tools/whisper_words.py`; YouTube ref lines 42–43)
- **What arrived, measured here:** all four narrations are 24 kHz mono MP3 at 96 kbps: 222.6 s (Seven Days, before the cut), 401.5 s, 270.6 s, 206.5 s.
- **Who speaks.** The files say only "the author's recording". `firstborn/design/brief.md` says "The narrator (a woman, off screen)". `seven-days-of-no/audio/CREDITS.md` says "His own recording". These two disagree (section 5).

### 2.3 The look: from Osita's references to code

- **What Osita sent:** `design/refs/`, 12 stills (`01_expressions.jpg` … `12_cast.jpg`, each 1376×768) and a 45 s "reference animatic". The animatic is not in the repo. A contact sheet of it is: `design/refs/ref_video_sheet.jpg` (16 frames). Research 09 covers how it was studied.
- **The look, in words** (`design/DECISIONS.md` line 10): "flat cartoon, thick even black outlines, flat fills with one soft shadow tone, a warm orange/peach palette with teal accents, big round heads, dot-and-curve faces." The hero: "bald round head, teal zip hoodie with white drawstrings, white trousers, teal trainers".
- **The rule** (`design/DECISIONS.md` line 11): "The reference stills are style targets; nothing generated goes into the picture."
- **Colours sampled from the references.** `kit/pov.js`: `// palette (sampled from design/refs)`. The hoodie is `#3A8594`, skin `#FCEBCB`, the friend's tee `#D14A44`, Mum's cardigan `#EC9547`, the stranger's jacket `#6E5893`. Measured here: `#3A8594` (±10) covers 6.82% of `02_poses.jpg`; the three cast colours cover about 1.5% each of `12_cast.jpg`.
- **The kit cites the references line by line.** `kit/pov.js` names a reference 15 times and `kit/sets.js` 23 times (measured here). Examples:
  - `// ref 01 'scared': a wide open mouth, top lip arched up, the upper teeth showing`
  - `// a run: long strides, a flight phase, arms pumping … (the reference animatic's 0:26)`
  - `// evening multiply … (ref 07: white -> #D2B9C2, skin -> #CEA596)`
  - `// big furniture a little heavier … (refs: desk edges ~4 px at 1920)`
- **Each set matched to its references** (`design/SEQUENCES.md` line 5): office (refs 04, 06, 09, 11), living room (03, 07), street (05), the plain teal ground (08).
- **Checked side by side.** `src/SHEET_fix3.html` draws reference 01's scared face beside the kit's (`frames/SHEET_fix3.png`).
- **Even the music came from the animatic:** "a light, cozy music bed under the voice (the reference animatic's register)" (`design/DECISIONS.md` line 12).
- **No captions burned in,** because "the reference has none" (`design/DECISIONS.md` line 13).

### 2.4 The kits

- `kit/pov.js` (`POV`): a posable figure. Joint angles, expressions (`EXPR`), poses (`POSES`), the cast (`CAST`) and props (`PROPS`). Age and outfit variants are dot-ids, such as `hero.kid`. (YouTube ref line 47)
- `kit/sets.js` (`SETS`): each set is a function that draws a place and returns its floor line and anchor points (`{floorY, anchors}`). A `<set>Front` layer draws what stands in front of the figures, such as counters and cots.
- The character kit's first pass `022bceaa`, the sets kit finished (ten sets) `03b331cd`, character fixes `104fcd84` (the mug and sip, smaller rounder hands, seated thighs, the bucket hat).
- **Style frames before sequences.** `091c48bc` added the style frames (`frames/SF1_office.png`, `SF2_living.png`, `SF3_street.png`), drawn from the kits, before any sequence was written.

### 2.5 The engine: the narration is the clock

- The Claude Film engine, ported to a narrated explainer (`film/engine.js`, `film/FILM.md`; `b0855031` "engine + 12 sequences").
- **Every shot and cue hangs on a word:** `W('Monday')`, `W('photo', 2)` (the second "photo"), `Wend` for the end of a word. A re-timed take re-times the video. (`README.md`, "The engine")
- Twelve sequences in `film/seq/`, planned beat by beat in `design/SEQUENCES.md`. A line from it: `"No." (70.2). "She says, fine" (73.1): a tight smile; "not fine" (74.7): one eye twitches.`
- **Rules on screen** (YouTube ref lines 52–55):
  - Text names, labels or shows a screen. It never repeats the narration.
  - Letters at least 44 px tall at 1080p (about a 64 px font for titles). Frames are checked scaled to 480 px wide, the size of a phone.
  - Something changes every 4–8 s, and no frame holds still: breath, blinks, a slow push.
- **Eyelines are the acting.** The first review found who looks at whom unreadable. `turn` and `look` became relative to the figure's facing, with a `lookAt` point (`8cea9fe1`). The thumbs-up first came out pointing down. (YouTube ref line 51)

### 2.6 A team of agents

- "Characters, sets, engine, sound, packaging and thumbnails each own their own files, guided by one shared team note … The orchestrator relays requests between agents, commits snapshots and runs the reviews." (YouTube ref lines 64–65)
- The commit log shows it: *Firstborn*'s log has 8 snapshot commits, such as "review-fix work in progress from the agents (snapshot)" (`b3917626`, `25ee1479`, `0e6b0ff0`, `17380d46`).

### 2.7 Sound

- **Music:** Lyria 3.5. Five takes were asked for (`audio/score/requests.json`, T1–T5, 28 Nov 14:30–14:32). T1 was not used. T2–T5 became four beds: main, hushed (guilt and the insight), lift (the photo and the advice), closing. All moved into one key so they crossfade without a clash: "Lyria ignores the key it is asked for" (`audio/README.md` line 35). The lift take was moved down a semitone with rubberband, tempo kept.
- **Effects:** 40 made, 36 used. Synthesised, Stable Audio, and CC0 recordings already used in *One Too Many*. Each checked by earshot (`audio/sfx/check.json`). The "NO!" burst is "97% a cartoon boing" to earshot, and the spoken "no" stays "96% clear". (`audio/README.md` lines 29, 64)
- **Levels:** story effects 12–15 dB under the voice, so they carry on phone speakers (`9b55bb57`). Pops at least 20 dB under, and fewer: 57 became 25 (`0accfe0c`). The burst lands at the end of its word, not the start (`d37a1dee`). Effects panned to their place on screen from the cue sheet's `x`.
- **The first mix was mono.** Fixed in `4b564b10`. Mono downmix checked: −14.02 LUFS against −14.0 in stereo.
- **The master:** −14.0 LUFS integrated, −1.5 dBTP true peak (−1.4 after an AAC encode), music ducked about 15 dB under the voice. (`audio/README.md` lines 90–96)

### 2.8 Reviews and fix rounds

- **How a reviewer "watches":** a fresh agent that did not make the video. For *I Told One Person*: "108 frames, one every 2 s, on four 6×5 sheets", then "12 fps strips around 45 or so key words", "phone-size (480 px) crops of every text-bearing card", freezedetect, ebur128, and earshot on chosen sounds (`i-told-one-person/design/REVIEW_preview1.md` lines 4–9). Seven Days: "watched … as contact sheets (picture alone first)" (`REVIEW_preview2.md` line 3).
- **The rubric, 10 criteria:** beat clarity (picture alone), sync to the words, picture adds to the words, characters and acting, staging, motion, phone text, pacing, tone, polish. Bar: a mean of 7.5, nothing under 6. (YouTube ref line 68)
- **Seven Days' rounds:**

| Commit | Time | What |
| --- | --- | --- |
| `88f6e672` | 15:24 | Review 1: 7.2, fail, eight fixes |
| `6635aceb` | 15:36 | Fix round 2: a new hook, close-ups in the calls, eyelines, the boss's thumbs-up, a bigger recap |
| `c39e4c7c` | 15:51 | Review 2: 7.0, fail |
| `aa5c0868` | 15:57 | Fix round 3: chair at the desk, eyelines, the No gesture, Saturday timing |
| `8aafa7ee` | 16:11 | Review 3: 7.4 |
| `cf49fe7e` | 16:26 | Fix round 4 and the final 1080p |

- "That is under the 7.5 bar, so the author got the video with what was still short said plainly, and signed it off." (YouTube ref line 67)

### 2.9 Packaging for upload

- `publish/`: captions `.srt` and `.vtt` (made by `tools/make_captions.py`), `chapters.txt`, `titles.md`, `description.md` (with tags and credits), `pinned_comment.md`. All in one commit, `f1678af4`; the thumbnails in `ea810218`.
- `titles.md`: "Eight options, all under 60 characters, the hook in the first words (a phone cuts a title at about 40 to 50 characters)." The title says the premise; the thumbnail shows "a consequence or a feeling".
- **Thumbnails:** three posters drawn with the kits (`src/THUMB_youtube.html?v=a|b|c`), for YouTube's Test & Compare. Each 2–4 words at the top, "nothing in the bottom-right corner where the timestamp sits".
- **Export:** picture rendered with `--no-audio`, then the mix is muxed in. "Flat cartoon with no grain stays small: 75 MB for 3:45." (YouTube ref line 71)

### 2.10 Shorts and vertical cuts

- **None** for any of the four. No 9:16 render, no Shorts folder, no vertical crop is in any of the four folders or their commits.

---

## 3. The next three: what changed

### 3.1 Side by side

| | Seven Days | Firstborn | You've Changed | I Told One Person |
| --- | --- | --- | --- | --- |
| Kits copied from | (new, from the refs) | Seven Days | Firstborn | You've Changed |
| Narration | cut once (the slate) | whole | whole | whole |
| Cast | the bald teal-hoodie hero + 5 | a whole African family, new sheets (`SHEET_family`) | cameos from the series' faces (`SHEET_cameos`) | cameos + a new heroine (`SHEET_heroine`) |
| Music (Lyria) | 4 beds, one key | 5 takes, E-flat | 4 takes, E-flat | 5 takes, E-flat |
| Effects | 36 | 68 | 52 new | 22 new |
| Reviews | 7.2, 7.0, 7.4 (never passed) | 7.3 → 7.8 | 7.4 → 7.7 | 7.55 → 7.7 |
| Peak before AAC | −1.5 dBTP | −1.5 dBTP | −1.5 dBTP | −2.0 dBTP (−1.8 after AAC) |
| Thumbnails | 9 MISSED CALLS / PREPARED FOR WAR / BODY SAYS NO | CARRYING EVERYONE / CAN'T RESIGN / THE FAMILY BANK | THE ATM WENT OFFLINE / YOU'VE CHANGED. / UPDATE INSTALLED | I AM A VAULT / CONTENTS CHANGED / SHIPPED. EXPRESS. |

Sources: each `README.md`, `design/DECISIONS.md` and final-mix commit (`66f08611`, `090f8b49`, `e30e2c11`); YouTube ref lines 73–153.

### 3.2 Firstborn in an African Home (28 Nov)

- "The author asked for the hero exactly as he was." His younger ages are the same design made smaller; the parents get `young` variants. (YouTube ref line 79)
- The cast was settled in DECISIONS: "an African family drawn with warmth and dignity, never caricatured, in everyday Nigerian-flavoured dress". Naira amounts on screen, no real brands or banks. (YouTube ref lines 80–82)
- The order of work: cast and set sheets, the full timeline, a preview with narration alone (sent while the music was still being made), the mix, a review, a fix round with all agents at once, a fresh reviewer, polish, the master. (YouTube ref lines 83–89)
- **A bug in the word times.** A loose rule for dropping duplicate words at Whisper's seams "cost *Firstborn* two real 'You's". Now a repeated word is dropped only when it starts inside the previous one. (YouTube ref line 43)
- **Reviewers caught:** figures' feet showing below counters, dissolves stacking two faces, a wall clock behind a head reading as a hat, cousins mistaken for siblings, 18 sound actions with no sound. (YouTube ref lines 90–108)
- Final mix: "all 163 cues audible, impacts about 9 dB under the voice" (`66f08611`).

### 3.3 You've Changed (30 Nov)

- **Casting from a sheet.** Osita sent a list of roles; Claude drew each role with a face the kits already had and sent the sheet before building (`src/SHEET_cameos.html`, `frames/SHEET_cameos.jpg`). "Most of the comedy comes from the same few faces reacting." (`design/brief.md` line 20)
- **A recast.** The doorway silhouette and the stranger were recognisable as the same man by his hat, so one was recast (to `fb_sister.grown`). (YouTube ref line 132; `ad28d3c2`)
- 12 sequences, 91 shots, 182 cues. Final mix: "a real ringtone, one wooden gavel, chalk off the words" (`090f8b49`).

### 3.4 I Told One Person (30 Nov)

- **"You" is a woman here.** The narration says "one of our daughters" and "a husband". The Characters agent drew `heroine`: the hero's face, line and teal hoodie, with three hair options. "The author picked one in a single question." "You" is drawn only through one role (`ART.YOU` in `film/art.js`), so the choice is one line. (YouTube ref lines 122–125)
- **One running gag, one card.** The tracking card slides up the same way at every stop with the same ding, and pays off on NOTHING TO TRACK. (YouTube ref lines 126–128)
- **Built in a git worktree** beside *You've Changed*. Transcription ran at low priority while the other rendered. (YouTube ref lines 144–146)
- **Uncertain captions.** When three Whisper models agree on a word that makes no sense, caption the best reading, record it, and ask the author to listen. (YouTube ref lines 147–151)
- Limiter at −2.0 dBTP before AAC: −1.8 after (`e30e2c11`).

### 3.5 How the kit grew (measured here)

| | Seven Days | Firstborn | You've Changed | I Told One Person |
| --- | --- | --- | --- | --- |
| Expressions (`EXPR`) | 15 | 23 | 28 | 32 |
| Poses (`POSES`) | 18 | 31 | 42 | 45 |
| Cast entries (`CAST`) | 6 | 18 | 18 | 19 |
| Set functions (of them `Front` layers) | 29 (6) | 56 (16) | 89 (20) | 108 (23) |
| `kit/pov.js` lines | 1,043 | 1,993 | 2,539 | 3,059 |
| `kit/sets.js` lines | 1,428 | 3,648 | 5,315 | 6,604 |
| `film/engine.js` lines | 346 | 346 | 346 | 346 |

- The engine never changed. Everything new went into the kits and the sequences.
- The rule: "A later video copies the kits and adds to them, never breaking them: old sheets must still render pixel-identical." (YouTube ref line 50). The *You've Changed* skill commit added a colour-aware pixel diff to check it (`44ad09fb`).
- The README still says "12 expressions, about 20 poses". That was true of the first plan, not of the kit on main.

---

## 4. What failed, and the lessons

From the three skill commits (`cf8ede1a`, `ff28a26c`, `44ad09fb`) and the fix commits.

| What went wrong | Where | The lesson written into the skill |
| --- | --- | --- |
| Who looks at whom was unreadable | Seven Days review 1 | Eyelines are the acting: `lookAt`, relative turns (`8cea9fe1`) |
| The thumbs-up pointed down | Seven Days | Check every pointing pose |
| 57 pops | Seven Days | Pops 20 dB under, and few: 25 (`0accfe0c`) |
| The mix was mono | Seven Days | Check stereo and the mono downmix (`4b564b10`) |
| Effects lost on a phone | Seven Days | Story effects 12–15 dB under the voice (`9b55bb57`) |
| A burst on the start of "no" | Seven Days | Bursts land at `Wend` (`d37a1dee`) |
| Three reviews under the bar | Seven Days | Send it with what is short said plainly; the author decides |
| Two real "You"s dropped | Firstborn | Drop a repeat only if it starts inside the last word |
| 18 silent sound actions | Firstborn | Every sound action on screen needs a sound |
| Cousins read as siblings | Firstborn | Side characters must not share the family's design |
| One cameo in two roles | You've Changed | Recast one of them |
| A see-through YES button read as ghosting | You've Changed | Make it opaque, or plainly ice |
| "Your cameo sheet", "the secret video" | You've Changed / I Told One Person | If the author names something not in the repo, say so and offer the series' faces |
| AAC raised the true peak | I Told One Person | Limit to −2.0 dBTP before AAC |

---

## 5. Not found, and conflicts

- **The name "Beyond the Ordinary".** Not in any file or commit on any branch. No channel name, handle or playlist name either.
- **Whether the videos were uploaded,** under which title and thumbnail, and how they did. The repo stops at "it was sent to the author".
- **Who wrote the scripts.** The files say the narration is "the author's recording". They never say who wrote the words.
- **Who the narrator is.** `firstborn/design/brief.md` says "a woman, off screen"; `seven-days-of-no/audio/CREDITS.md` says "His own recording". The four takes have a similar pitch (median about 190–205 Hz, a rough measure here, not an identification). Ask Osita before the explainer says whose voice it is.
- **The 45 s reference animatic.** Not in the repo. Only its contact sheet is.
- **How the references were made.** Not recorded in the repo. The 12 stills carry C2PA Content Credentials naming Google's generative AI (`trainedAlgorithmicMedia`), measured here in the file bytes. Ask Osita before saying anything about them on screen.
- **Shorts and vertical cuts.** None made.
- **Rendered masters and previews.** Not in git. Sizes and times come from the READMEs and the skill.

---

## 6. What can be shown

### 6.1 Committed in the repo (Osita's own work, on `origin/main`)

| Path (under `claude-youtube/`) | What it shows |
| --- | --- |
| `seven-days-of-no/frames/SF1_office.png`, `SF2_living.png`, `SF3_street.png` | The three style frames, drawn from the kits before any sequence |
| `seven-days-of-no/frames/SHEET_cast.png`, `SHEET_poses2.png` | The hero and his five co-stars; the pose sheet |
| `seven-days-of-no/frames/SET_*.png` (13) | Each set alone |
| `seven-days-of-no/frames/SHEET_thumbs.png`, `thumbs/thumb_a.jpg`, `thumb_b.jpg`, `thumb_c.jpg` | The three thumbnails |
| `firstborn/frames/SHEET_family.png`, `SHEET_family_adds.png` | The African family cast |
| `firstborn/frames/SHEET_review1.png` | A review sheet |
| `firstborn/frames/SET_*.png` (24), `thumbs/` | Sets and thumbnails |
| `youve-changed/frames/SHEET_cameos.png` (and `.jpg`) | The cameo casting sheet Osita cast from |
| `youve-changed/frames/SHEET_youve_changed.png`, `SET_*.png` (25), `thumbs/` | |
| `i-told-one-person/frames/SHEET_heroine.png` | The heroine beside the hero, three hair options |
| `i-told-one-person/frames/SHEET_cameos.png`, `SHEET_told.png`, `SET_*.png` (29), `thumbs/` | |

**Ask Osita first:**
- `seven-days-of-no/design/refs/*.jpg` and the copies in `firstborn/design/refs_seven_days/`: Osita's references, not Claude's work (research 03 says "theirs; ask before showing"). They carry Google's AI credentials (section 5).
- `seven-days-of-no/frames/SHEET_fix3.png`: it contains a crop of reference 01.

### 6.2 Rendered here from code, for free

Two stills, as the brief allowed. No paid service was called.

```sh
X=/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/youtube-series
cd /home/user/cines-engine
git archive origin/main claude-youtube/seven-days-of-no | tar -x -C $X/src \
  --exclude='*/audio/score/*.mp3' --exclude='*/audio/sfx/*.flac' --exclude='*/audio/vo/*.mp3'
cd $X/src/claude-youtube/seven-days-of-no
node tools/frame.js ALL w:photo $X/frames/seven_days_w-photo.png
#   ok  t=111.560 s  Q06 street: the stranger asks for a photo, "No."   (1.6 s wall)

cd /home/user/cines-engine
git archive origin/main claude-youtube/i-told-one-person | tar -x -C $X/src \
  --exclude='*/audio/score/*.mp3' --exclude='*/audio/sfx/*.flac' --exclude='*/audio/vo/*.mp3' --exclude='*/frames/*'
cd $X/src/claude-youtube/i-told-one-person
node tools/frame.js ALL w:vault $X/frames/i_told_one_person_w-vault.png
#   ok  t=32.560 s  Q02: "I am a vault"; a vault door swings shut behind him   (1.0 s wall)
```

**Both worked.** Outputs: `$X/frames/seven_days_w-photo.png`, `$X/frames/i_told_one_person_w-vault.png`.

- `frame.js` takes a time in seconds, or `w:<word>` (with `#n` for the nth time the word is said, and `+off` in seconds). That is the word clock in action: the frame is found by the word, not by a number.
- Other free commands in each folder: `node tools/strip.js Q02 1 out.jpg` (a strip of one sequence), `node tools/shoot.js src/SF1_office.html out.png` (a style frame, sheet or thumbnail page, e.g. `src/THUMB_youtube.html?v=a`).

### 6.3 Ideas for the explainer's picture

- A word from the narration lighting up, and the frame jumping to it (`w:photo`).
- The kit growing: the numbers in 3.5 as counters.
- The cameo sheet, then the same faces in three videos.
- The three Seven Days scores, 7.2, 7.0, 7.4, under a 7.5 line.

---

## 7. How to make one, in 10 steps

Distilled from YouTube ref lines 36–153 and the four folders.

1. **Record the narration.** It is final and sets every timing. Cut only what isn't narration (a slate), and ask first.
2. **Time every word.** Whisper small.en, locally, in overlapping windows. Drop a repeat only if it starts inside the last word.
3. **Write the brief and DECISIONS.** The look in words, the cast, the sets, the rules.
4. **Build the kits from the references.** Sample the colours. Cite the reference in the code. Draw style frames and sheets, and look before going on.
5. **Plan the sequences beat by beat**, each beat on a word, in `design/SEQUENCES.md`.
6. **Write the sequences** with `W('word')` anchors. Text never repeats the narration and reads at 480 px.
7. **Split the work** across agents who each own their files: characters, sets, engine, sound, packaging, thumbnails.
8. **Sound:** Lyria beds in one key, effects 12–15 dB under the voice, panned, the mix at −14 LUFS and −1.5 (or −2.0) dBTP. Check stereo and mono.
9. **Review with a fresh agent** on the 10-point rubric, from contact sheets, word strips and phone-size crops. Fix, then a fresh reviewer again.
10. **Package and teach.** Captions, chapters, titles, description, pinned comment, three thumbnails. Then a "Skill: what … taught" commit.

---

## 8. Draft narration

*About 250 words. Plain, for Osita to rewrite.*

> Before this video, there were four others. *Seven Days of No. Firstborn in an African Home. You've Changed. I Told One Person.*
>
> Every one of them started the same way. Osita recorded the narration and sent it over. That recording is the clock. Claude didn't read a single line. It ran a free speech model on the take and wrote down when every word lands.
>
> Then every shot hangs on a word. When the voice says "Monday", the card says Monday. Change the take, and the picture follows.
>
> The look came from Osita too: twelve stills and a short animatic. Claude can't hold a pen. So it built one. A figure you pose by its joints. Faces made of dots and curves. Rooms drawn as layers of code. It sampled the colours straight from the references. That teal hoodie is hex 3A8594.
>
> Then a small team of agents split the work. Characters. Sets. Sound. Thumbnails. A separate reviewer, who hadn't made anything, looked at every preview and scored it out of ten.
>
> The first video never cleared the bar. Seven point two. Seven. Seven point four. Osita got it anyway, with the gaps written down, and signed it off.
>
> Each video copied the last one's kit and added to it. Fifteen faces became thirty-two. Twenty-nine drawings of places became a hundred and eight. And every old drawing still has to come out pixel for pixel the same.
>
> Each one took about two and a half hours of commits. And after each, one more commit. Its name: what this one taught.

---

## 9. Sources

**Files (origin/main):**
- `claude-youtube/README.md`
- each video's `README.md`, `design/brief.md`, `design/DECISIONS.md`, `design/SEQUENCES.md` (Seven Days), `design/REVIEW_preview*.md`
- `seven-days-of-no/audio/README.md`, `audio/CREDITS.md`, `audio/score_plan.json`, `audio/score/requests.json`
- each `publish/` folder: `*.en.srt`, `chapters.txt`, `titles.md`, `description.md`, `pinned_comment.md`
- each `kit/pov.js`, `kit/sets.js`, `film/engine.js`
- `seven-days-of-no/tools/vo_edit.py`, `youve-changed/tools/whisper_words.py`, each `tools/frame.js`
- `.claude/skills/cines-engine/references/claude-youtube.md` lines 36–153
- `claude-youtube/making-of-cines-engine/design/DECISIONS.md` lines 7–13

**Commits:** the first, last, merge and skill commits in 1.3; `f1678af4`, `ea810218`, `3173655c`, `022bceaa`, `091c48bc`, `03b331cd`, `104fcd84`, `b0855031`, `0accfe0c`, `88f6e672`, `6635aceb`, `c39e4c7c`, `aa5c0868`, `8cea9fe1`, `4b564b10`, `d37a1dee`, `8aafa7ee`, `9b55bb57`, `ad28d3c2`.

**Measured here (4 Dec 2026):** word, caption and chapter counts; kit counts and line counts; narration formats and rough pitch; palette coverage; the C2PA markers in `design/refs/*.jpg`; the two stills in 6.2; the all-branch search for the series name.

**Other research notes:** 03 (what may be shown), 05 (the separate documentary channel), 09 (how the references were studied).
