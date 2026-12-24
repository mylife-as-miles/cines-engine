# Finish girl's room and phone shots

*Helper report, 2026-12-22 03:44 UTC*

All ten relay_void previews are in the queue at priority 0, but none has rendered yet. The five girl_room finals are still in line, untouched and unchecked.

**Paths:** `/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/c1_<camera>.png` and `c1_<camera>_graded.png`, for phones_00, phones_01, phone_one_on, phone_one_off, phone_one_on_word, phone_one_off_word, line_1100, line_1101, line_1110, line_1111.

**How the states match**
- The ten pictures come from five renders: the two phones, the single phone, the two word frames and the line. The other states are developed from kept light layers, so "done" after a few seconds is correct.
- All states of a camera share the same layers, crop and steps, and I use no 2D clean-up. Only the light differs.
- In a small test, the plain and word versions differed by at most 2 of 255 outside the letters and their reflections, phone included.

**Test numbers** (small tests, mostly 480x270 at 6 samples, graded; the previews may shift a little)

| camera | mean | p90 | p99 |
|---|---|---|---|
| phones_00 | 54 | 102 | 154 |
| phones_01 | 61 | 124 | 153 |
| phone_one_on | 57 | 105 | 141 |
| phone_one_off | 53 | 95 | 138 |
| phone_one_on_word | 59 | 115 | 194 |
| phone_one_off_word (before the last floor change) | 54 | 102 | 150 |
| line_1100 | 47 | 86 | 138 |
| line_1101 | 51 | 94 | 152 |
| line_1110 | 49 | 89 | 142 |
| line_1111 | 53 | 99 | 154 |

phones_01 is just over your 60 mean; I can bring it down without a render.

**What you will see**
- **Place:** a violet beam, teal and midnight blue at the sides, and a damp floor that mirrors the phones, the letters and the glow.
- **9:44 PM:** 48 % of the width. Face luma runs from about 170 at the top to 203 near the foot, lit from below.
- **10:37 PM:** same place and letter height, 54 % of the width. It is cool blue at 138 to 161, so a few spots sit just over your 160.
- **Line steps:** the added light is the strip, its glow on the boards, the edge on the object it reaches, and the beam over that object. The laptop adds its screen, floor light and beam.
- **Colour separation:** the coral case and the red household phone measure clear of the signal orange.
- **Clear area for type above the single phone:** x 192–1728, y 76–577 at 1920x1080, the same in all four phone_one pictures.

**Please look at**
- **line_1101 differs from the version you approved earlier.** The whole gap is now dark; before, the second line segment ran into the dark household phone. This follows your note for 01-08.
- When the line reaches the household phone, the front of its base turns orange. Its body stays crimson.
- The lower right of the line frames is nearly empty dark blue.
- With the laptop lit, there may be a faint blue smear beside the top of the household phone. I saw it only in the noisy test.
- Seen straight on, the two phones' cases are thin coloured outlines.

**Not checked:** fine detail, noise and letter edges at preview size or larger. Memory for the line frame at 1600x900 is also unknown. It has 22 light layers and peaked at 1.0 GB at 480x270, so expect much more.

**For your notes**
- Changes to colour, brightness or how much light a state adds cost no render. Only changes to objects, lights or cameras do.
- Please keep `words.py`, `house_exterior_word.py` and `word_glyphs.json` unedited while these are in line, or the frames render again.
- After your go, I will queue the ten finals at priority 7.

**Files:** I changed `relay_void.py`, `relay_void_set.py` and `relay_void_props.py`, and added `relay_void_mix.py` (states, colours, light balance), all in `/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/`. Nothing is committed. Disk has 3.7 GB free. No facts came from memory.
