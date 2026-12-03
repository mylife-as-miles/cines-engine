# The look: punk-fanzine photocopy collage (style test)

A style test for the test channel, after the author's reference (Podenco's lyric video for Green Day's "Revolution Radio", style only). Everything is drawn in code in `src/SF_zine.html`; the photos are public domain (`design/SOURCES.md`).

- Stills: `frames/SF_zine_1.png` (b/w title card), `frames/SF_zine_2.png` (object in a rounded frame with a doodled face), `frames/SF_zine_3.png` (colour variant), `frames/SF_zine_copies.jpg` (the `copies` setting at 0, 2, 5 and 9).
- Ident: `out/zine_ident_test.mp4` (10 s, 1920×1080, 24 fps, H.264, silent; not committed), contact sheet `frames/SHEET_ident.jpg` (one frame every 0.5 s).

## What defines the look

1. **The whole frame is a photocopy.** The collage is drawn clean (pure white paper, pure black ink), then goes through the copier: a 0.9 px ink spread, then a noisy S-curve that crushes everything below about L 60 to toner black, blows everything above about L 200 to paper, and leaves the middle gritty. Paper is a warm light grey with fibre grain (never cloudy), toner is near-black (12,12,13). Every copy adds glass dust (the same every frame), toner specks and white drop-outs (new every frame), broken drum streaks, a ragged lid shadow on one edge and, now and then in the ident, a misregistered ghost.
2. **Two kinds of photo.** Halftone (round AM dots on a 45° screen, 8 to 14 px cells on photos, 15 to 22 px on fills, with solid shadows in "mixed" mode) and crushed copy (continuous tone pushed to near-binary, like a press photo copied twice). Mixing both in one frame is what keeps it from looking like a filter. Dots must stay big: at 480 px wide the fill screens still read as dots.
3. **Paper pieces with edges.** Scissor cuts are straight with a slight wander; torn edges are ragged with a white fibre rim on black or colour; white pieces on white paper show a thin copier shadow along their edges. Scissor-cut circles are polygons of short cuts. Rounded photo frames have unequal corners. Tape is translucent grey with torn ends and creases.
4. **Big flat blacks and bold stripes.** One large black block per frame, torn on one side; diagonal stripes at equal band and gap (24 to 30 px) clipped to a cut shape.
5. **Ink doodles over everything.** Marker strokes (ZDOODLE's ink engine) re-drawn every 2 frames: masks and faces on objects, broadcast arcs, arrows, stars, crosses, rings. Where a doodle crosses black it turns white (drawn white and composited by difference), as if done with a paint pen.
6. **Three kinds of type.** Lowercase Inter on cut black or white strips; typewriter on torn slips (struck twice so it survives the copier); hand-printed marker capitals with one word struck out.
7. **Colour is spot colour.** Teal (#66bcbd) and orange (#ef6622, with a yellow core) printed a few pixels off register, with a brush-streak texture, and halftone dots printed over them (the Moon over the teal, the screen over the fire). Everything else stays black and white.
8. **12 fps stop motion on a 24 fps clock.** Every frame pair is identical. Pieces are pushed in by hand (decelerating with a small overshoot) or snapped in (the first step lands crooked); every piece jitters ±1.5 px and ±0.25° per step, the whole page shifts ±1.5 px, grain and doodles re-roll every step. Hard cuts, single-step white and black flashes.

## The page API

`src/SF_zine.html` follows `scripts/canvas_render.js`: canvas `#c` 1920×1080, `window.draw(mode, t)`, `window.READY`.

- **Modes:** `sf1`, `sf2`, `sf3` (style frames; `t` only picks the boil step), `ident` (0 to 10 s). A suffix `.cN` copies the result N more times (`sf2.c5`); so does `window.PLAN.copies`.
- **Render:**
  - `node .claude/skills/cines-engine/scripts/canvas_render.js claude-youtube/zine-test/src/SF_zine.html stills <dir> sf1:0 sf2:0 sf3:0`
  - `node .../canvas_render.js .../SF_zine.html seq ident 0 10 out/zine_ident_test_raw.mp4` (about 2 to 3 minutes), then the lossless remux: `ffmpeg -i raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=6 -movflags +faststart zine_ident_test.mp4`. The matrix is tagged BT.601 because that is what ffmpeg's default RGB-to-YUV conversion in `canvas_render.js` uses; tagging it 709 would shift the teal.
- **Pieces** (documented at the top of the file): `clock`, `E`/`S`/`P` (entrances and draw-on), `piece` (placement with jitter), `makeTextures` + `photocopy(s, o)` (the copier; `o.copies`, `o.ghost`, `o.lid`, `o.paper`), `prep` (halftone / mixed / copy processing, cached), `cutShape` (`c` cut, `t` torn, `s` straight per edge), `tornRim`, `sheet`, `photoPiece`, `circlePoly`, `roundRectPoly`, `rectPoly`, `tape`, `stripesIn`, `dotsIn`, `firePath`, `inkStroke`/`inkFill`/`DOODLE.*`/`doodle`, `zArrow`/`zStar`/`zX`, `overInk`, `label`, `typewriter`, `handLine`.
- **Kits:** the page loads `../kit/zine_doodles.js` (ZDOODLE) and `../kit/zine_type.js` (ZTYPE) and prefers them: all ink goes through `ZDOODLE.stroke`/`fill`, arrows, stars and crosses are ZDOODLE's, labels, typewriter and hand lettering are ZTYPE's. If a kit is missing, the inline versions draw instead (fonts from `../fonts/`).
- **`window.zineCopy(canvas, {copies, seed, paper})`** puts any 1920×1080 canvas through the copier and returns the copy, for other pages.
- **`copies` (generation loss).** Each extra copy feeds the last one back through the copier: shrunk 0.7% and turned a fraction of a degree about a seeded point (so a dark lid margin creeps in from every edge), new dust and specks (bigger each time), a wider ink spread (softer edges, thin lines go), and a steeper curve (more contrast, greys crushed). At 2 it is a worn copy; by 5 small type breaks up; at 9 it is nearly binary with dark borders. Each copy costs about one extra frame's processing.

## How it was checked

Three rounds against the reference at full size and at 480 px wide. Fixed along the way: cloudy grey paper (now light with fine fibre); a halftoned building that dissolved into the dot sheet behind it (now a crushed copy); a crowd that became blobs (now the LoC master scan, crushed copy, lighter); a fire that read as a comic "POW" (now billowing puffs with tongues); a teal that was too dark and stripy (now lighter, subtler brush); a Moon on teal that read as a dark ball (now dots only in the maria, with a doodled ring); a mask drawn by difference that looked translucent (now solid ink); typewriter text lost in the double copy pass (now struck twice and set larger); a cross-out that did not read (now a separate marker strike over the word).

## What I would improve next

- **Fewer elements per frame.** The reference is sparer: one photo, one label pair, one doodle. Our frames are denser; for the series, try one idea per frame and let the paper breathe.
- **Real cut-outs from the photo library.** The cut lines here are traced polygons; hand-cut masks (or ones from `design/sources/library/`) along the object's true edge would sell the scissors better.
- **Paper texture from a scan.** A scanned sheet of copier paper and a real copier's streak pattern, used as multiplied textures, would beat generated noise.
- **Typewriter in the copier.** ZTYPE's typewriter has its own copy pass, so small type gets copied twice. Either let the page copy it once (a "no inner copy" option in ZTYPE) or keep type at 30 px and above.
- **Motion vocabulary.** Add pieces that are pulled out by hand, a hand-held camera drift on the whole board, and the occasional re-shot frame where the board has been nudged between cuts. Sync flashes and snaps to the sound agent's sting.
- **Colour pass.** The spot colours could be printed as their own halftone (riso-like) instead of flat paint, with a stronger misregistration in places.
