# SISYPHUS

*SISYPHUS*, a film by Osita Miles. A silent hybrid-media short of 90 seconds (16:9, 24 fps) for Contra's Figma Weave challenge: a man pushes a boulder up a barren mountain; in the middle of the climb the film turns to black brush ink, then to pure shape, then back to live action for the fall, the walk down and the return to the stone. It opens on the challenge's clay ball, which becomes the boulder. Entries close 13 December 2026 at 11:59 pm PT.

## Watch

The final cut is `media/cut/SISYPHUS_v5.mp4` (90.125 s, 1920×1080, 24 fps; the takes' own Weave sound, −19.9 LUFS, true peak −1.8 dBTP). Earlier cuts v2–v4 sit beside it; `media/README.md` says what each file is and how to rebuild the cut. The takes were made by the author in Figma Weave (HappyWan reference-to-video); the edit, the 2D pass, the grade, the mix and the title were made in code here and, for v5's C1, by Codex (see `STATUS.md`).

## How it is built

- **The author's screenplay and visual bible** is `design/TREATMENT.md` (the text of the author's PDF; the PDF itself holds study stills from Jankovics's *Sisyphus* and is not committed).
- **The bible** (`design/BIBLE.md`): the three media (live, drawn, abstract), one light plan (overcast from upper left), the screen axis (up is left to right, the fall goes left), the colour locks, the ink key, a composition per shot and the measures that join the transitions.
- **The take plan** (`design/SHOTS.md`): 14 shots, their screen and generation lengths, which still each starts or ends on.
- **The Weave graph and order of work** (`design/WEAVE_WORKFLOW.md`): references R01–R06 and the opening still K01 first; then the two matched cuts (05→06 and 08→09) as a test; then the rest.
- **The prompts** (`prompts/`): one package per take (V01–V13) in the AUTEUR template (the 2D template for the drawn shots 06–08), each with its references in order, settings, what to check and a take log; the reference and endpoint stills in `prompts/refs/`.
- **Sound** (`design/SOUND_BIBLE.md`): no dialogue, no music by default; breath, stone, grit and wind, made locally with Stable Audio (`tools/sfx_make.py`) and mixed to −16 LUFS, true peak −1.5 dBTP.
- Every decision and its reason: `design/DECISIONS.md`.

## Layout

| Path | What it is |
| --- | --- |
| `design/TREATMENT.md` | The author's screenplay and visual bible, as text |
| `design/BIBLE.md` | Looks, light, geography, locks, the ink key, compositions, transitions |
| `design/SHOTS.md` | The take plan |
| `design/WEAVE_WORKFLOW.md` | The node graph, the order of work, what to send back |
| `design/SOUND_BIBLE.md` | Breath, effects, the motif, the mix |
| `design/DECISIONS.md` | Every settled choice, and the open questions |
| `design/REFERENCES_*.md` | FrameThrower and StillsLab study frames per shot (links only, never attached) |
| `prompts/V01–V13_*.md` | The video prompt packages |
| `prompts/refs/R01–R06, K01–K13` | The reference sheets and the start/end stills |
| `tools/intake.py` | Probe a returned take: info, cuts, first and last frames, a contact sheet |
| `tools/ink_pass.py` | The free ink pass for the drawn shots: pure black and white, holds and bursts |
| `tools/make_title.py` | The title card (Cormorant Garamond, OFL) |
| `tools/sfx_make.py` | The effects plan for Stable Audio, made locally |
| `out/`, `audio/gen/` | Renders and generated sound (not committed) |

## Credits

A film by Osita Miles. Picture generated in Figma Weave. Title set in Cormorant Garamond (SIL Open Font License). The clay ball is the Figma Weave challenge's opening asset. Effects made with Stable Audio 3.0 Small. Full credits go in the submission text (`design/DECISIONS.md`, "Titles and credits").
