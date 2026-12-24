# Light and final grade

*Helper report, 2026-12-23 00:26 UTC*

**Colour is finished.** The film of 03:23:57 holds all my last versions: nothing is left to film, no segment is older than its shot, and the edit list matches the tone table. My last tone was v2-07-07 at 03:08.

**What I checked**
- I measured all 103 shots in the 03:17 film, with the curve in it. I looked at one small still of each, except 02-11d and 03-02, which I only measured.
- I looked at first and last frames of my 37 shots, and at 04-08 and 04-09 again after their new take at 03:22.
- I only looked at stills. I have not played the film in motion.

**Files**
- Sheet of my 37 shots, first and last frame, out of the film: `$WORK/agents/look/sheet.jpg`
- Numbers of every shot: `$WORK/agents/look/film_pass.txt`
- Curve proof, 24 pairs before and after: `$WORK/agents/look/finish_proof.jpg`. Banding test, none visible: `banding.jpg` in the same folder.
- In the project: `/home/user/cines-engine/claude-youtube/521-days-missing/design/edit/tones.json`, `/home/user/cines-engine/claude-youtube/521-days-missing/design/edit/finish.cube` and `/home/user/cines-engine/claude-youtube/521-days-missing/tools/finish_lut.py`. The cube is identical to what the script makes.

**Finishing curve** (run from the project folder)
- Film: `scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=gbrp16le,lut3d=file=design/edit/finish.cube:interp=tetrahedral,scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,setsar=1`
- Review 720p: the same, but it begins `scale=1280:720:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp`

**Entries I set, with numbers in the film** (mean/p90/p99, first > last frame; the values are in `tones.json`)
- **Cellar and mother:** 01-02 and 05-07 45/79/144 > 25/44/86; 01-05 34/80/114 > 35/83/115; 05-13 54/96/145 > 43/74/118; 07-04 36/85/120 > 36/85/122; 07-10 35/82/114 > 34/80/115; 07-11 30/76/114 > 27/60/171; 01-06 29/64/148 > 30/65/141; 06-07 32/62/185; 06-07a 43/102/177; 07-03 31/67/138 > 30/69/141
- **Dawn, porch, year:** 02-06 44/69/107; 02-07 77/162/216; 02-08 83/170/200; 02-09 69/101/192; 02-10 77/117/205 > 80/123/205; 02-11 74/125/188; 02-11c 40/91/193; 02-11e 37/89/185; 04-01 104/159/188 > 35/49/181; 04-03 43/81/189; 04-04 56/80/191 > 105/161/192; 04-05 50/139/231; 04-06 52/158/214; 04-07 67/164/198
- **Pages:** 04-09 (same tone as 04-08) 82/144/175 > 76/161/187; 09-01 50/127/173 > 80/160/171
- **Ending:** 07-07 39/83/135; 08-01c 34/56/72 > 35/58/75; 08-03 83/158/193; 08-04 94/172/193; 08-05 36/65/135; 08-06 77/170/237 > 81/175/237; 08-06b 47/71/226 > 54/92/231; 08-07 34/64/96 > 42/85/143; 08-08 41/71/127; 08-09 62/122/217 > 66/141/222
- At most 0.33 % of any picture is over level 245 (08-06).

**Open, for you to know**
1. **03-02, the two FBI photos:** the curve stays on it, as you decided. It makes about a fifth of the pixels lighter, by at most 35 levels. The rule says these photos are never altered, so the author may want to know.
2. **My retouched pictures are not in git.** They are in `out/stages/`, which git ignores, and their scripts are only in my scratchpad folder. Copy the scripts into the project if the pictures may ever have to be made again:
   - 08-08: `van.py`. It must run again if takes changes `color_late_stop*.png`.
   - 08-06: `care.py`
   - 02-07: `morning.py`
   - 02-08: `paint.py dust`
   - 04-05: `paint.py vigil`, then `vig2.py`
3. **23 dark shots stay under the target of 130 for the brightest 1 %.** Most are at 96-129. The dimmest are the table shots 06-04 (71) and 08-01c (75). 08-01c is readable at phone size; I did not test 06-04 at that size.
4. **Several day and page shots are over the mean target of 60**, up to 105 at the end of 04-04. The day shots were lifted after the first review.
5. **04-08, first 12 frames:** the motion blur of the whirling pages shows steps in a frozen picture. That comes from the page render, not the tone, and I would not film it again for that.
6. **02-08:** at real size the clean area reads clearly, with foot rings, drag marks and finger trails. Very small, it can still look like a dark board.
7. **02-11c:** a green bottle and a pink headset stand in the shade on the desk, although she packed.
8. **Page walls differ:** grey in 04-08 and 04-09, night blue in 09-01.
9. `tones.json` still holds 02-13 and 07-06, which are no longer in the film. They do no harm.

My test pictures are deleted, and nothing here came from memory notes.
