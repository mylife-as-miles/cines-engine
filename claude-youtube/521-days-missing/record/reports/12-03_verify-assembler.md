# verify:assembler

*Helper report, 2026-12-03 23:52 UTC*

**works:** True

## checked

- Read AGENT_BRIEF.md, DECISIONS.md and tools/README.md, then ran every documented command on the proof (design/edit/test_cut.json): time, then render (0 of 5 shots stale, so the cache held), and after my fixes `all`. The rerun re-rendered the 3 type shots in 40 s and wrote the master, the 720p copy and the sheets in 1 m 31 s at nice 10 with 1 job.
- The edit list that time writes was byte-identical to the delivered one, compared through json.tool.
- Frame counts (ffprobe -count_frames): t01-01..05 = 122/146/133/287/335, matching the edit list. test_ch01.mp4 and test_ch01_720p.mp4 have 1023 frames each against 1023 in the edit list. Picture and audio both run 42.625 s. H.264 yuv420p, tagged BT.709 throughout. Audio is AAC 48 kHz.
- The narration: all 91 entries in lines.json have a wav that exists, each wav's length matches its `duration` within 0.02 s, every line's text is word for word script.json (91/91), and the edit list's voice texts equal the script. Total: 1,903 words.
- Narration placement (silencedetect at -60 dB): speech starts at 0.62 s, and the gaps after lines 01.01, 01.02 and 01.03 end at 10.06, 16.73 and 28.68 s, against line starts of 10.052, 16.724 and 28.659 on the clock.
- Loudness (ebur128 with true peak): the master, the 720p copy and test_ch01_vo.wav are all -27.4 LUFS with a true peak of -6.5 dBTP. No clipping.
- The audio team's two-chapter mix (out/audio/test_ch01_02.m4a): -14.2 LUFS, true peak -1.9 dBTP after AAC, LRA 2.3, no digital silence under -80 dB. This matches its own report.
- Picture: I read cuts_01.jpg and every2s_01.jpg, and a full-resolution grid of master frames 60, 240, 340, 640, 900 and 1022. No black frame (lowest mean luma 10.5), no label or credit in the picture, no flash at a cut.
- My own frame-difference scan of the master found no one-frame events. Each layer's last frames step smoothly: the super ends 2 frames short and is clean, the link's alpha fades in even steps of about 12 to 0, the counter and the word run to their cuts.
- Edge cases in the anchor clock, tried on a throwaway cut: `$`, `h` holds, a negative `@`, `+/-` seconds, weighted shots without an anchor, a layer offset under one frame, the tail. All timed correctly.
- make_cut.py: the same plan run twice gives the same md5. The drop override works, an override for an unknown id is reported, missing frames or graphics are listed and fall back to the dark ground, a day count becomes the counter, a date or place becomes a super, and the chapter super is inserted.
- Hard rules: none of the delivered files or output names contain a personal name (I checked every capitalised word). No network, API or paid calls appear in tools/ or gfx/test_signal.html. The test graphic is abstract amber (nodes, a line, rings) and copies nothing from the real game. The edit draws no labels; the sheet labels exist only on the sheets.
- The new --audio option: a review join with the two-chapter mix gave 1023 frames, with the AAC copied untouched (-14.1 LUFS, -2.0 dBTP on that stretch).
- Cleanup: I deleted every scratch output (out/vcheck, the EDL_vcheck_tmp files, out/film/vcheck_tmp*, my scan script). out/film is 48 MB; about 3.5 GB is free.

## faults

- **severity:** important
  
  **where:** tools/type.html, qOf (the exit timing, old line 'const qOf = ...'), used by word, super and counter
  
  #### what
  
  The exit was not finished in the 0.5 s the assembler allows. Items leave with a 0.05 s stagger each, so a word of more than 5 letters is still on screen when its layer ends inside a shot, and then pops off in one frame. I reproduced it with a still: 'HUNTINGTON' with out=2.5 still had 6,400 pixels at alpha 240 one frame before its layer ends. I changed the stagger to min(0.05, 0.2/(n-1)) so the exit always ends by out + 0.5 s. Words of 5 letters or fewer are unchanged. Afterwards, the same frame shows a 302-pixel sliver at alpha 100 in the middle of its normal sink.
  
  **fixed:** True
- **severity:** important
  
  **where:** tools/type.html, MODES.word
  
  #### what
  
  The word mode had no width guard. make_cut turns any plan `words` that are not a date or place into one 150 px word, so a phrase such as 'Wi-Fi only phone stays connected' would run off both edges of the frame. I made the size shrink so the word stays within the 140 px margins. With the fix, that phrase measures x 141 to 1775 and is fully legible.
  
  **fixed:** True
- **severity:** minor
  
  **where:** tools/assemble.py resolve_layers, the type layer's `out` (was max(0.6, ...))
  
  #### what
  
  With the old 0.6 s floor, a type layer shorter than 1.1 s that ends inside a shot started its exit too late and popped off at the end. I changed the floor to 0.05 s and added a comment explaining why. The proof's layers are all longer than that, so their output is unchanged.
  
  **fixed:** True
- **severity:** important
  
  **where:** tools/make_cut.py main(), the cut's `lines` (was the range of the plan shots' own `line` values)
  
  #### what
  
  The narration range ran only from the first line a shot starts in to the last. A chapter's last line with no shot starting in it, for example 12.08 under a shot that began in 12.07, would be dropped from the clock and the film, and so would any lines before the first shot's line. The range now covers whole chapters, from the first shot's chapter to the last shot's, unless the plan gives its own `lines`. I documented this in the docstring and the README. I tested it with a plan: 01.01 to 01.07 now.
  
  **fixed:** True
- **severity:** important
  
  **where:** tools/assemble.py join_cmd and argparse; tools/README.md
  
  #### what
  
  There was no way to put the real mix under the picture: join and review only laid the bare narration, at -27.4 LUFS with digital silence between lines. I added `--audio <mix>` for join and review. An AAC mix is stream-copied so its measured true peak holds; other formats are encoded to AAC. I documented it in the README, with the mixer command that puts the mix on this cut's clock. Tested with the two-chapter mix: 1023 frames, -14.1 LUFS, -2.0 dBTP.
  
  **fixed:** True
- **severity:** minor
  
  #### where
  
  audio/tools/mix.py line 54 (EDL = design/edit/EDL.json), against tools/assemble.py paths() (design/edit/EDL_<name>.json)
  
  #### what
  
  The two tools disagree on the edit list's file name. By default the mixer never finds the edit's clock: it falls back to lines.json with cues.json's head of 1.0 s, while the cut's head is 0.6 s, so a default mix sits 0.4 s off the picture. The mixer already accepts `--edl design/edit/EDL_cut.json`, and its reader understands the edit list's format. I documented this in tools/README.md. mix.py belongs to the sound agent, so I did not change it; the lead should either change its default or always pass --edl.
  
  **fixed:** False
- **severity:** minor
  
  **where:** tools/assemble.py narration() (the default join)
  
  #### what
  
  Without --audio, the master and the review copy carry only the narration lay: -27.4 LUFS integrated, true peak -6.5 dBTP, digital silence in the head and between lines. That is fine for checking timing, but a review copy watched like this plays about 13 LU quieter than the -14 LUFS mix. The README now says so. Use --audio for any copy the author watches.
  
  **fixed:** True

## rule_breaches

