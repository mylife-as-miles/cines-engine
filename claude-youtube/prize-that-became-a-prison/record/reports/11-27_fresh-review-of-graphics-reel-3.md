# Fresh review of graphics reel 3

*Helper report, 2026-11-27 13:52 UTC*

The set fails the 8.5 bar. I score it 7.0 overall. The congressional statement is the only piece that would sit in a fern film and hold its own. The worst problems are on the maps, which state things the sources don't. The rest are type-motion and framing faults, each a few lines of fix.

**1. Scores (pass is 8.5)**

| # | Piece | Score |
|---|---|---|
| 1 | OVERWEIGHT scale | 7.0 |
| 2 | 2014 / CHINA | 8.0 |
| 3 | YES landing twice | 7.0 |
| 4 | Short red trace | 7.5 |
| 5 | Death-sentence card | 7.5 |
| 6 | Title | 7.5 |
| 7 | Mail client | 7.5 |
| 8 | Search | 5.5 |
| 9 | Route Chicago to Hong Kong | 8.0 |
| 10 | Mainland China | 5.5 |
| 11 | Two dashed lines (Australia, Qingdao) | 6.0 |
| 12 | Full seam trace | 7.5 |
| 13 | Bag-wall cut-away | 6.0 |
| 14 | Congressional statement | 8.5 (the only pass) |
| 15 | Calendar 2014 to 2017 | 6.5 |
| 16 | LIFE IN PRISON | 6.0 |
| 17 | Year counter | 6.5 |
| 18 | JANUARY 25, 2026 | 8.0 |
| 19 | WHEN? | 8.0 |

**2. Faults, most damaging first**

1. **The mainland glow lights Taiwan (45.5–57.5 s).** It is a radial grey ellipse, about x470–790, y305–570 at 48.5 s. It sits on the Hong Kong pin and covers Taiwan (~705,450), the South China Sea and part of Korea, under a label reading MAINLAND CHINA. On screen that is a political statement the sources don't make, and it looks like a lens smudge.
   - Fix: fill only the PRC mainland polygon at +12% luminance with a 1.5 px brighter outline. Exclude Taiwan.
2. **The MAINLAND CHINA / ABOUT 9 MORE DAYS label sits in the Pacific next to Japan.** It is at x852–1445, y360–450 at 48.5 s and x922–1540 at 51.8 s. Its left edge is about 15 px from Kyushu.
   - Fix: put it over the dark interior of China, around x250–600, y300–420, right-aligned toward the pin.
3. **The two lines leave the ring that was labelled HONG KONG (~697,402).** A domestic flight to Qingdao cannot leave Hong Kong. The statement at 66 s names Baiyun, which is Guangzhou.
   - Fix: fade the HK ring and the Chicago arc to 0–15% by 52 s.
   - Start both lines from a new unlabelled filled dot. Push in enough that Guangzhou sits at least 40 px from Hong Kong, or start the lines from the polygon's edge with no pin.
4. **The other two rings in the split (52.5–57.5 s) say too much.**
   - The QINGDAO ring (758,272) sits on the solid Chicago arc, and its dashed line runs within 10–20 px of the arc. It reads as part of the first route.
   - The AUSTRALIA ring (1018,972) lands on Sydney, a city the sources don't name.
   - Fix: end the Australia line in an arrowhead at the continent's centroid, with no ring.
5. **The LIFE IN PRISON figure (80.5–87 s) has a sculpted face (nose, lips) and a cap or short hair.** At 17.5 s Dawn is a faceless mannequin with a bun. Here she reads as a different person, likely a man. Higher-resolution renders will make this an invented likeness.
   - Fix: re-render with the same faceless bun mannequin.
6. **The search typing glitches (34.5–38.5 s).**
   - It types one character per frame, about 24 characters a second.
   - At frame 847 (35.29 s), "prize c" drops to "prize" for one frame. At frame 853 (35.54 s), "contes" drops to "cont". Both read as glitches.
   - The caret never blinks.
   - Fix: 3–4 frames per character with ±1 frame jitter, and 6–10 frames after each space. Blink the caret 12 frames on, 12 off. Show any correction as a wrong letter that is then deleted one character every 2 frames.
7. **The search shot is mostly empty.** The query fills about x462–800, y275–305. For about 2 s, 85% of the frame is blank grey.
   - Fix: start at 2× on the search bar, and pull back only as the results fade in.
8. **The digit rolls are unmasked.** This shows at the calendar's 2016 to 2017 roll (~78.0 s, mid-roll frame 1872) and the counter's rolls (frames 2162–2166 and 2195–2200).
   - The outgoing digit rises about 46 px above the cap line, and the incoming one hangs about 36 px below the baseline. Mid-roll frames read as "201⁶" and "201₈".
   - Fix: clip each digit to its cell, from cap line −2 px to baseline +2 px. Roll over 4–5 frames with ease-in-out, a 6 px soft mask edge, and slight vertical blur.
9. **The second YES (12.0–16.0 s) crowds the frame edge and the bag.**
   - Its cap top is at y=24–27, inside YouTube's title overlay. The first YES is at 67, WHEN? at 71, the counter at 79. Title-safe is 108.
   - The suitcase handle (x648–755, y228–245) ends about 5 px from the Y's foot serif, a tangent.
   - Fix: reframe the tight plate with about 90 px more headroom, cap top at 96 px or lower. Shift the word so the handle clears the Y by at least 30 px.
10. **The bag-wall cut-away (61–66 s) is a bare PowerPoint-style diagram.**
    - The dashed stitch line is only four dashes (x535–625, y391), floating on the top face.
    - The vertical stitches overshoot both slab edges by about 5 px (y463–566 against edges at 468–560).
    - The red outline of the opened gap reads as a laser rather than a seam.
    - The gap is empty, so the diagram shows nothing hidden.
    - Fix: run the stitch line the full edge length and clip the stitches to the faces. Keep red only on the stitches. Optionally lay a flat, neutral, unlabelled layer in the gap; the narration already attributes the claim.
11. **"2017" vanishes in one frame at 84.04 s (frame 2017).** Every other letter erases over 8 frames.
    - Fix: erase it right to left with the same per-letter fade, starting 2 frames earlier.
12. **The calendar years start at x=49 (2.5% from the edge, 73–80.5 s).** They span x49–531 and crowd the suitcase.
    - Fix: left margin at 120 px or more, or right-align with a 60 px gap to the case.
13. **Small type that carries the story is too small for a phone.**
    - The prize line is about 21 px caps (x765–1250, y440–465 at 33.5 s), about 1.4 mm on a 6-inch phone. Push in so it reaches at least 34 px.
    - The OVERWEIGHT display is 25 px caps in a 300×110 px panel, and a ghost of the word is legible from frame 0, which spoils the reveal. Push in about 1.35× over 5 s on the display (~1250,220), and drop the unlit legend to 8% contrast or less.
14. **The year counter is nearly static for 14 s.** The cell grows from 372 to 386 px wide (4%), fills about 19% of the width, and the bottom third of the frame is black.
    - Fix: a real eased pull-back, scale 1.6 to 0.7, so the cell shrinks as the years pile up (the script's own intent).
15. **On the sentence card, "REPRIEVE" is orphaned on its own line** (block x155–834).
    - Fix: set "WITH A TWO-YEAR REPRIEVE" on one line at about 24 px caps and 0.12 em tracking (~640 px wide), or move the figure 120 px right.

**3. The three changes that would raise the set most**

1. **Rebuild the three maps as one sourced system.** Lit polygons instead of glows, labels on land, and retire old pins and arcs before new ones. Departure from a distinct point, and Australia as a country rather than a city. Add one accent glow on the active line. This turns the three weakest pieces into ones that rival fern's maps.
2. **One shared type-motion kit with safe-area rules.**
   - Masked rolls and one erase/build behaviour for every word, including "2017".
   - Type cap tops at 96 px or lower and left margins of 120 px or more.
   - A human typing curve.
   - This fixes about half the frame-level faults across seven pieces.
3. **One Dawn mannequin, and framing that lands the key element.** Use the same faceless mannequin with a bun in every stage plate. Push in on the scale display, the prize line and the search bar so the one word that matters is at least 34 px tall on a phone.

I used the script (`/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/design/script/SCRIPT_V2.md`) only to check facts. It supports 2017 and "Australia" without a city, and the statement on screen names Baiyun. The two memory notes I opened, no on-screen labels and check the design before calling something a fault, matched the brief; nothing new to save. Frames and crops are in `$WORK/rev3/`.
