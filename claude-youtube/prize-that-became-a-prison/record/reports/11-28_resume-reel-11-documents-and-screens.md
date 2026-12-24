# Resume reel 11: documents and screens

*Helper report, 2026-11-28 08:10 UTC*

All four faults (3, 8, 11, 13) are fixed and checked at full size, at 480x270 and frame by frame through each push and rack. Nothing is committed.

I kept all of the earlier agent's work in 2a2ac1b and built on it. The three textures are re-rendered with the given commands: `out/gfx/screen/email.mp4`, `out/gfx/screen/search.mp4` and `out/gfx/scale/display.mp4`. I edited only `gfx/doc_composite.py`, `gfx/screen.html`, `gfx/scale.html` and `gfx/shots/{scale_overweight,screen_email,screen_search}.json`. `grade_filter` and `ease_push` are unchanged. None of the four shots has a clamped camera frame. The scratch clips are deleted and the stills are kept.

**1. Statement page 1 (fault 3).** The earlier agent's fix stands unchanged and I verified it.
- **What it does:** each mark now starts on a whole word ("to which she responded "yes"." and "each time she said "yes""), and the push is re-centred.
- **Before:** both lit runs entered at x = 0, mid-word.
- **After, 7 s reel version:** the "to which" stroke starts at x 584 → 517 over the shot, and the "each time" stroke at 179 → 76. Both "yes" endings stay 54 px or more inside the right edge.
- **After, film piece:** the assembler re-renders this shot at 2.75 s. There the first stroke starts at 536 px or more inside, and the second mark is never lit.
- **Size:** the lit x-height is about 40 px, the same as reel 10.
- **Edit's other uses of the page:** `s1_fee.json` and `s1_emails.json` are separate shot files and are untouched.

**2. Search page (fault 8).** The earlier agent had already replaced the skeleton bars and tab row with dim generic text: a topic path above each title, dates and counts under each snippet, words in the tabs.
- **My addition:** the side column's words were being cut at the frame's right edge during the rack. I moved them right to texture x 1236; the frame never reaches past x 1219 once the results are in.
- **Content:** I also removed the side column's general "a contest is…" definition, so it now holds only short topic words.
- "Is this contest legitimate?" is still the sharp line of the rack.

**3. Mail body (fault 13).** The supporting lines are dimmer and blurred by a shallow depth of field.
- **The problem with the earlier version:** its very steep fall-off (fully soft 1.2 lines from the prize line) left a hard sharp strip where the sidebar edge and the bezel crossed the line.
- **My fix:** the prize line is now its own paragraph, 2.4 lines clear of its neighbours (they were 1.7 and 2.1 lines away). The fall-off is now 2.2 lines.
- **Result:** the neighbouring lines get about 82 % of the full blur, roughly 15 px at the end of the push. Only the prize line reads at full size and at 480x270.
- The prize line's size, its roll and the camera path are unchanged (the path differs by at most 0.01 px).

**4. Scale display (fault 11).**
- **Keyline:** it came from the plate. The plate's lit face runs 3–5 px past the corner pins, while the texture darkens its own edges inside them. The earlier agent's 3.5 px edge extension (`tex_bleed_px`) removes it. At 4.9 s the top edge was 173 just outside the pin against 99 just inside; it now rises smoothly, 101 → 125 → 133. No edge has a step of more than about 8 levels.
- **Backlight (my addition):** a new `tex_gain` option, set to 1.5 on this shot. The face's 90th-percentile brightness goes from 187 to 221. Before, it matched the lit pole's highlight (188), which is what made it read as a card.
- **Glow:** the 4–6 px spill onto the bezel stays. Just below the face the bezel goes from 18 to 30. I added a faint wide bloom (`glow.bloom_sigma_px` 14, `glow.bloom_gain` 0.05).
- **Glass:** the earlier reflection was effectively invisible, so I strengthened it. It now shows as a band across the dark letters and segments, at most 22 % of the way to white.
- **Defaults:** `tex_gain` and the bloom are both off unless a shot file sets them.
- The segment bar, the four taller over-limit segments, the blink and the absence of any number are unchanged.

**Still weak:**
- **Mail:** the sidebar edge and the bezel are still visibly sharper in a soft hourglass shape around the prize line. A real tilted-screen depth of field does the same, but it is gentler, not gone.
- **Search:** the path and date lines next to the focus line are as sharp as the title. Words like "3 days ago · 41 replies" are readable; they are invented and generic and say nothing about the case. "Travel contest official rules" is also nearly sharp, as it was in reel 10.
- **Scale:**
  - It is still a grey LCD with dark segments, and the glass shows only over the ink.
  - The face at about 221 may be slightly hot for the cold open; judge it in the reel.
  - The blink's off frames show a faint ghost of OVERWEIGHT, as earlier versions did.
  - My automatic edge check flags a 29-level step at frame 10. That frame is early in the push, when the first bar segments sit within the probe's reach of the left edge. The crop of that frame shows no keyline.
- **Page 1:** unlit text still runs off the left edge mid-word ("nged to her,", "nd"), which comes with a crop this tight. Showing all of "and" would push the first "yes" past the right edge.

**Stills**, all in `$WORK/r11/docs/`:
- Page 1: `yes_final_6.96.png`, `yes_stroke1_sheet.png`, `yes_stroke2_sheet.png`, `cur/yes_sheet.png`
- Search: `search_final_5.46.png`, `search_final_3.88.png`, `search_rack_sheet.png` (frames 84–111), `search_480_before_after.png`
- Mail: `email_final_7.46.png`, `email_final_2.0.png`, `email_push_sheet.png`, `email_roll2_sheet.png`, `email_480_before_after.png`, `cur/email_left_cmp.png` (the sharp strip, old against new)
- Scale: `scale_final_4.96.png`, `scale_final_0.42.png`, `scale_frames_sheet.png` (blink frames included), `scale_480_before_after.png`, `cur/scale_cmp.png` (no gain, gain 1.35, gain 1.6)

Nothing from memory was used, and I have nothing new to save.
