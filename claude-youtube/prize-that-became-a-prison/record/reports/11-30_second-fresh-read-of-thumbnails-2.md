# Second fresh read of thumbnails

*Helper report, 2026-11-30 19:38 UTC*

**None of the three reaches the 42/60 bar yet. C scores 41, B 40 and A 32.** I'd expect C to win a Test & Compare narrowly over B, and A to come last. B and C are each one or two fixes from ready. A's concept is the weakest.

I looked at the sheet, each 1280x720 file, the 160 px copies at 4x, and zoomed crops of the cut-out edges. The crops are in $WORK/crit2/ and nothing in the project was changed.

## Scores (1-10)

| Criterion | A "LIFE." | B "12 YEARS" | C "YOU WON." |
|---|---|---|---|
| 1. Reads at 160 px | 6 | 8 | 8 |
| 2. Emotional pull / curiosity | 5 | 6 | 7 |
| 3. Story in one glance | 5 | 7 | 5 |
| 4. Contrast and colour, dark and light feed | 5 | 7 | 8 |
| 5. Words | 8 | 7 | 8 |
| 6. Craft | 3 | 5 | 5 |
| **Total** | **32** | **40** | **41** |

## A: 32/60
**What I saw:**
- "LIFE." is legible and pairs well with "She Never Came Home", because the title never says "life".
- Everything else works against it:
  - The face is a low-resolution photo scaled up: soft, with the forehead and cheek blown out.
  - At 160 px the wide open-mouth grin and saturated lipstick read as manic. With "LIFE." beside it she looks like a smug convict, not a victim.
  - The two bars read as poles at 160 px, not as a cell.
  - Her flash-lit face does not match the dim grey wall or its diagonal light, and no bar shadow falls on her.
  - The coat's cut-out edge is visibly jagged (x 1030-1240, y 500-720).
  - The frame is all grey (mean luminance 79). It is dull on the dark feed and has no colour to stop a scroll.
  - Nothing hints at the trip or the trick. It looks like a generic "behind bars" true-crime template.

**Fixes, most important first:**
1. **Face.**
   - If the family set has a photo with a closed-mouth or quieter smile, use it instead.
   - Either way, pull the highlights down in the grade so skin peaks around 210/255 rather than clipping, and cut lip saturation by about 30%.
   - Scale her up about 1.3x so hair-to-chin runs roughly y 40-700, centred near x 880.
2. **Make it a cell.**
   - Use four bars about 44 px wide: the existing one at x 680-740 in front of her hair, one at about x 1060 across her far ear, and two on the left at about x 300 and x 500.
   - Add a horizontal crossbar at about y 80-110.
   - Cast bar shadows onto the wall and onto her as a 35% multiply, at the same top-left angle as the existing light shaft.
   - Grade her down about 15% on her right side so she sits in the room's light.
3. **Colour and edges.**
   - Grade the wall cold slate (about #27303a, lifting to #3b4757 inside the light shaft) so the frame has temperature against her skin on the dark feed.
   - Run a gradient to near-black over the bottom 220 px so the jagged coat edge disappears into shadow.
   - Enlarge "LIFE." to about 150 px cap height, at x 60-600, y 260-410.

## B: 40/60
**What I saw:**
- This is the clearest story: a flight attendant in uniform with wings pin, then "12 YEARS" and a barred window.
- The face is large and the numerals are very legible at 160 px. It has the best warm/cool split on the dark feed.

**Problems:**
- **The seam does not read.** At 160 px the stitched seam becomes a 2-3 px dull line and the white slit becomes a single fleck. At full size it reads as a zip or a lens glint, not luggage lining. So the trick, the most distinctive part of the story, is lost.
- **Left edge on the light feed.** The cream backdrop averages 210/255 at the left edge, so it melts into the white page.
- **The words.** "12 YEARS" next to "Life Sentence" can read as a contradiction ("she got 12 years?").
- **Template look.** The right panel is a flat grey slab with a stock window, so the split looks like a template. The scan's dust specks show at full size.
- **Possible misread.** Uniform plus prison may read as "flight attendant caught smuggling". That gets clicks, but the title has to correct it.

**Fixes, most important first:**
1. **Make the seam carry the story.**
   - Widen the seam strip from about 22 px (x 645-667) to about 56 px (x 628-684).
   - Open the slit from about 16x115 px to about 70x260 px (x 620-690, y 250-510), with a dark interior and visible plain white wrapped packets inside, no markings. At 160 px that is about 9x33 px and readable as "something hidden in the lining".
   - Keep the red only on the stitches. Make the stitches about 6 px wide by 16 px long so they hold up at 160 px.
2. **Left panel for the light feed.**
   - Cut her out and replace the cream backdrop with a darker warm amber-ochre gradient (about #b07a42 at her shoulders down to #5a3a22 at the edges). That keeps a warm "before" against the cold cell and keeps the warmth off red.
   - Add a vignette so the left 0-120 px averages about 120-140/255 instead of 210.
3. **Wording and right panel.**
   - Change "12 YEARS" to "YEAR 12": "YEAR" at about 90 px cap height on top, "12" at about 190 px below, in the same block x 725-1130, y 300-610. It says she is still inside and agrees with "Life Sentence".
   - Let two of the window's light shafts fall across the numerals (light the "1" and the "Y"), so the type sits in the room instead of on a flat card.

## C: 41/60
**What I saw:**
- Strongest stop-power: the biggest face, the strongest contrast on both feeds, and "YOU WON." legible at 160 px.
- The quoted line adds the scam premise the title lacks, and "You won" against "Now She's Serving Life" is the best ironic open loop of the three.

**Problems:**
- **The prison cue fails at feed size.** The small amber window at x 90-310, y 395-530 is a 28x17 px white comb at 160 px.
- **The palette reads holiday, not cell.** The warm brown wall plus a big smiling face plus "YOU WON." in white is also the visual grammar of giveaway and prize-spam thumbnails. Without the prison cue it can be mistaken for one.
- **Floating window.** The window hangs in a murky void that fills about 40% of the frame, and its rays run horizontally and stop short of her.
- **The face is overscaled.** It is mushy and overly orange (mean saturation about 90, the highest of the three).
- **Crop and edges.**
  - The top of the head is cut through the sunglasses at y 0, and those sunglasses are a holiday cue worth keeping.
  - The matte edge on her left cheek and temple is hard.
  - A dark background notch shows at the right edge behind her ear (x 1235-1280, y 410-610).

**Fixes, most important first:**
1. **Make it a cell.**
   - Re-grade the wall from brown to cold slate (about #22282e), so her warm skin is the only warm thing in the frame ("then" against "now").
   - Remove the floating window and place a cold-white barred window behind her head, partly hidden by it (about x 820-1180, y 20-260).
   - Throw 4-5 bar shadows down-left across the text area and the lower-left void (bands about 50 px wide, about 140 px apart, 35-45% multiply).
   - Let the shadows cross her cheek as a lighting grade only. If that counts as altering the face, stop them 10 px short of the matte.
2. **Reframe the face.**
   - Scale to about 85% and move her down so the sunglasses sit fully in frame (top at about y 15), face centred near x 1010.
   - Pull face saturation down about 20% so the skin isn't orange.
   - Run a dark gradient over the bottom-right 220x140 px so the timestamp sits on dark, not on the patterned top.
3. **Clean the cut-out.**
   - Feather the matte 2-3 px along the left cheek and temple (x 795-830, y 60-640), and add a faint cool rim from the new window along that edge.
   - Fill the notch behind the ear with wall tone, or crop wider so head and shoulder leave the right edge cleanly.
   - Keep "YOU WON." as is (x 40-630, y 45-315). It is the best text of the three.

## Test & Compare prediction
- **C wins narrowly:** the largest face, the warmest colour on a dark feed, and the strongest curiosity gap, with its title completing the irony.
- **B is a close second.** It is the most legible and self-explanatory but asks a smaller question, and as it stands its title/text pairing slightly contradicts itself.
- **A comes last:** a grey frame, an unconvincing composite, and the grin works against sympathy.

The main risk is that, as it stands, C can be mistaken for a giveaway video and lose watch time after the click. Fix C1 removes that risk, and after it I would expect C to win clearly.

One thing outside the thumbnails: title C wraps to two lines in both feeds, and "One Answer at the Airport" adds a third hook that the thumbnail doesn't set up. Pairing C's image with title A ("She Won a Free Trip. She Never Came Home") may test better.

No memory notes bore on this judgment, and I found nothing new worth saving.
