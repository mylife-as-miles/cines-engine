# Give the evidence run real material

*Helper report, 2026-11-28 06:00 UTC*

## Evidence run, reel 10: what changed and how it measures

I fixed all three faults, editing only `gfx/seam.html` and `gfx/split.py`. I did not commit or push. Other agents' "Snapshot work in progress" commits (9951713, cbb0bb5, 28bc5aa) already picked up earlier states of these two files. The final changes are still uncommitted: the grain easing at small scale in `seam.html` and the per-channel highlight shoulder in `split.py`.

I checked everything as enlarged stills and frame by frame in scratch renders of all four clips. I did not watch any of it in real-time playback.

### Measurements

| Item | Before | After |
|---|---|---|
| **Match error, full frame** (trace's last frame against cut-away frame 1, per-column stitch-row centroid) | mean +2.9 px, max 6 px. The tote's seam sags about 10 px below its chord; the old straight stitch row ignored that | mean +0.19 px, max 1.0 px over 163 columns. Ends +2 / −1 px. Trace red: x 1240–1749, y 376–395 |
| **Match error, split** (right tote's stitches against the cut-away's red row) | up to 12.3 px off at the left end | max 1.5 px on the still frames; mean −0.06, max 1.7 px in the encoded clip |
| **Trace head size** | 36 px salmon gradient (255,120,100) | 10–11 px at half alpha, 12–13 px including its bloom |
| **Trace head colour** | salmon (255,120,100) | body (208,54,46), the same as the line; hot core (247,125,101) about 1.5 px across |
| **Line width** | uniform 2.4 px with 5 px and 9 px glows | 2.47–4.06 px: about 4.0 on the lit left run, 2.5–3.1 in the middle, 2.5–2.7 on the darker right. 1.3 px bloom. The red also brightens where the leather is lit |
| **Gap open** (98 % of full height, measured per frame) | 1.875–3.583 s = 1.75 s | 1.833–3.625 s = 1.83 s |
| **Contact (click)** | frame 97, 4.042 s | still frame 97, 4.042 s (click cue at 4.05 s) |
| **Gap and lining luma** | gap 21, lining 107 | gap 23, lining 110 (ground 11) |
| **Split left-half peak** (max of the 480×270 downscale) | 107.6 | 129.0 |
| **Split tote luma** (Rec.709 mean over the keyed tote) | 69.4 | 85.4, which is +0.61 stop in linear light |

My two split measures reproduce the reviewer's 108 and 68. The right half is unchanged at 1.0 s (mean 50.1 both). `fit_match` still runs (dE 1.0), and there are no film-red pixels in the left half.

### What I changed

**Seam trace**
- The line is now a filled ribbon 2.5–4 px wide. Its width follows the leather's light, sampled from the graded plate just under the stitch row.
- The red is 0.86–1.10× the film's red, following the same light, with a 1.3 px bloom.
- The path is smoothed by 1.5 samples, which removes a 1 px ripple that made the line wobble.
- The head rides between samples, hides behind the handle tabs as the line does, and fades over the last 0.2 s.

**Cut-away**
- **Grain:** fine pebble grain (about 11 px cells, lit relief) over a slow mottle. The sheen is broken up by the grain, and the top face fades into depth.
- **Edge:** the front edge is rounded and edge-painted: a highlight runs along the round and it darkens toward a small bottom round.
- **Bow:**
  - On frame 1 the slab bows exactly as the seam it is cut from, which is where the new match accuracy comes from.
  - It then eases to a 16 px sag at rest.
  - The bend follows the slab's depth, so the ends stay flat.
- **Lining:**
  - It stays stitched at the lip, bends away, and then runs parallel to the leather about 76 px below it.
  - The gap holds only the lining's own upper face in shadow. Nothing is drawn inside it.
  - The close now speeds up into contact over 3.59–4.04 s, so the layers meet on the click frame.
- **Split half:**
  - The slab is 701 px wide (85 %), sitting 129 px from the divider and 128 px from the frame edge (it was about 67 / 71 px).
  - Its frame-1 line follows the right tote's measured stitch row (`HALF_SEAM`).
  - Re-measure `HALF_SEAM` if the inspection plate or the split's framing changes.

**Split warm half**
- A lamp just out of frame at top left lights the gift half, with its light falling off across the tote, plus a gentle warm pool on the table at the tote's foot.
- A per-channel highlight shoulder stops the red channel clipping flat. Without it, a third of the tote clipped pre-grade, and a hue-keeping shoulder flattened the tote's shading instead.
- The tote's lit-to-far ratio went from 1.14 to 1.19.
- `split.py` now deletes its own `/tmp/split-*` folders.

### What is still weak
- **The top face is still a big parallelogram.** It reads as leather at full size, but on a phone the grain disappears and it reads as a bowed brown slab. A fresh reviewer may still call it a board.
- **A grey band at the open right end** (luma about 40–55) is the lining's upper face seen through the open end. Someone might ask what it is.
- **The split's gap is smaller.** At 85 % it is about 31 px (about 8 px on a phone), less dramatic than the old wedge.
- **The lining's bend shows a faint soft smear** where it ramps. It is only visible enlarged.
- **The stitch row sits on the painted edge.** That is schematic; on a real tote the stitches are on the face.
- **The head is about 3 px on a phone.** It no longer looks like a laser pointer, but the line's leading end is less marked.
- **The tote's lit side goes slightly amber.**
- **The close now snaps shut** instead of settling softly as reel 9 did. That is a change in feel; changing `** 2` back to the smoothstep restores the soft landing.

### Things you may need to act on
- **Trace length:** the EDL renders the trace at 4.458 s, but the cut-away defaults to a 3.5 s trace for its match. Render the cut-away with `--hash tend=4.458`; I checked that this matches to 0.5 px at the 95th percentile.
- **Stale docs:** `gfx/README.md` still describes the old fold-down lining and the old timing. I did not edit it because it is outside the two files I was given.
- **Temp space:** 22 older `/tmp/split-*` folders (about 1.4 GB) from earlier runs remain. I didn't create them, so I left them.

From memory I applied the no-labels and no-dissolves/no-black notes, and the note to check edits enlarged and across frames before reporting. There is nothing new to save.

### Files
All under `$WORK/r10/`:
- `evidence/before/` and `evidence/after/`: cutaway 2.0 and 3.5 s, trace 1.0 and 3.4 s, flash 0.5 s, split 1.0 and 4.0 s.
- `evidence/phone/`: 480×270 versions of each, plus `compare_*` before/after pairs.
- `tools/`: the measurement scripts (`match.py`, `halfmatch.py`, `gapmeas.py`, `tracemeas.py`, `splitmeas.py`).

The scratch clips are deleted.
