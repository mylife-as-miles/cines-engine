# How I Made One More Christmas: what went wrong, and what it taught

Written on 24 December 2026 from this video's record: `DECISIONS.md`, `REVIEW_round1_picture.md`, the sequences'
headers and the commits. The video was made on 13–14 December, after the competition. It is the second making-of in this
engine; the first is `claude-youtube/making-of-cines-engine`.

## The mistakes

### 1. Starting before studying the first explainer

- **What happened.** The brief was a making-of "just like" the author's earlier one. The author had to say it again:
  "check it out before you know what you're doing".
- **The fix.** The earlier explainer's engine, kits, sound library and round-2 standards were copied from main and
  read before the script:
  - one studio;
  - one author's chair, with the author never drawn;
  - moving clips on the dark monitor, stills on cream prints;
  - text at least 48 px, never on screen before its word.
- **The rule.** "Like the last one" means read the last one first: its README, DECISIONS, review and engine. Then
  write the plan.

### 2. Two untrue clauses were voiced

- **What happened.** Fact-checking agents found two claims that the record does not support, after the paid narration
  was made:
  - C05_02 said the prompt's fifteen sections end "with every cut and its time". The cut list is section 8 of 15.
  - C05_06 named "a fourth button" among the faults already seen. It is in the prompt's negatives as a guard, and no
    record shows one was seen.
- **The fix.** Both clauses were cut from the reading in its pauses, joined with 8 ms crossfades (`cut` in
  `design/script_src.py`). The pitch falls at each new line end, so no new paid take was needed. The video is 3.1 s
  shorter.
- **The rule.** Check every claim in the script against the cited file before paying for the voice, not after. Every
  line in `research/01_one_more_christmas.md` carries its source. Use that discipline on the script itself too.

### 3. A pause was placed inside a word

- **What happened.** C08's 2 s pause for the film's own sound (the chase stopping dead, the gift landing) was first
  placed inside the word "Later". An agent caught it.
- **The fix.** It was moved to the gap before the word.
- **The rule.** Place every `air` and `cut` on a word boundary taken from the word times. Listen to every edit point.

### 4. A frame made the upscale look worse than it is

- **What happened.** C09's first 4K frame was drawn blurred, to show that the upscale adds nothing. That told the
  viewer it was worse than the 1080p, which is not true either.
- **The fix.** The 4K frame is drawn the same as the 1080p, only bigger, with no blur.
- **The rule.** Show a result as it is, neither better nor worse. "Where it falls short" is honest only when it is
  exact.

### 5. The reviewer's timing claims were wrong

- **What happened.** The picture reviewer said that HOLD and the Seedance chip land early. Checked against the word
  times:
  - HOLD lands on "holds";
  - the voice starts "Seedance" at 177.10 s, and the chip lands at 177.31 s.
  The reviewer had judged timing from loudness.
- **The rule.** Check a reviewer's timing claims against `audio/vo/words.json` before changing anything. A review is
  evidence, not an order. Its picture findings were right, and all but one were fixed.

### 6. Three chapters failed the first review

- **The scores.** One fresh reviewer, frames only, the fixed 10-item rubric, a bar of 7.5. Three chapters fell short:
  - The prompt (C05): 7.3. It is text-heavy, and its scroll slices lines.
  - The edit and the review (C07): 7.0. From 3:40.3 to 3:45.0, on "the picture reviewer judged it on the picture
    alone", nothing in the frame changed and the hero was off screen, at the chapter's most important moment.
  - A score written in code (C08): 7.8 on the mean, but the hero, the viewer's stand-in, was never on screen. That item
    scored 5, under the floor of 6.
- **The fixes** are in DECISIONS:
  - C07's cards land on "picture", "sound" and "entry"; on "the picture reviewer", PICTURE steps forward, the others
    dim and a scan line reads the cut;
  - C09 gets a WHAT FELL SHORT header and an amber, not teal, 4K chip;
  - C02's logline is live text;
  - C08 has the hero on all three lanes.
- **Deferred.** C05's redesign was not done in a hurry. A nearly empty frame of about 2 s at 1:16 (C03) also remains.
- **The rule.** No second round was run, so the handbook's "stop when two rounds do not improve" was not met. Say that
  plainly to the author, as was done, rather than calling the video finished.

### 7. Text drawn into a picture came out too small

- **What happened.** C02's logline was a picture of the bible's page. Its type came out at 41 px, under the 48 px rule.
  The first ring drawn around "centerpiece" crossed the card's edge and the word "of".
- **The fix.** The logline is live text at 58 px, in two centred lines with room after "centerpiece". The ring now holds
  that word alone.
- **The rule.** Measure the size of every line of text on screen, including text inside screenshots. When a screenshot's
  text is the point, set it again as live text.

### 8. Automatic caption placement failed

- **What happened.** The burned captions were first placed by an edge-density test: move a caption up where the bottom
  band is busy. It counted floors and legs as busy and sent about 14 captions to the top, where several covered labels.
- **The fix.** A hand-set table (`PLACE` in `tools/burn_captions.py`):
  - low, top or top-high;
  - a fixed point beside a list;
  - or a split into one-line captions at the word each part starts on.
  21 of 74 captions sit away from the default. Each placement was checked on three frames of the caption
  (`--sheets`).
- **Two misses, caught on the check sheets.** Caption 33 hit a fourth size chip (0.80) that had not been noticed, and
  caption 43 overlapped the pink print.
- **The rule.** Place burned captions by looking at every one on the picture, not by a heuristic. Keep the placements
  in a table so a re-render keeps them.

### 9. Tool gotchas that cost renders

- `node tools/frame.js SEQ w:word` searches the whole narration, not just that sequence: `w:platter` rendered a C07
  frame. Use times relative to the sequence's start.
- `contact_sheet.py` takes its times separated by spaces, not commas.
- A Bash call's working folder can reset. Use absolute paths.

### 10. Renders lived only in the container

- **What happened.** When the session's container was replaced, `out/` and `source/` went with it: the renders, the
  mix, the caption burns and the author's CapCut clips. By design none of them are in git.
- **What survives.** The deliverables survive as the files sent to the author: `omc_1080p.mp4` and
  `omc_1080p_subtitled.mp4`. Everything else rebuilds from source once the clips are back in `ai-film/one-more-christmas/
  source/`, about 13 minutes for the picture.
- **The rule.** Send every deliverable the moment it is made, and push the source after every working session. Renders
  are rebuilt, not stored. Client footage is never committed.

## What worked, and should be kept

- **A stand-in clock before the paid voice.** `tools/scratch_clock.py` timed the script at the first explainer's
  measured pace (2.48 words a second). The style frames and sequences were built on it, and the real word times then
  overwrote it.
- **Four agents built the ten chapters in parallel** from one team note (`design/ENGINE_NOTES.md`), each with its own
  media script and no shared-file changes. Their departures were recorded in the sequence headers. Every chapter was
  checked again on the final clock.
- **Every shot anchored to a spoken word** (`W('word', {after: …})`), so retiming the narration moves the picture with
  it.
- **Real video laid in after the render.** `tools/inserts.py` keeps the drawn picture deterministic while the film's
  clips play on its screens.
- **Pauses for the film's own sound** (`air`), and a bed that is silent under the clips and stops dead with the chase.
- **The sound check on every video:**
  - earshot measure on every stem and on the MP4: −14.0 LUFS, true peak −2.0 dBTP after AAC;
  - the ear models' timeline and sheet, read for anything odd;
  - the music's taste left to the author's ears.
