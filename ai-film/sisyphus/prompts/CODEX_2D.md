# SISYPHUS · a prompt for Codex: the 2D section (C1)

**For the author.** To use it:
1. Open Codex on the `mylife-as-miles/cines-engine` repository, on the branch that has `ai-film/sisyphus/media/` (`ccr-0244e8fe-7z8rbw`).
2. Paste everything inside the box below as the task.

Codex works in code, on its own branch. It comes back with a new C1, the tool that made it, before/after stills and a note. Nothing it makes enters the film until you have looked at it. The prompt tells it not to spend money on generation, not to touch `main`, and not to use anything from the 1974 film.

```text
You are working in the cines-engine repository on SISYPHUS, a 90-second silent short
(ai-film/sisyphus/). It runs live action, then 2D drawing, then live action. The 2D part is C1,
film time 0:33–0:59. Your job is to make C1 read as hand-drawn 2D animation, not a 3D render
traced over, and to fix what is wrong in it. Work in code (Python, numpy, OpenCV, ffmpeg).

Branch: make your own branch from ccr-0244e8fe-7z8rbw, for example codex/c1-2d. Commit there.
Never push to main.

READ FIRST, in this order:
- ai-film/sisyphus/media/README.md: what every media file is, the film's clock, and how to rebuild
  the cut.
- ai-film/sisyphus/design/BIBLE.md: section 0 (the author's direction), section 4 (the locks: the
  man, the boulder, "Sisyphus (ink)"), section 5 (the ink style key) and section 6 (composition per
  shot, especially 06, 07 and 08).
- ai-film/sisyphus/prompts/C1_the-drawn-struggle.md: the prompt C1 was made from, and its take log.
- ai-film/sisyphus/design/DECISIONS.md, the 14 December rows.
- ai-film/sisyphus/tools/c1_2d.py and tools/ink_pass.py: the passes already made. Also
  ai-film/d-word/tools/cel_look.py, the cel pass from an earlier film. Its --full mode mottled
  C1's flat sky and paper, so it was not used.

THE FILES:
- media/takes/C1_t1.mp4: C1 as the author made it in Figma Weave. 625 frames, 24 fps,
  1920x1080, one continuous drawing with no cuts.
  - frames 0–180: colour cel;
  - frames 180–250: the colour drains;
  - frames 250 onwards: black brush ink;
  - frames 400–560 or so: the reduction;
  - the last ~2.5 s: the fall.
- media/cel/C1_2d.mp4 (from tools/c1_2d.py): strict twos, flat fills, and pure black on white
  from frame 250.
- media/cel/C1_2d_hatch.mp4 (from tools/c1_hatch.py, if present): C1_2d plus pencil hatching on
  the stone's shadow side.
- media/takes/L1_t1_fix.mp4 and media/takes/L2_t1.mp4: the live parts on either side.
- media/cut/SISYPHUS_v2.mp4: the approved cut. Also the newest cut in media/cut/.
- media/refs/R06_t1.webp and media/refs/R07_t1.webp: the ink and colour cel model sheets.

THE LOOK, from the bible and the author:
- Colour cel (0–8 s): a clean black outline, flat colour fills and one hard-edged shadow tone,
  over a flat painted background, as R07.
- Ink (from about 10 s):
  - Black brush ink #111111 on pure white paper #FFFFFF, with no paper texture, wash or gradient.
  - Single weighted strokes, with dry-brush breaks at the ends of fast strokes.
  - "Line weight is the lighting": the stroke is heavy where weight concentrates. That means his
    shoulders and back under the stone, the planted foot, and the stone's ring where it meets his
    hands and the slope. It is thin and trembling where the body gives.
- The boulder in ink is one closed, weighted black ring with white paper inside it.
- The man in ink:
  - the brow is one heavy stroke;
  - the nose is one line;
  - the beard is a solid black shape;
  - the knot at his LEFT hip is a small black loop;
  - he faces right on the climb.
- The author's newest direction (14 Dec) replaces the bible's "no hatching": they want line
  shading like a pencil drawing in the ink. That means hatched strokes on the stone's shadow side,
  and shading on the figure made of lines, never grey tone or gradients. Hatching should belong to
  the drawing. It travels with the stone, and is redrawn with each drawing like hand work. It is
  not a texture fixed to the screen.
- Motion: on twos (each drawing held exactly 2 frames). The bible also asks for holds under load
  (a pose held 8–16 frames) and short bursts on ones. A held drawing must be identical on every
  frame it is held: no boil, flicker or noise within a hold.
- Subjective scale (shot 07): the white boulder grows to fill about two-thirds of the frame, with
  the man small beneath it at lower left. The bible's stone is about 2 m across, its top a head
  above his.
- Grammar learned from Marcell Jankovics's Sisyphus (1974): the load, weighted strokes, loss of
  form, subjective scale. Grammar only, never imitation. Never copy, trace or add any frame,
  drawing or sound from that film.

KNOWN ISSUES TO LOOK AT (look first, at full size, then decide):
1. Scale. The bible's stone is a head taller than him. In C1's early wides (film 0:37–0:40, C1
   frames about 95–170), the stone is only about shoulder high, so he reads as bigger than the
   boulder. The live wides in L1 (0:10–0:18) have the same drift, but leave L1 alone. Find a free
   fix in the drawing for C1 if one exists. One example: grow the stone's shape and ring about its
   contact point on the slope, and keep his hands on it. Show it before and after.
2. The drain (frames 180–250). It should read as colour draining out of one drawing and the line
   turning to brush, not a cross-fade between two pictures.
3. Faint specks or marks near the stone's base around film 0:50–0:52 (C1 frames about 410–460).
   Find them and clean them if they are not part of the drawing.
4. The stone's shading and hatching (see THE LOOK). The flat ink frames can look empty and
   rendered at once. The goal is a drawn stone with weight.
5. The fall (the last ~60 frames). The stone rolls back left through his figure, and his lines
   show faintly inside the white stone. Make it read as drawn: the stone should go in front of
   him cleanly.
6. Hands. Look at every hand at full size, on every drawing where hands show. Count the fingers,
   and check that the palms are on the stone. Fix or report anything wrong.

HARD CONSTRAINTS:
- C1 stays exactly 625 frames at 24 fps, 1920x1080, so the film's sound stays in sync. Copy C1's
  own audio track into your file unchanged.
- Keep the eye match cut working. In C1's first frame the drawn iris sits at (958, 552), and L1's
  live iris is pushed onto that point at 2.8 times its size. Do not move, scale or redraw frame 0's
  eye. Hold it still until the pull-back begins.
- The last drawing (the stone striking the slope at lower left) must stay where it is, because
  L2's live impact cuts on it.
- No on-screen text, labels, signatures or frame borders.
- No paid generation API of any kind (no image or video models). Everything is done in code on
  the frames that are here.
- Commit only source code and documents, plus your new C1 in media/cel/, under 100 MB. Encode it
  yuv444p, crf 12–16 (the repo has no LFS budget). Put any other renders in out/, which is
  gitignored. Never commit anything outside media/ that is a render.
- Do not add, fetch or reference any file from the 1974 film.
- Seed every random number, so the output is the same on every run.

DELIVER:
1. tools/<your_tool>.py, with a docstring that says what it does, why, its usage line, and the
   numbers it uses. Write it in the style of tools/c1_2d.py.
2. media/cel/C1_codex.mp4: 625 frames, with C1's audio.
3. Before/after stills at full size in out/codex/ (not committed). Show C1 frames 0, 60, 140, 200,
   240, 260, 320, 400, 480, 560 and 620, the original beside yours. Send them with your report, or
   commit a single contact sheet JPEG under 2 MB in media/cel/.
4. The rebuilt cut, following media/README.md ("Rebuilding the cut with a new C1"). Check it:
   2163 frames; frames 792/793 and 1417/1418 at full size; loudness unchanged.
5. A short note at the end of prompts/C1_the-drawn-struggle.md, under "## Take log", headed
   "Codex pass". Say what changed, what was checked, and what is still wrong.

Report plainly: what you changed, what you looked at at full size, and what you did not fix.
```
