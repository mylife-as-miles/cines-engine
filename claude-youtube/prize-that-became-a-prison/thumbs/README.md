# Thumbnails (YouTube Test & Compare)

Three variants drawn from the film's own frames by `gfx/thumb_youtube.html` (`canvas_render.js ... stills out/thumbs a:0
b:0 c:0`, then 1280x720 JPG); the sheet `SHEET_thumbs.jpg` is `gfx/thumb_sheet.html` (each at full size, at 160 px and
at 160 px shown 2x). The film's look: Archivo, white words at the top, nothing in the bottom-right corner, red only on
the seam, no real person's likeness.

| Variant | Picture | Paired title |
| --- | --- | --- |
| A `thumb_a.jpg` | SHE SAID YES. The tote in the dark, its lining seam lit red | The Free Trip That Became a Life Sentence |
| B `thumb_b.jpg` | WHEN? Dawn at the visiting-room glass, the phone to her ear | From Prison, She Keeps Asking Her Brother One Question |
| C `thumb_c.jpg` | YOU WON. The prize email's words over her cell | One Answer at the Airport. Now She's Serving Life |

Independent reads (30 Nov 2026), bar 42/60: round 1 B 44, A 41, C 39; round 2 C 45, A 44, B 43 (all pass; C expected to
win). Round 3 then lifted the blacks to #22 for the dark feed, kept A's glow on its seam with a pale core, moved B's
WHEN? clear of her head and of the hover icons, and swapped A's and C's titles.

Open: B's figure reads as a man (the visiting-room Dawn; Codex L4 "one Dawn"); C's towel hangs over her head (stage).
A real photograph of Dawn would likely beat all three, but needs the family's permission for publicity use.

## Set 2 (`set2/`): the genre's idiom

From the author's screenshots of fern, LEMMiNO, Hoog and Simplicissimus (30 Nov 2026): light, one hero thing big in
frame, red or one warm note on the key element only, one huge word. Drawn by `gfx/thumb_youtube2.html`, sheet
`gfx/thumb_sheet2.html`.

| Variant | Picture | Paired title |
| --- | --- | --- |
| A `set2/thumb_a.jpg` | YES. The inspection room, pale: an officer reaching toward Dawn, her suitcase between them | One Answer at the Airport. Now She's Serving Life |
| B `set2/thumb_b.jpg` | WHEN? Her luggage in one pool of light, Dawn alone in the other, the shadow of bars across her light | From Prison, She Keeps Asking Her Brother One Question |
| C `set2/thumb_c.jpg` | "YOU WON." Dawn bowed on her bunk, the barred window's light gold (the prize's colour) | Twelve Years Later, She's Still Waiting to Come Home |

Independent reads, bar 42/60: round 1 B 47, A 41, C 41; round 2 C 49, B 42, A 41 (C the expected winner by a clear
margin). Round 3 then pushed C in on her, turned the window's light gold and quoted the words (what she was told).
Set 2's C is the lead; A misses the bar in both rounds (the room reads evenly lit, no focal point).

## Set 3: Dawn's own photographs (not in git)

The author judged sets 1 and 2 bad (30 Nov 2026): animatic frames, a grey figure with no face, grey on grey. Set 3 uses
the family's photographs of Dawn, cut out locally (BiRefNet lite, MIT; the photos never leave the machine) and set hard
against the film's prison: the fern / Simplicissimus approach. Drawn by `gfx/thumb_youtube3.html`, built by
`tools/thumbs/build_set3.sh`, sheet `gfx/thumb_sheet3.html`. **The JPGs stay in `out/thumbs3/` (git-ignored) and are
not committed: this repository is public and the photos are the family's. Publishing them needs the family's OK.**

| Variant | Picture | Paired title |
| --- | --- | --- |
| A `out/thumbs3/thumb_a.jpg` | YES. Her holiday snapshot (photo 03) as a big print, beside the tote (cut out of our render) with one red stitched lining seam, slit open | One Answer at the Airport. Now She's Serving Life |
| B `out/thumbs3/thumb_b.jpg` | 12 YEARS. The flight attendant, wings pin in frame (photo 04), on warm amber \| a cell wall under its barred window's cold light, joined by a navy lining strip with one red stitch, parted on its dark inside | She Won a Free Trip. Twelve Years Later, She's Still There |
| C `out/thumbs3/thumb_c.jpg` | "YOU WON." Her laugh (photo 01) in a cold slate cell, the window beside her head, its bars' light falling down-left across the words | The Free Trip That Became a Life Sentence |

If only one title can run during a thumbnail-only test, use "One Answer at the Airport. Now She's Serving Life": it
works with all three (round 3's reader).

Independent reads, bar 42/60 (a new reader each round):
- Round 1: C 39, B 37, A 34 (then A was her laugh behind steel bars, LIFE.; C her photo 03 under a gold window). None
  passed: flat dark grounds lost in the dark feed; clip-art bars; C's window a house window; the seam an LED strip;
  B's crop hid the uniform. Fixed: lit walls, scuffed bars, B wider to the wings pin (no mark on it), the seam a navy
  lining band with one red running stitch, the render's real barred windows, words on two lines, the lipstick eased
  and the forehead's flash hotspot graded back to skin.
- Round 2: C 41, B 40, A 32. A's grin beside LIFE. read as a smug convict, a stock template; C's warm brown wall and big
  smile read as a giveaway video; B's seam was a fleck at 160 px, its cream ground melted into the light feed, and
  12 YEARS beside "Life Sentence" read as a contradiction. So: A became the snapshot-and-tote idea (YES.); C moved to
  her laugh (photo 01, which suits "YOU WON.") in a cold slate cell; B went to warm amber, YEAR 12, and a seam pulled
  open on what was sewn in.
- Round 3: B 39, C 39, A 29. A's face small, the bag murky, its seam neon bars; B's packets clip-art (a battery at
  160 px), a halo round its cut-out, YEAR 12 a school year abroad; C's grin and blown highlights, a spike of the old
  chair at her neck, the window half hidden. Fixed: A's print big, YES. over the tote, the tote cut out of our render
  whole (handles and all) in a slate pool with one stitched seam and a slit; B's divider a woven lining strip with one
  stitch, parted on its dark inside, the halo pulled in, the skin out of magenta, 12 YEARS again (clear of the
  timestamp); C's highlights rolled off (forehead, chin), lips eased 25 %, shadow side cooled, the spike opened out,
  the window moved clear of her hair with its light falling from it; the sheet's feeds now carry the timestamp badge.
- Round 4: B 38, C 38, A 37 (still under the bar; the four readers' totals sit between 29 and 41). What the reader
  held against all three: soft, upscaled family snapshots; flat drawn props (windows, seam, beams); pieces side by side
  rather than one picture; the lining's secret not legible at 160 px. Its leads: C rebuilt on the sharper uniform
  portrait (photo 04), lit into the cell, the window dimmed and set behind her head; B's words not repeating its
  title (LIFE., or another title); A's YES. in quotes as her answer, the bag on an inspection counter. Not yet done:
  the author has the set (30 Nov 2026).

**Winner:** to be filled in from YouTube's Test & Compare.

## Set 4: the CCN package (not in git)

After the CCN check of 6 December 2026 (handbook `claude-youtube.md` §9): one YouTube title for all three, "One Word at
the Airport. Now She's Serving Life" (47 characters; backup "A Flight Attendant, a Free Trip, and a Life Sentence"), and
three different hooks. Drawn by `gfx/thumb_youtube4.html`, sheet `gfx/thumb_sheet4.html` (`out/thumbs4/SHEET_thumbs4.jpg`);
the photographs, the generated scene and every JPG stay in `out/` (git-ignored) until the family agrees to publicity use.

| Variant | Hook | Picture |
| --- | --- | --- |
| A "IS THIS YOURS?" | airport fear, the moment before | a generated inspection scene (Higgsfield GPT Image 2.6, 16:9 2K high, about 4 credits, the author's go of 6 Dec; no person, no text: `out/thumbs/src/gen/a_scene_1.png`): a steel table under a fluorescent tube, blue-gloved hands with their sleeves pulling taped packets from the tote's slit, red-sewn lining; Dawn's holiday snapshot (photo 03) laid on the steel as a worn print |
| B no text | career to cell | her flight-attendant photo (04) in warm light, torn along a red-stitched seam into the film's own cell render (M7: her statue on the bunk in the barred window's shaft) |
| C "YOU WON." | the prize's irony | her laugh (photo 01) large between two cell bars, cold |

The transcript check of Galloway's talk argues for A: the title already gives the outcome, so B and C (the cell) repeat it
and show the after; A is the moment before ("click to unpause"). Lead the Test & Compare with A. A drawn barred-light
patch in B read as a barcode and was replaced by the M7 render; C's face was enlarged until it read at 160 px.
