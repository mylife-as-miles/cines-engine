# THE D-WORD: status

Started 1 December 2026. Bible, voice bible, take plan and cleaned references written; nothing generated yet.

- References: the 19 cleaned sheets in `refs/`, also on Google Drive:
  https://drive.google.com/drive/folders/13k5DlLHwjMTr3FNn5NmjG4EO0xj8SngH
- Prompts are written in 2D cel-animation terms only (the 2D AUTEUR template in the skill), per the author.
- New reference art from the author (1 December): `C08_stan_acting-poses` (forced laugh, typing, leaning back, the
  drawer, the award, the relieved smile; note he types on a laptop and holds a gold cup there, where the film has the
  monitor and the horned-skull trophy), `C07_background-clerks` (five clerks; the first is green-skinned like Stan, so
  clerks stay small and away from him), `E05_karens-office`, `X01_title-art` (the title card, laid in the edit).
- T01 made on MAGI-2 and given the free cel pass (on twos and threes, re-inked lines, painted backgrounds).
- **The intro is done and approved** (`prompts/I00_intro.md`; `out/intro/D-WORD_intro_v4.mp4`): seven MAGI-2 cuts in
  the cel pass on strict twos, Stan's horns recoloured, the animated MAGI-2 title card, the credits, and the new Lyria
  theme cut bar-exact. Spent: T01 20 + intro 50 + title card 10 Higgsfield credits (balance 935.34); Lyria about
  USD 0.08 on the author's Gemini key.
- Stan is the boss (Level 9-B Manager): recorded in `design/DECISIONS.md`, the bible, take plan and voice bible.
- Waiting on: T02 and T03; Stan's managerial workspace (a sheet, or his desk as his corner of the floor); the
  author's word on the proposed lines.
- Next: check the tests (words, faces against the sheets, style, the filter), then the 2D AUTEUR prompts for the
  fourteen takes with the StillsLab and FrameThrower references per take.
- **Takes 1 and 2 are made** (the author's CapCut takes; take 2's chatting cut, laugh and drawer redrawn on MAGI-2,
  45 credits; balance 890.34) and, with the intro, all three are in the takes' own colours (the author: "I prefer the
  original color"; no "now" grade; a darkening on every re-encode in the tools found and fixed).
- **First cut, 1 December:** `out/cuts/D-WORD_intro_take1_take2_v1.mp4`: intro (v5), take 1, take 2, straight cuts,
  1920x1080 at 24 fps, 90.08 s, -16.2 LUFS, peak -1.3 dBFS (`tools/merge_parts.py`).
- **Take 3 package written:** `prompts/K03_nobody-died.md` (L11–L15, ten cuts, 30 s). Waiting for the author's CapCut
  take.
- **Take 3 is made** (the author's CapCut take; the counter redrawn in code; both floor wides redrawn from edited first
  frames on MAGI-2, 31.5 credits; balance 858.84).
- **Take 4 is made** (`prompts/K04_some-peace.md`; the author's CapCut take, free fixes only, no credits: the CapCut mark
  painted out, Stan's corner held while he types, the nameplate removed, the clerk behind Piper recoloured, the clock's
  red hand redrawn, the hum under the silence lowered; then the cel pass): `out/takes/K04_cel.mp4`, 30.04 s.
- **Take 5 is made** (`prompts/K05_whats-funny.md`; the author's CapCut take, free fixes only, no credits: the CapCut
  mark painted out, then the cel pass): `out/takes/K05_cel.mp4`, 30.04 s.
- **Take 6 package written:** `prompts/K06_classic.md` (L27–L31, all the author's; 30 s).
- **Running cut, 2 December:** `out/cuts/D-WORD_intro_takes1-6_v5.mp4`: intro, takes 1–6 (takes 4 and 5 with their
  second round of free fixes; the first-round files kept as `K04_cel_v1.mp4` and `K05_cel_v1.mp4`), straight cuts,
  1920x1080 at 24 fps, 210.25 s (5046 frames), -16.1 LUFS, peak -1.3 dBFS (each part -16.4 to -16.0 LUFS).
- **Music preview, 2 December:** `out/cuts/D-WORD_preview_takes1-12_music.mp4` (`tools/assemble_film.py edit/cut_final.json`): intro, takes 1-12, 4 s of black, the title card and the 74 s credits, straight cuts, 1920x1080 at 24 fps, 468.54 s (11245 frames, the sum of the parts), -16.2 LUFS, true peak -1.6 dBTP; five stings (takes 2, 3, 5, 6, 7), cue A from K08 + 26 s to the end of take 12, cue B over the black and credits (from its 7.0 s, faded in, because take 14 is not in yet), ducked about 25 dB under lines and 17 dB between them. Takes 13 and 14 are marked pending in the cut file: set them to ready and run the same command for the full film.
- **The final film, 2 December:** `out/cuts/D-WORD_final_v1.mp4`, 524.4 s (8:44), 1920x1080 at 24 fps, -16.4 LUFS,
  peak -1.3 dBFS: the intro and takes 1-12 (the merge `D-WORD_intro_takes1-12_v6.mp4`), takes 13 and 14 (watermark out,
  the announcer through `pa_voice.py`, the cel pass), the title card and the 70 s end credits (`tools/make_end_credits.py`:
  every credit Osita Miles, "In association with Fairground AI TV", "Made with free credits from @CapCut.", ending on
  "A Cines Production"). Sound by `tools/final_fast.py --audio-only` (stings after the last lines of takes 2, 3, 5, 6,
  7; score cue A from K08 + 26 s to the end of K12; cue B from K14 + 18.4 s through the credits; the music ducked
  under the dialogue's speech band), the picture joined by stream copy from parts encoded at the merge's x264 settings
  (identical extradata). All lines in takes 8-14 checked by Whisper over the music. Still to fold in for a v2: take 1's
  chatter fix, take 4 v3, take 6 v2, take 7/8/9 fixes.
- **Final v2, the music leads (2 December):** `out/cuts/D-WORD_final_v2_music-leads.mp4`, the same picture as v1 with
  the sound remixed after the author's note that the takes' effects and background voices fought the music, "especially
  the part whereby Stan is lonely". `tools/shape_bed.py` lowers the takes' own sound by 14 dB between lines from after
  "That's depressing." to the alarm (K08-K12), by 12 dB over K14's last hold, and by 6 dB under each comedy sting; every
  line stays at full level. Then `tools/final_fast.py --dlg-wav ... --music-db 4 --sting-db 4 --duck-thr 0.04`. Every
  line in K08-K14 transcribes word for word (Whisper small); -15.3 LUFS, peak -1.3 dBFS.
- **Final v3, one voice per character (2 December):** `out/cuts/D-WORD_final_v3.mp4`, 524.4 s (8:44), 1920x1080 at 24
  fps, -15.4 LUFS, peak -1.4 dBFS; the v2 mix (`shape_bed.py`, `final_fast.py --music-db 4 --sting-db 4 --duck-thr
  0.04`). 42 lines re-spoken in each character's reference voice (Seed Audio 1.5, 17.76 credits of the approved 20) and
  laid in for free (`tools/lay_in_voices.py`; `audio/voices/REVOICE.md`). The fixed takes are folded in: K01_cel_v2
  (chatter), K04_cel_v3 (clerk), K06_cel_v3 (v2's three fixes without its darkening, `tools/unbias_k06.py`),
  K07_cel_v2, K08_cel_v2, K09_cel_v3, K12_cel. Checks: every placed line read back word for word (Whisper small; L13
  writes "Chas"); the speaker match to the references rose (median 0.86 to 0.90); two independent checks (voice
  consistency; words, timing and joins) and their fixes. Nobody has listened. Before/after of 13 lines:
  `out/cuts/D-WORD_voices_before_after.mp4` (each line from v2, then from v3).

- **Final v4, the old voices (2 December), the current film:** `out/cuts/D-WORD_final_v4_old-voices.mp4`, 524.4 s,
  -15.3 LUFS, peak -1.3 dBFS. The author on v3: "This new voices are bad... Pls I prefer the old". Every take keeps its
  own CapCut voices (the sound at each line matches final v2 exactly); the picture fixes stay (K01_cel_v2, K04_cel_v3,
  K06_cel_v3, K07_cel_v2 with its music-bed fix, K08_cel_v2, K09_cel_v3, K12_cel); the v2 mix. The re-voiced lines
  are kept in `audio/voices/new/` but not used.