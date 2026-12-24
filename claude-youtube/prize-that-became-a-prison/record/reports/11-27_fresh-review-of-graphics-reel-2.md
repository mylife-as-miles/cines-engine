# Fresh review of graphics reel 2

*Helper report, 2026-11-27 12:02 UTC*

**Graphics preview 2: review against the 8.5 bar**

**Verdict:** overall **6.4/10, fail.** Two pieces clear 8.5: the place super and the document. The fern-style ideas are right: a real page under a marker, a cell shrinking in the dark, YES turning into WHEN?. What sinks the set is the execution on the map pieces, type running over the figure, one misleading date, and a few technical snaps.

### (1) Scores (pass is 8.5)
1. Place super, 0 s: **8.5, pass**
2. Statement with marker, 4 s: **8.5, pass**
3. YES twice, 11 s: **7.0, fail**
4. Death sentence / 2017, 18 s: **6.0, fail**
5. Title, 22 s: **7.5, fail**
6. Mail client, 27 s: **6.5, fail**
7. Search, 34.5 s: **5.5, fail**
8. Chicago to Hong Kong, 38.5 s: **7.0, fail**
9. Mainland leg, 45 s: **4.5, fail**
10. Two dashed lines, 52.5 s: **5.0, fail**
11. Calendar, 57.5 s: **6.5, fail**
12. Change to LIFE IN PRISON, 65 s: **5.0, fail**
13. Year counter over the cell, 71.5 s: **6.5, fail**
14. JANUARY 25, 2026, 85.5 s: **8.0, fail**
15. YES to WHEN?, 89.5 s: **8.0, fail**

### (2) Faults, most damaging first
1. **The mainland leg reads as a check mark (45.0–57.5 s).** In frame 1225 the solid stub runs from the Hong Kong dot at (755,425) up to (738,355), folding back along the incoming arc, so the two lines together form a √. Its end has no dot, and the glow blob centred near (745,355) marks no point. It also ends near 29°N, about 700 km north of Guangzhou, so the departure point that both dashed lines leave from is wrong (the script puts the departure at Baiyun).
   - Fix: leave Hong Kong heading west or north-west, at least 60° away from the arc's approach angle, as a thinner or dashed line.
   - End it on a ring like the Hong Kong one, or replace the line with a soft fill over the region.
   - Give the departure its own dot next to Hong Kong, and start both dashed lines there.

2. **The two dashed lines tangle (52.5–57.5 s).** In frame 1369 four lines cross within about 100 px. The Qingdao line ends at roughly (835,325), on the opposite side of the solid arc from its label QINGDAO (866–1029, 308–330), and neither line ends on a marker. AUSTRALIA sits at y 1040–1057, 23 px from the bottom edge: outside title-safe and under YouTube's scrub bar.
   - Fix: dim the Chicago arc to about 30% when the split begins.
   - End each line on a hollow ring, and put labels at least 20 px off each line, on its far side.
   - Keep every label above y 1026.

3. **Misleading date (68.2–71.5 s).** The small "2017" stays above LIFE IN PRISON, which says she got life in 2017. The script says the sentence was reduced to life later. Fade the "2017" out before LIFE lands.

4. **Type runs over the figure.**
   - At 18–22 s (frame 481), "DEATH SENTENCE" (157–940, 385–432) and the reprieve line (157–948, 485–510) cut into the figure (905–1050).
   - At 65–68 s (frame 1609), WITH A TWO-YEAR REPRIEVE (158–1440, 500–551) crosses the torso (885–1050).
   - Fix: cap the text block at x 850, or move the figure off-centre. Test the block against the figure's mask.

5. **Black bar under the second YES (frames 337–432, 14.000–17.958 s).** Rows y 1058–1079 sit at luma 3–4 across the full width. The tighter crop leaves the plate short. Scale the plate until it covers the frame.

6. **The text jumps when the erase starts (frame 1638, 68.208 s).** From the fourth letter on, the glyphs move right: 5–13 px on line 1 and 7–27 px on line 2. The animated per-glyph layout doesn't match the static layout. Fix: take every glyph's x from the kerned width of the text before it (`measureText(s.slice(0,i))`) and use those positions for both states.

7. **The screens look like wireframes.** The email body is grey bars (768–1535, 495–705, frame 745), with a blank sender row and a blank button. The search results are skeleton bars only (420–1470, 395–1080, frame 901), which reads as a page still loading. Fix: set short, plausible, unbranded text and then defocus it with a depth-of-field falloff, the way the document's focus band already works.

8. **Year changes pop and jitter.**
   - The old digit jumps about 80 px for one frame and then the new year appears: calendar at 59.208, 60.917 and 62.625 s; counter at 72.708 and 76.708 s, and the same on every other tick.
   - Because the numerals are proportional and centred, the unchanged "20" shifts sideways: the counter's left edge moves between 761 and 779 px. Old-style 6 and 8 also make the height bounce.
   - Fix: use lining tabular figures (`lnum tnum`). Roll each digit over 6–8 eased frames inside a mask one line tall.

9. **Old-style numerals next to capitals.** In "9 DAYS" (305–560, 565–635), the 9 drops below the line and looks misaligned. The same happens in ABOUT 9 MORE DAYS and JANUARY 25, 2026. Use lining figures wherever numerals sit with caps.

10. **The map nearly disappears.** Land measures about RGB 15/24/33 against sea at 14/18/27, a gap of about 6 code values. Map labels have caps of only 16–18 px, about 1.2 mm on a 6-inch phone.
    - Fix: lift the land to around #26303d and draw coastlines at 1.5 px and 35% white.
    - Make label caps at least 24 px, and put a ring on each place as fern does.

11. **Frozen plates.** These stretches are pixel-identical from frame to frame, with no grain:
    - 0–4 s, 11.6–14 s, 15–18 s, 22.7–27 s
    - 71.5–85.5 s apart from the digit changes
    - 85.5–89.5 s and 91.2–93 s

    The document and the screens do have grain and a slow push, so the pieces don't match, and on a phone these read as still images. Fix: give every type-over-plate shot the grade, grain and 2–8% push from `doc_composite`. If moving plates replace these, check every collision again against them.

12. **The sentence card at 18 s.**
    - The qualifier is the smallest type on screen (about 19 px caps) while "2017" is about 130 px.
    - "2017" lands at 18.917 s, before REPRIEVE at 19.083 s, so for four frames the card reads "DEATH SENTENCE WITH A TWO-YEAR 2017".
    - Its layout also differs from the 65 s card.
    - Fix: make the qualifier at least 60% of the main line, land the phrase in two beats and then the date, and use one layout for both cards.

13. **The suitcase handle crowds the type.**
    - Second YES: the handle bar (655–762, 232–245) tucks right under the Y's foot (770–822, about 283). Raise YES by about 40 px for the tighter plate.
    - Title: the handle sits only 30 px under BECAME (title baseline about 295, handle about 325). Raise the title about 30 px.

14. **The marker spills onto the line above (5.1–11 s, frame 217).** The first band reaches up into the lower half of "…(she checked two pieces)". The dry edge is part of the design, so keep it and change only the band: make it about 1.3 times the x-height, sitting on the line. End the push tighter too, so the marked lines reach about 45 px x-height (fern shows 3–4 lines at a time).

15. **Smaller motion faults.**
    - The map move starts at full speed: 0 to 2.8 px per frame at 45.04 s. Add a 10-frame ease-in in case the two map pieces ever butt together.
    - The arc's apex at 43 s comes within 35 px of the top edge.
    - Two frames of double exposure: DEATH/LIFE at 68.46–68.54 s and W/Y at 90.54–90.58 s. Finish each erase before the new word starts.

### (3) The three changes that would lift the whole set most
1. **Rebuild the map.** Use one departure dot, rings on places, no check mark, readable land and coast, and labels inside the safe area. That alone fixes three pieces and the clearest geography error.
2. **One type system.** Lining tabular figures everywhere and one date treatment. The same layout for both sentence cards. Keep text out of the figure's mask and inside a 5% safe margin. Lay glyphs out once, so changes never reflow.
3. **Give every plate the document's life, and fill the screens.** Add grade, grain and a slow push to all type-over-plate shots, and replace the skeleton bars with defocused real-looking text. The screens are the cheapest-looking pieces in the set.

On memory: the notes I read only repeat the brief's rules (no labels, straight cuts). The note about checking a design before removing something shaped fault 14: the marker's edge is designed, so I ask to resize the band, not remove it. Nothing new to save.

Evidence crops are in `$WORK/rev2/strips/`; `mainland_zoom.jpg`, `qingdao_zoom.jpg`, `cal_flip.jpg`, `yes_handle.jpg` and `life_change.jpg` are the most telling. No project files were edited.
