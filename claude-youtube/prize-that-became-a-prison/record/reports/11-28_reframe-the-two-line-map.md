# Reframe the two-line map

*Helper report, 2026-11-28 06:00 UTC*

## Route map, round 10: both faults fixed, and AUSTRALIA had to move off the land

I changed only `gfx/route.html` and did not commit or push. One thing to know first: the lead's snapshot commits picked up my file twice while I was working.
- **c6d127b** has a broken intermediate version. The body of `camAt()` was commented out, so the page never sets READY. Don't render from it.
- **214e1ff** has the final version, and the working tree matches it.

### Fault 1: split framing, dashes and push
**Framing**
- The split is now centred on **120.0 E, 15.0 N**, measured from the camera. It was 144 E, 10.5 N.
- Zoom runs **1.79 → 1.844** over 5 s, which is 1.60x the old 1.12 start. The old version went 1.12 → 1.19.
- On screen, the lines now span x 749–1100 and y 203–915. Before, they spanned about x 620–840 and y 265–715.

**Push**
- A constant **3.0 % per 5 s** (`PUSH = ln(1.03)/5`), with the centre fixed. It replaces the old smoothstep plus drift, which actually pushed 6.4 %.
- At 7.75 s (the film's longer use) the zoom is 1.874.

**Dashes and glow**
- The stroke is now **5.5 px**; the measured FWHM is 5.75–5.9 px, up from 4.0.
- It sits on an 8.5 px dark under-stroke, so the dark edge is 1.5 px.
- The glow is `shadowBlur` 4 (σ 2 px) at 50 % ink. The cross-section shows it about 2 px past each edge (values 61–66 at +3.5 px, 42–46 at +4 px, 32 at +5 px, against a background of 18).
- The arrowhead is scaled to match: 18 px arms, a 4.4 px stroke, the same edge and glow.
- The travelling head's glow is now 24 screen px; it was 20 map px.

**Mainland end (reel 62.5–64.7 s)**
- The pull-back lands on the same framing at 6.2 s, then pushes at the same rate.
- Mainland's 7.5 s frame is the split's first frame: 99.6 % of edge pixels line up within 1 px across the cut.

### Fault 2: the mainland brake
Each move is now panned evenly on screen and eased by a velocity curve proportional to x^1.5(1−x)², which ends in a cubic ease-out. The move lands into the push instead of stopping.

**Move-in (0–2.4 s)**
- Starts at 0.3 px/frame and peaks at 24.6 px/frame at frame 24 (1.0 s).
- Then a **33-frame cubic ease-out** lands on the 0.15 px/frame push at frame 57.

Optical flow (median over map edges, 1080p px/frame), frames 50–58:

| | 50 | 51 | 52 | 53 | 54 | 55 | 56 | 57 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Before | 16.4 | 14.8 | 13.2 | 11.3 | 9.4 | 7.2 | 5.2 | 2.9 | 0.6 |
| After | 5.2 | 4.4 | 3.2 | 2.5 | 1.6 | 1.0 | 0.55 | 0.26 | 0.16 |

**Pull-back (now 4.4–6.2 s)**
- It had the same brake: 5.1, 3.7, 2.2, 0.8, 0.1 over frames 141–145.
- Now it peaks at 21.9 px/frame at frame 124, then a 25-frame cubic ease-out: 5.8, 4.7, 3.6, 2.7, 1.8, 1.1, 0.6, 0.2 over frames 141–148, then the 0.11 px/frame push.

The label hold is unchanged (zoom about 2.54 at 3.0 s, as before).

### Labels
- **QINGDAO:** its offsets are now in screen px (`qx−54/Z`, `qy−42/Z`). At the old map-px offsets, scaled up 1.6x, the final O sat on the Bohai shore. It is now above and left of the dot, on lit land, about 20 px clear of the coast.
- **AUSTRALIA:** at this framing only the continent's top end (about 11–19.5 S) is in frame. No strip of land there is wide enough for the 339 px name: the name needs about 25.5° of longitude, and the land at 16 S is 12.6°. So it now sits on open water in the Indian Ocean west of the Kimberley, right-aligned at 122.6 E, 13.6 S. That is about 30 px from the coast and about 27 px from Rote and Savu. It is in the same place in mainland at 6.5 s.

### Checks
- Both gaps measure 44.0 px at split 4.5 s and 7.75 s and at mainland 7.0 s.
- The topmost story element is QINGDAO's Q, at y 143 (split 4.5 s) and y 136 (7.75 s).
- The bottom is AUSTRALIA, at y 1011 and 1020.
- No red, no new labels, no marks at the departure points. Hainan stays lit, and the label masking is unchanged. leg1 is untouched.

### Still weak
1. **Australia is a small lit corner** at the bottom (x about 990–1300, y 945 and below), and its name is on the water; at phone size the label carries it. Putting the name on land would need zoom ≤ about 1.7 and a centre near 11–12 N, which pushes QINGDAO's label to y ≈ 110.
2. **The right ~30 % (x > 1300) is still open Pacific**, with Japan, Papua New Guinea and small islands. Both lines run mostly north–south, so they can't fill the width.
3. **The 3 % push barely shows** (0.11 px/frame median, about 0.25 at the frame edges). It is less motion than the old split, which pushed 6.4 %. To make it felt, raise `PUSH`; that also speeds mainland's push.
4. **Dashes look longer.** They stay 12/8 in map px, so at 1.8x they show about 27 px dashes with 9 px gaps.
5. **Starts and the leg1 cut, unchanged.** For the first few frames each line's head glow sits on its unmarked start, as it did before. The reel cut from leg1 to mainland still jumps 4 % in zoom (1.081 → 1.04).
6. **Not watched in playback.** I checked stills, contact sheets, enlarged crops, velocities computed from the camera, and optical flow. I deleted my test clips for disk space and did not render r10 clips.

### Files
All in `$WORK/r10/maps/`:
- **Before stills:** `before/split_4.5.png`, `before/mainland_3.0.png`, `before/mainland_7.0.png`
- **After stills:** `after/split_4.5.png`, `after/mainland_3.0.png`, `after/mainland_7.0.png`
- **480x270 phone downscales:** in `phone/`, one per still, plus `phone/before_after_sheet_480x270.png`
- **Extra contact sheets:** `contact/after_split_and_mainland_end_sheet.png`, `contact/after_mainland_sheet.png`

To render the clips: `NODE_PATH=$(npm root -g) node /home/user/cines-engine/.claude/skills/cines-engine/scripts/canvas_render.js gfx/route.html seq split 0 5 <out.mp4>`, and the same with `mainland 0 7.5`.

Memory: no facts in this report came from memory. The note on checking picture edits enlarged and across frames before reporting only shaped how I verified.
