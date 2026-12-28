# Traditional pencil storyboards

Start with the cut the author approved. Draw what the viewer will see, one change at a time. Someone covering the dialogue with a thumb should still be able to tell who did what, where they did it and what changed.

This is the shared approach for all six studios when the author asks for traditional boards. Draw the contours yourself in code or with a pencil or stylus. Use no ImageGen, image model, paid generation or automatic tracing. Keep the intended film's scale, perspective, lighting and performances. A realistic 3D film can have very loose graphite boards.

## Run one complete sequence

From the repository root, use a Python 3.10+ environment. Install the drawing and PDF dependencies once. The board itself runs locally on CPU.

```sh
H=.claude/skills/cines-engine
D="$H/examples/pencil"
OUT="$(mktemp -d)/night-watch"
python3 -m pip install -r "$H/scripts/storyboard-requirements.txt"
python3 "$H/scripts/storyboard.py" "$D/shots.json" "$D/panels.json" --check
python3 "$H/scripts/storyboard.py" "$D/shots.json" "$D/panels.json" \
  --artist "$D/artist.py" --out "$OUT"
echo "$OUT/storyboard.pdf"
```

Open the PDF at the printed path. Read left to right, then down. The [shot list](../examples/pencil/shots.json), [panel plan](../examples/pencil/panels.json) and [drawing code](../examples/pencil/artist.py) explain different parts of the same twelve seconds.

| Panel | Draw this | Why it reads |
| --- | --- | --- |
| 01 | Dark lantern high on the left. Waves break below it. Keep the right side open. | The eye has a place to search. |
| 02A | Profile. The keeper looks right past a window bar. | His eyeline motivates the pan. |
| 02B | Carry that bar across to the left. Lightning exposes a boat at an angle to the horizon. | We see the answer to his look in the same shot. |
| 03 | Fingers spread, a sliver of air before the knob. | We anticipate contact. |
| 04 | Cut closer. Knuckles cover the grip and the lever sits below the pivot. | We can see the force and the end position. |
| 05 | Repeat the first wide. This time a white beam connects the tower and the boat. | The matching composition lets us see the result immediately. |

Shot 02 runs from frame 48 up to frame 144 at 24 fps. Both drawings share those four seconds. The cut to 03 stays at frame 144. In the artist file, `coast` gives us a matching pair of wides, `keeper` and `flash` draw opposite ends of the pan, and `lever` changes state under two different hand poses. Use those functions to study how the drawings work. Write fresh poses and settings for each film.

## 1. Lock the script and the clock

Keep the approved screenplay and shot breakdown intact. If they disagree, flag the exact discrepancy before claiming a match. If the script has no cuts or timings, identify your breakdown as proposed. Do not infer the clock from how many drawings fit on a page.

Work in the existing production. Put the two JSON files in `design/boards/`, the artist code in `tools/board_artist.py` and rebuildable output in `out/boards-v01/`. Record the script version, frame rate, aspect, drawing style, screen direction and any approved departures in `design/DECISIONS.md`. Keep private scripts, artwork and client references out of a public repo.

- **[shots.json](../examples/pencil/shots.json)** owns `title`, integer `fps`, total `frames` and the ordered `shots` list. Each shot needs a unique numeric string `id`, frame `in`, exclusive `out` and verbatim `action`. Copy `dialogue` as ordered `[speaker, words]` pairs. Carry through the original `framing`, `lens`, `camera` and `sound` when supplied. Preserve punctuation, repetitions and pauses. Use a separate ID map for nonnumeric script labels. Keep fractional-rate timelines on their native clock until the exporter supports them.
- **[panels.json](../examples/pencil/panels.json)** holds an array of sequences, each with `name` and ordered `panels`. Each panel has a `shot` ID and a short `beat` describing the visible change. The beat goes into the CSV only. Repeat an ID consecutively for more drawings. File keys become `02a`, `02b`, and so on. The PDF shows 02A and 02B. Keep one shot in one sequence.
- **`artist.py`** stages and draws each key. The exporter cannot infer original acting, geography or draftsmanship from a JSON description. It calls `draw(p, key)` on a new canvas. Only run artist code you trust.

Run `--check` after mapping the script and again after revisions. It catches gaps, overlaps, incorrect total frames, lost or reordered shots, duplicate source IDs and unassigned cues. It checks the two JSON files against each other. Compare the transcription with the actual screenplay separately.

## 2. Decide how many drawings earn their place

Start with one drawing for each cut. For each shot, ask what the viewer knows at the start and what must be visible by the end. If one pose hides the change, add a lettered panel within that same shot.

| Problem | Draw the two states |
| --- | --- |
| The scale of a location is unclear | Start high above the wreckage. End the descent beside a person dwarfed by one broken component. Keep that component in both views. |
| The audience misses a decision | A hand hesitates over a control. The hand commits while the other character realises what happened. |
| The threat feels small | One silhouette breaks the ridge. As the view opens, smaller silhouettes fill successive ridges behind it. |
| A reveal is hard to follow | Repeat a thumb, eye or other distinctive shape at the same size and location. Change the surrounding material only when the script reveals it. |

Only draw these transitions where the script calls for them. An extra camera angle is a proposed edit. A closer view reached by a scripted push can stay inside the shot.

**Worked scale.** A three-minute film at 24 fps ran for 4,320 frames. Forty shots used one panel each and sixteen used two. That made 56 shots, 72 panels and twelve sequences of six, including the blackout and end title. All 32 dialogue cues stayed in order. Use the arithmetic to check coverage. Let each new screenplay determine its own counts.

## 3. Stage a sequence before shading it

1. **Map the space.** Sketch the action axis, entrances, horizon and two landmarks. Decide which way the threat travels. On a reverse, check who is looking left, whose hand is free and which side of a barrier each person occupies. If the camera crosses the line, show the crossing or use an on-axis view where the cut permits.
2. **Thumbnail all six slots.** Block the largest light and dark masses first. Choose one place for the eye to land per picture. Make the silhouettes legible at phone size. Leave breathing room ahead of a look or moving body.
3. **Direct the performance.** Draw the line of action from head through hips to the supporting foot. Tilt shoulders against hips. Show which fingers wrap a prop and which disappear behind it. In a close-up, shift a pupil, brow, jaw or grip to carry the decision. Preserve handedness, costume damage, weather and prop state across cuts.
4. **Build depth.** Crop a dark foreground form against the edge, stage the action in the middle distance and simplify the far plane. Use overlap, smaller shapes and lighter lines for depth. For a crowd, draw distinct foreground poses, clustered groups behind them and broken marks on the horizon. Keep one readable human scale reference.
5. **Check the edit.** Follow the subject through the cut. A reach should meet its object in the direction promised. Let impact change a pose or silhouette. A return wide should reveal what the action changed. Protect a twist by keeping its evidence out of earlier panels unless the script plants it there.

## 4. Draw with the pencil

[The pen](../scripts/storyboard_pen.py) uses an 800 × 400 working area. The upper left is `(0, 0)`, x increases right and y increases down. The default clean output is 1600 × 800. This layout is 2:1. For a different delivery ratio, compose inside the correct centred aperture and matte the unused area. Never stretch a frame to fill the box.

Use this small study to practise a change of state. The pivot stays fixed while the hand would move the knob. It is the prop layer only. In the complete drawing, overlap the grip with fingers.

```python
def switch(p, down):
    p.path("M340 76 H618 L650 110 V356 H340 Z", f=158, w=3)
    p.oval(500, 212, 44, 44, f=75, w=3)
    with p.at(500, 212, rot=-148 if down else -25):
        p.path("M-9 0 L-13 -112 H13 L9 0 Z", f=217, w=3)
        p.oval(0, -112, 34, 29, f=49, w=4)
        p.path("M-24 -117 Q-8 -141 18 -129", c=224, w=2)
    p.oval(500, 212, 15, 15, f=190, w=2)
```

- Draw from back to front. Start with a pale sky or wall, then block in shadow planes, overlap the figures and finish with accents. `f` is fill, `c` is stroke tone, `w` is line width. Zero is black and 255 is white. `f=None` keeps a line open and `w=0` gives a flat mass.
- Try tones 205–245 for distant haze, 105–185 for midtones and 30–80 for silhouettes. Save paper white for the eye, flash or critical highlight. Start near 1–1.5 units for distant marks, 2–3 for faces and folds, 3–5 for the nearest overlapping edge.
- Use `p.path` for curves and angled planes, `p.line` for a broken contour and `p.oval` for joints or ellipses. With `p.at(x, y, s, rot)`, place a local drawing around a pivot. Degrees turn clockwise. Redraw the pose when perspective or contact changes.
- Hatch along the form. Add a second direction only in deep shadow. Break a contour where light hits it. Use `p.r` for small irregularities such as rain. The exporter seeds each panel separately and calls `finish()` once for pressure variation, paper tooth, slight retracing and graphite grain. Check the pose before adding texture.

If you drew on paper or a tablet, supply clean 2:1 grayscale PNGs named `01.png`, `02a.png`, `02b.png`, etc. Replace `--artist "$D/artist.py"` with `--images path/to/clean-panels`. Keep arrows and lettering off the originals. This route preserves their pixels.

## 5. Letter and paginate quietly

- Use two columns and three rows. Each sequence starts on a new sheet. A seventh panel continues on another sheet. Leave unused slots empty. A page span covers the shots it touches, so a shot that crosses a page break appears in both spans. Count its duration once in the CSV.
- Keep the header to title, sequence, time range and sheet number. Put the shot ID underneath the drawing. Use the included Caveat Bold for spoken lines. Keep lenses, camera notes, action paragraphs, sound and timings per shot in the table.
- Use `"arrows": [[315, 46, 457, 60]]` for a hollow motion arrow in working coordinates. Put a movement arrow beside the moving object. Place a pan arrow in open space along the direction of the camera move. Show the end position in the next drawing. Omit marks on still moments and keep paths clear of eyes, contact points and clues.
- Dialogue defaults to the last panel of its shot. Use `"lines": 1` to put the next whole cue on an earlier drawing. The exporter never rewrites the words. If lines compete with the picture, distribute whole cues across existing beats or use `--picture-only`. This removes dialogue from the sheets and keeps it all in `shots.csv`. For another script or alphabet, pass a local TrueType font with the right glyphs via `--font`.
- For a scripted blackout set `"kind": "black"` on the shot. It keeps its duration and needs no drawing. For `"kind": "title"`, supply the exact plate or draw it with `p.path` and `p.text`. Both skip paper texture.

For a timed film from these panels, continue with [Pencil animatics](animatics.md). Keep the original shot clock and clean artwork.

## 6. Review and deliver

Render into a fresh output directory for every revision. For a production with its own artist, run from the repository root with `P` set to the production folder.

```sh
H=.claude/skills/cines-engine
python3 "$H/scripts/storyboard.py" "$P/design/boards/shots.json" \
  "$P/design/boards/panels.json" --artist "$P/tools/board_artist.py" \
  --out "$P/out/boards-v01"
```

1. Read the clean `panels/` PNGs in shot-table order. Have a fresh reader describe the scene without seeing the script. If a look, action or reveal is unclear, fix the drawing before adding words.
2. Open every `sheets/` preview and inspect `storyboard.pdf` at page size and on a phone. Check arrows, contact, eye direction, silhouettes, line breaks, clipping and page turns. Give the black holds and titles their scripted place.
3. Compare `shots.csv` row by row with the approved source. Verify exact action, speakers, words, IDs, in/out frames, camera and sound. Sum shot intervals only. Report the number of shots, drawings, sequences, pages, frame rate and runtime. Disclose any unresolved discrepancy.
4. Deliver the PDF first. Keep the clean PNGs and shot table available for editorial. Retain the authorised source and rebuild command with the production. Keep rendered outputs out of git. For AI Film, [the existing review and approval rules](ai-film.md) still apply. These boards stay local and are never attached to a take.

After changing the exporter, run `python3 .claude/skills/cines-engine/scripts/test_storyboard.py` and rebuild the six-panel example. Tests can catch a missing shot. A fresh viewer can tell you whether the hand actually pulled the lever.
