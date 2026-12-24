# Fresh review of v3.8 open

*Helper report, 2026-12-06 04:42 UTC*

**Faults, worst first**

1. **Dates contradict each other (2.0, 27.4, 48.2–55.5).** The film says 2014, then "Twelve years on" over the 2026 hearing footage. Then it says "Her brother told the commission" under a **SEPTEMBER 18, 2024** card. A first-time viewer takes this as the same hearing, and 2024 is not twelve years after 2014. The film also says "brother told lawmakers/commission" three times (12.0, 28.5, 48.0). **Fix:** put a SEPTEMBER 2026 date under the 31 s footage. Change the 48 s line to "Two years earlier, he had told the commission:". Drop the 12 s attribution.
2. **The open's last line is out of sync (36.1–38.96).** Tim's real voice says "She keeps asking me the same question" while his lips are closed in every frame. The footage also stutters: held frames at 36.58–37.0, 37.33–38.0 and 38.38–38.88. It reads as dubbed. **Fix:** cut away on "She keeps…" to Dawn's photo or the cell, or use footage of him saying it.
3. **The meth beat is unclear (20.75–23.1).** "Methamphetamine, authorities say" never says where it was found, and it can be heard as "methamphetamine authorities." The picture is a tan leather bag in colour that we have never seen; her bags so far are a black duffel and a black roller. **Fix:** "Inside her bags, authorities say: methamphetamine." Show the black duffel's lining cut open, or put the tan purse inside the black bag at the YES table first.
4. **The quote on screen drops words (53.75–54.25).** "…tricked into believing she" vanishes, the screen is blank for 0.5 s, then "contest.”" appears alone. "had won a" is never shown, so the prize in the title is missing from the screen. **Fix:** type "had won a" at 53.70 and hold the earlier lines until "contest."
5. **Chapter-card sound is too loud (44.7–46.3).** It reaches −9 LUFS momentary, about 6 dB louder than the voice in the mid band, straight after near-silence. **Fix:** pull it down about 5 dB.
6. **Frozen frame plus silence (39.17–40.67).** 1.5 s of frozen archival over a bed at about −40 dB reads as buffering. **Fix:** trim to about 0.7 s, or start the title music under the freeze.
7. **Jump cut at the start (1.96).** The cut is between two almost identical angles of the same bags. The OVERWEIGHT sign blinks before the cut and is blank when "overweight" is spoken (2.02). **Fix:** use one shot, and keep the sign lit through the word.
8. **YES lands early (18.96).** The card appears 8 frames before "yes" is heard (it starts at about 19.30), while "responded" is still playing. **Fix:** slip the cut to 19.29.
9. **Figures.**
   - In the customs room (15.5–16.8) Dawn has a close-cropped head and a loose short dress; in every other shot she has a bun and a suit or long dress. She reads as a different woman.
   - The statue of Tim (29–31) has hair and sits frame-left; the real Tim at 31.08 is bald and frame-right, so the match cut flips sides.
   - The customs officer's fedora reads as 1940s.
   - Hands: no fault found. The palm-up hand at 12.0–13.9 comes in with a sleeve and its body is shown at 14.0.
10. **Text on screen.**
    - "her," touches the white luggage tag (18.6).
    - "started" butts against the figure's back (46.5).
    - The quote at 50.3–51.5 is small grey text on near-black; it is weak on a phone. Raise its brightness.
11. **Picture.**
    - **Brightness jump (57.83):** average brightness leaps from 37 to 126, then to 159 at 60.4. That is a flash in a dark room; grade the photos down.
    - **Cell shot ends on a still (28.33–28.88):** the camera push stops for 13 frames before the cut.
12. **Pace.** The dark hearing-room wide (48.2–55.5, 7.3 s, tiny figure) comes after 9 s with no voice and is the slowest stretch. Push in, or cut to a closer shot of the statue of Tim at about 51 s.

**The judging questions**
- **Click confirmed by 10 s?** Partly. Airport, China and "a trip she thinks she's won" are all in by 9.2 s. But the "one word" comes at 19.4 s and "life" at 26.4 s. "There's a small fee. She pays it." (3.2–5.4) is the slack; tighten it.
- **Question kept open into chapter 1?** Yes. Holding back what she keeps asking is strong, and "tricked" opens the "how."
- **Order of facts:** clear, apart from fault 1.
- **Title and chapter card:**
  - **Title** (40.67–44.67, 4.0 s): right. The full title is readable for about 2 s.
  - **Chapter card** (44.67–48.17, 3.5 s): right.
- **Sound:** words never step on each other. No black frames.

**What works; keep it**
- The overweight-bags opening, which plants a clue.
- The full-frame YES with 1.5 s of air after it.
- Cuts land on their words: 3.13, 5.46, 9.63, 23.13, 25.46, 31.08, 55.46, 57.83 and 60.42.
- Tim's real footage at 31–35, in sync, with captions word by word.
- The PRIZE→PRISON title morph.
- The chapter card over the Chicago flat with the suitcase by the door.
- The family photo landing on "daughter and a sister."
- Overall loudness: −13.7 LUFS integrated, true peak −2.0 dBFS.

**Verdict:** not yet. Faults 1–4 hurt clarity. All are edit or text fixes, plus one re-voiced line for fault 3.

I wrote helper files only in the review38 folder: `$WORK/review38/asr_words.py` (word timings; the supplied `asr_clip.py` gives only phrase timings), `f0.py` (voice pitch, to tell the speakers apart) and some frame crops. I checked the hearing years and the source of the deteriorated quote in the project's notes. Nothing came from memory.
