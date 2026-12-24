# Recolor outdoor sets

*Helper report, 2026-12-22 07:38 UTC*

All five house notes are in, and the ten house finals are queued. Nothing has rendered yet: the numbers below come from small tests set against the c1 previews, so I haven't seen any final or any desert preview.

**In the queue**
- **desert_road previews, priority 0:** day_response, stop, stop_word, stop_bar and night_away, saved as `/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/c1_<camera>.png` plus `_graded`. I'll wait for your go before any finals.
- **house_exterior finals, priority 5:** the eight cameras plus `wide_amber0_word` and `window_amber1_word`, saved as `/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/house_exterior/color_<camera>.png` plus `_graded`.

**Your five notes**
1. **Door frames:** the post is out. The door and steps stand clear, with a little grass at the bottom edge.
2. **Night highlights:**
   - The pole lamp now has a lit glass with a faint glow, a wide pale gold pool, and light on the house front. The moon is stronger and bluer, with a pale metal ridge and moonlit wires.
   - At the door I expect the trim to go from luma 103 to about 130, and the wall from 90 to about 119.
   - `wide_amber0` is borderline. Its 99th percentile was 94 and should land around 126 to 130.
   - I made no separate estimate for `window_amber0`.
3. **road_far:** the house is 1.7 times larger, with the lit lamp on the pole beside it. The ground should go from about luma 40 to 65, with sage, gold and brown visible.
4. **THE ARTICLES:** the faces test at about luma 200, up from 133, in warm off-white with soft shadows. The word spans 8.6 to 63.7 % of the width. A few straws and pebbles touch its foot.
5. **OCTOBER 2026:** orange now catches the ledge and the undersides of the letters. The faces test at about 150, up from 122.

**Please check these choices**
- **Lamp outside the frame:** the letters in the wide are lit by a second street lamp just off the left edge, which bends your "visible source" rule. The visible lamp stands behind the letters and can't reach their faces. Without the second lamp they fall to about 159.
- **Helper light at the window:** the orange on the ledge comes from a small hidden light standing in for the window's bounce. It is in both the plain and the word picture.
- **Light differs between shots:** road_far has 1.5 times the moonlight, the close-up window shots get half the lamp, and `wide_amber1` has a boosted window.
- **wide_afternoon will differ a little from the preview you liked:** the sage has real leaves, the sun is slightly paler, the roof ridge is pale metal, the wires are a bit thicker, and there is some dirt on the road.

**When the pictures come out,** look at noise in the fence, wires and grass, and at whether each plain and word pair matches. I couldn't test either without a render.

**For the queue and the machine**
- desert_road also loads `house_exterior_sky.py` and `house_exterior_word.py`, so don't edit those two while either stage is in line. The lettering paint is now slightly lighter, and ONTARIO, OREGON uses it too.
- Changing `gate.sh` while tests were waiting in it broke my waiting test with a syntax error, so others may have failed the same way.
- Around 11:00 the system killed another agent's test for memory (pid 28608, 5.3 GB).
- 3.3 GB of disk is free. None of my tests are running, and I committed nothing.
